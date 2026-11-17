---
description: 'Director: pipeline extremo a extremo (buscar → CVs → material → sincronizar → Drive)'
---

# /pipeline

1. Lee `AGENTS.md` (reglas globales y protocolo §2). Eres el director: delegas cada etapa al rol correspondiente y verificas los hand-offs en el estado en archivos.
2. Ejecuta `python3 scripts/estado.py validar`. Si hay errores, detente y repórtalos.
3. Salvo que Felipe escriba `sin-busqueda` después de `/pipeline`: lee `.agents/skills/buscador-ofertas/SKILL.md` y ejecuta la búsqueda (con foco y tope si se indicaron).
4. Ejecuta `python3 scripts/estado.py listar --prioridad alta --sin-cv`. Para cada oferta, lee `.agents/skills/adaptador-cv/SKILL.md` y genera CV + material de postulación (si el Agent Manager lo permite, un agente por oferta en paralelo).
5. Verifica que cada oferta quede en `cv_generado` con `cv` y `material`.
6. Ejecuta `python3 scripts/estado.py sincronizar` y, si Felipe escribió `drive`, `python3 scripts/drive_sync.py`.
7. Entrega el resumen ejecutivo: ofertas nuevas, CVs, material y links para postular.

Alternativa multi-herramienta: `python3 scripts/pipeline.py --help` (lanza cada rol en Claude Code o Cursor según `agentes.yaml`).
