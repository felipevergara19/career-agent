# Zazz.io — DevSecOps Engineer (AWS, Terraform & IAM Compliance)

- **Fecha de captura:** 2026-11-16
- **URL de la oferta / Portal:** https://www.zazz.io/careers (vía Jobgether / RemoteRocketship)
- **Portal de origen:** Jobgether / RemoteRocketship
- **Modalidad y Ubicación:** 100% Remoto (Contractor Global / LatAm para clientes en EE.UU.)
- **Idioma requerido:** Inglés (C1)
- **Rango salarial estimado:** $3,200 – $4,800 USD/mes (Contractor en USD)
- **Match Score:** **86/100** (🔥 **Prioridad Alta**)

---

## Desglose del Match Score
- **Alineación Técnica Core (31/35):** Enfoque directo en **AWS IAM (Least Privilege, políticas basadas en recursos/identidad, Security Groups)**, monitoreo continuo de seguridad, respuesta a alertas/incidentes y cumplimiento (SOC 2).
- **Modalidad 100% Remota (20/20):** 100% remoto operando en huso horario estadounidense (EST/CST).
- **Valoración de Inglés C1 (15/15):** Comunicación directa en inglés con equipos de ingeniería y auditoría de clientes en EE.UU.
- **Salario / Tier de Empresa (12/15):** Contrato en USD alineado con la Meta Fase 1–2 ($3,000–$5,000 USD).
- **Factibilidad / Nivel de Brecha (8/15):** Fuerte dominio en AWS IAM, GuardDuty, incident.io y Wazuh SIEM; requiere reforzar fluidez en **Terraform** (actualmente en nivel 🟡).

---

## Requisitos Clave y Keywords ATS de la Oferta
- `DevSecOps Engineer`, `AWS Cloud Security`, `Identity and Access Management (AWS IAM)`
- `Principle of Least Privilege`, `Resource-based Policies`, `Security Groups`, `KMS`, `STS`
- `Continuous Security Monitoring`, `Incident Response & Triage`, `Amazon GuardDuty`, `SIEM`
- `Infrastructure as Code (Terraform)`, `Compliance & Governance (SOC 2)`, `Disaster Recovery`
- `Python`, `Bash`, `CI/CD Security`

---

## Puntos Fuertes de Felipe para esta Vacante (Qué destacar en el CV)
1. **Gobernanza avanzada de AWS IAM bajo mínimo privilegio:** Gestión programática con AWS CLI y Python (Boto3), políticas delimitadas por ARN/prefijo, políticas de bucket vs. identidad, KMS y STS.
2. **Arquitectura Event-Driven de Respuesta a Incidentes:** Integración de **Amazon GuardDuty** y **CloudWatch Alarms** vía **EventBridge** y **SNS** hacia **incident.io** y Slack con ruteo automático *on-call*.
3. **Hardening de SIEM y Respuesta a Incidentes Reales (Wazuh 4.14.10 / OpenSearch):** Erradicación de criptominería (*devil-miner*), reglas de detección custom (100100–100350), monitoreo FIM en tiempo real y políticas de retención de auditoría (30d hot / 365d closed) ideales para cumplimiento SOC 2.

---

## Brechas o Puntos a Preparar para la Entrevista
- **Terraform en producción:** Preparar ejemplos concretos de cómo has utilizado Terraform en telefonía SIP y recursos AWS, y cómo estás migrando configuraciones manuales de servidores a IaC versionado en Git.
- **Mapeo a SOC 2:** Explicar cómo tus controles de IAM (mínimo privilegio), FIM en Wazuh y retención de logs de 365 días en OpenSearch responden directamente a los controles de seguridad y trazabilidad de SOC 2 (CC6 / CC7).
