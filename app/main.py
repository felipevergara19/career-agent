"""API y Dashboard web local para Career Agent."""

from __future__ import annotations

import json
import os
import subprocess
import sys
import threading
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse, HTMLResponse
from pydantic import BaseModel

ROOT = Path(__file__).resolve().parent.parent
STATIC_DIR = Path(__file__).resolve().parent / "static"

app = FastAPI(title="Career Agent", version="1.0.0")

_pipeline_lock = threading.Lock()
_pipeline_state = {"running": False, "last_exit": None, "last_output": ""}


class MoverPayload(BaseModel):
    estado: str
    nota: str | None = None
    motivo: str | None = None


class PipelinePayload(BaseModel):
    foco: str = ""
    sin_busqueda: bool = False


def _run_py(script: str, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(ROOT / "scripts" / script), *args],
        cwd=ROOT,
        text=True,
        capture_output=True,
    )


def _sync_dbs_best_effort() -> None:
    if os.environ.get("DATABASE_URL") or os.environ.get("NEO4J_URI"):
        _run_py("db_sync.py", "--all")


@app.get("/", response_class=HTMLResponse)
def index():
    html_path = STATIC_DIR / "index.html"
    if not html_path.exists():
        raise HTTPException(status_code=404, detail="Dashboard no encontrado")
    return html_path.read_text(encoding="utf-8")


@app.get("/api/health")
def health():
    pg_ok = False
    neo_ok = False
    db_url = os.environ.get("DATABASE_URL")
    if db_url:
        try:
            import psycopg

            with psycopg.connect(db_url, connect_timeout=2) as conn:
                conn.execute("SELECT 1")
            pg_ok = True
        except Exception:
            pg_ok = False

    neo_uri = os.environ.get("NEO4J_URI")
    if neo_uri:
        try:
            from neo4j import GraphDatabase

            auth_raw = os.environ.get("NEO4J_AUTH", "neo4j/career_neo4j_pass")
            user, pwd = auth_raw.split("/", 1) if "/" in auth_raw else ("neo4j", auth_raw)
            driver = GraphDatabase.driver(neo_uri, auth=(user, pwd))
            driver.verify_connectivity()
            driver.close()
            neo_ok = True
        except Exception:
            neo_ok = False

    return {"status": "ok", "postgres": pg_ok, "neo4j": neo_ok}


@app.get("/api/ofertas")
def listar_ofertas():
    db_url = os.environ.get("DATABASE_URL")
    if db_url:
        try:
            import psycopg
            from psycopg.rows import dict_row

            with psycopg.connect(db_url, row_factory=dict_row, connect_timeout=2) as conn:
                rows = conn.execute(
                    "SELECT * FROM ofertas ORDER BY COALESCE(match_score, -1) DESC, fecha_captura DESC"
                ).fetchall()
                if rows:
                    return rows
        except Exception:
            pass

    res = _run_py("estado.py", "listar", "--json")
    if res.returncode != 0:
        raise HTTPException(status_code=500, detail=res.stderr)
    return json.loads(res.stdout or "[]")


@app.post("/api/ofertas/{oferta_id}/mover")
def mover_oferta(oferta_id: str, body: MoverPayload):
    args = ["mover", oferta_id, body.estado]
    if body.nota:
        args.extend(["--nota", body.nota])
    if body.motivo:
        args.extend(["--motivo", body.motivo])
    res = _run_py("estado.py", *args)
    if res.returncode != 0:
        raise HTTPException(status_code=400, detail=res.stderr or res.stdout)
    _run_py("estado.py", "sincronizar")
    _sync_dbs_best_effort()
    return {"ok": True, "stdout": res.stdout}


@app.get("/api/grafo/stats")
def grafo_stats():
    neo_uri = os.environ.get("NEO4J_URI")
    if neo_uri:
        try:
            from neo4j import GraphDatabase

            auth_raw = os.environ.get("NEO4J_AUTH", "neo4j/career_neo4j_pass")
            user, pwd = auth_raw.split("/", 1) if "/" in auth_raw else ("neo4j", auth_raw)
            driver = GraphDatabase.driver(neo_uri, auth=(user, pwd))
            with driver.session() as session:
                n_nodes = session.run("MATCH (n:Entity) RETURN count(n) AS c").single()["c"]
                n_rels = session.run("MATCH ()-[r]->() RETURN count(r) AS c").single()["c"]
                top_skills = [
                    {"skill": r["skill"], "demanda": r["demanda"]}
                    for r in session.run(
                        """
                        MATCH (:Oferta)-[:REQUIERE_SKILL]->(s:Skill)
                        RETURN s.nombre AS skill, count(*) AS demanda
                        ORDER BY demanda DESC LIMIT 10
                        """
                    )
                ]
            driver.close()
            return {"source": "neo4j", "nodos": n_nodes, "aristas": n_rels, "top_skills": top_skills}
        except Exception:
            pass

    grafo_path = ROOT / "postulaciones" / "grafo_conocimiento.json"
    if grafo_path.exists():
        data = json.loads(grafo_path.read_text(encoding="utf-8"))
        return {
            "source": "json",
            "nodos": data.get("total_nodos", 0),
            "aristas": data.get("total_aristas", 0),
            "top_skills": [],
        }
    return {"source": "none", "nodos": 0, "aristas": 0, "top_skills": []}


@app.post("/api/sync")
def sync_all():
    res_estado = _run_py("estado.py", "sincronizar")
    res_grafo = _run_py("grafo.py", "--construir")
    res_db = _run_py("db_sync.py", "--all")
    return {
        "ok": res_estado.returncode == 0 and res_grafo.returncode == 0,
        "estado": res_estado.stdout,
        "grafo": res_grafo.stdout,
        "db": res_db.stdout + res_db.stderr,
    }


@app.post("/api/pipeline/run")
def run_pipeline(body: PipelinePayload):
    if _pipeline_state["running"]:
        raise HTTPException(status_code=409, detail="El pipeline ya está corriendo")

    def _worker():
        with _pipeline_lock:
            _pipeline_state["running"] = True
            try:
                args = []
                if body.foco:
                    args.extend(["--foco", body.foco])
                if body.sin_busqueda:
                    args.append("--sin-busqueda")
                res = _run_py("pipeline.py", *args)
                _run_py("grafo.py", "--construir")
                _sync_dbs_best_effort()
                _pipeline_state["last_exit"] = res.returncode
                _pipeline_state["last_output"] = (res.stdout or "")[-4000:]
            finally:
                _pipeline_state["running"] = False

    threading.Thread(target=_worker, daemon=True).start()
    return {"started": True}


@app.get("/api/pipeline/status")
def pipeline_status():
    return _pipeline_state


@app.get("/api/files/{rel_path:path}")
def serve_file(rel_path: str):
    target = (ROOT / rel_path).resolve()
    allowed_roots = [(ROOT / "cvs-generados").resolve(), (ROOT / "ofertas").resolve()]
    if not any(str(target).startswith(str(base)) for base in allowed_roots) or not target.is_file():
        raise HTTPException(status_code=404, detail="Archivo no disponible")
    return FileResponse(target)
