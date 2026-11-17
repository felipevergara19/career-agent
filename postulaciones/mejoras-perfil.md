# Radar de Mejora Continua del Perfil y Portafolio

> **Gestionado por el agente `perfil-tracker`.**
> Este archivo conecta el trabajo diario, estudio y certificaciones de Felipe con el impacto directo en su empleabilidad y salario objetivo ($2.5M–$3.2M CLP -> $5,000+ USD/mes).

---

## 1. Hitos de Certificación (Prioridad Crítica para el CV)

| Certificación | Estado Actual | Meta de Cierre | Impacto en Postulaciones | Acciones Pendientes |
| :--- | :--- | :--- | :--- | :--- |
| **FinOps Certified Practitioner (FOCP)** | 🟢 Listo para rendir (Simulacros: 80% y 100%) | **Antes de Navidad 2026** (PSI Bridge) | Desbloquea filtro ATS inmediato para roles *Cloud FinOps Engineer* en EE.UU. y AWS Partners (ej. **Rackspace, Caylent, CloudHesive**). | 1. Agendar fecha exacta en PSI Bridge.<br>2. Apenas se apruebe, actualizar `perfil/perfil-maestro.md` con credencial/badge URL. |
| **AWS Certified Solutions Architect – Associate (SAA-C03)** | 🟡 En preparación (>50% avance) | **Enero – Febrero 2027** | Valida formalmente diseño de arquitectura AWS (VPC, High Availability, IaC) ante reclutadores que ven título 2026. | 1. Completar simulacros de Tutorials Dojo.<br>2. Reforzar laboratorios prácticos de VPC, Multi-AZ y Terraform. |

---

## 2. Datos de Contacto y CVs Previos (Sincronizados desde Google Drive ✅)

Sincronizado automáticamente desde `CV Felipe_Vergara EN` y `CV Felipe_Vergara ES` en tu Google Drive:
- [x] **Correo electrónico profesional:** `felipe.vergara19@gmail.com`
- [x] **Número telefónico:** `+56 9 5254 8117`
- [x] **URL de LinkedIn:** `https://www.linkedin.com/in/felipevergarap`
- [x] **URL de GitHub:** `https://github.com/felipevergara19`
- [x] **Educación y Certificaciones previas:** UNAB (2023–2026), EATRI (2015–2019), INACAP (2010–2014) + Google Cybersecurity, Google Data Analytics e IBM AI Developer.

---

## 3. Evolución del Trabajo Actual en Nuevos "Bullets" de Alto Impacto

El agente `perfil-tracker` te consultará periódicamente por el avance de tu backlog técnico actual en Colektia para transformarlo en nuevos logros cuantificables en el CV:

- [ ] **Hardening P0 de Wazuh 4.14.10:** Rotación de credenciales internas, deshabilitación de `PasswordAuthentication` SSH y aseguramiento del puerto 1515 (`use_password=yes`).
  - *Cómo se verá en el CV al cerrarse:* `"Executed zero-downtime identity and transport hardening across Wazuh SIEM infrastructure, enforcing SSH key-only authentication and authenticated agent enrollment across ~100 endpoints."`
- [ ] **Migración de Configuración Manual de Linode a IaC (Git):**
  - *Cómo se verá en el CV al cerrarse:* `"Codified legacy manual SIEM host configurations into version-controlled Infrastructure as Code, eliminating configuration drift and reducing disaster recovery time."`
- [ ] **Triaje Automatizado vía API de Wazuh (`localhost:55000`) y Mejora de SCA (>51%):**
  - *Cómo se verá en el CV al cerrarse:* `"Engineered automated Python remediation and triage against the Wazuh REST API for ~99 endpoints, raising Security Configuration Assessment (SCA) compliance scores from 51% to [X]%."`

---

## 4. Brechas de Mercado Detectadas en Ofertas (Corrida 2026-11-16)

El análisis de las primeras **4 ofertas remotas reales** (*Rackspace, Zazz.io, Bluelight Consulting, DaCodes*) revela 3 patrones clave donde un pequeño ajuste multiplica tus probabilidades de entrevista:

1. **Terraform (Módulos + Remote State en S3) — Presente en 4/4 ofertas (100%):**
   - *Diagnóstico:* En casi todas las vacantes de DevSecOps y FinOps en AWS piden Terraform para aplicar guardrails de etiquetas (*tagging*) o políticas IAM.
   - *Acción recomendada:* Aprovechar la tarea P0 de tu backlog (migrar configuraciones manuales a IaC en Git) o crear un módulo limpio en tu repositorio que despliegue la arquitectura `GuardDuty -> EventBridge -> SNS -> incident.io` en Terraform. Así podrás defender Terraform en entrevistas usando un sistema que tú mismo ya diseñaste en producción.
2. **Mapeo de Controles Técnicos a Compliance (SOC 2) — Presente en 2/4 ofertas US Remote (*Zazz.io, Bluelight*):**
   - *Diagnóstico:* Las consultoras de EE.UU. buscan ingenieros que entiendan que **IAM Least Privilege**, **FIM en Wazuh** y **Retención de 365 días en OpenSearch** son evidencia directa de auditoría **SOC 2**.
   - *Acción aplicada hoy:* El agente `adaptador-cv` ya incorporó este lenguaje de cumplimiento (*Audit-ready compliance controls / 365d retention*) en tu CV para Zazz.io.
3. **Visibilidad de Costos en Kubernetes (Kubecost / OpenCost) — Frecuente en roles Senior FinOps (*Rackspace*):**
   - *Diagnóstico:* Ya lograste un ahorro real de **~$700 USD/mes en Amazon EKS**.
   - *Acción recomendada:* Familiarizarte conceptualmente con **OpenCost / Kubecost** y la especificación **FOCUS (FinOps Open Cost and Usage Specification)** para complementar tu dominio práctico de AWS CUR + DuckDB.
