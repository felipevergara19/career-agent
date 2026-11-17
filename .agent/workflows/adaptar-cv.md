---
description: Genera o reutiliza el CV adaptado (md/html/pdf) para una oferta
---

# /adaptar-cv

1. Lee `AGENTS.md` (reglas globales y protocolo §2).
2. Lee completo `.agents/skills/adaptador-cv/SKILL.md` y sigue su procedimiento.
3. Tarea: Genera (o reutiliza) el CV adaptado para la oferta indicada. Sin argumentos, procesa las ofertas de `python3 scripts/estado.py listar --prioridad alta --sin-cv` de mayor a menor score.
4. Argumentos ([id-oferta | legacy_id]): usa lo que Felipe escribió después de `/adaptar-cv`.
5. Cierra con `python3 scripts/estado.py validar` y `python3 scripts/estado.py sincronizar`, y entrega el resumen final.
