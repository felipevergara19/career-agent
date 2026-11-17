---
tipo: entrevista
oferta: 2026-11-16--aloware-automation-n8n-ai-engineer
etapa: hr
idioma: en
generado: '2026-11-17'
---

# Preparación — Aloware · Automation & Data Operations Engineer (n8n + AI + Python)

> **Etapa:** HR / screening (30 min aprox., recruiter). Respuestas modelo en **inglés**; notas de coaching en español.
> **CV que tiene el reclutador:** `cvs-generados/2026-11-16/cv-felipe-vergara-ai-automation-n8n-python.md`. Todo lo de abajo es coherente con ese CV y con `perfil/perfil-maestro.md`.
> **Ojo, estado actual:** la ficha está en `cv_generado` (sin `fecha_postulacion`). Si ya postulaste o te agendaron esta llamada, pide a `perfil-tracker` que registre `postulado` y luego `entrevista_hr`.

**Contexto de la empresa (fuente pública, verificar antes de la llamada):** Aloware es una plataforma de *AI contact center* (llamadas, SMS, ruteo, power dialer, reportería) para equipos de ventas y soporte, que corre **dentro del CRM** (HubSpot, Salesforce, Pipedrive, Zoho, GoHighLevel). Su línea de IA se llama **AloAi** (Voice Agents, AI Conversation Insight con transcripción y análisis de sentimiento) y ofrece *workflow automations* que disparan llamadas o textos desde eventos del CRM.

---

## 1. Pitch de 60 segundos ("Tell me about yourself")

> "I'm Felipe, a bilingual automation and cloud engineer based in Santiago, Chile, working 100% remote. For the last two years at Colektia I've been building production automations with **n8n, Python and LLMs**, plus the AWS side that keeps them secure and cost-efficient.
>
> The project I'm proudest of is very close to what Aloware does: I built an **AI QA pipeline that ingests call transcripts, evaluates them with GPT-4o, and writes structured JSON results into Airtable** to feed BI dashboards. So the team gets quality insights on calls without someone listening to them by hand. I also built the integration layer for our incident lifecycle: **CloudWatch and GuardDuty events flow through EventBridge and SNS into incident.io, Slack and Airtable using webhooks and REST APIs**, and other engineering teams adopted it.
>
> I'm looking at Aloware because you're applying AI to conversations and calls inside the CRM, which is exactly the type of problem I enjoy: messy voice and text data turned into automated, reliable workflows. And I'm fully comfortable working in English with US time zones."

*Coaching:* 60–75 segundos máximo. No abras con certificaciones ni con FinOps. Cierra con "why Aloware" y calla. Si preguntan años: "about two years in this hybrid automation/cloud role, plus two years earlier in security operations support" (consistente con preferencias: Mid-Level / Semi-Senior).

---

## 2. Por qué esta empresa / este rol

1. **Mismo tipo de dato con el que ya trabajo:** llamadas y transcripciones. Mi pipeline de QA con GPT-4o es una versión interna de lo que AloAi / Conversation Insight entrega como producto.
2. **El rol es exactamente mi stack diario:** n8n + Python + LLMs + APIs/webhooks. No es un rol de DevOps puro ni de data science; es integración y automatización con IA, que es donde tengo resultados en producción.
3. **Integraciones con CRM y eventos:** Aloware vive dentro de HubSpot/Salesforce y dispara automatizaciones desde eventos. Yo ya diseñé flujos *event-driven* (EventBridge → SNS → incident.io → Slack/Airtable), así que el patrón mental es el mismo.

> Model answer: "Three reasons. First, the data: I already work with call transcripts and AI evaluation, so your AloAi and conversation insight products feel familiar. Second, the stack: n8n, Python and LLM APIs are what I use every day in production. Third, the integration model: your product lives inside the CRM and reacts to events, and event-driven integrations with webhooks are what I've been building at Colektia."

---

## 3. Historias STAR (5), mapeadas a keywords de la oferta

### n8n · Python · AI/LLMs — AI QA pipeline for call transcripts ⭐
- **S/T:** Quality review of calls was manual and didn't scale; the business needed consistent evaluations and visibility in BI.
- **A:** Designed an n8n workflow with Python steps that ingests call transcripts, sends them to **GPT-4o** with a defined rubric, forces **structured JSON output**, and writes the results into **Airtable**, which feeds BI dashboards.
- **R:** Automated QA evaluations flowing into Airtable/BI without manual listening. *(No hay métrica numérica en el Impact Log: no inventes % ni volumen de llamadas. Si preguntan, describe el antes/después cualitativo.)*
- **Pregunta que responde:** "Tell me about an AI automation you built end to end." / "What's your experience with n8n?"

### Webhooks · REST APIs — Incident lifecycle integration adopted by other teams ⭐
- **S/T:** Alerts and security findings lived in different tools; on-call routing and postmortem data were manual.
- **A:** Built the flow **CloudWatch Alarms + GuardDuty → EventBridge → SNS → incident.io**, with automatic open/close and on-call routing in **Slack**, plus a **webhook/REST sync from incident.io to Airtable** for postmortem reporting.
- **R:** End-to-end automated incident management that **was adopted by other engineering teams**.
- **Pregunta que responde:** "Tell me about an integration between multiple systems." / "Tell me about something you built that others adopted."

### AI/LLMs — Slack RAG assistant with Gemini (hallucination control)
- **S/T:** Engineers kept asking the same questions; a generic chatbot would hallucinate.
- **A:** Built an internal **Slack RAG assistant with Google Gemini**, restricting retrieval to verified internal documentation.
- **R:** Faster internal support with answers scoped to approved docs. *(Sin métrica: no la inventes.)*
- **Pregunta que responde:** "How do you make LLM outputs reliable?"

### Data Operations — Querying AWS billing data with DuckDB + cost cuts
- **S/T:** Cost analysis over large AWS Cost and Usage Report files in S3 was expensive or slow with cloud query tools.
- **A:** Built a Python + **DuckDB (`httpfs`)** workflow with strict partition pruning to query CUR data locally at **$0 cloud compute**; used this kind of analysis plus usage metrics to drive optimizations.
- **R:** **~50% reduction in ElastiCache costs** (right-sizing based on real CPU/memory usage) and **~$700 USD/month saved in EKS**.
- **Pregunta que responde:** "Tell me about working with large datasets." / "Give an example of measurable impact."
- *Coaching:* el CV junta DuckDB con estos ahorros en un solo bullet. Si profundizan, sé preciso: el 50% de ElastiCache vino del **right-sizing por uso real de CPU/memoria**, y el ahorro de EKS de correlacionar Cost Explorer, Container Insights y CloudTrail. No digas que DuckDB "generó" el ahorro.

### Ownership / security — Crypto-mining malware on a Wazuh host
- **S/T:** Detected crypto-mining malware (*devil-miner*) persisted in `ossec.conf` on Docker infrastructure in Linode.
- **A:** Investigated, eradicated it, then upgraded and hardened the Wazuh stack (certs, UFW, FIM, log retention).
- **R:** Threat removed; disk usage from ~111 GB down to ~30%.
- **Pregunta que responde:** "Tell me about a time you handled a problem under pressure." *(Úsala solo si piden una historia de crisis; no es el ángulo principal del rol.)*

---

## 4. Preguntas probables (HR + pre-técnicas) con respuesta guía

| Pregunta | Puntos clave de la respuesta | Evidencia (logro real) |
| :--- | :--- | :--- |
| How many years of experience do you have with n8n / automation? | ~2 años en Colektia en un rol híbrido automatización/IA + cloud. No inflar. | Pipeline QA GPT-4o; integración incident.io |
| Walk me through how your QA pipeline works. | Trigger → ingesta de transcripción → prompt con rúbrica → salida JSON estructurada → validación → Airtable → BI. Mencionar manejo de errores y reintentos en n8n en términos generales. | Pipeline QA |
| How do you deal with LLM hallucinations or bad outputs? | Salidas estructuradas (JSON), contexto acotado (RAG con docs verificados), validación antes de escribir en destino. | QA pipeline + RAG Slack |
| Have you worked with CRMs like HubSpot or Salesforce? | **Honesto:** no en producción. Lo más cercano: integraciones REST/webhooks con incident.io, Slack y Airtable; el patrón es el mismo (eventos, auth por API key/OAuth, rate limits). | Integración incident.io ↔ Airtable |
| Have you worked with telephony/contact center data? | Sí con **transcripciones de llamadas** (QA) y aprovisioné con Terraform un servidor de telefonía **SIP (Kamailio/VoIP)** y su monitoreo. No digas que operaste una plataforma de contact center completa. | Terraform Kamailio; QA de llamadas |
| How do you keep API keys and credentials safe in automations? | AWS Secrets Manager, KMS, IAM de mínimo privilegio, entornos Docker aislados. | CV bullet de seguridad |
| What does "data operations" mean to you? | Mover, limpiar y estructurar datos entre sistemas de forma confiable y auditable; ejemplo: JSON estructurado a Airtable/BI y CUR con DuckDB. | QA pipeline; DuckDB |
| How do you control AI costs? | Elegir el modelo adecuado por tarea, acotar contexto/tokens, medir costo. **Honesto:** es un principio que aplico; no tengo una métrica de ahorro en tokens. Mi evidencia medible de costos es en AWS. | ElastiCache ~50%, EKS ~$700/mes |
| Why are you leaving Colektia? | Positivo: busco un producto de IA y automatización como core del negocio, en empresa US, con más escala. No hablar mal del empleador. | — |
| Are you comfortable with EST/PST hours? | Sí; Chile está alineado con EST (1–2 h de diferencia según la época) y puedo cubrir mañanas PST. | — |
| Tell me about a time you worked with non-technical stakeholders. | Coordinación y negociación directa con proveedores en inglés; los dashboards de QA los consumen áreas de negocio. | Savings Plan / proveedores |
| What's your English level? | C1, título de Traductor-Intérprete (EATRI), negociación con proveedores en vivo. La llamada misma es la prueba. | Perfil |

---

## 5. Defensa de brechas

> La ficha tiene `brechas: []`, pero en HR estas son las que realmente pueden aparecer.

| Brecha | Respuesta honesta | Plan de cierre |
| :--- | :--- | :--- |
| **CRM (HubSpot / Salesforce) sin experiencia en producción** ⚠️ la más riesgosa | "I haven't integrated HubSpot or Salesforce in production yet. I have integrated incident.io, Slack and Airtable through REST APIs and webhooks, which is the same pattern: events, auth, pagination, rate limits. I'd expect to be productive quickly." | Antes de la técnica: lab con cuenta gratuita de HubSpot + n8n (webhook de contacto → enriquecimiento con LLM → nota en CRM). |
| **Seniority / años** ⚠️ | "About two years in this automation and cloud role, plus prior experience in security operations. I've owned systems end to end in production, and other teams adopted one of them." No te presentes como Senior. | — |
| **Título del CV vs LinkedIn** (CV dice *AI Automation, DevSecOps & Cloud Engineer*; el perfil es *DevSecOps & Cloud FinOps Engineer*) | "My role at Colektia is hybrid: automation and AI, security, and cloud cost. For this application I highlighted the automation side." Revisa que LinkedIn no contradiga fechas. | Alinear el headline de LinkedIn si es necesario. |
| **Plataforma de contact center a escala** (Twilio, WhatsApp Business, dialers, colas) | No aparecen en el perfil maestro: **no los menciones como experiencia**. "My telephony experience is call-transcript analytics and provisioning a SIP server with Terraform, not running a full contact center platform." | Leer la documentación pública de Aloware (AloAi, workflows, integraciones). |
| **Data engineering formal** (warehouses, dbt, orquestadores) | "My data work is practical: Python, DuckDB over S3, structured outputs into Airtable and BI. I haven't owned a data warehouse." | Solo si el rol lo pide en la etapa técnica. |
| **Título universitario recién terminado** (UNAB, 2023–2026) | Hecho, no brecha: "I completed my Computer Engineering degree while working full time." | — |

---

## 6. Preguntas para el entrevistador (5)

1. "What would the first 90 days look like? Which workflows or data processes would I own first?"
2. "Is this role focused on internal operations automation (sales, support, billing data) or on automations that are part of the customer-facing product, like AloAi?"
3. "Is n8n self-hosted or cloud? And which LLM providers do you use today?"
4. "Who would I work with day to day, and how is the team distributed across time zones?"
5. "What are the next steps in the process, and is there a technical exercise?"

---

## 7. Logística y compensación

- **Rangos de referencia:** ficha frontmatter **$3,000–4,500 USD/mes**; el cuerpo de la ficha estima $3,500–5,000 (inconsistencia del buscador, ambos son estimados). Meta Fase 1 de `preferencias.md`: **$3,000–4,000 USD/mes**.
- **Estrategia:** que ellos den el número primero. Si insisten, anclar en la parte alta: **$4,000–4,500 USD/month**. Piso mental: **$3,500**. No mencionar sueldo actual.

> "I'd prefer to understand the full scope and the budget for the role first. Could you share the range you have in mind?"
>
> If they insist: "Based on the scope and the market for remote US roles, I'm targeting **$4,000 to $4,500 USD per month**, but I'm flexible depending on the overall package and the contract structure."

- **Contrato:** probablemente contractor desde Chile. Preguntar: pago en USD, plataforma (Deel u otra), días libres pagados, equipo.
- **Huso horario:** disponible para EST completo y mañanas PST.
- **Disponibilidad de inicio:** decide antes de la llamada cuánto preaviso das en Colektia (estándar: 2–4 semanas). Si no lo tienes claro: "I can start within about two to four weeks."

---

## 8. Checklist del día

- [ ] Revisar aloware.com/products (AloAi, Conversation Insight, workflows) 15 min antes.
- [ ] Tener abierto el CV enviado; no contradecir título, fechas ni métricas.
- [ ] Ensayar el pitch en voz alta 2 veces (cronometrar < 75 s).
- [ ] Practicar en voz alta las 2 historias ⭐ (QA pipeline e incident.io).
- [ ] Tener lista la respuesta de CRM (brecha principal) y la de salario.
- [ ] Verificar la zona horaria de la invitación (EST/PST vs CLT).
- [ ] Probar micrófono, cámara, conexión y fondo; agua a mano.
- [ ] Tener papel para anotar nombres, próximos pasos y preguntas reales (para el debrief).
- [ ] Después: contarle a Career Agent cómo fue para agregar el `## Debrief`.
