---
tipo: cv
angulo: secops-siem
idioma: en
base: false
generado: '2026-11-21'
---

# FELIPE VERGARA PEÑALOZA
**SecOps, SIEM & Cloud Security — Cloud FinOps & DevSecOps Engineer (FOCP Certified) | AWS Cost Optimization, IAM, Security & AI Automation (n8n, Python, LLMs) | Bilingual EN/ES (C1)**
Santiago, Chile (Modalidad 100% Remota, disponibilidad para movilidad geográfica internacional y trabajo en husos horarios CLT / EST / CST / UTC-5 a UTC-3) | CLT | 100% Remote | Español (Nativo) · Inglés (C1 Certificado y fluido en entorno real)
[felipe.vergara19@gmail.com](mailto:felipe.vergara19@gmail.com) | +56 9 5254 8117 | [linkedin.com/in/felipevergarap](https://www.linkedin.com/in/felipevergarap) | [github.com/felipevergara19](https://github.com/felipevergara19)

---

## PROFESSIONAL SUMMARY
Administra y audita el gasto de una organización AWS de

## CORE SKILLS
- **Core & Production Skills:** GuardDuty, IAM, IAM Identity Center, CloudWatch, Terraform, Python, AWS, FinOps, Savings Plans, VPC Endpoints, AWS Organizations, ECS Fargate, CloudTrail, EventBridge, SNS, KMS, Secrets Manager, ElastiCache, RDS, S3, SES, Athena, EKS, Ansible

## PROFESSIONAL EXPERIENCE

### **Colektia** — *DevSecOps & Cloud FinOps Engineer*
*100% Remoto | Mayo 2026 – Presente; oficializado Julio 2026*
- Reducción de ~40% en Costos de Logs (CloudWatch / FluentBit / Lambda): Auditó la ingesta de CloudWatch Logs (2,154 GB/mes), eliminó pods en *CrashLoopBackOff* (`heplify-server` en `dev`), filtró ruido de ingesta y aplicó políticas de retención de 30 días, reduciendo el volumen y gasto de logs en **~40%**.
- Monitoreo Automatizado de Troncales SIP (`Terraform + Ansible + CloudWatch + incident.io`, Jul 2026): - Diseñó e implementó un sistema escalable en 5 piezas (actualmente monitoreando **1 troncal crítica en producción**, listo para escalar a más troncales según necesidad):
- Pipeline Escalable de Alertas de Seguridad (`GuardDuty → EventBridge → SNS → incident.io`, Nov 2026): - Enrutó hallazgos de **Amazon GuardDuty** vía **EventBridge** y **SNS** (con *access policy* y llave **KMS**) hacia **incident.io**, con una arquitectura por fuente etiquetada para el equipo de Seguridad.
- Ejecución de Plan de Reducción de Costos e Higiene Cloud (~$24,000+ USD/año proyectados): - **Caza de Procesos Zombie en ECS Fargate y Creación de VPC Endpoints:** Investigó una escalada de costos de **+145.8%** en la cuenta secundaria (ECS +627% y NAT Gateway +107% procesando ~22 TB/mes con picos de 1.07 TB/día). Rastreó vía Cost Explorer, CloudWatch y CloudTrail **31 tasks Fargate (4 vCPU / 30 GB) en loop infinito** por falta de timeout y descargas de imágenes ECR (~785 MB) pasando por NAT Gateway; **mató los procesos perdidos/zombie y creó los VPC Endpoints en producción (`ECR API`, `ECR DKR`, `S3 Gateway`, `Secrets Manager` y `CloudWatch Logs`)**.
- Gobernanza de 4 Cuentas AWS y ~75 Usuarios: Administra a diario **AWS Organizations**, **IAM Identity Center** y **AWS IAM** para ~75 usuarios (gestión manual por consola y AWS CLI / scripts Boto3).
- Diseño de Políticas IAM de Mínimo Privilegio a Medida por Equipo: - *DynamoDB (Big Data):* Lectura y escritura acotada a una sola tabla de producción, prohibiendo `Scan` y `DeleteItem` y recomendando *Point-in-Time Recovery (PITR)*.
- Renovación y Optimización de AWS Savings Plans ($2,500 USD/mes de ahorro continuo — 100% liderado por Felipe): - Lideró de punta a punta el análisis y contratación de los nuevos *Compute Savings Plans* tras el vencimiento de los compromisos anteriores, logrando un plan más eficiente que **ahorra ~$2,500 USD mensuales** (superando los ~$2,000 USD/mes que ahorraban antes, con 99.3% de utilización).
- Right-Sizing de Amazon ElastiCache (−50%): Confirmó mediante métricas que el clúster Redis principal (`cache.r6g.xlarge`) usaba máximo 33% de su RAM (8.7 GB de 26 GB, `Evictions = 0`) y **redujo la instancia a la mitad (`r6g.large`)** sin degradar rendimiento.
- Limpieza de EBS y Recursos Huérfanos: Eliminó volúmenes **EBS huérfanos** (con snapshot previo) y auditó Elastic IPs inactivas, NAT Gateways ociosos y 137 secretos en Secrets Manager.
- Diagnóstico Arquitectónico de Costos (Athena / S3 Data Lake / Bedrock): Diagnosticó mediante Cost Explorer y CloudTrail que el gasto de S3 en el Data Lake provenía de millones de `GET` requests de queries de **Amazon Athena** sobre tablas sin particionar (entregando las recomendaciones de particionamiento y límites `BytesScannedCutoffPerQuery` al equipo de datos), y evaluó oportunidades de ahorro en **Amazon Bedrock** (Llama 3.3 70B vs. 8B).

### **Proyectos Open-Source Destacados (GitHub Público)** — *Proyectos Open-Source Destacados (GitHub Público)*
*Nov 2026*
- Ingesta Concurrente Multi-Fuente & Command Center Web: Desarrolló conectores concurrentes en Python para **12 fuentes reales** (Greenhouse, Ashby, Lever, Teamtailor, Breezy, SmartRecruiters, Get on Board, We Work Remotely, Jobicy, RemoteOK, Remotive y Himalayas) con motor de estado atómico con locks (`fcntl`), interfaz Kanban **Drag & Drop** (estilo Linear/Vercel), analizador de URLs en vivo y auditoría de privacidad/secretos.
- Career Agent System — Plataforma Multi-Agente, GraphRAG y FinOps for AI: *(Nov 2026 | `https://github.com/felipevergara19/career-agent`)*
- Arquitectura Docker Desacoplada: Diseñó y publicó un stack contenerizado en **Docker Compose** con **PostgreSQL 16** (persistencia relacional/JSONB), **Neo4j 5 Community** (grafo de conocimiento + navegador visual) y **FastAPI + Chromium headless** (renderizado automático de CVs ATS a PDF), ejecutando con usuario non-root (`UID/GID`), volúmenes persistentes y bind mounts locales portables a CI/CD.
- GraphRAG y FinOps para IA (Ahorro de Tokens): Implementó un evaluador multi-proveedor (**OpenRouter, Gemini, Anthropic, OpenAI, Ollama y CLI locales**) con **matriz de enrutamiento por rol** (modelos gratuitos/económicos para tareas mecánicas y modelos avanzados solo para razonamiento profundo) + consultas **Cypher en Neo4j** que inyectan solo los logros relevantes antes de cada evaluación, logrando flujos deterministas a **0 tokens** en captura y ensamblado.

### **Trollbox Agency** — *Support & Security Escalation Specialist (Crypto Exchange)*
*100% Remoto | 2021 – 2023*

### **Freelance** — *Technical Translator & Localization Specialist*
*100% Remoto | 2019 – 2023*

### **Prosud S.A.** — *IT Support & Junior Developer*
*Santiago, Chile | 2013 – 2014*

## EDUCATION & CERTIFICATIONS
- **Ingeniería en Computación e Informática** — Universidad Andrés Bello (UNAB)
- **Traducción e Interpretación Inglés–Español** — Instituto Profesional EATRI (2015 – 2019)
- **Analista Programador** — INACAP (2010 – 2014)
- **Certifications:** **FinOps Certified Practitioner (FOCP)** *(FinOps Foundation / Linux Foundation, Certificado obtenido — Noviembre 2026)*, **Google Cybersecurity Certificate** *(Google)*, **Google Data Analytics Certificate** *(Google)*, **IBM AI Developer Certificate** *(IBM)*
- **Languages:** Español (Nativo), Inglés (C1 Certificado y fluido en entorno real)
