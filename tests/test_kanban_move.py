import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


class TestKanbanMoveAndRefresh(unittest.TestCase):
    def test_frontend_has_optimistic_move_and_no_store_cache(self):
        html = (ROOT / "app" / "static" / "index.html").read_text(encoding="utf-8")
        self.assertIn("let LOAD_DATA_SEQ = 0;", html)
        self.assertIn('fetch("/api/ofertas", { cache: "no-store" })', html)
        self.assertIn("function actualizarContadoresKpi(ofertas)", html)
        self.assertIn("const snapshot = idx >= 0 ? { ...OFERTAS[idx] } : null;", html)
        self.assertIn("if (actual && actual.estado === targetEstado) return;", html)
        self.assertIn("closeDrawer();\n        await ejecutarMovimiento(targetId", html)

    def test_backend_mover_returns_oferta_and_no_store_header(self):
        main_src = (ROOT / "app" / "main.py").read_text(encoding="utf-8")
        self.assertIn('response.headers["Cache-Control"] = "no-store, no-cache, must-revalidate"', main_src)
        self.assertIn("def _actualizar_oferta_pg_rapido(", main_src)
        self.assertIn("def _schedule_bg_sync(", main_src)
        self.assertIn('return {"ok": True, "oferta": oferta_act, "stdout": res.stdout}', main_src)


if __name__ == "__main__":
    unittest.main()
