#!/usr/bin/env python3
"""
Ensamblador modular y determinista de CVs (0 tokens de LLM para ángulos estándar).
Toma los logros del Perfil Maestro (Impact Log) y ensambla un CV optimizado para ATS
reordenando el titular, resumen ejecutivo, skills y bullets de Colektia según el ángulo del rol.
Genera automáticamente el Markdown, HTML y PDF llamando a render_cv.py.
"""

import argparse
import datetime
import json
import os
import re
import subprocess
import sys
import yaml

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
RENDER_SCRIPT = os.path.join(ROOT, ".agents", "skills", "adaptador-cv", "scripts", "render_cv.py")

DATOS_PERSONALES = {
    "nombre": "FELIPE VERGARA PEÑALOZA",
    "ubicacion_en": "Santiago, Chile (100% Remote / Global Mobility — CLT / EST / CST) | Bilingual English (C1) & Spanish (Native)",
    "ubicacion_es": "Santiago, Chile (100% Remoto / Disponibilidad Global — CLT / EST / CST) | Bilingüe Inglés (C1) y Español (Nativo)",
    "contacto": "[felipe.vergara19@gmail.com](mailto:felipe.vergara19@gmail.com) | +56 9 5254 8117 | [linkedin.com/in/felipevergarap](https://www.linkedin.com/in/felipevergarap) | [github.com/felipevergara19](https://github.com/felipevergara19)"
}

TITULARES = {
    "finops": {
        "en": "Cloud FinOps & AWS Cost Optimization Engineer | FinOps Practitioner (FOCP) & Cloud Automation",
        "es": "Ingeniero Cloud FinOps & Optimización de Costos AWS | FinOps Practitioner (FOCP) y Automatización"
    },
    "secops-siem": {
        "en": "Cloud Security & SecOps Engineer | AWS IAM Governance, SIEM (Wazuh 4.14.x) & Incident Automation",
        "es": "Ingeniero de Ciberseguridad Cloud & SecOps | Gobernanza AWS IAM, SIEM (Wazuh) y Automatización"
    },
    "ai-automation": {
        "en": "AI Automation & Cloud Operations Engineer | Python, LLMs, REST APIs & AWS Event-Driven Workflows",
        "es": "Ingeniero de Automatización con IA & CloudOps | Python, LLMs, APIs y Flujos Event-Driven en AWS"
    },
    "devsecops": {
        "en": "DevSecOps & Cloud Platform Engineer | AWS Infrastructure, IAM Governance, Terraform & FinOps",
        "es": "Ingeniero DevSecOps & Cloud Platform | Infraestructura AWS, Gobernanza IAM, Terraform y FinOps"
    },
    "base": {
        "en": "Cloud FinOps & DevSecOps Engineer | AWS Cost Optimization, IAM & Automation (Python / AI)",
        "es": "Ingeniero Cloud FinOps & DevSecOps | Optimización de Costos AWS, IAM y Automatización (Python / IA)"
    }
}

SUMMARIES = {
    "finops": {
        "en": "Bilingual (EN/ES C1) **Cloud FinOps & AWS Cost Optimization Engineer** and **FinOps Certified Practitioner (FOCP)** specializing in cloud spend transparency, commitment management, and operational automation. Proven track record eliminating infrastructure waste in AWS (**~50% cost cut in Amazon ElastiCache**, **~$700 USD/month saved in Amazon EKS**, and **$2,500 USD/month captured via AWS Savings Plans** at 99.3% utilization). Engineered zero-cost local FinOps analytics pipelines over **AWS CUR** using **DuckDB** and Python. Experienced in cross-functional alignment translating cloud billing data into engineering action.",
        "es": "Ingeniero Bilingüe (EN/ES C1) **Cloud FinOps & Optimización de Costos AWS** y **FinOps Certified Practitioner (FOCP)** especializado en visibilidad de costos, gestión de compromisos y automatización operativa. Historial comprobado reduciendo gasto cloud en AWS (**~50% de reducción en Amazon ElastiCache**, **~$700 USD/mes de ahorro en Amazon EKS**, y **$2,500 USD/mes capturados en AWS Savings Plans** con 99.3% de utilización). Diseñé pipelines locales a costo computacional $0 sobre **AWS CUR** usando **DuckDB** y Python."
    },
    "secops-siem": {
        "en": "Bilingual (EN/ES C1) **Cloud Security & SecOps Engineer** with 2+ years of hands-on experience in AWS IAM governance, event-driven incident detection, and enterprise SIEM operations. Engineered an automated incident response pipeline integrating **Amazon GuardDuty, CloudWatch Alarms, EventBridge, and SNS with incident.io and Slack**. Led security hardening of **Wazuh 4.14.10 SIEM and OpenSearch**, mitigating cryptomining infections, optimizing ISM log lifecycle policies, and enforcing least-privilege IAM policies across multi-account AWS organizations.",
        "es": "Ingeniero Bilingüe (EN/ES C1) de **Seguridad Cloud & SecOps** con 2+ años de experiencia práctica en gobernanza de identidades AWS IAM, detección event-driven de incidentes y administración de SIEM. Construí la arquitectura de respuesta a incidentes integrando **Amazon GuardDuty, CloudWatch, EventBridge y SNS hacia incident.io y Slack**. Lideré el hardening de **Wazuh 4.14.10 SIEM y OpenSearch**, erradicando malware de criptominería y aplicando políticas de mínimo privilegio."
    },
    "ai-automation": {
        "en": "Bilingual (EN/ES C1) **AI Automation & Cloud Operations Engineer** specializing in developing scalable backend workflows, LLM orchestration, and cloud automation. Designed and deployed an automated LLM quality evaluation pipeline in Python processing ~10,000 daily calls into business intelligence metrics, and built an internal Slack RAG assistant with Gemini. Experienced with AWS serverless services (Lambda, EventBridge, CloudWatch), REST APIs, webhooks, and n8n workflow engineering.",
        "es": "Ingeniero Bilingüe (EN/ES C1) de **Automatización con IA & Operaciones Cloud** especializado en flujos backend, orquestación de LLMs y automatización sobre AWS. Diseñé e implementé en producción un sistema automatizado de evaluación de calidad con Python y LLMs procesando ~10,000 llamadas diarias hacia dashboards de BI, junto a un asistente interno RAG en Slack con Gemini."
    },
    "devsecops": {
        "en": "Bilingual (EN/ES C1) **DevSecOps & Cloud Engineer** specializing in AWS infrastructure management, cloud cost efficiency (FinOps), identity governance (IAM), and automated event-driven operations. Track record managing AWS workloads (EKS, ElastiCache, ECS/Fargate, Lambda, RDS), deploying VPC Endpoints to eliminate NAT traffic waste, provisioning infrastructure as code with Terraform, and automating alerts from GuardDuty and CloudWatch through incident.io.",
        "es": "Ingeniero Bilingüe (EN/ES C1) **DevSecOps & Cloud Engineer** especializado en infraestructura AWS, eficiencia financiera cloud (FinOps), gobernanza IAM y operaciones automatizadas event-driven. Experiencia gestionando cargas de trabajo en AWS (EKS, ElastiCache, ECS/Fargate, Lambda, RDS), desplegando VPC Endpoints para reducir costos de NAT Gateway y aprovisionando infraestructura como código con Terraform."
    },
    "base": {
        "en": "Bilingual (EN/ES C1) **Cloud FinOps & DevSecOps Engineer** specializing in AWS cost optimization, identity governance (IAM), event-driven observability, and AI-powered operational automation. Proven track record reducing cloud infrastructure spend (**~50% reduction in Amazon ElastiCache**, **~$700 USD/month saved in Amazon EKS**, and NAT traffic reduction via **VPC Endpoints**) and engineering zero-cost local FinOps analytics pipelines over **AWS CUR** using **DuckDB** and Python.",
        "es": "Ingeniero Bilingüe (EN/ES C1) **Cloud FinOps & DevSecOps Engineer** especializado en optimización de costos AWS, gobierno de identidades IAM, observabilidad event-driven y automatización operativa con IA. Historial comprobado reduciendo gasto cloud (**~50% en Amazon ElastiCache**, **~$700 USD/mes en Amazon EKS** y reducción de tráfico NAT mediante **VPC Endpoints**) y diseñando pipelines de análisis FinOps sobre **AWS CUR** con **DuckDB** local."
    }
}

BULLETS_COLEKTIA = {
    "elasticache": {
        "en": "- **Cut Amazon ElastiCache costs by ~50%** via node right-sizing after correlating real CPU/memory utilization telemetry with zero performance degradation.",
        "es": "- **Reduje los costos de Amazon ElastiCache en un ~50%** mediante *right-sizing* de nodos tras correlacionar métricas de CPU y memoria sin degradar el rendimiento."
    },
    "eks_savings": {
        "en": "- **Identified and captured ~$700 USD/month (~$8,400 USD/year) in Amazon EKS savings** by correlating **Cost Explorer, CloudWatch Container Insights, and CloudTrail**, auditing oversized pods/node pools, and tuning Kubernetes autoscaling parameters.",
        "es": "- **Capturé ~$700 USD/mes (~$8,400 USD/año) de ahorro en Amazon EKS** correlacionando **Cost Explorer, CloudWatch Container Insights y CloudTrail**, auditando pods sobredimensionados y ajustando autoescalado."
    },
    "cur_duckdb_savingsplans": {
        "en": "- **Engineered a $0-compute local FinOps analytics workflow** to audit **AWS CUR** files stored in S3 using local **DuckDB (`httpfs`)** and partition pruning; modeled historical spend to recommend an **AWS Savings Plan ($2,500 USD/month)** achieving 99.3% sustained utilization.",
        "es": "- **Diseñé un workflow FinOps local a costo de cómputo $0** para auditar **AWS CUR** en S3 con **DuckDB (`httpfs`)** y modelé el consumo histórico para estructurar un **AWS Savings Plan ($2,500 USD/mes)** con 99.3% de utilización sostenida."
    },
    "vpc_endpoints_logging": {
        "en": "- **Reduced AWS networking and logging expenditure** by deploying **VPC Endpoints** to cut NAT Gateway traffic costs and optimizing **AWS Lambda** log ingestion and **CloudWatch** retention policies (~40% log volume reduction).",
        "es": "- **Reduje el gasto en redes y logs en AWS** implementando **VPC Endpoints** para recortar tráfico de NAT Gateway y optimizando la retención en **CloudWatch** y logs de **AWS Lambda** (~40% de reducción en volumen)."
    },
    "incident_response": {
        "en": "- **Built an end-to-end event-driven incident response architecture** routing Amazon CloudWatch Alarms and Amazon GuardDuty security findings via EventBridge and SNS into **incident.io** (with automated incident triage, Slack on-call alerts, and Airtable sync for postmortems).",
        "es": "- **Construí la arquitectura de respuesta a incidentes event-driven** ruteando alarmas de CloudWatch y hallazgos de GuardDuty vía EventBridge y SNS hacia **incident.io** (con triaje automático, alertas en Slack y sincronización a Airtable)."
    },
    "iam_governance": {
        "en": "- **Enforced least-privilege AWS IAM governance** via AWS CLI and Python (Boto3), auditing and tuning ARN/prefix-scoped policies, KMS key policies, and temporary STS cross-account credentials.",
        "es": "- **Implementé gobernanza IAM de mínimo privilegio en AWS** mediante AWS CLI y Python (Boto3), auditando políticas por prefijos ARN, controles de cifrado KMS y credenciales temporales STS."
    },
    "wazuh_siem": {
        "en": "- **Led SIEM/SecOps administration and incident remediation:** managed **Wazuh 4.14.10**, **Bitdefender (EDR/XDR)**, Action1, and Fleet; eradicated cryptomining malware (*devil-miner*), configured OpenSearch ISM policies, and reduced disk saturation from **~111 GB to ~30%** via rsyslog filtering and logrotate.",
        "es": "- **Lideré la administración de SIEM/SecOps y remediación de incidentes:** operé **Wazuh 4.14.10**, **Bitdefender (EDR)**, Action1 y Fleet; erradiqué malware de criptominería (*devil-miner*), configuré políticas ISM en OpenSearch y reduje saturación de disco de **~111 GB a ~30%**."
    },
    "ai_automation": {
        "en": "- **Developed production AI automation pipelines** including a quality assurance evaluation system using Python and LLMs processing ~10,000 daily calls into BI dashboards, along with an internal Slack RAG assistant (Gemini).",
        "es": "- **Desarrollé sistemas de automatización con IA en producción**, incluyendo un evaluador de calidad con Python y LLMs procesando ~10,000 llamadas diarias hacia dashboards de BI y un asistente RAG interno en Slack (Gemini)."
    },
    "terraform_iac": {
        "en": "- **Provisioned cloud and VoIP infrastructure as code with Terraform** (telephony servers, networking and monitoring) and automated business workflows via REST APIs and Webhooks.",
        "es": "- **Aprovisioné infraestructura cloud y de telefonía como código con Terraform** (servidores, redes y monitoreo) y automaticé flujos de integración mediante APIs REST y Webhooks."
    }
}

ORDEN_BULLETS = {
    "finops": ["cur_duckdb_savingsplans", "elasticache", "eks_savings", "vpc_endpoints_logging", "incident_response", "ai_automation"],
    "secops-siem": ["wazuh_siem", "incident_response", "iam_governance", "vpc_endpoints_logging", "terraform_iac", "cur_duckdb_savingsplans"],
    "ai-automation": ["ai_automation", "incident_response", "terraform_iac", "vpc_endpoints_logging", "cur_duckdb_savingsplans", "elasticache"],
    "devsecops": ["incident_response", "iam_governance", "elasticache", "eks_savings", "vpc_endpoints_logging", "terraform_iac", "wazuh_siem"],
    "base": ["elasticache", "eks_savings", "cur_duckdb_savingsplans", "vpc_endpoints_logging", "incident_response", "iam_governance", "wazuh_siem"]
}


def ensamblar_cv(angulo="finops", idioma="en", custom_headline=None, custom_summary=None, custom_bullets=None):
    angulo = angulo.lower() if angulo in TITULARES else "finops"
    idioma = idioma.lower() if idioma in ["en", "es"] else "en"

    titular = custom_headline or TITULARES[angulo][idioma]
    summary = custom_summary or SUMMARIES[angulo][idioma]
    
    bullets_keys = custom_bullets or ORDEN_BULLETS[angulo]
    bullets_md = "\n".join(BULLETS_COLEKTIA[k][idioma] for k in bullets_keys if k in BULLETS_COLEKTIA)

    # Core Skills reordenados según ángulo
    if angulo == "finops":
        skills_p1 = "**Cloud FinOps & Cost Management:** AWS Cost and Usage Report (CUR), DuckDB (`httpfs`), AWS Cost Explorer, CloudTrail Cost Correlation, Right-Sizing (EKS, ElastiCache, Lambda), VPC Endpoints (NAT Cost Reduction), Savings Plans & Reserved Instances, S3 Lifecycle Policies, Showback/Chargeback, Cloud TCO Analysis, FinOps for AI."
        skills_p2 = "**AWS Cloud & Security (DevSecOps):** AWS IAM (Least Privilege, ARN/Prefix Scoping, KMS, STS), Amazon GuardDuty, CloudWatch, Container Insights, EventBridge, SNS, Lambda, EKS, ECS/Fargate, ElastiCache, RDS, DynamoDB, S3, Secrets Manager, VPC."
        skills_p3 = "**Automation, IaC & AI Engineering:** Terraform, Docker, Python (Boto3, CLI Automation, Data Pipelines), SQL, Bash, GitHub Actions, REST APIs, Webhooks, LLMs (Gemini, Claude, GPT-4o, Internal RAG Assistants)."
        skills_p4 = "**SIEM & Observability:** Wazuh SIEM (4.14.x), OpenSearch, Bitdefender (EDR), incident.io, Prometheus, Grafana, FluentBit, Linux Security (UFW, rsyslog, logrotate)."
    elif angulo == "secops-siem":
        skills_p1 = "**SIEM, Observability & Endpoint Security:** Wazuh SIEM (4.14.x Manager/Indexer/Dashboard/Agents, Custom Rules, FIM), OpenSearch (ISM Policies), Bitdefender (EDR/XDR), Action1, Fleet, incident.io, Linux Security (UFW, SSH Hardening, rsyslog, logrotate), Prometheus, Grafana."
        skills_p2 = "**AWS Cloud & Security (DevSecOps):** AWS IAM (Least Privilege, ARN/Prefix Scoping, KMS, STS), Amazon GuardDuty, CloudWatch, EventBridge, SNS, Lambda, Secrets Manager, VPC Endpoints, EKS, ECS, S3."
        skills_p3 = "**Cloud FinOps & Cost Management:** AWS Cost Explorer, DuckDB, CloudTrail Correlation, Right-Sizing, Savings Plans, Showback/Chargeback."
        skills_p4 = "**Automation, IaC & AI Engineering:** Terraform, Docker, Python (Boto3), SQL, Bash, GitHub Actions, REST APIs, LLMs (Internal Security RAG)."
    elif angulo == "ai-automation":
        skills_p1 = "**AI Engineering & Automation:** Python (Boto3, Async, Data Pipelines), LLMs (Claude, GPT-4o, Gemini), RAG Architecture (Embeddings, Vector Search), n8n, REST APIs, Webhooks, EventBridge Automation, Prompt Engineering."
        skills_p2 = "**AWS Cloud Infrastructure:** AWS Lambda, CloudWatch, EventBridge, SNS, S3, ECS/Fargate, ElastiCache, RDS, DynamoDB, VPC, IAM."
        skills_p3 = "**Cloud FinOps & Cost Optimization:** FinOps for AI, AWS Cost Explorer, DuckDB, Right-Sizing, Savings Plans."
        skills_p4 = "**Observability & Security:** incident.io, Wazuh SIEM, Linux, GitHub Actions, Docker, Terraform."
    else:
        skills_p1 = "**Cloud FinOps & Cost Management:** AWS Cost and Usage Report (CUR), DuckDB (`httpfs`), AWS Cost Explorer, CloudTrail Cost Correlation, Right-Sizing (EKS, ElastiCache, Lambda), VPC Endpoints, Savings Plans, Showback/Chargeback."
        skills_p2 = "**AWS Cloud & Security (DevSecOps):** AWS IAM (Least Privilege, KMS, STS), Amazon GuardDuty, CloudWatch, Container Insights, EventBridge, SNS, Lambda, EKS, ECS/Fargate, ElastiCache, RDS, S3, VPC."
        skills_p3 = "**SIEM, Observability & Endpoint Security:** Wazuh SIEM (4.14.x), OpenSearch (ISM Policies), Bitdefender (EDR), incident.io, Linux Security."
        skills_p4 = "**Automation, IaC & AI Engineering:** Terraform, Docker, Python (Boto3), SQL, Bash, GitHub Actions, REST APIs, LLMs (RAG Workflows)."

    hoy = datetime.date.today().strftime("%Y-%m-%d")

    if idioma == "en":
        exp_header = "## PROFESSIONAL EXPERIENCE"
        role_header = "### **Colektia** — *DevSecOps & Cloud FinOps Engineer*"
        role_sub = "*Santiago, Chile (100% Remote) | 2024 – Present*"
        trollbox_title = "### **Trollbox Agency** — *Support & Security Escalation Specialist (Crypto Exchange)*"
        trollbox_sub = "*100% Remote | 2021 – 2023*"
        trollbox_bullet = "- Delivered bilingual (EN/ES) technical operations and security support for a cryptocurrency exchange, escalating fraud vectors, triaging platform vulnerabilities, and enforcing account security compliance (2FA/MFA)."
        freelance_title = "### **Freelance** — *Technical Translator & Localization Specialist (EN ↔ ES)*"
        freelance_sub = "*100% Remote | 2019 – 2023*"
        freelance_bullet = "- Executed bilingual technical translation and software localization for digital products and distributed engineering teams."
        edu_header = "## EDUCATION & CERTIFICATIONS"
        edu_1 = "- **B.S. in Computer & Information Engineering (Ingeniería en Computación e Informática)** — Universidad Andrés Bello (UNAB) (2023 – 2026)"
        edu_2 = "- **B.A. in English–Spanish Translation & Interpreting** — Instituto Profesional EATRI (2015 – 2019)"
        edu_3 = "- **Programming Analyst Diploma (Analista Programador)** — INACAP (2010 – 2014)"
        certs = "- **Certifications:** **FinOps Certified Practitioner (FOCP)** *(FinOps Foundation — Certified, Nov 2026)*, **Google Cybersecurity Certificate**, **Google Data Analytics Certificate**, **IBM AI Developer Certificate** | **AWS Certified Solutions Architect – Associate (SAA-C03)** *(In Progress Q1 2027)*"
        langs = "- **Languages:** **English (C1 Certified — Fluent in live technical & vendor negotiations)**, **Spanish (Native)**"
        sec_skills = "## CORE TECHNICAL SKILLS"
        sec_summary = "## PROFESSIONAL SUMMARY"
    else:
        exp_header = "## EXPERIENCIA PROFESIONAL"
        role_header = "### **Colektia** — *Ingeniero DevSecOps & Cloud FinOps*"
        role_sub = "*Santiago, Chile (100% Remoto) | 2024 – Presente*"
        trollbox_title = "### **Trollbox Agency** — *Especialista de Soporte & Escalamiento de Seguridad (Crypto)*"
        trollbox_sub = "*100% Remoto | 2021 – 2023*"
        trollbox_bullet = "- Soporte técnico bilingüe (EN/ES) y operaciones de seguridad para exchange de criptomonedas, mitigando vectores de fraude y aplicando controles de acceso y autenticación (2FA/MFA)."
        freelance_title = "### **Freelance** — *Traductor Técnico & Especialista en Localización (EN ↔ ES)*"
        freelance_sub = "*100% Remoto | 2019 – 2023*"
        freelance_bullet = "- Traducción técnica bilingüe y localización de software para productos digitales y equipos de ingeniería distribuidos."
        edu_header = "## EDUCACIÓN & CERTIFICACIONES"
        edu_1 = "- **Ingeniería en Computación e Informática** — Universidad Andrés Bello (UNAB) (2023 – 2026)"
        edu_2 = "- **Traducción e Interpretación Inglés–Español** — Instituto Profesional EATRI (2015 – 2019)"
        edu_3 = "- **Analista Programador** — INACAP (2010 – 2014)"
        certs = "- **Certificaciones:** **FinOps Certified Practitioner (FOCP)** *(FinOps Foundation — Certificado, Nov 2026)*, **Google Cybersecurity Certificate**, **Google Data Analytics Certificate**, **IBM AI Developer Certificate** | **AWS Certified Solutions Architect – Associate (SAA-C03)** *(En preparación Q1 2027)*"
        langs = "- **Idiomas:** **Inglés (C1 Certificado — Negociaciones técnicas fluidas)**, **Español (Nativo)**"
        sec_skills = "## COMPETENCIAS TÉCNICAS PRINCIPALES"
        sec_summary = "## RESUMEN PROFESIONAL"

    ubicacion = DATOS_PERSONALES["ubicacion_en"] if idioma == "en" else DATOS_PERSONALES["ubicacion_es"]

    md_content = f"""---
tipo: cv
angulo: {angulo}
idioma: {idioma}
base: false
generado: '{hoy}'
---

# {DATOS_PERSONALES['nombre']}
**{titular}**
{ubicacion}
{DATOS_PERSONALES['contacto']}

---

{sec_summary}
{summary}

{sec_skills}
- {skills_p1}
- {skills_p2}
- {skills_p3}
- {skills_p4}

{exp_header}

{role_header}
{role_sub}
{bullets_md}

{trollbox_title}
{trollbox_sub}
{trollbox_bullet}

{freelance_title}
{freelance_sub}
{freelance_bullet}

{edu_header}
{edu_1}
{edu_2}
{edu_3}
{certs}
{langs}
"""
    return md_content


def main():
    parser = argparse.ArgumentParser(description="Ensamblador modular y determinista de CVs.")
    parser.add_argument("--oferta", help="ID o ruta del archivo de la oferta (ej. 2026-11-19--vtex-...)")
    parser.add_argument("--angulo", choices=["finops", "secops-siem", "ai-automation", "devsecops", "base"], default="finops")
    parser.add_argument("--idioma", choices=["en", "es"], default="en")
    parser.add_argument("--headline", help="Titular personalizado")
    parser.add_argument("--summary", help="Resumen ejecutivo personalizado")
    parser.add_argument("--output", help="Ruta del archivo Markdown de salida")
    parser.add_argument("--render", action="store_true", default=True, help="Renderizar HTML y PDF inmediatamente con render_cv.py")
    parser.add_argument("--dry-run", action="store_true")

    args = parser.parse_args()

    angulo = args.angulo
    idioma = args.idioma
    slug_oferta = "felipe-vergara"

    # Si se pasa una oferta, leer su frontmatter
    if args.oferta:
        oferta_path = args.oferta
        if not os.path.exists(oferta_path):
            # Resolver ID o legacy_id vía estado.py listar --json
            res = subprocess.run([sys.executable, "scripts/estado.py", "listar", "--json"], capture_output=True, text=True, cwd=ROOT)
            if res.returncode == 0 and res.stdout.strip():
                for o in json.loads(res.stdout):
                    if args.oferta in (o.get("id"), o.get("legacy_id"), o.get("archivo")):
                        oferta_path = os.path.join(ROOT, o["archivo"])
                        break

        if os.path.exists(oferta_path):
            with open(oferta_path, "r", encoding="utf-8") as f:
                parts = f.read().split("---", 2)
                if len(parts) >= 3:
                    data = yaml.safe_load(parts[1]) or {}
                    angulo = data.get("angulo") or angulo
                    idioma_str = str(data.get("idioma", "")).lower()
                    idioma = "es" if "español" in idioma_str and "inglés" not in idioma_str else "en"
                    # slug de oferta
                    basename = os.path.basename(oferta_path).replace(".md", "")
                    slug_oferta = f"felipe-vergara-{basename}"

    hoy = datetime.date.today().strftime("%Y-%m-%d")
    out_dir = os.path.join(ROOT, "cvs-generados", hoy)
    os.makedirs(out_dir, exist_ok=True)

    out_file = args.output or os.path.join(out_dir, f"cv-{slug_oferta}.md")

    cv_md = ensamblar_cv(
        angulo=angulo,
        idioma=idioma,
        custom_headline=args.headline,
        custom_summary=args.summary
    )

    if args.dry_run:
        print(f"[DRY-RUN] Se generaría CV en: {out_file} (Ángulo: {angulo}, Idioma: {idioma})")
        print("\n" + cv_md[:350] + "\n...")
        return

    with open(out_file, "w", encoding="utf-8") as f:
        f.write(cv_md)
    print(f"✓ CV ensamblado en Markdown (0 tokens): {out_file}")

    # Renderizar a HTML y PDF
    if args.render and os.path.exists(RENDER_SCRIPT):
        print(f"⚙ Renderizando HTML y PDF con render_cv.py...")
        res = subprocess.run([sys.executable, RENDER_SCRIPT, out_file], cwd=ROOT)
        if res.returncode == 0:
            print(f"✓ HTML y PDF generados correctamente.")
        else:
            print(f"⚠ Aviso: Falló renderizado de PDF (puede requerir Chrome/Chromium).")

    # Si se especificó oferta, asociar CV con estado.py mover
    if args.oferta:
        rel_cv = os.path.relpath(out_file, ROOT)
        print(f"⚙ Vinculando CV a oferta con estado.py mover...")
        subprocess.run([sys.executable, "scripts/estado.py", "mover", args.oferta, "cv_generado", "--cv", rel_cv], cwd=ROOT)


if __name__ == "__main__":
    main()
