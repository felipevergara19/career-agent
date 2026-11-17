---
description: Registra novedades de postulaciones, follow-ups y sincroniza el estado
---

# /tracker

1. Lee `AGENTS.md` (reglas globales y protocolo §2).
2. Lee completo `.agents/skills/perfil-tracker/SKILL.md` y sigue su procedimiento.
3. Tarea: Ejecuta el Flujo A. Si los argumentos traen novedades, regístralas con `scripts/estado.py mover`; si es un logro o certificación nueva, aplica también el Flujo C.
4. Argumentos ([novedad, ej: 'postulé a OF-013' | 'me llamaron de Wazuh' | 'aprobé FOCP']): usa lo que Felipe escribió después de `/tracker`.
5. Cierra con `python3 scripts/estado.py validar` y `python3 scripts/estado.py sincronizar`, y entrega el resumen final.
