---
tipo: cv
angulo: devsecops
idioma: es
base: false
generado: '2026-11-19'
---

# FELIPE VERGARA PEÑALOZA
**Ingeniero DevSecOps & Cloud FinOps (FOCP Certificado) | AWS Multi-Cuenta IAM, Optimización de Costos (~$24k+/año), GuardDuty y Automatización**
Santiago, Chile (100% Remoto / Disponibilidad Global — CLT / EST / CST) | Bilingüe Inglés (C1) y Español (Nativo)
[felipe.vergara19@gmail.com](mailto:felipe.vergara19@gmail.com) | +56 9 5254 8117 | [linkedin.com/in/felipevergarap](https://www.linkedin.com/in/felipevergarap) | [github.com/felipevergara19](https://github.com/felipevergara19)

---

## RESUMEN PROFESIONAL
Ingeniero Bilingüe (EN/ES C1) **DevSecOps & Cloud FinOps (FOCP Certificado)** gestionando una **organización AWS de 4 cuentas (~75 usuarios)** con foco en optimización de costos (**~$24,000+/año + $2,500/mes en Savings Plans**), IAM de mínimo privilegio, respuesta automatizada a incidentes (**CloudWatch, GuardDuty, EventBridge, SNS, incident.io**) y seguridad de borde/correo.

## COMPETENCIAS TÉCNICAS PRINCIPALES
- **AWS Cloud & DevSecOps:** AWS Organizations, IAM Identity Center, AWS IAM (Least Privilege, MFA), Amazon GuardDuty, KMS, Secrets Manager, CloudWatch, CloudTrail, EventBridge, SNS, VPC Endpoints, ECS/Fargate, ElastiCache, RDS, S3, NLB.
- **Cloud FinOps & Cost Management:** FinOps Certified Practitioner (FOCP), AWS Cost Explorer, Compute Savings Plans, Right-Sizing (ElastiCache, Logs, Fargate), NAT Traffic Optimization, EBS Hygiene.
- **SecOps, Edge & Incident Response:** incident.io, Cloudflare WAF, AWS WAF, AWS SES (DKIM 2048-bit), SFTPGo, Wazuh SIEM, Bitdefender EDR, Action1, Fleet (osquery), pfSense.
- **Automation, IaC & AI Engineering:** Python (Boto3), Bash, SQL, Terraform, Ansible, n8n, LLMs (GPT-4o, Gemini RAG Prototype), Linux.

## EXPERIENCIA PROFESIONAL

### **Colektia** — *Ingeniero DevSecOps & Cloud FinOps (May 2026 – Presente) | Previo: Ingeniero de Ciberseguridad, IA y Automatización (2024 – Abr 2026)*
*Santiago, Chile (100% Remoto) | 2024 – Presente*
- **Ejecuté un plan de reducción de costos AWS de ~$24,000+ USD/año:** investigué una escalada de **+145.8%** (ECS +627%, NAT Gateway +107% con ~22 TB/mes), eliminé **31 tasks ECS Fargate zombie** en loop infinito y desplegué **VPC Endpoints** en producción (`ECR API`, `ECR DKR`, `S3 Gateway`, `Secrets Manager`, `CloudWatch Logs`).
- **Capturé ~$2,500 USD/mes de ahorro continuo en AWS (99.3% de utilización)** liderando de punta a punta la renovación de *Compute Savings Plans* en una organización de 4 cuentas (~$34.8k/mes cuenta principal), además de evaluar en inglés a 3 partners de facturación AWS (*Pump, Blocks, Frust*).
- **Goberné 4 cuentas AWS (~75 usuarios)** con AWS Organizations, IAM Identity Center, AWS CLI y Python (Boto3), diseñando políticas IAM de mínimo privilegio (DynamoDB, AWS Glue, SES, CodeBuild→EKS, MFA obligatorio), permisos diferenciados en RDS MySQL y certificados SSL/PFX en Secrets Manager.
- **Diseñé pipelines event-driven de seguridad y SRE:** enruté **Amazon GuardDuty → EventBridge → SNS (KMS) → incident.io** y construí monitoreo automatizado de troncales SIP (`Terraform + Ansible + métrica CloudWatch → SNS → incident.io` con ventanas en `EventBridge Scheduler`), patrón adoptado por otros equipos.
- **Endurecí correo, borde (WAF), SFTPGo y cumplimiento OAuth:** roté llaves **AWS SES Easy DKIM (1024 → 2048 bits)** en Cloudflare (cerrando hallazgo Bitsight), configuré SPF/DKIM en Mailgun, audité **Cloudflare WAF vs. AWS WAF**, operé **SFTPGo detrás de AWS NLB** (Proxy Protocol) y lideré verificación OAuth de **Google (CASA)** y **Microsoft Graph**.
- **Reduje ~40% el gasto en CloudWatch Logs / FluentBit / Lambda** (desde 2,154 GB/mes eliminando pods en *CrashLoopBackOff*, filtrando ruido y aplicando retención de 30 días), **reduje Amazon ElastiCache en −50%** (`r6g.xlarge → r6g.large`), eliminé volúmenes **EBS huérfanos** y diagnostiqué drivers de costo en S3/Athena y Amazon Bedrock.
- **Operé el stack corporativo de SecOps e investigaciones:** administré **Wazuh SIEM**, **Bitdefender (EDR/XDR)**, **Action1 (MDM/RMM)**, **Fleet (osquery)** y **pfSense/pfBlockerNG**; investigué alertas GuardDuty (C&C/phishing DNS), definí auditorías trianguladas de parches y ejecuté **2 campañas de Ethical Phishing (~100 personas cada una)**.

### **Trollbox Agency** — *Especialista de Soporte & Escalamiento de Seguridad (Crypto)*
*100% Remoto | 2021 – 2023*
- Soporte técnico bilingüe (EN/ES) y operaciones de seguridad para exchange de criptomonedas, mitigando vectores de fraude y aplicando controles de acceso y autenticación (2FA/MFA).

### **Freelance** — *Traductor Técnico & Especialista en Localización (EN ↔ ES)*
*100% Remoto | 2019 – 2023*
- Traducción técnica bilingüe y localización de software para productos digitales y equipos de ingeniería distribuidos.

## EDUCACIÓN & CERTIFICACIONES
- **Ingeniería en Computación e Informática** — Universidad Andrés Bello (UNAB) (Titulación: Mayo 2026)
- **Traducción e Interpretación Inglés–Español** — Instituto Profesional EATRI (2015 – 2019)
- **Analista Programador** — INACAP (2010 – 2014)
- **Certificaciones:** **FinOps Certified Practitioner (FOCP)** *(FinOps Foundation / Linux Foundation — Certificado, Nov 2026)*, **Google Cybersecurity Certificate**, **Google Data Analytics Certificate**, **IBM AI Developer Certificate**
- **Idiomas:** **Inglés (C1 Certificado — Negociaciones técnicas fluidas)**, **Español (Nativo)**
