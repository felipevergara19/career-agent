from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT / "scripts") not in sys.path:
    sys.path.insert(0, str(ROOT / "scripts"))

import angulo_policy  # noqa: E402
import cv_tailor_ats  # noqa: E402
import ensamblar_cv  # noqa: E402
import espejo_critico  # noqa: E402
import evaluador_ia  # noqa: E402
import grafo  # noqa: E402
import paths  # noqa: E402
import perfil_builder  # noqa: E402
import rastrear_ats  # noqa: E402


def _sample_perfil() -> dict:
    return {
        "datos_personales": {
            "nombre": "Test Engineer",
            "email": "test@example.com",
            "ubicacion": "Chile",
            "pais": "Chile",
            "idiomas": [{"idioma": "Español", "nivel": "Nativo"}, {"idioma": "Inglés", "nivel": "C1"}],
        },
        "titular_principal": "Cloud FinOps & DevSecOps & AI Engineer",
        "resumen_profesional": "Ingeniero cloud con experiencia en optimización y seguridad.",
        "skills": {
            "avanzado": ["AWS", "Savings Plans", "Terraform", "Python", "SIP", "Asterisk", "Wazuh"],
            "intermedio": ["Terragrunt", "GitHub Actions", "RAG", "LLM"],
            "aprendiendo": ["Kubernetes"],
        },
        "experiencias": [
            {
                "empresa": "Colektia",
                "cargo": "DevSecOps & Cloud FinOps Engineer",
                "periodo": "2024 - Presente",
                "ubicacion": "Remoto",
                "incluir_en_cv": True,
                "bullets": [
                    "Ahorro de $2,500 USD/mes en Savings Plans con Python y AWS Cost Explorer.",
                    "Hardening IAM y VPC Endpoints reduciendo NAT Gateway en 22 TB/mes.",
                    "Mantenimiento de troncales SIP y Asterisk para call center.",
                ],
            },
            {
                "empresa": "OldSupportCorp",
                "cargo": "Soporte N1",
                "periodo": "2012 - 2014",
                "ubicacion": "Santiago",
                "incluir_en_cv": False,
                "bullets": ["Atención de tickets antiguos."],
            },
        ],
        "proyectos": [
            {
                "nombre": "career-agent",
                "url": "https://github.com/example/career-agent",
                "fecha": "2026",
                "angulos": ["devsecops", "finops"],
                "stack": ["Terraform", "GitHub Actions", "Checkov", "tflint", "AWS"],
                "highlights": ["Pipeline CI/CD desacoplado staging/prod con OIDC y gates de seguridad."],
                "incluir_en_cv": True,
            },
            {
                "nombre": "terragrunt-infra",
                "url": "https://github.com/example/terragrunt-infra",
                "fecha": "2026",
                "angulos": ["devsecops"],
                "stack": ["Terragrunt", "Terraform", "AWS"],
                "highlights": ["Módulos multi-entorno reutilizables con estado remoto cifrado."],
                "incluir_en_cv": True,
            },
        ],
        "impact_log": [
            {
                "titulo": "Compute Savings Plans",
                "angulo": "finops",
                "ahorro": "$2,500 USD/mes",
                "descripcion": "Renovación con 99.3% match.",
                "skills": ["AWS", "Savings Plans"],
            }
        ],
        "certificaciones": [{"nombre": "FOCP", "entidad": "FinOps Foundation", "fecha": "2026"}],
        "preferencias": {
            "pais_residencia": "Chile",
            "regiones_aceptadas": ["LatAm", "Global"],
            "modalidad": "remoto_100",
            "seniority_objetivo": "mid",
            "areas": [{"slug": "finops", "nombre": "FinOps", "keywords": ["finops", "terraform"]}],
        },
    }


def test_grafo_combines_impact_log_experiencias_and_proyectos(tmp_path: Path):
    perfil = _sample_perfil()
    pdir = tmp_path / "perfil"
    pdir.mkdir(parents=True)
    (pdir / "perfil-estructurado.json").write_text(json.dumps(perfil), encoding="utf-8")

    with paths.tenant_scope(tmp_path, "test_grafo"):
        _, logros, _ = grafo._cargar_perfil_y_logros(tmp_path)

    titulos = [lg["titulo"] for lg in logros]
    assert any("Compute Savings Plans" in t for t in titulos)
    assert any("VPC Endpoints" in t for t in titulos)
    assert any("Proyecto: career-agent" in t for t in titulos)
    assert not any("tickets antiguos" in t for t in titulos)


def test_rastrear_ats_includes_iac_and_cicd_keywords(tmp_path: Path):
    perfil = _sample_perfil()
    pdir = tmp_path / "perfil"
    pdir.mkdir(parents=True)
    (pdir / "perfil-estructurado.json").write_text(json.dumps(perfil), encoding="utf-8")

    for kw in ("terragrunt", "checkov", "tflint", "ci/cd"):
        assert kw in rastrear_ats.STACK_KEYWORDS

    with paths.tenant_scope(tmp_path, "test_kws"):
        kws = rastrear_ats.obtener_keywords_dinamicas("finops")
    assert "terraform" in kws


def test_evaluador_prompt_includes_proyectos_and_no_5k_truncation(tmp_path: Path):
    perfil = _sample_perfil()
    pdir = tmp_path / "perfil"
    pdir.mkdir(parents=True)
    (pdir / "perfil-estructurado.json").write_text(json.dumps(perfil), encoding="utf-8")
    (pdir / "perfil-maestro.md").write_text("x" * 7000 + "\nMARCADOR_FINAL", encoding="utf-8")

    with paths.tenant_scope(tmp_path, "test_eval"):
        prompt = evaluador_ia._construir_prompt(
            {"empresa": "Acme", "titulo": "FinOps Engineer", "descripcion": "AWS Terraform Terragrunt"},
            logros_grafo=[],
        )

    assert "career-agent" in prompt
    assert "terragrunt-infra" in prompt
    assert "riesgo_filtro_ats" in prompt
    assert "recomendacion_aplicacion" in prompt
    assert "OldSupportCorp" not in prompt


def test_angulo_policy_filters_noise_and_audits_dispersion():
    perfil = _sample_perfil()
    filtrado = angulo_policy.filtrar_perfil_por_angulo(perfil, "finops")

    assert "SIP" not in filtrado["skills"]["avanzado"]
    assert "Wazuh" not in filtrado["skills"]["avanzado"]
    assert "RAG" not in filtrado["skills"]["intermedio"]
    assert "AWS" in filtrado["skills"]["avanzado"]
    assert [e["empresa"] for e in filtrado["experiencias"]] == ["Colektia"]
    assert all("SIP" not in b for b in filtrado["experiencias"][0]["bullets"])
    assert [p["nombre"] for p in filtrado["proyectos"]] == ["career-agent"]

    audit_bad = angulo_policy.auditar_dispersion_cv(
        {"titular": "FinOps Engineer", "resumen": "Uso SIP, Asterisk y RAG", "skills": [], "experiencias": []},
        "finops",
    )
    assert not audit_bad["ok"]
    assert audit_bad["pureza_angulo_pct"] < 100
    assert "sip" in audit_bad["fugas"] and "rag" in audit_bad["fugas"]

    audit_ok = angulo_policy.auditar_dispersion_cv(
        {"titular": "Cloud FinOps Engineer", "resumen": "AWS Savings Plans and Terraform.", "skills": [], "experiencias": []},
        "finops",
    )
    assert audit_ok["ok"]
    assert audit_ok["pureza_angulo_pct"] == 100


def test_perfil_builder_and_cv_markdown_render_proyectos(tmp_path: Path):
    perfil = _sample_perfil()
    md_perfil = perfil_builder.render_perfil_maestro_md(perfil)
    assert "## 5. Proyectos Técnicos / Proof of Work" in md_perfil
    assert "career-agent" in md_perfil
    assert "Excluida del CV por relevancia" in md_perfil
    assert perfil_builder.calcular_completitud(perfil)["tiene_proyectos_publicos"] is True

    filtrado = angulo_policy.filtrar_perfil_por_angulo(perfil, "finops")
    cv_md, _ = cv_tailor_ats._build_tailored_markdown(
        filtrado,
        {
            "titular": "Cloud FinOps Engineer",
            "resumen": "AWS Cost Optimization specialist.",
            "skills": [{"categoria": "FinOps", "items": ["AWS", "Savings Plans", "Terraform"]}],
            "experiencias": filtrado["experiencias"],
            "proyectos": filtrado["proyectos"],
        },
        angulo="finops",
        idioma="en",
    )
    assert "## TECHNICAL PROJECTS" in cv_md
    assert "career-agent" in cv_md

    with paths.tenant_scope(tmp_path, "test_mat"):
        mat = ensamblar_cv.generar_material_base(
            {"id": "2026-12-18--acme-finops", "empresa": "Acme", "cargo": "FinOps Engineer"},
            idioma="en",
            angulo="finops",
            perfil=perfil,
            data_root=tmp_path,
            titular_override="Cloud FinOps Specialist",
            skills_override=["AWS", "Savings Plans", "Terraform"],
        )
    assert mat is not None and mat.is_file()
    mat_txt = mat.read_text(encoding="utf-8")
    assert "Cloud FinOps Specialist" in mat_txt
    assert "SIP" not in mat_txt


def test_espejo_context_exposes_proyectos_and_anos_activos(tmp_path: Path):
    perfil = _sample_perfil()
    pdir = tmp_path / "perfil"
    pdir.mkdir(parents=True)
    (pdir / "perfil-estructurado.json").write_text(json.dumps(perfil), encoding="utf-8")
    (tmp_path / "ofertas").mkdir(parents=True)
    (tmp_path / "postulaciones").mkdir(parents=True)

    ctx = espejo_critico.construir_context_pack(data_root=tmp_path)
    cand = ctx["candidato"]
    assert len(cand["proyectos"]) == 2
    assert cand["anos_relevantes_cv"] >= 2.0
