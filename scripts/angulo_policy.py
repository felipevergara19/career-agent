#!/usr/bin/env python3
"""Política de aislamiento estricto por ángulo y auditoría anti-dispersión para CVs.

Evita mezclar dominios irrelevantes (p. ej. SIP/Asterisk, XDR o RAG/LLMs en un CV FinOps)
y centraliza el filtrado de `skills`, `experiencias` (`incluir_en_cv`), `impact_log` y
`proyectos` antes de llamar a cualquier LLM o ensamblar el Markdown final.
"""

from __future__ import annotations

import datetime as dt
import re
from typing import Any

DEFAULT_EXCLUSIONES_POR_ANGULO: dict[str, list[str]] = {
    "finops": ["sip", "asterisk", "voip", "pfsense", "bitdefender", "xdr", "wazuh", "rag", "graphrag", "llm", "llms", "langchain"],
    "devsecops": ["sip", "asterisk", "voip"],
    "secops-siem": ["sip", "asterisk", "voip", "savings plans", "cost explorer"],
    "ai-automation": ["sip", "asterisk", "voip", "bitdefender", "xdr", "pfsense"],
    "ai-evaluator": ["sip", "asterisk", "voip"],
}


def _norm_angulo(angulo: str | None) -> str:
    s = (angulo or "base").strip().lower()
    if s in ("secops", "siem"):
        return "secops-siem"
    if s in ("ai", "automation"):
        return "ai-automation"
    return s or "base"


def _regex_term(term: str) -> re.Pattern[str]:
    return re.compile(r"(?<![a-z0-9])" + re.escape(term.strip().lower()) + r"(?![a-z0-9])", re.I)


def obtener_exclusiones(angulo: str | None, overrides: dict[str, Any] | None = None) -> list[str]:
    """Devuelve la lista de términos prohibidos/fuera de foco para el ángulo dado."""
    ang = _norm_angulo(angulo)
    if ang == "base":
        return []
    ov = overrides.get(ang) if isinstance(overrides, dict) else None
    if isinstance(ov, dict) and isinstance(ov.get("excluir_terminos"), list):
        return [str(t).strip().lower() for t in ov["excluir_terminos"] if str(t).strip()]
    return list(DEFAULT_EXCLUSIONES_POR_ANGULO.get(ang, []))


def _contiene_excluido(texto: str, patterns: list[re.Pattern[str]]) -> list[str]:
    hits: list[str] = []
    if not texto:
        return hits
    for p in patterns:
        if p.search(texto):
            hits.append(p.pattern)
    return hits


def calcular_anos_relevantes_cv(experiencias: list[dict[str, Any]] | None) -> float:
    """Estima años de experiencia cubiertos por entradas activas en CV (`incluir_en_cv != False`)."""
    current_year = dt.date.today().year
    years_seen: set[int] = set()
    for exp in experiencias or []:
        if not isinstance(exp, dict) or exp.get("incluir_en_cv") is False:
            continue
        periodo = str(exp.get("periodo") or "").lower()
        found = [int(y) for y in re.findall(r"\b(19\d{2}|20\d{2})\b", periodo)]
        if not found:
            continue
        start = min(found)
        if any(w in periodo for w in ("present", "presente", "actual", "current", "hoy")):
            end = current_year
        else:
            end = max(found)
        if 1990 <= start <= end <= current_year + 1:
            for y in range(start, end + 1):
                years_seen.add(y)
    return float(len(years_seen))


def filtrar_perfil_por_angulo(perfil: dict[str, Any], angulo: str | None) -> dict[str, Any]:
    """Devuelve una copia del perfil filtrada para el ángulo objetivo."""
    ang = _norm_angulo(angulo)
    overrides = perfil.get("perfil_angulos") if isinstance(perfil.get("perfil_angulos"), dict) else {}
    excl = obtener_exclusiones(ang, overrides)
    excl_pats = [_regex_term(t) for t in excl]

    # Skills
    skills_in = perfil.get("skills") or {}
    skills_out: dict[str, list[str]] = {}
    for lvl in ("avanzado", "intermedio", "aprendiendo"):
        vals = [str(s).strip() for s in (skills_in.get(lvl) or []) if str(s).strip()]
        if excl_pats:
            vals = [s for s in vals if not any(p.search(s) for p in excl_pats)]
        skills_out[lvl] = vals

    # Experiencias activas (incluir_en_cv != False) + bullets filtrados
    exps_out: list[dict[str, Any]] = []
    for exp in perfil.get("experiencias") or []:
        if not isinstance(exp, dict) or exp.get("incluir_en_cv") is False:
            continue
        bullets = [str(b).strip() for b in (exp.get("bullets") or []) if str(b).strip()]
        if excl_pats:
            bullets_filtrados = [b for b in bullets if not any(p.search(b) for p in excl_pats)]
            # Si todos los bullets se filtran, conservar al menos los originales para no dejar experiencia vacía
            bullets = bullets_filtrados or bullets
        exp_copy = dict(exp)
        exp_copy["bullets"] = bullets
        exps_out.append(exp_copy)

    # Impact log filtrado por ángulo / exclusiones
    impact_out: list[dict[str, Any]] = []
    for lg in perfil.get("impact_log") or []:
        if not isinstance(lg, dict):
            continue
        blob = " ".join([
            str(lg.get("titulo") or ""),
            str(lg.get("descripcion") or ""),
            " ".join(str(s) for s in (lg.get("skills") or [])),
        ])
        if excl_pats and any(p.search(blob) for p in excl_pats):
            continue
        lg_ang = _norm_angulo(lg.get("angulo"))
        if ang != "base" and lg_ang not in ("base", ang):
            # Permitir sinergia leve FinOps <-> DevSecOps solo si no tiene exclusiones
            if not ({ang, lg_ang} <= {"finops", "devsecops"}):
                continue
        impact_out.append(lg)

    # Proyectos Proof of Work filtrados por ángulo / exclusiones
    proyectos_out: list[dict[str, Any]] = []
    for proj in perfil.get("proyectos") or []:
        if not isinstance(proj, dict) or proj.get("incluir_en_cv") is False:
            continue
        p_angulos = [_norm_angulo(a) for a in (proj.get("angulos") or []) if str(a).strip()]
        if ang != "base" and p_angulos and ang not in p_angulos and "base" not in p_angulos:
            continue
        p_blob = " ".join([
            str(proj.get("nombre") or ""),
            " ".join(str(s) for s in (proj.get("stack") or [])),
            " ".join(str(h) for h in (proj.get("highlights") or [])),
        ])
        if excl_pats and any(p.search(p_blob) for p in excl_pats):
            proj_copy = dict(proj)
            proj_copy["stack"] = [str(s) for s in (proj.get("stack") or []) if not any(p.search(str(s)) for p in excl_pats)]
            proj_copy["highlights"] = [str(h) for h in (proj.get("highlights") or []) if not any(p.search(str(h)) for p in excl_pats)]
            proyectos_out.append(proj_copy)
        else:
            proyectos_out.append(proj)

    out = dict(perfil)
    out["skills"] = skills_out
    out["experiencias"] = exps_out
    out["impact_log"] = impact_out
    out["proyectos"] = proyectos_out
    return out


def auditar_dispersion_cv(
    cv_data: dict[str, Any],
    angulo: str | None,
    overrides: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Audita un CV estructurado buscando fugas de términos fuera del ángulo objetivo."""
    ang = _norm_angulo(angulo)
    excl = obtener_exclusiones(ang, overrides)
    if not excl:
        return {"ok": True, "angulo": ang, "fugas": [], "pureza_angulo_pct": 100}

    partes = [
        str(cv_data.get("titular") or ""),
        str(cv_data.get("resumen") or ""),
    ]
    for grp in cv_data.get("skills") or []:
        if isinstance(grp, dict):
            partes.append(str(grp.get("categoria") or ""))
            partes.extend(str(x) for x in (grp.get("items") or []))
    for exp in cv_data.get("experiencias") or []:
        if isinstance(exp, dict):
            partes.extend(str(b) for b in (exp.get("bullets") or []))
    for proj in cv_data.get("proyectos") or []:
        if isinstance(proj, dict):
            partes.append(str(proj.get("nombre") or ""))
            partes.extend(str(s) for s in (proj.get("stack") or []))
            partes.extend(str(h) for h in (proj.get("highlights") or []))

    blob = "\n".join(partes)
    fugas = [term for term in excl if _regex_term(term).search(blob)]
    penal = min(100, len(fugas) * 15)
    return {
        "ok": len(fugas) == 0,
        "angulo": ang,
        "fugas": fugas,
        "pureza_angulo_pct": max(0, 100 - penal),
    }
