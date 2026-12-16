import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / ".agents" / "skills" / "adaptador-cv" / "scripts"))

import cv_tailor_ats  # noqa: E402


class TestCvTailorAts(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.tmp_path = Path(self._tmp.name)
        (self.tmp_path / "perfil").mkdir(parents=True)
        (self.tmp_path / "ofertas" / "2026-12-16").mkdir(parents=True)
        (self.tmp_path / "cvs-generados").mkdir(parents=True)
        (self.tmp_path / "postulaciones" / "material").mkdir(parents=True)

        perfil_data = {
            "datos_personales": {
                "nombre": "Felipe Vergara",
                "email": "felipe@example.com",
                "telefono": "+56 9 1234 5678",
                "ubicacion": "Chile",
                "zona_horaria": "UTC-3",
                "linkedin": "https://linkedin.com/in/felipevergara",
                "github": "https://github.com/felipevergara",
                "idiomas": [{"idioma": "English", "nivel": "C1"}, {"idioma": "Spanish", "nivel": "Native"}],
            },
            "preferencias": {"modalidad": "remoto_100"},
            "titular_principal": "Cloud FinOps & DevSecOps Engineer",
            "resumen_profesional": "Cloud FinOps and DevSecOps Engineer with AWS and Kubernetes experience.",
            "skills": {"avanzado": ["AWS", "FinOps", "Terraform", "Kubernetes", "Python"], "intermedio": ["Wazuh", "DuckDB"]},
            "experiencias": [
                {
                    "empresa": "Colektia",
                    "cargo": "DevSecOps & Cloud FinOps Engineer",
                    "periodo": "2024 - Present",
                    "ubicacion": "Remote",
                    "bullets": [
                        "Reduced Amazon ElastiCache cost by 50% via right-sizing.",
                        "Saved ~$700 USD/month on Amazon EKS by auditing node pools.",
                    ],
                }
            ],
            "certificaciones": [{"nombre": "FinOps Certified Practitioner (FOCP)", "entidad": "FinOps Foundation", "fecha": "Nov 2026"}],
            "educacion": [{"titulo": "B.S. in Computer Science", "institucion": "UNAB", "periodo": "2026"}],
        }
        (self.tmp_path / "perfil" / "perfil-estructurado.json").write_text(
            json.dumps(perfil_data, ensure_ascii=False), encoding="utf-8"
        )

        oferta_md = """---
tipo: oferta
id: 2026-12-16--acme-finops-engineer
empresa: Acme Cloud
cargo: Senior Cloud FinOps Engineer
url: https://acme.example.com/jobs/1
portal: Greenhouse
fecha_captura: '2026-12-16'
modalidad: 100% Remoto
idioma: Inglés (C1)
salario: $4,000 USD/mes
match_score: 88
prioridad: alta
estado: evaluada
angulo: finops
cv: null
motivo_descarte: null
keywords: [AWS, FinOps, EKS, Terraform]
brechas: [Azure]
notas: ''
fecha_postulacion: null
actualizado: '2026-12-16'
---

## Job Description
We are looking for a Cloud FinOps Engineer experienced in AWS CUR, Kubernetes (EKS) cost allocation, Terraform, and Python automation. Azure experience is a plus.
"""
        (self.tmp_path / "ofertas" / "2026-12-16" / "acme-finops-engineer.md").write_text(oferta_md, encoding="utf-8")
        self._old_env = os.environ.get("CAREER_DATA_DIR")
        os.environ["CAREER_DATA_DIR"] = str(self.tmp_path)

    def tearDown(self):
        if self._old_env is None:
            os.environ.pop("CAREER_DATA_DIR", None)
        else:
            os.environ["CAREER_DATA_DIR"] = self._old_env
        self._tmp.cleanup()

    def test_tailor_cv_ats_end_to_end(self):
        fake_llm_response = {
            "ats_analysis": {
                "keywords_jd": ["AWS CUR", "Kubernetes", "EKS", "FinOps", "Terraform", "Python", "Azure"],
                "keywords_cubiertas": ["AWS CUR", "Kubernetes", "EKS", "FinOps", "Terraform", "Python"],
                "keywords_nuevas_resaltadas": ["AWS CUR", "Kubernetes (EKS) cost allocation"],
                "brechas_reales_omitidas": ["Azure"],
                "cobertura_pct": 86,
                "notas_estrategia": "Prioritized AWS CUR, EKS cost allocation and Terraform without inventing Azure.",
            },
            "cv": {
                "titular": "Cloud FinOps Engineer | AWS CUR, EKS Cost Allocation & Terraform",
                "resumen": "FinOps Certified Practitioner (FOCP) and DevSecOps Engineer specializing in AWS cost governance, Kubernetes (EKS) optimization, and Python/Terraform automation.",
                "skills": [
                    {"categoria": "Cloud FinOps & Cost Governance", "items": ["AWS CUR", "Cloud FinOps", "EKS Cost Allocation", "Savings Plans"]},
                    {"categoria": "Cloud, IaC & Automation", "items": ["AWS", "Kubernetes (EKS)", "Terraform", "Python"]},
                ],
                "experiencias": [
                    {
                        "empresa": "Colektia",
                        "cargo": "DevSecOps & Cloud FinOps Engineer",
                        "periodo": "2024 - Present",
                        "ubicacion": "Remote",
                        "bullets": [
                            "Reduced Amazon ElastiCache cost by 50% through utilization analysis and right-sizing.",
                            "Saved ~$700 USD/month (~$8,400/year) on Amazon EKS by auditing node pools and autoscaling.",
                            "Built $0-compute AWS CUR financial auditing pipeline in Python using DuckDB over S3.",
                        ],
                    }
                ],
            },
        }

        with (
            patch("evaluador_ia.detectar_proveedor_ia", return_value={"provider": "openrouter", "model": "google/gemini-2.5-pro"}),
            patch("evaluador_ia.llamar_llm_json", return_value=fake_llm_response),
        ):
            res = cv_tailor_ats.tailor_cv_ats(
                oferta_id="2026-12-16--acme-finops-engineer",
                idioma="en",
                angulo="finops",
                extra_context="Focus on Kubernetes cost allocation.",
                data_root=self.tmp_path,
            )

        self.assertTrue(res["ok"])
        self.assertEqual(res["pages"], 1)
        self.assertEqual(res["ats_report"]["cobertura_pct"], 86)
        self.assertIn("Azure", res["ats_report"]["brechas_reales_omitidas"])
        md_file = self.tmp_path / res["cv_path"]
        self.assertTrue(md_file.is_file())
        self.assertTrue(md_file.with_suffix(".html").is_file())
        md_text = md_file.read_text(encoding="utf-8")
        self.assertIn("AWS CUR", md_text)
        self.assertNotIn("Azure", md_text)

    def test_tailor_cv_ats_compacts_on_overflow(self):
        fake_llm_response = {
            "ats_analysis": {"keywords_jd": ["AWS"], "keywords_cubiertas": ["AWS"], "brechas_reales_omitidas": [], "cobertura_pct": 100},
            "cv": {
                "titular": "FinOps Engineer",
                "resumen": "A " * 200,
                "skills": [{"categoria": "Cloud", "items": [f"Skill{i}" for i in range(14)]}],
                "experiencias": [
                    {
                        "empresa": "Colektia",
                        "cargo": "Engineer",
                        "periodo": "2024 - Present",
                        "ubicacion": "Remote",
                        "bullets": [f"Bullet {i}" for i in range(7)],
                    }
                ],
            },
        }
        with (
            patch("evaluador_ia.detectar_proveedor_ia", return_value={"provider": "openrouter", "model": "google/gemini-2.5-pro"}),
            patch("evaluador_ia.llamar_llm_json", return_value=fake_llm_response),
            patch("cv_tailor_ats._contar_paginas_md", side_effect=[2, 2, 1]) as mock_pages,
        ):
            res = cv_tailor_ats.tailor_cv_ats(
                oferta_id="2026-12-16--acme-finops-engineer",
                idioma="en",
                angulo="finops",
                data_root=self.tmp_path,
            )

        self.assertEqual(mock_pages.call_count, 3)
        self.assertEqual(res["pages"], 1)

    def test_compactar_cv_data_reduces_density(self):
        long_cv = {
            "titular": "Test",
            "resumen": "A " * 200,
            "skills": [{"categoria": "Cat", "items": [f"S{i}" for i in range(15)]}],
            "experiencias": [{"empresa": "E1", "bullets": [f"B{i}" for i in range(8)]}],
        }
        comp1 = cv_tailor_ats._compactar_cv_data(long_cv, nivel=1)
        self.assertEqual(len(comp1["skills"][0]["items"]), 9)
        self.assertEqual(len(comp1["experiencias"][0]["bullets"]), 4)

        comp2 = cv_tailor_ats._compactar_cv_data(long_cv, nivel=2)
        self.assertEqual(len(comp2["skills"][0]["items"]), 7)
        self.assertEqual(len(comp2["experiencias"][0]["bullets"]), 3)
        self.assertLessEqual(len(comp2["resumen"]), 320)


if __name__ == "__main__":
    unittest.main()
