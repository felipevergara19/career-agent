# Perfil Maestro — Felipe Vergara Peñaloza

> **Fuente de verdad única para los agentes `buscador-ofertas`, `adaptador-cv` y `perfil-tracker`.**
> Sincronizado con NotebookLM + CVs de Google Drive (`CV Felipe_Vergara EN` y `CV Felipe_Vergara ES`).

---

## 1. Datos de Identificación y Contacto

- **Nombre completo:** Felipe Vergara Peñaloza
- **Ubicación base:** Santiago, Chile (Modalidad 100% Remota, disponibilidad para movilidad geográfica internacional y trabajo en husos horarios CLT / EST / CST / UTC-5 a UTC-3)
- **Email:** `felipe.vergara19@gmail.com`
- **Teléfono:** `+56 9 5254 8117`
- **LinkedIn:** `https://www.linkedin.com/in/felipevergarap`
- **GitHub:** `https://github.com/felipevergara19`
- **Idiomas:**
  - **Español:** Nativo
  - **Inglés:** **C1 Certificado y fluido en entorno real** (Título profesional de Traductor-Intérprete en EATRI + negociación directa de contratos con proveedores en vivo, entrevistas técnicas y documentación de arquitectura)

---

## 2. Posicionamiento Estratégico y Titulares (Headlines)

- **Titular Principal (EN):**
  `Cloud FinOps & DevSecOps Engineer | AWS Cost Optimization, IAM & Automation (Python / AI) | Bilingual EN/ES`
- **Titular Alternativo FinOps (EN):**
  `Cloud FinOps Engineer | AWS CUR, DuckDB, Cost Optimization & FinOps for AI | DevSecOps Background`
- **Titular Alternativo DevSecOps / Cloud Security (EN):**
  `DevSecOps & Cloud Security Engineer | AWS IAM, GuardDuty, Event-Driven Incident Response & SIEM (Wazuh)`
- **Objetivo de Carrera:**
  Consolidar transición hacia **Senior / Staff / Lead Cloud FinOps & DevSecOps Engineer (IC)** combinando ingeniería de datos de costos (AWS CUR + DuckDB), seguridad de identidades y perímetro (IAM / SIEM), e ingeniería de automatización agéntica con IA.

---

## 3. Experiencia Profesional e Impact Log Completo

### **Colektia** — *DevSecOps & Cloud FinOps Engineer*
- **Periodo:** 2024 – Presente | Santiago, Chile (100% Remoto, Rol IC)
- **Stack Tecnológico:** AWS (IAM, Cost Explorer, CUR, CloudTrail, S3, EKS, ECS/Fargate, ElastiCache, Lambda, CloudWatch, Container Insights, GuardDuty, EventBridge, SNS, Secrets Manager, ECR, SES, RDS, DynamoDB, VPC, WorkSpaces, Athena, Glue), DuckDB, Python (Boto3), Bash, Terraform, Docker, Wazuh 4.14.10 (SIEM), OpenSearch, Bitdefender (EDR/XDR), Action1 (MDM/RMM), Fleet, Prometheus, Grafana, FluentBit, Trivy, Linode, Cloudflare, incident.io, Airtable, Slack, GitHub Actions, n8n, LLMs (GPT-4o, Gemini, Claude, RAG).

#### A. FinOps & Cloud Cost Optimization (Impacto Cuantificable)
- **Reducción del ~50% en costos de Amazon ElastiCache:** Ejecutó análisis profundo de uso real de CPU/memoria y *right-sizing* de nodos con cero impacto en rendimiento.
- **Ahorro de ~$700 USD/mes (~$8,400 USD/año) en Amazon EKS:** Diagnosticó *cost drivers* correlacionando **Cost Explorer, CloudWatch/Container Insights y CloudTrail**, identificando tareas/pods y *node pools* sobredimensionados y ajustando parámetros de autoescalado.
- **Reducción de costos de transferencia de red (NAT Gateway):** Diseñó e implementó **VPC Endpoints** tras análisis previo de tráfico y costos para eliminar cargos innecesarios de procesamiento NAT.
- **Analítica local de AWS CUR a $0 USD de cómputo en nube:** Diseñó consultas de auditoría sobre archivos del *Cost and Usage Report (CUR)* en S3 utilizando **DuckDB local (`httpfs`)** con particionado estricto y Python.
- **Optimización de AWS Lambda y CloudWatch Logs:** Redujo el volumen de logging en las funciones Lambda más costosas, disminuyendo directamente los gigabytes procesados y almacenados.
- **Gobernanza financiera y negociación con proveedores:** Contribuyó al análisis y decisión de un **AWS Savings Plan a 3 años**, evaluó modelos de TCO (Self-Hosted vs. SaaS) y coordinó directamente con proveedores en inglés.

#### B. Observabilidad, Confiabilidad & Respuesta a Incidentes (Event-Driven)
- **Arquitectura transversal de gestión automática de incidentes:** Construyó un flujo *end-to-end* de monitoreo y respuesta (*CloudWatch Alarms* y hallazgos de *Amazon GuardDuty* → *EventBridge* → *Amazon SNS* → **incident.io** con apertura/cierre automático de incidentes y ruteo *on-call* en Slack) que fue adoptado transversalmente por otros equipos de ingeniería.
- **Automatización de Postmortems y Métricas de Incidentes:** Automatizó la sincronización de incidentes desde **incident.io hacia Airtable** vía Webhooks y APIs REST para reportería y análisis postmortem.
- **Stack de Observabilidad Cloud y Contenedores:** Analizó observabilidad y costos en EKS mediante CloudWatch Container Insights e implementó stacks de monitoreo con **Prometheus, Grafana, FluentBit y Trivy**.

#### C. Cloud Security, IAM & Hardening de SIEM / Endpoints
- **Gobernanza AWS IAM bajo mínimo privilegio:** Administró accesos programáticamente vía AWS CLI y Boto3 (Python), creando roles y afinando políticas basadas en perfiles/recursos delimitadas por ARN/prefijo, políticas de bucket vs. identidad, KMS y credenciales temporales STS.
- **Administración de Stack Corporativo SecOps:** Gestionó y afinó **Wazuh 4.14.10 (SIEM)**, **Bitdefender (EDR/XDR)**, **Action1 (MDM/RMM)**, **Fleet** y el aprovisionamiento seguro de **AWS WorkSpaces**.
- **Respuesta a incidente crítico y erradicación de malware:** Detectó y erradicó malware de criptominería (*devil-miner*) persistido en `ossec.conf` dentro de infraestructura Docker en Linode.
- **Modernización de Wazuh 4.14.10 y recuperación de disco (~111 GB a ~30%):** Ejecutó el upgrade integral de Manager, Indexer, Dashboard y agentes, corrigió certificados SSL, aplicó políticas ISM en OpenSearch (30 días *hot* / 365 días cerrados), implementó pre-filtrado en `rsyslog` y `logrotate`, firewall UFW, monitoreo FIM en tiempo real y reglas custom (`100100–100350`).

#### D. Infraestructura como Código (IaC), IA & Automatización
- **Infraestructura como Código (Terraform):** Aprovisionó servidor de telefonía SIP (Kamailio/VoIP) y su monitoreo mediante **Terraform**, además de seguridad de correo (DKIM 2048-bit en AWS SES, SPF/DMARC en Mailgun y DNS en Cloudflare).
- **Sistemas de QA y Asistentes RAG con IA Generativa:** Construyó un sistema automatizado de QA con **n8n, Python y GPT-4o** para analizar transcripciones de llamadas hacia Airtable/BI, y desarrolló un **chatbot RAG interno en Slack con Gemini** acotado a documentación interna para prevenir alucinaciones.
- **Gobernanza Agéntica Local (`agent-skills`):** Empaquetó procedimientos operativos de FinOps, SecOps y DevOps en skills ejecutables (`finops-cur-anomaly-detector`, `wazuh-hardening-and-audit`, `wazuh-noise-and-retention-tuner`, `secops-k8s-pr-auditor`, `devops-incident-triage`).

---

### **Experiencia Previa (Con fechas e instituciones reales)**

- **Support & Security Escalation Specialist (Crypto Exchange)** — *Trollbox Agency | 2021 – 2023 | 100% Remoto*
  - Soporte bilingüe (EN/ES) en exchange de criptomonedas, gestionando escalamientos de fraude, reporte de vulnerabilidades y seguridad de cuentas (2FA/MFA y compliance).
- **Technical Translator & Localization Specialist** — *Freelance | 2019 – 2023 | 100% Remoto*
  - Traducción y localización técnica bilingüe (EN ↔ ES) para productos digitales y documentación de equipos de ingeniería remotos.
- **IT Support & Junior Developer** — *Prosud S.A. | 2013 – 2014 | Santiago, Chile*
  - Desarrollo de herramientas internas en PHP y SQL Server y soporte TI.

---

## 4. Educación

- **Ingeniería en Computación e Informática (B.S. in Computer & Information Engineering)** — *Universidad Andrés Bello (UNAB)* (2023 – Mayo 2026)
- **Traducción e Interpretación Inglés–Español (B.A. in Translation & Interpreting)** — *Instituto Profesional EATRI* (2015 – 2019)
- **Analista Programador (Programming Analyst Diploma)** — *INACAP* (2010 – 2014)

---

## 5. Certificaciones

### Certificaciones Obtenidas
- **Google Cybersecurity Certificate** — Google
- **Google Data Analytics Certificate** — Google
- **IBM AI Developer Certificate** — IBM

### Certificaciones Cloud & FinOps en Curso (Prioridad Estratégica)
- **FinOps Certified Practitioner (FOCP)** — *FinOps Foundation / Linux Foundation* (Curso completado; simulacros oficiales aprobados al 80% y 100%; examen agendado Dic 2026).
- **AWS Certified Solutions Architect – Associate (SAA-C03)** — *Amazon Web Services* (En preparación avanzada >50%, proyectado Ene–Feb 2027).
