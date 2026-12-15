"""Tests for Fuentes & Portales (Chile + Remote), Analytics/Keyword-Gap, and Espejo Crítico endpoints."""

from __future__ import annotations

from pathlib import Path

from fastapi.testclient import TestClient

from app.main import app
from scripts import evaluador_ia, paths, perfil_builder

client = TestClient(app)


def _seed_tenant_env(tmp_path: Path, monkeypatch, tenant_id: str = "tenanttest000001") -> Path:
    base_data = tmp_path / "data"
    monkeypatch.setenv("DATA_BASE_DIR", str(base_data))
    monkeypatch.setenv("MULTI_TENANT_MODE", "true")
    monkeypatch.setenv("AI_PROVIDER", "heuristica")
    monkeypatch.delenv("CF_ACCESS_AUD", raising=False)
    monkeypatch.setenv("LOCAL_TENANT_ID", tenant_id)

    troot = base_data / "tenants" / tenant_id
    paths.ensure_tenant_dirs(troot)
    with paths.tenant_scope(troot, tenant_id):
        perfil_builder.guardar_perfil_estructurado(
            {
                "datos_personales": {
                    "nombre": "Camila Valdés",
                    "email": "camila@example.test",
                    "ubicacion": "Santiago, Chile",
                    "pais": "Chile",
                    "idiomas": [{"idioma": "Español", "nivel": "Nativo"}, {"idioma": "Inglés", "nivel": "B2"}],
                },
                "titular_principal": "DevSecOps & Cloud Security Engineer",
                "resumen_profesional": "Especialista en seguridad cloud AWS, Terraform y automatización CI/CD.",
                "skills": {
                    "avanzado": ["AWS", "Terraform", "Docker", "GitHub Actions"],
                    "intermedio": ["Python", "Linux"],
                    "aprendiendo": ["Kubernetes"],
                },
                "experiencias": [
                    {
                        "empresa": "SecCloud Chile",
                        "cargo": "Cloud Security Engineer",
                        "inicio": "2022-03",
                        "fin": "Actual",
                        "actual": True,
                        "bullets": ["Automatizó controles CIS AWS en 18 cuentas productivas con Terraform."],
                    }
                ],
                "impact_log": [
                    {
                        "id": "IMP-1",
                        "titulo": "Hardening multi-cuenta AWS",
                        "metrica": "Redujo hallazgos críticos Security Hub en 78%.",
                        "tags": ["AWS", "Terraform", "Security Hub"],
                    }
                ],
                "preferencias": {
                    "modalidad": "remoto_100",
                    "pais_residencia": "Chile",
                    "regiones_aceptadas": ["Chile", "LatAm", "Global"],
                    "moneda": "USD",
                    "sueldo_minimo": 3200,
                    "sueldo_objetivo": 4500,
                    "seniority_objetivo": "mid",
                    "puestos_objetivo": ["DevSecOps Engineer", "Cloud Security Engineer"],
                    "areas": [{"slug": "devsecops", "nombre": "DevSecOps", "keywords": ["AWS", "Terraform", "Security"]}],
                },
            }
        )
        evaluador_ia.guardar_ficha_evaluada(
            {
                "empresa": "Cornershop Tech",
                "titulo": "Senior DevSecOps Engineer",
                "url": "https://fintual.buk.cl/trabajos/devsecops",
                "portal": "BUK Chile",
                "ubicacion": "100% Remoto (Chile)",
                "region_origen": "chile",
                "descripcion": "Buscamos DevSecOps con AWS, Terraform, Kubernetes y Datadog.",
            },
            {
                "match_score": 84,
                "prioridad": "alta",
                "angulo": "devsecops",
                "idioma": "Español",
                "modalidad_real": "100% Remoto (Chile)",
                "keywords": ["AWS", "Terraform", "Kubernetes", "Datadog"],
                "brechas": ["Kubernetes", "Datadog"],
                "resumen_ia": "Buen calce en AWS y Terraform; falta profundizar Kubernetes.",
                "evaluado_por": "test",
            },
            hoy="2026-12-15",
            data_root=troot,
        )
    return troot


def test_fuentes_catalog_and_buk_discovery_isolated_per_tenant(tmp_path: Path, monkeypatch):
    troot = _seed_tenant_env(tmp_path, monkeypatch, "tenantfuentes001")

    r_fuentes = client.get("/api/fuentes")
    assert r_fuentes.status_code == 200
    data = r_fuentes.json()
    ids = {f["id"] for f in data["fuentes"]}
    assert {"getonboard", "buk_chile", "torre", "portales_remotos", "cloud_search_chile"}.issubset(ids)
    assert data["ofertas_activas_por_region"].get("chile", 0) >= 1

    # Initially cloud_search_chile has no API key
    cs_before = next(f for f in data["fuentes"] if f["id"] == "cloud_search_chile")
    assert cs_before["estado"] == "requiere_api_key_opcional"

    # Configure SERPER_API_KEY for this tenant and verify cloud_search_chile becomes active ONLY for this tenant
    r_cfg = client.post("/api/config/ia", json={"SERPER_API_KEY": "dummy-serper-placeholder"})
    assert r_cfg.status_code == 200

    r_fuentes_after = client.get("/api/fuentes")
    cs_after = next(f for f in r_fuentes_after.json()["fuentes"] if f["id"] == "cloud_search_chile")
    assert cs_after["estado"] == "activa"

    # Discover a BUK Chile company URL and verify it persists in tenant's perfil/empresas-target.yaml
    r_add = client.post("/api/fuentes/empresa", json={"url": "https://fintual.buk.cl/trabajos"})
    assert r_add.status_code == 200
    assert r_add.json()["ats"] == "buk"
    assert r_add.json()["slug"] == "fintual"
    assert (troot / "perfil" / "empresas-target.yaml").is_file()

    # Another tenant must NOT see SERPER_API_KEY active
    monkeypatch.setenv("LOCAL_TENANT_ID", "tenantfuentes002")
    r_other = client.get("/api/fuentes")
    assert r_other.status_code == 200
    cs_other = next(f for f in r_other.json()["fuentes"] if f["id"] == "cloud_search_chile")
    assert cs_other["estado"] == "requiere_api_key_opcional"


def test_analytics_keyword_gap_and_reparar_endpoints(tmp_path: Path, monkeypatch):
    _seed_tenant_env(tmp_path, monkeypatch, "tenantanalytics1")
    oid = "2026-12-15--cornershop-tech-senior-devsecops-engineer"

    # Generate CV + HTML + PDF via Web UI endpoint
    r_gen = client.post(f"/api/ofertas/{oid}/generar-cv", json={"idioma": "es", "angulo": "devsecops", "usar_ia": False})
    assert r_gen.status_code == 200
    assert r_gen.json()["ok"] is True

    # Repair & sync state via API
    r_rep = client.post("/api/estado/reparar")
    assert r_rep.status_code == 200
    assert r_rep.json()["ok"] is True

    # Keyword gap analysis on the offer
    r_gap = client.get(f"/api/ofertas/{oid}/keyword-gap")
    assert r_gap.status_code == 200
    gap = r_gap.json()
    assert gap["total"] == 4
    assert isinstance(gap["cobertura_pct"], int)
    assert any(k.lower() == "aws" for k in gap["en_cv"])

    # Serve generated PDF via /api/files/... with SAMEORIGIN header
    ofertas = client.get("/api/ofertas").json()
    assert len(ofertas) == 1
    cv_rel = ofertas[0]["cv"]
    assert cv_rel and not cv_rel.startswith("data/tenants/")
    pdf_rel = cv_rel[:-3] + ".pdf"
    r_pdf = client.get(f"/api/files/{pdf_rel}")
    assert r_pdf.status_code == 200
    assert r_pdf.headers.get("X-Frame-Options") == "SAMEORIGIN"
    assert r_pdf.content[:4] == b"%PDF"

    # Analytics endpoint
    r_an = client.get("/api/analytics")
    assert r_an.status_code == 200
    an = r_an.json()
    assert any(p["nombre"] == "BUK Chile" and p["total"] == 1 for p in an["por_portal"])
    assert any(r["nombre"] == "chile" and r["total"] == 1 for r in an["por_region"])


def test_espejo_critico_multiturn_chat_and_session_lifecycle(tmp_path: Path, monkeypatch):
    _seed_tenant_env(tmp_path, monkeypatch, "tenantespejo0001")
    oid = "2026-12-15--cornershop-tech-senior-devsecops-engineer"

    r_ctx = client.get(f"/api/espejo/contexto?oferta_id={oid}")
    assert r_ctx.status_code == 200
    ctx = r_ctx.json()
    assert ctx["candidato"] == "Camila Valdés"
    assert ctx["oferta_anclada"]["empresa"] == "Cornershop Tech"
    assert "hiring_manager" in ctx["lentes"]

    # Turn 1: Hiring Manager lens anchored to offer
    r_chat1 = client.post(
        "/api/espejo/chat",
        json={
            "mensaje": "¿Me contratarías hoy para esta vacante de Senior DevSecOps Engineer?",
            "lente": "hiring_manager",
            "oferta_id": oid,
        },
    )
    assert r_chat1.status_code == 200
    c1 = r_chat1.json()
    assert c1["ok"] is True
    sesion_id = c1["sesion"]["id"]
    assert len(c1["sesion"]["mensajes"]) == 2
    assert "Camila" in c1["respuesta"] or "Cornershop" in c1["respuesta"]

    # Turn 2: Continue same session with gap closure lens
    r_chat2 = client.post(
        "/api/espejo/chat",
        json={
            "mensaje": "¿Qué evidencia concreta debería construir para cerrar la brecha de Kubernetes?",
            "sesion_id": sesion_id,
            "lente": "cierre_brechas",
        },
    )
    assert r_chat2.status_code == 200
    c2 = r_chat2.json()
    assert c2["sesion"]["id"] == sesion_id
    assert len(c2["sesion"]["mensajes"]) == 4

    # List & delete session
    r_list = client.get("/api/espejo/sesiones")
    assert r_list.status_code == 200
    assert any(s["id"] == sesion_id for s in r_list.json()["sesiones"])

    r_del = client.delete(f"/api/espejo/sesiones/{sesion_id}")
    assert r_del.status_code == 200
    assert client.get("/api/espejo/sesiones").json()["sesiones"] == []
