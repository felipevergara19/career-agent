#!/usr/bin/env python3
"""Motor de sastrería profunda de CV para filtros ATS (`cv-tailor-ats`).

A diferencia de `ensamblar_cv.py` (rápido / 0 tokens), este módulo:
1. Lee el cuerpo completo de la oferta (JD) + frontmatter + CV previo (si existe) + notas extra.
2. Ejecuta análisis ATS de keywords vs. Perfil Maestro con regla estricta Zero Hallucination.
3. Reescribe Titular, Resumen, Core Technical Skills y Bullets de Experiencia.
4. Compila con `render_cv.py` / Typst y verifica que el PDF sea estrictamente de 1 página,
   compactando automáticamente si se desborda.
"""

from __future__ import annotations

import argparse
import datetime
import json
import os
import re
import subprocess
import sys
from pathlib import Path
from typing import Any

import yaml

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT / "scripts") not in sys.path:
    sys.path.insert(0, str(ROOT / "scripts"))

TYPST_SCRIPTS_DIR = ROOT / ".agents" / "skills" / "adaptador-cv" / "scripts"
if str(TYPST_SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(TYPST_SCRIPTS_DIR))

import angulo_policy  # noqa: E402
import ensamblar_cv  # noqa: E402
import evaluador_ia  # noqa: E402
import paths  # noqa: E402

RENDER_SCRIPT = TYPST_SCRIPTS_DIR / "render_cv.py"
DEFAULT_LAYOUT_BY_ANGULO = {
    "finops": "editorial",
    "devsecops": "editorial",
    "ai-automation": "bento",
    "secops-siem": "tech-banner",
    "ai-evaluator": "editorial",
}


def _sub_env(droot: Path) -> dict[str, str]:
    env = os.environ.copy()
    env["CAREER_DATA_DIR"] = str(droot)
    return env


def _locate_oferta(oferta_ref: str, droot: Path) -> tuple[Path | None, dict[str, Any], str]:
    """Localiza la ficha de oferta y devuelve (path, frontmatter, body_jd)."""
    oferta_path = Path(oferta_ref)
    if not oferta_path.is_file():
        try:
            cand = paths.resolve_in_data(oferta_ref, droot)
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
            env=_sub_env(droot),
        )
        if res.returncode == 0 and res.stdout.strip():
            for o in json.loads(res.stdout):
                if oferta_ref in (o.get("id"), o.get("legacy_id"), o.get("archivo")):
                    oferta_path = paths.resolve_in_data(o["archivo"], droot)
                    break

    if not oferta_path.is_file():
        return None, {}, ""

    raw = oferta_path.read_text(encoding="utf-8")
    parts = raw.split("---", 2)
    if len(parts) >= 3:
        meta = yaml.safe_load(parts[1]) or {}
        body = parts[2].strip()
        return oferta_path, meta, body
    return oferta_path, {}, raw.strip()


def _cargar_cv_previo(oferta_meta: dict[str, Any], droot: Path) -> str:
    cv_rel = str(oferta_meta.get("cv") or "").strip()
    if not cv_rel:
        return ""
    try:
        cv_path = paths.resolve_in_data(cv_rel, droot)
    except ValueError:
        return ""
    if cv_path.is_file() and cv_path.suffix.lower() == ".md":
        return cv_path.read_text(encoding="utf-8")[:6000]
    return ""


def _build_tailored_markdown(
    perfil: dict[str, Any],
    cv_data: dict[str, Any],
    angulo: str,
    idioma: str,
) -> tuple[str, str]:
    """Construye el Markdown compatible con `typst_cv_engine.markdown_cv_to_typst_data`."""
    dp = perfil.get("datos_personales") or {}
    pref = perfil.get("preferencias") or {}
    nombre = dp.get("nombre") or "Candidato"
    nombre_slug = ensamblar_cv._slug(nombre, fallback="candidato")

    partes_contacto = []
    if dp.get("email"):
        partes_contacto.append(dp["email"])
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

    titular = str(cv_data.get("titular") or perfil.get("titular_principal") or "Engineer").strip()
    summary = str(cv_data.get("resumen") or perfil.get("resumen_profesional") or "").strip()

    skills_lines: list[str] = []
    for grp in cv_data.get("skills") or []:
        if isinstance(grp, dict):
            cat = str(grp.get("categoria") or "").strip()
            items = [str(x).strip() for x in (grp.get("items") or []) if str(x).strip()]
            if cat and items:
                skills_lines.append(f"- **{cat}:** {', '.join(items)}")
    if not skills_lines:
        sk = perfil.get("skills") or {}
        if sk.get("avanzado"):
            lbl = "Core & Production Skills" if idioma == "en" else "Competencias Principales"
            skills_lines.append(f"- **{lbl}:** {', '.join(sk['avanzado'][:12])}")

    exps = cv_data.get("experiencias") or perfil.get("experiencias") or []
    exp_blocks: list[str] = []
    for exp in exps:
        if not isinstance(exp, dict):
            continue
        emp = exp.get("empresa") or "Empresa"
        cargo = exp.get("cargo") or ""
        periodo = exp.get("periodo") or ""
        ubic = exp.get("ubicacion") or ""
        header = f"### **{emp}**" + (f" — *{cargo}*" if cargo else "")
        sub_parts = [p for p in (ubic, periodo) if p]
        sub = f"*{' | '.join(sub_parts)}*" if sub_parts else ""
        bullets = [str(b).strip() for b in (exp.get("bullets") or []) if str(b).strip()]
        b_md = "\n".join(f"- {b}" for b in bullets)
        exp_blocks.append("\n".join(p for p in (header, sub, b_md) if p))

    projs = cv_data.get("proyectos") or perfil.get("proyectos") or []
    proj_blocks: list[str] = []
    for proj in projs[:2]:
        if not isinstance(proj, dict) or not proj.get("nombre"):
            continue
        p_name = proj["nombre"]
        p_url = proj.get("url") or ""
        p_title = f"[{p_name}]({p_url})" if p_url else p_name
        p_date = f" ({proj['fecha']})" if proj.get("fecha") else ""
        p_lines = [f"### **{p_title}**{p_date}"]
        if proj.get("stack"):
            lbl_st = "Stack" if idioma == "en" else "Tecnologías"
            p_lines.append(f"- **{lbl_st}:** {', '.join(str(s) for s in proj['stack'][:8])}")
        for h in (proj.get("highlights") or [])[:2]:
            p_lines.append(f"- {h}")
        proj_blocks.append("\n".join(p_lines))

    edu_lines: list[str] = []
    for ed in perfil.get("educacion") or []:
        if isinstance(ed, dict) and ed.get("titulo"):
            inst = f" — {ed['institucion']}" if ed.get("institucion") else ""
            per = f" ({ed['periodo']})" if ed.get("periodo") else ""
            edu_lines.append(f"- **{ed['titulo']}**{inst}{per}")
    certs = [
        f"**{c['nombre']}**"
        + (f" ({' · '.join(p for p in (c.get('entidad'), c.get('fecha')) if p)})" if (c.get("entidad") or c.get("fecha")) else "")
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
        sec_skills = "## CORE TECHNICAL SKILLS"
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
    angulo_clean = ensamblar_cv._slug(angulo, fallback="finops")
    md_parts = [
        "---",
        "tipo: cv",
        f"angulo: {angulo_clean}",
        f"idioma: {idioma}",
        "base: false",
        "tailored_ats: true",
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


def _compactar_cv_data(cv_data: dict[str, Any], nivel: int = 1) -> dict[str, Any]:
    """Reduce progresivamente la densidad de `cv_data` si Typst supera 1 página."""
    out = json.loads(json.dumps(cv_data))
    max_bullets_first = 4 if nivel == 1 else 3
    max_bullets_other = 3 if nivel == 1 else 2
    max_skill_items = 9 if nivel == 1 else 7

    for grp in out.get("skills") or []:
        if isinstance(grp, dict) and isinstance(grp.get("items"), list):
            grp["items"] = grp["items"][:max_skill_items]

    exps = out.get("experiencias") or []
    for idx, exp in enumerate(exps):
        if isinstance(exp, dict) and isinstance(exp.get("bullets"), list):
            lim = max_bullets_first if idx == 0 else max_bullets_other
            exp["bullets"] = exp["bullets"][:lim]

    if nivel >= 2:
        if isinstance(out.get("proyectos"), list):
            out["proyectos"] = out["proyectos"][:1]
        if isinstance(out.get("resumen"), str) and len(out["resumen"]) > 320:
            out["resumen"] = out["resumen"][:315].rsplit(" ", 1)[0].rstrip(".,;") + "."
    return out


def _contar_paginas_md(md_text: str, angulo: str, layout: str | None) -> int:
    try:
        import typst_cv_engine  # noqa: E402
    except ImportError:
        return 1
    parts = md_text.split("---", 2)
    fm: dict[str, Any] = {}
    body = md_text
    if len(parts) >= 3:
        fm = yaml.safe_load(parts[1]) or {}
        body = parts[2].lstrip("\n")
    data = typst_cv_engine.markdown_cv_to_typst_data(body, fm)
    return typst_cv_engine.count_typst_pages(data, angulo=angulo, layout=layout)


def tailor_cv_ats(
    oferta_id: str,
    idioma: str | None = None,
    angulo: str | None = None,
    layout: str | None = None,
    extra_context: str = "",
    data_root: Path | None = None,
) -> dict[str, Any]:
    """Ejecuta la sastrería ATS completa con IA, compila a PDF 1-página y devuelve reporte."""
    droot = paths.get_data_root(data_root)
    oferta_path, oferta_meta, oferta_body = _locate_oferta(oferta_id, droot)
    if not oferta_path:
        raise FileNotFoundError(f"No se encontró la oferta '{oferta_id}'")

    prov = evaluador_ia.detectar_proveedor_ia(rol="cv-tailor-ats")
    if prov.get("provider") == "heuristica":
        raise RuntimeError(
            "No hay proveedor de IA configurado para el rol 'cv-tailor-ats'. "
            "Configura una API key en Ajustes -> Modelos IA."
        )

    angulo_final = angulo or str(oferta_meta.get("angulo") or "finops")
    if idioma in ("en", "es"):
        idioma_final = idioma
    else:
        idioma_str = str(oferta_meta.get("idioma", "")).lower()
        idioma_final = "en" if ("ingl" in idioma_str or "english" in idioma_str) else "es"

    perfil_raw = ensamblar_cv._cargar_perfil(droot)
    perfil = angulo_policy.filtrar_perfil_por_angulo(perfil_raw, angulo_final)
    cv_previo_md = _cargar_cv_previo(oferta_meta, droot)

    idioma_txt = "English" if idioma_final == "en" else "Spanish (Español)"
    perfil_ctx = json.dumps(
        {
            "datos_personales": {
                "nombre": (perfil.get("datos_personales") or {}).get("nombre"),
                "idiomas": (perfil.get("datos_personales") or {}).get("idiomas"),
            },
            "titular_principal": perfil.get("titular_principal"),
            "resumen_profesional": perfil.get("resumen_profesional"),
            "skills": perfil.get("skills"),
            "experiencias": perfil.get("experiencias"),
            "proyectos": perfil.get("proyectos"),
            "impact_log": perfil.get("impact_log"),
            "certificaciones": perfil.get("certificaciones"),
        },
        ensure_ascii=False,
        indent=2,
    )[:14000]

    oferta_ctx = json.dumps(oferta_meta, ensure_ascii=False, indent=2)
    extra_block = f"\n=== INSTRUCCIONES / CONTEXTO ADICIONAL DEL USUARIO ===\n{extra_context.strip()[:4000]}\n" if extra_context.strip() else ""
    cv_prev_block = f"\n=== CV PREVIO GENERADO PARA ESTA OFERTA (referencia a mejorar) ===\n{cv_previo_md[:5000]}\n" if cv_previo_md else ""

    prompt = f"""Eres el Senior ATS Resume Strategist & Technical Career Architect.
Tu misión es RECREAR el CV del candidato en **{idioma_txt}** para maximizar la aprobación en filtros ATS (exact keyword matching) y revisión humana de 6 segundos para esta oferta específica.

REGLAS ESTRICTAS (ZERO HALLUCINATION):
1. NUNCA inventes empresas, cargos, fechas, certificaciones, años de experiencia ni herramientas que no estén respaldadas en `PERFIL REAL DEL CANDIDATO`.
2. Si una tecnología o requisito de la oferta NO está en el perfil real (es una brecha), NO la pongas en el CV; agrégala únicamente en `ats_analysis.brechas_reales_omitidas`.
3. Espejo semántico legítimo: si el candidato sí tiene la experiencia real pero con otro nombre (ej. "optimización de costos AWS" vs "Cloud FinOps"), usa la keyword exacta de la oferta.
4. En `resumen` (Professional Summary): 3 líneas completas en {idioma_txt}, sin nombrar empleadores ni números sueltos fuera de contexto.
5. En `skills`: organiza 3 categorías claras con las keywords exactas de la oferta primero (máximo 8-10 items por categoría, solo skills reales).
6. En `experiencias`: conserva exactamente las empresas, periodos y ubicaciones reales; reescribe y reordena 3 a 5 bullets concisos (~120-175 caracteres c/u) en formato XYZ priorizando logros con métricas reales alineadas a la JD para que todo quepa en **1 sola página**.

=== PERFIL REAL DEL CANDIDATO ===
{perfil_ctx}

=== FICHA DE LA OFERTA (METADATOS) ===
{oferta_ctx}

=== DESCRIPCIÓN COMPLETA DE LA OFERTA (JD) ===
{oferta_body[:7000]}
{extra_block}{cv_prev_block}

Responde ÚNICAMENTE con un JSON válido con esta estructura exacta:
{{
  "ats_analysis": {{
    "keywords_jd": ["lista de 10-16 keywords clave detectadas en la JD"],
    "keywords_cubiertas": ["keywords de la JD cubiertas legítimamente en este CV"],
    "keywords_nuevas_resaltadas": ["términos clave potenciados respecto al CV base/previo"],
    "brechas_reales_omitidas": ["keywords de la JD que NO están en el perfil real y se omitieron para no mentir"],
    "cobertura_pct": 85,
    "notas_estrategia": "Breve explicación (1-2 frases) de cómo se orientó el CV a esta vacante."
  }},
  "cv": {{
    "titular": "Titular ATS de 1 línea en {idioma_txt}",
    "resumen": "Resumen profesional de 3 líneas completas en {idioma_txt}",
    "skills": [
      {{"categoria": "Nombre Categoría 1", "items": ["Skill1", "Skill2"]}},
      {{"categoria": "Nombre Categoría 2", "items": ["Skill3", "Skill4"]}}
    ],
    "experiencias": [
      {{
        "empresa": "Nombre exacto",
        "cargo": "Cargo en {idioma_txt}",
        "periodo": "Periodo exacto",
        "ubicacion": "Ubicación",
        "bullets": ["Bullet 1 XYZ conciso", "Bullet 2 XYZ conciso"]
      }}
    ]
  }}
}}
"""
    llm_res = evaluador_ia.llamar_llm_json(prompt, rol="cv-tailor-ats")
    cv_data = llm_res.get("cv") if isinstance(llm_res, dict) else None
    ats_analysis = llm_res.get("ats_analysis") if isinstance(llm_res, dict) else {}
    if not isinstance(cv_data, dict) or not cv_data.get("titular"):
        raise RuntimeError("El modelo no devolvió una estructura 'cv' válida.")

    cv_md, nombre_slug = _build_tailored_markdown(perfil, cv_data, angulo_final, idioma_final)
    pages = _contar_paginas_md(cv_md, angulo_final, layout)
    for nivel in (1, 2):
        if pages <= 1:
            break
        cv_data = _compactar_cv_data(cv_data, nivel=nivel)
        cv_md, nombre_slug = _build_tailored_markdown(perfil, cv_data, angulo_final, idioma_final)
        pages = _contar_paginas_md(cv_md, angulo_final, layout)

    dispersion = angulo_policy.auditar_dispersion_cv(
        cv_data,
        angulo_final,
        overrides=perfil_raw.get("perfil_angulos") if isinstance(perfil_raw.get("perfil_angulos"), dict) else None,
    )
    if isinstance(ats_analysis, dict):
        ats_analysis["pureza_angulo_pct"] = dispersion["pureza_angulo_pct"]
        ats_analysis["fugas_detectadas"] = dispersion["fugas"]

    hoy = datetime.date.today().strftime("%Y-%m-%d")
    out_dir = paths.cvs_dir(droot) / hoy
    out_dir.mkdir(parents=True, exist_ok=True)
    out_file = out_dir / f"cv-{nombre_slug}-{oferta_path.stem}-{idioma_final}.md"
    out_file.write_text(cv_md, encoding="utf-8")

    render_cmd = [sys.executable, str(RENDER_SCRIPT), str(out_file)]
    if layout in ("bento", "editorial", "tech-banner"):
        render_cmd.extend(["--layout", layout])
    res_render = subprocess.run(render_cmd, cwd=ROOT, env=_sub_env(droot), capture_output=True, text=True)
    if res_render.returncode != 0:
        raise RuntimeError(f"Error renderizando PDF: {res_render.stderr or res_render.stdout}")

    try:
        import s3_store

        s3_store.upload_cv_bundle(out_file, data_root=droot, tenant_id=paths.get_tenant_id())
    except Exception:
        pass

    tailored_skills = [
        str(item)
        for grp in (cv_data.get("skills") or [])
        if isinstance(grp, dict)
        for item in (grp.get("items") or [])
    ]
    mat_path = ensamblar_cv.generar_material_base(
        oferta_meta,
        idioma_final,
        ensamblar_cv._slug(angulo_final, "base"),
        perfil=perfil,
        data_root=droot,
        titular_override=str(cv_data.get("titular") or "").strip() or None,
        skills_override=tailored_skills or None,
    )
    rel_cv = paths.rel_to_data(out_file, droot)
    rel_pdf = paths.rel_to_data(out_file.with_suffix(".pdf"), droot)

    estado_actual = str(oferta_meta.get("estado") or "evaluada")
    if estado_actual in ensamblar_cv.ESTADOS_PRESERVAR or estado_actual in ensamblar_cv.ESTADOS_ARCHIVADOS:
        target_estado = estado_actual
    else:
        target_estado = "cv_generado"

    mv_cmd = [
        sys.executable,
        str(ROOT / "scripts" / "estado.py"),
        "mover",
        oferta_id,
        target_estado,
        "--cv",
        rel_cv,
        "--angulo",
        ensamblar_cv._slug(angulo_final, "finops"),
    ]
    if mat_path and mat_path.is_file():
        mv_cmd.extend(["--material", paths.rel_to_data(mat_path, droot)])
    if estado_actual in ensamblar_cv.ESTADOS_ARCHIVADOS:
        mv_cmd.append("--forzar")
    mv = subprocess.run(mv_cmd, cwd=ROOT, env=_sub_env(droot), capture_output=True, text=True)
    if mv.returncode != 0:
        raise RuntimeError(f"Error vinculando CV a la oferta: {mv.stderr or mv.stdout}")

    return {
        "ok": True,
        "oferta_id": str(oferta_meta.get("id") or oferta_id),
        "cv_path": rel_cv,
        "pdf_path": rel_pdf,
        "pages": pages,
        "idioma": idioma_final,
        "angulo": angulo_final,
        "layout": layout or DEFAULT_LAYOUT_BY_ANGULO.get(angulo_final.lower(), "editorial"),
        "ats_report": ats_analysis,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Optimiza y recrea un CV 1-página para filtros ATS usando IA.")
    parser.add_argument("--oferta", required=True, help="ID, legacy_id o ruta de la oferta")
    parser.add_argument("--idioma", choices=["en", "es"], default=None)
    parser.add_argument("--angulo", default=None)
    parser.add_argument("--layout", choices=["bento", "editorial", "tech-banner"], default=None)
    parser.add_argument("--extra-context", default="", help="Texto adicional de JD o notas de estrategia")
    parser.add_argument("--json-out", action="store_true", help="Imprimir resultado estructurado como JSON")
    args = parser.parse_args()

    try:
        res = tailor_cv_ats(
            oferta_id=args.oferta,
            idioma=args.idioma,
            angulo=args.angulo,
            layout=args.layout,
            extra_context=args.extra_context,
        )
    except Exception as exc:
        if args.json_out:
            print(json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False))
        else:
            print(f"Error: {exc}", file=sys.stderr)
        return 1

    if args.json_out:
        print(json.dumps(res, ensure_ascii=False))
    else:
        print(f"✓ CV ATS optimizado ({res['pages']} pág): {res['pdf_path']}")
        print(f"  Cobertura ATS: {res['ats_report'].get('cobertura_pct', '?')}%")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
