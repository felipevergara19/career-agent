---
tipo: oferta
id: 2026-11-19--clara-security-engineer-early-career
legacy_id: null
empresa: Clara
cargo: Security Engineer (Early Career) — AWS GuardDuty, IAM, Cloudflare & incident.io
url: https://job-boards.greenhouse.io/clara/jobs/4331454004
portal: Greenhouse (Clara)
fecha_captura: '2026-11-19'
modalidad: 100% Remoto (Latinoamérica — Regional Remote)
idioma: Español / Inglés (C1)
salario: $2,500 - $3,800 USD/mes (Sueldo por confirmar)
match_score: 88
prioridad: descartada
estado: descartada
angulo: secops-siem
cv: null
motivo_descarte: Oferta cerrada / vacante expirada en ATS
keywords:
- AWS Security
- GuardDuty
- IAM
- CloudTrail
- SCPs
- Cloudflare WAF
- incident.io
- CI/CD Security
- SAST
- Incident Response
brechas:
- No incluye FinOps de forma explícita
- Menciona GCP Security Command Center y Splunk como herramientas complementarias (experiencia actual en AWS + Wazuh SIEM)
- Confirmar contratación/entidad legal disponible para Chile en el screening inicial
notas: 'Calce 1:1 en seniority (1-2 años Early Career) y stack real de Colektia: AWS GuardDuty, IAM, CloudTrail, Cloudflare y respuesta a incidentes con incident.io.'
fecha_postulacion: null
actualizado: '2026-11-19'
---

# Clara — Security Engineer (Early Career) — AWS GuardDuty, IAM, Cloudflare & incident.io

- **Fecha de captura:** 2026-11-19
- **URL de la oferta:** [Link directo en Greenhouse](https://job-boards.greenhouse.io/clara/jobs/4331454004)
- **Portal de origen:** Greenhouse (Clara)
- **Modalidad y Ubicación:** 100% Remoto — Latinoamérica (fintech regional remote-first; validar entidad Chile en screening)
- **Idioma requerido:** Español / Inglés técnico (C1 suma ventaja)
- **Rango salarial estimado:** $2,500 - $3,800 USD/mes (Sueldo por confirmar)
- **Match Score:** **88/100** (🔥 Prioridad Alta)

## Desglose del Match Score
- **Alineación Técnica Core (29/35):** Coincidencia excepcional con el stack real en AWS Security (GuardDuty, IAM, CloudTrail, SCPs), borde (Cloudflare) y respuesta a incidentes con `incident.io`. No incluye FinOps explícitamente.
- **Modalidad Remota (19/20):** Cultura 100% remota distribuida en Latinoamérica (mismo huso horario que Chile); confirmar elegibilidad de entidad/EOR en Chile durante screening.
- **Inglés C1 y Comunicación (12/15):** Entorno fintech regional bilingüe donde el inglés técnico y la claridad documental destacan.
- **Salario / Empresa (13/15):** Fintech unicornio regional de infraestructura financiera (banda estimada competitiva en USD/CLP).
- **Calce de Seniority y Factibilidad (15/15):** Track *Early Career* (1–2 años) donde el >85% del stack está en nivel 🟢 comprobado en producción.

## Requisitos Clave y Keywords ATS de la Oferta
- Seguridad en nube AWS (`GuardDuty`, `IAM`, `CloudTrail`, `SCPs` y guardrails multi-cuenta).
- Seguridad de borde e identidad (`Cloudflare`, `Auth0`).
- Respuesta a incidentes y detecciones (`incident.io`, SIEM como `Splunk`).
- Seguridad en ciclo de vida de aplicaciones y CI/CD (`SAST`, escaneo de dependencias, patrones *secure-by-default*).
- 1–2 años de experiencia técnica en ciberseguridad, TI o ingeniería.

## Puntos Fuertes de Felipe para esta Vacante (Qué destacar en el CV)
- **Pipeline real `GuardDuty → EventBridge → SNS (KMS) → incident.io`** diseñado y desplegado en producción en Colektia (Nov 2026) con arquitectura escalable por fuente.
- **Gobernanza IAM en 4 cuentas AWS (~75 usuarios)** con políticas de mínimo privilegio a medida (DynamoDB, Glue, SES, EKS, MFA obligatorio).
- **Auditoría Cloudflare WAF vs. AWS WAF** y aplicación de *Transform Rules* para cabeceras HTTP de seguridad + endurecimiento de correo (SES DKIM 2048-bit en Cloudflare).
- **Operación SecOps diaria** investigando alertas GuardDuty, gestionando Wazuh SIEM, Bitdefender EDR, Action1 y Fleet.

## Brechas o Puntos a Preparar para la Entrevista
- **GCP Security Command Center y Splunk:** Presentar la transferencia directa de conceptos desde AWS GuardDuty + Wazuh SIEM (correlación de logs, tuning de falsos positivos, reglas de detección).
- **AppSec / SAST en CI/CD:** Mantener veracidad estricta (no declarar pipelines SAST no implementados en Colektia) y enfocarse en seguridad preventiva real, gestión de secretos y endurecimiento de borde/IAM.
