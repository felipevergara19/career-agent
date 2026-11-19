---
tipo: cv
angulo: base
idioma: en
base: true
generado: '2026-11-16'
---

# FELIPE VERGARA PEÑALOZA
**Cloud FinOps & DevSecOps Engineer | AWS Cost Optimization, IAM & Automation (Python / AI)**
Santiago, Chile (100% Remote / Global Mobility — CLT / EST / CST) | Bilingual English (C1) & Spanish (Native)
[felipe.vergara19@gmail.com](mailto:felipe.vergara19@gmail.com) | +56 9 5254 8117 | [linkedin.com/in/felipevergarap](https://www.linkedin.com/in/felipevergarap) | [github.com/felipevergara19](https://github.com/felipevergara19)

---

## PROFESSIONAL SUMMARY
Bilingual (EN/ES C1) **Cloud FinOps & DevSecOps Engineer** specializing in AWS cost optimization, identity governance (IAM), event-driven observability, and AI-powered operational automation. Proven track record reducing cloud infrastructure spend (**~50% reduction in Amazon ElastiCache**, **~$700 USD/month saved in Amazon EKS**, and NAT traffic reduction via **VPC Endpoints**) and engineering zero-cost local FinOps analytics pipelines over **AWS CUR** using **DuckDB** and Python. Experienced in designing automated incident response architectures (CloudWatch, GuardDuty, EventBridge, SNS, incident.io), hardening SIEM/EDR platforms (Wazuh, OpenSearch, Bitdefender), and building LLM/RAG workflows.

## CORE TECHNICAL SKILLS
- **Cloud FinOps & Cost Management:** AWS Cost and Usage Report (CUR), DuckDB (`httpfs`), AWS Cost Explorer, CloudTrail Cost Correlation, Right-Sizing (EKS, ElastiCache, Lambda), VPC Endpoints (NAT Cost Reduction), Savings Plans & Reserved Instances, S3 Lifecycle Policies, Showback/Chargeback, Cloud TCO Analysis, FinOps for AI.
- **AWS Cloud & Security (DevSecOps):** AWS IAM (Least Privilege, ARN/Prefix Scoping, Bucket vs. Identity Policies, KMS, STS), Amazon GuardDuty, CloudWatch, Container Insights, EventBridge, SNS, Lambda, EKS, ECS/Fargate, ElastiCache, RDS, DynamoDB, S3, Secrets Manager, ECR, SES, VPC, WorkSpaces.
- **SIEM, Observability & Endpoint Security:** Wazuh SIEM (4.14.x Manager/Indexer/Dashboard/Agents, Custom Rules, FIM), OpenSearch (ISM Policies), Bitdefender (EDR/XDR), Action1 (MDM), Fleet, Prometheus, Grafana, FluentBit, Trivy, incident.io, Linux Security (UFW, SSH Hardening, rsyslog, logrotate).
- **Automation, IaC & AI Engineering:** Terraform, Docker, Python (Boto3, CLI Automation, Data Pipelines), SQL, Bash, GitHub Actions, n8n, REST APIs, Webhooks, LLMs (GPT-4o, Gemini, Claude, Internal RAG Assistants, Reusable Agentic `SKILL.md` Workflows).

## PROFESSIONAL EXPERIENCE

### **Colektia** — *DevSecOps & Cloud FinOps Engineer*
*Santiago, Chile (100% Remote) | 2024 – Present*
- **Cut Amazon ElastiCache costs by ~50%** via node right-sizing after correlating real CPU/memory utilization telemetry with zero performance degradation.
- **Identified and captured ~$700 USD/month (~$8,400 USD/year) in Amazon EKS savings** by correlating **Cost Explorer, CloudWatch Container Insights, and CloudTrail**, auditing oversized pods/node pools, and tuning Kubernetes autoscaling parameters.
- **Reduced AWS networking and logging expenditure** by deploying **VPC Endpoints** to cut NAT Gateway traffic costs and optimizing **AWS Lambda** log ingestion and **CloudWatch** retention policies.
- **Engineered a $0-compute local FinOps analytics workflow** to audit **AWS CUR** files stored in S3 using local **DuckDB (`httpfs`)** and strict partition pruning, and contributed to the analysis behind a **3-year AWS Savings Plan** in coordination with the provider.
- **Built an end-to-end event-driven incident response architecture** routing Amazon CloudWatch Alarms and Amazon GuardDuty security findings via EventBridge and SNS into **incident.io** (with automated incident open/close, Slack alerting, and Webhook/REST API sync to Airtable for postmortem reporting), adopted across engineering teams.
- **Enforced least-privilege AWS IAM governance** via AWS CLI and Python (Boto3), creating roles and tuning ARN/prefix-scoped policies, KMS decryption controls, and temporary STS credentials.
- **Led SIEM/SecOps administration and critical incident remediation:** managed **Wazuh 4.14.10**, **Bitdefender (EDR/XDR)**, Action1, and Fleet; eradicated persistent cryptomining malware (*devil-miner*), applied OpenSearch ISM policies (30d hot / 365d closed), and cut disk saturation from **~111 GB to ~30%** via `rsyslog` pre-filtering and `logrotate`.
- **Provisioned cloud and VoIP infrastructure as code with Terraform** (SIP telephony server and monitoring) and built AI automation pipelines with **n8n, Python, GPT-4o, and an internal Slack RAG assistant (Gemini)**.

### **Trollbox Agency** — *Support & Security Escalation Specialist (Crypto Exchange)*
*100% Remote | 2021 – 2023*
- Delivered bilingual (EN/ES) technical operations and security support for a cryptocurrency exchange, escalating fraud vectors, triaging platform vulnerabilities, and enforcing account security compliance (2FA/MFA).

### **Freelance** — *Technical Translator & Localization Specialist (EN ↔ ES)*
*100% Remote | 2019 – 2023*
- Executed bilingual technical translation and software localization for digital products and distributed engineering teams.

## EDUCATION & CERTIFICATIONS
- **B.S. in Computer & Information Engineering (Ingeniería en Computación e Informática)** — Universidad Andrés Bello (UNAB) (2023 – 2026)
- **B.A. in English–Spanish Translation & Interpreting** — Instituto Profesional EATRI (2015 – 2019)
- **Programming Analyst Diploma (Analista Programador)** — INACAP (2010 – 2014)
- **Certifications:** **FinOps Certified Practitioner (FOCP)** *(FinOps Foundation — Certified, Nov 2026)*, **Google Cybersecurity Certificate**, **Google Data Analytics Certificate**, **IBM AI Developer Certificate** | **AWS Certified Solutions Architect – Associate (SAA-C03)** *(In Progress Q1 2027)*
- **Languages:** **English (C1 Certified — Fluent in live technical & vendor negotiations)**, **Spanish (Native)**
