---
tipo: cv
angulo: devsecops
idioma: en
base: false
generado: '2026-11-18'
---

# FELIPE VERGARA PEÑALOZA
**Cloud DevOps & SecOps Engineer | AWS, Linux, Python, Bash, Docker, Ansible & Wazuh SIEM/OpenSearch**
Santiago, Chile (100% Remote / Work from Anywhere — CLT / EST / UTC-3) | Bilingual English (C1) & Spanish (Native)
[felipe.vergara19@gmail.com](mailto:felipe.vergara19@gmail.com) | +56 9 5254 8117 | [linkedin.com/in/felipevergarap](https://www.linkedin.com/in/felipevergarap) | [github.com/felipevergara19](https://github.com/felipevergara19)

---

## PROFESSIONAL SUMMARY
Bilingual (EN/ES C1) **Cloud DevOps & SecOps Engineer** with hands-on production experience operating **AWS cloud infrastructure**, **Linux environments**, **Python & Bash automation**, **Docker/containerized workloads**, and **Wazuh SIEM/XDR + OpenSearch/Elasticsearch**. Proven track record building scalable **monitoring, alerting, and automated incident response systems** (`Terraform + Ansible + CloudWatch + EventBridge + SNS → incident.io`), troubleshooting high-impact container and networking incidents on AWS (ECS Fargate, ECR, EKS, VPC Endpoints), and administering/hardening **Wazuh 4.14.10 + OpenSearch** in production (cutting disk saturation from **~111 GB down to ~30%**). Combines deep IT security fundamentals with **FinOps Certified Practitioner (FOCP)** cloud efficiency discipline to keep cloud services reliable, secure, and cost-effective.

## CORE TECHNICAL SKILLS
- **AWS Cloud & Networking:** AWS Organizations (4-Account Governance, ~75 Users), IAM & IAM Identity Center, EC2, EKS (IAM, Pod/Log Troubleshooting), ECS/Fargate, ECR, VPC & VPC Endpoints (`ECR API/DKR`, `S3`, `Secrets Manager`, `CloudWatch Logs`), NLB (Proxy Protocol), CloudWatch, EventBridge, SNS, GuardDuty, S3, Lambda, ElastiCache, EBS, RDS (MySQL), Secrets Manager, KMS, SES, CloudTrail.
- **Linux, Containers & Orchestration:** Linux Server Administration & Hardening (`systemd` timers, `rsyslog`, `logrotate`, UFW, SSH, OpenSSL), Docker, Kubernetes (Amazon EKS operational troubleshooting), **Ansible**, **Terraform**, **Git & GitHub**.
- **Scripting, Automation & Monitoring/Alerting:** **Python** (Boto3, REST APIs, Operational & Cost Automation), **Bash Scripting**, CloudWatch Custom Metrics & Alarms, EventBridge Scheduler, **incident.io** Automated On-Call Routing, Prometheus, Grafana, FluentBit, n8n & LLM Workflow Automation.
- **Wazuh, Elasticsearch/OpenSearch & IT Security:** **Wazuh SIEM/XDR (4.14.x — Manager, Indexer, Dashboard, ~100 Agents, Custom XML Rules `100100–100350`, FIM, SCA, Vulnerability Detection)**, **OpenSearch / Elasticsearch** (Index State Management — ISM 30d Hot / 365d Closed), Bitdefender (EDR/XDR), Action1 (MDM/RMM), Fleet (osquery), pfSense (VPN/Firewall), Cloudflare WAF/DNS, AWS WAF, Email Security (2048-bit DKIM, SPF).

## PROFESSIONAL EXPERIENCE

### **Colektia** — *DevSecOps & Cloud FinOps Engineer (AWS & Infrastructure Automation)*
*Santiago, Chile (100% Remote — Operations across Chile, Mexico & Peru) | May 2026 – Present*
- **Built scalable production monitoring, alerting, and automated incident response on AWS:** engineered a 5-component availability system using **Terraform, Ansible, Linux (`systemd` timers), Bash, CloudWatch Custom Metrics, EventBridge Scheduler, and SNS → incident.io** (auto-opening Major incidents after 5 min downtime, auto-closing on recovery, and suppressing planned night-shutdown noise); the zero-Lambda `Alarm → SNS → incident.io` pattern was adopted across engineering teams.
- **Implemented a scalable AWS security alerting pipeline (`GuardDuty → EventBridge → SNS with KMS → incident.io`):** routed tagged security findings directly to Security on-call workflows and investigated active GuardDuty C&C/phishing DNS alerts by correlating pfSense VPN logs, EDR telemetry, and `pfBlockerNG` blocks.
- **Diagnosed and resolved a critical AWS container & networking incident (+145.8% cost/traffic anomaly):** correlated CloudWatch, CloudTrail (`GetDownloadUrlForLayer`), DynamoDB, and Cost Explorer via AWS CLI/Python to terminate **31 stuck ECS Fargate tasks (4 vCPU / 30 GB)** in an infinite retry loop and deployed production **VPC Endpoints (`ECR API/DKR`, `S3 Gateway`, `Secrets Manager`, `CloudWatch Logs`)**, eliminating **~22 TB/month** of NAT Gateway data transfer.
- **Optimized Kubernetes (EKS), FluentBit, CloudWatch, and AWS resource efficiency:** audited 2,154 GB/month of CloudWatch log ingestion, removed `CrashLoopBackOff` pods (`heplify-server`), enforced 30-day retention policies (**~40% reduction in logging volume/cost**), right-sized **Amazon ElastiCache by 50% (`r6g.xlarge → r6g.large`)**, cleaned up orphaned EBS volumes, and secured **~$2,500 USD/month** in recurring Compute Savings Plans.
- **Administered multi-account AWS environments, Linux services, and edge security:** managed **4 AWS accounts and ~75 users** (custom least-privilege IAM policies for EKS/CodeBuild, DynamoDB, Glue, and SES), operated Linux SIP servers (**Asterisk/Kamailio** with **Terraform & Ansible**) and **SFTPGo** behind an **AWS NLB** with IP restrictions and Proxy Protocol, rotated **2048-bit DKIM** in AWS SES/Cloudflare, and audited Cloudflare vs. AWS WAF rules.

### **Colektia** — *Cybersecurity, SIEM (Wazuh) & Automation Engineer*
*Santiago, Chile (100% Remote) | 2024 – Apr 2026*
- **Administered, upgraded, and hardened production Wazuh (4.14.10) & OpenSearch/Elasticsearch on Linux and Docker:** led end-to-end upgrades across Wazuh Manager, OpenSearch Indexer, Dashboard, SSL/TLS certificates, and ~100 endpoint agents, authoring custom XML detection rules (`100100–100350`) and enabling real-time File Integrity Monitoring (FIM).
- **Cut Wazuh / OpenSearch storage saturation from ~111 GB down to ~30% (~70% reduction):** implemented **OpenSearch Index State Management (ISM — 30-day hot / 365-day closed)** policies, `rsyslog` pre-filtering, and `logrotate`, and eradicated a persistent containerized cryptomining threat (*devil-miner*) by locking down internal services and enforcing UFW rules.
- **Established triangulated vulnerability & patch compliance and automated operations with Python/Bash:** cross-validated OS patching and CVE mitigation across **Wazuh, Action1, and Fleet (Linux/macOS)**, executed 2 corporate ethical phishing campaigns (~100 users each), and built a production **Python, n8n & LLM (GPT-4o)** automation pipeline evaluating up to **~10,000 daily calls** into BI dashboards.

### **Trollbox Agency** — *Support & Security Escalation Specialist (Crypto Exchange)*
*100% Remote | 2021 – 2023*
- Provided bilingual (EN/ES) technical operations support, security incident triage, fraud escalation, and 2FA/MFA compliance guidance for international users and operations teams in a 100% remote environment.

## EDUCATION & CERTIFICATIONS
- **Certifications:** **FinOps Certified Practitioner (FOCP)** — *FinOps Foundation / Linux Foundation (Certified, Nov 2026)* | **Google Cybersecurity Certificate** | **Google Data Analytics Certificate** | **IBM AI Developer Certificate**
- **B.S. in Computer & Information Engineering (Ingeniería en Computación e Informática)** — Universidad Andrés Bello (UNAB), May 2026
- **B.A. in English–Spanish Translation & Interpreting** — Instituto Profesional EATRI (2015 – 2019)
- **Programming Analyst Diploma (Analista Programador)** — INACAP (2010 – 2014)
- **Languages:** **English (C1 Certified — Fluent in live technical collaboration, documentation & mentoring)**, **Spanish (Native)**
