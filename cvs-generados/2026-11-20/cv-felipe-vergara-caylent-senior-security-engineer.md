---
tipo: cv
angulo: secops-siem
idioma: en
base: false
generado: '2026-11-20'
---

# FELIPE VERGARA PEÑALOZA
**Cloud Security & SecOps Engineer | AWS IAM, GuardDuty, Wazuh SIEM, Automated Incident Response (incident.io) & Email/Edge Security**
Santiago, Chile (100% Remote / Global Mobility — CLT / EST / CST) | Bilingual English (C1) & Spanish (Native)
[felipe.vergara19@gmail.com](mailto:felipe.vergara19@gmail.com) | +56 9 5254 8117 | [linkedin.com/in/felipevergarap](https://www.linkedin.com/in/felipevergarap) | [github.com/felipevergara19](https://github.com/felipevergara19)

---

## PROFESSIONAL SUMMARY
Bilingual (EN/ES C1) **Cloud Security & SecOps Engineer** with 2+ years of hands-on experience in multi-account AWS IAM governance (**4 accounts, ~75 users**), event-driven incident response, and enterprise SIEM/EDR operations. Engineered scalable alerting pipelines (**GuardDuty → EventBridge → SNS with KMS → incident.io**), hardened email/edge security (**AWS SES 2048-bit DKIM, Cloudflare WAF & Transform Rules, SFTPGo behind AWS NLB**), and operated **Wazuh SIEM, Bitdefender EDR, Action1, Fleet (osquery), and pfSense**.

## CORE TECHNICAL SKILLS
- **Cloud Security, SecOps & Edge:** Amazon GuardDuty, AWS IAM & IAM Identity Center (Least Privilege, MFA), AWS Organizations, KMS, Secrets Manager, Cloudflare WAF & Transform Rules, AWS WAF, AWS SES (Easy DKIM 2048-bit), Mailgun (SPF/DKIM), SFTPGo (AWS NLB + Proxy Protocol), OAuth Compliance (Google CASA / Microsoft Graph).
- **SIEM, EDR & Incident Automation:** Wazuh SIEM, Bitdefender (EDR/XDR), Action1 (MDM/RMM), Fleet (osquery), pfSense / pfBlockerNG, incident.io, EventBridge, SNS, CloudWatch, CloudTrail, Ethical Phishing & Patch Auditing.
- **Cloud FinOps & AWS Infrastructure:** FinOps Certified Practitioner (FOCP), AWS Cost Explorer, Compute Savings Plans, VPC Endpoints, ECS/Fargate, ElastiCache, RDS, Lambda, S3.
- **Automation & AI Engineering:** Python (Boto3), Bash, SQL, Terraform, Ansible, n8n, LLMs (GPT-4o, Gemini RAG Prototype), Linux.

## PROFESSIONAL EXPERIENCE

### **Colektia** — *DevSecOps & Cloud FinOps Engineer (May 2026 – Present) | Previously: Cybersecurity, AI & Automation Engineer (2024 – Apr 2026)*
*Santiago, Chile (100% Remote) | 2024 – Present*
- **Engineered event-driven security & SRE alerting pipelines:** routed **Amazon GuardDuty → EventBridge → SNS (KMS) → incident.io** and built automated **SIP trunk monitoring** (`Terraform + Ansible + CloudWatch custom metric → SNS → incident.io` with `EventBridge Scheduler` maintenance windows), establishing an organization-wide alerting pattern.
- **Governed 4 AWS accounts (~75 users)** via AWS Organizations, IAM Identity Center, AWS CLI, and Python (Boto3), authoring least-privilege IAM policies (DynamoDB, AWS Glue, SES, CodeBuild→EKS, mandatory MFA), RDS MySQL role separation, and SSL/PFX certificate management in Secrets Manager.
- **Hardened email, edge (WAF), SFTPGo, and OAuth compliance:** rotated **AWS SES Easy DKIM (1024 → 2048-bit)** in Cloudflare (closing a Bitsight finding), configured Mailgun SPF/DKIM, audited **Cloudflare WAF vs. AWS WAF** (applying Transform Rules), operated **SFTPGo behind AWS NLB** (Proxy Protocol), and led **Google CASA (`gmail.send`)** and **Microsoft Graph (`Mail.Send`)** OAuth verification.
- **Operated corporate SecOps stack & investigations:** managed **Wazuh SIEM**, **Bitdefender (EDR/XDR)**, **Action1 (MDM/RMM)**, **Fleet (osquery)**, and **pfSense/pfBlockerNG**; investigated GuardDuty C&C/phishing alerts, defined triangulated patch audits (`Action1 + Wazuh + Fleet`), and ran **2 Ethical Phishing campaigns (~100 users each)**.
- **Executed a ~$24,000+ USD/year AWS cost-reduction plan:** investigated a **+145.8% spend spike** (ECS +627%, NAT Gateway +107% at ~22 TB/mo), terminated **31 zombie ECS Fargate tasks** stuck in infinite loops via Cost Explorer/CloudWatch/CloudTrail, and deployed production **VPC Endpoints** (`ECR API`, `ECR DKR`, `S3 Gateway`, `Secrets Manager`, `CloudWatch Logs`).
- **Built a production AI Call QA system (`n8n + Python + GPT-4o`)** evaluating **~10,000 daily collection calls** into structured BI dashboards (replacing manual review), and developed an internal **Google Gemini RAG assistant prototype** grounded on corporate documentation.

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
