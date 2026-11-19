---
tipo: cv
angulo: finops
idioma: en
base: false
generado: '2026-11-18'
---

# FELIPE VERGARA PEÑALOZA
**FinOps Certified Practitioner (FOCP) | Cloud FinOps & AWS Cost Automation Engineer (Python / AWS)**
Santiago, Chile (100% Remote / Work from Anywhere — CLT / EST / CET) | Bilingual English (C1) & Spanish (Native)
[felipe.vergara19@gmail.com](mailto:felipe.vergara19@gmail.com) | +56 9 5254 8117 | [linkedin.com/in/felipevergarap](https://www.linkedin.com/in/felipevergarap) | [github.com/felipevergara19](https://github.com/felipevergara19)

---

## PROFESSIONAL SUMMARY
Bilingual (EN/ES C1) **Cloud FinOps & AWS Automation Engineer** (**FinOps Certified Practitioner — FOCP**) managing multi-account AWS financial governance (**4 AWS accounts, ~75 users**), root-cause cost diagnostics, and automated cloud operations. Proven track record **saving ~$2,500 USD/month through optimized AWS Compute Savings Plans** (at 99.3% utilization), eliminating infinite-loop ECS Fargate tasks and deploying **VPC Endpoints** to stop ~22 TB/month of NAT Gateway traffic, **cutting CloudWatch/Lambda logging costs by ~40%**, and **reducing Amazon ElastiCache instance spend by 50%**. Combines hands-on AWS cost engineering with Python/Bash automation, event-driven alerting, and AI/LLM cost optimization (**FinOps for AI**).

## CORE FINOPS & CLOUD AUTOMATION SKILLS
- **Cloud FinOps & Financial Governance (FOCP Certified):** AWS Cost Explorer (Daily Granularity & Usage-Type Reconciliation), AWS Cost and Usage Report (CUR), AWS Compute Savings Plans & Commitment Portfolio Optimization, Resource Right-Sizing (ElastiCache, ECS Fargate, EKS, Lambda, EBS), Data Transfer & NAT Gateway Optimization (VPC Endpoints), S3 Bucket Access Pattern & Storage Lifecycle Analysis, Tagging / Cost Attribution (Showback/Chargeback), Working Knowledge of GCP FinOps Mechanics (GCP Billing Reports / BigQuery Export & Committed Use Discounts — CUDs), FinOps for AI (Amazon Bedrock LLM Sizing & Token Cost Governance).
- **AWS Multi-Account & Security Governance:** AWS Organizations (4-Account Structure), AWS IAM & IAM Identity Center (~75 Users, Custom Least-Privilege Policies for DynamoDB, Glue, SES, EKS), Amazon CloudTrail (Root-Cause Cost & API Auditing), Amazon CloudWatch, Amazon EventBridge, Amazon SNS, Amazon GuardDuty, AWS Secrets Manager, S3, Athena, RDS (MySQL).
- **Automation, Scripting & Tooling:** Python (Boto3, Automated Cost & Operational Scripts), Bash, SQL (DuckDB / Athena), AWS Lambda, Terraform & Ansible, Event-Driven Alerting (`CloudWatch / GuardDuty → EventBridge → SNS → incident.io`), BI & Documentation (Dashboards, Notion, Linear, Slack).

## PROFESSIONAL EXPERIENCE

### **Colektia** — *DevSecOps & Cloud FinOps Engineer*
*Santiago, Chile (100% Remote — Operations in Chile, Mexico & Peru) | May 2026 – Present*
- **Secured ~$2,500 USD/month in recurring AWS Compute Savings Plan savings** (up from ~$2,000/month under expiring commitments while maintaining **99.3% utilization**), and led the technical/financial evaluation of 3 AWS billing partners in English (analyzing volume-discount retention, commitment ownership, and migration risks).
- **Investigated and resolved a +145.8% secondary AWS account cost spike** by correlating **Cost Explorer, CloudWatch, DynamoDB, and CloudTrail (`GetDownloadUrlForLayer`)**: discovered and terminated **31 stuck ECS Fargate tasks (4 vCPU / 30 GB)** in an infinite retry loop and deployed production **VPC Endpoints (`ECR API/DKR`, `S3 Gateway`, `Secrets Manager`, `CloudWatch Logs`)** to eliminate ~22 TB/month of NAT Gateway data-processing charges.
- **Reduced CloudWatch, FluentBit, and AWS Lambda logging expenditure by ~40%** after auditing 2,154 GB/month of log ingestion: removed crashing dev pods (`heplify-server`), filtered noisy container logs, enforced 30-day retention policies on legacy log groups, and flagged verbose debug logging across high-volume Lambdas (>228M monthly invocations).
- **Cut Amazon ElastiCache instance costs by 50% (`cache.r6g.xlarge → cache.r6g.large`)** after verifying 33% peak memory utilization (8.7 GB of 26 GB) and zero evictions, and cleaned up **orphaned EBS volumes** (with pre-deletion snapshots), idle Elastic IPs, and inactive Secrets Manager secrets.
- **Delivered root-cause FinOps diagnostics for Data Lake & AI workloads:** identified that high Amazon S3 Data Lake costs stemmed from unpartitioned **Amazon Athena** queries (~5.8B daily `GET` requests) and evaluated **Amazon Bedrock** batch inference costs (proposing migration from Llama 3.3 70B to Llama 3.1 8B for ~86% cost reduction).
- **Administer 4 AWS accounts and ~75 users** via AWS Organizations and IAM Identity Center, authoring custom least-privilege IAM policies per team (DynamoDB, Glue, SES, EKS), and built reusable event-driven alerting pipelines (**CloudWatch / GuardDuty → EventBridge → SNS → incident.io**) and **Terraform + Ansible** SIP trunk availability monitoring.

### **Colektia** — *Cybersecurity, AI & Automation Engineer*
*Santiago, Chile (100% Remote) | 2024 – Apr 2026*
- **Built a production AI Call Quality Assurance (QA) automation pipeline** using **Python, n8n, and LLMs (GPT-4o)** capable of evaluating **~10,000 daily collection calls** into structured Business Intelligence (BI) dashboards, replacing manual call reviews, and prototyped an internal RAG assistant with Google Gemini.
- **Managed the corporate SecOps stack (Wazuh SIEM, Bitdefender EDR, Action1 MDM, Fleet osquery, pfSense VPN):** defined triangulated patch compliance evidence across Action1, Wazuh, and Fleet, and executed **2 corporate Ethical Phishing campaigns (~100 employees each)**.

### **Trollbox Agency** — *Support & Security Escalation Specialist (Crypto Exchange)*
*100% Remote | 2021 – 2023*
- Delivered bilingual (EN/ES) technical operations, fraud escalation, and account security compliance (2FA/MFA) for a cryptocurrency exchange.

## EDUCATION & CERTIFICATIONS
- **Certifications:** **FinOps Certified Practitioner (FOCP)** — *FinOps Foundation / Linux Foundation (Certified, Nov 2026)* | **Google Data Analytics Certificate** | **Google Cybersecurity Certificate** | **IBM AI Developer Certificate**
- **B.S. in Computer & Information Engineering (Ingeniería en Computación e Informática)** — Universidad Andrés Bello (UNAB), May 2026
- **B.A. in English–Spanish Translation & Interpreting** — Instituto Profesional EATRI (2015 – 2019)
- **Programming Analyst Diploma (Analista Programador)** — INACAP (2010 – 2014)
- **Languages:** **English (C1 Certified — Fluent in live vendor negotiations & executive reporting)**, **Spanish (Native)**
