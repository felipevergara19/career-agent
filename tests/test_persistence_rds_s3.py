"""Tests for durable RDS + S3 persistence, Fernet AI config encryption, anti-wipe guard, and on-demand S3 file recovery."""

from __future__ import annotations

import json
from pathlib import Path
import shutil
import sys
from types import SimpleNamespace

from fastapi.testclient import TestClient

from app.main import app
from scripts import db_sync, paths, s3_store


class _FakeS3Client:
    def __init__(self):
        self.objects: dict[tuple[str, str], bytes] = {}

    def upload_file(self, filename: str, bucket: str, key: str, ExtraArgs=None):
        self.objects[(bucket, key)] = Path(filename).read_bytes()

    def download_file(self, bucket: str, key: str, filename: str):
        if (bucket, key) not in self.objects:
            raise FileNotFoundError(key)
        Path(filename).write_bytes(self.objects[(bucket, key)])

    def get_paginator(self, name: str):
        parent = self

        class _Paginator:
            def paginate(self, Bucket: str, Prefix: str):
                contents = [
                    {"Key": k}
                    for (b, k) in sorted(parent.objects)
                    if b == Bucket and k.startswith(Prefix)
                ]
                return [{"Contents": contents}]

        return _Paginator()


def test_s3_store_tenant_isolation_and_api_files_recovery(tmp_path: Path, monkeypatch):
    base_data = tmp_path / "data"
    monkeypatch.setenv("DATA_BASE_DIR", str(base_data))
    monkeypatch.setenv("MULTI_TENANT_MODE", "true")
    monkeypatch.delenv("CF_ACCESS_AUD", raising=False)
    monkeypatch.setenv("BACKUPS_BUCKET", "career-agent-backups-test")

    fake_s3 = _FakeS3Client()
    monkeypatch.setattr(s3_store, "_get_s3_client", lambda client=None: fake_s3)

    tid = "tenantpersist01"
    troot = base_data / "tenants" / tid
    paths.ensure_tenant_dirs(troot)

    # Create a CV bundle and upload to S3
    cv_dir = troot / "cvs-generados" / "2026-12-15"
    cv_dir.mkdir(parents=True, exist_ok=True)
    cv_md = cv_dir / "cv-test.md"
    cv_md.write_text("# CV Test\n", encoding="utf-8")
    cv_pdf = cv_dir / "cv-test.pdf"
    cv_pdf.write_bytes(b"%PDF-1.4 fake-pdf-bytes")

    uploaded = s3_store.upload_cv_bundle(cv_md, data_root=troot, tenant_id=tid)
    assert uploaded == 2
    assert ("career-agent-backups-test", f"tenants/{tid}/cvs-generados/2026-12-15/cv-test.pdf") in fake_s3.objects

    # Simulate EC2 disk loss
    shutil.rmtree(troot / "cvs-generados")
    assert not cv_pdf.exists()

    # FastAPI /api/files/... automatically restores PDF from S3
    monkeypatch.setenv("LOCAL_TENANT_ID", tid)
    client = TestClient(app)
    resp = client.get("/api/files/cvs-generados/2026-12-15/cv-test.pdf")
    assert resp.status_code == 200
    assert resp.content == b"%PDF-1.4 fake-pdf-bytes"
    assert cv_pdf.is_file()

    # Another tenant must NOT access tenantpersist01's S3 object
    monkeypatch.setenv("LOCAL_TENANT_ID", "other9999999999")
    resp_other = client.get("/api/files/cvs-generados/2026-12-15/cv-test.pdf")
    assert resp_other.status_code == 404


def test_rds_hydration_fernet_config_and_anti_wipe_guard(tmp_path: Path, monkeypatch):
    """Validates RDS -> Disk hydration (profile, offers, chat, graph, encrypted AI config, companies)
    and ensures sync_postgres NEVER deletes RDS offers when local disk is empty."""
    monkeypatch.setenv("DATABASE_URL", "postgresql://user:pass@rds.internal:5432/career_agent")
    monkeypatch.setenv("IA_CONFIG_KEY", "unit-test-secret-key")
    monkeypatch.delenv("BACKUPS_BUCKET", raising=False)

    tid = "default"
    troot = tmp_path / "tenants" / tid
    paths.ensure_tenant_dirs(troot)

    encrypted_cfg = db_sync._fernet_instance().encrypt(
        json.dumps({"OPENROUTER_API_KEY": "sk-or-test-123", "AI_PROVIDER": "openrouter"}).encode("utf-8")
    ).decode("utf-8")

    state_db = {
        "deleted_called": False,
        "perfil": {
            "datos": {
                "datos_personales": {"nombre": "Felipe Vergara", "email": "felipe@example.test"},
                "titular_principal": "Cloud FinOps & DevSecOps Engineer",
                "skills": {"avanzado": ["AWS", "Terraform"], "intermedio": [], "aprendiendo": []},
            },
            "perfil_md": "# Perfil Maestro\n- **Nombre completo:** Felipe Vergara\n",
            "preferencias_md": "# Preferencias\n- 100% Remoto\n",
        },
        "ofertas": [
            {
                "id": "2026-12-15--acme-finops",
                "empresa": "Acme",
                "cargo": "FinOps Engineer",
                "url": "https://example.com/acme",
                "portal": "Greenhouse",
                "fecha_captura": "2026-12-15",
                "modalidad": "100% Remoto",
                "idioma": "Inglés (C1)",
                "salario": "$4,500 USD/mes",
                "match_score": 88,
                "prioridad": "alta",
                "estado": "evaluada",
                "angulo": "finops",
                "cv": None,
                "motivo_descarte": None,
                "keywords": ["AWS", "FinOps"],
                "brechas": ["Kubernetes"],
                "desglose": {"tecnico_35": 32},
                "logros_grafo": ["Ahorro AWS"],
                "resumen_ia": "Muy buen match.",
                "evaluado_por": "test",
                "cuerpo_md": "# Acme — FinOps Engineer\n\nFicha recuperada desde RDS.",
                "notas": "Muy buen match.",
                "fecha_postulacion": None,
                "actualizado": "2026-12-15",
            }
        ],
        "espejo": [{"id": "esp-1", "titulo": "Revisión FinOps", "mensajes": [{"role": "user", "content": "Hola"}]}],
        "grafo": {"tenant_id": tid, "total_nodos": 5, "total_aristas": 4, "nodos": {"n1": {}}, "aristas": []},
        "empresas_yaml": "buk:\n  - fintual\n",
        "config_ia": encrypted_cfg,
    }

    class _FakeResult:
        def __init__(self, rows):
            self._rows = rows

        def fetchone(self):
            return self._rows[0] if self._rows else None

        def fetchall(self):
            return self._rows

    class _FakeCursor:
        def __enter__(self):
            return self

        def __exit__(self, *args):
            return False

        def execute(self, sql: str, params=None):
            s = " ".join(sql.split())
            if "DELETE FROM ofertas" in s:
                state_db["deleted_called"] = True
            if "SELECT COUNT(*) FROM ofertas" in s:
                return _FakeResult([(len(state_db["ofertas"]),)])
            if "FROM perfil_usuario" in s:
                return _FakeResult([state_db["perfil"]])
            if "SELECT * FROM ofertas" in s:
                return _FakeResult(state_db["ofertas"])
            if "FROM conversaciones_espejo" in s:
                return _FakeResult([{"datos": x} for x in state_db["espejo"]])
            if "FROM grafo_snapshots" in s:
                return _FakeResult([{"datos": state_db["grafo"]}])
            if "FROM empresas_target_usuario" in s:
                return _FakeResult([{"contenido_yaml": state_db["empresas_yaml"]}])
            if "FROM config_ia_usuario" in s:
                return _FakeResult([{"payload_cifrado": state_db["config_ia"]}])
            return _FakeResult([])

    class _FakeConn:
        def __enter__(self):
            return self

        def __exit__(self, *args):
            return False

        def cursor(self):
            return _FakeCursor()

        def commit(self):
            pass

    fake_psycopg = SimpleNamespace(connect=lambda *a, **kw: _FakeConn())
    fake_rows = SimpleNamespace(dict_row=object())
    monkeypatch.setitem(sys.modules, "psycopg", fake_psycopg)
    monkeypatch.setitem(sys.modules, "psycopg.rows", fake_rows)

    # Running sync_postgres on an empty disk MUST NOT delete RDS offers; it must hydrate them instead
    count = db_sync.sync_postgres("postgresql://user:pass@rds.internal:5432/career_agent", data_root=troot, tenant_id=tid)
    assert count == 1
    assert state_db["deleted_called"] is False

    # Verify all durable artifacts were restored to disk from RDS
    assert (troot / "perfil" / "perfil-estructurado.json").is_file()
    assert "Felipe Vergara" in (troot / "perfil" / "perfil-maestro.md").read_text(encoding="utf-8")
    assert (troot / "ofertas" / "2026-12-15" / "acme-finops.md").is_file()
    assert "Ficha recuperada desde RDS." in (troot / "ofertas" / "2026-12-15" / "acme-finops.md").read_text(encoding="utf-8")
    assert json.loads((troot / "postulaciones" / "conversaciones-espejo.json").read_text(encoding="utf-8"))[0]["id"] == "esp-1"
    assert json.loads((troot / "postulaciones" / "grafo_conocimiento.json").read_text(encoding="utf-8"))["total_nodos"] == 5
    assert "fintual" in (troot / "perfil" / "empresas-target.yaml").read_text(encoding="utf-8")

    cfg_restored = json.loads((troot / "postulaciones" / ".ai-config.json").read_text(encoding="utf-8"))
    assert cfg_restored["OPENROUTER_API_KEY"] == "sk-or-test-123"
