"""Tests for Multi-Tenant storage, orphan rescue, sin_respuesta state, CV repair, and zero cross-tenant leakage."""

from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import subprocess
import sys

from fastapi.testclient import TestClient

from app.main import app
from scripts import asistente_postulacion, ensamblar_cv, espejo_critico, evaluador_ia, grafo, paths, perfil_builder

CODE_ROOT = paths.CODE_ROOT


def _build_profile_payload(nombre: str, empresa: str, rol: str, titular: str, skills: list[str], logro: str) -> dict:
    return {
        "datos_personales": {
            "nombre": nombre,
            "email": f"{nombre.split()[0].lower()}@example.test",
            "telefono": "+56 9 1111 2222",
            "ubicacion": "Santiago, Chile",
            "pais": "Chile",
            "linkedin": f"https://linkedin.com/in/{nombre.split()[0].lower()}",
            "github": f"https://github.com/{nombre.split()[0].lower()}",
            "idiomas": [{"idioma": "Español", "nivel": "Nativo"}, {"idioma": "Inglés", "nivel": "C1"}],
        },
        "titular_principal": titular,
        "resumen_profesional": f"Ingeniero con foco en {', '.join(skills[:3])} trabajando en {empresa}.",
        "skills": {
            "avanzado": skills,
            "intermedio": ["Linux", "Git"],
            "aprendiendo": ["Rust"],
        },
        "experiencias": [
            {
                "empresa": empresa,
                "cargo": rol,
                "inicio": "2023-01",
                "fin": "Actual",
                "actual": True,
                "ubicacion": "Remoto, Chile",
                "bullets": [logro],
            }
        ],
        "impact_log": [
            {
                "id": "LOG-1",
                "titulo": f"Proyecto crítico en {empresa}",
                "metrica": logro,
                "contexto": f"Implementado en {empresa} usando {skills[0]}.",
                "tags": skills[:3],
            }
        ],
        "educacion": [
            {"institucion": "Universidad Técnica", "titulo": "Ingeniería Civil Informática", "periodo": "2018 - 2022"}
        ],
        "certificaciones": [{"nombre": f"Certificación Oficial {skills[0]}", "emisor": "Vendor", "estado": "Activa"}],
        "preferencias": {
            "modalidad": "remoto_100",
            "pais_residencia": "Chile",
            "regiones_aceptadas": ["Chile", "LatAm", "Global"],
            "moneda": "USD",
            "sueldo_minimo": 3500,
            "sueldo_objetivo": 4800,
            "seniority_objetivo": "mid",
            "puestos_objetivo": [titular],
            "areas": [{"slug": "core", "nombre": titular, "keywords": skills}],
            "exclusiones": ["Soporte Nivel 1"],
        },
    }


def test_sin_respuesta_and_missing_historical_files_do_not_abort_sync(tmp_path: Path):
    """Historical missing CVs/materials must emit [AVISO] (not [ERROR]) and sin_respuesta must pass validation & sync."""
    tenant_dir = tmp_path / "tenants" / "default"
    paths.ensure_tenant_dirs(tenant_dir)

    with paths.tenant_scope(tenant_dir, "default"):
        perfil_builder.guardar_perfil_estructurado(
            _build_profile_payload(
                nombre="Candidato Prueba",
                empresa="CloudCorp",
                rol="Cloud Engineer",
                titular="Cloud FinOps Engineer",
                skills=["AWS", "Terraform", "Python"],
                logro="Redujo gasto cloud en 32% automatizando rightsizing.",
            )
        )

    of_dir = tenant_dir / "ofertas" / "2026-11-19"
    of_dir.mkdir(parents=True, exist_ok=True)
    oferta_md = of_dir / "wazuh-cloud-cost-specialist.md"
    oferta_md.write_text(
        """---
tipo: oferta
id: 2026-11-19--wazuh-cloud-cost-specialist
legacy_id: null
empresa: Wazuh
cargo: Cloud Cost Specialist
url: https://example.com/jobs/wazuh-cost
portal: Ashby
fecha_captura: '2026-11-19'
modalidad: 100% Remoto (Global)
idioma: Inglés (C1)
salario: $4,000 USD/mes
match_score: 88
prioridad: alta
estado: sin_respuesta
angulo: finops
cv: cvs-generados/2026-11-21/cv-historico-inexistente.md
material: postulaciones/material/2026-11-19--wazuh-cloud-cost-specialist.md
prep_entrevista: entrevistas/2026-11-19--wazuh-cloud-cost-specialist.md
motivo_descarte: null
keywords: [AWS, FinOps, Terraform]
brechas: [Kubernetes]
notas: ''
fecha_postulacion: '2026-11-21'
actualizado: '2026-12-01'
---

# Wazuh — Cloud Cost Specialist
""",
        encoding="utf-8",
    )

    env = paths.tenant_env(tenant_dir, "default")
    res_val = subprocess.run(
        [sys.executable, str(CODE_ROOT / "scripts" / "estado.py"), "validar"],
        cwd=CODE_ROOT,
        env=env,
        capture_output=True,
        text=True,
    )
    assert res_val.returncode == 0, res_val.stdout + res_val.stderr
    assert "[AVISO]" in (res_val.stdout + res_val.stderr)
    assert "[ERROR]" not in (res_val.stdout + res_val.stderr)

    res_sync = subprocess.run(
        [sys.executable, str(CODE_ROOT / "scripts" / "estado.py"), "sincronizar"],
        cwd=CODE_ROOT,
        env=env,
        capture_output=True,
        text=True,
    )
    assert res_sync.returncode == 0, res_sync.stdout + res_sync.stderr
    assert (tenant_dir / "postulaciones" / "tracker.md").is_file()
    assert (tenant_dir / "postulaciones" / "estado-postulaciones.csv").is_file()
    csv_text = (tenant_dir / "postulaciones" / "estado-postulaciones.csv").read_text(encoding="utf-8")
    assert "sin_respuesta" in csv_text
    assert "data/tenants/" not in csv_text


def test_orphan_rescue_and_cv_repair_pipeline(tmp_path: Path):
    """Orphan files in root data/ rescue only to default tenant; estado.py reparar regenerates missing active CVs + PDFs."""
    base_data = tmp_path / "data"
    stray_oferta_dir = base_data / "ofertas" / "2026-12-10"
    stray_oferta_dir.mkdir(parents=True, exist_ok=True)
    stray_file = stray_oferta_dir / "acme-finops-engineer.md"
    stray_file.write_text(
        """---
tipo: oferta
id: 2026-12-10--acme-finops-engineer
legacy_id: null
empresa: Acme Cloud
cargo: FinOps Engineer
url: https://example.com/jobs/acme-finops
portal: Greenhouse
fecha_captura: '2026-12-10'
modalidad: 100% Remoto (LatAm)
idioma: Inglés (C1)
salario: $4,500 USD/mes
match_score: 86
prioridad: alta
estado: cv_generado
angulo: finops
cv: data/tenants/default/cvs-generados/2026-12-10/cv-perdido.md
motivo_descarte: null
keywords: [AWS, FinOps, Cost Explorer]
brechas: [Snowflake]
notas: ''
fecha_postulacion: null
actualizado: '2026-12-10'
---

# Acme Cloud — FinOps Engineer
""",
        encoding="utf-8",
    )

    # Non-default tenant must NEVER absorb root orphans
    stats_other = paths.migrar_huerfanos_raiz_a_tenant(base_data, tenant_id="otheruser1234567")
    assert stats_other["rescatados"] == 0
    assert not (base_data / "tenants" / "otheruser1234567" / "ofertas" / "2026-12-10" / "acme-finops-engineer.md").exists()

    # Default tenant rescues orphan idempotently
    stats_default = paths.migrar_huerfanos_raiz_a_tenant(base_data, tenant_id="default")
    assert stats_default["rescatados"] == 1
    tenant_default = base_data / "tenants" / "default"
    rescued_oferta = tenant_default / "ofertas" / "2026-12-10" / "acme-finops-engineer.md"
    assert rescued_oferta.is_file()

    with paths.tenant_scope(tenant_default, "default"):
        perfil_builder.guardar_perfil_estructurado(
            _build_profile_payload(
                nombre="Elena Rojas",
                empresa="AndesTech",
                rol="FinOps Architect",
                titular="Senior Cloud FinOps Architect",
                skills=["AWS", "Cost Explorer", "Terraform", "Python"],
                logro="Ahorró USD 180k anuales optimizando instancias reservadas AWS.",
            )
        )

    env = paths.tenant_env(tenant_default, "default")
    res_rep = subprocess.run(
        [sys.executable, str(CODE_ROOT / "scripts" / "estado.py"), "reparar"],
        cwd=CODE_ROOT,
        env=env,
        capture_output=True,
        text=True,
    )
    assert res_rep.returncode == 0, res_rep.stdout + res_rep.stderr

    # Verify offer frontmatter now points to existing CV + material inside tenant_default (no data/tenants prefix)
    updated_text = rescued_oferta.read_text(encoding="utf-8")
    assert "data/tenants/default/" not in updated_text

    res_list = subprocess.run(
        [sys.executable, str(CODE_ROOT / "scripts" / "estado.py"), "listar", "--json"],
        cwd=CODE_ROOT,
        env=env,
        capture_output=True,
        text=True,
    )
    assert res_list.returncode == 0
    ofertas = json.loads(res_list.stdout)
    assert len(ofertas) == 1
    cv_rel = ofertas[0]["cv"]
    assert cv_rel and not cv_rel.startswith("data/tenants/")
    cv_md_path = tenant_default / cv_rel
    assert cv_md_path.is_file()
    assert cv_md_path.with_suffix(".html").is_file()
    assert cv_md_path.with_suffix(".pdf").is_file()


def test_zero_cross_tenant_leakage_sequential_and_concurrent(tmp_path: Path, monkeypatch):
    """Guarantees Tenant B NEVER sees Tenant A's name, employer, CVs, achievements, config, or chat sessions."""
    base_data = tmp_path / "cloud_data"
    monkeypatch.setenv("DATA_BASE_DIR", str(base_data))
    monkeypatch.setenv("MULTI_TENANT_MODE", "true")
    monkeypatch.setenv("AI_PROVIDER", "heuristica")
    monkeypatch.delenv("CF_ACCESS_AUD", raising=False)

    root_a = base_data / "tenants" / "tenanta000000001"
    root_b = base_data / "tenants" / "tenantb000000002"
    paths.ensure_tenant_dirs(root_a)
    paths.ensure_tenant_dirs(root_b)

    perfil_a = _build_profile_payload(
        nombre="Felipe Vergara",
        empresa="Colektia",
        rol="Cloud FinOps & DevSecOps Engineer",
        titular="Cloud FinOps & DevSecOps Engineer",
        skills=["AWS", "Terraform", "Wazuh", "FinOps"],
        logro="Redujo facturación AWS en Colektia mediante políticas FinOps.",
    )
    perfil_b = _build_profile_payload(
        nombre="María Ignacia Soto",
        empresa="BancoSur Digital",
        rol="Data Platform Engineer",
        titular="Senior Data Platform Engineer",
        skills=["Snowflake", "dbt", "Airflow", "BigQuery"],
        logro="Migró 450 pipelines analíticos a Snowflake en BancoSur Digital.",
    )

    with paths.tenant_scope(root_a, "tenanta000000001"):
        perfil_builder.guardar_perfil_estructurado(perfil_a)
        fpath_a, oid_a = evaluador_ia.guardar_ficha_evaluada(
            {
                "empresa": "Cloudflare",
                "titulo": "Cloud FinOps Engineer",
                "url": "https://example.com/a/cloudflare-finops",
                "portal": "Greenhouse",
                "ubicacion": "100% Remoto (LatAm)",
                "descripcion": "AWS Terraform FinOps Cost optimization role.",
            },
            {
                "match_score": 90,
                "prioridad": "alta",
                "angulo": "finops",
                "idioma": "Inglés (C1)",
                "modalidad_real": "100% Remoto",
                "keywords": ["AWS", "FinOps"],
                "brechas": ["Kubernetes"],
                "resumen_ia": "Excelente match.",
                "evaluado_por": "test",
            },
            hoy="2026-12-15",
            data_root=root_a,
        )
        assert fpath_a is not None and fpath_a.is_relative_to(root_a)

    with paths.tenant_scope(root_b, "tenantb000000002"):
        perfil_builder.guardar_perfil_estructurado(perfil_b)
        fpath_b, oid_b = evaluador_ia.guardar_ficha_evaluada(
            {
                "empresa": "Fintual",
                "titulo": "Data Platform Engineer",
                "url": "https://example.com/b/fintual-data",
                "portal": "BUK Chile",
                "ubicacion": "Remoto (Chile)",
                "descripcion": "Snowflake dbt Airflow data warehouse engineering.",
            },
            {
                "match_score": 91,
                "prioridad": "alta",
                "angulo": "core",
                "idioma": "Español",
                "modalidad_real": "100% Remoto (Chile)",
                "keywords": ["Snowflake", "dbt"],
                "brechas": ["Kafka"],
                "resumen_ia": "Match directo.",
                "evaluado_por": "test",
            },
            hoy="2026-12-15",
            data_root=root_b,
        )
        assert fpath_b is not None and fpath_b.is_relative_to(root_b)

    # Concurrent execution across threads for Tenant A and Tenant B
    def _worker_tenant(droot: Path, tid: str, oid: str) -> dict:
        with paths.tenant_scope(droot, tid):
            cv_md, slug = ensamblar_cv.ensamblar_cv(angulo="core", idioma="es", usar_ia=False, data_root=droot)
            p_loaded = perfil_builder.cargar_perfil_estructurado()
            _, of_meta = asistente_postulacion.buscar_oferta_por_id(oid, droot)
            mat_path = ensamblar_cv.generar_material_base(of_meta, "es", "core", perfil=p_loaded, data_root=droot)
            ans = asistente_postulacion.responder_preguntas_oferta(
                oferta_id_o_slug=oid,
                preguntas_raw="1. Cuéntanos tu experiencia más relevante y empresa actual.\n2. ¿Cuál es tu expectativa salarial?",
                idioma="es",
                guardar=True,
                data_root=droot,
                tenant_id=tid,
            )
            kg = grafo.KnowledgeGraph(droot)
            kg.build_from_repo()
            espejo_res = espejo_critico.conversar(
                mensaje="¿Me contratarías hoy para esta oferta y cuáles son mis fortalezas reales?",
                lente="hiring_manager",
                oferta_id=oid,
                data_root=droot,
                tenant_id=tid,
            )
            return {
                "slug": slug,
                "cv_md": cv_md,
                "material_md": mat_path.read_text(encoding="utf-8") if mat_path else "",
                "screening_md": ans["markdown"],
                "espejo_txt": espejo_res["respuesta"],
                "kg_nodes": json.dumps(kg.nodes, ensure_ascii=False),
            }

    with ThreadPoolExecutor(max_workers=2) as pool:
        fut_a = pool.submit(_worker_tenant, root_a, "tenanta000000001", oid_a)
        fut_b = pool.submit(_worker_tenant, root_b, "tenantb000000002", oid_b)
        res_a = fut_a.result()
        res_b = fut_b.result()

    # Tenant A contains Felipe / Colektia and ZERO María / BancoSur
    blob_a = "\n".join(res_a.values())
    assert "Felipe Vergara" in blob_a
    assert "Colektia" in blob_a
    assert "María Ignacia Soto" not in blob_a
    assert "BancoSur" not in blob_a

    # Tenant B contains María / BancoSur and ZERO Felipe / Colektia / Wazuh
    blob_b = "\n".join(res_b.values())
    assert "María Ignacia Soto" in blob_b
    assert "BancoSur" in blob_b
    for forbidden in ("Felipe", "Vergara", "Colektia", "Wazuh", "Cloudflare"):
        assert forbidden not in blob_b, f"Cross-tenant leak detected in Tenant B: found '{forbidden}'"

    # Also verify FastAPI HTTP isolation switching LOCAL_TENANT_ID
    client = TestClient(app)
    monkeypatch.setenv("LOCAL_TENANT_ID", "tenantb000000002")
    r_ofertas_b = client.get("/api/ofertas")
    assert r_ofertas_b.status_code == 200
    empresas_b = [o["empresa"] for o in r_ofertas_b.json()]
    assert empresas_b == ["Fintual"]

    r_perfil_b = client.get("/api/perfil")
    assert r_perfil_b.status_code == 200
    assert r_perfil_b.json()["perfil"]["datos_personales"]["nombre"] == "María Ignacia Soto"
    assert "Felipe" not in json.dumps(r_perfil_b.json(), ensure_ascii=False)
