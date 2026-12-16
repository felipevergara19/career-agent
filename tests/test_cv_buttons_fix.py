import os
import re
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / ".agents" / "skills" / "adaptador-cv" / "scripts"))

import render_cv  # noqa: E402


class TestCvButtonsFix(unittest.TestCase):
    def test_index_html_has_no_data_ofertas_bug_and_has_pdf_controls(self):
        html = (ROOT / "app" / "static" / "index.html").read_text(encoding="utf-8")
        self.assertNotIn("DATA.ofertas", html)
        self.assertIn("function abrirModalTailorAts", html)
        self.assertIn("function generarCvDrawer", html)
        self.assertIn("id=\"d-cv-status-bar\"", html)
        self.assertIn("function verPdfEnVisor()", html)
        self.assertIn("function actualizarVisorPdfDrawer(", html)

    def test_main_py_has_single_tailor_route_and_returns_pdf_path(self):
        main_src = (ROOT / "app" / "main.py").read_text(encoding="utf-8")
        tailor_routes = re.findall(r'@app\.post\("/api/ofertas/\{oferta_id\}/tailor-cv-ats"\)', main_src)
        self.assertEqual(len(tailor_routes), 1)
        self.assertIn('"pdf_path": pdf_rel', main_src)
        self.assertIn('"pdf_exists": pdf_exists', main_src)

    def test_render_cv_respects_chrome_bin_env(self):
        with tempfile.NamedTemporaryFile() as tmp:
            with patch.dict(os.environ, {"CHROME_BIN": tmp.name}):
                self.assertEqual(render_cv.find_chrome_binary(), tmp.name)


if __name__ == "__main__":
    unittest.main()
