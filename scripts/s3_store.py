#!/usr/bin/env python3
"""Almacenamiento durable Multi-Tenant en AWS S3 para binarios y adjuntos.

Guarda y restaura por `tenant_id` bajo `s3://<BACKUPS_BUCKET>/tenants/<tenant_id>/...`
los archivos no estructurados (CVs PDF/HTML/MD, documentos subidos al perfil,
materiales de postulación y guías de entrevista).

Es 100% no-op cuando `BACKUPS_BUCKET` no está definido (modo local o tests sin S3).
"""

from __future__ import annotations

import os
from pathlib import Path
import sys

sys.modules.setdefault("s3_store", sys.modules[__name__])
sys.modules.setdefault("scripts.s3_store", sys.modules[__name__])

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import paths  # noqa: E402


def get_bucket() -> str:
    return os.environ.get("BACKUPS_BUCKET", "").strip()


def is_enabled() -> bool:
    return bool(get_bucket())


def _get_s3_client(client=None):
    if client is not None:
        return client
    import boto3

    region = os.environ.get("AWS_REGION", "us-east-1").strip() or "us-east-1"
    return boto3.client("s3", region_name=region)


def _s3_key(rel_path: str, tenant_id: str) -> str:
    clean_rel = paths.strip_legacy_tenant_prefix(rel_path).lstrip("/")
    return f"tenants/{tenant_id}/{clean_rel}"


def upload_tenant_file(
    local_path: Path | str,
    data_root: Path | None = None,
    tenant_id: str | None = None,
    client=None,
) -> bool:
    """Sube un archivo local del tenant hacia S3 con cifrado AES256 (best-effort)."""
    bucket = get_bucket()
    if not bucket:
        return False

    droot = paths.get_data_root(data_root)
    tid = paths.get_tenant_id(tenant_id)
    p = Path(local_path)
    if not p.is_absolute():
        p = paths.resolve_in_data(p, droot)
    if not p.is_file():
        return False

    rel = paths.rel_to_data(p, droot)
    key = _s3_key(rel, tid)
    try:
        s3 = _get_s3_client(client)
        s3.upload_file(
            str(p),
            bucket,
            key,
            ExtraArgs={"ServerSideEncryption": "AES256"},
        )
        return True
    except Exception:
        return False


def upload_cv_bundle(
    md_path: Path | str,
    data_root: Path | None = None,
    tenant_id: str | None = None,
    client=None,
) -> int:
    """Sube el paquete completo de un CV (.md, .html y .pdf) si existe en disco."""
    if not get_bucket():
        return 0
    droot = paths.get_data_root(data_root)
    base = Path(md_path)
    if not base.is_absolute():
        base = paths.resolve_in_data(base, droot)
    count = 0
    for ext in (".md", ".html", ".pdf"):
        cand = base.with_suffix(ext)
        if cand.is_file() and upload_tenant_file(cand, data_root=droot, tenant_id=tenant_id, client=client):
            count += 1
    return count


def download_tenant_file(
    rel_path: str,
    data_root: Path | None = None,
    tenant_id: str | None = None,
    client=None,
) -> Path | None:
    """Descarga un archivo del tenant desde S3 hacia `DATA_ROOT` si existe en el bucket."""
    bucket = get_bucket()
    if not bucket:
        return None

    droot = paths.get_data_root(data_root)
    tid = paths.get_tenant_id(tenant_id)
    target = paths.resolve_in_data(rel_path, droot)
    if target.is_file():
        return target

    rel = paths.rel_to_data(target, droot)
    key = _s3_key(rel, tid)
    try:
        s3 = _get_s3_client(client)
        target.parent.mkdir(parents=True, exist_ok=True)
        tmp_path = target.with_suffix(target.suffix + ".tmp")
        s3.download_file(bucket, key, str(tmp_path))
        tmp_path.replace(target)
        return target
    except Exception:
        try:
            tmp_cand = target.with_suffix(target.suffix + ".tmp")
            if tmp_cand.exists():
                tmp_cand.unlink()
        except Exception:
            pass
        return None


def sync_tenant_dir_from_s3(
    subdir: str,
    data_root: Path | None = None,
    tenant_id: str | None = None,
    client=None,
) -> int:
    """Restaura archivos faltantes de un subdirectorio del tenant desde S3."""
    bucket = get_bucket()
    if not bucket:
        return 0

    droot = paths.get_data_root(data_root)
    tid = paths.get_tenant_id(tenant_id)
    clean_sub = subdir.strip("/").lstrip(".")
    prefix = f"tenants/{tid}/{clean_sub}/"
    restored = 0
    try:
        s3 = _get_s3_client(client)
        paginator = s3.get_paginator("list_objects_v2")
        for page in paginator.paginate(Bucket=bucket, Prefix=prefix):
            for obj in page.get("Contents") or []:
                key = str(obj.get("Key") or "")
                if not key or key.endswith("/"):
                    continue
                rel = key[len(f"tenants/{tid}/"):]
                target = paths.resolve_in_data(rel, droot)
                if not target.is_file():
                    target.parent.mkdir(parents=True, exist_ok=True)
                    tmp_path = target.with_suffix(target.suffix + ".tmp")
                    s3.download_file(bucket, key, str(tmp_path))
                    tmp_path.replace(target)
                    restored += 1
    except Exception:
        return restored
    return restored
