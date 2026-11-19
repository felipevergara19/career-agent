---
tipo: cv
angulo: secops-siem
idioma: en
base: false
generado: '2026-11-16'
---

# FELIPE VERGARA PEÑALOZA
**Cloud SecOps & SIEM Engineer (Wazuh / OpenSearch / AWS) | Linux Hardening, Threat Detection & Python Automation**
Santiago, Chile (100% Remote / Global Mobility) | Bilingual English (C1) & Spanish (Native)
[felipe.vergara19@gmail.com](mailto:felipe.vergara19@gmail.com) | +56 9 5254 8117 | [linkedin.com/in/felipevergarap](https://www.linkedin.com/in/felipevergarap) | [github.com/felipevergara19](https://github.com/felipevergara19)

---

## PROFESSIONAL SUMMARY
Bilingual (EN/ES C1) **Cloud SecOps, SIEM & DevSecOps Engineer** with deep hands-on production experience administering, upgrading, hardening, and troubleshooting **Wazuh SIEM/XDR (4.14.x)**, **OpenSearch**, and **AWS** cloud infrastructure. Proven track record leading end-to-end Wazuh cluster upgrades (Manager, Indexer, Dashboard, and ~100 Agents), authoring **custom XML detection rules (IDs 100100–100350)**, enabling real-time **File Integrity Monitoring (FIM)**, eradicating persistent containerized malware, and cutting SIEM storage saturation from **~111 GB down to ~30%** via `rsyslog` pre-filtering and OpenSearch ISM policies.

## CORE TECHNICAL SKILLS
- **Wazuh SIEM/XDR & OpenSearch:** Wazuh 4.14.x (Manager, Indexer, Dashboard, Agent Enrollment & Troubleshooting on Port 1515/1514), Custom Rules & Decoders (`100100–100350`), File Integrity Monitoring (FIM on `/wazuh_etc`), Security Configuration Assessment (SCA), Vulnerability Detection, Wazuh REST API (`localhost:55000`), OpenSearch Index State Management (ISM 30d Hot / 365d Closed), SSL/TLS Certificate Remediation.
- **Linux Administration, Containers & Networking:** Linux Server Hardening, UFW Firewall, SSH Hardening, `rsyslog` Pre-Filtering (`10-meraki.conf`), `logrotate`, Docker, Kubernetes (EKS), TCP/IP, Cloudflare DNS/WAF, Email Security (2048-bit DKIM, SPF, DMARC).
- **AWS Cloud Security & Observability:** AWS IAM (Least Privilege, KMS, STS), Amazon GuardDuty, CloudWatch, EventBridge, SNS, EC2, EKS, ECS/Fargate, ECR, S3, Secrets Manager, VPC Endpoints, Prometheus, Grafana, FluentBit, Trivy, incident.io.
- **Endpoint Security, Scripting & AI Automation:** Python (Boto3, REST API Triage Automation), Bash, Terraform, Bitdefender (EDR/XDR), Action1 (MDM/RMM), Fleet, n8n, LLMs & Agentic SecOps Workflows (`wazuh-hardening-and-audit`, `wazuh-noise-and-retention-tuner`).

## PROFESSIONAL EXPERIENCE

### **Colektia** — *DevSecOps & SecOps Engineer (Wazuh SIEM & AWS)*
*Santiago, Chile (100% Remote) | 2024 – Present*
- **Upgraded and administered the production Wazuh 4.14.10 SIEM/XDR platform** across containerized Linux infrastructure (Linode/Docker), managing Wazuh Manager, OpenSearch Indexer, Dashboard, SSL/TLS certificates, and distributed endpoint agents.
- **Detected and eradicated a critical cryptomining malware incident (*devil-miner*)** persisted inside `ossec.conf`, isolating internal services to `localhost`, enforcing UFW firewall rules, and enabling real-time File Integrity Monitoring (FIM) across `/wazuh_etc`.
- **Authored custom Wazuh detection rules (IDs 100100–100350) and optimized SIEM storage by ~70%:** eliminated noisy ingestion via `rsyslog` pre-filtering (`10-meraki.conf`) and `logrotate`, applied OpenSearch ISM policies (30-day hot / 365-day closed retention), and reduced disk saturation from **~111 GB to ~30%**.
- **Packaged reusable SecOps automation workflows (`wazuh-hardening-and-audit`, `wazuh-noise-and-retention-tuner`)** and automated REST API triage scripts in Python and Bash to audit disconnected agents and raise Security Configuration Assessment (SCA) compliance scores.
- **Administered the multi-layered corporate security stack:** managed **Bitdefender (EDR/XDR)**, **Action1 (MDM/RMM)**, **Fleet**, and **Trivy**, executing continuous endpoint monitoring, alert triage, and corporate phishing simulations with forensic analysis.
- **Built an organization-wide event-driven incident response architecture on AWS** routing Amazon GuardDuty findings and CloudWatch Alarms via EventBridge and SNS into **incident.io** and Slack, with automated Webhook/REST API synchronization to Airtable for postmortem reporting.
- **Enforced least-privilege AWS IAM governance and cloud cost optimization:** managed IAM roles/policies via Python (Boto3) and AWS CLI, cut **Amazon ElastiCache spend by ~50%**, and flagged oversized **Amazon EKS** workloads saving **~$700 USD/month**.

### **Trollbox Agency** — *Support & Security Escalation Specialist (Crypto Exchange)*
*100% Remote | 2021 – 2023*
- Provided bilingual (EN/ES) technical support and security incident escalation for a cryptocurrency exchange, investigating fraud vectors, triaging platform vulnerabilities, and enforcing 2FA/MFA compliance.

### **Freelance** — *Technical Translator & Localization Specialist (EN ↔ ES)*
*100% Remote | 2019 – 2023*
- Delivered technical documentation translation and localization for software and engineering teams.

## EDUCATION & CERTIFICATIONS
- **B.S. in Computer & Information Engineering (Ingeniería en Computación e Informática)** — Universidad Andrés Bello (UNAB) (2023 – 2026)
- **B.A. in English–Spanish Translation & Interpreting** — Instituto Profesional EATRI (2015 – 2019)
- **Programming Analyst Diploma (Analista Programador)** — INACAP (2010 – 2014)
- **Certifications:** **FinOps Certified Practitioner (FOCP)** *(FinOps Foundation — Certified, Nov 2026)*, **Google Cybersecurity Certificate**, **Google Data Analytics Certificate**, **IBM AI Developer Certificate**
- **Languages:** **English (C1 Certified — Fluent in live enterprise support & technical documentation)**, **Spanish (Native)**
