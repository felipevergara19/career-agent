---
tipo: oferta
id: 2026-11-18--wazuh-cloud-devops-engineer-wazuh-cloud
legacy_id: null
empresa: Wazuh (Oficial)
cargo: Cloud DevOps Engineer (Wazuh Cloud Team)
url: https://wazuh.com/careers/
portal: Wazuh Official Careers
fecha_captura: '2026-11-18'
modalidad: 100% Remoto Global (Work from Anywhere — LatAm / Worldwide)
idioma: Inglés (C1)
salario: Sueldo por confirmar (estimado $3,200 - $4,800 USD/mes + Home Office Budget)
match_score: 89
prioridad: alta
estado: postulado
angulo: devsecops
cv: cvs-generados/2026-11-21/cv-felipe-vergara-penaloza-wazuh-cloud-devops-engineer-wazuh-cloud-en.md
motivo_descarte: null
keywords:
- Cloud DevOps Engineer
- Wazuh Cloud
- Amazon Web Services (AWS)
- EC2, EKS, ECR, SSM, CloudFormation
- Linux Environments
- Python & Bash Scripting
- Kubernetes & Docker
- Elasticsearch / OpenSearch
- Monitoring, Alerting & Incident Response
- Ansible / Orchestration & GitHub
- IT Security Background
- Fluent English
brechas:
- Administración avanzada de Kubernetes (EKS) y clústeres multi-tenant desde cero (experiencia actual enfocada en auditoría de logs/pods, políticas IAM para EKS y contenedores Docker/ECS Fargate)
- AWS CloudFormation y AWS Systems Manager (SSM) en uso diario (experiencia real de IaC/automatización en Terraform, Ansible, AWS CLI y Boto3 — concepto transferible pero sintaxis distinta)
- Operación de Elasticsearch/OpenSearch a escala SaaS multi-tenant (experiencia sólida en instancia productiva propia de Wazuh 4.14.10 + OpenSearch ISM)
notas: 'Oferta traída directamente por Felipe. Excelente oportunidad porque los requisitos obligatorios son Linux, Python, Bash, inglés fluido y trabajo en equipo, mientras que AWS, Kubernetes, Docker, Elasticsearch, Ansible/Puppet, Git y background en seguridad TI aparecen como Bonus Skills (donde Felipe cumple casi todo + opera Wazuh en producción + suma FinOps FOCP como plus para eficiencia de Wazuh Cloud). Ojo estratégico: coordinar si también postula a Cloud Cost Optimization Specialist en Wazuh.'
fecha_postulacion: '2026-11-18'
actualizado: '2026-11-21'
material: postulaciones/material/2026-11-18--wazuh-cloud-devops-engineer-wazuh-cloud.md
---

# Wazuh (Oficial) — Cloud DevOps Engineer (Wazuh Cloud Team)

- **Fecha de captura:** 2026-11-18
- **URL de la oferta:** [Wazuh Careers](https://wazuh.com/careers/) *(Sección Cloud Team → Cloud DevOps Engineer)*
- **Portal de origen:** Wazuh Official Careers (texto entregado por Felipe)
- **Modalidad y Ubicación:** 100% Remoto Global (*Work from Anywhere* — Full-time)
- **Idioma requerido:** Inglés fluido (C1)
- **Rango salarial estimado:** Sueldo por confirmar — estimado de mercado **$3,200 – $4,800 USD/mes** (+ *Home Office Budget*)
- **Match Score:** **89/100** (🔥 **Prioridad Alta — Calce Directo en Producto, AWS, Linux, Python/Bash, Monitoreo y Seguridad**)

---

## Desglose del Match Score

- **Alineación Técnica Core (30/35):** Fuerte coincidencia en **Wazuh SIEM/XDR + OpenSearch/Elasticsearch**, **AWS** (multi-cuenta, EC2, ECR/VPC Endpoints, ECS/Fargate, EKS IAM/logs, CloudWatch, EventBridge, SNS, GuardDuty, NLB, Secrets Manager), **Linux**, **Python y Bash**, **Docker**, **Ansible/Terraform**, **monitoreo, alertas y respuesta a incidentes** (`CloudWatch / GuardDuty → EventBridge → SNS → incident.io`) y **background en seguridad TI**. Se descuentan 5 pts porque el rol no tiene foco central en FinOps y el día a día del equipo utiliza intensivamente **EKS/Kubernetes**, **CloudFormation** y **SSM**.
- **Modalidad 100% Remota (20/20):** 100% remoto global (*Work from Anywhere*), jornada completa, con equipo distribuido internacional y fuerte presencia en Latinoamérica.
- **Valoración de Inglés C1 y Comunicación (15/15):** Exige inglés fluido para documentación técnica, colaboración transversal, participación en la comunidad Wazuh y mentoría a equipos de seguridad y respuesta a incidentes — ventaja directa con C1 certificado y título de Traductor-Intérprete.
- **Salario / Tier de Empresa (13/15):** Empresa internacional referente en SIEM/XDR Open Source con compensación competitiva en USD, presupuesto de *home office* y crecimiento técnico real.
- **Calce de Seniority y Factibilidad (11/15):** No exige 5+ años ni título *Senior/Lead*; pone **Linux, Python, Bash e inglés fluido** como base y deja **AWS, Kubernetes, Docker, Elasticsearch, Ansible/Puppet, Git y seguridad TI** como *Bonus Skills*. Esto vuelve el rol muy alcanzable, preparando bien las preguntas de Kubernetes/EKS, CloudFormation (vs. Terraform) y SSM.

---

## Requisitos Clave y Keywords ATS de la Oferta

- **Core (What you bring along):** Deep understanding of **Linux environments**, **Python** and **Bash scripting**, experience in a similar role, teamwork, proactivity, **fluent English**.
- **Daily Technologies (Wazuh Cloud Team):** **AWS (EC2, EKS, ECR, SSM, CloudFormation)**, **Kubernetes**, **Docker**, **Elasticsearch** (OpenSearch), **Python**, **GitHub**.
- **Responsibilities:** Design & implement **Wazuh Cloud in AWS**, **task automation & documentation**, **monitoring & alerting setup**, **incident response / resolution / escalation**, **orchestration & management tools**, **Wazuh community participation**, **mentoring security engineers, ops & incident responders**.
- **Bonus Skills:** AWS, Kubernetes, Docker, Elasticsearch, **Ansible / Puppet**, **Git**, **IT security background**.

---

## Puntos Fuertes de Felipe para esta Vacante (Qué destacar en el CV)

1. **Experiencia real en producción con el propio producto (Wazuh + OpenSearch/Elasticsearch en Linux y Docker):** Upgrade completo a Wazuh 4.14.10 (Manager, Indexer, Dashboard y ~100 agentes), reglas XML custom (`100100–100350`), FIM, erradicación de *devil-miner*, pre-filtrado `rsyslog`/`logrotate` y políticas OpenSearch ISM (30d hot / 365d closed) bajando saturación de disco de **~111 GB a ~30%**, además de auditoría triangulada de CVEs/parches (Wazuh + Action1 + Fleet).
2. **Monitoreo, alertas y respuesta automatizada a incidentes en AWS:** Sistema productivo en 5 piezas (**Terraform + Ansible + Linux `systemd` timers + Bash + CloudWatch Custom Metrics + EventBridge Scheduler + SNS → incident.io**) adoptado por otros equipos, más pipeline de alertas de seguridad (**GuardDuty → EventBridge → SNS con KMS → incident.io**).
3. **Operación y troubleshooting profundo en AWS, contenedores y red:** Administración de 4 cuentas AWS (~75 usuarios, IAM, Organizations), resolución de incidente de 31 tasks ECS Fargate en loop infinito descargando imágenes de **ECR** vía NAT Gateway (~22 TB/mes) con despliegue de **VPC Endpoints (`ECR API/DKR`, `S3`, `Secrets Manager`, `CloudWatch Logs`)**, limpieza de pods en `CrashLoopBackOff` en **EKS** y reducción del **~40%** en ingesta de logs.
4. **Automatización en Python/Bash, Ansible/Terraform y background real en Seguridad TI:** Scripts operativos en Python (Boto3, REST APIs) y Bash, operación Linux (Asterisk/Kamailio con Terraform y Ansible, SFTPGo detrás de AWS NLB con Proxy Protocol), seguridad de correo/WAF y 2 años previos de escalamiento de soporte/seguridad bilingüe (Trollbox).
5. **Diferencial extra (FOCP — Cloud Efficiency):** Mentalidad FinOps certificada (**~$2,500 USD/mes** ahorrados en Savings Plans, **-50%** en ElastiCache) que aporta valor directo al operar un servicio SaaS como Wazuh Cloud de forma eficiente en AWS.

---

## Brechas o Puntos a Preparar para la Entrevista

- **Kubernetes (EKS) en profundidad:** Aclarar honestamente que tu trabajo en EKS ha sido operativo/observabilidad/IAM/costos (pods en `CrashLoopBackOff`, políticas IAM para CodeBuild → EKS, FluentBit/CloudWatch), complementado con operación profunda de Docker y ECS Fargate; repasar arquitectura básica de EKS (Deployments, StatefulSets, Services, Ingress, Helm, debugging con `kubectl describe/logs/events`).
- **AWS CloudFormation vs. Terraform & Ansible:** Posicionarlo como transferencia directa de conceptos de IaC declarativa (ya usas **Terraform y Ansible** en producción); revisar sintaxis YAML de CloudFormation (Parameters, Resources, Outputs, Change Sets, Drift Detection) antes de la entrevista técnica.
- **AWS Systems Manager (SSM):** Repasar Session Manager, Parameter Store, Run Command y Patch Manager para vincularlos con tu experiencia gestionando flotas Linux/endpoints con Ansible, Secrets Manager, Action1 y Fleet.
- **Elasticsearch / OpenSearch a escala Cloud:** Preparar bien tu caso real de **ISM (30d/365d)**, shards/índices, retención y troubleshooting de disco/ingesta en OpenSearch, y repasar conceptos de clúster multi-nodo (master/data nodes, shard allocation, ILM/ISM, snapshots a S3).
