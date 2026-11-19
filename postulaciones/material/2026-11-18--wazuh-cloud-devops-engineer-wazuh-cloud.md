---
tipo: material
oferta: 2026-11-18--wazuh-cloud-devops-engineer-wazuh-cloud
idioma: en
generado: '2026-11-18'
---
# Material de postulación — Wazuh · Cloud DevOps Engineer (Wazuh Cloud Team)

## Link directo para postular
- **Portal Oficial Wazuh Careers:** https://wazuh.com/careers/ *(Sección **Cloud Team** → **Cloud DevOps Engineer**)*

---

## Cover letter (Lista para copiar — ~190 palabras)

Dear Wazuh Cloud Team,

I am excited to apply for the **Cloud DevOps Engineer** position on the **Wazuh Cloud** team. Having operated, upgraded, and hardened **Wazuh SIEM/XDR (4.14.10) and OpenSearch** on Linux and Docker in production—while building automated cloud monitoring, security alerting, and multi-account **AWS** operations at Colektia—the opportunity to help engineer and operate Wazuh Cloud as a service directly unites my strongest skills and interests.

Highlights I bring to the Wazuh Cloud team:
- **Wazuh, OpenSearch/Elasticsearch & Linux:** Led our production Wazuh 4.14.10 upgrade (Manager, Indexer, Dashboard, ~100 agents), authored custom XML detection rules, enabled FIM, and reduced SIEM storage saturation from **~111 GB to ~30%** via **OpenSearch ISM** policies, `rsyslog` pre-filtering, and `logrotate`.
- **AWS Operations, Automation & Monitoring:** Built a 5-piece production availability monitoring and incident response pipeline (**Terraform, Ansible, Linux `systemd` timers, Bash, CloudWatch, EventBridge Scheduler, SNS → incident.io**), routed **GuardDuty** security alerts into incident workflows, resolved a 31-task infinite-loop ECS/ECR incident by deploying production **VPC Endpoints**, and cut EKS/CloudWatch log volume by **~40%**.
- **Python, Bash, IT Security & Communication:** Fluent English (C1 + Translation degree), strong Python (Boto3/APIs) and Bash automation background, and **FinOps Certified Practitioner (FOCP)** discipline for cost-efficient AWS operations.

I would love to contribute to the reliability, automation, and evolution of Wazuh Cloud.

Best regards,
**Felipe Vergara Peñaloza**

---

## Nota para el recruiter / Hiring Manager en LinkedIn (≤ 300 caracteres)
Hi! I applied for Cloud DevOps Engineer on the Wazuh Cloud team. I run Wazuh 4.14.10 + OpenSearch on Linux/Docker (cut disk use 111GB→30%), automate AWS monitoring & incident response (Python, Bash, Ansible, Terraform, CloudWatch/SNS), and speak fluent C1 English.

---

## Respuestas a preguntas frecuentes del formulario

### 1. Why do you want to work at Wazuh (Wazuh Cloud Team)?
Wazuh is a product I already know and value as a production operator—not just from documentation. At Colektia, I administered and upgraded our production Wazuh 4.14.10 deployment (Manager, Indexer, Dashboard, and ~100 agents), tuned OpenSearch ISM retention policies, wrote custom XML rules, and integrated Wazuh into our patch/CVE compliance workflow. Moving from operating a single corporate deployment to helping build, automate, monitor, and scale **Wazuh Cloud on AWS**—while collaborating with the DevOps team and engaging with the Wazuh community—is the exact next step I want in my career.

### 2. Describe a relevant cloud DevOps / automation / incident-response project you built.
At Colektia, I designed and deployed a scalable 5-component availability monitoring and automated incident-response system on AWS for critical Linux/Asterisk infrastructure:
1. A Bash collector running on a Linux `systemd` timer every 30s (with fail-safe logic to avoid publishing false negatives if the service stalls).
2. Custom metrics published to **Amazon CloudWatch**.
3. CloudWatch Alarms triggering after 5 continuous minutes of downtime.
4. Direct **CloudWatch Alarm → Amazon SNS → incident.io** integration (zero-Lambda architecture) that automatically opens a Major incident and auto-closes it upon recovery.
5. **EventBridge Scheduler** rules managing alarm states around scheduled night maintenance windows to eliminate alert fatigue.
Provisioned and configured with **Terraform and Ansible**, this pattern was later adopted by other teams, and I extended the same event-driven approach to route **Amazon GuardDuty** security findings into **incident.io** via KMS-encrypted SNS. Separately, when a secondary AWS account spiked +145.8%, I used AWS CLI, CloudWatch, and CloudTrail (`GetDownloadUrlForLayer`) to hunt down 31 stuck ECS Fargate tasks looping on ECR pulls across a NAT Gateway (~22 TB/month), terminated the zombie tasks, and deployed production **VPC Endpoints (`ECR API/DKR`, `S3`, `Secrets Manager`, `CloudWatch Logs`)**.

### 3. How would you describe your experience with AWS, Kubernetes, CloudFormation, and Elasticsearch/OpenSearch? (Honest & strong framing)
- **AWS & Linux/Python/Bash:** Daily hands-on work across 4 AWS accounts (~75 users), including EC2, IAM/Organizations, ECR, ECS/Fargate, VPC Endpoints, CloudWatch, EventBridge, SNS, GuardDuty, NLB, S3, Secrets Manager, and KMS, automated with Python (Boto3) and Bash.
- **Elasticsearch / OpenSearch & Wazuh:** Direct production experience operating Wazuh's OpenSearch Indexer, tuning ISM lifecycle policies (30d hot / 365d closed), pre-filtering logs via `rsyslog`/`logrotate`, and resolving disk saturation (~111 GB → ~30%).
- **Kubernetes (EKS), Docker & IaC (Terraform/Ansible → CloudFormation):** Strong hands-on experience with Docker and ECS Fargate, plus operational work in Amazon EKS (auditing pods/FluentBit logs, resolving `CrashLoopBackOff` noise, and writing least-privilege IAM policies for EKS/CodeBuild access). My production IaC and configuration management experience is in **Terraform and Ansible**, and I am very comfortable applying those same declarative IaC and automation principles to **CloudFormation and AWS SSM** as part of the Wazuh Cloud workflow.

### 4. Salary expectations
- **Si piden un número o rango en USD/mes (Contractor 100% Remoto):** `$3,500 – $4,500 USD/month` (o `$42,000 – $54,000 USD/year`, flexible según paquete total y beneficios de Wazuh).
- **Si prefieres dejarlo abierto en campo de texto:** *"My target range is $3,500 – $4,500 USD/month (~$42k–$54k USD/year) depending on the overall compensation package and benefits, and I am open to discussing what aligns with Wazuh's band for this role."*

### 5. Notice period / availability / location & timezone
- **Location:** Santiago, Chile (100% Remote, experienced working with distributed international teams since 2019).
- **Timezone:** CLT (`UTC-3` / `UTC-4`), seamless overlap with US Eastern/Central (EST/CST) and morning overlap with Europe (CET/Spain).
- **Availability / Notice period:** Standard 2 weeks notice (adjustable if needed).
