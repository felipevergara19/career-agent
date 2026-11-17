---
description: Flujo completo: tracker → búsqueda → CVs → brechas → resumen
---

# /corrida-diaria

1. Lee `AGENTS.md` (reglas globales y protocolo §2).
2. Para cada etapa de `AGENTS.md` §4, lee la skill del rol en `.agents/skills/<rol>/SKILL.md` antes de ejecutarla.
3. Tarea: Ejecuta la corrida diaria definida en `AGENTS.md` §4, etapa por etapa, leyendo la skill de cada rol en `.agents/skills/<rol>/SKILL.md` antes de ejecutarla. Respeta la propiedad de archivos (§2.4) y cierra con `python3 scripts/estado.py validar` y `python3 scripts/estado.py sincronizar`.
4. Cierra con `python3 scripts/estado.py validar` y `python3 scripts/estado.py sincronizar`, y entrega el resumen final.
