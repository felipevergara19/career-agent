#!/usr/bin/env python3
"""
Ensamblador dinámico y bilingüe (ES / EN) de CVs ATS (Markdown + HTML + PDF vía render_cv.py).
100% Multi-Tenant (`CAREER_DATA_DIR` / `paths.get_data_root()`): cero datos personales
hardcodeados en código; todo proviene del directorio `perfil/` aislado del usuario activo.
"""

from __future__ import annotations

import argparse
import datetime
import json
import re
import subprocess
import sys
from pathlib import Path
from typing import Any

import yaml

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import angulo_policy  # noqa: E402
import paths  # noqa: E402

ROOT = paths.CODE_ROOT
RENDER_SCRIPT = ROOT / ".agents" / "skills" / "adaptador-cv" / "scripts" / "render_cv.py"

ESTADOS_PRESERVAR = {"cv_generado", "postulado", "entrevista_hr", "entrevista_tecnica", "oferta"}
ESTADOS_ARCHIVADOS = {"descartada", "rechazada", "sin_respuesta"}


def _slug(text: str, fallback: str = "candidato") -> str:
    s = (text or "").lower()
    for a, b in (("á", "a"), ("é", "e"), ("í", "i"), ("ó", "o"), ("ú", "u"), ("ñ", "n")):
        s = s.replace(a, b)
    s = re.sub(r"[^a-z0-9]+", "-", s).strip("-")
    return s[:48] or fallback


def _cargar_perfil(data_root: Path | None = None) -> dict:
    droot = paths.get_data_root(data_root)
    sp = paths.perfil_dir(droot) / "perfil-estructurado.json"
    if sp.is_file():
        try:
            data = json.loads(sp.read_text(encoding="utf-8"))
            if isinstance(data, dict):
                return data
        except Exception:
            pass

    import perfil_builder

    with paths.tenant_scope(droot, paths.get_tenant_id()):
        return perfil_builder.cargar_perfil_estructurado()


def _cargar_bloques_curados(perfil: dict, data_root: Path | None = None) -> dict[str, Any] | None:
    droot = paths.get_data_root(data_root)
    cv_bloques_path = paths.perfil_dir(droot) / "cv-bloques.yaml"
    if not cv_bloques_path.is_file():
        return None
    try:
        data = yaml.safe_load(cv_bloques_path.read_text(encoding="utf-8")) or {}
    except Exception:
        return None
    if not isinstance(data, dict) or not isinstance(data.get("angulos"), dict):
        return None
    cand_name = str((data.get("candidato") or {}).get("nombre") or "").strip().lower()
    prof_name = str((perfil.get("datos_personales") or {}).get("nombre") or "").strip().lower()
    if cand_name and prof_name and cand_name.split()[0] != prof_name.split()[0]:
        return None
    sp = paths.perfil_dir(droot) / "perfil-estructurado.json"
    if sp.is_file() and cv_bloques_path.stat().st_mtime < sp.stat().st_mtime:
        print(
            "[AVISO] perfil/cv-bloques.yaml es más antiguo que perfil/perfil-estructurado.json; "
            "podría ocultar actualizaciones recientes.",
            file=sys.stderr,
        )
    return data


def _priorizar_por_keywords(items: list[str], keywords: list[str]) -> list[str]:
    if not keywords:
        return items
    kws = [k.lower() for k in keywords if k]

    def _score(txt: str) -> int:
        low = txt.lower()
        return sum(1 for k in kws if k in low)

    return sorted(items, key=_score, reverse=True)


def _adaptar_con_ia_si_disponible(
    perfil: dict,
    oferta_meta: dict | None,
    angulo: str,
    idioma: str,
) -> dict | None:
    """Pide al rol `adaptador-cv` adaptar titular, resumen y bullets usando SOLO hechos reales del perfil del usuario."""
    import evaluador_ia

    prov = evaluador_ia.detectar_proveedor_ia(rol="adaptador-cv")
    if prov["provider"] == "heuristica":
        return None

    perfil_filtrado = angulo_policy.filtrar_perfil_por_angulo(perfil, angulo)
    idioma_txt = "English" if idioma == "en" else "Spanish (Español)"
    oferta_ctx = json.dumps(oferta_meta, ensure_ascii=False, indent=2) if oferta_meta else f"Base CV focused on area '{angulo}'"
    perfil_ctx = json.dumps(
        {
            "datos_personales": {
                "nombre": (perfil_filtrado.get("datos_personales") or {}).get("nombre"),
                "idiomas": (perfil_filtrado.get("datos_personales") or {}).get("idiomas"),
            },
            "titular_principal": perfil_filtrado.get("titular_principal"),
            "resumen_profesional": perfil_filtrado.get("resumen_profesional"),
            "skills": perfil_filtrado.get("skills"),
            "experiencias": perfil_filtrado.get("experiencias"),
            "proyectos": perfil_filtrado.get("proyectos"),
            "impact_log": perfil_filtrado.get("impact_log"),
            "certificaciones": perfil_filtrado.get("certificaciones"),
        },
        ensure_ascii=False,
        indent=2,
    )[:12000]

    prompt = f"""Eres un redactor experto en CVs optimizados para ATS (Applicant Tracking Systems).
Adapta el CV del candidato al idioma **{idioma_txt}** y al objetivo indicado.

REGLA DE VERACIDAD ESTRICTA Y ESTILO DEL RESUMEN PROFESIONAL:
- NUNCA inventes empresas, métricas, años, títulos, ni tecnologías que no estén en el perfil real del candidato.
- En el `resumen` (Professional Summary / Resumen Profesional): NUNCA menciones nombres de empleadores ni números sueltos fuera de contexto. Presenta al candidato como un profesional integral destacando su especialidad principal, certificaciones vigentes, idiomas y stack real comprobado en `PERFIL REAL DEL CANDIDATO`.
- Solo reordena, traduce con precisión y redacta en formato ATS los hechos reales proporcionados.
- Nunca dejes oraciones ni palabras cortadas.

=== PERFIL REAL DEL CANDIDATO ===
{perfil_ctx}

=== OBJETIVO / OFERTA ===
{oferta_ctx}

Responde ÚNICAMENTE con un JSON válido:
{{
  "titular": "Titular ATS de 1 línea en {idioma_txt}",
  "resumen": "Resumen profesional de 3 líneas completas en {idioma_txt} con énfasis en capacidades reales",
  "experiencias": [
    {{
      "empresa": "Nombre exacto",
      "cargo": "Cargo traducido/exacto en {idioma_txt}",
      "periodo": "Periodo exacto",
      "ubicacion": "Ubicación",
      "bullets": ["3-5 bullets ATS concisos en {idioma_txt} priorizando logros reales alineados al objetivo"]
    }}
  ]
}}
"""
    try:
        return evaluador_ia.llamar_llm_json(prompt, rol="adaptador-cv")
    except Exception:
        return None


def _ensamblar_desde_bloques(
    bloques: dict[str, Any],
    angulo: str,
    idioma: str,
    custom_headline: str | None,
    custom_summary: str | None,
    oferta_meta: dict | None,
    ia_data: dict | None,
    es_base: bool,
) -> tuple[str, str]:
    cand = bloques.get("candidato") or {}
    angulos = bloques.get("angulos") or {}
    angulo_key = angulo if angulo in angulos else "base"
    if angulo_key not in angulos:
        angulo_key = next(iter(angulos))
    lang_map = angulos[angulo_key]
    blk = lang_map.get(idioma) or lang_map.get("es") or next(iter(lang_map.values()))

    nombre = str(cand.get("nombre") or "Candidato").strip()
    nombre_slug = _slug(nombre, fallback="candidato")

    partes_contacto = []
    if cand.get("email"):
        partes_contacto.append(f"[{cand['email']}](mailto:{cand['email']})")
    if cand.get("telefono"):
        partes_contacto.append(str(cand["telefono"]))
    if cand.get("linkedin"):
        lbl = re.sub(r"^https?://(www\.)?", "", str(cand["linkedin"])).rstrip("/")
        partes_contacto.append(f"[{lbl}]({cand['linkedin']})")
    if cand.get("github"):
        lbl = re.sub(r"^https?://(www\.)?", "", str(cand["github"])).rstrip("/")
        partes_contacto.append(f"[{lbl}]({cand['github']})")
    contacto_line = " | ".join(partes_contacto)

    ubic_map = cand.get("ubicacion") or {}
    ubicacion_line = ubic_map.get(idioma) if isinstance(ubic_map, dict) else str(ubic_map or "")

    kws_target: list[str] = []
    if oferta_meta:
        kws_target.extend(oferta_meta.get("keywords") or [])
        if oferta_meta.get("cargo"):
            kws_target.append(str(oferta_meta["cargo"]))

    titular = custom_headline or (ia_data.get("titular") if ia_data else None) or blk.get("titular") or ""
    summary = custom_summary or (ia_data.get("resumen") if ia_data else None) or blk.get("resumen") or ""

    skills_lines = []
    for grp in blk.get("skills") or []:
        tags = list(grp.get("tags") or [])
        if tags:
            skills_lines.append(f"- **{grp['label']}:** {', '.join(tags)}")

    soft_list = list((cand.get("soft_skills") or {}).get(idioma) or [])
    exps = (ia_data.get("experiencias") if ia_data and ia_data.get("experiencias") else None) or (blk.get("experiencias") or [])

    exp_blocks = []
    for idx_e, exp in enumerate(exps):
        emp = exp.get("empresa") or "Empresa"
        cargo = exp.get("cargo") or ""
        periodo = exp.get("periodo") or ""
        ubic = exp.get("ubicacion") or ""
        header = f"### **{emp}**" + (f" — *{cargo}*" if cargo else "")
        sub_parts = [p for p in (ubic, periodo) if p]
        sub = f"*{' | '.join(sub_parts)}*" if sub_parts else ""
        raw_bullets = [str(b).strip() for b in (exp.get("bullets") or []) if str(b).strip()]
        bullets = _priorizar_por_keywords(raw_bullets, kws_target) if (idx_e == 0 and kws_target and len(raw_bullets) > 1) else raw_bullets
        b_md = "\n".join(f"- {b}" for b in bullets)
        exp_blocks.append("\n".join(p for p in (header, sub, b_md) if p))

    proj = blk.get("proyecto")
    proj_lines = []
    if isinstance(proj, dict) and proj.get("name") and proj.get("highlights"):
        title = f"[{proj['name']}]({proj['url']})" if proj.get("url") else proj["name"]
        date_s = f" ({proj['date']})" if proj.get("date") else ""
        proj_lines.append(f"### **{title}**{date_s}")
        for h in proj["highlights"]:
            proj_lines.append(f"- {h}")

    edu_lines = []
    for ed in (cand.get("educacion") or {}).get(idioma) or []:
        per = f" ({ed['periodo']})" if ed.get("periodo") else ""
        edu_lines.append(f"- **{ed['titulo']}** — {ed['institucion']}{per}")

    certs_raw = (cand.get("certificaciones") or {}).get(idioma) or []
    if certs_raw:
        cert_parts = []
        for c in certs_raw:
            ent = c.get("entidad") or ""
            fec = c.get("fecha") or ""
            tail = f" — {ent}" + (f" ({fec})" if fec else "") if ent else (f" ({fec})" if fec else "")
            cert_parts.append(f"**{c['nombre']}**{tail}")
        lbl_c = "Certifications" if idioma == "en" else "Certificaciones"
        edu_lines.append(f"- **{lbl_c}:** {' | '.join(cert_parts)}")

    langs_raw = (cand.get("idiomas") or {}).get(idioma) or []
    if langs_raw:
        lang_parts = [f"{lg['nombre']} ({lg['nivel']})" for lg in langs_raw if lg.get("nombre")]
        lbl_l = "Languages" if idioma == "en" else "Idiomas"
        edu_lines.append(f"- **{lbl_l}:** {' | '.join(lang_parts)}")

    if idioma == "en":
        sec_summary = "## PROFESSIONAL SUMMARY"
        sec_skills = "## CORE TECHNICAL SKILLS"
        sec_soft = "## SOFT SKILLS"
        sec_exp = "## PROFESSIONAL EXPERIENCE"
        sec_proj = "## FEATURED OPEN-SOURCE PROJECT"
        sec_edu = "## EDUCATION & CERTIFICATIONS"
    else:
        sec_summary = "## RESUMEN PROFESIONAL"
        sec_skills = "## COMPETENCIAS TÉCNICAS PRINCIPALES"
        sec_soft = "## HABILIDADES BLANDAS"
        sec_exp = "## EXPERIENCIA PROFESIONAL"
        sec_proj = "## PROYECTO OPEN-SOURCE DESTACADO"
        sec_edu = "## EDUCACIÓN Y CERTIFICACIONES"

    hoy = datetime.date.today().strftime("%Y-%m-%d")
    angulo_clean = _slug(angulo_key, fallback="base")
    fm: dict[str, Any] = {
        "tipo": "cv",
        "angulo": angulo_clean,
        "idioma": idioma,
        "base": bool(es_base),
        "generado": hoy,
        "kpis": blk.get("kpis") if isinstance(blk.get("kpis"), list) else [],
    }
    fm_yaml = yaml.safe_dump(fm, allow_unicode=True, sort_keys=False, width=1000).strip()

    md_parts = [
        "---",
        fm_yaml,
        "---",
        "",
        f"# {nombre.upper()}",
        f"**{titular}**",
    ]
    if ubicacion_line:
        md_parts.append(ubicacion_line)
    md_parts.extend([contacto_line, "", "---", "", sec_summary, summary, "", sec_skills, *skills_lines, ""])
    if soft_list:
        md_parts.extend([sec_soft, f"- {', '.join(soft_list)}", ""])
    if exp_blocks:
        md_parts.extend([sec_exp, "", "\n\n".join(exp_blocks), ""])
    if proj_lines:
        md_parts.extend([sec_proj, "", "\n".join(proj_lines), ""])
    if edu_lines:
        md_parts.extend([sec_edu, *edu_lines, ""])

    return "\n".join(md_parts), nombre_slug


def ensamblar_cv(
    angulo: str = "base",
    idioma: str = "es",
    custom_headline: str | None = None,
    custom_summary: str | None = None,
    oferta_meta: dict | None = None,
    usar_ia: bool = False,
    es_base: bool = False,
    data_root: Path | None = None,
) -> tuple[str, str]:
    droot = paths.get_data_root(data_root)
    perfil_raw = _cargar_perfil(droot)
    perfil = angulo_policy.filtrar_perfil_por_angulo(perfil_raw, angulo)
    idioma = "en" if str(idioma).lower().startswith("en") else "es"

    ia_data = _adaptar_con_ia_si_disponible(perfil, oferta_meta, angulo, idioma) if usar_ia else None

    bloques = _cargar_bloques_curados(perfil, droot)
    if bloques is not None:
        return _ensamblar_desde_bloques(
            bloques=bloques,
            angulo=angulo,
            idioma=idioma,
            custom_headline=custom_headline,
            custom_summary=custom_summary,
            oferta_meta=oferta_meta,
            ia_data=ia_data,
            es_base=es_base,
        )

    dp = perfil.get("datos_personales") or {}
    pref = perfil.get("preferencias") or {}
    nombre = (dp.get("nombre") or "CANDIDATO").strip()
    nombre_slug = _slug(nombre, fallback="candidato")

    partes_contacto = []
    if dp.get("email"):
        partes_contacto.append(f"[{dp['email']}](mailto:{dp['email']})")
    if dp.get("telefono"):
        partes_contacto.append(dp["telefono"])
    if dp.get("linkedin"):
        lbl = re.sub(r"^https?://(www\.)?", "", dp["linkedin"]).rstrip("/")
        partes_contacto.append(f"[{lbl}]({dp['linkedin']})")
    if dp.get("github"):
        lbl = re.sub(r"^https?://(www\.)?", "", dp["github"]).rstrip("/")
        partes_contacto.append(f"[{lbl}]({dp['github']})")
    if dp.get("portafolio"):
        lbl = re.sub(r"^https?://(www\.)?", "", dp["portafolio"]).rstrip("/")
        partes_contacto.append(f"[{lbl}]({dp['portafolio']})")
    contacto_line = " | ".join(partes_contacto) or "email@ejemplo.com"

    ubic_base = (dp.get("ubicacion") or dp.get("pais") or "").split("(", 1)[0].strip()
    mod = pref.get("modalidad") or "remoto_100"
    mod_txt = ("100% Remote" if idioma == "en" else "100% Remoto") if mod == "remoto_100" else ""
    tz = dp.get("zona_horaria") or ""
    ubicacion_line = " · ".join(p for p in (ubic_base, mod_txt) if p)
    if tz:
        ubicacion_line = f"{ubicacion_line} ({tz})" if ubicacion_line else tz

    idiomas_list = [
        f"{i.get('idioma')} ({i.get('nivel', '')})".strip()
        for i in (dp.get("idiomas") or [])
        if isinstance(i, dict) and i.get("idioma")
    ]

    area_obj = next((a for a in (pref.get("areas") or []) if a.get("slug") == angulo), None)
    kws_target: list[str] = []
    if oferta_meta:
        kws_target.extend(oferta_meta.get("keywords") or [])
        if oferta_meta.get("cargo"):
            kws_target.append(str(oferta_meta["cargo"]))
    if area_obj:
        kws_target.extend(area_obj.get("keywords") or [])

    titular = (
        custom_headline
        or (ia_data.get("titular") if ia_data else None)
        or perfil.get("titular_principal")
        or (" · ".join((pref.get("puestos_objetivo") or [])[:2]))
        or "Professional Profile"
    )
    summary = (
        custom_summary
        or (ia_data.get("resumen") if ia_data else None)
        or perfil.get("resumen_profesional")
        or ("Results-oriented professional." if idioma == "en" else "Profesional orientado a resultados.")
    )

    sk = perfil.get("skills") or {}
    sk_adv = _priorizar_por_keywords(list(sk.get("avanzado") or []), kws_target)
    sk_int = _priorizar_por_keywords(list(sk.get("intermedio") or []), kws_target)
    skills_lines = []
    if sk_adv:
        lbl = "Core & Production Skills" if idioma == "en" else "Competencias Principales"
        skills_lines.append(f"- **{lbl}:** {', '.join(sk_adv[:12])}")
    if sk_int:
        lbl = "Tools & Working Knowledge" if idioma == "en" else "Herramientas Adicionales"
        skills_lines.append(f"- **{lbl}:** {', '.join(sk_int[:10])}")
    if not skills_lines:
        skills_lines.append("- *(Completa tus skills en Mi Perfil)*")

    exps = (ia_data.get("experiencias") if ia_data and ia_data.get("experiencias") else None) or (perfil.get("experiencias") or [])
    exp_blocks = []
    for exp in exps:
        emp = exp.get("empresa") or "Empresa"
        cargo = exp.get("cargo") or ""
        periodo = exp.get("periodo") or ""
        ubic = exp.get("ubicacion") or ""
        header = f"### **{emp}**" + (f" — *{cargo}*" if cargo else "")
        sub_parts = [p for p in (ubic, periodo) if p]
        sub = f"*{' | '.join(sub_parts)}*" if sub_parts else ""
        bullets = _priorizar_por_keywords([str(b).strip() for b in (exp.get("bullets") or []) if str(b).strip()], kws_target)
        b_md = "\n".join(f"- {b}" for b in bullets)
        exp_blocks.append("\n".join(p for p in (header, sub, b_md) if p))

    proj_blocks = []
    for proj in (perfil.get("proyectos") or [])[:2]:
        if not isinstance(proj, dict) or not proj.get("nombre"):
            continue
        p_name = proj["nombre"]
        p_url = proj.get("url") or ""
        p_title = f"[{p_name}]({p_url})" if p_url else p_name
        p_date = f" ({proj['fecha']})" if proj.get("fecha") else ""
        p_lines = [f"### **{p_title}**{p_date}"]
        if proj.get("stack"):
            lbl_st = "Stack" if idioma == "en" else "Tecnologías"
            p_lines.append(f"- **{lbl_st}:** {', '.join(proj['stack'][:8])}")
        for h in (proj.get("highlights") or [])[:2]:
            p_lines.append(f"- {h}")
        proj_blocks.append("\n".join(p_lines))

    edu_lines = []
    for ed in perfil.get("educacion") or []:
        if isinstance(ed, dict) and ed.get("titulo"):
            inst = f" — {ed['institucion']}" if ed.get("institucion") else ""
            per = f" ({ed['periodo']})" if ed.get("periodo") else ""
            edu_lines.append(f"- **{ed['titulo']}**{inst}{per}")
    certs = [
        f"**{c['nombre']}**" + (f" ({' · '.join(p for p in (c.get('entidad'), c.get('fecha')) if p)})" if (c.get("entidad") or c.get("fecha")) else "")
        for c in (perfil.get("certificaciones") or [])
        if isinstance(c, dict) and c.get("nombre")
    ]
    if certs:
        lbl = "Certifications" if idioma == "en" else "Certificaciones"
        edu_lines.append(f"- **{lbl}:** {' | '.join(certs)}")
    if idiomas_list:
        lbl = "Languages" if idioma == "en" else "Idiomas"
        edu_lines.append(f"- **{lbl}:** {' | '.join(idiomas_list)}")

    if idioma == "en":
        sec_summary = "## PROFESSIONAL SUMMARY"
        sec_skills = "## CORE SKILLS"
        sec_exp = "## PROFESSIONAL EXPERIENCE"
        sec_proj = "## TECHNICAL PROJECTS"
        sec_edu = "## EDUCATION & CERTIFICATIONS"
    else:
        sec_summary = "## RESUMEN PROFESIONAL"
        sec_skills = "## COMPETENCIAS PRINCIPALES"
        sec_exp = "## EXPERIENCIA PROFESIONAL"
        sec_proj = "## PROYECTOS TÉCNICOS"
        sec_edu = "## EDUCACIÓN Y CERTIFICACIONES"

    hoy = datetime.date.today().strftime("%Y-%m-%d")
    angulo_clean = _slug(angulo, fallback="base")
    md_parts = [
        "---",
        "tipo: cv",
        f"angulo: {angulo_clean}",
        f"idioma: {idioma}",
        f"base: {'true' if es_base else 'false'}",
        f"generado: '{hoy}'",
        "---",
        "",
        f"# {nombre.upper()}",
        f"**{titular}**",
    ]
    if ubicacion_line:
        md_parts.append(ubicacion_line)
    md_parts.extend([contacto_line, "", "---", "", sec_summary, summary, "", sec_skills, *skills_lines, ""])
    if exp_blocks:
        md_parts.extend([sec_exp, "", "\n\n".join(exp_blocks), ""])
    if proj_blocks:
        md_parts.extend([sec_proj, "", "\n\n".join(proj_blocks), ""])
    if edu_lines:
        md_parts.extend([sec_edu, *edu_lines, ""])

    return "\n".join(md_parts), nombre_slug


def _resumen_logro_perfil(perfil: dict, angulo: str, idioma: str) -> str:
    """Extrae el logro real más representativo del perfil del tenant activo (0 tokens, cero datos ajenos)."""
    logros = [lg for lg in (perfil.get("impact_log") or []) if isinstance(lg, dict) and lg.get("titulo")]
    seleccion = next((lg for lg in logros if str(lg.get("angulo") or "").lower() == angulo.lower()), None)
    if not seleccion and logros:
        seleccion = logros[0]
    if seleccion:
        desc = str(seleccion.get("descripcion") or seleccion.get("titulo") or "").strip()
        ahorro = str(seleccion.get("ahorro") or seleccion.get("metricas") or "").strip()
        if ahorro and ahorro.lower() not in desc.lower():
            return f"{desc} ({ahorro})"
        return desc
    exps = perfil.get("experiencias") or []
    if exps and isinstance(exps[0], dict):
        bullets = [str(b).strip() for b in (exps[0].get("bullets") or []) if str(b).strip()]
        if bullets:
            return bullets[0]
    return (
        "Delivered measurable technical and operational improvements across production environments."
        if idioma == "en"
        else "Entregué mejoras técnicas y operacionales medibles en entornos productivos."
    )


def generar_material_base(
    oferta_meta: dict,
    idioma: str,
    angulo: str,
    perfil: dict | None = None,
    data_root: Path | None = None,
    titular_override: str | None = None,
    skills_override: list[str] | None = None,
) -> Path | None:
    """Genera postulaciones/material/<id>.md dentro de DATA_ROOT a 0 tokens,
    usando exclusivamente los datos reales del perfil del usuario activo."""
    oid = str(oferta_meta.get("id") or "").strip()
    if not oid:
        return None
    droot = paths.get_data_root(data_root)
    mat_dir = paths.postulaciones_dir(droot) / "material"
    mat_dir.mkdir(parents=True, exist_ok=True)
    mat_path = mat_dir / f"{oid}.md"
    if mat_path.exists():
        return mat_path

    perfil_raw = perfil or _cargar_perfil(droot)
    perfil_data = angulo_policy.filtrar_perfil_por_angulo(perfil_raw, angulo)
    dp = perfil_data.get("datos_personales") or {}
    pref = perfil_data.get("preferencias") or {}
    nombre = str(dp.get("nombre") or "Candidato").strip()
    overrides = perfil_raw.get("perfil_angulos") if isinstance(perfil_raw.get("perfil_angulos"), dict) else {}
    ang_norm = angulo_policy._norm_angulo(angulo)
    ang_titular = (overrides.get(ang_norm) or {}).get("titular") if isinstance(overrides.get(ang_norm), dict) else None
    titular = str(titular_override or ang_titular or perfil_data.get("titular_principal") or "Specialist").strip()
    ubicacion = str(dp.get("ubicacion") or dp.get("pais") or "Remote").strip()
    tz = str(dp.get("zona_horaria") or "").strip()
    ubic_txt = f"{ubicacion} ({tz})" if tz and tz not in ubicacion else ubicacion

    exps = [e for e in (perfil_data.get("experiencias") or []) if isinstance(e, dict)]
    emp_actual = str(exps[0].get("empresa") or "").strip() if exps else ""
    rol_actual = str(exps[0].get("cargo") or titular).strip() if exps else titular

    certs = [str(c.get("nombre")).strip() for c in (perfil_data.get("certificaciones") or []) if isinstance(c, dict) and c.get("nombre")]
    idiomas_txt = ", ".join(
        f"{i.get('idioma')} ({i.get('nivel', '')})".strip()
        for i in (dp.get("idiomas") or [])
        if isinstance(i, dict) and i.get("idioma")
    ) or ("English / Spanish" if idioma == "en" else "Español / Inglés")
    if skills_override:
        skills_top = ", ".join(str(s).strip() for s in skills_override[:5] if str(s).strip()) or titular
    else:
        skills_top = ", ".join(list((perfil_data.get("skills") or {}).get("avanzado") or [])[:5]) or titular

    sal_min = pref.get("salario_min_usd")
    sal_obj = pref.get("salario_objetivo_usd")
    sal_clp = pref.get("salario_min_clp")
    if sal_min and sal_obj:
        sal_pref_en = f"${sal_min:,} - ${sal_obj:,} USD/month (flexible based on scope and benefits)"
        sal_pref_es = f"${sal_min:,} - ${sal_obj:,} USD/mes" + (f" (o desde ${sal_clp:,} CLP líquidos)" if sal_clp else "") + " conversable según alcance"
    else:
        sal_pref_en = "Open to discussion based on role scope and total compensation package"
        sal_pref_es = "Conversable según el alcance del rol y estructura de compensación"

    empresa = str(oferta_meta.get("empresa") or "la empresa").strip()
    cargo = str(oferta_meta.get("cargo") or "el cargo").strip()
    url = str(oferta_meta.get("url") or "").strip()
    salario = str(oferta_meta.get("salario") or "").strip()
    hoy = datetime.date.today().strftime("%Y-%m-%d")
    logro_txt = _resumen_logro_perfil(perfil_data, angulo, idioma)
    certs_txt = ", ".join(certs[:4]) if certs else ("Continuous technical training" if idioma == "en" else "Formación técnica continua")

    if idioma == "en":
        sal_txt = salario if (salario and "confirmar" not in salario.lower()) else sal_pref_en
        actual_clause = f"currently working as {rol_actual} at {emp_actual}" if emp_actual else f"focused on {titular}"
        contenido = f"""---
tipo: material
oferta: {oid}
idioma: en
generado: '{hoy}'
---
# Material de postulación — {empresa} · {cargo}

## Link para postular
{url}

## Cover letter (borrador base — personaliza 1 detalle de {empresa} antes de enviar)
Hi {empresa} team,

I just applied for the {cargo} role. I am a {titular} based in {ubic_txt}, {actual_clause}.

Relevant highlight from my recent work: {logro_txt}

Happy to share concrete details from those projects if helpful.

{nombre}

## Nota para el recruiter / Hiring Manager en LinkedIn (≤ 260 caracteres)
Hi! Just applied for the {cargo} role at {empresa}. I work as {rol_actual} ({ubicacion}) with hands-on experience in {skills_top}. Happy to connect!

## Respuestas a preguntas frecuentes del formulario
- **Relevant project / achievement:** {logro_txt}
- **Certifications & languages:** {certs_txt}. Languages: {idiomas_txt}.
- **Salary expectations:** {sal_txt}
- **Notice period / availability / timezone:** Standard 2 weeks notice (negotiable). Based in {ubic_txt}, 100% remote ready.
"""
    else:
        sal_txt = salario if (salario and "confirmar" not in salario.lower()) else sal_pref_es
        actual_clause = f"actualmente desempeñándome como {rol_actual} en {emp_actual}" if emp_actual else f"con foco en {titular}"
        contenido = f"""---
tipo: material
oferta: {oid}
idioma: es
generado: '{hoy}'
---
# Material de postulación — {empresa} · {cargo}

## Link para postular
{url}

## Cover letter (borrador base — personaliza 1 detalle de {empresa} antes de enviar)
Hola equipo de {empresa},

Acabo de postular al cargo de {cargo}. Soy {titular} ubicado en {ubic_txt}, {actual_clause}.

Como referencia directa de mi trabajo reciente: {logro_txt}

Si les resulta útil, feliz de conversar en detalle sobre cómo abordamos esos proyectos.

{nombre}

## Nota para el recruiter / Hiring Manager en LinkedIn (≤ 260 caracteres)
Hola! Acabo de postular a {cargo} en {empresa}. Me desempeño como {rol_actual} con experiencia práctica en {skills_top}. Quedo atento por si hace sentido conversar.

## Respuestas a preguntas frecuentes del formulario
- **Proyecto / logro relevante:** {logro_txt}
- **Certificaciones e idiomas:** {certs_txt}. Idiomas: {idiomas_txt}.
- **Expectativas salariales:** {sal_txt}
- **Disponibilidad / modalidad / zona horaria:** Aviso estándar de 2 semanas (conversable). Ubicado en {ubic_txt}, disponibilidad 100% remota.
"""
    mat_path.write_text(contenido, encoding="utf-8")
    return mat_path


def main() -> int:
    parser = argparse.ArgumentParser(description="Ensamblador dinámico y bilingüe de CVs ATS.")
    parser.add_argument("--oferta", help="ID o ruta del archivo de la oferta")
    parser.add_argument("--angulo", default="", help="Slug del área/ángulo objetivo (sobrescribe el de la oferta si se indica)")
    parser.add_argument("--idioma", choices=["en", "es"], default="")
    parser.add_argument("--headline", help="Titular personalizado")
    parser.add_argument("--summary", help="Resumen ejecutivo personalizado")
    parser.add_argument("--output", help="Ruta del archivo Markdown de salida")
    parser.add_argument("--base", action="store_true", help="Generar CV base en cvs-generados/base/")
    parser.add_argument("--usar-ia", action="store_true", help="Usar IA (rol adaptador-cv) para adaptar redacción e idioma")
    parser.add_argument("--render", action="store_true", default=True, help="Renderizar HTML y PDF con render_cv.py")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    droot = paths.get_data_root()
    sub_env = paths.tenant_env(droot)

    angulo_explicit = bool(args.angulo)
    angulo = args.angulo or "base"
    idioma = args.idioma or "es"
    oferta_meta = None
    oferta_basename = None

    if args.oferta:
        oferta_path = Path(args.oferta)
        if not oferta_path.is_file():
            try:
                cand = paths.resolve_in_data(args.oferta, droot)
                if cand.is_file():
                    oferta_path = cand
            except ValueError:
                pass
        if not oferta_path.is_file():
            res = subprocess.run(
                [sys.executable, str(ROOT / "scripts" / "estado.py"), "listar", "--json"],
                capture_output=True,
                text=True,
                cwd=ROOT,
                env=sub_env,
            )
            if res.returncode == 0 and res.stdout.strip():
                for o in json.loads(res.stdout):
                    if args.oferta in (o.get("id"), o.get("legacy_id"), o.get("archivo")):
                        oferta_path = paths.resolve_in_data(o["archivo"], droot)
                        break

        if oferta_path.is_file():
            parts = oferta_path.read_text(encoding="utf-8").split("---", 2)
            if len(parts) >= 3:
                oferta_meta = yaml.safe_load(parts[1]) or {}
                if not angulo_explicit:
                    angulo = oferta_meta.get("angulo") or angulo
                if not args.idioma:
                    idioma_str = str(oferta_meta.get("idioma", "")).lower()
                    idioma = "en" if ("ingl" in idioma_str or "english" in idioma_str) else "es"
                oferta_basename = oferta_path.stem

    perfil = _cargar_perfil(droot)
    cv_md, nombre_slug = ensamblar_cv(
        angulo=angulo,
        idioma=idioma,
        custom_headline=args.headline,
        custom_summary=args.summary,
        oferta_meta=oferta_meta,
        usar_ia=args.usar_ia,
        es_base=args.base,
        data_root=droot,
    )

    hoy = datetime.date.today().strftime("%Y-%m-%d")
    if args.output:
        out_file = Path(args.output).resolve()
    elif args.base:
        out_dir = paths.cvs_dir(droot) / "base"
        out_dir.mkdir(parents=True, exist_ok=True)
        ang_suffix = _slug(angulo, "base")
        out_file = out_dir / f"cv-{nombre_slug}-{ang_suffix}-{idioma}.md"
    else:
        out_dir = paths.cvs_dir(droot) / hoy
        out_dir.mkdir(parents=True, exist_ok=True)
        suffix = oferta_basename or _slug(angulo, "base")
        out_file = out_dir / f"cv-{nombre_slug}-{suffix}-{idioma}.md"

    if args.dry_run:
        print(f"[DRY-RUN] Se generaría CV en: {out_file} (Ángulo: {angulo}, Idioma: {idioma})")
        print("\n" + cv_md[:600] + "\n...")
        return 0

    out_file.parent.mkdir(parents=True, exist_ok=True)
    out_file.write_text(cv_md, encoding="utf-8")
    print(f"✓ CV ensamblado en Markdown: {paths.rel_to_data(out_file, droot)}")

    if args.render and RENDER_SCRIPT.is_file():
        print("⚙ Renderizando HTML y PDF con render_cv.py...")
        res = subprocess.run([sys.executable, str(RENDER_SCRIPT), str(out_file)], cwd=ROOT, env=sub_env)
        pdf_out = out_file.with_suffix(".pdf")
        if res.returncode == 0 and pdf_out.is_file():
            print("✓ HTML y PDF generados correctamente.")
        elif res.returncode == 0:
            print("⚠ Se generó el HTML pero no el PDF (Typst/Chrome no disponible).", file=sys.stderr)
        else:
            print("⚠ Error al renderizar PDF.", file=sys.stderr)
            return 1

    try:
        import s3_store

        s3_store.upload_cv_bundle(out_file, data_root=droot, tenant_id=paths.get_tenant_id())
    except Exception:
        pass

    sp = paths.perfil_dir(droot) / "perfil-estructurado.json"
    if args.base and sp.is_file():
        try:
            data = json.loads(sp.read_text(encoding="utf-8"))
            pdf_rel = paths.rel_to_data(out_file.with_suffix(".pdf"), droot)
            md_rel = paths.rel_to_data(out_file, droot)
            data["cv_base"] = {
                "modo": "generado",
                "ruta": pdf_rel if out_file.with_suffix(".pdf").is_file() else md_rel,
                "doc_id": None,
                "nombre_archivo": out_file.with_suffix(".pdf").name if out_file.with_suffix(".pdf").is_file() else out_file.name,
            }
            sp.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
        except Exception:
            pass

    if args.oferta:
        rel_cv = paths.rel_to_data(out_file, droot)
        mat_path = generar_material_base(oferta_meta, idioma, _slug(angulo, "base"), perfil=perfil, data_root=droot) if oferta_meta else None
        if mat_path:
            print(f"✓ Material base disponible en: {paths.rel_to_data(mat_path, droot)}")
            try:
                import s3_store

                s3_store.upload_tenant_file(mat_path, data_root=droot, tenant_id=paths.get_tenant_id())
            except Exception:
                pass
        estado_actual = str((oferta_meta or {}).get("estado") or "evaluada")
        if estado_actual in ESTADOS_PRESERVAR or estado_actual in ESTADOS_ARCHIVADOS:
            target_estado = estado_actual
        else:
            target_estado = "cv_generado"
        cmd = [
            sys.executable,
            str(ROOT / "scripts" / "estado.py"),
            "mover",
            args.oferta,
            target_estado,
            "--cv",
            rel_cv,
        ]
        if mat_path and mat_path.is_file():
            cmd.extend(["--material", paths.rel_to_data(mat_path, droot)])
        if angulo_explicit:
            cmd.extend(["--angulo", _slug(angulo, "base")])
        if estado_actual in ESTADOS_ARCHIVADOS:
            cmd.append("--forzar")
        print(f"⚙ Vinculando CV a oferta ({estado_actual} → {target_estado})...")
        mv = subprocess.run(cmd, cwd=ROOT, env=sub_env, capture_output=True, text=True)
        if mv.returncode != 0:
            print(mv.stderr or mv.stdout, file=sys.stderr)
            return mv.returncode
        if mv.stdout.strip():
            print(mv.stdout.strip())

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
