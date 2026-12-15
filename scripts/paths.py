#!/usr/bin/env python3
"""Resolución centralizada y thread-safe de rutas Multi-Tenant para Career Agent.

Separa estrictamente:
- `CODE_ROOT`: directorio inmutable del código, scripts y skills (`/app` en Docker).
- `DATA_ROOT`: directorio aislado de datos del usuario autenticado (`CAREER_DATA_DIR`,
  p. ej. `/app/data/tenants/<tenant_id>` en la nube, o `CODE_ROOT` en modo local).

Usa `contextvars.ContextVar` para aislar peticiones concurrentes dentro del mismo
proceso FastAPI sin mutar variables globales ni contaminar `os.environ` entre usuarios.
"""

from __future__ import annotations

import os
import re
import shutil
import sys as _sys
from contextlib import contextmanager
from contextvars import ContextVar
from pathlib import Path
from typing import Iterator

# Garantiza que `import paths` y `from scripts import paths` compartan la misma instancia y ContextVars
_sys.modules.setdefault("paths", _sys.modules[__name__])
_sys.modules.setdefault("scripts.paths", _sys.modules[__name__])

CODE_ROOT: Path = Path(__file__).resolve().parent.parent

TENANT_SUBDIRS: tuple[str, ...] = (
    "perfil",
    "ofertas",
    "cvs-generados",
    "postulaciones",
    "entrevistas",
    "logs",
    ".locks",
)

_DATA_ROOT_VAR: ContextVar[Path | None] = ContextVar("career_data_root", default=None)
_TENANT_ID_VAR: ContextVar[str | None] = ContextVar("career_tenant_id", default=None)
_LEGACY_TENANT_PREFIX_RE = re.compile(r"^(?:data/)?tenants/[a-z0-9_-]+/")


def get_data_root(override: Path | str | None = None) -> Path:
    """Devuelve el `DATA_ROOT` activo para el contexto/subproceso actual."""
    if override is not None:
        return Path(override).resolve()
    ctx_val = _DATA_ROOT_VAR.get()
    if ctx_val is not None:
        return ctx_val
    env_val = os.environ.get("CAREER_DATA_DIR", "").strip()
    if env_val:
        return Path(env_val).resolve()
    return CODE_ROOT


def get_tenant_id(override: str | None = None) -> str:
    """Devuelve el `tenant_id` activo para el contexto/subproceso actual."""
    if override is not None and override.strip():
        return override.strip()
    ctx_tid = _TENANT_ID_VAR.get()
    if ctx_tid:
        return ctx_tid
    return os.environ.get("CAREER_TENANT_ID", "default").strip() or "default"


def ensure_tenant_dirs(data_root: Path | None = None) -> Path:
    """Garantiza que existan las subcarpetas estándar dentro del `DATA_ROOT`."""
    root = get_data_root(data_root)
    for sub in TENANT_SUBDIRS:
        (root / sub).mkdir(parents=True, exist_ok=True)
    return root


@contextmanager
def tenant_scope(data_root: Path | str, tenant_id: str = "default") -> Iterator[Path]:
    """Context manager thread/async-safe para fijar `DATA_ROOT` y `tenant_id`."""
    resolved = Path(data_root).resolve()
    tok_root = _DATA_ROOT_VAR.set(resolved)
    tok_tid = _TENANT_ID_VAR.set(tenant_id.strip() or "default")
    try:
        yield resolved
    finally:
        _DATA_ROOT_VAR.reset(tok_root)
        _TENANT_ID_VAR.reset(tok_tid)


def tenant_env(data_root: Path | str | None = None, tenant_id: str | None = None) -> dict[str, str]:
    """Construye un diccionario `env` para `subprocess.run` heredando el tenant activo."""
    env = os.environ.copy()
    env["CAREER_DATA_DIR"] = str(get_data_root(data_root))
    env["CAREER_TENANT_ID"] = get_tenant_id(tenant_id)
    return env


def strip_legacy_tenant_prefix(raw_path: str) -> str:
    """Limpia prefijos accidentales tipo `data/tenants/default/ofertas/...` -> `ofertas/...`."""
    clean = raw_path.strip().lstrip("/")
    return _LEGACY_TENANT_PREFIX_RE.sub("", clean)


def rel_to_data(path: Path | str, data_root: Path | None = None) -> str:
    """Ruta POSIX relativa al `DATA_ROOT` activo (nunca incluye `data/tenants/<id>/`)."""
    droot = get_data_root(data_root)
    p = Path(path)
    if p.is_absolute():
        resolved = p.resolve()
        if resolved.is_relative_to(droot):
            return resolved.relative_to(droot).as_posix()
        if resolved.is_relative_to(CODE_ROOT):
            return strip_legacy_tenant_prefix(resolved.relative_to(CODE_ROOT).as_posix())
        return p.name
    return strip_legacy_tenant_prefix(p.as_posix())


def resolve_in_data(rel_or_abs: Path | str, data_root: Path | None = None) -> Path:
    """Resuelve una ruta relativa de ficha/CV/material dentro del `DATA_ROOT` activo."""
    droot = get_data_root(data_root)
    if isinstance(rel_or_abs, Path) and rel_or_abs.is_absolute():
        return rel_or_abs.resolve()
    raw = str(rel_or_abs).strip()
    p = Path(raw)
    if p.is_absolute():
        return p.resolve()
    clean = strip_legacy_tenant_prefix(raw)
    candidate = (droot / clean).resolve()
    if not candidate.is_relative_to(droot):
        raise ValueError(f"Ruta fuera de DATA_ROOT rechazada: {raw}")
    return candidate


def perfil_dir(data_root: Path | None = None) -> Path:
    return get_data_root(data_root) / "perfil"


def ofertas_dir(data_root: Path | None = None) -> Path:
    return get_data_root(data_root) / "ofertas"


def cvs_dir(data_root: Path | None = None) -> Path:
    return get_data_root(data_root) / "cvs-generados"


def postulaciones_dir(data_root: Path | None = None) -> Path:
    return get_data_root(data_root) / "postulaciones"


def entrevistas_dir(data_root: Path | None = None) -> Path:
    return get_data_root(data_root) / "entrevistas"


def locks_dir(data_root: Path | None = None) -> Path:
    return get_data_root(data_root) / ".locks"


def logs_dir(data_root: Path | None = None) -> Path:
    return get_data_root(data_root) / "logs"


def migrar_huerfanos_raiz_a_tenant(
    base_data_dir: Path | str,
    tenant_id: str = "default",
    extra_roots: list[Path] | None = None,
) -> dict[str, int]:
    """Rescata de forma idempotente archivos escritos por error en la raíz `/app/data/{ofertas,cvs-generados,...}`
    o `/app/{ofertas,cvs-generados,...}` hacia `base_data_dir/tenants/default/`.

    - Solo aplica al tenant propietario `default` (jamás mezcla hacia otros tenants).
    - Nunca sobrescribe un archivo que ya exista en `tenants/default/`.
    """
    if tenant_id != "default":
        return {"rescatados": 0}

    base = Path(base_data_dir).resolve()
    tenant_root = (base / "tenants" / "default").resolve()
    if tenant_root == base:
        return {"rescatados": 0}

    origins = [base]
    if extra_roots:
        for r in extra_roots:
            rp = Path(r).resolve()
            if rp not in origins and rp != tenant_root:
                origins.append(rp)

    stats: dict[str, int] = {
        "ofertas": 0,
        "cvs-generados": 0,
        "postulaciones": 0,
        "entrevistas": 0,
        "perfil": 0,
        "rescatados": 0,
    }
    migratable = ("ofertas", "cvs-generados", "postulaciones", "entrevistas", "perfil")

    for origin in origins:
        for sub in migratable:
            src_sub = origin / sub
            if not src_sub.is_dir():
                continue
            dst_sub = tenant_root / sub
            for src_file in src_sub.rglob("*"):
                if not src_file.is_file() or src_file.name.startswith(".") and src_file.name != ".ai-config.json":
                    continue
                # Evitar recursión si por algún motivo `tenants/` estuviera dentro
                if tenant_root in src_file.resolve().parents:
                    continue
                # No copiar plantillas públicas vacías si ya hay perfil
                if sub == "perfil" and src_file.name.endswith(".example.md"):
                    continue
                rel = src_file.relative_to(src_sub)
                dst_file = dst_sub / rel
                if not dst_file.exists():
                    dst_file.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(src_file, dst_file)
                    stats[sub] += 1
                    stats["rescatados"] += 1

    return stats
