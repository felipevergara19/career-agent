#!/usr/bin/env python3
"""
Motor de Grafo de Conocimiento (Knowledge Graph) para Career Agent (Multi-Tenant).
Conecta de forma relacional dentro del `DATA_ROOT` del usuario activo:
  (Perfil del Usuario) ──► (Logros Impact Log) ──► (Skills) ◄── (Requisitos Ofertas)
                                                                    │
                                                                    ▼
                                                             (Radar Brechas)

Lee dinámicamente `perfil/perfil-estructurado.json` o `perfil/perfil-maestro.md`
del tenant activo (`CAREER_DATA_DIR`). Totalmente determinista y costo 0 tokens.
"""

from __future__ import annotations

import argparse
from collections import Counter
import json
import os
from pathlib import Path
import re
import sys
import yaml

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import paths  # noqa: E402


def _grafo_json_path(data_root: Path | None = None) -> Path:
    return paths.postulaciones_dir(data_root) / "grafo_conocimiento.json"


def _structured_perfil_path(data_root: Path | None = None) -> Path:
    return paths.perfil_dir(data_root) / "perfil-estructurado.json"


def _perfil_md_path(data_root: Path | None = None) -> Path:
    return paths.perfil_dir(data_root) / "perfil-maestro.md"


def _slug(text: str, fallback: str = "item") -> str:
    s = (text or "").lower()
    for a, b in (("á", "a"), ("é", "e"), ("í", "i"), ("ó", "o"), ("ú", "u"), ("ñ", "n")):
        s = s.replace(a, b)
    s = re.sub(r"[^a-z0-9]+", "-", s).strip("-")
    return s[:48] or fallback


_STOPWORDS_RAG = {
    "the", "and", "for", "with", "that", "this", "from", "your", "have", "you", "are", "was", "were",
    "como", "para", "con", "por", "una", "uno", "unos", "unas", "que", "del", "las", "los", "sobre",
    "entre", "esta", "este", "pero", "mas", "más", "cual", "cuál", "qué", "how", "what", "why",
    "when", "where", "who", "tell", "about", "describe", "explain", "experiencia", "experience",
    "trabajo", "work", "working", "role", "rol", "empresa", "company", "team", "equipo", "using",
}


def _normalizar_tokens_rag(texto: str) -> list[str]:
    """Tokeniza y normaliza texto (ES/EN) quitando tildes y stopwords para matching híbrido."""
    s = (texto or "").lower()
    for a, b in (("á", "a"), ("é", "e"), ("í", "i"), ("ó", "o"), ("ú", "u"), ("ñ", "n")):
        s = s.replace(a, b)
    raw = re.findall(r"[a-z0-9][a-z0-9\.\-\+/]{1,}", s)
    return [t for t in raw if len(t) >= 3 and t not in _STOPWORDS_RAG]


def buscar_logros_hibrido(
    logros: list[dict],
    texto_consulta: str,
    angulo: str | None = None,
    top_k: int = 6,
) -> list[dict]:
    """Recuperación híbrida (skills exactos + similitud léxica/BM25-lite + afinidad por ángulo)."""
    if not logros:
        return []
    texto_low = (texto_consulta or "").lower()
    q_tokens = set(_normalizar_tokens_rag(texto_consulta))
    q_stems = {t[:5] for t in q_tokens if len(t) >= 5}
    ang_norm = (angulo or "").strip().lower()

    doc_freq: dict[str, int] = {}
    doc_tokens_list: list[set[str]] = []
    for lg in logros:
        blob = " ".join([
            str(lg.get("titulo") or ""),
            str(lg.get("descripcion") or ""),
            str(lg.get("metricas") or ""),
            str(lg.get("ahorro") or ""),
            " ".join(lg.get("skills") or []),
        ])
        dtoks = set(_normalizar_tokens_rag(blob))
        doc_tokens_list.append(dtoks)
        for t in dtoks:
            doc_freq[t] = doc_freq.get(t, 0) + 1

    n_docs = max(len(logros), 1)
    candidatos: list[dict] = []

    for lg, dtoks in zip(logros, doc_tokens_list):
        skills = lg.get("skills") or []
        skills_hits = [
            s for s in skills
            if len(str(s)) >= 2 and re.search(r"(?<![a-z0-9])" + re.escape(str(s).lower()) + r"(?![a-z0-9])", texto_low)
        ]

        token_score = 0.0
        matched_terms: list[str] = []
        for t in (q_tokens & dtoks):
            idf = 1.0 + (n_docs / (1.0 + doc_freq.get(t, 1))) * 0.4
            token_score += idf
            matched_terms.append(t)

        if q_stems:
            dstems = {t[:5] for t in dtoks if len(t) >= 5}
            stem_hits = q_stems & dstems
            token_score += len(stem_hits) * 0.6

        lg_ang = (lg.get("angulo") or "").strip().lower()
        ang_bonus = 0.0
        if ang_norm and ang_norm != "base":
            if lg_ang == ang_norm:
                ang_bonus = 3.5
            elif ang_norm == "devsecops" and lg_ang in ("finops", "secops-siem"):
                ang_bonus = 1.2
            elif ang_norm == "finops" and lg_ang == "devsecops":
                ang_bonus = 0.8

        total_score = len(skills_hits) * 3.0 + token_score + ang_bonus
        if total_score <= 0:
            continue

        candidatos.append({
            "id": lg.get("id"),
            "titulo": lg.get("titulo"),
            "ahorro": lg.get("ahorro"),
            "angulo": lg.get("angulo"),
            "metricas": lg.get("metricas") or "",
            "descripcion": lg.get("descripcion") or "",
            "skills_match": skills_hits or matched_terms[:5],
            "score_rag": round(total_score, 2),
        })

    candidatos.sort(key=lambda x: x["score_rag"], reverse=True)
    if not candidatos and ang_norm:
        por_ang = [lg for lg in logros if (lg.get("angulo") or "").lower() == ang_norm]
        for lg in por_ang[:top_k]:
            candidatos.append({
                "id": lg.get("id"),
                "titulo": lg.get("titulo"),
                "ahorro": lg.get("ahorro"),
                "angulo": lg.get("angulo"),
                "metricas": lg.get("metricas") or "",
                "descripcion": lg.get("descripcion") or "",
                "skills_match": lg.get("skills") or [],
                "score_rag": 1.0,
            })
    return candidatos[:top_k]


def _cargar_perfil_y_logros(data_root: Path | None = None) -> tuple[dict, list[dict], list[str]]:
    """Carga el perfil real del usuario activo, sus logros verificados y skills desde DATA_ROOT."""
    droot = paths.get_data_root(data_root)
    sp = _structured_perfil_path(droot)
    pmd = _perfil_md_path(droot)

    data: dict | None = None
    if sp.is_file():
        try:
            data = json.loads(sp.read_text(encoding="utf-8"))
        except Exception:
            data = None

    if not data and pmd.is_file():
        try:
            import perfil_builder
            with paths.tenant_scope(droot, paths.get_tenant_id()):
                data = perfil_builder.cargar_perfil_estructurado()
        except Exception:
            data = None

    if isinstance(data, dict):
        dp = data.get("datos_personales") or {}
        nombre = (dp.get("nombre") or "Usuario").strip()
        if nombre:
            perfil_node = {
                "id": f"perfil:{_slug(nombre, 'usuario')}",
                "nombre": nombre,
                "titulo": (data.get("titular_principal") or "Profesional").strip(),
                "certificaciones": [
                    c.get("nombre") for c in (data.get("certificaciones") or []) if isinstance(c, dict) and c.get("nombre")
                ],
                "idiomas": [
                    f"{i.get('idioma')} ({i.get('nivel', '')})".strip()
                    for i in (dp.get("idiomas") or [])
                    if isinstance(i, dict) and i.get("idioma")
                ],
            }
            skills_user = [
                str(s).strip().lower()
                for lvl in ("avanzado", "intermedio")
                for s in ((data.get("skills") or {}).get(lvl) or [])
                if str(s).strip()
            ]
            logros = []
            for idx, lg in enumerate(data.get("impact_log") or [], 1):
                if not isinstance(lg, dict) or not (lg.get("titulo") or "").strip():
                    continue
                lid = lg.get("id") or f"logro:{_slug(lg['titulo'], f'item-{idx}')}"
                if not lid.startswith("logro:"):
                    lid = f"logro:{_slug(lid)}"
                sks = [str(s).strip().lower() for s in (lg.get("skills") or []) if str(s).strip()]
                if not sks and skills_user:
                    txt = f"{lg.get('titulo', '')} {lg.get('descripcion', '')}".lower()
                    sks = [s for s in skills_user if re.search(r"(?<![a-z0-9])" + re.escape(s) + r"(?![a-z0-9])", txt)]
                logros.append({
                    "id": lid,
                    "titulo": lg["titulo"].strip(),
                    "angulo": (lg.get("angulo") or "base").strip().lower(),
                    "ahorro": (lg.get("ahorro") or lg.get("metricas") or "Impacto verificado").strip(),
                    "skills": sks,
                    "metricas": (lg.get("metricas") or lg.get("ahorro") or "").strip(),
                    "descripcion": (lg.get("descripcion") or lg["titulo"]).strip(),
                })

            # Combinar impact_log + bullets de experiencias activas + proyectos (sin perder novedades si impact_log no está vacío)
            seen_titulos = {lg["titulo"].lower()[:60] for lg in logros if lg.get("titulo")}
            default_area_slug = ((data.get("preferencias") or {}).get("areas") or [{}])[0].get("slug", "base")

            for exp in data.get("experiencias") or []:
                if not isinstance(exp, dict) or exp.get("incluir_en_cv") is False:
                    continue
                emp = exp.get("empresa") or "Experiencia"
                for bi, bullet in enumerate(exp.get("bullets") or [], 1):
                    b_txt = str(bullet).strip()
                    if not b_txt:
                        continue
                    b_key = b_txt.lower()[:60]
                    if b_key in seen_titulos:
                        continue
                    seen_titulos.add(b_key)
                    sks = [
                        s for s in skills_user
                        if re.search(r"(?<![a-z0-9])" + re.escape(s) + r"(?![a-z0-9])", b_txt.lower())
                    ]
                    logros.append({
                        "id": f"logro:{_slug(emp)}-{bi}",
                        "titulo": b_txt[:110],
                        "angulo": default_area_slug,
                        "ahorro": emp,
                        "skills": sks,
                        "metricas": b_txt[:180],
                        "descripcion": b_txt,
                    })

            for pi, proj in enumerate(data.get("proyectos") or [], 1):
                if not isinstance(proj, dict) or proj.get("incluir_en_cv") is False:
                    continue
                p_name = str(proj.get("nombre") or "").strip()
                if not p_name:
                    continue
                p_stack = [str(s).strip().lower() for s in (proj.get("stack") or []) if str(s).strip()]
                p_angulos = [str(a).strip().lower() for a in (proj.get("angulos") or []) if str(a).strip()]
                p_ang = p_angulos[0] if p_angulos else default_area_slug
                highlights = [str(h).strip() for h in (proj.get("highlights") or []) if str(h).strip()]
                desc = " | ".join(highlights) if highlights else p_name
                p_key = p_name.lower()[:60]
                if p_key not in seen_titulos:
                    seen_titulos.add(p_key)
                    logros.append({
                        "id": f"logro:proyecto-{_slug(p_name, f'p-{pi}')}",
                        "titulo": f"Proyecto: {p_name}",
                        "angulo": p_ang,
                        "ahorro": f"Repo / Proof of Work ({proj.get('fecha') or 'actual'})",
                        "skills": p_stack,
                        "metricas": highlights[0][:180] if highlights else "",
                        "descripcion": desc,
                    })
            return perfil_node, logros, list(dict.fromkeys(skills_user))

    return (
        {
            "id": "perfil:usuario",
            "nombre": "Perfil sin configurar",
            "titulo": "Configura tu perfil en Mi Perfil & Onboarding",
            "certificaciones": [],
            "idiomas": [],
        },
        [],
        [],
    )


class KnowledgeGraph:
    def __init__(self, data_root: Path | None = None):
        self.data_root = paths.get_data_root(data_root)
        self.nodes: dict[str, dict] = {}
        self.edges: list[dict] = []
        self.perfil_node: dict = {}
        self.logros: list[dict] = []

    def add_node(self, node_id: str, node_type: str, data: dict):
        self.nodes[node_id] = {
            "id": node_id,
            "type": node_type,
            **data,
        }

    def add_edge(self, from_id: str, to_id: str, rel_type: str, weight: float = 1.0):
        self.edges.append({
            "from": from_id,
            "to": to_id,
            "rel": rel_type,
            "weight": weight,
        })

    def build_from_repo(self):
        perfil_node, logros, skills_user = _cargar_perfil_y_logros(self.data_root)
        self.perfil_node = perfil_node
        self.logros = logros
        pid = perfil_node["id"]

        self.add_node(pid, "perfil", {
            "nombre": perfil_node["nombre"],
            "titulo": perfil_node["titulo"],
            "certificaciones": perfil_node.get("certificaciones") or [],
            "idiomas": perfil_node.get("idiomas") or [],
        })

        for sk in skills_user:
            sk_id = f"skill:{sk}"
            if sk_id not in self.nodes:
                self.add_node(sk_id, "skill", {"nombre": sk})
            self.add_edge(pid, sk_id, "DOMINA_SKILL", weight=1.2)

        for logro in logros:
            self.add_node(logro["id"], "logro", logro)
            self.add_edge(pid, logro["id"], "EJECUTO_LOGRO", weight=2.0)

            for sk in logro.get("skills") or []:
                sk_clean = str(sk).strip().lower()
                if not sk_clean:
                    continue
                sk_id = f"skill:{sk_clean}"
                if sk_id not in self.nodes:
                    self.add_node(sk_id, "skill", {"nombre": sk_clean})
                self.add_edge(logro["id"], sk_id, "DEMUESTRA_SKILL", weight=1.5)

        odir = paths.ofertas_dir(self.data_root)
        offer_files = sorted(odir.glob("**/*.md")) if odir.is_dir() else []
        for fpath in offer_files:
            try:
                parts = fpath.read_text(encoding="utf-8").split("---", 2)
                if len(parts) < 3:
                    continue
                o = yaml.safe_load(parts[1]) or {}
                if not o.get("id"):
                    continue

                oid = f"oferta:{o['id']}"
                estado_of = (o.get("estado") or "").strip().lower()
                motivo_desc = (o.get("motivo_descarte") or "").strip() or None
                self.add_node(oid, "oferta", {
                    "id_oferta": o["id"],
                    "empresa": o.get("empresa"),
                    "cargo": o.get("cargo"),
                    "portal": o.get("portal"),
                    "estado": estado_of or o.get("estado"),
                    "prioridad": o.get("prioridad"),
                    "match_score": o.get("match_score"),
                    "angulo": o.get("angulo"),
                    "salario": o.get("salario"),
                    "url": o.get("url"),
                    "motivo_descarte": motivo_desc,
                    "fecha_captura": str(o.get("fecha_captura") or ""),
                    "keywords": [str(k).lower().strip() for k in (o.get("keywords") or []) if str(k).strip()],
                })

                empresa_id = f"empresa:{_slug(o.get('empresa') or 'empresa')}"
                if empresa_id not in self.nodes:
                    self.add_node(empresa_id, "empresa", {"nombre": o.get("empresa")})
                self.add_edge(oid, empresa_id, "PERTENECE_A")

                for kw in o.get("keywords", []) or []:
                    kw_clean = str(kw).lower().strip()
                    if not kw_clean:
                        continue
                    sk_id = f"skill:{kw_clean}"
                    if sk_id not in self.nodes:
                        self.add_node(sk_id, "skill", {"nombre": kw_clean})
                    self.add_edge(oid, sk_id, "REQUIERE_SKILL", weight=1.0)

                for br in o.get("brechas", []) or []:
                    br_clean = str(br).strip()
                    if not br_clean:
                        continue
                    br_id = f"brecha:{_slug(br_clean[:40])}"
                    if br_id not in self.nodes:
                        self.add_node(br_id, "brecha", {"descripcion": br_clean})
                    self.add_edge(oid, br_id, "TIENE_BRECHA", weight=1.0)

                if estado_of in ("postulado", "entrevista_hr", "entrevista_tecnica", "oferta"):
                    self.add_edge(pid, oid, "POSTULO_A", weight=3.0)
                elif estado_of == "descartada":
                    self.add_edge(pid, oid, "DESCARTO_OFERTA", weight=-2.0)
                    if motivo_desc:
                        mot_id = f"motivo:{_slug(motivo_desc[:45])}"
                        if mot_id not in self.nodes:
                            self.add_node(mot_id, "motivo_descarte", {"motivo": motivo_desc})
                        self.add_edge(oid, mot_id, "DESCARTADA_POR", weight=2.0)
                elif estado_of == "rechazada":
                    self.add_edge(pid, oid, "RECHAZADA_EN", weight=-1.5)
                elif estado_of == "sin_respuesta":
                    self.add_edge(pid, oid, "SIN_RESPUESTA_EN", weight=-1.0)

            except Exception:
                continue

    def match_oferta(self, id_o_slug: str) -> dict:
        target_node = None
        for nid, data in self.nodes.items():
            if data.get("type") == "oferta" and (id_o_slug in nid or id_o_slug in data.get("id_oferta", "")):
                target_node = data
                break

        if not target_node:
            return {"error": f"Oferta '{id_o_slug}' no encontrada en el grafo."}

        oid = target_node["id"]
        skills_oferta = {
            edge["to"] for edge in self.edges
            if edge["from"] == oid and edge["rel"] == "REQUIERE_SKILL"
        }

        scores_logros = []
        for logro in self.logros:
            lid = logro["id"]
            skills_logro = {
                edge["to"] for edge in self.edges
                if edge["from"] == lid and edge["rel"] == "DEMUESTRA_SKILL"
            }

            interseccion = []
            for s_logro in skills_logro:
                s_name = s_logro.replace("skill:", "")
                for s_of in skills_oferta:
                    of_name = s_of.replace("skill:", "")
                    if s_name in of_name or of_name in s_name:
                        interseccion.append(s_name)

            score = len(set(interseccion)) * 2.0
            if logro.get("angulo") == target_node.get("angulo"):
                score += 3.0

            scores_logros.append({
                "logro_id": lid,
                "titulo": logro["titulo"],
                "angulo": logro.get("angulo"),
                "ahorro": logro.get("ahorro"),
                "score_relacional": score,
                "skills_coincidentes": list(set(interseccion)),
                "descripcion": logro.get("descripcion", ""),
            })

        scores_logros.sort(key=lambda x: x["score_relacional"], reverse=True)

        return {
            "oferta": {
                "id": target_node["id_oferta"],
                "empresa": target_node.get("empresa"),
                "cargo": target_node.get("cargo"),
                "angulo": target_node.get("angulo"),
                "skills_totales_detectadas": len(skills_oferta),
            },
            "top_logros_relacionales": scores_logros[:4],
        }

    def radar_brechas(self) -> list[dict]:
        conteo_brechas: dict[str, int] = {}
        for edge in self.edges:
            if edge["rel"] == "TIENE_BRECHA":
                bid = edge["to"]
                bdata = self.nodes.get(bid, {})
                desc = bdata.get("descripcion", bid)
                conteo_brechas[desc] = conteo_brechas.get(desc, 0) + 1

        ordenadas = sorted(conteo_brechas.items(), key=lambda x: x[1], reverse=True)
        return [{"brecha": k, "frecuencia": v} for k, v in ordenadas if v > 0]

    def resumen_aprendizaje_descartes(self, max_ejemplos: int = 12) -> dict:
        motivos: Counter[str] = Counter()
        sen_ejemplos: list[dict] = []
        perfil_ejemplos: list[dict] = []
        tokens_titulos_desc: Counter[str] = Counter()
        total_desc = 0

        ignorar_tokens = {
            "engineer", "remote", "remoto", "cloud", "aws", "latam", "chile", "mid", "junior",
            "analyst", "specialist", "developer", "security", "devops", "devsecops", "finops",
        }
        ignorar_motivos = ("expirada", "cerrada", "enlace roto", "404", "not_found", "burocrático")

        descartadas = [
            n for n in self.nodes.values()
            if n.get("type") == "oferta" and (n.get("estado") or "").lower() == "descartada"
        ]
        descartadas.sort(key=lambda x: str(x.get("fecha_captura") or ""), reverse=True)

        for n in descartadas:
            total_desc += 1
            mot = (n.get("motivo_descarte") or "Sin motivo").strip()
            motivos[mot] += 1
            cargo = str(n.get("cargo") or "").strip()
            empresa = str(n.get("empresa") or "").strip()
            mot_low = mot.lower()

            if any(ig in mot_low for ig in ignorar_motivos):
                continue

            if any(k in mot_low for k in ("senior", "año", "year", "staff", "lead", "principal", "architect")):
                if len(sen_ejemplos) < max_ejemplos:
                    sen_ejemplos.append({"cargo": cargo, "empresa": empresa, "motivo": mot})
            elif any(k in mot_low for k in ("no calza", "descartada por el usuario", "restringido", "ajena")):
                if len(perfil_ejemplos) < max_ejemplos:
                    perfil_ejemplos.append({"cargo": cargo, "empresa": empresa, "motivo": mot})

            for tok in _normalizar_tokens_rag(cargo):
                if tok not in ignorar_tokens and len(tok) >= 4:
                    tokens_titulos_desc[tok] += 1

        return {
            "total_descartadas": total_desc,
            "motivos_frecuentes": [{"motivo": m, "cantidad": c} for m, c in motivos.most_common(10)],
            "ejemplos_seniority": sen_ejemplos,
            "ejemplos_no_calza": perfil_ejemplos,
            "tokens_frecuentes_en_descartadas": [
                {"token": t, "cantidad": c} for t, c in tokens_titulos_desc.most_common(12) if c >= 3
            ],
        }

    def buscar_contexto(self, texto_consulta: str, angulo: str | None = None, top_k: int = 6) -> list[dict]:
        return buscar_logros_hibrido(self.logros, texto_consulta, angulo=angulo, top_k=top_k)

    def exportar_mermaid(self, id_o_slug: str | None = None) -> str:
        nombre = self.perfil_node.get("nombre", "Usuario")
        lines = ["```mermaid", "flowchart TD"]
        lines.append(f'    Perfil["🧑 {nombre}"]:::perfil')

        if id_o_slug:
            match = self.match_oferta(id_o_slug)
            if "error" not in match:
                of = match["oferta"]
                lines.append(f'    Oferta["🏢 {of["empresa"]} — {of["cargo"]}"]:::oferta')
                for i, lg in enumerate(match["top_logros_relacionales"]):
                    lid = f"L{i}"
                    lines.append(f'    {lid}["🏆 {lg["titulo"]}\\n({lg["ahorro"]})"]:::logro')
                    lines.append(f"    Perfil --> {lid}")
                    lines.append(f'    {lid} -->|Score: {lg["score_relacional"]}| Oferta')
        else:
            for lg in self.logros[:5]:
                slug = lg["id"].replace("logro:", "")
                lines.append(f'    {slug}["🏆 {lg["titulo"]}"]:::logro')
                lines.append(f"    Perfil --> {slug}")

        lines.append("    classDef perfil fill:#1e293b,stroke:#3b82f6,stroke-width:2px,color:#fff;")
        lines.append("    classDef logro fill:#065f46,stroke:#10b981,stroke-width:2px,color:#fff;")
        lines.append("    classDef oferta fill:#7c2d12,stroke:#f97316,stroke-width:2px,color:#fff;")
        lines.append("```")
        return "\n".join(lines)

    def persistir(self):
        aprendizaje = self.resumen_aprendizaje_descartes()
        data = {
            "tenant_id": paths.get_tenant_id(),
            "total_nodos": len(self.nodes),
            "total_aristas": len(self.edges),
            "nodos": self.nodes,
            "aristas": self.edges,
            "radar_brechas": self.radar_brechas(),
            "aprendizaje_descartes": aprendizaje,
        }
        gpath = _grafo_json_path(self.data_root)
        gpath.parent.mkdir(parents=True, exist_ok=True)
        gpath.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
        print(f"✓ Grafo persistido en: {gpath} ({len(self.nodes)} nodos, {len(self.edges)} conexiones, {aprendizaje['total_descartadas']} descartes indexados)")


def main():
    parser = argparse.ArgumentParser(description="Grafo de Conocimiento relacional de Carrera.")
    parser.add_argument("--construir", action="store_true", help="Construir o actualizar el grafo desde DATA_ROOT.")
    parser.add_argument("--match", type=str, help="Encontrar los logros relacionales más fuertes para una oferta: --match <slug-o-id>")
    parser.add_argument("--radar-brechas", action="store_true", help="Mostrar radar de brechas acumuladas en el mercado.")
    parser.add_argument("--aprendizaje-descartes", action="store_true", help="Mostrar patrones aprendidos de ofertas descartadas.")
    parser.add_argument("--mermaid", type=str, nargs="?", const="default", help="Generar diagrama Mermaid de conexiones.")

    args = parser.parse_args()

    kg = KnowledgeGraph()
    kg.build_from_repo()

    if args.construir or (not args.match and not args.radar_brechas and not args.aprendizaje_descartes and not args.mermaid):
        kg.persistir()
        return

    if args.match:
        res = kg.match_oferta(args.match)
        if "error" in res:
            print(f"❌ {res['error']}")
            return
        of = res["oferta"]
        print(f"\n=======================================================")
        print(f"🎯 MATCH RELACIONAL DE GRAFO: {of['empresa']} — {of['cargo']}")
        print(f"Ángulo: {of['angulo']} | Skills detectadas: {of['skills_totales_detectadas']}")
        print(f"=======================================================\n")
        for i, lg in enumerate(res["top_logros_relacionales"], 1):
            print(f"{i}. {lg['titulo']} [Score: {lg['score_relacional']}]")
            print(f"   • Impacto: {lg['ahorro']}")
            print(f"   • Skills conectadas: {', '.join(lg['skills_coincidentes']) if lg['skills_coincidentes'] else 'Calce transversal'}")
            print(f"   • Detalle: {lg['descripcion']}\n")

    if args.radar_brechas:
        brechas = kg.radar_brechas()
        print(f"\n=======================================================")
        print(f"📊 RADAR DE BRECHAS RECURRENTES DEL MERCADO (GRAFO)")
        print(f"=======================================================\n")
        for b in brechas[:8]:
            print(f"• [Frecuencia: {b['frecuencia']} ofertas] {b['brecha']}")
        print()

    if args.aprendizaje_descartes:
        ap = kg.resumen_aprendizaje_descartes()
        print(f"\n=======================================================")
        print(f"🧠 MEMORIA DE APRENDIZAJE DE DESCARTES ({ap['total_descartadas']} ofertas)")
        print(f"=======================================================\n")
        for m in ap["motivos_frecuentes"][:8]:
            print(f"• {m['cantidad']}x {m['motivo']}")
        if ap["ejemplos_seniority"]:
            print("\nEjemplos recientes descartados por seniority:")
            for ej in ap["ejemplos_seniority"][:6]:
                print(f"  - {ej['cargo']} ({ej['empresa']}) -> {ej['motivo']}")
        print()

    if args.mermaid:
        target = None if args.mermaid == "default" else args.mermaid
        print(kg.exportar_mermaid(target))


if __name__ == "__main__":
    main()
