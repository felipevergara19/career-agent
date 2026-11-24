# Preferencias de Búsqueda y Rúbrica de Evaluación de Ofertas

> **Configuración utilizada por el agente `buscador-ofertas` para filtrar, puntuar y priorizar vacantes diariamente.**

---

## 1. Condiciones No Negociables y Geografías Objetivo

1. **Modalidad 100% Remota Global ("Work from Anywhere" — NO "Remote dentro de un solo país"):**
   - **Regla estricta de elegibilidad geográfica:** La oferta DEBE permitir que Felipe sea contratado residiendo actualmente en **Chile** y trabajar **100% remoto desde cualquier parte del mundo** (*"Work from Anywhere"*, *"Global Remote"*, *"Worldwide"*, o *"Remote LATAM / Chile Independent Contractor B2B / Deel / EOR"*).
   - **Descartar inmediatamente (`❌ Remote restringido al país`):** Ofertas que dicen *"Remote"* pero exigen **residencia fiscal fija y permiso de trabajo local dentro de EE.UU. (`Remote - US Only`), dentro de España (`Remote - Spain Only`) o dentro de la UE (`Remote - EU Only`)** sin aceptar contractors internacionales desde Chile/LatAm.
   - **Descartar inmediatamente (`❌ No es 100% remota`):** Cualquier oferta **híbrida o presencial** en cualquier país del mundo.
   - **Viajes como Plus:** Si es una empresa global (*Work from Anywhere* como Supabase, DoiT, Caylent, Teracloud, Wazuh) que ofrece *offsites* o viajes ocasionales a Europa (España/Bélgica), EE.UU., LatAm o Nueva Zelanda, suma puntos.
2. **Terreno Técnico Donde Felipe es Feliz (Foco Real de Búsqueda):**
   - **Regla Central:** **FinOps / Optimización de Costos en AWS TIENE que ser parte del rol.**
   - **El Trabajo Ideal (#1 — Máximo Puntaje 90–100 pts):** **Cloud FinOps & Automation Engineer / FinOps Analyst & AWS Operations** — roles donde **automatiza como ahora en AWS** (*Python, Boto3, Bash, Lambda, EventBridge, CloudWatch, SNS, incident.io, IA/LLMs*) **y a la vez hace FinOps** (*Savings Plans, Cost Explorer, CUR, caza de recursos zombie, VPC Endpoints, reducción de logs/instancias*). Toca infraestructura desde el ángulo de **optimización y automatización**, no administrando Kubernetes puro desde cero.
   - **Nota sobre `n8n`:** Aunque construyó un gran sistema en `n8n` en su etapa anterior, **ya no trabaja con `n8n` en el día a día y FinOps le gusta mucho más**. Por lo tanto, los roles que sean **100% `n8n` puro sin tocar FinOps ni AWS** deben bajarse a prioridad `media` (<79 pts).
   - **Foco Complementario — SecOps, IAM & SIEM (Wazuh) en AWS:** Roles de gobierno IAM multi-cuenta, seguridad AWS y automatización de alertas que incluyan eficiencia operativa/FinOps.
2. **Nivel de Experiencia / Seniority Real (Filtro Crítico):**
   - **Tu Seniority Actual:** **Junior Avanzado a Mid-Level / Semi-Senior (1 a 3 años de experiencia relevante)**: ~2 años en Colektia (Ciberseguridad/SecOps + Automatización con IA + **6 meses en DevOps/Cloud AWS**) + 2 años previos en soporte/seguridad (Trollbox).
   - **Priorizar siempre:** Roles **Junior, Mid-Level, Semi-Senior, Analyst o Specialist (1–3 años)** (ej. *FinOps Analyst / Cloud Cost Analyst, Junior/Mid Cloud o DevSecOps Engineer, SecOps / Cybersecurity Engineer, Wazuh Support/Cloud Ops Engineer, AI Automation / n8n Engineer*).
   - **Descartar inmediatamente (`❌ Exceso de Seniority`):** Roles con título **Lead, Staff, Principal, Architect** o que exijan **5+ o 6+ años excluyentes** como Senior DevOps/SRE o lenguajes que no usas (ej. Golang, Spark/Scala).
   - **Marcar como `⚠️ Stretch` (máx. 68–72 pts):** Roles que digan "Senior (4+ años)" pero cuyo stack técnico coincida >80% con lo que haces en Colektia.
3. **Tipo de Rol:** **Contribuidor Individual (IC)** técnico.
   - *Descartar inmediatamente:* Cargos puramente administrativos o de gestión de personas (Engineering Manager, Scrum Master, Project Manager).
4. **Idioma de la Oferta:** Inglés (preferido para mejores bandas salariales) o Español.

---

## 2. Roles Objetivo (Keywords de Búsqueda)

### Prioridad 1 — Nicho Principal (Máximo Match)
- `Cloud FinOps Engineer` / `FinOps Practitioner` / `FinOps Analyst (Technical / Engineering)`
- `Cloud Cost Optimization Engineer` / `Cloud Financial Management (CFM) Engineer`
- `DevSecOps Engineer` (con foco en AWS)
- `Cloud Governance & Security Engineer` / `AWS Security Engineer (IAM / SIEM)`

### Prioridad 2 — Roles Adyacentes Altamente Compatibles
- `AWS Cloud Engineer` / `Cloud Infrastructure Engineer (AWS)`
- `Cloud Operations (CloudOps) Engineer` / `Platform & Observability Engineer`
- `AI Automation & Cloud Engineer` / `FinOps for AI Engineer`

### Prioridad 3 — Ingreso Extra por Hora en USD (AI Evaluator / RLHF / Prompt & Code Trainer — Freelance / Part-Time)
> **Objetivo estratégico:** Generar ingresos extra en dólares ($15 – $75+ USD/hora, 100% asíncrono por horas) sin interferir con el trabajo principal, aprovechando la doble titulación de Felipe (**Ingeniero en Computación e Informática + Traductor Inglés–Español C1**) y su experiencia real evaluando salidas de LLMs (`GPT-4o`, `Gemini RAG`, `Neo4j GraphRAG`, `Python`, `AWS`, `SecOps`).
- **Nivel 1 (Entrada rápida / Colchón seguro — $15 a $35 USD/hora):**
  - `AI Evaluator` / `AI Rater` / `AI Trainer (Bilingual Spanish-English / LatAm)`
  - `Prompt Evaluator & Rubric Grader` / `RLHF Localization & Linguistic Specialist (EN/ES)`
  - *En qué consiste:* Comparar respuestas (*Model A vs. Model B*), evaluar cumplimiento de instrucciones (*instruction following*), veracidad (*factuality*), tono en español/inglés y redactar la justificación en inglés C1 siguiendo una rúbrica paso a paso.
- **Nivel 2 (Track Técnico / Coding / DevOps & SecOps — $35 a $75+ USD/hora):**
  - `AI Coding Evaluator (Python / Bash / SQL)` / `RLHF Software & DevOps Trainer`
  - `Cloud & Cybersecurity AI Domain Expert` / `Technical Prompt Engineer`
  - *En qué consiste:* Revisar scripts en Python/Bash, configuraciones AWS/Docker o respuestas de ciberseguridad generadas por IA, detectar errores y explicar la corrección.
- **Regla especial de evaluación para este ángulo (`ai-evaluator`):**
  - **NO descartar por no incluir FinOps o AWS:** En este rubro basta con que la vacante sea **100% remota desde Chile/LatAm**, pague en **USD por hora** y pida evaluación de prompts/modelos, bilingüismo **Español–Inglés (C1)**, **Python**, **DevOps/Cloud** o **Cybersecurity/SecOps**.
  - **Exclusiones estrictas de dominio (Descarte Automático):** Descartar inmediatamente roles de disciplinas académicas o científicas ajenas a informática: *Life Sciences, Physical Sciences, Mathematics & Statistics, Biology, Chemistry, Physics, Medicine/Clinical, Kaggle Grandmaster/Pure Data Science*. Felipe NO es científico de laboratorio ni matemático puro; solo se aceptan tracks de:
    1. *Linguistic / Bilingual Spanish-English / Instruction Following & Factuality*.
    2. *Software Engineering / Coding (Python, Bash, SQL, Git)*.
    3. *Cloud & Infrastructure (AWS, Linux, DevOps)*.
    4. *Cybersecurity & SecOps (IAM, SIEM, Prompt Injection / Jailbreak)*.

---

## 3. Metas de Compensación Económica

- **Compensación actual de referencia:** ~$1.260.000 CLP líquidos/mes (~$1,350 USD/mes) — *Subvalorado respecto al impacto técnico actual*.
- **Meta Fase 1 (Corto/Mediano Plazo - Chile / LatAm / US Entry Remote):**
  - **$2.500.000 – $3.200.000 CLP líquidos/mes** (o equivalente **$3,000 – $4,000 USD/mes** bruto contractor).
- **Meta Fase 2 (Mediano/Largo Plazo - US / EU Contractor B2B):**
  - **$5.000.000+ CLP líquidos/mes** (**$5,200 – $5,500+ USD/mes**).
- *Regla para el agente:* Si la oferta no publica sueldo, estimar según el mercado de la empresa (Chile Fintech vs. LatAm Partner vs. US Remote) y marcar como `Sueldo por confirmar`. Descartar ofertas que explícitamente ofrezcan menos de $2.000.000 CLP líquidos.

---

## 4. Segmentos de Empresas y Portales Objetivo

### Portales de Búsqueda Diaria
1. **Get on Board** (`getonbrd.com`): Categorías *SysAdmin / DevOps / QA*, *Cybersecurity*, *Data Science / Analytics* (filtro: Remote).
2. **LinkedIn Jobs**: Búsquedas filtradas por *Remote* en Chile, Latinoamérica y Estados Unidos (Timezones EST / CST / CLT).
3. **Indeed / Glassdoor / Laborum / Bumeran / Computrabajo**: Filtrado por palabras clave `FinOps`, `DevSecOps`, `AWS Cloud Engineer` + `Remoto`.
4. **Portales Remotos Internacionales**:
   - Wellfound (`wellfound.com`)
   - We Work Remotely (`weworkremotely.com`)
   - RemoteOK (`remoteok.com`)
   - HiringCafe / Remotive / Working Nomads
5. **Páginas de Careers de Empresas Target (AWS Premier Consulting Partners & Fintechs)**:
   - **AWS Partners en LatAm/US:** Caylent, Rackspace Technology, Morris & Opazo, Escala 24x7, DNX Solutions, CloudHesive, Teracloud, Nub8.
   - **Fintechs & Tech con cultura remota:** Fintoc, Buk, Xepelin, Global66, Mercado Libre, Pomelo, Deel, GitLab.
6. **Plataformas de AI Evaluation / RLHF (Ingreso Extra por Hora en USD)**:
   - **DataAnnotation.tech** (`dataannotation.tech` — *Starter Assessment* bilingüe EN/ES y *Coding Assessment* en Python; $20–$75/h).
   - **Mercor** (`work.mercor.com/explore` — *Language & Audio Expert*, *DevOps / Platform Engineer Talent Network*, *Software Engineering Expert*; $35–$120/h).
   - **micro1** (`micro1.ai/jobs` — *AI Trainer & Evaluator* bilingüe y técnico con entrevista inicial automatizada con su IA "Zara"; $20–$60+/h).
   - **Turing** (`turing.com/jobs` y Greenhouse `turing` — *LLM Trainer / RLHF Evaluator / Python & Cloud Domain Expert*; $20–$50+/h).
   - **Outlier.ai** (`app.outlier.ai` — *Spanish LatAm AI Trainer* y *Coding Expert*; $15–$40/h).
   - **Alignerr** (`alignerr.com` — respaldado por Labelbox; *Spanish Writer/Evaluator* y *Coding/Cloud Expert*; $20–$75/h).
   - **Mindrift / Toloka AI** (`mindrift.ai/apply` y Greenhouse `toloka` — *AI Tutor / Prompt Editor* y proyectos técnicos LatAm; $15–$45/h).
   - **Invisible Technologies** (`invisible.co` — tracks de *AI Trainer* y *RLHF Evaluator*).

---

## 5. Rúbrica de Puntuación de Ofertas (Match Score 0–100)

Cada oferta encontrada por el agente `buscador-ofertas` debe evaluarse con esta fórmula:

| Criterio | Peso Máx. | Cómo evaluar |
| :--- | :---: | :--- |
| **1. Alineación Técnica Core (FinOps / AWS / DevSecOps)** | **35 pts** | 35 pts si pide FinOps/AWS Cost Optimization o DevSecOps en AWS (IAM, GuardDuty, CloudWatch, SIEM/Wazuh). 20-25 pts si es DevOps general en AWS. <15 pts si es en otra nube (Azure/GCP puro) sin AWS. |
| **2. Modalidad 100% Remota y Huso Horario** | **20 pts** | 20 pts si es 100% remoto compatible con Chile (CLT/EST/CST). 0 pts (descarte) si exige presencialidad. |
| **3. Valoración de Inglés C1 y Comunicación** | **15 pts** | 15 pts si el rol es en inglés o requiere trato con clientes/proveedores en inglés (donde Felipe tiene ventaja competitiva). |
| **4. Banda Salarial / Tipo de Empresa** | **15 pts** | 15 pts si supera $2.5M CLP o es contrato en USD ($3,000+ USD) o empresa tier-1/AWS Partner. |
| **5. Calce de Seniority (1–3 años) y Factibilidad de Entrevista** | **15 pts** | **15 pts** si pide 1–3 años (Junior/Mid/Semi-Senior/Analyst) y >=80% del stack está en 🟢. **5 pts** si pide 3–4 años con Terraform intermedio. **Restar -25 pts (o descartar)** si exige 5+ años en DevOps/SRE o rol Lead/Senior duro. |

### Clasificación según Puntaje
- **🔥 80 – 100 pts (Prioridad Alta):** Generar CV adaptado inmediatamente y preparar postulación.
- **✅ 65 – 79 pts (Prioridad Media):** Guardar en `ofertas/` y consultar a Felipe si desea adaptar CV.
- **⚠️ < 65 pts (Descartar):** No guardar salvo que aporte información valiosa de mercado para `perfil-tracker`.
