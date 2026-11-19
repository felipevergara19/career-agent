---
tipo: oferta
id: 2026-11-19--wazuguardix-cloud-security-engineer
legacy_id: null
empresa: WazuGuardix
cargo: Cloud Security Engineer
url: https://wazuguardix.com/careers
portal: WazuGuardix Careers
fecha_captura: '2026-11-19'
modalidad: 100% Remoto (Async / Work from Anywhere - Global)
idioma: Inglés (C1)
salario: Sueldo por confirmar
match_score: 84
prioridad: descartada
estado: descartada
angulo: devsecops
cv: cvs-generados/2026-11-19/cv-felipe-vergara-wazuguardix-cloud-security-engineer.md
motivo_descarte: Descartada por el usuario en revisión de postulación
keywords:
- AWS
- Azure
- GCP
- Terraform
- CSPM
- Cloud Log Onboarding (SOC / Wazuh)
- Posture Check Automation
- Cloud Workload Security
brechas:
- Multi-cloud Azure y GCP (experiencia verificada de Felipe centrada en AWS)
- Terraform avanzado para seguridad multi-cloud e IAM (en Colektia su IAM/VPC ha sido vía consola, AWS CLI y Boto3)
- Herramientas CSPM dedicadas
- Sin foco explícito en FinOps / optimización de costos cloud
notas: Vacante publicada en wazuguardix.com/careers (Remote Full-time, Async, Work from anywhere, sin restricción geográfica). Comparada con Wazuh Implementation & Detection Engineer (94/100), alinea mejor con trayectoria Cloud/AWS Security, pero tiene más brechas (Azure/GCP, Terraform multi-cloud, CSPM) y no menciona FinOps.
fecha_postulacion: null
actualizado: '2026-11-19'
---

# WazuGuardix — Cloud Security Engineer

- **Fecha de captura:** 2026-11-19
- **URL de la oferta:** [WazuGuardix Careers](https://wazuguardix.com/careers) (postulación directa on-site o vía `hr@wazuguardix.com`)
- **Portal de origen:** WazuGuardix Careers (`wazuguardix.com/careers`)
- **Modalidad y Ubicación:** 100% Remoto (*Remote-First, Async — Work from anywhere*, entrega global, sin restricción de país)
- **Idioma requerido:** Inglés (C1)
- **Rango salarial estimado:** Sueldo por confirmar (no publicado en la oferta; compensación en USD para empresa remota boutique global, referencia de mercado $2,800 - $4,200 USD/mes)
- **Match Score:** **84/100** (🔥 Prioridad Alta)

## Desglose del Match Score
- Alineación Técnica (27/35): Cubre seguridad de cargas en AWS, onboarding de logs cloud al SOC (Wazuh) y automatización de chequeos de postura; sin embargo, exige también Azure/GCP, Terraform y CSPM, y no incluye FinOps.
- Modalidad Remota (20/20): 100% remoto y asíncrono (*Work from anywhere*), plenamente compatible con residencia en Chile.
- Inglés C1 (15/15): Operación global en inglés en empresa remota internacional.
- Salario / Empresa (11/15): Sueldo no publicado en el portal; MSSP remoto global con beneficios de patrocinio de certificaciones, tiempo de estudio pagado y rotaciones on-call equilibradas.
- Factibilidad / Brecha (11/15): No exige años mínimos excluyentes ni título Senior/Lead y aprovecha el stack AWS/GuardDuty/Wazuh de Felipe, aunque presenta brechas reales en Azure, GCP, CSPM dedicado y Terraform para seguridad multi-cloud.

## Requisitos Clave y Keywords ATS de la Oferta
- Secure AWS, Azure, and GCP workloads.
- Onboard cloud logs and telemetry into the SOC (Wazuh SIEM / 24x7 SOC pipelines).
- Automate cloud security posture checks.
- Stack listado en la oferta: **AWS**, **Azure**, **GCP**, **Terraform**, **CSPM** (Cloud Security Posture Management).
- Modalidad Full-time, Remote-First & Async (sin detalle público de años mínimos ni salario en la ficha del portal).

## Puntos Fuertes de Felipe para esta Vacante (Qué destacar en el CV)
- **Onboarding de logs y alertas AWS hacia el SOC:** Pipeline escalable `Amazon GuardDuty → EventBridge → SNS (KMS) → incident.io`, investigación de alertas GuardDuty (C&C y phishing DNS) y operación diaria de **Wazuh SIEM**, Bitdefender EDR/XDR, Action1, Fleet (osquery) y pfSense.
- **Seguridad AWS multi-cuenta e IAM:** Gobernanza de 4 cuentas AWS (`AWS Organizations`, `IAM Identity Center`) y políticas IAM de mínimo privilegio por equipo (DynamoDB, Glue, SES, EKS/CodeBuild, MFA obligatorio).
- **Endurecimiento Cloud y Borde:** Auditoría de `AWS WAF` vs. `Cloudflare WAF` (detección de Web ACLs sin reglas), rotación DKIM 2048-bit en AWS SES, `SFTPGo` detrás de AWS NLB con Proxy Protocol y creación de VPC Endpoints privados (`ECR`, `S3`, `Secrets Manager`, `CloudWatch Logs`).
- **Automatización en producción:** Scripts Python/Boto3, AWS CLI, CloudWatch Alarms + EventBridge Scheduler + SNS → `incident.io`, y Ansible/Terraform básico para aprovisionamiento de infraestructura SIP.

## Brechas o Puntos a Preparar para la Entrevista
- **Azure y GCP:** Enfatizar dominio sólido en AWS y capacidad de trasladar rápidamente conceptos de IAM, logging y postura cloud a otros proveedores.
- **Terraform e IaC multi-cloud:** Presentar con honestidad su uso de Terraform/Ansible en servidor SIP sin atribuir IAM en Terraform; prepararse para preguntas de módulos de seguridad y estado en Terraform.
- **CSPM:** Repasar herramientas open-source/nativas afines (Prowler, AWS Security Hub, Config, Wazuh Cloud modules) y explicar cómo automatiza chequeos de postura y auditorías de WAF/IAM/logs.
