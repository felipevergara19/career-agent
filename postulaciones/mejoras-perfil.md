# Radar de Mejora Continua del Perfil y Portafolio

> **Gestionado por el agente `perfil-tracker`.**
> Actualizado el `2026-11-18` con las cifras reales confirmadas por Felipe y los dos informes de auditoría FinOps (*Cuenta Principal ~$34.8k/mes* y *Cuenta Secundaria*).

---

## 1. Hitos de Certificación

| Certificación | Estado Actual | Meta de Cierre | Impacto en Postulaciones | Acciones Pendientes |
| :--- | :--- | :--- | :--- | :--- |
| **FinOps Certified Practitioner (FOCP)** | ✅ **CERTIFICADO OBTENIDO (2026-11-17)** | **Completado** (Nov 2026) | Valida formalmente tus auditorías reales de costos en AWS (~$2,500/mes en Savings Plans, ~$2,800/mes en Athena/S3, -40% en logs y -50% en ElastiCache). | 1. Subir credencial/badge a LinkedIn.<br>2. Agregar `FOCP Certified` al titular de LinkedIn. |
| **AWS Certified Solutions Architect – Associate (SAA-C03)** | 🟡 En preparación (>50% avance) | **Enero – Febrero 2027** | Es la certificación con **mayor retorno en Chile y LatAm** y cierra tu brecha 🔴 de *Alta Disponibilidad y Arquitectura desde cero*. | 1. No declararla "en curso" en CVs donde no haya fecha de examen.<br>2. Completar práctica de Multi-AZ, VPC y exámenes de Tutorials Dojo. |

---

## 2. Cifras Reales Confirmadas (Ya integradas en `perfil-maestro.md` ✅)

- [x] **Escala de AWS / IAM:** **4 cuentas AWS** y **~75 usuarios** administrados (IAM gestionado por consola/CLI/Boto3; sin pasar a IaC todavía).
- [x] **Volumen del Sistema de QA de Llamadas con IA (`n8n + Python + GPT-4o`):** Evaluación automatizada de hasta **~10,000 llamadas diarias** hacia dashboards de BI.
- [x] **Monitoreo de Troncales SIP (`Terraform + Ansible + CloudWatch + incident.io`):** **1 troncal en producción** monitoreada extremo a extremo con arquitectura escalable lista para crecer según necesidad.
- [x] **Campañas de Ethical Phishing:** **2 campañas ejecutadas** a **~100 colaboradores cada vez**.
- [x] **Ahorros y Proyectos Reales de FinOps (Confirmados y Ejecutados 100% por Felipe):**
  - **~$24,000+ USD/año** en plan de reducción de costos ejecutado.
  - **$2,500 USD/mes de ahorro continuo (100% propio)** con la renovación optimizada de *AWS Savings Plans / Commitments* (superando los ~$2,000 USD/mes del plan anterior) + evaluación y negociación en inglés con partners de facturación (*Pump, Blocks, Frust*).
  - **~40% de reducción en costos de logs (CloudWatch / FluentBit / Lambdas):** Eliminación de pods rotos (`heplify-server`), filtrado de ruido y retención de 30 días.
  - **Eliminación de procesos/tasks ECS Fargate perdidos en loop infinito + Creación de VPC Endpoints en producción (`ECR API/DKR`, `S3 Gateway`, `Secrets Manager`, `CloudWatch Logs`)** que generaban ~22 TB/mes de tráfico por NAT Gateway.
  - **−50% en instancia Amazon ElastiCache (`r6g.xlarge → r6g.large`)** y eliminación de volúmenes **EBS huérfanos**.
  - *(Nota sobre Athena/S3 Data Lake: Felipe realizó el diagnóstico de causa raíz y entregó las recomendaciones técnicas al equipo, pero no se ejecutó el cambio por priorización de otros temas).*

---

## 3. Regla de Limpieza y Veracidad (Cosas que NO se deben poner en CVs ni LinkedIn)

Confirmado por Felipe el `2026-11-18`:
1. ❌ **NO incluir Plan de QA Automatizado de 6 fases (Pytest, Playwright, Newman, Checkov, DORA) ni CodeRabbit/Trivy en CodeBuild:** Quedó solo en concepto/propuesta y nunca se ejecutó ninguna fase.
2. ❌ **NO declarar IAM como IaC ni despliegues de EKS por namespace en producción:** IAM sigue siendo manual y para EKS solo se crearon políticas IAM relacionadas.
3. ❌ **NO incluir gobernanza de AWS MCP Server:** Tema aún no trabajado en la práctica.

---

## 4. Proyectos en Ejecución Actual (Para destacar como "Trabajo Reciente / En Curso" en Entrevistas)

- **Seguridad de Correo, Borde (WAF), SFTPGo y OAuth Delegado (Sep–Nov 2026):**
  - Rotación **DKIM de 1024 a 2048 bits en AWS SES** (cerrando hallazgo de Bitsight) + DNS en Cloudflare (`DNS only`) y **SPF/DKIM** en Mailgun.
  - Detección de **AWS WAF con 0 reglas** y aplicación de **Cloudflare Transform Rules**.
  - **SFTPGo** detrás de un **AWS NLB** con restricción de IP y **Proxy Protocol**.
  - Camino de verificación **OAuth de Google (CASA / `gmail.send`)** y **Microsoft Graph (`Mail.Send`)** para envío de correos desde cuentas de clientes.
