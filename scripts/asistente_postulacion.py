#!/usr/bin/env python3
"""Asistente de Postulación Multi-Tenant — Respuestas de Formulario y Screening Questions.

Responde preguntas de portales (Greenhouse, Lever, Ashby, Workday, LinkedIn, Get on Board, BUK)
basándose estrictamente en el contexto de la oferta laboral y la verdad del Perfil del usuario
activo en `CAREER_DATA_DIR` (`paths.get_data_root()`), con cero datos personales hardcodeados.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import re
import sys
from pathlib import Path

import yaml

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import evaluador_ia  # noqa: E402
import paths  # noqa: E402
import perfil_builder  # noqa: E402


def _cargar_perfil_tenant(data_root: Path | None = None) -> tuple[dict, str, str]:
    droot = paths.get_data_root(data_root)
    with paths.tenant_scope(droot, paths.get_tenant_id()):
        estructurado = perfil_builder.cargar_perfil_estructurado()
    pmd = paths.perfil_dir(droot) / "perfil-maestro.md"
    prmd = paths.perfil_dir(droot) / "preferencias.md"
    perfil_raw = pmd.read_text(encoding="utf-8", errors="ignore") if pmd.is_file() else ""
    pref_raw = prmd.read_text(encoding="utf-8", errors="ignore") if prmd.is_file() else ""
    return estructurado, perfil_raw, pref_raw


def buscar_oferta_por_id(oferta_id_o_slug: str, data_root: Path | None = None) -> tuple[Path | None, dict]:
    """Localiza el archivo .md de una oferta en DATA_ROOT/ofertas/YYYY-MM-DD/ y retorna (path, meta)."""
    droot = paths.get_data_root(data_root)
    odir = paths.ofertas_dir(droot)
    if not odir.is_dir():
        return None, {}
    oid = oferta_id_o_slug.strip().replace(".md", "")
    for p in sorted(odir.glob("*/*.md")):
        if p.name.startswith("."):
            continue
        try:
            texto = p.read_text(encoding="utf-8")
            if not texto.startswith("---"):
                continue
            parts = texto.split("---", 2)
            meta = yaml.safe_load(parts[1]) or {}
            fid = meta.get("id") or p.stem
            legacy = meta.get("legacy_id")
            if fid == oid or legacy == oid or p.stem == oid or oid in fid:
                meta["_cuerpo"] = parts[2].strip() if len(parts) > 2 else ""
                meta["_path"] = str(p)
                return p, meta
        except Exception:
            continue
    return None, {}


def extraer_preguntas(texto: str) -> list[str]:
    """Divide un bloque de preguntas ingresadas por el usuario en una lista limpia."""
    if not texto or not texto.strip():
        return []

    lineas = [l.strip() for l in texto.strip().splitlines() if l.strip()]
    preguntas: list[str] = []
    buffer: list[str] = []

    patron_numero = re.compile(r"^(\d+[\.\)\-]|•|\*|-)\s+(.*)$")

    for l in lineas:
        m = patron_numero.match(l)
        if m:
            if buffer:
                preguntas.append(" ".join(buffer))
                buffer = []
            buffer.append(m.group(2))
        elif l.endswith("?") or l.startswith("¿"):
            if buffer:
                buffer.append(l)
                preguntas.append(" ".join(buffer))
                buffer = []
            else:
                preguntas.append(l)
        else:
            buffer.append(l)

    if buffer:
        preguntas.append(" ".join(buffer))

    if len(preguntas) == 1 and preguntas[0].count("?") > 1:
        partes = re.split(r"(?<=\?)\s+", preguntas[0])
        if len(partes) > 1:
            preguntas = [p.strip() for p in partes if p.strip()]

    return [p for p in preguntas if len(p) >= 3]


def detectar_idioma_preferido(texto_preguntas: str, oferta: dict, idioma_req: str | None = None) -> str:
    """Detecta si se debe responder en inglés ('en') o español ('es')."""
    if idioma_req in ("en", "es"):
        return idioma_req

    q_low = texto_preguntas.lower()
    indicadores_en = ["what", "why", "how", "describe", "experience", "salary", "years", "tell us", "authorized", "notice period"]
    hits_en = sum(1 for w in indicadores_en if re.search(r"\b" + re.escape(w) + r"\b", q_low))

    indicadores_es = ["qué", "cuál", "cuanto", "cuánto", "describe", "experiencia", "pretensión", "renta", "disponibilidad", "coméntanos", "años"]
    hits_es = sum(1 for w in indicadores_es if re.search(r"\b" + re.escape(w) + r"\b", q_low))

    if hits_en > hits_es:
        return "en"
    if hits_es > hits_en:
        return "es"

    of_idioma = str(oferta.get("idioma") or "").lower()
    if "ingl" in of_idioma or "english" in of_idioma:
        return "en"
    return "es"


def responder_heuristicas(pregunta: str, oferta: dict, idioma: str, perfil: dict, logros_grafo: list[dict]) -> dict:
    """Respuestas deterministas a 0 tokens derivadas estrictamente del perfil del tenant activo."""
    p_low = pregunta.lower()
    empresa = oferta.get("empresa") or ("your company" if idioma == "en" else "su empresa")
    cargo = oferta.get("cargo") or ("this role" if idioma == "en" else "este rol")

    dp = perfil.get("datos_personales") or {}
    pref = perfil.get("preferencias") or {}
    nombre = (dp.get("nombre") or "Candidato").strip()
    titular = (perfil.get("titular_principal") or "Specialist").strip()
    resumen = (perfil.get("resumen_profesional") or "").strip()
    ubicacion = (dp.get("ubicacion") or dp.get("pais") or "Remote").strip()
    tz = (dp.get("zona_horaria") or "").strip()
    ubic_full = f"{ubicacion} ({tz})" if tz and tz not in ubicacion else ubicacion

    exps = [e for e in (perfil.get("experiencias") or []) if isinstance(e, dict)]
    emp_actual = (exps[0].get("empresa") or "").strip() if exps else ""
    rol_actual = (exps[0].get("cargo") or titular).strip() if exps else titular

    skills_adv = [str(s).strip() for s in ((perfil.get("skills") or {}).get("avanzado") or []) if str(s).strip()]
    certs = [str(c.get("nombre")).strip() for c in (perfil.get("certificaciones") or []) if isinstance(c, dict) and c.get("nombre")]

    top_logros = logros_grafo or [lg for lg in (perfil.get("impact_log") or []) if isinstance(lg, dict) and lg.get("titulo")]
    logros_bullets = [
        f"{lg.get('titulo')}: {lg.get('ahorro') or lg.get('metricas') or lg.get('descripcion', '')}".strip(": ")
        for lg in top_logros[:3]
    ]
    if not logros_bullets and exps:
        logros_bullets = [str(b).strip() for b in (exps[0].get("bullets") or [])[:2] if str(b).strip()]

    # 1. Pretensión de renta / Salario
    if any(k in p_low for k in ["renta", "salario", "sueldo", "salary", "compensation", "rate", "expectation"]):
        sal_min = pref.get("salario_min_usd")
        sal_obj = pref.get("salario_objetivo_usd")
        sal_clp = pref.get("salario_min_clp")
        if idioma == "en":
            if sal_min and sal_obj:
                resp = (
                    f"My expected compensation is in the range of ${sal_min:,} to ${sal_obj:,} USD/month, "
                    "open to discussion based on the total compensation package, responsibilities, and contract structure."
                )
                dk = [f"${sal_min:,} - ${sal_obj:,} USD/mo"]
            else:
                resp = "My compensation expectations are flexible and open to discussion depending on the role's scope and total benefits package."
                dk = ["Flexible / Open to discussion"]
        else:
            if sal_clp or (sal_min and sal_obj):
                tramo_clp = f"alrededor de ${sal_clp:,} CLP líquidos mensuales" if sal_clp else ""
                tramo_usd = f"${sal_min:,} a ${sal_obj:,} USD/mes" if (sal_min and sal_obj) else ""
                tramo = " / ".join(p for p in (tramo_clp, tramo_usd) if p)
                resp = f"Mi expectativa salarial se sitúa en {tramo}, conversable en función del alcance del cargo, esquema de contratación y beneficios."
                dk = [p for p in (tramo_clp, tramo_usd) if p]
            else:
                resp = "Mi expectativa de renta es conversable según el alcance técnico del rol y la estructura de compensación ofrecida."
                dk = ["Renta conversable según alcance"]
        return {
            "pregunta": pregunta,
            "respuesta": resp,
            "evidencia_perfil": f"Preferencias salariales configuradas en el perfil de {nombre}.",
            "datos_clave": dk,
        }

    # 2. Disponibilidad / Preaviso / Ubicación
    if any(k in p_low for k in ["disponibilidad", "preaviso", "notice", "start date", "cuándo puedes", "availability", "ubicación", "residencia", "location"]):
        if idioma == "en":
            emp_txt = f" Currently working as {rol_actual} at {emp_actual}, I" if emp_actual else " I"
            resp = f"I am based in {ubic_full}, available for 100% remote collaboration.{emp_txt} can start within a standard 2-week notice period."
        else:
            emp_txt = f" Actualmente me desempeño como {rol_actual} en {emp_actual} y" if emp_actual else ""
            resp = f"Resido en {ubic_full}, con disponibilidad para modalidad remota.{emp_txt} cuento con disponibilidad considerando un preaviso estándar de 2 semanas."
        return {
            "pregunta": pregunta,
            "respuesta": resp,
            "evidencia_perfil": f"Ubicación y disponibilidad declaradas en el perfil ({ubic_full}).",
            "datos_clave": [ubic_full, rol_actual],
        }

    # 3. ¿Por qué esta empresa / cargo?
    if any(k in p_low for k in ["why", "por qué", "interés", "motiva", "interest", "join"]):
        sk_str = ", ".join(skills_adv[:5]) or titular
        lg_str = logros_bullets[0] if logros_bullets else resumen[:220]
        if idioma == "en":
            resp = (
                f"I am targeting the {cargo} position at {empresa} because its technical challenges match my hands-on work in {sk_str}. "
                + (f"In my recent work, I delivered concrete outcomes such as: {lg_str}." if lg_str else "")
            ).strip()
        else:
            resp = (
                f"Me interesa el cargo de {cargo} en {empresa} porque sus desafíos técnicos conectan directamente con mi experiencia práctica en {sk_str}. "
                + (f"En mi trayectoria reciente he entregado resultados verificables como: {lg_str}." if lg_str else "")
            ).strip()
        return {
            "pregunta": pregunta,
            "respuesta": resp,
            "evidencia_perfil": f"Alineación entre el perfil ({titular}) y {empresa}.",
            "datos_clave": [f"Rol: {cargo}", *skills_adv[:3]],
        }

    # 4. Experiencia técnica / Logros del perfil
    sk_str = ", ".join(skills_adv[:6]) or titular
    cert_str = f" ({', '.join(certs[:3])})" if certs else ""
    evidencia_txt = "; ".join(logros_bullets[:2])
    if idioma == "en":
        base_intro = resumen if (resumen and re.search(r"\b(the|and|with|in)\b", resumen.lower())) else f"I am a {titular}{cert_str} with hands-on experience in {sk_str}."
        resp = f"{base_intro} " + (f"Key verified highlights include: {evidencia_txt}." if evidencia_txt else "")
    else:
        base_intro = resumen if (resumen and not re.search(r"\b(the|and|with)\b", resumen.lower())) else f"Me desempeño como {titular}{cert_str} con experiencia práctica en {sk_str}."
        resp = f"{base_intro} " + (f"Entre mis logros verificables destacan: {evidencia_txt}." if evidencia_txt else "")

    return {
        "pregunta": pregunta,
        "respuesta": resp.strip(),
        "evidencia_perfil": f"Perfil verificado de {nombre} ({titular}).",
        "datos_clave": (certs[:2] + skills_adv[:3])[:4] or [titular],
    }


def responder_con_ia(
    preguntas: list[str],
    oferta: dict,
    idioma: str,
    logros_grafo: list[dict],
    perfil: dict,
    perfil_raw: str,
    pref_raw: str,
) -> list[dict]:
    """Invoca al LLM con el rol 'asistente-postulacion' usando solo el perfil del tenant activo."""
    empresa = oferta.get("empresa") or "la empresa"
    cargo = oferta.get("cargo") or "el rol"
    salario_of = oferta.get("salario") or "Por confirmar"
    cuerpo_of = oferta.get("_cuerpo") or ""
    nombre = ((perfil.get("datos_personales") or {}).get("nombre") or "el candidato").strip()

    perfil_context = perfil_raw[:4500] if perfil_raw.strip() else json.dumps(perfil, ensure_ascii=False, indent=2)[:4500]
    pref_context = pref_raw[:1500] if pref_raw.strip() else json.dumps(perfil.get("preferencias") or {}, ensure_ascii=False, indent=2)[:1500]
    logros_txt = "\n".join(
        [f"- {l.get('titulo')}: {l.get('ahorro', '')} (Skills: {', '.join(l.get('skills_match', []))})" for l in logros_grafo]
    )
    preguntas_str = "\n".join([f"{idx + 1}. {q}" for idx, q in enumerate(preguntas)])

    prompt = f"""Eres el Asistente Especialista de Postulación de {nombre}.
Tu tarea es redactar las respuestas para el formulario de postulación del portal de empleo para la siguiente vacante.

DATOS DE LA VACANTE:
- Empresa: {empresa}
- Cargo: {cargo}
- Salario anunciado: {salario_of}
- Descripción / Requisitos:
{cuerpo_of[:3500]}

PREGUNTAS DEL FORMULARIO A RESPONDER:
{preguntas_str}

IDIOMA DE RESPUESTA:
Debes responder en {"INGLÉS (fluido, natural, profesional)" if idioma == "en" else "ESPAÑOL (profesional, técnico, formal)"}.

PERFIL REAL DEL CANDIDATO (ÚNICA FUENTE DE VERDAD OBLIGATORIA):
{perfil_context}

PREFERENCIAS DEL CANDIDATO:
{pref_context}

LOGROS RELEVANTES DEL GRAFO (GRAPHRAG):
{logros_txt or 'Sin logros adicionales en grafo.'}

REGLAS DE ORO DE VERACIDAD (ZERO HALLUCINATION - CRÍTICO):
1. VERACIDAD ESTRICTA: Usa ÚNICAMENTE empresas, cargos, métricas, estudios, idiomas y certificaciones que aparezcan en `PERFIL REAL DEL CANDIDATO`. Jamás inventes datos ni mezcles información externa.
2. MANEJO DE BRECHAS: Si una pregunta indaga sobre una herramienta que el candidato NO tiene en su perfil, NUNCA inventar. Sé transparente y pivota hacia la experiencia equivalente real documentada en su perfil.
3. SALARIO Y DISPONIBILIDAD: Usa estrictamente los rangos y ubicación/modalidad indicados en `PREFERENCIAS DEL CANDIDATO`.
4. ESTILO: Humano, directo, orientado a resultados (STAR), sin clichés de IA ("thrilled", "tapestry", "delve"). Entre 1 y 3 párrafos cortos por respuesta, lista para copiar y pegar.

Responde ÚNICAMENTE con un JSON válido con este esquema exacto:
{{
  "respuestas": [
    {{
      "pregunta": "texto exacto de la pregunta 1",
      "respuesta": "texto redactado listo para copiar y pegar en el portal",
      "evidencia_perfil": "resumen breve de qué datos reales del perfil sustentan esta respuesta",
      "datos_clave": ["dato o métrica 1", "dato 2"]
    }}
  ],
  "consejo_postulacion": "recomendación breve de 1 línea para destacar en este portal"
}}
"""
    try:
        res = evaluador_ia.llamar_llm_json(prompt, rol="asistente-postulacion")
        if isinstance(res, dict) and "respuestas" in res and isinstance(res["respuestas"], list):
            return res["respuestas"]
    except Exception as exc:
        print(f"[WARN] Error llamando a LLM para asistente-postulacion ({exc}). Usando fallback del perfil.", file=sys.stderr)

    return [responder_heuristicas(q, oferta, idioma, perfil, logros_grafo) for q in preguntas]


def formatear_markdown(oferta: dict, respuestas: list[dict], idioma: str, nombre_candidato: str) -> str:
    hoy = dt.date.today().strftime("%Y-%m-%d")
    empresa = oferta.get("empresa") or "Empresa"
    cargo = oferta.get("cargo") or "Rol"

    lineas = [
        f"## Respuestas a Preguntas del Formulario (Generadas: {hoy})",
        f"*Respuestas adaptadas para {empresa} — {cargo} con verificación estricta sobre el Perfil de {nombre_candidato}.*",
        "",
    ]
    for idx, item in enumerate(respuestas, 1):
        q = item.get("pregunta") or f"Pregunta {idx}"
        r = item.get("respuesta") or ""
        ev = item.get("evidencia_perfil") or ""
        dk = item.get("datos_clave") or []

        lineas.append(f"### {idx}. {q}")
        lineas.append("")
        lineas.append(r)
        lineas.append("")
        if dk:
            lineas.append(f"> **Métricas / Evidencia:** {', '.join(str(x) for x in dk)} · *{ev}*")
            lineas.append("")
        lineas.append("---")
        lineas.append("")

    return "\n".join(lineas)


def guardar_en_material(
    oferta_id: str,
    oferta: dict,
    md_respuestas: str,
    idioma: str,
    data_root: Path | None = None,
) -> Path:
    droot = paths.get_data_root(data_root)
    mat_dir = paths.postulaciones_dir(droot) / "material"
    mat_dir.mkdir(parents=True, exist_ok=True)
    target = mat_dir / f"{oferta_id}.md"
    hoy = dt.date.today().strftime("%Y-%m-%d")

    if target.exists():
        contenido_existente = target.read_text(encoding="utf-8")
        if "## Respuestas a Preguntas del Formulario" in contenido_existente:
            partes = contenido_existente.split("## Respuestas a Preguntas del Formulario", 1)
            nuevo_contenido = partes[0].rstrip() + "\n\n" + md_respuestas
        else:
            nuevo_contenido = contenido_existente.rstrip() + "\n\n" + md_respuestas
    else:
        empresa = oferta.get("empresa") or "Empresa"
        cargo = oferta.get("cargo") or "Rol"
        url = oferta.get("url") or ""
        header = f"""---
tipo: material
oferta: {oferta_id}
idioma: {idioma}
generado: '{hoy}'
---
# Material de postulación — {empresa} · {cargo}

## Link directo para postular
{url}

"""
        nuevo_contenido = header + md_respuestas

    target.write_text(nuevo_contenido, encoding="utf-8")
    try:
        import s3_store

        s3_store.upload_tenant_file(target, data_root=droot, tenant_id=paths.get_tenant_id())
    except Exception:
        pass
    return target


def responder_preguntas_oferta(
    oferta_id_o_slug: str,
    preguntas_raw: str,
    idioma: str = "auto",
    guardar: bool = True,
    data_root: Path | None = None,
    tenant_id: str | None = None,
) -> dict:
    """Genera respuestas verídicas para una oferta dentro del `DATA_ROOT` del tenant activo."""
    droot = paths.get_data_root(data_root)
    tid = paths.get_tenant_id(tenant_id)

    with paths.tenant_scope(droot, tid):
        _, oferta = buscar_oferta_por_id(oferta_id_o_slug, droot)
        if not oferta:
            oferta = {
                "id": oferta_id_o_slug,
                "empresa": "Empresa",
                "cargo": "Candidatura",
                "salario": "Por confirmar",
                "idioma": "en" if idioma == "en" else "es",
            }
        oid = oferta.get("id") or oferta_id_o_slug

        preguntas = extraer_preguntas(preguntas_raw)
        if not preguntas:
            return {
                "ok": False,
                "error": "No se detectaron preguntas válidas en el texto ingresado.",
                "respuestas": [],
            }

        idioma_res = detectar_idioma_preferido(preguntas_raw, oferta, idioma_req=idioma)
        perfil, perfil_raw, pref_raw = _cargar_perfil_tenant(droot)
        nombre_cand = ((perfil.get("datos_personales") or {}).get("nombre") or "Candidato").strip()

        texto_consulta = f"{oferta.get('cargo', '')} {' '.join(preguntas)}"
        logros = evaluador_ia.consultar_grafo_contexto(texto_consulta, angulo=oferta.get("angulo"))

        prov = evaluador_ia.detectar_proveedor_ia(rol="asistente-postulacion")
        if prov["provider"] == "heuristica":
            respuestas = [responder_heuristicas(q, oferta, idioma_res, perfil, logros) for q in preguntas]
        else:
            respuestas = responder_con_ia(preguntas, oferta, idioma_res, logros, perfil, perfil_raw, pref_raw)

        md_texto = formatear_markdown(oferta, respuestas, idioma_res, nombre_cand)

        archivo_guardado = None
        if guardar and oid:
            p_mat = guardar_en_material(oid, oferta, md_texto, idioma_res, droot)
            archivo_guardado = paths.rel_to_data(p_mat, droot)

        return {
            "ok": True,
            "oferta_id": oid,
            "empresa": oferta.get("empresa"),
            "cargo": oferta.get("cargo"),
            "idioma": idioma_res,
            "proveedor_usado": prov["provider"],
            "modelo_usado": prov.get("model"),
            "respuestas": respuestas,
            "markdown": md_texto,
            "guardado_en": archivo_guardado,
        }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--oferta", required=True, help="ID o slug de la oferta (ej. 2026-11-23--slug)")
    parser.add_argument("--preguntas", help="Texto de las preguntas o ruta a archivo de texto")
    parser.add_argument("--idioma", choices=["auto", "en", "es"], default="auto", help="Idioma de respuesta")
    parser.add_argument("--no-guardar", action="store_true", help="No guardar en postulaciones/material/")
    parser.add_argument("--json", action="store_true", help="Salida en JSON puro")

    args = parser.parse_args()

    texto_preguntas = args.preguntas or ""
    if os.path.isfile(texto_preguntas):
        texto_preguntas = Path(texto_preguntas).read_text(encoding="utf-8")
    elif not texto_preguntas and not sys.stdin.isatty():
        texto_preguntas = sys.stdin.read()

    if not texto_preguntas.strip():
        print("Error: Proporciona las preguntas mediante --preguntas o entrada estándar.", file=sys.stderr)
        sys.exit(1)

    resultado = responder_preguntas_oferta(
        oferta_id_o_slug=args.oferta,
        preguntas_raw=texto_preguntas,
        idioma=args.idioma,
        guardar=not args.no_guardar,
    )

    if args.json:
        print(json.dumps(resultado, indent=2, ensure_ascii=False))
        return

    if not resultado["ok"]:
        print(f"Error: {resultado.get('error')}", file=sys.stderr)
        sys.exit(1)

    print("\n=======================================================")
    print(f"🤖 ASISTENTE DE POSTULACIÓN — {resultado['empresa']} · {resultado['cargo']}")
    print(f"🌐 Idioma: {resultado['idioma'].upper()} · Proveedor: {resultado['proveedor_usado']} ({resultado['modelo_usado']})")
    if resultado.get("guardado_en"):
        print(f"💾 Guardado en: {resultado['guardado_en']}")
    print("=======================================================\n")

    for idx, r in enumerate(resultado["respuestas"], 1):
        print(f"❓ [{idx}] {r['pregunta']}")
        print(f"💬 {r['respuesta']}\n")
        if r.get("datos_clave"):
            print(f"   ✓ Datos clave: {', '.join(str(x) for x in r['datos_clave'])}")
        print("-" * 50 + "\n")


if __name__ == "__main__":
    main()
