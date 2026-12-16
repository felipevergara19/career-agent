#!/usr/bin/env python3
"""Sincronizador Multi-Tenant de estado hacia PostgreSQL (con RLS) y Neo4j (GraphRAG).

Lee el estado canónico generado por `estado.py` y `grafo.py` dentro de `CAREER_DATA_DIR`
y lo persiste aislado por `CAREER_TENANT_ID` en PostgreSQL y Neo4j.
"""

from __future__ import annotations

import argparse
import base64
import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path

sys.modules.setdefault("db_sync", sys.modules[__name__])
sys.modules.setdefault("scripts.db_sync", sys.modules[__name__])

import yaml

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import paths  # noqa: E402
import s3_store  # noqa: E402

ROOT = paths.CODE_ROOT


def _parse_neo4j_auth(raw: str) -> tuple[str, str]:
    if "/" in raw:
        user, pwd = raw.split("/", 1)
        return user, pwd
    return "neo4j", raw


def _leer_extras_frontmatter(rel_archivo: str | None, data_root: Path) -> dict:
    if not rel_archivo:
        return {}
    try:
        p = paths.resolve_in_data(rel_archivo, data_root)
    except ValueError:
        return {}
    if not p.is_file():
        return {}
    txt = p.read_text(encoding="utf-8", errors="ignore")
    if not txt.startswith("---"):
        return {}
    partes = txt.split("---", 2)
    if len(partes) < 3:
        return {}
    try:
        fm = yaml.safe_load(partes[1]) or {}
        return {
            "desglose": fm.get("desglose") or {},
            "logros_grafo": fm.get("logros_grafo") or [],
            "resumen_ia": fm.get("resumen_ia") or "",
            "evaluado_por": fm.get("evaluado_por") or "",
            "cuerpo_md": partes[2].strip(),
        }
    except Exception:
        return {}


def _fernet_instance():
    from cryptography.fernet import Fernet

    secret = os.environ.get("IA_CONFIG_KEY") or os.environ.get("DATABASE_URL") or "career-agent-local-dev-key"
    digest = hashlib.sha256(secret.encode("utf-8")).digest()
    return Fernet(base64.urlsafe_b64encode(digest))


def _ensure_schema(cur) -> None:
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS ofertas (
            id TEXT PRIMARY KEY,
            empresa TEXT NOT NULL,
            cargo TEXT NOT NULL,
            url TEXT,
            portal TEXT,
            fecha_captura TEXT,
            modalidad TEXT,
            idioma TEXT,
            salario TEXT,
            match_score INTEGER,
            prioridad TEXT,
            estado TEXT NOT NULL,
            angulo TEXT,
            cv TEXT,
            motivo_descarte TEXT,
            keywords JSONB DEFAULT '[]'::jsonb,
            brechas JSONB DEFAULT '[]'::jsonb,
            desglose JSONB DEFAULT '{}'::jsonb,
            logros_grafo JSONB DEFAULT '[]'::jsonb,
            resumen_ia TEXT DEFAULT '',
            evaluado_por TEXT DEFAULT '',
            cuerpo_md TEXT DEFAULT '',
            notas TEXT,
            fecha_postulacion TEXT,
            actualizado TEXT,
            updated_at TIMESTAMPTZ DEFAULT NOW()
        );
        ALTER TABLE ofertas ADD COLUMN IF NOT EXISTS tenant_id TEXT NOT NULL DEFAULT 'default';
        ALTER TABLE ofertas ADD COLUMN IF NOT EXISTS desglose JSONB DEFAULT '{}'::jsonb;
        ALTER TABLE ofertas ADD COLUMN IF NOT EXISTS logros_grafo JSONB DEFAULT '[]'::jsonb;
        ALTER TABLE ofertas ADD COLUMN IF NOT EXISTS resumen_ia TEXT DEFAULT '';
        ALTER TABLE ofertas ADD COLUMN IF NOT EXISTS evaluado_por TEXT DEFAULT '';
        ALTER TABLE ofertas ADD COLUMN IF NOT EXISTS cuerpo_md TEXT DEFAULT '';
        DO $$
        BEGIN
            IF EXISTS (
                SELECT 1 FROM pg_constraint
                WHERE conname = 'ofertas_pkey' AND conrelid = 'ofertas'::regclass
                AND array_length(conkey, 1) = 1
            ) THEN
                ALTER TABLE ofertas DROP CONSTRAINT ofertas_pkey;
                ALTER TABLE ofertas ADD PRIMARY KEY (tenant_id, id);
            END IF;
        END$$;
        ALTER TABLE ofertas ENABLE ROW LEVEL SECURITY;
        DROP POLICY IF EXISTS tenant_isolation ON ofertas;
        CREATE POLICY tenant_isolation ON ofertas
            USING (tenant_id = COALESCE(NULLIF(current_setting('app.current_tenant', true), ''), 'default'));

        CREATE TABLE IF NOT EXISTS pipeline_runs (
            id SERIAL PRIMARY KEY,
            tenant_id TEXT NOT NULL DEFAULT 'default',
            comando TEXT NOT NULL,
            estado TEXT NOT NULL,
            detalle TEXT,
            created_at TIMESTAMPTZ DEFAULT NOW()
        );
        ALTER TABLE pipeline_runs ADD COLUMN IF NOT EXISTS tenant_id TEXT NOT NULL DEFAULT 'default';
        ALTER TABLE pipeline_runs ENABLE ROW LEVEL SECURITY;
        DROP POLICY IF EXISTS tenant_isolation_runs ON pipeline_runs;
        CREATE POLICY tenant_isolation_runs ON pipeline_runs
            USING (tenant_id = COALESCE(NULLIF(current_setting('app.current_tenant', true), ''), 'default'));

        CREATE TABLE IF NOT EXISTS perfil_usuario (
            id TEXT PRIMARY KEY,
            tenant_id TEXT NOT NULL DEFAULT 'default',
            nombre TEXT,
            titular TEXT,
            datos JSONB DEFAULT '{}'::jsonb,
            perfil_md TEXT DEFAULT '',
            preferencias_md TEXT DEFAULT '',
            updated_at TIMESTAMPTZ DEFAULT NOW()
        );
        ALTER TABLE perfil_usuario ADD COLUMN IF NOT EXISTS tenant_id TEXT NOT NULL DEFAULT 'default';
        ALTER TABLE perfil_usuario ADD COLUMN IF NOT EXISTS perfil_md TEXT DEFAULT '';
        ALTER TABLE perfil_usuario ADD COLUMN IF NOT EXISTS preferencias_md TEXT DEFAULT '';
        ALTER TABLE perfil_usuario ENABLE ROW LEVEL SECURITY;
        DROP POLICY IF EXISTS tenant_isolation_perfil ON perfil_usuario;
        CREATE POLICY tenant_isolation_perfil ON perfil_usuario
            USING (tenant_id = COALESCE(NULLIF(current_setting('app.current_tenant', true), ''), 'default'));

        CREATE TABLE IF NOT EXISTS conversaciones_espejo (
            id TEXT PRIMARY KEY,
            tenant_id TEXT NOT NULL DEFAULT 'default',
            datos JSONB NOT NULL,
            updated_at TIMESTAMPTZ DEFAULT NOW()
        );
        ALTER TABLE conversaciones_espejo ENABLE ROW LEVEL SECURITY;
        DROP POLICY IF EXISTS tenant_isolation_espejo ON conversaciones_espejo;
        CREATE POLICY tenant_isolation_espejo ON conversaciones_espejo
            USING (tenant_id = COALESCE(NULLIF(current_setting('app.current_tenant', true), ''), 'default'));

        CREATE TABLE IF NOT EXISTS grafo_snapshots (
            tenant_id TEXT PRIMARY KEY,
            datos JSONB NOT NULL,
            total_nodos INTEGER DEFAULT 0,
            total_aristas INTEGER DEFAULT 0,
            updated_at TIMESTAMPTZ DEFAULT NOW()
        );
        ALTER TABLE grafo_snapshots ENABLE ROW LEVEL SECURITY;
        DROP POLICY IF EXISTS tenant_isolation_grafo ON grafo_snapshots;
        CREATE POLICY tenant_isolation_grafo ON grafo_snapshots
            USING (tenant_id = COALESCE(NULLIF(current_setting('app.current_tenant', true), ''), 'default'));

        CREATE TABLE IF NOT EXISTS config_ia_usuario (
            tenant_id TEXT PRIMARY KEY,
            payload_cifrado TEXT NOT NULL,
            updated_at TIMESTAMPTZ DEFAULT NOW()
        );
        ALTER TABLE config_ia_usuario ENABLE ROW LEVEL SECURITY;
        DROP POLICY IF EXISTS tenant_isolation_config_ia ON config_ia_usuario;
        CREATE POLICY tenant_isolation_config_ia ON config_ia_usuario
            USING (tenant_id = COALESCE(NULLIF(current_setting('app.current_tenant', true), ''), 'default'));

        CREATE TABLE IF NOT EXISTS empresas_target_usuario (
            tenant_id TEXT PRIMARY KEY,
            contenido_yaml TEXT NOT NULL,
            updated_at TIMESTAMPTZ DEFAULT NOW()
        );
        ALTER TABLE empresas_target_usuario ENABLE ROW LEVEL SECURITY;
        DROP POLICY IF EXISTS tenant_isolation_empresas ON empresas_target_usuario;
        CREATE POLICY tenant_isolation_empresas ON empresas_target_usuario
            USING (tenant_id = COALESCE(NULLIF(current_setting('app.current_tenant', true), ''), 'default'));
        """
    )


def cargar_ofertas_json(data_root: Path | None = None, tenant_id: str | None = None) -> list[dict]:
    droot = paths.get_data_root(data_root)
    tid = paths.get_tenant_id(tenant_id)
    res = subprocess.run(
        [sys.executable, str(ROOT / "scripts" / "estado.py"), "listar", "--json"],
        cwd=ROOT,
        env=paths.tenant_env(droot, tid),
        text=True,
        capture_output=True,
        check=True,
    )
    ofertas = json.loads(res.stdout or "[]")
    for o in ofertas:
        extras = _leer_extras_frontmatter(o.get("archivo"), droot)
        o.update(extras)
    return ofertas


def _upsert_perfil_cur(cur, droot: Path, tid: str) -> bool:
    pdir = paths.perfil_dir(droot)
    sp = pdir / "perfil-estructurado.json"
    pmd = pdir / "perfil-maestro.md"
    prmd = pdir / "preferencias.md"
    if not sp.is_file() and not pmd.is_file():
        return False

    pdata = {}
    if sp.is_file():
        try:
            pdata = json.loads(sp.read_text(encoding="utf-8")) or {}
        except Exception:
            pdata = {}
    perfil_md = pmd.read_text(encoding="utf-8", errors="ignore") if pmd.is_file() else ""
    pref_md = prmd.read_text(encoding="utf-8", errors="ignore") if prmd.is_file() else ""

    cur.execute(
        """
        INSERT INTO perfil_usuario (id, tenant_id, nombre, titular, datos, perfil_md, preferencias_md, updated_at)
        VALUES (%s, %s, %s, %s, %s::jsonb, %s, %s, NOW())
        ON CONFLICT (id) DO UPDATE SET
            tenant_id = EXCLUDED.tenant_id,
            nombre = EXCLUDED.nombre,
            titular = EXCLUDED.titular,
            datos = EXCLUDED.datos,
            perfil_md = CASE WHEN EXCLUDED.perfil_md <> '' THEN EXCLUDED.perfil_md ELSE perfil_usuario.perfil_md END,
            preferencias_md = CASE WHEN EXCLUDED.preferencias_md <> '' THEN EXCLUDED.preferencias_md ELSE perfil_usuario.preferencias_md END,
            updated_at = NOW();
        """,
        (
            f"principal:{tid}",
            tid,
            (pdata.get("datos_personales") or {}).get("nombre") or "",
            pdata.get("titular_principal") or "",
            json.dumps(pdata, ensure_ascii=False),
            perfil_md,
            pref_md,
        ),
    )
    return True


def push_perfil_rds(database_url: str | None, data_root: Path | None = None, tenant_id: str | None = None) -> bool:
    if not database_url:
        return False
    import psycopg

    droot = paths.get_data_root(data_root)
    tid = paths.get_tenant_id(tenant_id)
    try:
        with psycopg.connect(database_url, connect_timeout=3) as conn:
            with conn.cursor() as cur:
                _ensure_schema(cur)
                cur.execute("SELECT set_config('app.current_tenant', %s, true)", (tid,))
                ok = _upsert_perfil_cur(cur, droot, tid)
            conn.commit()
        return ok
    except Exception:
        return False


def push_espejo_sesion_rds(database_url: str | None, tenant_id: str | None, sesion: dict) -> bool:
    if not database_url or not sesion or not sesion.get("id"):
        return False
    import psycopg

    tid = paths.get_tenant_id(tenant_id)
    try:
        with psycopg.connect(database_url, connect_timeout=3) as conn:
            with conn.cursor() as cur:
                _ensure_schema(cur)
                cur.execute("SELECT set_config('app.current_tenant', %s, true)", (tid,))
                cur.execute(
                    """
                    INSERT INTO conversaciones_espejo (id, tenant_id, datos, updated_at)
                    VALUES (%s, %s, %s::jsonb, NOW())
                    ON CONFLICT (id) DO UPDATE SET
                        tenant_id = EXCLUDED.tenant_id,
                        datos = EXCLUDED.datos,
                        updated_at = NOW();
                    """,
                    (sesion["id"], tid, json.dumps(sesion, ensure_ascii=False)),
                )
            conn.commit()
        return True
    except Exception:
        return False


def delete_espejo_sesion_rds(database_url: str | None, tenant_id: str | None, sesion_id: str) -> bool:
    if not database_url or not sesion_id:
        return False
    import psycopg

    tid = paths.get_tenant_id(tenant_id)
    try:
        with psycopg.connect(database_url, connect_timeout=3) as conn:
            with conn.cursor() as cur:
                _ensure_schema(cur)
                cur.execute("SELECT set_config('app.current_tenant', %s, true)", (tid,))
                cur.execute("DELETE FROM conversaciones_espejo WHERE tenant_id = %s AND id = %s", (tid, sesion_id))
            conn.commit()
        return True
    except Exception:
        return False


def save_ai_config_rds(database_url: str | None, tenant_id: str | None, cfg: dict) -> bool:
    if not database_url or not isinstance(cfg, dict):
        return False
    import psycopg

    tid = paths.get_tenant_id(tenant_id)
    try:
        token = _fernet_instance().encrypt(json.dumps(cfg, ensure_ascii=False).encode("utf-8")).decode("utf-8")
        with psycopg.connect(database_url, connect_timeout=3) as conn:
            with conn.cursor() as cur:
                _ensure_schema(cur)
                cur.execute("SELECT set_config('app.current_tenant', %s, true)", (tid,))
                cur.execute(
                    """
                    INSERT INTO config_ia_usuario (tenant_id, payload_cifrado, updated_at)
                    VALUES (%s, %s, NOW())
                    ON CONFLICT (tenant_id) DO UPDATE SET
                        payload_cifrado = EXCLUDED.payload_cifrado,
                        updated_at = NOW();
                    """,
                    (tid, token),
                )
            conn.commit()
        return True
    except Exception:
        return False


def load_ai_config_rds(database_url: str | None, tenant_id: str | None) -> dict | None:
    if not database_url:
        return None
    import psycopg

    tid = paths.get_tenant_id(tenant_id)
    try:
        with psycopg.connect(database_url, connect_timeout=3) as conn:
            with conn.cursor() as cur:
                _ensure_schema(cur)
                cur.execute("SELECT set_config('app.current_tenant', %s, true)", (tid,))
                row = cur.execute(
                    "SELECT payload_cifrado FROM config_ia_usuario WHERE tenant_id = %s",
                    (tid,),
                ).fetchone()
                if not row or not row[0]:
                    return None
                raw = _fernet_instance().decrypt(row[0].encode("utf-8")).decode("utf-8")
                data = json.loads(raw)
                return data if isinstance(data, dict) else None
    except Exception:
        return None


def push_empresas_target_rds(database_url: str | None, data_root: Path | None = None, tenant_id: str | None = None) -> bool:
    if not database_url:
        return False
    import psycopg

    droot = paths.get_data_root(data_root)
    tid = paths.get_tenant_id(tenant_id)
    cat_path = paths.perfil_dir(droot) / "empresas-target.yaml"
    if not cat_path.is_file():
        return False
    try:
        content = cat_path.read_text(encoding="utf-8")
        with psycopg.connect(database_url, connect_timeout=3) as conn:
            with conn.cursor() as cur:
                _ensure_schema(cur)
                cur.execute("SELECT set_config('app.current_tenant', %s, true)", (tid,))
                cur.execute(
                    """
                    INSERT INTO empresas_target_usuario (tenant_id, contenido_yaml, updated_at)
                    VALUES (%s, %s, NOW())
                    ON CONFLICT (tenant_id) DO UPDATE SET
                        contenido_yaml = EXCLUDED.contenido_yaml,
                        updated_at = NOW();
                    """,
                    (tid, content),
                )
            conn.commit()
        return True
    except Exception:
        return False


def push_grafo_snapshot_rds(database_url: str | None, data_root: Path | None = None, tenant_id: str | None = None) -> bool:
    if not database_url:
        return False
    import psycopg

    droot = paths.get_data_root(data_root)
    tid = paths.get_tenant_id(tenant_id)
    gpath = paths.postulaciones_dir(droot) / "grafo_conocimiento.json"
    if not gpath.is_file():
        return False
    try:
        raw_txt = gpath.read_text(encoding="utf-8")
        gdata = json.loads(raw_txt)
        with psycopg.connect(database_url, connect_timeout=3) as conn:
            with conn.cursor() as cur:
                _ensure_schema(cur)
                cur.execute("SELECT set_config('app.current_tenant', %s, true)", (tid,))
                cur.execute(
                    """
                    INSERT INTO grafo_snapshots (tenant_id, datos, total_nodos, total_aristas, updated_at)
                    VALUES (%s, %s::jsonb, %s, %s, NOW())
                    ON CONFLICT (tenant_id) DO UPDATE SET
                        datos = EXCLUDED.datos,
                        total_nodos = EXCLUDED.total_nodos,
                        total_aristas = EXCLUDED.total_aristas,
                        updated_at = NOW();
                    """,
                    (
                        tid,
                        raw_txt,
                        int(gdata.get("total_nodos") or len(gdata.get("nodos") or {})),
                        int(gdata.get("total_aristas") or len(gdata.get("aristas") or [])),
                    ),
                )
            conn.commit()
        return True
    except Exception:
        return False


def _render_oferta_md_from_row(row: dict) -> str:
    oid = row.get("id") or ""
    fecha = str(row.get("fecha_captura") or oid.split("--", 1)[0] or "")[:10]
    fm = {
        "tipo": "oferta",
        "id": oid,
        "legacy_id": None,
        "empresa": row.get("empresa") or "Empresa",
        "cargo": row.get("cargo") or "Rol",
        "url": row.get("url") or "",
        "portal": row.get("portal") or "Web",
        "fecha_captura": fecha,
        "modalidad": row.get("modalidad") or "Por confirmar",
        "idioma": row.get("idioma") or "Inglés (C1)",
        "salario": row.get("salario") or "Sueldo por confirmar",
        "match_score": row.get("match_score"),
        "prioridad": row.get("prioridad") or "media",
        "estado": row.get("estado") or "evaluada",
        "angulo": row.get("angulo") or "devsecops",
        "cv": row.get("cv"),
        "motivo_descarte": row.get("motivo_descarte"),
        "keywords": row.get("keywords") or [],
        "brechas": row.get("brechas") or [],
        "desglose": row.get("desglose") or {},
        "logros_grafo": row.get("logros_grafo") or [],
        "resumen_ia": row.get("resumen_ia") or "",
        "evaluado_por": row.get("evaluado_por") or "",
        "notas": row.get("notas") or "",
        "fecha_postulacion": row.get("fecha_postulacion"),
        "actualizado": str(row.get("actualizado") or fecha),
    }
    yaml_txt = yaml.safe_dump(fm, allow_unicode=True, sort_keys=False).strip()
    cuerpo = (row.get("cuerpo_md") or "").strip()
    if not cuerpo:
        cuerpo = f"# {fm['empresa']} — {fm['cargo']}\n\n- **Portal:** {fm['portal']}\n- **URL:** {fm['url']}\n\n{fm['resumen_ia']}".strip()
    return f"---\n{yaml_txt}\n---\n\n{cuerpo}\n"


def hydrate_tenant_from_postgres(
    database_url: str | None,
    data_root: Path | None = None,
    tenant_id: str | None = None,
    restore_s3: bool = True,
) -> dict[str, int]:
    """Restaura en `DATA_ROOT` el estado completo del tenant desde RDS PostgreSQL (+ S3 si falta en disco)."""
    stats = {"perfil": 0, "ofertas": 0, "espejo": 0, "grafo": 0, "config_ia": 0, "empresas": 0, "s3_files": 0}
    if not database_url:
        return stats
    import psycopg
    from psycopg.rows import dict_row

    droot = paths.get_data_root(data_root)
    tid = paths.get_tenant_id(tenant_id)
    paths.ensure_tenant_dirs(droot)

    with psycopg.connect(database_url, row_factory=dict_row, connect_timeout=3) as conn:
        with conn.cursor() as cur:
            _ensure_schema(cur)
            cur.execute("SELECT set_config('app.current_tenant', %s, true)", (tid,))

            # 1. Perfil
            pdir = paths.perfil_dir(droot)
            sp = pdir / "perfil-estructurado.json"
            pmd = pdir / "perfil-maestro.md"
            prmd = pdir / "preferencias.md"
            if not sp.is_file() or not pmd.is_file():
                row = cur.execute(
                    """
                    SELECT datos, perfil_md, preferencias_md
                    FROM perfil_usuario
                    WHERE tenant_id = %s
                    ORDER BY updated_at DESC
                    LIMIT 1
                    """,
                    (tid,),
                ).fetchone()
                if row:
                    pdata = row.get("datos") if isinstance(row.get("datos"), dict) else {}
                    if pdata and not sp.is_file():
                        sp.write_text(json.dumps(pdata, indent=2, ensure_ascii=False), encoding="utf-8")
                        stats["perfil"] += 1
                    if row.get("perfil_md") and not pmd.is_file():
                        pmd.write_text(row["perfil_md"], encoding="utf-8")
                        stats["perfil"] += 1
                    if row.get("preferencias_md") and not prmd.is_file():
                        prmd.write_text(row["preferencias_md"], encoding="utf-8")
                    if pdata and not pmd.is_file():
                        try:
                            import perfil_builder

                            with paths.tenant_scope(droot, tid):
                                pmd.write_text(perfil_builder.render_perfil_maestro_md(pdata), encoding="utf-8")
                                if not prmd.is_file():
                                    prmd.write_text(perfil_builder.render_preferencias_md(pdata), encoding="utf-8")
                        except Exception:
                            pass

            # 2. Ofertas
            odir = paths.ofertas_dir(droot)
            existing_mds = list(odir.glob("*/*.md")) if odir.is_dir() else []
            if not existing_mds:
                rows = cur.execute(
                    "SELECT * FROM ofertas WHERE tenant_id = %s ORDER BY fecha_captura DESC",
                    (tid,),
                ).fetchall()
                for r in rows:
                    oid = str(r["id"])
                    if "--" in oid:
                        fecha_part, slug_part = oid.split("--", 1)
                    else:
                        fecha_part = str(r.get("fecha_captura") or "sin-fecha")[:10]
                        slug_part = oid
                    out_file = odir / fecha_part / f"{slug_part}.md"
                    if not out_file.is_file():
                        out_file.parent.mkdir(parents=True, exist_ok=True)
                        out_file.write_text(_render_oferta_md_from_row(r), encoding="utf-8")
                        stats["ofertas"] += 1

            # 3. Conversaciones de Espejo Crítico
            esp_path = paths.postulaciones_dir(droot) / "conversaciones-espejo.json"
            if not esp_path.is_file() or esp_path.read_text(encoding="utf-8", errors="ignore").strip() in ("", "[]"):
                es_rows = cur.execute(
                    "SELECT datos FROM conversaciones_espejo WHERE tenant_id = %s ORDER BY updated_at DESC",
                    (tid,),
                ).fetchall()
                if es_rows:
                    sesiones = [r["datos"] for r in es_rows if isinstance(r.get("datos"), dict)]
                    if sesiones:
                        esp_path.parent.mkdir(parents=True, exist_ok=True)
                        esp_path.write_text(json.dumps(sesiones[:50], indent=2, ensure_ascii=False), encoding="utf-8")
                        stats["espejo"] = len(sesiones)

            # 4. Snapshot del Grafo
            gpath = paths.postulaciones_dir(droot) / "grafo_conocimiento.json"
            if not gpath.is_file():
                grow = cur.execute(
                    "SELECT datos FROM grafo_snapshots WHERE tenant_id = %s",
                    (tid,),
                ).fetchone()
                if grow and isinstance(grow.get("datos"), dict):
                    gpath.parent.mkdir(parents=True, exist_ok=True)
                    gpath.write_text(json.dumps(grow["datos"], indent=2, ensure_ascii=False), encoding="utf-8")
                    stats["grafo"] = 1

            # 5. Catálogo de empresas del usuario
            emp_path = pdir / "empresas-target.yaml"
            if not emp_path.is_file():
                erow = cur.execute(
                    "SELECT contenido_yaml FROM empresas_target_usuario WHERE tenant_id = %s",
                    (tid,),
                ).fetchone()
                if erow and erow.get("contenido_yaml"):
                    emp_path.write_text(erow["contenido_yaml"], encoding="utf-8")
                    stats["empresas"] = 1

            # 6. Configuración IA cifrada
            cfg_path = paths.postulaciones_dir(droot) / ".ai-config.json"
            if not cfg_path.is_file():
                crow = cur.execute(
                    "SELECT payload_cifrado FROM config_ia_usuario WHERE tenant_id = %s",
                    (tid,),
                ).fetchone()
                if crow and crow.get("payload_cifrado"):
                    try:
                        raw = _fernet_instance().decrypt(crow["payload_cifrado"].encode("utf-8")).decode("utf-8")
                        cfg_path.parent.mkdir(parents=True, exist_ok=True)
                        cfg_path.write_text(raw, encoding="utf-8")
                        os.chmod(cfg_path, 0o600)
                        stats["config_ia"] = 1
                    except Exception:
                        pass

    if restore_s3 and s3_store.is_enabled():
        for sub in ("perfil/documentos", "cvs-generados", "postulaciones/material", "entrevistas"):
            sub_dir = droot / sub
            has_files = sub_dir.is_dir() and any(p.is_file() for p in sub_dir.rglob("*"))
            if not has_files:
                stats["s3_files"] += s3_store.sync_tenant_dir_from_s3(sub, data_root=droot, tenant_id=tid)

    return stats


def discover_tenants_in_postgres(database_url: str | None) -> list[str]:
    if not database_url:
        return []
    import psycopg

    tenants: set[str] = set()
    try:
        with psycopg.connect(database_url, connect_timeout=3) as conn:
            with conn.cursor() as cur:
                _ensure_schema(cur)
                for tbl in ("perfil_usuario", "ofertas", "conversaciones_espejo", "config_ia_usuario"):
                    for (tid,) in cur.execute(f"SELECT DISTINCT tenant_id FROM {tbl}").fetchall():
                        if tid:
                            tenants.add(str(tid))
    except Exception:
        return []
    return sorted(tenants)


def neo4j_has_nodes(uri: str | None, auth_raw: str, tenant_id: str = "default") -> bool:
    if not uri:
        return False
    try:
        from neo4j import GraphDatabase

        user, pwd = _parse_neo4j_auth(auth_raw)
        driver = GraphDatabase.driver(uri, auth=(user, pwd))
        try:
            with driver.session() as session:
                row = session.run(
                    "MATCH (n:Entity) WHERE coalesce(n.tenant_id, 'default') = $tid RETURN count(n) AS c",
                    tid=tenant_id,
                ).single()
                return bool(row and int(row["c"] or 0) > 0)
        finally:
            driver.close()
    except Exception:
        return False


def sync_postgres(database_url: str, data_root: Path | None = None, tenant_id: str | None = None) -> int:
    import psycopg

    droot = paths.get_data_root(data_root)
    tid = paths.get_tenant_id(tenant_id)
    ofertas = cargar_ofertas_json(droot, tid)
    ids_vigentes = [o["id"] for o in ofertas]
    with psycopg.connect(database_url) as conn:
        with conn.cursor() as cur:
            _ensure_schema(cur)
            cur.execute("SELECT set_config('app.current_tenant', %s, true)", (tid,))

            _upsert_perfil_cur(cur, droot, tid)

            # Seguro anti-borrado: si el disco está vacío pero RDS tiene ofertas, hidratar primero y nunca borrar
            if not ids_vigentes:
                cnt_row = cur.execute(
                    "SELECT COUNT(*) FROM ofertas WHERE tenant_id = %s",
                    (tid,),
                ).fetchone()
                if cnt_row and int(cnt_row[0] or 0) > 0:
                    conn.commit()
                    hydrate_tenant_from_postgres(database_url, droot, tid, restore_s3=False)
                    return int(cnt_row[0])

            if ids_vigentes:
                cur.execute(
                    "DELETE FROM ofertas WHERE tenant_id = %s AND id <> ALL(%s)",
                    (tid, ids_vigentes),
                )
            else:
                cur.execute("DELETE FROM ofertas WHERE tenant_id = %s", (tid,))

            for o in ofertas:
                cur.execute(
                    """
                    INSERT INTO ofertas (
                        tenant_id, id, empresa, cargo, url, portal, fecha_captura, modalidad, idioma,
                        salario, match_score, prioridad, estado, angulo, cv, motivo_descarte,
                        keywords, brechas, desglose, logros_grafo, resumen_ia, evaluado_por,
                        cuerpo_md, notas, fecha_postulacion, actualizado, updated_at
                    ) VALUES (
                        %(tenant_id)s, %(id)s, %(empresa)s, %(cargo)s, %(url)s, %(portal)s, %(fecha_captura)s,
                        %(modalidad)s, %(idioma)s, %(salario)s, %(match_score)s, %(prioridad)s,
                        %(estado)s, %(angulo)s, %(cv)s, %(motivo_descarte)s,
                        %(keywords)s::jsonb, %(brechas)s::jsonb, %(desglose)s::jsonb,
                        %(logros_grafo)s::jsonb, %(resumen_ia)s, %(evaluado_por)s,
                        %(cuerpo_md)s, %(notas)s, %(fecha_postulacion)s, %(actualizado)s, NOW()
                    )
                    ON CONFLICT (tenant_id, id) DO UPDATE SET
                        empresa = EXCLUDED.empresa,
                        cargo = EXCLUDED.cargo,
                        url = EXCLUDED.url,
                        portal = EXCLUDED.portal,
                        modalidad = EXCLUDED.modalidad,
                        idioma = EXCLUDED.idioma,
                        salario = EXCLUDED.salario,
                        match_score = EXCLUDED.match_score,
                        prioridad = EXCLUDED.prioridad,
                        estado = EXCLUDED.estado,
                        angulo = EXCLUDED.angulo,
                        cv = EXCLUDED.cv,
                        motivo_descarte = EXCLUDED.motivo_descarte,
                        keywords = EXCLUDED.keywords,
                        brechas = EXCLUDED.brechas,
                        desglose = EXCLUDED.desglose,
                        logros_grafo = EXCLUDED.logros_grafo,
                        resumen_ia = EXCLUDED.resumen_ia,
                        evaluado_por = EXCLUDED.evaluado_por,
                        cuerpo_md = CASE WHEN EXCLUDED.cuerpo_md <> '' THEN EXCLUDED.cuerpo_md ELSE ofertas.cuerpo_md END,
                        notas = EXCLUDED.notas,
                        fecha_postulacion = EXCLUDED.fecha_postulacion,
                        actualizado = EXCLUDED.actualizado,
                        updated_at = NOW();
                    """,
                    {
                        "tenant_id": tid,
                        "id": o["id"],
                        "empresa": o.get("empresa") or "",
                        "cargo": o.get("cargo") or "",
                        "url": o.get("url"),
                        "portal": o.get("portal"),
                        "fecha_captura": str(o.get("fecha_captura") or ""),
                        "modalidad": o.get("modalidad"),
                        "idioma": o.get("idioma"),
                        "salario": o.get("salario"),
                        "match_score": o.get("match_score"),
                        "prioridad": o.get("prioridad"),
                        "estado": o.get("estado") or "evaluada",
                        "angulo": o.get("angulo"),
                        "cv": paths.strip_legacy_tenant_prefix(str(o["cv"])) if o.get("cv") else None,
                        "motivo_descarte": o.get("motivo_descarte"),
                        "keywords": json.dumps(o.get("keywords") or []),
                        "brechas": json.dumps(o.get("brechas") or []),
                        "desglose": json.dumps(o.get("desglose") or {}),
                        "logros_grafo": json.dumps(o.get("logros_grafo") or []),
                        "resumen_ia": o.get("resumen_ia") or "",
                        "evaluado_por": o.get("evaluado_por") or "",
                        "cuerpo_md": o.get("cuerpo_md") or "",
                        "notas": o.get("notas") or "",
                        "fecha_postulacion": str(o.get("fecha_postulacion") or "") or None,
                        "actualizado": str(o.get("actualizado") or ""),
                    },
                )

            gpath = paths.postulaciones_dir(droot) / "grafo_conocimiento.json"
            if gpath.is_file():
                try:
                    gtxt = gpath.read_text(encoding="utf-8")
                    gdata = json.loads(gtxt)
                    cur.execute(
                        """
                        INSERT INTO grafo_snapshots (tenant_id, datos, total_nodos, total_aristas, updated_at)
                        VALUES (%s, %s::jsonb, %s, %s, NOW())
                        ON CONFLICT (tenant_id) DO UPDATE SET
                            datos = EXCLUDED.datos,
                            total_nodos = EXCLUDED.total_nodos,
                            total_aristas = EXCLUDED.total_aristas,
                            updated_at = NOW();
                        """,
                        (
                            tid,
                            gtxt,
                            int(gdata.get("total_nodos") or len(gdata.get("nodos") or {})),
                            int(gdata.get("total_aristas") or len(gdata.get("aristas") or [])),
                        ),
                    )
                except Exception:
                    pass
        conn.commit()
    return len(ofertas)


def sync_neo4j(uri: str, auth_raw: str, data_root: Path | None = None, tenant_id: str | None = None) -> tuple[int, int]:
    from neo4j import GraphDatabase

    droot = paths.get_data_root(data_root)
    tid = paths.get_tenant_id(tenant_id)
    subprocess.run(
        [sys.executable, str(ROOT / "scripts" / "grafo.py"), "--construir"],
        cwd=ROOT,
        env=paths.tenant_env(droot, tid),
        capture_output=True,
        check=True,
    )

    def _scope_id(raw_id: str) -> str:
        return raw_id if tid == "default" else f"{tid}:{raw_id}"

    grafo_json = paths.postulaciones_dir(droot) / "grafo_conocimiento.json"
    data = json.loads(grafo_json.read_text(encoding="utf-8"))
    nodos_raw = list(data.get("nodos", {}).values())
    aristas_raw = data.get("aristas", [])
    ids_vigentes = [_scope_id(n["id"]) for n in nodos_raw]

    by_type: dict[str, list[dict]] = {}
    for n in nodos_raw:
        t = (n.get("type") or "Entity").capitalize()
        safe_props = {"tenant_id": tid}
        for k, v in n.items():
            if k == "id":
                continue
            if isinstance(v, (str, int, float, bool)) or (
                isinstance(v, list) and all(isinstance(x, (str, int, float, bool)) for x in v)
            ):
                safe_props[k] = v
        by_type.setdefault(t, []).append({"id": _scope_id(n["id"]), "props": safe_props})

    by_rel: dict[str, list[dict]] = {}
    for e in aristas_raw:
        rel = "".join(c if c.isalnum() or c == "_" else "_" for c in (e.get("rel") or "RELACIONADO")).upper()
        by_rel.setdefault(rel, []).append(
            {"from": _scope_id(e["from"]), "to": _scope_id(e["to"]), "weight": float(e.get("weight", 1.0))}
        )

    user, pwd = _parse_neo4j_auth(auth_raw)
    driver = GraphDatabase.driver(uri, auth=(user, pwd))
    try:
        with driver.session() as session:
            session.run("CREATE CONSTRAINT entity_id IF NOT EXISTS FOR (n:Entity) REQUIRE n.id IS UNIQUE")
            session.run(
                "MATCH (n:Entity) WHERE coalesce(n.tenant_id, 'default') = $tid AND NOT n.id IN $ids DETACH DELETE n",
                tid=tid,
                ids=ids_vigentes,
            )
            for label, rows in by_type.items():
                safe_label = "".join(c for c in label if c.isalnum()) or "Entity"
                session.run(
                    f"""
                    UNWIND $rows AS row
                    MERGE (n:Entity {{id: row.id}})
                    SET n:{safe_label}
                    SET n += row.props
                    """,
                    rows=rows,
                )
            for rel, rows in by_rel.items():
                session.run(
                    f"""
                    UNWIND $rows AS row
                    MATCH (a:Entity {{id: row.from}})
                    MATCH (b:Entity {{id: row.to}})
                    MERGE (a)-[r:{rel}]->(b)
                    SET r.weight = row.weight
                    """,
                    rows=rows,
                )
    finally:
        driver.close()
    return len(nodos_raw), len(aristas_raw)


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--postgres", action="store_true", help="Sincroniza ofertas hacia PostgreSQL")
    p.add_argument("--neo4j", action="store_true", help="Sincroniza grafo de conocimiento hacia Neo4j")
    p.add_argument("--all", action="store_true", help="Sincroniza ambas bases de datos")
    args = p.parse_args()

    run_pg = args.all or args.postgres or (not args.postgres and not args.neo4j)
    run_neo = args.all or args.neo4j or (not args.postgres and not args.neo4j)

    rc = 0
    if run_pg:
        db_url = os.environ.get("DATABASE_URL")
        if db_url:
            try:
                n = sync_postgres(db_url)
                print(f"✓ PostgreSQL sincronizado: {n} ofertas (tenant={paths.get_tenant_id()}).")
            except Exception as exc:
                print(f"[ERROR] PostgreSQL sync falló: {exc}", file=sys.stderr)
                rc = 1
        else:
            print("[SKIP] DATABASE_URL no configurada.")

    if run_neo:
        neo_uri = os.environ.get("NEO4J_URI")
        if neo_uri:
            try:
                nn, ne = sync_neo4j(neo_uri, os.environ.get("NEO4J_AUTH", "neo4j/career_neo4j_pass"))
                print(f"✓ Neo4j sincronizado: {nn} nodos, {ne} aristas (tenant={paths.get_tenant_id()}).")
            except Exception as exc:
                print(f"[ERROR] Neo4j sync falló: {exc}", file=sys.stderr)
                rc = 1
        else:
            print("[SKIP] NEO4J_URI no configurada.")

    return rc


if __name__ == "__main__":
    sys.exit(main())
