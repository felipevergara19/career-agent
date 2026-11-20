# Perfil Maestro — Felipe Vergara Peñaloza

> **Fuente de verdad única para los agentes `buscador-ofertas`, `adaptador-cv`, `preparador-entrevistas` y `perfil-tracker`.**
> **Regla de Veracidad Estricta:** Este documento contiene **únicamente** lo que Felipe ha ejecutado o está ejecutando realmente en producción, validado directamente con él y con sus dos informes técnicos de auditoría FinOps (*Cuenta Principal ~$34.7k/mes* y *Cuenta Secundaria*).
> - **NO incluir nunca en CVs:** Plan de QA de 6 fases, CodeRabbit/Gitleaks/Semgrep en CI/CD, despliegues de EKS por namespace en CodeBuild, IAM en Terraform/IaC ni AWS MCP Server (fueron conceptos o propuestas no aplicadas).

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
  - **Inglés:** **C1 Certificado y fluido en entorno real** (Título profesional de Traductor-Intérprete en EATRI + reuniones y negociaciones técnicas en vivo en inglés con partners de facturación AWS como Pump, Blocks y Frust)

---

## 2. Posicionamiento Estratégico y Titulares (Headlines)

- **Titular Principal LinkedIn / CV General (EN):**
  `Cloud FinOps & DevSecOps Engineer (FOCP Certified) | AWS Cost Optimization, IAM, Security & AI Automation (n8n, Python, LLMs) | Bilingual EN/ES (C1)`
- **Titular Especializado FinOps & Cloud (EN):**
  `FinOps Certified Practitioner (FOCP) & AWS Cloud Engineer | Cloud Cost Optimization (~$24k+/yr), Multi-Account AWS Governance & Python/AI Automation`
- **Titular Especializado SecOps / SIEM & Cloud Security (EN):**
  `Cloud Security & SecOps Engineer | AWS IAM, GuardDuty, Wazuh SIEM, Automated Incident Response (incident.io) & Email/Edge Security`

---

## 3. Experiencia Profesional e Impact Log Verificado

### **Colektia** *(Fintech de cobranzas con operación en Chile, México y Perú)*
- **Etapa 2 (Actual):** **DevSecOps & Cloud FinOps Engineer** *(Mayo 2026 – Presente; oficializado Julio 2026 | 100% Remoto)*
- **Etapa 1:** **Cybersecurity, AI & Automation Engineer** *(2024 – Abril 2026 | 100% Remoto)*

---

#### A. FinOps y Optimización de Costos en AWS (FOCP Certified — El Diferencial Estrella)
*Administra y audita el gasto de una organización AWS de **4 cuentas** (cuenta principal de ~$34,800 USD/mes y cuentas secundarias), ejecutando planes de reducción de costos con **~USD 24,000+/año en ahorros directos y **$2,500 USD/mes en compromisos financieros**:*

- **Renovación y Optimización de AWS Savings Plans ($2,500 USD/mes de ahorro continuo — 100% liderado por Felipe):**
  - Lideró de punta a punta el análisis y contratación de los nuevos *Compute Savings Plans* tras el vencimiento de los compromisos anteriores, logrando un plan más eficiente que **ahorra ~$2,500 USD mensuales** (superando los ~$2,000 USD/mes que ahorraban antes, con 99.3% de utilización).
  - Evaluó y comparó en inglés a 3 **partners de facturación AWS** (*Pump vs. Blocks vs. Frust*), desarmando el modelo de retención de descuentos por volumen, riesgos de migración de commitments y propiedad de la organización AWS para la decisión de la jefatura.
- **Ejecución de Plan de Reducción de Costos e Higiene Cloud (~$24,000+ USD/año proyectados):**
  - **Caza de Procesos Zombie en ECS Fargate y Creación de VPC Endpoints:** Investigó una escalada de costos de **+145.8%** en la cuenta secundaria (ECS +627% y NAT Gateway +107% procesando ~22 TB/mes con picos de 1.07 TB/día). Rastreó vía Cost Explorer, CloudWatch y CloudTrail **31 tasks Fargate (4 vCPU / 30 GB) en loop infinito** por falta de timeout y descargas de imágenes ECR (~785 MB) pasando por NAT Gateway; **mató los procesos perdidos/zombie y creó los VPC Endpoints en producción (`ECR API`, `ECR DKR`, `S3 Gateway`, `Secrets Manager` y `CloudWatch Logs`)**.
  - **Reducción de ~40% en Costos de Logs (CloudWatch / FluentBit / Lambda):** Auditó la ingesta de CloudWatch Logs (2,154 GB/mes), eliminó pods en *CrashLoopBackOff* (`heplify-server` en `dev`), filtró ruido de ingesta y aplicó políticas de retención de 30 días, reduciendo el volumen y gasto de logs en **~40%**.
  - **Right-Sizing de Amazon ElastiCache (−50%):** Confirmó mediante métricas que el clúster Redis principal (`cache.r6g.xlarge`) usaba máximo 33% de su RAM (8.7 GB de 26 GB, `Evictions = 0`) y **redujo la instancia a la mitad (`r6g.large`)** sin degradar rendimiento.
  - **Limpieza de EBS y Recursos Huérfanos:** Eliminó volúmenes **EBS huérfanos** (con snapshot previo) y auditó Elastic IPs inactivas, NAT Gateways ociosos y 137 secretos en Secrets Manager.
  - **Diagnóstico Arquitectónico de Costos (Athena / S3 Data Lake / Bedrock):** Diagnosticó mediante Cost Explorer y CloudTrail que el gasto de S3 en el Data Lake provenía de millones de `GET` requests de queries de **Amazon Athena** sobre tablas sin particionar (entregando las recomendaciones de particionamiento y límites `BytesScannedCutoffPerQuery` al equipo de datos), y evaluó oportunidades de ahorro en **Amazon Bedrock** (Llama 3.3 70B vs. 8B).

---

#### B. Administración AWS Multi-Cuenta, IAM y Gobierno de Accesos
- **Gobernanza de 4 Cuentas AWS y ~75 Usuarios:** Administra a diario **AWS Organizations**, **IAM Identity Center** y **AWS IAM** para ~75 usuarios (gestión manual por consola y AWS CLI / scripts Boto3).
- **Diseño de Políticas IAM de Mínimo Privilegio a Medida por Equipo:**
  - *DynamoDB (Big Data):* Lectura y escritura acotada a una sola tabla de producción, prohibiendo `Scan` y `DeleteItem` y recomendando *Point-in-Time Recovery (PITR)*.
  - *AWS Glue / Data Lake:* Creación y actualización de tablas y particiones limitada a una base específica del catálogo.
  - *AWS SES:* Envío permitido únicamente desde dirección y dominio autorizados (`ses:FromAddress`).
  - *Kubernetes (EKS) & CI/CD:* Creación de políticas IAM (`eks:DescribeCluster` y permisos asociados) para acceso de roles de CodeBuild hacia el clúster EKS.
  - *Usuarios, MFA y RDS:* Alta de usuarios con contraseña temporal y MFA obligatorio (`aws:MultiFactorAuthPresent`), diagnóstico de errores `AccessDenied` cross-account por ARN, permisos diferenciados con `GRANT` en **MySQL (RDS)** (solo lectura en `prod`, lectura/escritura en `dev`) y gestión de certificados SSL/PFX con `OpenSSL` en Secrets Manager.

---

#### C. Observabilidad, SRE y Respuesta Automatizada a Incidentes
- **Monitoreo Automatizado de Troncales SIP (`Terraform + Ansible + CloudWatch + incident.io`, Jul 2026):**
  - Diseñó e implementó un sistema escalable en 5 piezas (actualmente monitoreando **1 troncal crítica en producción**, listo para escalar a más troncales según necesidad):
    1. Script recolector en el host (`systemd timer`) que consulta cada 30s `pjsip show contacts` en **Asterisk** (sin publicar falsos `0` si el comando no responde).
    2. Publica métrica propia `TrunkReachable` (`1` o `0`) en **CloudWatch**.
    3. Alarma de CloudWatch tras 5 minutos continuos en `0`.
    4. Integración directa **CloudWatch Alarm → Amazon SNS → incident.io** (sin Lambda intermedia), abriendo incidente *Major* y cerrándolo automáticamente al recuperarse.
    5. **EventBridge Scheduler** que activa/desactiva las acciones de la alarma según la ventana horaria del servidor (07:50 a 18:10) para no alertar durante el apagado nocturno planificado.
  - El patrón arquitectónico (`Alarma → SNS compartido → incident.io`) fue adoptado por otros equipos de la empresa.
- **Pipeline Escalable de Alertas de Seguridad (`GuardDuty → EventBridge → SNS → incident.io`, Nov 2026):**
  - Enrutó hallazgos de **Amazon GuardDuty** vía **EventBridge** y **SNS** (con *access policy* y llave **KMS**) hacia **incident.io**, con una arquitectura por fuente etiquetada para el equipo de Seguridad.

---

#### D. Seguridad Operativa (SecOps), Correo, Borde (WAF) y OAuth (En Ejecución Activa)
- **Endurecimiento de Correo, Borde (WAF), SFTPGo y Cumplimiento OAuth (Trabajo Actual — Sep/Nov 2026):**
  - *Correo (SES / Mailgun / Cloudflare):* Rotación de llaves **DKIM de 1024 a 2048 bits en AWS SES (Easy DKIM)** publicada en Cloudflare en modo `DNS only` (cerrando hallazgo externo de **Bitsight** y requisito de clientes), y configuración de **SPF/DKIM** en **Mailgun**.
  - *WAF y Borde:* Auditoría de **Cloudflare WAF vs. AWS WAF** (detectando Web ACLs de AWS WAF con **0 reglas** que existían pero no protegían) y aplicación de **Transform Rules** en Cloudflare para cabeceras HTTP de seguridad.
  - *SFTP Seguro:* Operación de **SFTPGo** detrás de un **AWS Network Load Balancer (NLB)** con restricción de IP por usuario y **Proxy Protocol** para conservar la IP real del cliente.
  - *Verificación OAuth Delegado:* Liderando el proceso de cumplimiento y verificación de **Google (Gmail API — scope sensible `gmail.send` y evaluación de seguridad CASA)** y **Microsoft (Graph API — `Mail.Send` y verificación de publisher)** para envío de correos desde cuentas de clientes.
- **Stack Corporativo SecOps, Investigación y Phishing Ético (2024 – Presente):**
  - Administración de **Wazuh (SIEM)**, **Bitdefender (EDR/XDR)**, **Action1 (MDM/RMM)**, **Fleet (osquery)** y **pfSense (VPN/Firewall)**.
  - Investigación de alertas GuardDuty (C&C y phishing DNS sobre VPN pfSense), cruzando logs de pfSense, EDR y bloqueo en `pfBlockerNG`.
  - Definición de auditoría triangulada de parches combinando **Action1** (KB instalado), **Wazuh** (mitigación de CVEs) y **Fleet** (validación en Linux/macOS).
  - Ejecución técnica de **2 campañas de Ethical Phishing (~100 colaboradores por campaña)** con análisis de resultados y remediación.

---

#### E. Automatización con IA Aplicada y Telefonía/VoIP
- **Sistema de QA de Llamadas con IA en Producción (~10,000 llamadas diarias evaluadas):**
  - Construyó un sistema automatizado con **n8n, Python y LLMs (GPT-4o)** que llegó a procesar y evaluar **~10,000 llamadas de cobranza diarias**, convirtiendo las transcripciones en evaluaciones estructuradas para dashboards de Business Intelligence (BI) y reemplazando la revisión manual.
- **Prototipo de Asistente Interno con RAG:**
  - Prototipo funcional con **Google Gemini** acotado a la documentación corporativa para evitar alucinaciones *(presentar siempre como prototipo)*.
- **Operación de Telefonía/VoIP:**
  - **Asterisk / PJSIP y Kamailio** (servidor SIP con Terraform y Ansible), **Twilio** (Verified Caller IDs, trunks, portabilidad, WhatsApp), **DIDWW** (DIDs), **Voximplant** y **WhatsApp Business API (Meta)**.

---

### **Proyectos Open-Source Destacados (GitHub Público)**
- **Career Agent System — Plataforma Multi-Agente, GraphRAG y FinOps for AI** *(Nov 2026 | `https://github.com/felipevergara19/career-agent`)*
  - **Arquitectura Docker Desacoplada:** Diseñó y publicó un stack contenerizado en **Docker Compose** con **PostgreSQL 16** (persistencia relacional/JSONB), **Neo4j 5 Community** (grafo de conocimiento + navegador visual) y **FastAPI + Chromium headless** (renderizado automático de CVs ATS a PDF), ejecutando con usuario non-root (`UID/GID`), volúmenes persistentes y bind mounts locales portables a CI/CD.
  - **GraphRAG y FinOps para IA (Ahorro de Tokens):** Implementó un evaluador multi-proveedor (**OpenRouter, Gemini, Anthropic, OpenAI, Ollama y CLI locales**) con **matriz de enrutamiento por rol** (modelos gratuitos/económicos para tareas mecánicas y modelos avanzados solo para razonamiento profundo) + consultas **Cypher en Neo4j** que inyectan solo los logros relevantes antes de cada evaluación, logrando flujos deterministas a **0 tokens** en captura y ensamblado.
  - **Ingesta Concurrente Multi-Fuente & Command Center Web:** Desarrolló conectores concurrentes en Python para **12 fuentes reales** (Greenhouse, Ashby, Lever, Teamtailor, Breezy, SmartRecruiters, Get on Board, We Work Remotely, Jobicy, RemoteOK, Remotive y Himalayas) con motor de estado atómico con locks (`fcntl`), interfaz Kanban **Drag & Drop** (estilo Linear/Vercel), analizador de URLs en vivo y auditoría de privacidad/secretos.
  - *Versión EN (XYZ):* Architected and open-sourced a cost-aware multi-agent platform (`Docker Compose`, `PostgreSQL`, `Neo4j GraphRAG`, `FastAPI`, `Python`), reducing LLM token spend via 0-token deterministic collectors across 12 live ATS/job APIs, per-role multi-LLM routing (`OpenRouter`/`Gemini`/`Claude`), and Cypher-based GraphRAG context injection.

---

### **Experiencia Previa**
- **Support & Security Escalation Specialist (Crypto Exchange)** — *Trollbox Agency | 2021 – 2023 | 100% Remoto*
  - Soporte bilingüe (EN/ES) en exchange de criptomonedas, gestionando escalamientos de fraude, vulnerabilidades y seguridad de cuentas (2FA/MFA).
- **Technical Translator & Localization Specialist** — *Freelance | 2019 – 2023 | 100% Remoto*
  - Traducción técnica EN ↔ ES para productos digitales.
- **IT Support & Junior Developer** — *Prosud S.A. | 2013 – 2014 | Santiago, Chile*
  - Soporte TI y desarrollo de herramientas internas en PHP y SQL Server.

---

## 4. Educación y Certificaciones

### Educación
- **Ingeniería en Computación e Informática** — *Universidad Andrés Bello (UNAB)* (Titulación: Mayo 2026)
- **Traducción e Interpretación Inglés–Español** — *Instituto Profesional EATRI* (2015 – 2019)
- **Analista Programador** — *INACAP* (2010 – 2014)

### Certificaciones Vigentes
- **FinOps Certified Practitioner (FOCP)** — *FinOps Foundation / Linux Foundation* (**Certificado obtenido — Noviembre 2026**)
- **Google Cybersecurity Certificate** — Google
- **Google Data Analytics Certificate** — Google
- **IBM AI Developer Certificate** — IBM
