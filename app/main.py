"""API y Dashboard web Multi-Tenant para Career Agent (PostgreSQL RLS + Neo4j GraphRAG + IA)."""

from __future__ import annotations

from collections import Counter
from contextlib import asynccontextmanager
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import threading

from fastapi import Depends, FastAPI, File, Form, HTTPException, Response, UploadFile
from fastapi.responses import FileResponse, HTMLResponse
from pydantic import BaseModel

from app.auth import TenantContext, get_current_tenant, require_writable_tenant, resolve_tenant_root
from app.middleware_security import SecurityAndAuditMiddleware

ROOT = Path(__file__).resolve().parent.parent


def _get_data_base_dir() -> Path:
    raw = os.environ.get("DATA_BASE_DIR") or os.environ.get("DATA_DIR") or str(ROOT)
    return Path(raw).resolve()


STATIC_DIR = Path(__file__).resolve().parent / "static"
if str(ROOT / "scripts") not in sys.path:
    sys.path.insert(0, str(ROOT / "scripts"))

import asistente_postulacion  # noqa: E402
import db_sync  # noqa: E402
import espejo_critico  # noqa: E402
import evaluador_ia  # noqa: E402
import paths  # noqa: E402
import perfil_builder  # noqa: E402
import rastrear_ats  # noqa: E402
import s3_store  # noqa: E402


def _bootstrap_cloud_persistence() -> None:
    db_url = os.environ.get("DATABASE_URL", "").strip()
    if not db_url:
        return
    multi = (
        os.environ.get("MULTI_TENANT_MODE", "").lower() == "true"
        or bool(os.environ.get("CF_ACCESS_AUD"))
        or bool(os.environ.get("DATA_BASE_DIR"))
        or bool(os.environ.get("DATA_DIR"))
    )
    neo_uri = os.environ.get("NEO4J_URI", "").strip()
    neo_auth = os.environ.get("NEO4J_AUTH", "neo4j/career_neo4j_pass")
    try:
        tenants = db_sync.discover_tenants_in_postgres(db_url)
        for tid in tenants:
            tdir = ROOT if (not multi and tid == "default") else resolve_tenant_root(_get_data_base_dir(), tid)
            paths.ensure_tenant_dirs(tdir)
            db_sync.hydrate_tenant_from_postgres(db_url, tdir, tid, restore_s3=True)
            if neo_uri and not db_sync.neo4j_has_nodes(neo_uri, neo_auth, tid):
                try:
                    db_sync.sync_neo4j(neo_uri, neo_auth, tdir, tid)
                except Exception:
                    pass
    except Exception:
        pass


@asynccontextmanager
async def lifespan(_app: FastAPI):
    multi = os.environ.get("MULTI_TENANT_MODE", "").lower() == "true" or bool(os.environ.get("CF_ACCESS_AUD"))
    if multi:
        try:
            paths.migrar_huerfanos_raiz_a_tenant(_get_data_base_dir(), "default", extra_roots=[ROOT])
        except Exception:
            pass
    if os.environ.get("DATABASE_URL", "").strip():
        threading.Thread(target=_bootstrap_cloud_persistence, daemon=True).start()
    yield


app = FastAPI(title="Career Agent", version="2.2.0", lifespan=lifespan)
app.add_middleware(SecurityAndAuditMiddleware)

# Estado de ejecución de pipeline aislado estrictamente por tenant_id
_pipeline_registry_lock = threading.Lock()
_pipeline_locks: dict[str, threading.Lock] = {}
_pipeline_states: dict[str, dict] = {}


def _get_tenant_pipeline(tenant_id: str) -> tuple[threading.Lock, dict]:
    with _pipeline_registry_lock:
        if tenant_id not in _pipeline_locks:
            _pipeline_locks[tenant_id] = threading.Lock()
        if tenant_id not in _pipeline_states:
            _pipeline_states[tenant_id] = {
                "running": False,
                "last_exit": None,
                "logs": [],
            }
        return _pipeline_locks[tenant_id], _pipeline_states[tenant_id]


class MoverPayload(BaseModel):
    estado: str
    nota: str | None = None
    motivo: str | None = None
    forzar: bool = True


class PipelinePayload(BaseModel):
    foco: str = ""
    sin_busqueda: bool = False
    max_eval: int = 15


class AnalizarUrlPayload(BaseModel):
    url: str
    guardar: bool = True


class ConfigIAPayload(BaseModel):
    AI_PROVIDER: str | None = None
    OPENROUTER_API_KEY: str | None = None
    OPENROUTER_MODEL: str | None = None
    GEMINI_API_KEY: str | None = None
    GEMINI_MODEL: str | None = None
    ANTHROPIC_API_KEY: str | None = None
    ANTHROPIC_MODEL: str | None = None
    OPENAI_API_KEY: str | None = None
    OPENAI_MODEL: str | None = None
    OLLAMA_URL: str | None = None
    OLLAMA_MODEL: str | None = None
    SERPER_API_KEY: str | None = None
    TAVILY_API_KEY: str | None = None
    JOOBLE_API_KEY: str | None = None
    roles: dict | None = None


class PerfilUrlPayload(BaseModel):
    url: str
    tipo: str = "auto"


class PerfilGuardarPayload(BaseModel):
    datos_personales: dict | None = None
    titular_principal: str | None = None
    resumen_profesional: str | None = None
    historia_libre: str | None = None
    skills: dict | None = None
    experiencias: list | None = None
    impact_log: list | None = None
    educacion: list | None = None
    certificaciones: list | None = None
    preferencias: dict | None = None


class PerfilMarkdownPayload(BaseModel):
    perfil_md: str | None = None
    preferencias_md: str | None = None


class GenerarCvBasePayload(BaseModel):
    idioma: str = "es"
    angulo: str = "base"
    usar_ia: bool = False


class GenerarCvOfertaPayload(BaseModel):
    idioma: str | None = None
    angulo: str | None = None
    usar_ia: bool = False


class TailorCvAtsPayload(BaseModel):
    idioma: str | None = None
    angulo: str | None = None
    layout: str | None = None
    extra_context: str = ""


class ResponderPreguntasPayload(BaseModel):
    preguntas: str
    idioma: str | None = "auto"
    guardar: bool = True


class AgregarFuentePayload(BaseModel):
    url: str | None = None
    ats: str | None = None
    slug: str | None = None


class EspejoChatPayload(BaseModel):
    mensaje: str
    sesion_id: str | None = None
    lente: str = "libre"
    oferta_id: str | None = None
    rol_objetivo: str | None = None


def _mask_key(val: str | None) -> str:
    if not val:
        return ""
    if len(val) <= 10:
        return "••••"
    return f"{val[:5]}...{val[-4:]}"


def _tenant_data_dir(tenant: TenantContext | None) -> Path:
    if tenant is None:
        return ROOT
    multi = (
        os.environ.get("MULTI_TENANT_MODE", "").lower() == "true"
        or bool(os.environ.get("CF_ACCESS_AUD"))
        or bool(os.environ.get("DATA_BASE_DIR"))
        or bool(os.environ.get("DATA_DIR"))
    )
    if not multi and tenant.tenant_id == "default":
        return ROOT
    troot = resolve_tenant_root(_get_data_base_dir(), tenant.tenant_id)
    paths.ensure_tenant_dirs(troot)
    return troot


def _tenant_scope(tenant: TenantContext):
    return paths.tenant_scope(_tenant_data_dir(tenant), tenant.tenant_id)


def _hydrate_tenant_if_needed(tenant: TenantContext) -> Path:
    data_root = _tenant_data_dir(tenant)
    db_url = os.environ.get("DATABASE_URL", "").strip()
    if not db_url:
        return data_root
    sp = data_root / "perfil" / "perfil-estructurado.json"
    odir = data_root / "ofertas"
    has_offers = odir.is_dir() and any(odir.glob("*/*.md"))
    if not sp.is_file() or not has_offers:
        try:
            db_sync.hydrate_tenant_from_postgres(db_url, data_root, tenant.tenant_id, restore_s3=True)
        except Exception:
            pass
    return data_root


def _run_py(script: str, *args: str, tenant: TenantContext | None = None) -> subprocess.CompletedProcess:
    env = os.environ.copy()
    if tenant is not None:
        env["CAREER_DATA_DIR"] = str(_tenant_data_dir(tenant))
        env["CAREER_TENANT_ID"] = tenant.tenant_id
    return subprocess.run(
        [sys.executable, str(ROOT / "scripts" / script), *args],
        cwd=ROOT,
        env=env,
        text=True,
        capture_output=True,
    )


def _sync_dbs_best_effort(tenant: TenantContext | None = None) -> None:
    if os.environ.get("DATABASE_URL") or os.environ.get("NEO4J_URI"):
        _run_py("db_sync.py", "--all", tenant=tenant)


_bg_sync_registry_lock = threading.Lock()
_bg_sync_locks: dict[str, threading.Lock] = {}


def _schedule_bg_sync(tenant: TenantContext) -> None:
    """Ejecuta estado.py sincronizar + db_sync en background serializado por tenant."""
    tid = tenant.tenant_id
    with _bg_sync_registry_lock:
        if tid not in _bg_sync_locks:
            _bg_sync_locks[tid] = threading.Lock()
        lock = _bg_sync_locks[tid]

    def _worker() -> None:
        with lock:
            _run_py("estado.py", "sincronizar", tenant=tenant)
            _sync_dbs_best_effort(tenant=tenant)

    threading.Thread(target=_worker, daemon=True).start()


def _leer_oferta_disco(oferta_id: str, tenant: TenantContext) -> dict | None:
    res = _run_py("estado.py", "listar", "--json", tenant=tenant)
    if res.returncode != 0:
        return None
    try:
        items = json.loads(res.stdout or "[]")
    except Exception:
        return None
    actual = next((o for o in items if o.get("id") == oferta_id or o.get("legacy_id") == oferta_id), None)
    if actual is not None:
        actual.setdefault("region_origen", _clasificar_region_oferta(actual))
    return actual


def _actualizar_oferta_pg_rapido(oferta: dict, tenant: TenantContext) -> None:
    db_url = os.environ.get("DATABASE_URL", "").strip()
    if not db_url or not oferta:
        return
    try:
        import psycopg

        cv_val = paths.strip_legacy_tenant_prefix(str(oferta["cv"])) if oferta.get("cv") else None
        with psycopg.connect(db_url, connect_timeout=2) as conn:
            conn.execute("SELECT set_config('app.current_tenant', %s, true)", (tenant.tenant_id,))
            conn.execute(
                """
                UPDATE ofertas
                SET estado = %s,
                    angulo = %s,
                    cv = %s,
                    motivo_descarte = %s,
                    notas = %s,
                    fecha_postulacion = %s,
                    actualizado = %s,
                    updated_at = NOW()
                WHERE id = %s AND tenant_id = %s
                """,
                (
                    oferta.get("estado"),
                    oferta.get("angulo"),
                    cv_val,
                    oferta.get("motivo_descarte"),
                    oferta.get("notas"),
                    oferta.get("fecha_postulacion"),
                    oferta.get("actualizado"),
                    oferta.get("id"),
                    tenant.tenant_id,
                ),
            )
            conn.commit()
    except Exception:
        pass


def _neo4j_driver():
    neo_uri = os.environ.get("NEO4J_URI")
    if not neo_uri:
        return None
    from neo4j import GraphDatabase

    auth_raw = os.environ.get("NEO4J_AUTH", "neo4j/career_neo4j_pass")
    user, pwd = auth_raw.split("/", 1) if "/" in auth_raw else ("neo4j", auth_raw)
    return GraphDatabase.driver(neo_uri, auth=(user, pwd))


def _clasificar_region_oferta(o: dict) -> str:
    reg = str(o.get("region_origen") or "").lower()
    if reg in ("chile", "latam", "remoto-global"):
        return reg
    portal = str(o.get("portal") or "").lower()
    mod = str(o.get("modalidad") or "").lower()
    url = str(o.get("url") or "").lower()
    blob = f"{portal} {mod} {url}"
    if any(k in blob for k in ("chile", "santiago", "get on board", "getonbrd", "buk", "chiletrabajos", "laborum", "cl.indeed")):
        return "chile"
    if any(k in blob for k in ("latam", "latin america", "torre")):
        return "latam"
    return "remoto-global"


@app.get("/", response_class=HTMLResponse)
def index():
    html_path = STATIC_DIR / "index.html"
    if not html_path.exists():
        raise HTTPException(status_code=404, detail="Dashboard no encontrado")
    return html_path.read_text(encoding="utf-8")


@app.get("/favicon.svg", include_in_schema=False)
def favicon_svg():
    return FileResponse(STATIC_DIR / "favicon.svg", media_type="image/svg+xml")


@app.get("/favicon-32x32.png", include_in_schema=False)
def favicon_png():
    return FileResponse(STATIC_DIR / "favicon-32x32.png", media_type="image/png")


@app.get("/favicon.ico", include_in_schema=False)
def favicon_ico():
    return FileResponse(STATIC_DIR / "favicon.ico", media_type="image/x-icon")


@app.get("/api/health")
def health():
    pg_ok = False
    neo_ok = False
    db_url = os.environ.get("DATABASE_URL")
    if db_url:
        try:
            import psycopg

            with psycopg.connect(db_url, connect_timeout=2) as conn:
                conn.execute("SELECT 1")
            pg_ok = True
        except Exception:
            pg_ok = False

    try:
        driver = _neo4j_driver()
        if driver:
            driver.verify_connectivity()
            driver.close()
            neo_ok = True
    except Exception:
        neo_ok = False

    return {
        "status": "ok",
        "postgres": pg_ok,
        "neo4j": neo_ok,
        "ia": evaluador_ia.detectar_proveedor_ia(),
    }


@app.get("/api/me")
def get_me(tenant: TenantContext = Depends(get_current_tenant)):
    return {
        "email": tenant.email,
        "tenant_id": tenant.tenant_id,
        "is_demo": tenant.is_demo,
        "logout_url": "/cdn-cgi/access/logout",
    }


@app.get("/api/ofertas")
def listar_ofertas(response: Response = None, tenant: TenantContext = Depends(get_current_tenant)):
    if response is not None:
        response.headers["Cache-Control"] = "no-store, no-cache, must-revalidate"
    db_url = os.environ.get("DATABASE_URL")
    if db_url:
        try:
            import psycopg
            from psycopg.rows import dict_row

            with psycopg.connect(db_url, row_factory=dict_row, connect_timeout=2) as conn:
                conn.execute("SELECT set_config('app.current_tenant', %s, true)", (tenant.tenant_id,))
                rows = conn.execute(
                    "SELECT * FROM ofertas WHERE tenant_id = %s ORDER BY COALESCE(match_score, -1) DESC, fecha_captura DESC",
                    (tenant.tenant_id,),
                ).fetchall()
                if rows:
                    for r in rows:
                        r.setdefault("region_origen", _clasificar_region_oferta(r))
                    return rows
        except Exception:
            pass

    res = _run_py("estado.py", "listar", "--json", tenant=tenant)
    if res.returncode != 0:
        raise HTTPException(status_code=500, detail=res.stderr)
    items = json.loads(res.stdout or "[]")
    for it in items:
        it.setdefault("region_origen", _clasificar_region_oferta(it))
    return items


@app.post("/api/ofertas/{oferta_id}/mover")
def mover_oferta(oferta_id: str, body: MoverPayload, tenant: TenantContext = Depends(require_writable_tenant)):
    if body.estado == "cv_generado":
        ofertas = listar_ofertas(tenant=tenant)
        actual = next((o for o in ofertas if o["id"] == oferta_id), None)
        data_root = _tenant_data_dir(tenant)
        cv_rel = paths.strip_legacy_tenant_prefix(str(actual.get("cv") or "")) if actual else ""
        has_cv_file = bool(cv_rel and (data_root / cv_rel).is_file())
        if actual and not has_cv_file:
            res_cv = _run_py("ensamblar_cv.py", "--oferta", oferta_id, tenant=tenant)
            if res_cv.returncode != 0:
                raise HTTPException(status_code=400, detail=res_cv.stderr or res_cv.stdout)
            oferta_act = _leer_oferta_disco(oferta_id, tenant)
            if oferta_act:
                _actualizar_oferta_pg_rapido(oferta_act, tenant)
            _schedule_bg_sync(tenant)
            return {"ok": True, "auto_cv": True, "oferta": oferta_act, "stdout": res_cv.stdout}

    args = ["mover", oferta_id, body.estado]
    if body.forzar:
        args.append("--forzar")
    if body.nota:
        args.extend(["--nota", body.nota])
    if body.motivo:
        args.extend(["--motivo", body.motivo])
    res = _run_py("estado.py", *args, tenant=tenant)
    if res.returncode != 0:
        raise HTTPException(status_code=400, detail=res.stderr or res.stdout)
    oferta_act = _leer_oferta_disco(oferta_id, tenant)
    if oferta_act:
        _actualizar_oferta_pg_rapido(oferta_act, tenant)
    _schedule_bg_sync(tenant)
    return {"ok": True, "oferta": oferta_act, "stdout": res.stdout}


@app.get("/api/ofertas/{oferta_id}/keyword-gap")
def keyword_gap_oferta(oferta_id: str, tenant: TenantContext = Depends(get_current_tenant)):
    """Chequeo ATS determinista (0 tokens) dentro del DATA_ROOT aislado del usuario."""
    ofertas = listar_ofertas(tenant=tenant)
    actual = next((o for o in ofertas if o["id"] == oferta_id), None)
    if not actual:
        raise HTTPException(status_code=404, detail="Oferta no encontrada")

    data_root = _tenant_data_dir(tenant)
    kws = [str(k).strip() for k in (actual.get("keywords") or []) if str(k).strip()]
    cv_rel = paths.strip_legacy_tenant_prefix(str(actual.get("cv") or "")) if actual.get("cv") else ""

    if not cv_rel or not (data_root / cv_rel).is_file():
        base_dir = data_root / "cvs-generados" / "base"
        if base_dir.is_dir():
            mds = sorted(base_dir.glob("*.md"), key=lambda p: p.stat().st_mtime, reverse=True)
            if mds:
                cv_rel = paths.rel_to_data(mds[0], data_root)

    cv_txt = ""
    if cv_rel and (data_root / cv_rel).is_file():
        cv_txt = (data_root / cv_rel).read_text(encoding="utf-8", errors="ignore").lower()

    perfil_blob = ""
    prof_json = data_root / "perfil" / "perfil-estructurado.json"
    prof_md = data_root / "perfil" / "perfil-maestro.md"
    if prof_json.is_file():
        perfil_blob += prof_json.read_text(encoding="utf-8", errors="ignore").lower()
    if prof_md.is_file():
        perfil_blob += " " + prof_md.read_text(encoding="utf-8", errors="ignore").lower()

    en_cv, en_perfil_falta_cv, brechas = [], [], []
    for k in kws:
        kl = k.lower()
        if kl in cv_txt:
            en_cv.append(k)
        elif kl in perfil_blob:
            en_perfil_falta_cv.append(k)
        else:
            brechas.append(k)

    total = len(kws)
    cobertura = round((len(en_cv) / total) * 100) if total else 100
    return {
        "total": total,
        "cobertura_pct": cobertura,
        "cv_usado": cv_rel or "Sin CV",
        "en_cv": en_cv,
        "en_perfil_falta_cv": en_perfil_falta_cv,
        "brechas": brechas,
    }


@app.get("/api/analytics")
def obtener_analytics(tenant: TenantContext = Depends(get_current_tenant)):
    """Embudo de conversión por ángulo, portal, región y tipo de CV (0 tokens)."""
    ofertas = listar_ofertas(tenant=tenant)
    post_estados = {"postulado", "entrevista_hr", "entrevista_tecnica", "oferta", "rechazada", "sin_respuesta"}
    ent_estados = {"entrevista_hr", "entrevista_tecnica", "oferta"}

    def _agrupar(key_fn):
        buckets: dict[str, dict] = {}
        for o in ofertas:
            k = key_fn(o) or "otro"
            b = buckets.setdefault(
                k,
                {"nombre": k, "total": 0, "postuladas": 0, "entrevistas": 0, "ofertas": 0, "sin_respuesta": 0},
            )
            b["total"] += 1
            est = o.get("estado")
            if est in post_estados:
                b["postuladas"] += 1
            if est in ent_estados:
                b["entrevistas"] += 1
            if est == "oferta":
                b["ofertas"] += 1
            if est == "sin_respuesta":
                b["sin_respuesta"] += 1
        res = []
        for b in buckets.values():
            b["tasa_entrevista_pct"] = round((b["entrevistas"] / b["postuladas"]) * 100, 1) if b["postuladas"] else 0.0
            res.append(b)
        res.sort(key=lambda x: (x["postuladas"], x["total"]), reverse=True)
        return res

    return {
        "por_angulo": _agrupar(lambda o: o.get("angulo") or "base"),
        "por_portal": _agrupar(lambda o: o.get("portal") or "Otro"),
        "por_region": _agrupar(_clasificar_region_oferta),
        "por_tipo_cv": _agrupar(
            lambda o: "CV Base"
            if (o.get("cv") and "/base/" in str(o.get("cv")))
            else ("CV Adaptado" if o.get("cv") else "Sin CV")
        ),
    }


@app.post("/api/ofertas/{oferta_id}/generar-cv")
def generar_cv_oferta(
    oferta_id: str,
    body: GenerarCvOfertaPayload | None = None,
    tenant: TenantContext = Depends(require_writable_tenant),
):
    cmd_args = ["ensamblar_cv.py", "--oferta", oferta_id]
    if body:
        if body.idioma in ("en", "es"):
            cmd_args.extend(["--idioma", body.idioma])
        if body.angulo:
            cmd_args.extend(["--angulo", body.angulo])
        if body.usar_ia:
            cmd_args.append("--usar-ia")
    res = _run_py(*cmd_args, tenant=tenant)
    if res.returncode != 0 or "Traceback" in (res.stderr or "") or "PermissionError" in (res.stderr or ""):
        raise HTTPException(status_code=400, detail=res.stderr or res.stdout)
    res_sync = _run_py("estado.py", "sincronizar", tenant=tenant)
    if res_sync.returncode != 0:
        raise HTTPException(status_code=500, detail=res_sync.stderr or res_sync.stdout)
    _sync_dbs_best_effort(tenant=tenant)

    data_root = _tenant_data_dir(tenant)
    ofertas = listar_ofertas(tenant=tenant)
    actual = next((o for o in ofertas if o["id"] == oferta_id), None)
    cv_rel = paths.strip_legacy_tenant_prefix(str((actual or {}).get("cv") or ""))
    pdf_rel = str(Path(cv_rel).with_suffix(".pdf")) if cv_rel else ""
    pdf_exists = bool(pdf_rel and (data_root / pdf_rel).is_file())
    if not pdf_exists:
        raise HTTPException(
            status_code=500,
            detail="El CV Markdown se ensambló pero no se encontró el archivo PDF generado en disco.",
        )

    return {
        "ok": True,
        "cv_path": cv_rel,
        "pdf_path": pdf_rel,
        "pdf_exists": pdf_exists,
        "stdout": res.stdout,
    }


@app.post("/api/ofertas/{oferta_id}/tailor-cv-ats")
def tailor_cv_ats_oferta(
    oferta_id: str,
    body: TailorCvAtsPayload | None = None,
    tenant: TenantContext = Depends(require_writable_tenant),
):
    cmd_args = ["cv_tailor_ats.py", "--oferta", oferta_id, "--json-out"]
    if body:
        if body.idioma in ("en", "es"):
            cmd_args.extend(["--idioma", body.idioma])
        if body.angulo:
            cmd_args.extend(["--angulo", body.angulo])
        if body.layout in ("bento", "editorial", "tech-banner"):
            cmd_args.extend(["--layout", body.layout])
        if body.extra_context and body.extra_context.strip():
            cmd_args.extend(["--extra-context", body.extra_context.strip()])

    res = _run_py(*cmd_args, tenant=tenant)
    parsed: dict | None = None
    for line in reversed((res.stdout or "").splitlines()):
        line = line.strip()
        if line.startswith("{") and line.endswith("}"):
            try:
                parsed = json.loads(line)
                break
            except Exception:
                pass

    if res.returncode != 0 or not parsed or not parsed.get("ok"):
        err_msg = (parsed or {}).get("error") or res.stderr or res.stdout or "Error ejecutando cv_tailor_ats.py"
        raise HTTPException(status_code=400, detail=err_msg)

    res_sync = _run_py("estado.py", "sincronizar", tenant=tenant)
    if res_sync.returncode != 0:
        raise HTTPException(status_code=500, detail=res_sync.stderr or res_sync.stdout)
    _sync_dbs_best_effort(tenant=tenant)
    return parsed


@app.get("/api/ofertas/{oferta_id}/material")
def obtener_material_oferta(oferta_id: str, tenant: TenantContext = Depends(get_current_tenant)):
    data_root = _tenant_data_dir(tenant)
    mat_dir = data_root / "postulaciones" / "material"
    mat_path = mat_dir / f"{oferta_id}.md"
    if not mat_path.is_file() and mat_dir.is_dir():
        candidatos = list(mat_dir.glob(f"*{oferta_id}*.md"))
        if candidatos:
            mat_path = candidatos[0]
    if mat_path and mat_path.is_file():
        contenido = mat_path.read_text(encoding="utf-8")
        return {
            "existe": True,
            "path": paths.rel_to_data(mat_path, data_root),
            "contenido": contenido,
            "tiene_preguntas": (
                "## Respuestas a Preguntas del Formulario" in contenido
                or "## Respuestas de Formulario" in contenido
            ),
        }
    return {"existe": False, "path": None, "contenido": "", "tiene_preguntas": False}


@app.post("/api/ofertas/{oferta_id}/responder-preguntas")
def responder_preguntas_api(
    oferta_id: str,
    body: ResponderPreguntasPayload,
    tenant: TenantContext = Depends(require_writable_tenant),
):
    preguntas_texto = body.preguntas.strip()
    if not preguntas_texto:
        raise HTTPException(status_code=400, detail="Ingresa al menos una pregunta a responder")
    data_root = _tenant_data_dir(tenant)
    try:
        resultado = asistente_postulacion.responder_preguntas_oferta(
            oferta_id_o_slug=oferta_id,
            preguntas_raw=preguntas_texto,
            idioma=body.idioma or "auto",
            guardar=body.guardar,
            data_root=data_root,
            tenant_id=tenant.tenant_id,
        )
        if not resultado.get("ok"):
            raise HTTPException(status_code=400, detail=resultado.get("error", "Error procesando preguntas"))
        return resultado
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Error en asistente de postulación: {exc}")


@app.get("/api/ofertas/{oferta_id}/grafo")
def oferta_grafo(oferta_id: str, tenant: TenantContext = Depends(get_current_tenant)):
    """Consulta Neo4j GraphRAG aislado estrictamente por `tenant_id`."""
    scoped_oid = f"oferta:{oferta_id}" if tenant.tenant_id == "default" else f"{tenant.tenant_id}:oferta:{oferta_id}"
    try:
        driver = _neo4j_driver()
        if driver:
            with driver.session() as session:
                logros = [
                    dict(r)
                    for r in session.run(
                        """
                        MATCH (o:Oferta {id: $oid})-[:REQUIERE_SKILL]->(s:Skill)<-[:DEMUESTRA_SKILL]-(l:Logro)
                        WHERE coalesce(o.tenant_id, 'default') = $tid
                          AND coalesce(s.tenant_id, 'default') = $tid
                          AND coalesce(l.tenant_id, 'default') = $tid
                        RETURN l.id AS id, l.titulo AS titulo, l.ahorro AS ahorro,
                               l.angulo AS angulo, collect(DISTINCT s.nombre) AS skills_match
                        ORDER BY size(skills_match) DESC LIMIT 6
                        """,
                        oid=scoped_oid,
                        tid=tenant.tenant_id,
                    )
                ]
                faltantes = [
                    r["skill"]
                    for r in session.run(
                        """
                        MATCH (o:Oferta {id: $oid})-[:REQUIERE_SKILL]->(s:Skill)
                        WHERE coalesce(o.tenant_id, 'default') = $tid
                          AND coalesce(s.tenant_id, 'default') = $tid
                          AND NOT (:Logro {tenant_id: $tid})-[:DEMUESTRA_SKILL]->(s)
                        RETURN DISTINCT s.nombre AS skill LIMIT 10
                        """,
                        oid=scoped_oid,
                        tid=tenant.tenant_id,
                    )
                ]
            driver.close()
            if logros or faltantes:
                return {"source": "neo4j", "logros": logros, "skills_sin_logro": faltantes}
    except Exception:
        pass

    ofertas = listar_ofertas(tenant=tenant)
    actual = next((o for o in ofertas if o["id"] == oferta_id), None)
    if not actual:
        return {"source": "none", "logros": [], "skills_sin_logro": []}
    texto = f"{actual.get('cargo', '')} {' '.join(actual.get('keywords') or [])} {actual.get('notas', '')}"
    with _tenant_scope(tenant):
        logros_local = evaluador_ia.consultar_grafo_contexto(texto, angulo=actual.get("angulo"))
    return {
        "source": "graphrag-text",
        "logros": logros_local,
        "skills_sin_logro": [],
    }


@app.get("/api/grafo/stats")
def grafo_stats(tenant: TenantContext = Depends(get_current_tenant)):
    try:
        driver = _neo4j_driver()
        if driver:
            with driver.session() as session:
                n_nodes = session.run(
                    "MATCH (n:Entity) WHERE coalesce(n.tenant_id, 'default') = $tid RETURN count(n) AS c",
                    tid=tenant.tenant_id,
                ).single()["c"]
                n_rels = session.run(
                    "MATCH (a:Entity)-[r]->(b:Entity) WHERE coalesce(a.tenant_id, 'default') = $tid RETURN count(r) AS c",
                    tid=tenant.tenant_id,
                ).single()["c"]
                top_cubiertos = [
                    {"skill": r["skill"], "demanda": r["demanda"]}
                    for r in session.run(
                        """
                        MATCH (o:Oferta)-[:REQUIERE_SKILL]->(s:Skill)<-[:DEMUESTRA_SKILL]-(l:Logro)
                        WHERE coalesce(o.tenant_id, 'default') = $tid
                          AND coalesce(l.tenant_id, 'default') = $tid
                        RETURN s.nombre AS skill, count(DISTINCT o) AS demanda
                        ORDER BY demanda DESC LIMIT 8
                        """,
                        tid=tenant.tenant_id,
                    )
                ]
                top_brechas = [
                    {"skill": r["skill"], "demanda": r["demanda"]}
                    for r in session.run(
                        """
                        MATCH (o:Oferta)-[:REQUIERE_SKILL]->(s:Skill)
                        WHERE coalesce(o.tenant_id, 'default') = $tid
                          AND NOT (:Logro {tenant_id: $tid})-[:DEMUESTRA_SKILL]->(s)
                        RETURN s.nombre AS skill, count(DISTINCT o) AS demanda
                        ORDER BY demanda DESC LIMIT 8
                        """,
                        tid=tenant.tenant_id,
                    )
                ]
            driver.close()
            return {
                "source": "neo4j",
                "nodos": n_nodes,
                "aristas": n_rels,
                "top_cubiertos": top_cubiertos,
                "top_brechas": top_brechas,
            }
    except Exception:
        pass

    grafo_path = _tenant_data_dir(tenant) / "postulaciones" / "grafo_conocimiento.json"
    if grafo_path.exists():
        data = json.loads(grafo_path.read_text(encoding="utf-8"))
        top_b = [{"skill": b["brecha"], "demanda": b["frecuencia"]} for b in (data.get("radar_brechas") or [])[:8]]
        return {
            "source": "json",
            "nodos": data.get("total_nodos", 0),
            "aristas": data.get("total_aristas", 0),
            "top_cubiertos": [],
            "top_brechas": top_b,
        }
    return {"source": "none", "nodos": 0, "aristas": 0, "top_cubiertos": [], "top_brechas": []}


@app.post("/api/analizar-url")
def analizar_url(body: AnalizarUrlPayload, tenant: TenantContext = Depends(require_writable_tenant)):
    url = body.url.strip()
    if not url.startswith(("http://", "https://")):
        raise HTTPException(status_code=400, detail="Ingresa una URL válida (http:// o https://)")
    data_root = _tenant_data_dir(tenant)
    try:
        with _tenant_scope(tenant):
            oferta = evaluador_ia.descargar_oferta_url(url)
            ev = evaluador_ia.evaluar_oferta(oferta)
            guardado = None
            if body.guardar:
                fpath, oid = evaluador_ia.guardar_ficha_evaluada(oferta, ev, data_root=data_root)
                guardado = {"path": paths.rel_to_data(fpath, data_root) if fpath else None, "id": oid}
        if body.guardar:
            _run_py("estado.py", "sincronizar", tenant=tenant)
            _sync_dbs_best_effort(tenant=tenant)
        return {
            "ok": True,
            "oferta": {k: v for k, v in oferta.items() if k != "descripcion"},
            "evaluacion": ev,
            "guardado": guardado,
        }
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Error analizando URL: {exc}")


@app.post("/api/sync")
def sync_all(tenant: TenantContext = Depends(require_writable_tenant)):
    res_estado = _run_py("estado.py", "sincronizar", tenant=tenant)
    res_db = _run_py("db_sync.py", "--all", tenant=tenant)
    return {
        "ok": res_estado.returncode == 0,
        "estado": res_estado.stdout,
        "db": res_db.stdout + res_db.stderr,
    }


@app.post("/api/estado/reparar")
def reparar_estado_api(tenant: TenantContext = Depends(require_writable_tenant)):
    """Rescata archivos huérfanos, normaliza rutas legacy y regenera CVs faltantes de ofertas activas."""
    res_rep = _run_py("estado.py", "reparar", tenant=tenant)
    res_db = _run_py("db_sync.py", "--all", tenant=tenant)
    return {
        "ok": res_rep.returncode == 0,
        "output": (res_rep.stdout or "") + (res_rep.stderr or ""),
        "db": (res_db.stdout or "") + (res_db.stderr or ""),
    }


@app.post("/api/verificar-links")
def verificar_links_api(tenant: TenantContext = Depends(require_writable_tenant)):
    res_ver = _run_py("estado.py", "verificar-links", "--auto-descartar", "--limit", "100", tenant=tenant)
    res_sync = _run_py("estado.py", "sincronizar", tenant=tenant)
    _sync_dbs_best_effort(tenant=tenant)
    return {
        "ok": res_ver.returncode == 0,
        "output": (res_ver.stdout or "") + (res_ver.stderr or ""),
        "sync": res_sync.stdout,
    }


# --------------------------------------------------- Fuentes & Portales (Chile + Remoto)
@app.get("/api/fuentes")
def obtener_fuentes_api(tenant: TenantContext = Depends(get_current_tenant)):
    data_root = _hydrate_tenant_if_needed(tenant)
    with _tenant_scope(tenant):
        catalogo = rastrear_ats.cargar_catalogo()
        fuentes_base = rastrear_ats.obtener_catalogo_fuentes_base()

    ef_path = data_root / "postulaciones" / "estado-fuentes.json"
    ultima_corrida = None
    errores_ats: list[str] = []
    if ef_path.is_file():
        try:
            tele = json.loads(ef_path.read_text(encoding="utf-8"))
            ultima_corrida = tele.get("ultima_corrida")
            errores_ats = tele.get("errores_ats") or []
            saved_map = {f["id"]: f for f in (tele.get("fuentes") or []) if isinstance(f, dict) and f.get("id")}
            for f in fuentes_base:
                sv = saved_map.get(f["id"])
                if sv:
                    for k in ("capturadas_brutas", "pasaron_filtro", "latencia_ms", "ultimo_error", "ultima_corrida"):
                        if k in sv:
                            f[k] = sv[k]
                    if sv.get("estado") in ("ok", "aviso") and f["estado"] != "requiere_api_key_opcional":
                        f["estado"] = sv["estado"]
        except Exception:
            pass

    ofertas = listar_ofertas(tenant=tenant)
    activas = [o for o in ofertas if o.get("estado") not in ("descartada", "rechazada", "sin_respuesta")]
    por_portal = Counter(str(o.get("portal") or "Otro") for o in activas)
    por_region = Counter(_clasificar_region_oferta(o) for o in activas)

    ats_keys = ("buk", "teamtailor", "greenhouse", "ashby", "lever", "smartrecruiters", "breezy", "workable", "recruitee", "rippling", "pinpoint")
    empresas_por_ats = {k: list(catalogo.get(k) or []) for k in ats_keys}

    return {
        "ultima_corrida": ultima_corrida,
        "errores_ats": errores_ats,
        "fuentes": fuentes_base,
        "ofertas_activas_por_portal": [{"portal": p, "activas": c} for p, c in por_portal.most_common(20)],
        "ofertas_activas_por_region": dict(por_region),
        "empresas_por_ats": empresas_por_ats,
        "total_empresas_ats": sum(len(v) for v in empresas_por_ats.values()),
    }


@app.post("/api/fuentes/empresa")
def agregar_fuente_empresa_api(
    body: AgregarFuentePayload,
    tenant: TenantContext = Depends(require_writable_tenant),
):
    with _tenant_scope(tenant):
        if body.url and body.url.strip():
            ats, slug = rastrear_ats.descubrir_desde_url(body.url.strip())
            if not ats or not slug:
                raise HTTPException(
                    status_code=400,
                    detail="No se reconoció el ATS en la URL. Soporta BUK (.buk.cl), Teamtailor, Greenhouse, Ashby, Lever, Workable, Recruitee, Rippling y Pinpoint.",
                )
            return {"ok": True, "ats": ats, "slug": slug}
        if body.ats and body.slug:
            ats_clean = body.ats.strip().lower()
            slug_clean = re.sub(r"[^a-z0-9_-]", "", body.slug.strip().lower())
            if not slug_clean:
                raise HTTPException(status_code=400, detail="Slug de empresa inválido")
            added = rastrear_ats.agregar_empresa(ats_clean, slug_clean)
            return {"ok": True, "ats": ats_clean, "slug": slug_clean, "nueva": added}
    raise HTTPException(status_code=400, detail="Indica una URL de portal ATS o el par (ats, slug).")


# --------------------------------------------------- Espejo Crítico (Chat Multi-Turno)
@app.get("/api/espejo/contexto")
def espejo_contexto_api(
    oferta_id: str | None = None,
    rol_objetivo: str | None = None,
    tenant: TenantContext = Depends(get_current_tenant),
):
    data_root = _hydrate_tenant_if_needed(tenant)
    with _tenant_scope(tenant):
        ctx = espejo_critico.construir_context_pack(oferta_id=oferta_id, rol_objetivo=rol_objetivo, data_root=data_root)
        prov = evaluador_ia.detectar_proveedor_ia(rol="espejo-critico")
    return {
        "candidato": ctx["candidato"]["nombre"],
        "titular": ctx["candidato"]["titular"],
        "embudo": ctx["embudo"],
        "top_fortalezas": ctx["top_fortalezas_mercado"][:8],
        "top_brechas": ctx["top_brechas_mercado"][:8],
        "oferta_anclada": ctx["oferta_anclada"],
        "proveedor": prov,
        "lentes": espejo_critico.LENTES,
    }


@app.get("/api/espejo/sesiones")
def espejo_sesiones_api(tenant: TenantContext = Depends(get_current_tenant)):
    data_root = _tenant_data_dir(tenant)
    return {"sesiones": espejo_critico.listar_sesiones(data_root)}


@app.post("/api/espejo/chat")
def espejo_chat_api(
    body: EspejoChatPayload,
    tenant: TenantContext = Depends(require_writable_tenant),
):
    data_root = _tenant_data_dir(tenant)
    try:
        return espejo_critico.conversar(
            mensaje=body.mensaje,
            sesion_id=body.sesion_id,
            lente=body.lente,
            oferta_id=body.oferta_id,
            rol_objetivo=body.rol_objetivo,
            guardar=True,
            data_root=data_root,
            tenant_id=tenant.tenant_id,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Error en Espejo Crítico: {exc}")


@app.delete("/api/espejo/sesiones/{sesion_id}")
def espejo_eliminar_sesion_api(
    sesion_id: str,
    tenant: TenantContext = Depends(require_writable_tenant),
):
    data_root = _tenant_data_dir(tenant)
    if not espejo_critico.eliminar_sesion(sesion_id, data_root):
        raise HTTPException(status_code=404, detail="Sesión no encontrada")
    return {"ok": True}


# --------------------------------------------------- Pipeline Multi-Tenant
@app.post("/api/pipeline/run")
def run_pipeline(body: PipelinePayload, tenant: TenantContext = Depends(require_writable_tenant)):
    p_lock, p_state = _get_tenant_pipeline(tenant.tenant_id)
    if p_state["running"]:
        raise HTTPException(status_code=409, detail="Tu pipeline ya está corriendo")

    tenant_dir = str(_tenant_data_dir(tenant))
    tenant_id = tenant.tenant_id

    def _log(line: str):
        p_state["logs"].append(line)
        if len(p_state["logs"]) > 250:
            p_state["logs"] = p_state["logs"][-250:]

    def _stream_cmd(cmd: list[str]) -> int:
        env = os.environ.copy()
        env["CAREER_DATA_DIR"] = tenant_dir
        env["CAREER_TENANT_ID"] = tenant_id
        proc = subprocess.Popen(
            cmd,
            cwd=ROOT,
            env=env,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            bufsize=1,
        )
        assert proc.stdout is not None
        for line in proc.stdout:
            _log(line.rstrip())
        return proc.wait()

    def _worker():
        with p_lock:
            p_state["running"] = True
            p_state["logs"] = []
            try:
                rc = 0
                if not body.sin_busqueda:
                    cmd = [
                        sys.executable,
                        str(ROOT / "scripts" / "rastrear_ats.py"),
                        "--buscar",
                        "--crear-ofertas",
                        "--max-eval",
                        str(body.max_eval),
                    ]
                    if body.foco:
                        cmd.extend(["--foco", body.foco])
                    _log("▶ Etapa 1: Rastreo híbrido Chile/Remoto + Triaje IA + Evaluación GraphRAG...")
                    rc = _stream_cmd(cmd)

                _log("▶ Etapa 2: Verificando disponibilidad real de vacantes activas...")
                _stream_cmd([sys.executable, str(ROOT / "scripts" / "estado.py"), "verificar-links", "--auto-descartar", "--limit", "100"])

                _log("▶ Etapa 3: Reparando rutas/CVs activos y sincronizando estado canónico, Postgres y Neo4j...")
                _stream_cmd([sys.executable, str(ROOT / "scripts" / "estado.py"), "reparar"])
                _stream_cmd([sys.executable, str(ROOT / "scripts" / "db_sync.py"), "--all"])
                p_state["last_exit"] = rc
                _log("✓ Corrida finalizada.")
            finally:
                p_state["running"] = False

    threading.Thread(target=_worker, daemon=True).start()
    return {"started": True}


@app.get("/api/pipeline/status")
def pipeline_status(tenant: TenantContext = Depends(get_current_tenant)):
    _, p_state = _get_tenant_pipeline(tenant.tenant_id)
    return p_state


@app.get("/api/files/{rel_path:path}")
def serve_file(rel_path: str, tenant: TenantContext = Depends(get_current_tenant)):
    data_root = _tenant_data_dir(tenant)
    clean_rel = paths.strip_legacy_tenant_prefix(rel_path)
    target = (data_root / clean_rel).resolve()
    allowed_roots = [
        (data_root / "cvs-generados").resolve(),
        (data_root / "ofertas").resolve(),
        (data_root / "perfil" / "documentos").resolve(),
        (data_root / "postulaciones" / "material").resolve(),
        (data_root / "entrevistas").resolve(),
    ]
    if not any(target.is_relative_to(base) for base in allowed_roots):
        raise HTTPException(status_code=404, detail="Archivo no disponible")

    if not target.is_file():
        s3_store.download_tenant_file(clean_rel, data_root=data_root, tenant_id=tenant.tenant_id)

    if target.suffix.lower() == ".pdf" and not target.is_file():
        md_sibling = target.with_suffix(".md")
        if not md_sibling.is_file():
            s3_store.download_tenant_file(
                paths.rel_to_data(md_sibling, data_root),
                data_root=data_root,
                tenant_id=tenant.tenant_id,
            )
        if md_sibling.is_file():
            render_script = ROOT / ".agents" / "skills" / "adaptador-cv" / "scripts" / "render_cv.py"
            subprocess.run(
                [sys.executable, str(render_script), str(md_sibling)],
                cwd=ROOT,
                env=paths.tenant_env(data_root, tenant.tenant_id),
                capture_output=True,
            )
            if target.is_file():
                s3_store.upload_tenant_file(target, data_root=data_root, tenant_id=tenant.tenant_id)
        if not target.is_file() and target.with_suffix(".html").is_file():
            return FileResponse(target.with_suffix(".html"))

    if not target.is_file():
        raise HTTPException(status_code=404, detail="Archivo no disponible")
    return FileResponse(target)


@app.get("/api/config/ia")
def get_config_ia(tenant: TenantContext = Depends(get_current_tenant)):
    data_root = _hydrate_tenant_if_needed(tenant)
    with _tenant_scope(tenant):
        prov = evaluador_ia.detectar_proveedor_ia()
        roles_cfg = evaluador_ia.obtener_roles_config()
        roles_efectivos = {k: evaluador_ia.detectar_proveedor_ia(rol=k) for k in roles_cfg}
        return {
            "activo": prov,
            "AI_PROVIDER": evaluador_ia.obtener_valor_config("AI_PROVIDER", ""),
            "OPENROUTER_API_KEY": _mask_key(evaluador_ia.obtener_valor_config("OPENROUTER_API_KEY")),
            "OPENROUTER_MODEL": evaluador_ia.obtener_valor_config("OPENROUTER_MODEL", "google/gemini-2.5-flash"),
            "GEMINI_API_KEY": _mask_key(evaluador_ia.obtener_valor_config("GEMINI_API_KEY")),
            "GEMINI_MODEL": evaluador_ia.obtener_valor_config("GEMINI_MODEL", "gemini-2.5-flash"),
            "ANTHROPIC_API_KEY": _mask_key(evaluador_ia.obtener_valor_config("ANTHROPIC_API_KEY")),
            "ANTHROPIC_MODEL": evaluador_ia.obtener_valor_config("ANTHROPIC_MODEL", "claude-sonnet-4-5"),
            "OPENAI_API_KEY": _mask_key(evaluador_ia.obtener_valor_config("OPENAI_API_KEY")),
            "OPENAI_MODEL": evaluador_ia.obtener_valor_config("OPENAI_MODEL", "gpt-4o-mini"),
            "OLLAMA_URL": evaluador_ia.obtener_valor_config("OLLAMA_URL", ""),
            "OLLAMA_MODEL": evaluador_ia.obtener_valor_config("OLLAMA_MODEL", "qwen2.5:7b"),
            "SERPER_API_KEY": _mask_key(evaluador_ia.obtener_valor_config("SERPER_API_KEY")),
            "TAVILY_API_KEY": _mask_key(evaluador_ia.obtener_valor_config("TAVILY_API_KEY")),
            "JOOBLE_API_KEY": _mask_key(evaluador_ia.obtener_valor_config("JOOBLE_API_KEY")),
            "roles": roles_cfg,
            "roles_efectivos": roles_efectivos,
            "has_perfil": (data_root / "perfil" / "perfil-maestro.md").is_file(),
            "has_preferencias": (data_root / "perfil" / "preferencias.md").is_file(),
        }


@app.post("/api/config/ia")
def save_config_ia(body: ConfigIAPayload, tenant: TenantContext = Depends(require_writable_tenant)):
    with _tenant_scope(tenant):
        evaluador_ia.guardar_config_ia_local(body.model_dump(exclude_none=True))
        roles_cfg = evaluador_ia.obtener_roles_config()
        return {
            "ok": True,
            "activo": evaluador_ia.detectar_proveedor_ia(),
            "roles_efectivos": {k: evaluador_ia.detectar_proveedor_ia(rol=k) for k in roles_cfg},
        }


@app.post("/api/config/ia/test")
def test_config_ia(rol: str | None = None, tenant: TenantContext = Depends(require_writable_tenant)):
    with _tenant_scope(tenant):
        return evaluador_ia.probar_conexion_ia(rol=rol)


# ------------------------------------------- Onboarding, Perfil & Documentos
@app.get("/api/perfil")
def get_perfil(tenant: TenantContext = Depends(get_current_tenant)):
    _hydrate_tenant_if_needed(tenant)
    with _tenant_scope(tenant):
        perfil = perfil_builder.cargar_perfil_estructurado()
        docs = perfil_builder.listar_documentos()
        historicas = perfil_builder.detectar_fuentes_historicas()
        completitud = perfil_builder.calcular_completitud(perfil, docs)
        pmd_path = perfil_builder.PERFIL_MD_PATH
        prmd_path = perfil_builder.PREF_MD_PATH
        perfil_md = pmd_path.read_text(encoding="utf-8", errors="ignore") if pmd_path.is_file() else ""
        pref_md = prmd_path.read_text(encoding="utf-8", errors="ignore") if prmd_path.is_file() else ""
        return {
            "perfil": perfil,
            "documentos": docs,
            "fuentes_historicas": historicas,
            "completitud": completitud,
            "has_perfil_md": pmd_path.is_file(),
            "has_preferencias_md": prmd_path.is_file(),
            "perfil_md": perfil_md,
            "preferencias_md": pref_md,
        }


@app.post("/api/perfil/documentos")
async def upload_documentos_perfil(
    files: list[UploadFile] = File(...),
    categoria: str = Form("auto"),
    usar_como_cv_base: bool = Form(False),
    tenant: TenantContext = Depends(require_writable_tenant),
):
    guardados = []
    errores = []
    for f in files:
        content = await f.read()
        with _tenant_scope(tenant):
            try:
                entry = perfil_builder.guardar_documento(
                    content=content,
                    filename=f.filename or "documento.txt",
                    categoria=categoria,
                    usar_como_cv_base=usar_como_cv_base and len(guardados) == 0,
                )
                guardados.append(entry)
            except Exception as exc:
                errores.append({"archivo": f.filename, "error": str(exc)})
    if not guardados and errores:
        raise HTTPException(status_code=400, detail=errores[0]["error"])
    return {"ok": True, "documentos": guardados, "errores": errores}


@app.delete("/api/perfil/documentos/{doc_id}")
def delete_documento_perfil(doc_id: str, tenant: TenantContext = Depends(require_writable_tenant)):
    with _tenant_scope(tenant):
        if not perfil_builder.eliminar_documento(doc_id):
            raise HTTPException(status_code=404, detail="Documento no encontrado")
    return {"ok": True}


@app.post("/api/perfil/documentos/{doc_id}/usar-cv-base")
def set_documento_cv_base(doc_id: str, tenant: TenantContext = Depends(require_writable_tenant)):
    with _tenant_scope(tenant):
        try:
            cv_base = perfil_builder.activar_documento_como_cv_base(doc_id)
            return {"ok": True, "cv_base": cv_base}
        except FileNotFoundError as exc:
            raise HTTPException(status_code=404, detail=str(exc))


@app.post("/api/perfil/url")
def importar_url_perfil(body: PerfilUrlPayload, tenant: TenantContext = Depends(require_writable_tenant)):
    with _tenant_scope(tenant):
        try:
            res = perfil_builder.importar_url_perfil(body.url, tipo=body.tipo)
            return {"ok": True, **res}
        except ValueError as exc:
            raise HTTPException(status_code=400, detail=str(exc))
        except Exception as exc:
            raise HTTPException(status_code=500, detail=f"Error importando URL: {exc}")


@app.post("/api/perfil/guardar")
def guardar_perfil(body: PerfilGuardarPayload, tenant: TenantContext = Depends(require_writable_tenant)):
    with _tenant_scope(tenant):
        actual = perfil_builder.cargar_perfil_estructurado()
        updates = body.model_dump(exclude_none=True)
        merged = perfil_builder.guardar_perfil_estructurado({**actual, **updates}, regenerar_md=True)
        comp = perfil_builder.calcular_completitud(merged)
    _run_py("grafo.py", "--construir", tenant=tenant)
    _sync_dbs_best_effort(tenant=tenant)
    return {"ok": True, "perfil": merged, "completitud": comp}


@app.post("/api/perfil/sintetizar")
def sintetizar_perfil(tenant: TenantContext = Depends(require_writable_tenant)):
    try:
        with _tenant_scope(tenant):
            res = perfil_builder.sintetizar_perfil_con_ia()
            comp = perfil_builder.calcular_completitud(res["perfil"])
        _run_py("grafo.py", "--construir", tenant=tenant)
        _sync_dbs_best_effort(tenant=tenant)
        return {"ok": True, **res, "completitud": comp}
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Error sintetizando perfil: {exc}")


@app.post("/api/perfil/generar-cv-base")
def generar_cv_base(body: GenerarCvBasePayload, tenant: TenantContext = Depends(require_writable_tenant)):
    args = ["ensamblar_cv.py", "--base", "--idioma", body.idioma, "--angulo", body.angulo]
    if body.usar_ia:
        args.append("--usar-ia")
    res = _run_py(*args, tenant=tenant)
    if res.returncode != 0:
        raise HTTPException(status_code=400, detail=res.stderr or res.stdout)
    with _tenant_scope(tenant):
        perfil = perfil_builder.cargar_perfil_estructurado()
    return {"ok": True, "cv_base": perfil.get("cv_base"), "stdout": res.stdout}


@app.post("/api/perfil/markdown")
def guardar_perfil_markdown(body: PerfilMarkdownPayload, tenant: TenantContext = Depends(require_writable_tenant)):
    with _tenant_scope(tenant):
        pdir = perfil_builder.PERFIL_DIR
        pdir.mkdir(parents=True, exist_ok=True)
        if body.perfil_md is not None:
            perfil_builder.PERFIL_MD_PATH.write_text(body.perfil_md, encoding="utf-8")
        if body.preferencias_md is not None:
            perfil_builder.PREF_MD_PATH.write_text(body.preferencias_md, encoding="utf-8")
    _run_py("grafo.py", "--construir", tenant=tenant)
    _sync_dbs_best_effort(tenant=tenant)
    return {"ok": True}
