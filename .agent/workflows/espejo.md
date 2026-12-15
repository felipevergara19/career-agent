---
description: Conversación crítica sobre tu perfil como Hiring Manager (¿me contratarías?, ¿sirvo para este rol?, ¿qué me falta?)
---

# /espejo

1. Lee `AGENTS.md` (protocolo §2 y Modo Orquestador §3) y `agentes.yaml`.
2. Delega mediante `invoke_subagent` (`TypeName: "self"`, `Role: "Espejo Crítico"`, `Model: <agentes.yaml → roles.espejo-critico.modelos.antigravity>`). El subagente lee `.agents/skills/espejo-critico/SKILL.md`, ejecuta `python3 scripts/espejo_critico.py --contexto` y conversa con honestidad basada estrictamente en el perfil real, Neo4j GraphRAG y métricas del embudo.
3. Argumentos ([pregunta | --oferta <id> | --rol-objetivo "<rol>"]): usa lo que el usuario escribió después de `/espejo`.
