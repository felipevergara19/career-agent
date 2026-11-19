---
tipo: cv
angulo: devsecops
idioma: en
base: false
generado: '2026-11-19'
---

# FELIPE VERGARA PEÑALOZA
**DevSecOps & Cloud FinOps Engineer (FOCP Certified) | AWS Multi-Account IAM, Cost Optimization (~$24k+/yr), GuardDuty & Incident Automation**
Santiago, Chile (100% Remote / Global Mobility — CLT / EST / CST) | Bilingual English (C1) & Spanish (Native)
[felipe.vergara19@gmail.com](mailto:felipe.vergara19@gmail.com) | +56 9 5254 8117 | [linkedin.com/in/felipevergarap](https://www.linkedin.com/in/felipevergarap) | [github.com/felipevergara19](https://github.com/felipevergara19)

---

## PROFESSIONAL SUMMARY
Bilingual (EN/ES C1) **DevSecOps & Cloud FinOps Engineer (FOCP Certified)** managing a **4-account AWS organization (~75 users)** with focus on cost optimization (**~$24,000+/year + $2,500/mo Savings Plans**), least-privilege IAM, event-driven incident automation (**CloudWatch, GuardDuty, EventBridge, SNS, incident.io**), and edge/email security (**Cloudflare WAF, AWS SES, SFTPGo/NLB**).

## CORE TECHNICAL SKILLS
- **AWS Cloud & DevSecOps:** AWS Organizations, IAM Identity Center, AWS IAM (Least Privilege, MFA), Amazon GuardDuty, KMS, Secrets Manager, CloudWatch, CloudTrail, EventBridge, SNS, VPC Endpoints, ECS/Fargate, ElastiCache, RDS, S3, NLB.
- **Cloud FinOps & Cost Management:** FinOps Certified Practitioner (FOCP), AWS Cost Explorer, Compute Savings Plans, Right-Sizing (ElastiCache, Logs, Fargate), NAT Traffic Optimization, EBS Hygiene.
- **SecOps, Edge & Incident Response:** incident.io, Cloudflare WAF, AWS WAF, AWS SES (DKIM 2048-bit), SFTPGo, Wazuh SIEM, Bitdefender EDR, Action1, Fleet (osquery), pfSense.
- **Automation, IaC & AI Engineering:** Python (Boto3), Bash, SQL, Terraform, Ansible, n8n, LLMs (GPT-4o, Gemini RAG Prototype), Linux.

## PROFESSIONAL EXPERIENCE

### **Colektia** — *DevSecOps & Cloud FinOps Engineer (May 2026 – Present) | Previously: Cybersecurity, AI & Automation Engineer (2024 – Apr 2026)*
*Santiago, Chile (100% Remote) | 2024 – Present*
- **Executed a ~$24,000+ USD/year AWS cost-reduction plan:** investigated a **+145.8% spend spike** (ECS +627%, NAT Gateway +107% at ~22 TB/mo), terminated **31 zombie ECS Fargate tasks** stuck in infinite loops via Cost Explorer/CloudWatch/CloudTrail, and deployed production **VPC Endpoints** (`ECR API`, `ECR DKR`, `S3 Gateway`, `Secrets Manager`, `CloudWatch Logs`).
- **Captured ~$2,500 USD/month in ongoing AWS savings (99.3% utilization)** by leading end-to-end Compute Savings Plans renewal across a 4-account AWS organization (~$34.8k/mo main account), and evaluated 3 AWS billing partners (*Pump, Blocks, Frust*) in English for leadership.
- **Governed 4 AWS accounts (~75 users)** via AWS Organizations, IAM Identity Center, AWS CLI, and Python (Boto3), authoring least-privilege IAM policies (DynamoDB, AWS Glue, SES, CodeBuild→EKS, mandatory MFA), RDS MySQL role separation, and SSL/PFX certificate management in Secrets Manager.
- **Engineered event-driven security & SRE alerting pipelines:** routed **Amazon GuardDuty → EventBridge → SNS (KMS) → incident.io** and built automated **SIP trunk monitoring** (`Terraform + Ansible + CloudWatch custom metric → SNS → incident.io` with `EventBridge Scheduler` maintenance windows), establishing an organization-wide alerting pattern.
- **Hardened email, edge (WAF), SFTPGo, and OAuth compliance:** rotated **AWS SES Easy DKIM (1024 → 2048-bit)** in Cloudflare (closing a Bitsight finding), configured Mailgun SPF/DKIM, audited **Cloudflare WAF vs. AWS WAF** (applying Transform Rules), operated **SFTPGo behind AWS NLB** (Proxy Protocol), and led **Google CASA (`gmail.send`)** and **Microsoft Graph (`Mail.Send`)** OAuth verification.
- **Cut CloudWatch Logs / FluentBit / Lambda costs by ~40%** (from 2,154 GB/mo via `CrashLoopBackOff` cleanup, noise filtering, and 30-day retention), **right-sized Amazon ElastiCache by −50%** (`r6g.xlarge → r6g.large`, zero evictions), removed orphaned **EBS volumes**, and diagnosed S3/Athena Data Lake and Amazon Bedrock cost drivers.
- **Operated corporate SecOps stack & investigations:** managed **Wazuh SIEM**, **Bitdefender (EDR/XDR)**, **Action1 (MDM/RMM)**, **Fleet (osquery)**, and **pfSense/pfBlockerNG**; investigated GuardDuty C&C/phishing alerts, defined triangulated patch audits (`Action1 + Wazuh + Fleet`), and ran **2 Ethical Phishing campaigns (~100 users each)**.

### **Trollbox Agency** — *Support & Security Escalation Specialist (Crypto Exchange)*
*100% Remote | 2021 – 2023*
- Delivered bilingual (EN/ES) technical operations and security support for a cryptocurrency exchange, escalating fraud vectors, triaging platform vulnerabilities, and enforcing account security compliance (2FA/MFA).

### **Freelance** — *Technical Translator & Localization Specialist (EN ↔ ES)*
*100% Remote | 2019 – 2023*
- Executed bilingual technical translation and software localization for digital products and distributed engineering teams.

## EDUCATION & CERTIFICATIONS
- **B.S. in Computer & Information Engineering (Ingeniería en Computación e Informática)** — Universidad Andrés Bello (UNAB) (Graduated May 2026)
- **Professional Degree in English–Spanish Translation & Interpreting** — Instituto Profesional EATRI (2015 – 2019)
- **Programming Analyst Diploma (Analista Programador)** — INACAP (2010 – 2014)
- **Certifications:** **FinOps Certified Practitioner (FOCP)** *(FinOps Foundation / Linux Foundation — Certified, Nov 2026)*, **Google Cybersecurity Certificate**, **Google Data Analytics Certificate**, **IBM AI Developer Certificate**
- **Languages:** **English (C1 Certified — Fluent in live technical & vendor negotiations)**, **Spanish (Native)**
