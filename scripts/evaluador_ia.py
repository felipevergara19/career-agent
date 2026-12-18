#!/usr/bin/env python3
"""Evaluador de ofertas con IA real + GraphRAG (Neo4j / grafo local) — Multi-Tenant.

Aplica estrictamente la rúbrica 0-100 y filtros duros del usuario activo (`CAREER_DATA_DIR` /
`paths.get_data_root()`), cruzándolos contra su Perfil Maestro y sus logros verificados en Neo4j
aislados por `tenant_id` (cero contaminación de `os.environ` ni mezcla de datos entre usuarios).
"""

from __future__ import annotations

import argparse
import datetime as dt
import html
import json
import os
import re
import shutil
import subprocess
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

import yaml

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import paths  # noqa: E402

ROOT = paths.CODE_ROOT
HEADERS = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64; rv:128.0) Gecko/20100101 Firefox/128.0"}

ENV_KEYS_MAP = [
    "AI_PROVIDER",
    "OPENROUTER_API_KEY",
    "OPENROUTER_MODEL",
    "GEMINI_API_KEY",
    "GEMINI_MODEL",
    "ANTHROPIC_API_KEY",
    "ANTHROPIC_MODEL",
    "OPENAI_API_KEY",
    "OPENAI_MODEL",
    "OLLAMA_URL",
    "OLLAMA_MODEL",
    "SERPER_API_KEY",
    "TAVILY_API_KEY",
    "JOOBLE_API_KEY",
]

DEFAULT_ROLES_CONFIG = {
    "perfil-tracker": {
        "nombre": "Perfil & Tracker",
        "tier": "Mecánico · Costo mínimo",
        "descripcion": "Estados, KPIs, follow-ups y actualización del radar.",
        "provider": "",
        "model": "",
    },
    "buscador-ofertas": {
        "nombre": "Buscador & Evaluador",
        "tier": "Volumen · Rúbrica + GraphRAG",
        "descripcion": "Evalúa ofertas 0–100 con filtros geográficos/remotos y logros de Neo4j.",
        "provider": "",
        "model": "",
    },
    "adaptador-cv": {
        "nombre": "Adaptador de CV",
        "tier": "Redacción ATS · Calidad media-alta",
        "descripcion": "Personaliza CVs, cover letters y material ATS sobre hechos reales.",
        "provider": "",
        "model": "",
    },
    "cv-tailor-ats": {
        "nombre": "CV Tailor ATS (IA Profunda)",
        "tier": "Sastrería ATS · Uso bajo demanda",
        "descripcion": "Recrea el CV completo (Titular, Resumen, Core Skills y Bullets) sobre la JD completa y valida 1 página.",
        "provider": "",
        "model": "",
    },
    "asistente-postulacion": {
        "nombre": "Asistente de Postulación",
        "tier": "Redacción Verídica · Preguntas Portal",
        "descripcion": "Responde screening questions de portales basadas estrictamente en el perfil activo.",
        "provider": "",
        "model": "",
    },
    "preparador-entrevistas": {
        "nombre": "Preparador de Entrevistas",
        "tier": "Razonamiento profundo · Uso puntual",
        "descripcion": "Guías técnicas, historias STAR, defensa de brechas y negociación.",
        "provider": "",
        "model": "",
    },
    "espejo-critico": {
        "nombre": "Espejo Crítico (Hiring Manager)",
        "tier": "Razonamiento profundo · Conversacional",
        "descripcion": "Autoevaluación honesta, viabilidad de roles y cierre de brechas basado en tu perfil y mercado real.",
        "provider": "",
        "model": "",
    },
}


def _perfil_path() -> Path:
    return paths.perfil_dir() / "perfil-maestro.md"


def _pref_path() -> Path:
    return paths.perfil_dir() / "preferencias.md"


def _structured_perfil_path() -> Path:
    return paths.perfil_dir() / "perfil-estructurado.json"


def _grafo_json_path() -> Path:
    return paths.postulaciones_dir() / "grafo_conocimiento.json"


def _ai_config_path() -> Path:
    return paths.postulaciones_dir() / ".ai-config.json"


def _cargar_perfil_estructurado_safe() -> dict:
    sp = _structured_perfil_path()
    if sp.is_file():
        try:
            data = json.loads(sp.read_text(encoding="utf-8"))
            if isinstance(data, dict):
                return data
        except Exception:
            pass
    try:
        import perfil_builder

        return perfil_builder.cargar_perfil_estructurado()
    except Exception:
        return {}


def cargar_config_ia_local() -> dict:
    """Lee la configuración de IA del tenant activo (`DATA_ROOT/postulaciones/.ai-config.json`)
    SIN mutar `os.environ` global del proceso para preservar aislamiento multi-tenant."""
    cfg_path = _ai_config_path()
    if not cfg_path.is_file():
        db_url = os.environ.get("DATABASE_URL", "").strip()
        if db_url:
            try:
                import db_sync

                cfg_rds = db_sync.load_ai_config_rds(db_url, paths.get_tenant_id())
                if isinstance(cfg_rds, dict) and cfg_rds:
                    cfg_path.parent.mkdir(parents=True, exist_ok=True)
                    cfg_path.write_text(json.dumps(cfg_rds, indent=2, ensure_ascii=False), encoding="utf-8")
                    try:
                        os.chmod(cfg_path, 0o600)
                    except Exception:
                        pass
                    return cfg_rds
            except Exception:
                pass
        return {}
    try:
        cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
        return cfg if isinstance(cfg, dict) else {}
    except Exception:
        return {}


def obtener_valor_config(key: str, default: str = "") -> str:
    """Resuelve una variable de configuración priorizando `.ai-config.json` del tenant activo
    y cayendo a `os.environ` del servidor solo si el tenant no definió un valor propio."""
    cfg = cargar_config_ia_local()
    val = cfg.get(key)
    if isinstance(val, str) and val.strip():
        return val.strip()
    return os.environ.get(key, default).strip()


def obtener_roles_config() -> dict:
    cfg = cargar_config_ia_local()
    saved_roles = cfg.get("roles") if isinstance(cfg.get("roles"), dict) else {}
    out = {}
    for role_key, meta in DEFAULT_ROLES_CONFIG.items():
        merged = dict(meta)
        s = saved_roles.get(role_key) or {}
        if isinstance(s, dict):
            merged["provider"] = (s.get("provider") or "").strip()
            merged["model"] = (s.get("model") or "").strip()
        out[role_key] = merged
    return out


def guardar_config_ia_local(updates: dict) -> dict:
    """Guarda API keys y matriz multi-agente en `DATA_ROOT/postulaciones/.ai-config.json` (chmod 600)."""
    cfg_path = _ai_config_path()
    actual = cargar_config_ia_local()

    for k in ENV_KEYS_MAP:
        if k not in updates:
            continue
        val = (updates.get(k) or "").strip()
        if "..." in val and k.endswith("_KEY"):
            continue
        if val == "__CLEAR__":
            actual.pop(k, None)
        elif val:
            actual[k] = val
        elif k == "AI_PROVIDER":
            actual.pop(k, None)

    if isinstance(updates.get("roles"), dict):
        roles_clean = actual.get("roles") if isinstance(actual.get("roles"), dict) else {}
        for rk in DEFAULT_ROLES_CONFIG:
            if rk in updates["roles"] and isinstance(updates["roles"][rk], dict):
                roles_clean[rk] = {
                    "provider": (updates["roles"][rk].get("provider") or "").strip(),
                    "model": (updates["roles"][rk].get("model") or "").strip(),
                }
        actual["roles"] = roles_clean

    cfg_path.parent.mkdir(parents=True, exist_ok=True)
    cfg_path.write_text(json.dumps(actual, indent=2, ensure_ascii=False), encoding="utf-8")
    try:
        os.chmod(cfg_path, 0o600)
    except Exception:
        pass
    db_url = os.environ.get("DATABASE_URL", "").strip()
    if db_url:
        try:
            import db_sync

            db_sync.save_ai_config_rds(db_url, paths.get_tenant_id(), actual)
        except Exception:
            pass
    return actual


def _leer_api_desde_agentes_yaml(rol: str | None) -> tuple[str, str]:
    if not rol:
        return "", ""
    ag_path = ROOT / "agentes.yaml"
    if not ag_path.is_file():
        return "", ""
    try:
        data = yaml.safe_load(ag_path.read_text(encoding="utf-8")) or {}
        api_spec = str((((data.get("roles") or {}).get(rol) or {}).get("modelos") or {}).get("api") or "").strip()
        if "/" in api_spec:
            prov, mod = api_spec.split("/", 1)
            return prov.strip().lower(), mod.strip()
    except Exception:
        pass
    return "", ""


def detectar_proveedor_ia(rol: str | None = None) -> dict:
    cfg = cargar_config_ia_local()
    is_multi_tenant = (
        os.environ.get("MULTI_TENANT_MODE", "").lower() == "true"
        or bool(os.environ.get("CF_ACCESS_AUD"))
        or paths.get_tenant_id() != "default"
    )

    candidatos = {
        "openrouter": lambda: bool(obtener_valor_config("OPENROUTER_API_KEY")),
        "gemini": lambda: bool(obtener_valor_config("GEMINI_API_KEY")),
        "anthropic": lambda: bool(obtener_valor_config("ANTHROPIC_API_KEY")),
        "openai": lambda: bool(obtener_valor_config("OPENAI_API_KEY")),
        "ollama": lambda: bool(obtener_valor_config("OLLAMA_URL")),
        "agy": lambda: (not is_multi_tenant) and bool(shutil.which("agy")),
    }
    modelos = {
        "openrouter": lambda: obtener_valor_config("OPENROUTER_MODEL", "google/gemini-2.5-flash") or "google/gemini-2.5-flash",
        "gemini": lambda: obtener_valor_config("GEMINI_MODEL", "gemini-2.5-flash") or "gemini-2.5-flash",
        "anthropic": lambda: obtener_valor_config("ANTHROPIC_MODEL", "claude-sonnet-4-5") or "claude-sonnet-4-5",
        "openai": lambda: obtener_valor_config("OPENAI_MODEL", "gpt-4o-mini") or "gpt-4o-mini",
        "ollama": lambda: obtener_valor_config("OLLAMA_MODEL", "qwen2.5:7b") or "qwen2.5:7b",
        "agy": lambda: "agy-cli",
    }

    role_cfg = (cfg.get("roles") or {}).get(rol, {}) if (rol and isinstance(cfg.get("roles"), dict)) else {}
    r_prov = (role_cfg.get("provider") or "").strip().lower()
    r_model = (role_cfg.get("model") or "").strip()

    if r_prov == "heuristica":
        return {"provider": "heuristica", "model": "sin-api-key", "rol": rol}
    if r_prov in candidatos and candidatos[r_prov]():
        return {"provider": r_prov, "model": r_model or modelos[r_prov](), "rol": rol}

    preferido = obtener_valor_config("AI_PROVIDER").lower()
    if preferido == "heuristica":
        return {"provider": "heuristica", "model": "sin-api-key", "rol": rol}
    if preferido == "agy" and shutil.which("agy"):
        return {"provider": "agy", "model": r_model or "agy-cli", "rol": rol}
    if preferido in candidatos and candidatos[preferido]():
        return {"provider": preferido, "model": r_model or modelos[preferido](), "rol": rol}

    if not r_prov and not r_model:
        y_prov, y_model = _leer_api_desde_agentes_yaml(rol)
        if y_prov in candidatos and candidatos[y_prov]():
            return {"provider": y_prov, "model": y_model or modelos[y_prov](), "rol": rol}

    for name in ("openrouter", "gemini", "anthropic", "openai", "ollama", "agy"):
        if candidatos[name]():
            return {"provider": name, "model": r_model or modelos[name](), "rol": rol}
    return {"provider": "heuristica", "model": "sin-api-key", "rol": rol}


def probar_conexion_ia(rol: str | None = None) -> dict:
    import time

    prov = detectar_proveedor_ia(rol=rol)
    if prov["provider"] == "heuristica":
        return {
            "ok": False,
            "provider": "heuristica",
            "model": "sin-api-key",
            "rol": rol,
            "error": "No hay ninguna API key ni CLI configurado. Agrega tu OPENROUTER_API_KEY o GEMINI_API_KEY arriba.",
        }
    t0 = time.time()
    prompt = 'Responde únicamente con este JSON exacto: {"status": "ok"}'
    try:
        res = llamar_llm_json(prompt, rol=rol)
        ms = int((time.time() - t0) * 1000)
        return {"ok": True, "provider": prov["provider"], "model": prov["model"], "rol": rol, "latency_ms": ms, "response": res}
    except Exception as exc:
        return {"ok": False, "provider": prov["provider"], "model": prov["model"], "rol": rol, "error": str(exc)}


def strip_html(raw: str) -> str:
    if not raw:
        return ""
    text = re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", raw, flags=re.I | re.S)
    text = re.sub(r"<[^>]+>", " ", text)
    text = html.unescape(text)
    return re.sub(r"\s+", " ", text).strip()


def consultar_grafo_contexto(
    texto_oferta: str,
    angulo: str | None = None,
    top_k: int = 5,
) -> list[dict]:
    """GraphRAG híbrido aislado por `tenant_id` (Neo4j o `DATA_ROOT/postulaciones/grafo_conocimiento.json`)."""
    texto_low = (texto_oferta or "").lower()
    neo_uri = os.environ.get("NEO4J_URI")
    tid = paths.get_tenant_id()

    if neo_uri:
        try:
            from neo4j import GraphDatabase

            auth_raw = os.environ.get("NEO4J_AUTH", "neo4j/career_neo4j_pass")
            user, pwd = auth_raw.split("/", 1) if "/" in auth_raw else ("neo4j", auth_raw)
            driver = GraphDatabase.driver(neo_uri, auth=(user, pwd))
            try:
                with driver.session() as session:
                    all_skills = [
                        r["nombre"]
                        for r in session.run(
                            "MATCH (s:Skill) WHERE coalesce(s.tenant_id, 'default') = $tid AND s.nombre IS NOT NULL RETURN s.nombre AS nombre",
                            tid=tid,
                        )
                    ]
                    matched = [
                        s for s in all_skills
                        if len(s) >= 2 and re.search(r"(?<![a-z0-9])" + re.escape(s.lower()) + r"(?![a-z0-9])", texto_low)
                    ]
                    if matched:
                        rows = session.run(
                            """
                            MATCH (l:Logro)-[:DEMUESTRA_SKILL]->(s:Skill)
                            WHERE coalesce(l.tenant_id, 'default') = $tid
                              AND coalesce(s.tenant_id, 'default') = $tid
                              AND toLower(s.nombre) IN $skills
                            RETURN l.id AS id, l.titulo AS titulo, l.ahorro AS ahorro,
                                   l.angulo AS angulo, l.descripcion AS descripcion,
                                   l.metricas AS metricas, collect(DISTINCT s.nombre) AS skills_match
                            ORDER BY size(skills_match) DESC
                            LIMIT $limit
                            """,
                            tid=tid,
                            skills=[m.lower() for m in matched],
                            limit=top_k,
                        )
                        res_neo = [dict(r) for r in rows]
                        if res_neo:
                            return res_neo
            finally:
                driver.close()
        except Exception:
            pass

    gjson = _grafo_json_path()
    if not gjson.is_file():
        return []
    try:
        import grafo as _grafo_mod

        data = json.loads(gjson.read_text(encoding="utf-8"))
        nodos = data.get("nodos", {})
        logros = [n for n in nodos.values() if n.get("type") == "logro"]
        return _grafo_mod.buscar_logros_hibrido(logros, texto_oferta, angulo=angulo, top_k=top_k)
    except Exception:
        return []


def cargar_memoria_rechazos(max_ejemplos: int = 6) -> str:
    """Lee patrones reales de ofertas descartadas desde `DATA_ROOT/postulaciones/grafo_conocimiento.json`."""
    gjson = _grafo_json_path()
    if not gjson.is_file():
        return "Sin historial de descartes indexado aún."
    try:
        data = json.loads(gjson.read_text(encoding="utf-8"))
        ap = data.get("aprendizaje_descartes") or {}
        if not ap:
            return "Sin historial de descartes indexado aún."

        lineas = [f"Total ofertas descartadas históricamente: {ap.get('total_descartadas', 0)}."]
        motivos = ap.get("motivos_frecuentes") or []
        if motivos:
            top_m = ", ".join(f"{m['cantidad']}x {m['motivo']}" for m in motivos[:6])
            lineas.append(f"- Motivos más frecuentes: {top_m}")

        sen_ej = ap.get("ejemplos_seniority") or []
        if sen_ej:
            ej_txt = "; ".join(f"{e['cargo']} ({e['empresa']})" for e in sen_ej[:max_ejemplos])
            lineas.append(f"- Roles ya descartados por EXCESO DE SENIORITY (NO volver a recomendar perfiles similares): {ej_txt}")

        perf_ej = ap.get("ejemplos_no_calza") or []
        if perf_ej:
            ej_txt = "; ".join(f"{e['cargo']} ({e['empresa']})" for e in perf_ej[:max_ejemplos])
            lineas.append(f"- Roles descartados por el usuario / no calzan con su perfil: {ej_txt}")

        toks = ap.get("tokens_frecuentes_en_descartadas") or []
        if toks:
            t_txt = ", ".join(f"{t['token']} ({t['cantidad']})" for t in toks[:8])
            lineas.append(f"- Términos repetidos en títulos descartados: {t_txt}")

        return "\n".join(lineas)
    except Exception:
        return "Sin historial de descartes indexado aún."


def _construir_prompt(oferta: dict, logros_grafo: list[dict]) -> str:
    prp = _pref_path()
    pmp = _perfil_path()
    preferencias = prp.read_text(encoding="utf-8")[:5500] if prp.is_file() else ""
    estructurado = _cargar_perfil_estructurado_safe()
    if estructurado:
        exps_activas = [
            e for e in (estructurado.get("experiencias") or [])
            if isinstance(e, dict) and e.get("incluir_en_cv") is not False
        ]
        proyectos_activos = [
            p for p in (estructurado.get("proyectos") or [])
            if isinstance(p, dict) and p.get("incluir_en_cv") is not False
        ]
        perfil = json.dumps(
            {
                "titular_principal": estructurado.get("titular_principal"),
                "resumen_profesional": estructurado.get("resumen_profesional"),
                "skills": estructurado.get("skills"),
                "experiencias_activas_cv": exps_activas,
                "proyectos_proof_of_work": proyectos_activos,
                "impact_log": estructurado.get("impact_log"),
                "certificaciones": estructurado.get("certificaciones"),
            },
            ensure_ascii=False,
            indent=2,
        )[:12000]
    else:
        perfil = pmp.read_text(encoding="utf-8")[:12000] if pmp.is_file() else ""

    pref_json = estructurado.get("preferencias") or {}
    rub = pref_json.get("rubrica") or {}
    w_tec = int(rub.get("tecnico", 35))
    w_mod = int(rub.get("modalidad", 20))
    w_idi = int(rub.get("idioma", 15))
    w_sal = int(rub.get("salario", 15))
    w_sen = int(rub.get("seniority", 15))

    areas = pref_json.get("areas") or []
    angulos_permitidos = " | ".join([a["slug"] for a in areas if a.get("slug")] + ["base"]) if areas else "finops | devsecops | secops-siem | ai-automation | base"
    pais = pref_json.get("pais_residencia") or (estructurado.get("datos_personales") or {}).get("pais") or "Chile / LatAm"
    regiones = ", ".join(pref_json.get("regiones_aceptadas") or ["LatAm", "Global"])
    modalidad_pref = pref_json.get("modalidad") or "remoto_100"
    solo_ic = pref_json.get("solo_ic", True)
    seniority_obj = pref_json.get("seniority_objetivo") or "mid"
    exclusiones = ", ".join(pref_json.get("exclusiones") or [])

    grafo_txt = json.dumps(logros_grafo, ensure_ascii=False, indent=2) if logros_grafo else "[]"
    memoria_rechazos = cargar_memoria_rechazos()
    desc_limpia = (oferta.get("descripcion") or "")[:6500]

    return f"""Eres un evaluador estricto de ofertas laborales para el candidato descrito en el Perfil del Usuario.
NO infles puntajes ni supongas que una oferta cumple la modalidad o geografía si no lo indica o si restringe residencia fuera del alcance del candidato.

=== PREFERENCIAS Y RÚBRICA OBLIGATORIA ===
{preferencias}

Resumen estructurado de filtros duros:
- País de residencia: {pais}
- Regiones/elegibilidad aceptadas: {regiones}
- Modalidad deseada: {modalidad_pref} (remoto_100 = exige 100% remoto; hibrido = acepta híbrido o remoto; presencial/cualquiera = flexible)
- Seniority objetivo: {seniority_obj}
- Solo Individual Contributor (IC, sin Manager/Director): {solo_ic}
- Exclusiones duras (no negociables): {exclusiones or 'Ninguna extra'}

=== PERFIL RESUMIDO DEL CANDIDATO ===
{perfil}

=== LOGROS VERIFICADOS RECUPERADOS DEL GRAFO (Neo4j GraphRAG) ===
{grafo_txt}

=== MEMORIA DE RECHAZO APRENDIDA DEL HISTORIAL DEL USUARIO ===
{memoria_rechazos}

=== OFERTA A EVALUAR ===
Empresa: {oferta.get('empresa', '')}
Cargo: {oferta.get('titulo', '')}
Portal: {oferta.get('portal', '')}
Ubicación reportada: {oferta.get('ubicacion', '')}
Workplace type: {oferta.get('workplace_type', '')}
URL: {oferta.get('url', '')}
Descripción:
{desc_limpia}

INSTRUCCIONES DE SALIDA:
Responde ÚNICAMENTE con un objeto JSON válido (sin markdown ni texto extra) con exactamente estas claves:
{{
  "elegible_chile_remoto": true/false,
  "modalidad_real": "string corta, ej: 100% Remoto (Chile / LatAm / Global) o Remoto solo EE.UU. o Híbrido (Ciudad)",
  "es_ic_tecnico": true/false,
  "seniority_detectado": "Junior | Mid-Level | Semi-Senior | Senior | Staff/Lead/Principal | Manager",
  "idioma": "Inglés | Español | Bilingüe",
  "salario_detectado": "banda salarial si aparece en texto o 'Sueldo por confirmar'",
  "angulo": "{angulos_permitidos}",
  "desglose": {{
    "tecnico_35": 0-{w_tec},
    "remoto_chile_20": 0-{w_mod},
    "ingles_15": 0-{w_idi},
    "salario_empresa_15": 0-{w_sal},
    "seniority_15": 0-{w_sen},
    "penalizacion_seniority": 0 a -25
  }},
  "match_score": 0-100,
  "prioridad": "alta | media | stretch | descartada",
  "motivo_descarte": null o "motivo claro si descartada (ej: Restringido a otro país, No cumple modalidad deseada, Exceso de Seniority, Violación de no negociable, Score <65)",
  "keywords": ["lista de 4-10 skills/keywords reales de la oferta"],
  "brechas": ["lista de brechas reales frente al perfil del candidato"],
  "logros_grafo_match": ["títulos exactos de los logros del grafo que calzan con esta oferta"],
  "riesgo_filtro_ats": "bajo | medio | alto",
  "recomendacion_aplicacion": "atacar | stretch_con_outreach | omitir",
  "resumen_ia": "2 frases concisas en español explicando exactamente por qué obtuvo este puntaje y si conviene postular."
}}

REGLAS CRÍTICAS:
1. Evalúa `elegible_chile_remoto` según la modalidad `{modalidad_pref}` y elegibilidad en `{pais}` / `{regiones}` ("Worldwide", "Anywhere", "Global", "Americas", "LatAm" o remoto sin restricción). Si restringe residencia legal fuera de la región del candidato o incumple modalidad -> elegible_chile_remoto=false, remoto_chile_20=0, prioridad="descartada", match_score <= 35.
2. Si `solo_ic` es true y el TÍTULO del cargo es Manager, Director, VP, Head of, Scrum Master o Project Manager -> es_ic_tecnico=false, prioridad="descartada", match_score <= 25.
3. CALIBRACIÓN DE IDIOMA (`ingles_15`, máx {w_idi}): Cruza el idioma de la oferta con los idiomas declarados por el candidato. Si cumple el idioma requerido, otorga puntaje alto sin castigar ofertas en español.
4. CALIBRACIÓN ESTRICTA DE SENIORITY (`seniority_15` y `penalizacion_seniority`):
   - El seniority objetivo del candidato es `{seniority_obj}`. Si la oferta exige muchos más años excluyentes o Staff/Principal/Lead fuera de su alcance real, aplica `penalizacion_seniority` = -20 a -25, `prioridad: "descartada"` y `motivo_descarte: "Exceso de seniority / experiencia requerida"`.
   - Solo clasifica como `prioridad: "stretch"` (score 60-74) cuando hay una brecha moderada de años pero >=80% de coincidencia directa con el stack principal del candidato.
5. `match_score` debe ser la suma exacta de `tecnico_35 + remoto_chile_20 + ingles_15 + salario_empresa_15 + seniority_15 + penalizacion_seniority` (clamp 0..100). Prioridad: `alta` (>=80), `media` (65-79), `stretch` (60-79 con desafío de seniority), `descartada` (<60 o filtro duro incumplido).
"""


def _extraer_json(texto: str) -> dict:
    texto = texto.strip()
    if texto.startswith("```"):
        texto = re.sub(r"^```(?:json)?\s*", "", texto)
        texto = re.sub(r"\s*```$", "", texto)
    m = re.search(r"\{.*\}", texto, flags=re.S)
    if not m:
        raise ValueError("No se encontró objeto JSON en la respuesta del LLM")
    return json.loads(m.group(0))


def _llamar_openrouter_raw(messages: list[dict], model: str, json_mode: bool = True, temperature: float = 0.15) -> str:
    api_key = obtener_valor_config("OPENROUTER_API_KEY")
    if not api_key:
        raise RuntimeError("Falta OPENROUTER_API_KEY")
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {api_key}",
        "HTTP-Referer": "http://localhost:8000",
        "X-Title": "Career Agent",
    }
    base_payload = {
        "model": model,
        "temperature": temperature,
        "messages": messages,
    }
    attempts = (True, False) if json_mode else (False,)
    for use_rf in attempts:
        payload = dict(base_payload)
        if use_rf:
            payload["response_format"] = {"type": "json_object"}
        req = urllib.request.Request(
            "https://openrouter.ai/api/v1/chat/completions",
            data=json.dumps(payload).encode("utf-8"),
            headers=headers,
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=60) as resp:
                data = json.loads(resp.read().decode("utf-8"))
            return str(data["choices"][0]["message"]["content"])
        except urllib.error.HTTPError as err:
            if use_rf and err.code == 400:
                continue
            detail = err.read().decode("utf-8", errors="ignore")[:300]
            raise RuntimeError(f"HTTP {err.code}: {detail}") from err
    raise RuntimeError("No se pudo obtener respuesta de OpenRouter")


def _llamar_gemini_raw(messages: list[dict], model: str, json_mode: bool = True, temperature: float = 0.15) -> str:
    api_key = obtener_valor_config("GEMINI_API_KEY")
    if not api_key:
        raise RuntimeError("Falta GEMINI_API_KEY")
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={api_key}"
    contents = []
    sys_parts = []
    for m in messages:
        role = m.get("role", "user")
        txt = str(m.get("content") or "")
        if role == "system":
            sys_parts.append(txt)
        else:
            g_role = "model" if role == "assistant" else "user"
            contents.append({"role": g_role, "parts": [{"text": txt}]})
    if not contents:
        contents = [{"role": "user", "parts": [{"text": "\n\n".join(sys_parts)}]}]
        sys_parts = []
    gen_cfg: dict = {"temperature": temperature}
    if json_mode:
        gen_cfg["responseMimeType"] = "application/json"
    payload: dict = {"contents": contents, "generationConfig": gen_cfg}
    if sys_parts:
        payload["systemInstruction"] = {"parts": [{"text": "\n\n".join(sys_parts)}]}
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=50) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    return str(data["candidates"][0]["content"]["parts"][0]["text"])


def _llamar_anthropic_raw(messages: list[dict], model: str, temperature: float = 0.15) -> str:
    api_key = obtener_valor_config("ANTHROPIC_API_KEY")
    if not api_key:
        raise RuntimeError("Falta ANTHROPIC_API_KEY")
    sys_txt = "\n\n".join(str(m.get("content") or "") for m in messages if m.get("role") == "system")
    chat_msgs = [
        {"role": "assistant" if m.get("role") == "assistant" else "user", "content": str(m.get("content") or "")}
        for m in messages
        if m.get("role") != "system"
    ] or [{"role": "user", "content": sys_txt}]
    payload: dict = {
        "model": model,
        "max_tokens": 4096,
        "temperature": temperature,
        "messages": chat_msgs,
    }
    if sys_txt and len(messages) > 1:
        payload["system"] = sys_txt
    req = urllib.request.Request(
        "https://api.anthropic.com/v1/messages",
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "x-api-key": api_key,
            "anthropic-version": "2023-06-01",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=60) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    return "".join(b.get("text", "") for b in data.get("content", []) if b.get("type") == "text")


def _llamar_openai_raw(messages: list[dict], model: str, json_mode: bool = True, temperature: float = 0.15) -> str:
    api_key = obtener_valor_config("OPENAI_API_KEY")
    if not api_key:
        raise RuntimeError("Falta OPENAI_API_KEY")
    payload: dict = {
        "model": model,
        "temperature": temperature,
        "messages": messages,
    }
    if json_mode:
        payload["response_format"] = {"type": "json_object"}
    req = urllib.request.Request(
        "https://api.openai.com/v1/chat/completions",
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json", "Authorization": f"Bearer {api_key}"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=50) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    return str(data["choices"][0]["message"]["content"])


def _llamar_ollama_raw(messages: list[dict], model: str, json_mode: bool = True, temperature: float = 0.15) -> str:
    base = obtener_valor_config("OLLAMA_URL").rstrip("/")
    if not base:
        raise RuntimeError("Falta OLLAMA_URL")
    payload: dict = {
        "model": model,
        "stream": False,
        "options": {"temperature": temperature},
        "messages": messages,
    }
    if json_mode:
        payload["format"] = "json"
    req = urllib.request.Request(
        f"{base}/api/chat",
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=90) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    return str(data["message"]["content"])


def _llamar_agy_raw(prompt: str) -> str:
    res = subprocess.run(
        [
            "agy",
            "--disable-slash-commands",
            "--effort",
            "low",
            "--output-format",
            "text",
            "-p",
            prompt,
        ],
        text=True,
        capture_output=True,
        timeout=90,
        check=True,
    )
    return res.stdout


def llamar_llm_mensajes(
    messages: list[dict],
    rol: str | None = None,
    json_mode: bool = False,
    temperature: float = 0.25,
) -> str:
    """Invoca al proveedor IA del rol en modo texto/chat multi-turno o JSON."""
    prov = detectar_proveedor_ia(rol=rol)
    if prov["provider"] == "heuristica":
        raise RuntimeError("No hay proveedor de IA configurado. Agrega una API Key en 'API Keys & IA'.")
    p_name, model = prov["provider"], prov["model"]
    if p_name == "openrouter":
        return _llamar_openrouter_raw(messages, model, json_mode=json_mode, temperature=temperature)
    if p_name == "gemini":
        return _llamar_gemini_raw(messages, model, json_mode=json_mode, temperature=temperature)
    if p_name == "anthropic":
        return _llamar_anthropic_raw(messages, model, temperature=temperature)
    if p_name == "openai":
        return _llamar_openai_raw(messages, model, json_mode=json_mode, temperature=temperature)
    if p_name == "ollama":
        return _llamar_ollama_raw(messages, model, json_mode=json_mode, temperature=temperature)
    if p_name == "agy":
        joined = "\n\n".join(f"[{m.get('role', 'user').upper()}]\n{m.get('content', '')}" for m in messages)
        return _llamar_agy_raw(joined)
    raise ValueError(f"Proveedor no soportado: {p_name}")


def llamar_llm_json(prompt: str, rol: str | None = None) -> dict:
    """Invoca al proveedor de IA configurado para el rol indicado y devuelve un JSON parseado."""
    raw = llamar_llm_mensajes([{"role": "user", "content": prompt}], rol=rol, json_mode=True, temperature=0.1)
    return _extraer_json(raw)


def evaluar_heuristica(oferta: dict, logros_grafo: list[dict]) -> dict:
    """Evaluador determinista honesto usando el perfil estructurado del usuario activo."""
    titulo = (oferta.get("titulo") or "").lower()
    ubic = (oferta.get("ubicacion") or "").lower()
    wp = (oferta.get("workplace_type") or "").lower()
    desc = (oferta.get("descripcion") or "").lower()
    full = f"{titulo} {ubic} {desc}"

    estructurado = _cargar_perfil_estructurado_safe()
    pref = estructurado.get("preferencias") or {}
    rub = pref.get("rubrica") or {}
    w_tec = int(rub.get("tecnico", 35))
    w_mod = int(rub.get("modalidad", 20))
    w_idi = int(rub.get("idioma", 15))
    w_sal = int(rub.get("salario", 15))
    w_sen = int(rub.get("seniority", 15))

    solo_ic = pref.get("solo_ic", True)
    modalidad_pref = pref.get("modalidad") or "remoto_100"
    pais = (pref.get("pais_residencia") or (estructurado.get("datos_personales") or {}).get("pais") or "Chile").lower()
    regiones = [
        r.lower()
        for r in (
            pref.get("regiones_aceptadas")
            or ["chile", "latam", "latin america", "worldwide", "anywhere", "global", "americas", "remote", "remoto"]
        )
    ]
    if pais and pais not in regiones:
        regiones.append(pais)

    es_manager = solo_ic and any(k in titulo for k in ["manager", "director", "head of", "vp ", "scrum master", "project manager"])

    es_hibrido_presencial = (
        wp in ("hybrid", "onsite", "on-site")
        or bool(re.search(r"\b(hybrid|on-site|onsite|in-office|presencial|híbrido)\b", f"{ubic} {wp}"))
    )
    solo_otro_pais = bool(
        re.search(
            r"\b(us only|usa only|u\.s\. only|united states only|must reside in the u\.?s|authorized to work in the u\.?s|"
            r"eu only|europe only|uk only|united kingdom only|canada only|emea only|apac only|india only|"
            r"germany only|spain only|france only|australia only|us-based|based in the united states|residents of the us)\b",
            f"{ubic} {desc[:2500]}",
        )
    )
    if pais in ("usa", "us", "united states", "estados unidos") and "us" in f"{ubic} {desc[:1200]}":
        solo_otro_pais = False
    if pais in ("españa", "spain", "alemania", "germany", "francia", "france") and any(k in f"{ubic} {desc[:1200]}" for k in ("eu", "europe", "spain", "españa")):
        solo_otro_pais = False

    permite_region = any(re.search(r"\b" + re.escape(r) + r"\b", f"{ubic} {desc[:2000]}") for r in regiones if len(r) >= 2)
    if modalidad_pref == "remoto_100":
        elegible = (not es_hibrido_presencial) and (not solo_otro_pais) and permite_region
    elif modalidad_pref == "hibrido":
        elegible = (not solo_otro_pais) and (permite_region or pais in ubic)
    else:
        elegible = not solo_otro_pais

    if es_hibrido_presencial and modalidad_pref == "remoto_100":
        modalidad_real = f"Híbrido/Presencial ({oferta.get('ubicacion') or wp})"
    elif solo_otro_pais:
        modalidad_real = f"Restringido fuera de tu región ({oferta.get('ubicacion') or 'Otro país'})"
    elif elegible:
        modalidad_real = f"Compatible ({oferta.get('ubicacion') or 'Remoto / Global'})"
    else:
        modalidad_real = f"Ubicación no verificada ({oferta.get('ubicacion') or 'Sin especificar'})"

    areas = pref.get("areas") or []
    skills_user = [
        s.lower()
        for lvl in ("avanzado", "intermedio")
        for s in ((estructurado.get("skills") or {}).get(lvl) or [])
        if isinstance(s, str) and len(s.strip()) >= 2
    ]

    angulo = "base"
    matched_skills_user: list[str] = []
    if areas or skills_user:
        best_area_hits = 0
        for a in areas:
            kws = [str(k).lower() for k in (a.get("keywords") or []) if str(k).strip()]
            hits = sum(1 for k in kws if re.search(r"(?<![a-z0-9])" + re.escape(k) + r"(?![a-z0-9])", full))
            if hits > best_area_hits:
                best_area_hits = hits
                angulo = a.get("slug") or "base"
        matched_skills_user = [
            s for s in skills_user
            if re.search(r"(?<![a-z0-9])" + re.escape(s) + r"(?![a-z0-9])", full)
        ]
        ratio = min(1.0, (len(set(matched_skills_user)) + best_area_hits * 1.5) / 6.0)
        tecnico = int(round(w_tec * max(0.2, ratio)))
    else:
        tiene_finops = bool(re.search(r"\b(finops|cloud cost|cost optimization|savings plans|cur|cost explorer|cloud financial)\b", full))
        tiene_aws = bool(re.search(r"\b(aws|amazon web services|iam|guardduty|cloudwatch|ec2|s3|lambda|boto3)\b", full))
        tiene_secops = bool(re.search(r"\b(devsecops|secops|siem|wazuh|cloud security|incident response|guardduty)\b", full))
        tiene_ai_eval = bool(re.search(r"\b(ai trainer|ai tutor|ai evaluator|ai rater|rlhf|prompt evaluation|model evaluation|rubric|data annotation)\b", full))
        tiene_ai = bool(re.search(r"\b(ai automation|llm|openai|claude|gemini|python|automation|n8n|workflows?)\b", full))
        if tiene_finops and tiene_aws:
            tecnico, angulo = w_tec, "finops"
        elif tiene_finops:
            tecnico, angulo = int(w_tec * 0.85), "finops"
        elif tiene_secops and tiene_aws:
            tecnico, angulo = int(w_tec * 0.8), "secops-siem"
        elif tiene_ai_eval:
            tecnico, angulo = int(w_tec * 0.8), "ai-evaluator"
        elif tiene_aws and tiene_ai:
            tecnico, angulo = int(w_tec * 0.74), "ai-automation"
        elif tiene_aws:
            tecnico, angulo = int(w_tec * 0.63), "devsecops"
        elif tiene_ai:
            tecnico, angulo = int(w_tec * 0.45), "ai-automation"
        else:
            tecnico, angulo = int(w_tec * 0.28), "base"

    remoto_pts = w_mod if elegible else 0

    es_ingles = bool(re.search(r"\b(english|responsibilities|requirements|qualifications|benefits|apply)\b", full))
    idioma = "Inglés" if es_ingles else "Español"
    idiomas_user = " ".join(pref.get("idiomas_trabajo") or ["español", "inglés"]).lower()
    if es_ingles and ("ingl" in idiomas_user or "english" in idiomas_user):
        ingles_pts = w_idi
    elif not es_ingles and ("españ" in idiomas_user or "span" in idiomas_user):
        ingles_pts = w_idi
    else:
        ingles_pts = int(w_idi * 0.65)

    m_sal = re.search(
        r"(\$\s?\d{1,3}(?:,\d{3})+(?:\s*[-–to]+\s*\$?\s?\d{1,3}(?:,\d{3})+)?(?:\s*(?:USD|CLP|EUR|/yr|/year|/mo|/month))?)",
        oferta.get("descripcion") or "",
        re.I,
    )
    salario_txt = m_sal.group(1) if m_sal else (oferta.get("salario") or "Sueldo por confirmar")
    salario_pts = int(w_sal * 0.8) if (es_ingles or m_sal) else int(w_sal * 0.6)

    sen_obj = (pref.get("seniority_objetivo") or "mid").lower()
    re_5_plus = re.compile(
        r"\b(?:[5-9]|1[0-9])\s*\+?\s*(?:years?|yrs?|años)\b|"
        r"\b(?:at least|minimum(?: of)?|mínimo(?: de)?)\s+(?:[5-9]|1[0-9])\s*(?:years?|yrs?|años)\b|"
        r"\b[34]\s*[-–to]+\s*(?:[6-9]|1[0-9])\s*(?:years?|yrs?|años)\b",
        re.I,
    )
    es_exceso = sen_obj in ("junior", "mid") and (
        any(k in titulo for k in ["staff", "principal", "architect", "lead"])
        or bool(re_5_plus.search(desc))
    )
    es_senior = "senior" in titulo or "sr." in titulo or bool(re.search(r"\b4\+?\s*(?:years?|años)\b", desc))
    if es_manager:
        seniority_det = "Manager"
        seniority_pts, pen = 0, -25
    elif es_exceso:
        seniority_det = "Staff/Lead/Principal"
        seniority_pts, pen = 0, -25
    elif es_senior and sen_obj in ("junior", "mid"):
        seniority_det = "Senior"
        seniority_pts, pen = int(w_sen * 0.35), -10
    else:
        seniority_det = "Senior" if es_senior else "Mid-Level"
        seniority_pts, pen = w_sen, 0

    TERMS_SOLO_TITULO = {
        "presencial", "híbrido", "hibrido", "us only", "eu only",
        "manager", "director", "scrum master", "project manager",
        "staff", "principal", "lead", "vp", "head of", "chief",
    }
    excl_hit = None
    for ex in pref.get("exclusiones") or []:
        ex_s = str(ex).strip().lower()
        if len(ex_s) < 3 or ex_s in ("presencial", "híbrido", "hibrido", "us only", "eu only"):
            continue
        target_txt = titulo if ex_s in TERMS_SOLO_TITULO else f"{titulo} {desc[:600]}"
        if re.search(r"\b" + re.escape(ex_s) + r"\b", target_txt):
            excl_hit = ex_s
            break

    raw_score = max(0, min(100, tecnico + remoto_pts + ingles_pts + salario_pts + seniority_pts + pen))
    motivo = None
    if es_manager:
        raw_score = min(raw_score, 25)
        prioridad = "descartada"
        motivo = "Rol de gestión/Manager (tu perfil busca IC técnico)"
    elif excl_hit:
        raw_score = min(raw_score, 30)
        prioridad = "descartada"
        motivo = f"Coincide con exclusión no negociable: '{excl_hit}'"
    elif not elegible:
        raw_score = min(raw_score, 35)
        prioridad = "descartada"
        motivo = f"No cumple tu modalidad/geografía ({modalidad_real})"
    elif es_exceso:
        prioridad = "descartada"
        motivo = "Exceso de seniority frente a tu objetivo"
    elif raw_score >= 80 and not (es_senior and sen_obj in ("junior", "mid")):
        prioridad = "alta"
    elif es_senior and sen_obj in ("junior", "mid") and raw_score >= 60:
        raw_score = min(raw_score, 74)
        prioridad = "stretch"
    elif raw_score >= 65:
        prioridad = "media"
    else:
        prioridad = "descartada"
        motivo = f"Score insuficiente ({raw_score}/100) según rúbrica"

    brechas = []
    if es_senior and sen_obj in ("junior", "mid"):
        brechas.append("Pide perfil Senior / más años de experiencia")
    if not matched_skills_user and not logros_grafo:
        brechas.append("Poca superposición directa con tus skills declarados")

    return {
        "elegible_chile_remoto": elegible,
        "modalidad_real": modalidad_real,
        "es_ic_tecnico": not es_manager,
        "seniority_detectado": seniority_det,
        "idioma": idioma,
        "salario_detectado": salario_txt,
        "angulo": angulo,
        "desglose": {
            "tecnico_35": tecnico,
            "remoto_chile_20": remoto_pts,
            "ingles_15": ingles_pts,
            "salario_empresa_15": salario_pts,
            "seniority_15": seniority_pts,
            "penalizacion_seniority": pen,
        },
        "match_score": raw_score,
        "prioridad": prioridad,
        "motivo_descarte": motivo,
        "keywords": (oferta.get("keywords_matched") or matched_skills_user)[:10],
        "brechas": brechas[:5] or ["Verificar requisitos en detalle"],
        "logros_grafo_match": [l["titulo"] for l in logros_grafo[:4]],
        "resumen_ia": (
            f"Evaluación heurística (sin API key): {raw_score}/100. "
            f"{'Cumple modalidad/geografía.' if elegible else 'Descartada por modalidad/ubicación.'} "
            "Configura una API Key en 'API Keys & IA' para evaluación semántica completa."
        ),
        "evaluado_por": "heuristica (sin API key)",
    }


def evaluar_oferta(oferta: dict, rol: str = "buscador-ofertas") -> dict:
    """Evalúa una oferta usando Neo4j GraphRAG + LLM configurado para el rol (o heurística fallback)."""
    texto_completo = f"{oferta.get('titulo', '')} {oferta.get('ubicacion', '')} {oferta.get('descripcion', '')}"
    logros_grafo = consultar_grafo_contexto(texto_completo)
    prov = detectar_proveedor_ia(rol=rol)

    if prov["provider"] == "heuristica":
        return evaluar_heuristica(oferta, logros_grafo)

    prompt = _construir_prompt(oferta, logros_grafo)
    try:
        res = llamar_llm_json(prompt, rol=rol)
        res["evaluado_por"] = f"{prov['provider']}/{prov['model']} + GraphRAG"
        if not res.get("logros_grafo_match") and logros_grafo:
            res["logros_grafo_match"] = [l["titulo"] for l in logros_grafo[:4]]
        res["match_score"] = max(0, min(100, int(res.get("match_score", 0))))
        prio_raw = str(res.get("prioridad") or "media").strip().lower()
        if prio_raw not in ("alta", "media", "stretch", "descartada"):
            prio_raw = "media"
        res["prioridad"] = prio_raw

        if not res.get("elegible_chile_remoto", False) or not res.get("es_ic_tecnico", True):
            res["prioridad"] = "descartada"
            res["match_score"] = min(res["match_score"], 35)
            if not res.get("motivo_descarte"):
                res["motivo_descarte"] = "No cumple filtros duros (modalidad/región o rol IC)"
        elif res["prioridad"] == "descartada":
            if not res.get("motivo_descarte"):
                res["motivo_descarte"] = f"Descartada según rúbrica ({res['match_score']}/100)"
        elif res["prioridad"] == "stretch":
            if res["match_score"] < 60:
                res["prioridad"] = "descartada"
                res["motivo_descarte"] = res.get("motivo_descarte") or f"Stretch por debajo del umbral ({res['match_score']}/100)"
        elif res["match_score"] < 65:
            resumen_low = str(res.get("resumen_ia") or "").lower()
            if res["match_score"] >= 61 and ("stretch" in resumen_low or "conviene postular" in resumen_low or "interesante para postular" in resumen_low):
                res["prioridad"] = "stretch"
                res["motivo_descarte"] = None
            else:
                res["prioridad"] = "descartada"
                if not res.get("motivo_descarte"):
                    res["motivo_descarte"] = f"Puntaje inferior al mínimo ({res['match_score']}/100)"
        else:
            if res["match_score"] >= 80 and res["prioridad"] == "media":
                res["prioridad"] = "alta"
            elif res["match_score"] < 80 and res["prioridad"] == "alta":
                res["prioridad"] = "media"
            res["motivo_descarte"] = None
        return res
    except Exception as exc:
        fb = evaluar_heuristica(oferta, logros_grafo)
        fb["resumen_ia"] = f"Fallback heurístico (error en {prov['provider']}: {exc}). " + fb["resumen_ia"]
        return fb


def triaje_lote_ofertas(candidatas: list[dict], max_seleccion: int = 20, rol: str = "buscador-ofertas") -> dict:
    """Triaje semántico rápido en lote (1 llamada JSON barata para 30–50 ofertas)
    usando dinámicamente el perfil y preferencias del usuario activo."""
    if not candidatas:
        return {"seleccionadas": [], "descartadas": []}
    prov = detectar_proveedor_ia(rol=rol)
    if prov["provider"] == "heuristica" or len(candidatas) <= max_seleccion:
        return {"seleccionadas": list(range(min(len(candidatas), max_seleccion))), "descartadas": []}

    estructurado = _cargar_perfil_estructurado_safe()
    dp = estructurado.get("datos_personales") or {}
    pref = estructurado.get("preferencias") or {}
    nombre = dp.get("nombre") or "el candidato"
    titular = estructurado.get("titular_principal") or "Ingeniero Cloud / Software"
    pais = pref.get("pais_residencia") or dp.get("pais") or "Chile"
    regiones = ", ".join(pref.get("regiones_aceptadas") or ["Chile", "LatAm", "Global", "Worldwide"])
    modalidad = pref.get("modalidad") or "remoto_100"
    sen_obj = pref.get("seniority_objetivo") or "mid"
    puestos = ", ".join(pref.get("puestos_objetivo") or []) or titular
    areas_txt = "; ".join(
        f"{a.get('nombre') or a.get('slug')}: {', '.join((a.get('keywords') or [])[:6])}"
        for a in (pref.get("areas") or [])
    ) or titular
    exclusiones = ", ".join(pref.get("exclusiones") or []) or "roles de gestión/Manager o fuera de región"

    skills_raw = estructurado.get("skills") or {}
    skills_resumen = ", ".join(
        list(skills_raw.get("avanzado") or [])[:15] + list(skills_raw.get("intermedio") or [])[:10]
    )
    proyectos_resumen = ", ".join(
        f"{p.get('nombre')} ({'/'.join((p.get('stack') or [])[:4])})"
        for p in (estructurado.get("proyectos") or [])
        if isinstance(p, dict) and p.get("nombre") and p.get("incluir_en_cv") is not False
    )

    items_compactos = []
    for idx, c in enumerate(candidatas[:55]):
        desc_snip = re.sub(r"\s+", " ", (c.get("descripcion") or ""))[:800]
        items_compactos.append({
            "idx": idx,
            "empresa": c.get("empresa", ""),
            "titulo": c.get("titulo", ""),
            "ubicacion": c.get("ubicacion", ""),
            "portal": c.get("portal", ""),
            "extracto": desc_snip,
        })

    memoria_rechazos = cargar_memoria_rechazos(max_ejemplos=5)

    prompt = f"""Eres el reclutador técnico principal de {nombre} ({titular}; reside en {pais}; modalidad `{modalidad}` elegible desde {regiones}).
Perfil objetivo:
- Seniority objetivo: `{sen_obj}`
- Puestos buscados: {puestos}
- Áreas y tecnologías clave: {areas_txt}
- Skills reales (avanzado/intermedio): {skills_resumen or 'No especificadas'}
- Proyectos técnicos públicos: {proyectos_resumen or 'Ninguno registrado'}
- Exclusiones duras: {exclusiones}

MEMORIA DE RECHAZO HISTÓRICA (evita estos mismos errores):
{memoria_rechazos}

Revisa esta lista de {len(items_compactos)} vacantes candidatas y:
1. Pon en `seleccionadas` hasta {max_seleccion} índices (`idx`) ordenados de MEJOR a MENOR calce real para pasar a evaluación profunda.
2. Pon en `descartadas` los `idx` que claramente NO sirven (restringidas geográficamente fuera de `{regiones}`, modalidad incompatible con `{modalidad}`, exceso duro de seniority frente a `{sen_obj}`, o stack/disciplina ajena).

CANDIDATAS:
{json.dumps(items_compactos, ensure_ascii=False)}

Responde ÚNICAMENTE con JSON válido:
{{
  "seleccionadas": [lista de enteros idx, máx {max_seleccion}],
  "descartadas": [{{"idx": entero, "motivo": "string breve"}}]
}}"""
    try:
        res = llamar_llm_json(prompt, rol=rol)
        sel = [int(i) for i in (res.get("seleccionadas") or []) if isinstance(i, int) and 0 <= i < len(candidatas)]
        desc_out = []
        sel_set = set(sel)
        for d in (res.get("descartadas") or []):
            if isinstance(d, dict) and isinstance(d.get("idx"), int):
                i = d["idx"]
                if 0 <= i < len(candidatas) and i not in sel_set:
                    desc_out.append({"idx": i, "motivo": str(d.get("motivo") or "Descartada en triaje IA")[:120]})
        desc_ids = {d["idx"] for d in desc_out}
        if len(sel) < max_seleccion:
            for i in range(len(candidatas)):
                if i not in sel_set and i not in desc_ids:
                    sel.append(i)
                    sel_set.add(i)
                    if len(sel) >= max_seleccion:
                        break
        return {"seleccionadas": sel[:max_seleccion], "descartadas": desc_out}
    except Exception:
        return {"seleccionadas": list(range(min(len(candidatas), max_seleccion))), "descartadas": []}


def descargar_oferta_url(url: str) -> dict:
    """Descarga una página de oferta laboral y extrae título, empresa, ubicación y texto limpio."""
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=15) as resp:
        raw = resp.read().decode("utf-8", errors="ignore")

    empresa = ""
    titulo = ""
    ubicacion = "Ver descripción"
    portal = "URL Analizada"
    desc_clean = ""

    for m_ld in re.finditer(r'<script[^>]+type=["\']application/ld\+json["\'][^>]*>(.*?)</script>', raw, flags=re.I | re.S):
        try:
            ld = json.loads(m_ld.group(1).strip())
            nodes = ld if isinstance(ld, list) else (ld.get("@graph") if isinstance(ld, dict) and "@graph" in ld else [ld])
            for node in nodes or []:
                if isinstance(node, dict) and node.get("@type") == "JobPosting":
                    titulo = strip_html(str(node.get("title") or "")).strip()
                    org = node.get("hiringOrganization")
                    if isinstance(org, dict):
                        empresa = strip_html(str(org.get("name") or "")).strip()
                    elif isinstance(org, str):
                        empresa = org.strip()
                    if node.get("description"):
                        desc_clean = strip_html(str(node.get("description")))
                    if str(node.get("jobLocationType") or "").upper() == "TELECOMMUTE":
                        ubicacion = "100% Remoto"
                    break
            if titulo and empresa:
                break
        except Exception:
            continue

    if not titulo or not empresa:
        m_title = re.search(r"<title[^>]*>(.*?)</title>", raw, flags=re.I | re.S)
        title_raw = strip_html(m_title.group(1)) if m_title else "Oferta Web"
        for pname, pat in [
            ("Get on Board", r"\s*[|\-–—]\s*Get on Board.*$"),
            ("LinkedIn", r"\s*[|\-–—]\s*LinkedIn.*$"),
            ("Indeed Chile", r"\s*[|\-–—]\s*Indeed.*$"),
            ("FinOps Jobs", r"\s*[|\-–—]\s*FinOps Jobs.*$"),
        ]:
            if re.search(pat, title_raw, re.I):
                portal = pname
                title_raw = re.sub(pat, "", title_raw, flags=re.I).strip()
        title_raw = re.sub(r"^(?:remote\s*\([^)]*\)|remoto(?:\s*\([^)]*\))?)\s*[-|–—:]\s*", "", title_raw, flags=re.I).strip()
        m_at = re.search(r"^(.+?)\s+(?:at|en|@)\s+([^|\-–—]+)$", title_raw, flags=re.I)
        if m_at:
            titulo = titulo or m_at.group(1).strip()
            empresa = empresa or m_at.group(2).strip()
        else:
            parts = [p.strip() for p in re.split(r"\s+[-|–—]\s+", title_raw) if p.strip()]
            parts_clean = [p for p in parts if not re.match(r"^(remote|remoto|work from home|full[- ]time)\b", p, re.I)] or parts
            titulo = titulo or (parts_clean[0] if parts_clean else title_raw)
            if not empresa:
                empresa = parts_clean[1] if len(parts_clean) > 1 else urllib.parse.urlparse(url).netloc.replace("www.", "").split(".")[0].capitalize()

    ulow = url.lower()
    if "getonbrd.com" in ulow:
        portal = "Get on Board"
    elif "indeed." in ulow:
        portal = "Indeed Chile" if "cl.indeed" in ulow else "Indeed"
    elif "buk.cl" in ulow:
        portal = "BUK Chile"

    return {
        "empresa": empresa or "Empresa",
        "titulo": titulo or "Oferta Web",
        "url": url,
        "portal": portal,
        "ubicacion": ubicacion,
        "workplace_type": "remote" if "remoto" in ubicacion.lower() or "remote" in raw[:3000].lower() else "",
        "descripcion": (desc_clean or strip_html(raw))[:10000],
    }


def guardar_ficha_evaluada(
    oferta: dict,
    ev: dict,
    hoy: str | None = None,
    data_root: Path | None = None,
) -> tuple[Path | None, str]:
    """Guarda la ficha evaluada estrictamente dentro de `DATA_ROOT/ofertas/<hoy>/`."""
    droot = paths.get_data_root(data_root)
    hoy = hoy or dt.date.today().strftime("%Y-%m-%d")
    slug_emp = re.sub(r"[^a-z0-9]+", "-", (oferta.get("empresa") or "empresa").lower()).strip("-")
    slug_rol = re.sub(r"[^a-z0-9]+", "-", (oferta.get("titulo") or "rol").lower()).strip("-")
    file_slug = f"{slug_emp}-{slug_rol}"[:60].rstrip("-")
    oid = f"{hoy}--{file_slug}"

    res_ex = subprocess.run(
        [sys.executable, str(ROOT / "scripts" / "estado.py"), "existe", oferta["url"]],
        cwd=ROOT,
        env=paths.tenant_env(droot),
        capture_output=True,
        text=True,
    )
    if res_ex.returncode == 0:
        return None, "ya existe"

    dir_hoy = paths.ofertas_dir(droot) / hoy
    dir_hoy.mkdir(parents=True, exist_ok=True)
    file_path = dir_hoy / f"{file_slug}.md"

    estado = "descartada" if ev.get("prioridad") == "descartada" else "evaluada"
    frontmatter = {
        "tipo": "oferta",
        "id": oid,
        "legacy_id": None,
        "empresa": oferta.get("empresa") or "Empresa",
        "cargo": oferta.get("titulo") or "Rol",
        "url": oferta["url"],
        "portal": oferta.get("portal") or "Web",
        "fecha_captura": hoy,
        "modalidad": ev.get("modalidad_real") or oferta.get("ubicacion") or "Por confirmar",
        "idioma": ev.get("idioma") or "Inglés (C1)",
        "salario": ev.get("salario_detectado") or "Sueldo por confirmar",
        "match_score": ev.get("match_score"),
        "prioridad": ev.get("prioridad") or "media",
        "estado": estado,
        "angulo": ev.get("angulo") or "devsecops",
        "cv": None,
        "motivo_descarte": ev.get("motivo_descarte") if estado == "descartada" else None,
        "keywords": ev.get("keywords") or [],
        "brechas": ev.get("brechas") or [],
        "desglose": ev.get("desglose") or {},
        "logros_grafo": ev.get("logros_grafo_match") or [],
        "resumen_ia": ev.get("resumen_ia") or "",
        "evaluado_por": ev.get("evaluado_por") or "",
        "notas": ev.get("resumen_ia") or "",
        "fecha_postulacion": None,
        "actualizado": hoy,
    }
    if oferta.get("fecha_publicacion"):
        frontmatter["fecha_publicacion"] = str(oferta["fecha_publicacion"])[:10]
    if oferta.get("region_origen"):
        frontmatter["region_origen"] = str(oferta["region_origen"])
    if "heuristica" in (ev.get("evaluado_por") or ""):
        frontmatter["revisar"] = "Evaluada sin API key (heurística) — configurar API Key en 'API Keys & IA'"

    d = ev.get("desglose") or {}
    body = f"""
# {frontmatter['empresa']} — {frontmatter['cargo']}

- **Fecha de captura:** {hoy}
- **URL:** [{frontmatter['portal']}]({frontmatter['url']})
- **Modalidad verificada:** {frontmatter['modalidad']}
- **Seniority detectado:** {ev.get('seniority_detectado', 'N/A')}
- **Idioma:** {frontmatter['idioma']}
- **Salario:** {frontmatter['salario']}
- **Match Score:** **{frontmatter['match_score']}/100** (`{frontmatter['prioridad']}`) — *{frontmatter['evaluado_por']}*

## Resumen de Evaluación
{ev.get('resumen_ia', '')}

## Desglose de Rúbrica
- Técnico Core (máx 35): **{d.get('tecnico_35', '-')}**
- Remoto / Región (máx 20): **{d.get('remoto_chile_20', '-')}**
- Idioma (máx 15): **{d.get('ingles_15', '-')}**
- Salario / Empresa (máx 15): **{d.get('salario_empresa_15', '-')}**
- Seniority (máx 15): **{d.get('seniority_15', '-')}** (penalización: {d.get('penalizacion_seniority', 0)})

## Logros del Grafo (Neo4j GraphRAG) que hacen match
{chr(10).join(f'- {l}' for l in (ev.get('logros_grafo_match') or ['Sin match directo en grafo']))}

## Brechas Detectadas
{chr(10).join(f'- {b}' for b in (ev.get('brechas') or ['Ninguna excluyente']))}
"""

    with file_path.open("w", encoding="utf-8") as f:
        f.write("---\n")
        yaml.dump(frontmatter, f, default_flow_style=False, sort_keys=False, allow_unicode=True)
        f.write("---\n")
        f.write(body)

    return file_path, oid


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--url", help="Analizar una oferta desde su URL")
    p.add_argument("--guardar", action="store_true", help="Guardar ficha en ofertas/<hoy>/")
    p.add_argument("--status", action="store_true", help="Mostrar proveedor de IA activo")
    args = p.parse_args()

    if args.status:
        print(json.dumps(detectar_proveedor_ia(), ensure_ascii=False))
        return 0

    if not args.url:
        p.print_help()
        return 1

    droot = paths.get_data_root()
    oferta = descargar_oferta_url(args.url)
    ev = evaluar_oferta(oferta)
    out = {"oferta": {k: v for k, v in oferta.items() if k != "descripcion"}, "evaluacion": ev}
    if args.guardar:
        fpath, oid = guardar_ficha_evaluada(oferta, ev, data_root=droot)
        out["guardado"] = {"path": paths.rel_to_data(fpath, droot) if fpath else None, "id": oid}
    print(json.dumps(out, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
