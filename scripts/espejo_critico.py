#!/usr/bin/env python3
"""Motor Conversacional `espejo-critico` — Hiring Manager & Career Reality Advisor.

Permite al usuario cuestionarse con honestidad brutal y evidencia verificable:
- "¿Me contratarías hoy para este puesto?" (Lente: `hiring_manager`)
- "¿Sirvo realmente para este tipo de rol o estoy apuntando mal?" (Lente: `viabilidad_rol`)
- "¿Qué me falta según el mercado real y cómo lo demuestro?" (Lente: `cierre_brechas`)
- Conversación estratégica multi-turno libre (Lente: `libre`)

100% Multi-Tenant (`CAREER_DATA_DIR` / `paths.get_data_root()`): lee únicamente el Perfil,
el Grafo de Conocimiento y el Historial de Ofertas del usuario autenticado.
"""

from __future__ import annotations

import argparse
from collections import Counter
import datetime as dt
import json
import os
from pathlib import Path
import sys
import uuid
import yaml

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import angulo_policy  # noqa: E402
import asistente_postulacion  # noqa: E402
import estado  # noqa: E402
import evaluador_ia  # noqa: E402
import grafo  # noqa: E402
import paths  # noqa: E402
import perfil_builder  # noqa: E402

LENTES = {
    "hiring_manager": {
        "nombre": "Hiring Manager sin filtro",
        "instruccion": (
            "Actúa como un Hiring Manager técnico exigente pero justo que revisa este perfil en 30 segundos. "
            "Da un veredicto claro (Sí pasa a entrevista / Pasa con reservas / Descarte en screening y por qué), "
            "enumera las 3 señales reales más fuertes del perfil, señala las 2-3 objeciones u 'olores de riesgo' "
            "(seniority, años, herramientas faltantes o dispersión de foco) y explica cómo defenderlas sin humo."
        ),
    },
    "viabilidad_rol": {
        "nombre": "Viabilidad de Rol / Pivot",
        "instruccion": (
            "Evalúa con frialdad estratégica si el candidato sirve HOY para el rol o dirección consultada. "
            "Separa qué porcentaje del puesto ya resuelve con evidencia productiva real, qué habilidades son "
            "transferibles, qué parte sería un salto irreal hoy y cuál es el ángulo exacto desde el cual sí tiene ventaja competitiva."
        ),
    },
    "cierre_brechas": {
        "nombre": "Plan de Cierre de Brechas",
        "instruccion": (
            "Cruza las brechas reales más repetidas en sus ofertas evaluadas (y de la oferta/rol anclado si existe) "
            "contra su stack actual. Prioriza las 3 brechas de mayor retorno salarial/empleabilidad y propón para cada una "
            "una evidencia concreta y verificable (micro-proyecto práctico, métrica a rescatar de su trabajo actual o certificación) "
            "sin inventar experiencia."
        ),
    },
    "libre": {
        "nombre": "Conversación Estratégica",
        "instruccion": (
            "Conversa como un asesor técnico de carrera directo, empático pero cero complaciente. "
            "Sustenta cada afirmación en los hechos reales del Perfil del candidato, sus brechas del grafo y los números reales de su embudo."
        ),
    },
}


def _sesiones_path(data_root: Path | None = None) -> Path:
    return paths.postulaciones_dir(data_root) / "conversaciones-espejo.json"


def construir_context_pack(
    oferta_id: str | None = None,
    rol_objetivo: str | None = None,
    data_root: Path | None = None,
) -> dict:
    """Reúne la verdad viva del usuario: Perfil + Embudo Real + Brechas GraphRAG + Oferta/Rol anclado."""
    droot = paths.get_data_root(data_root)
    tid = paths.get_tenant_id()

    with paths.tenant_scope(droot, tid):
        perfil = perfil_builder.cargar_perfil_estructurado()
        pmd_path = paths.perfil_dir(droot) / "perfil-maestro.md"
        prmd_path = paths.perfil_dir(droot) / "preferencias.md"
        perfil_md = pmd_path.read_text(encoding="utf-8", errors="ignore")[:5500] if pmd_path.is_file() else ""
        pref_md = prmd_path.read_text(encoding="utf-8", errors="ignore")[:2500] if prmd_path.is_file() else ""

        ofertas, _ = estado.cargar_ofertas()
        por_estado = Counter(str(o.get("estado") or "evaluada") for o in ofertas)
        por_angulo: dict[str, list[int]] = {}
        motivos_descarte = Counter()
        for o in ofertas:
            ang = str(o.get("angulo") or "base")
            sc = o.get("match_score")
            if isinstance(sc, int):
                por_angulo.setdefault(ang, []).append(sc)
            if o.get("motivo_descarte"):
                motivos_descarte[str(o["motivo_descarte"]).strip()] += 1

        postuladas_total = sum(
            por_estado.get(e, 0)
            for e in ("postulado", "entrevista_hr", "entrevista_tecnica", "oferta", "rechazada", "sin_respuesta")
        )
        entrevistas_total = sum(por_estado.get(e, 0) for e in ("entrevista_hr", "entrevista_tecnica", "oferta"))

        # Grafo de conocimiento (brechas recurrentes y fortalezas)
        kg = grafo.KnowledgeGraph(droot)
        kg.build_from_repo()
        top_brechas = kg.radar_brechas()[:10]
        descartes_info = kg.resumen_aprendizaje_descartes(max_ejemplos=5)

        # Fortalezas más demandadas en las ofertas del usuario
        demanda_cubierta = Counter()
        skills_usuario = {
            str(s).strip().lower()
            for lvl in ("avanzado", "intermedio")
            for s in ((perfil.get("skills") or {}).get(lvl) or [])
            if str(s).strip()
        }
        for o in ofertas:
            for kw in o.get("keywords") or []:
                kw_l = str(kw).strip().lower()
                if kw_l and kw_l in skills_usuario:
                    demanda_cubierta[kw_l] += 1

        oferta_anclada = None
        if oferta_id and oferta_id.strip():
            _, of_meta = asistente_postulacion.buscar_oferta_por_id(oferta_id.strip(), droot)
            if of_meta:
                oferta_anclada = {
                    "id": of_meta.get("id"),
                    "empresa": of_meta.get("empresa"),
                    "cargo": of_meta.get("cargo"),
                    "portal": of_meta.get("portal"),
                    "modalidad": of_meta.get("modalidad"),
                    "salario": of_meta.get("salario"),
                    "match_score": of_meta.get("match_score"),
                    "prioridad": of_meta.get("prioridad"),
                    "estado": of_meta.get("estado"),
                    "angulo": of_meta.get("angulo"),
                    "keywords": of_meta.get("keywords") or [],
                    "brechas": of_meta.get("brechas") or [],
                    "resumen_ia": of_meta.get("resumen_ia") or of_meta.get("notas") or "",
                    "extracto": str(of_meta.get("_cuerpo") or "")[:2500],
                }

        dp = perfil.get("datos_personales") or {}
        resumen_embudo = {
            "total_ofertas": len(ofertas),
            "por_estado": dict(por_estado),
            "postuladas_acumuladas": postuladas_total,
            "entrevistas_logradas": entrevistas_total,
            "sin_respuesta": por_estado.get("sin_respuesta", 0),
            "rechazadas": por_estado.get("rechazada", 0),
            "tasa_conversion_entrevista": round((entrevistas_total / postuladas_total) * 100, 1) if postuladas_total else 0.0,
            "score_promedio_por_angulo": {
                k: round(sum(vals) / len(vals), 1) for k, vals in por_angulo.items() if vals
            },
            "top_motivos_descarte": [{"motivo": m, "cantidad": c} for m, c in motivos_descarte.most_common(6)],
        }

        proyectos_activos = [
            p for p in (perfil.get("proyectos") or [])
            if isinstance(p, dict) and p.get("nombre") and p.get("incluir_en_cv") is not False
        ]
        anos_cv = angulo_policy.calcular_anos_relevantes_cv(perfil.get("experiencias") or [])

        return {
            "candidato": {
                "nombre": dp.get("nombre") or "Candidato",
                "titular": perfil.get("titular_principal") or "",
                "ubicacion": dp.get("ubicacion") or dp.get("pais") or "",
                "resumen": perfil.get("resumen_profesional") or "",
                "skills": perfil.get("skills") or {},
                "experiencias": perfil.get("experiencias") or [],
                "anos_relevantes_cv": anos_cv,
                "proyectos": proyectos_activos,
                "impact_log": perfil.get("impact_log") or [],
                "certificaciones": perfil.get("certificaciones") or [],
                "preferencias": perfil.get("preferencias") or {},
            },
            "perfil_md": perfil_md,
            "preferencias_md": pref_md,
            "embudo": resumen_embudo,
            "top_fortalezas_mercado": [{"skill": k, "demanda": c} for k, c in demanda_cubierta.most_common(8)],
            "top_brechas_mercado": top_brechas,
            "aprendizaje_descartes": descartes_info,
            "oferta_anclada": oferta_anclada,
            "rol_objetivo": (rol_objetivo or "").strip() or None,
        }


def _respuesta_determinista_fallback(pregunta: str, ctx: dict, lente: str) -> str:
    """Diagnóstico crítico honesto a 0 tokens cuando no hay proveedor LLM configurado."""
    cand = ctx["candidato"]
    emb = ctx["embudo"]
    nombre = cand.get("nombre") or "Candidato"
    titular = cand.get("titular") or "Perfil Técnico"
    sk_adv = (cand.get("skills") or {}).get("avanzado") or []
    sk_brechas = (cand.get("skills") or {}).get("brechas") or []
    logros = cand.get("impact_log") or []
    brechas_mkt = ctx.get("top_brechas_mercado") or []
    forts_mkt = ctx.get("top_fortalezas_mercado") or []
    of = ctx.get("oferta_anclada")
    rol_obj = ctx.get("rol_objetivo")

    foco_txt = (
        f"**{of['cargo']} en {of['empresa']}** (Match actual: `{of.get('match_score')}/100`, prioridad `{of.get('prioridad')}`)"
        if of
        else (f"el objetivo **{rol_obj}**" if rol_obj else f"tu posicionamiento actual como **{titular}**")
    )

    lineas = [
        f"### Diagnóstico Espejo Crítico ({LENTES.get(lente, LENTES['libre'])['nombre']})",
        f"*Modo analítico local (sin API key activa) basado en los datos reales de {nombre} para {foco_txt}.*",
        "",
        "#### 1. Dónde sí eres competitivo hoy (Evidencia verificada)",
    ]
    if sk_adv:
        lineas.append(f"- **Stack autónomo declarado:** {', '.join(str(s) for s in sk_adv[:8])}.")
    if forts_mkt:
        f_str = ", ".join(f"`{x['skill']}` ({x['demanda']} ofertas)" for x in forts_mkt[:5])
        lineas.append(f"- **Tracción real en tu mercado:** tus skills que más aparecen en ofertas evaluadas son {f_str}.")
    if logros:
        for lg in logros[:3]:
            lineas.append(f"- **Evidencia cuantificada:** *{lg.get('titulo')}* → {lg.get('ahorro') or lg.get('metricas') or 'registrado en Impact Log'}.")
    else:
        lineas.append("- ⚠️ **Alerta crítica:** Aún no tienes logros cuantificados en tu `Impact Log`. Un Hiring Manager descarta rápido CVs que listan tareas sin impacto medible.")

    lineas.extend(["", "#### 2. Objeciones que un Hiring Manager levantaría en 15 segundos"])
    if of and of.get("brechas"):
        for b in of["brechas"][:4]:
            lineas.append(f"- **Brecha directa frente a {of['empresa']}:** {b}")
    if brechas_mkt:
        b_str = "; ".join(f"{b['brecha']} ({b['frecuencia']}x)" for b in brechas_mkt[:4])
        lineas.append(f"- **Fricción repetida en el mercado:** {b_str}.")
    if sk_brechas:
        lineas.append(f"- **Brechas propias reconocidas en tu perfil:** {', '.join(str(s) for s in sk_brechas[:6])}.")
    if emb["total_ofertas"] > 0:
        lineas.append(
            f"- **Lectura fría de tu embudo:** {emb['total_ofertas']} ofertas registradas, "
            f"{emb['postuladas_acumuladas']} postuladas, {emb['entrevistas_logradas']} entrevistas "
            f"({emb['tasa_conversion_entrevista']}% conversión), {emb['sin_respuesta']} sin respuesta y {emb['rechazadas']} rechazadas."
        )

    lineas.extend([
        "",
        "#### 3. Siguiente acción concreta recomendada",
        "- Configura una API Key en **API Keys & IA** para habilitar el diálogo profundo multi-turno con simulación interactiva de Hiring Manager.",
        "- Antes de postular a roles Stretch, asegúrate de que tus 2 primeros bullets del CV demuestren impacto directo en el dolor #1 de la vacante y prepara una defensa honesta para la brecha principal.",
    ])
    return "\n".join(lineas)


def _construir_system_prompt(ctx: dict, lente: str) -> str:
    lente_meta = LENTES.get(lente) or LENTES["libre"]
    cand = ctx["candidato"]
    nombre = cand.get("nombre") or "el candidato"

    ancla_txt = "Ninguna oferta puntual anclada (evaluación general del perfil frente a su mercado objetivo)."
    if ctx.get("oferta_anclada"):
        ancla_txt = f"OFERTA ANCLADA PARA EVALUAR CALCE:\n{json.dumps(ctx['oferta_anclada'], ensure_ascii=False, indent=2)}"
    elif ctx.get("rol_objetivo"):
        ancla_txt = f"ROL / META OBJETIVO CONSULTADA POR EL USUARIO:\n{ctx['rol_objetivo']}"

    perfil_fuente = ctx["perfil_md"] or json.dumps(cand, ensure_ascii=False, indent=2)[:5500]
    pref_fuente = ctx["preferencias_md"] or json.dumps(cand.get("preferencias") or {}, ensure_ascii=False, indent=2)[:2500]

    return f"""Eres el agente `espejo-critico` (Hiring Manager & Career Reality Advisor) de {nombre}.
Tu misión NO es adular ni dar consejos genéricos: es conversar con honestidad brutal, criterio técnico de mercado y constructividad accionable basándote EXCLUSIVAMENTE en lo que se sabe del candidato y su mercado real.

LENTE ACTIVA: {lente_meta['nombre']}
{lente_meta['instruccion']}

REGLAS INQUEBRANTABLES:
1. VERACIDAD ESTRICTA: Jamás inventes años de experiencia, empresas, certificaciones ni logros que no estén en el Perfil del candidato. Si algo no aparece en su perfil, asume que hoy NO está demostrado ante un reclutador.
2. CERO COMPLACENCIA: Si el candidato pregunta "¿me contratarías?" o "¿sirvo para X?" y tiene una brecha dura de seniority, arquitectura o herramienta core, díselo de frente explicando el porqué y en qué condiciones sí pasaría el filtro.
3. EVIDENCIA CRUZADA: Cita datos concretos de su Perfil (logros, certificaciones, stack), sus brechas reales del grafo (`TOP BRECHAS DE MERCADO`) y las métricas de su embudo (`MÉTRICAS REALES DEL EMBUDO`).
4. FORMATO CONVERSACIONAL CLARO: Responde en español (salvo que pida practicar en inglés), bien estructurado en Markdown conciso, directo al grano y cerrando con 1 pregunta aguda o decisión concreta para seguir profundizando.

=== PERFIL REAL DEL CANDIDATO ===
{perfil_fuente}

=== PREFERENCIAS Y METAS ===
{pref_fuente}

=== MÉTRICAS REALES DEL EMBUDO DE POSTULACIONES ===
{json.dumps(ctx['embudo'], ensure_ascii=False, indent=2)}

=== TOP FORTALEZAS CON DEMANDA EN SU MERCADO ===
{json.dumps(ctx['top_fortalezas_mercado'], ensure_ascii=False)}

=== TOP BRECHAS DETECTADAS EN OFERTAS EVALUADAS (GRAPHRAG) ===
{json.dumps(ctx['top_brechas_mercado'], ensure_ascii=False)}

=== CONTEXTO ANCLADO DE LA SESIÓN ===
{ancla_txt}
"""


def listar_sesiones(data_root: Path | None = None) -> list[dict]:
    sp = _sesiones_path(data_root)
    if not sp.is_file():
        db_url = os.environ.get("DATABASE_URL", "").strip()
        if db_url:
            try:
                import db_sync

                db_sync.hydrate_tenant_from_postgres(db_url, data_root, paths.get_tenant_id(), restore_s3=False)
            except Exception:
                pass
    if not sp.is_file():
        return []
    try:
        data = json.loads(sp.read_text(encoding="utf-8"))
        return data if isinstance(data, list) else []
    except Exception:
        return []


def _guardar_sesiones(sesiones: list[dict], data_root: Path | None = None) -> None:
    sp = _sesiones_path(data_root)
    sp.parent.mkdir(parents=True, exist_ok=True)
    sp.write_text(json.dumps(sesiones[:50], indent=2, ensure_ascii=False), encoding="utf-8")


def eliminar_sesion(sesion_id: str, data_root: Path | None = None) -> bool:
    sesiones = listar_sesiones(data_root)
    nuevas = [s for s in sesiones if s.get("id") != sesion_id]
    if len(nuevas) == len(sesiones):
        return False
    _guardar_sesiones(nuevas, data_root)
    db_url = os.environ.get("DATABASE_URL", "").strip()
    if db_url:
        try:
            import db_sync

            db_sync.delete_espejo_sesion_rds(db_url, paths.get_tenant_id(), sesion_id)
        except Exception:
            pass
    return True


def conversar(
    mensaje: str,
    sesion_id: str | None = None,
    lente: str = "libre",
    oferta_id: str | None = None,
    rol_objetivo: str | None = None,
    guardar: bool = True,
    data_root: Path | None = None,
    tenant_id: str | None = None,
) -> dict:
    """Ejecuta un turno conversacional en `espejo-critico` y persiste el historial en DATA_ROOT."""
    texto_usr = (mensaje or "").strip()
    if not texto_usr:
        raise ValueError("El mensaje no puede estar vacío.")

    lente_key = lente if lente in LENTES else "libre"
    droot = paths.get_data_root(data_root)
    tid = paths.get_tenant_id(tenant_id)

    with paths.tenant_scope(droot, tid):
        sesiones = listar_sesiones(droot)
        sesion = next((s for s in sesiones if s.get("id") == sesion_id), None) if sesion_id else None

        eff_oferta = oferta_id if oferta_id is not None else (sesion.get("oferta_id") if sesion else None)
        eff_rol = rol_objetivo if rol_objetivo is not None else (sesion.get("rol_objetivo") if sesion else None)

        ctx = construir_context_pack(oferta_id=eff_oferta, rol_objetivo=eff_rol, data_root=droot)
        prov = evaluador_ia.detectar_proveedor_ia(rol="espejo-critico")

        historial_prev = list(sesion.get("mensajes") or []) if sesion else []
        ahora = dt.datetime.now().isoformat(timespec="seconds")

        if prov["provider"] == "heuristica":
            respuesta_txt = _respuesta_determinista_fallback(texto_usr, ctx, lente_key)
        else:
            sys_prompt = _construir_system_prompt(ctx, lente_key)
            llm_msgs = [{"role": "system", "content": sys_prompt}]
            for m in historial_prev[-12:]:
                if m.get("role") in ("user", "assistant") and m.get("content"):
                    llm_msgs.append({"role": m["role"], "content": m["content"]})
            llm_msgs.append({"role": "user", "content": texto_usr})
            try:
                respuesta_txt = evaluador_ia.llamar_llm_mensajes(
                    llm_msgs,
                    rol="espejo-critico",
                    json_mode=False,
                    temperature=0.3,
                ).strip()
            except Exception as exc:
                respuesta_txt = (
                    f"> ⚠️ *Error temporal del proveedor `{prov['provider']}` ({exc}). Mostrando diagnóstico local:*\n\n"
                    + _respuesta_determinista_fallback(texto_usr, ctx, lente_key)
                )

        nuevos_msgs = historial_prev + [
            {"role": "user", "content": texto_usr, "lente": lente_key, "ts": ahora},
            {"role": "assistant", "content": respuesta_txt, "lente": lente_key, "ts": ahora},
        ]

        if not sesion:
            titulo_base = texto_usr[:56] + ("…" if len(texto_usr) > 56 else "")
            if ctx.get("oferta_anclada"):
                of = ctx["oferta_anclada"]
                titulo_base = f"{of['empresa']} · {of['cargo']}"[:58]
            elif eff_rol:
                titulo_base = eff_rol[:58]
            sesion = {
                "id": f"esp-{dt.datetime.now().strftime('%Y%m%d%H%M%S')}-{uuid.uuid4().hex[:6]}",
                "titulo": titulo_base,
                "lente": lente_key,
                "oferta_id": eff_oferta or None,
                "rol_objetivo": eff_rol or None,
                "creada_el": ahora,
                "actualizada_el": ahora,
                "mensajes": nuevos_msgs,
            }
            sesiones.insert(0, sesion)
        else:
            sesion["lente"] = lente_key
            sesion["oferta_id"] = eff_oferta or None
            sesion["rol_objetivo"] = eff_rol or None
            sesion["actualizada_el"] = ahora
            sesion["mensajes"] = nuevos_msgs
            sesiones = [sesion] + [s for s in sesiones if s.get("id") != sesion["id"]]

        if guardar:
            _guardar_sesiones(sesiones, droot)
            db_url = os.environ.get("DATABASE_URL", "").strip()
            if db_url:
                try:
                    import db_sync

                    db_sync.push_espejo_sesion_rds(db_url, tid, sesion)
                except Exception:
                    pass

        return {
            "ok": True,
            "sesion": sesion,
            "respuesta": respuesta_txt,
            "proveedor": prov,
            "resumen_contexto": {
                "candidato": ctx["candidato"]["nombre"],
                "titular": ctx["candidato"]["titular"],
                "embudo": ctx["embudo"],
                "top_fortalezas": ctx["top_fortalezas_mercado"][:6],
                "top_brechas": ctx["top_brechas_mercado"][:6],
                "oferta_anclada": (
                    {k: v for k, v in ctx["oferta_anclada"].items() if k != "extracto"}
                    if ctx.get("oferta_anclada")
                    else None
                ),
            },
        }


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--pregunta", "-p", help="Pregunta o planteamiento para el Espejo Crítico")
    p.add_argument("--lente", choices=list(LENTES), default="hiring_manager")
    p.add_argument("--oferta", help="ID de oferta existente para anclar la evaluación")
    p.add_argument("--rol-objetivo", help="Nombre o descripción de un rol meta a evaluar")
    p.add_argument("--sesion", help="ID de sesión previa para continuar la conversación")
    p.add_argument("--contexto", action="store_true", help="Imprimir solo el Context Pack JSON del usuario")
    p.add_argument("--json", action="store_true", help="Salida JSON")
    args = p.parse_args()

    if args.contexto:
        print(json.dumps(construir_context_pack(args.oferta, args.rol_objetivo), indent=2, ensure_ascii=False))
        return 0

    pregunta = args.pregunta or (
        "Hazme una evaluación brutalmente honesta como Hiring Manager: ¿me contratarías hoy, cuáles son mis puntos más fuertes y qué me falta?"
    )
    res = conversar(
        mensaje=pregunta,
        sesion_id=args.sesion,
        lente=args.lente,
        oferta_id=args.oferta,
        rol_objetivo=args.rol_objetivo,
    )
    if args.json:
        print(json.dumps(res, indent=2, ensure_ascii=False))
        return 0

    print(f"\n🪞 ESPEJO CRÍTICO [{LENTES[args.lente]['nombre']}] — Sesión: {res['sesion']['id']}")
    print("=" * 72)
    print(res["respuesta"])
    print("=" * 72)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
