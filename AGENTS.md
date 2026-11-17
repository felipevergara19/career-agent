# Career Agent System — Felipe Vergara Peñaloza

Este repositorio contiene el ecosistema de **3 agentes especializados** de carrera profesional para **Felipe Vergara Peñaloza** (*Cloud FinOps & DevSecOps Engineer*).

---

## Arquitectura de Carpetas y Memoria Compartida

- [perfil/perfil-maestro.md](file:///home/felipe/repos/career-agent/perfil/perfil-maestro.md): Fuente de verdad única con el stack técnico (🟢/🟡/🔴), logros cuantificables (*Impact Log*), certificaciones (FOCP, AWS SAA-C03) e idiomas (Inglés C1 / Español nativo).
- [perfil/preferencias.md](file:///home/felipe/repos/career-agent/perfil/preferencias.md): Filtros no negociables (100% remoto, rol IC, metas salariales de $2.5M–$3.2M CLP y $3,000–$5,500 USD) y rúbrica de puntaje de ofertas (0–100 pts).
- `ofertas/YYYY-MM-DD/`: Ofertas laborales encontradas, filtradas y evaluadas diariamente.
- `cvs-generados/YYYY-MM-DD/`: CVs adaptados a medida para cada oferta (en formato `.md`, `.html` y `.pdf` optimizado para ATS).
- [postulaciones/tracker.md](file:///home/felipe/repos/career-agent/postulaciones/tracker.md): Tablero maestro de postulaciones, estados, KPIs de conversión y aprendizajes de entrevistas.
- [postulaciones/mejoras-perfil.md](file:///home/felipe/repos/career-agent/postulaciones/mejoras-perfil.md): Radar de mejora continua (hitos de certificaciones, backlog técnico convertible en logros de CV y brechas detectadas en el mercado).

---

## Los 3 Agentes del Sistema (`.agents/skills/`)

1. **Agente Buscador de Ofertas (`buscador-ofertas`)** — [SKILL.md](file:///home/felipe/repos/career-agent/.agents/skills/buscador-ofertas/SKILL.md)
   - Rastrea LinkedIn, Get on Board, Indeed/Glassdoor/Laborum/Bumeran, portales remotos globales y páginas de AWS Premier Partners.
   - Evalúa cada oferta con la rúbrica de 0 a 100 puntos y guarda las que obtienen **>= 65 pts** en `ofertas/YYYY-MM-DD/`.
2. **Agente Especialista y Adaptador de CV (`adaptador-cv`)** — [SKILL.md](file:///home/felipe/repos/career-agent/.agents/skills/adaptador-cv/SKILL.md)
   - Toma el Perfil Maestro y la oferta objetivo, reordena el *Impact Log* según el ángulo de la vacante (*FinOps*, *DevSecOps* o *AWS Cloud/Automation*), optimiza keywords para ATS y genera el CV en `.md`, `.html` y `.pdf` dentro de `cvs-generados/`.
3. **Agente de Perfil y Seguimiento (`perfil-tracker`)** — [SKILL.md](file:///home/felipe/repos/career-agent/.agents/skills/perfil-tracker/SKILL.md)
   - Lleva la cuenta de todas las postulaciones en `postulaciones/tracker.md`, detecta brechas técnicas repetidas en el mercado y actualiza `perfil/perfil-maestro.md` con nuevos logros cuantificables.

---

## Flujo de Ejecución Diaria ("Corrida Diaria")

Cuando el usuario pida **"Ejecuta la corrida diaria"** (o cuando se dispare la automatización programada):
1. Activa `perfil-tracker` para verificar el estado actual en `postulaciones/tracker.md` y `perfil/perfil-maestro.md`.
2. Activa `buscador-ofertas` para buscar vacantes nuevas 100% remotas publicadas en las últimas 24–72 horas, descartar duplicados y guardar las mejores en `ofertas/YYYY-MM-DD/`.
3. Para cada oferta con **Match Score >= 80 pts (🔥 Prioridad Alta)**, activa automáticamente `adaptador-cv` para generar el CV adaptado en `cvs-generados/YYYY-MM-DD/` y ejecutar `.agents/skills/adaptador-cv/scripts/render_cv.py`.
4. Actualiza `postulaciones/tracker.md` y `postulaciones/mejoras-perfil.md`, y entrega a Felipe un resumen ejecutivo con links directos para postular en 1 clic.
