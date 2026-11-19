---
tipo: material
oferta: 2026-11-18--supabase-finops-engineer-aws-python
idioma: en
generado: '2026-11-18'
---
# Material de postulación — Supabase · FinOps Engineer

## Link directo para postular
- **Tablero Oficial de Supabase (AshbyHQ):** https://app.ashbyhq.com/supabase
- **Aviso en Jobicy:** https://jobicy.com/jobs/finops-engineer-supabase-7195

---

## Cover letter adaptada palabra por palabra al anuncio de Supabase (≤ 210 palabras)

Dear Supabase Hiring Team,

Reading your description of the **FinOps Engineer** role—specifically *"doing the schlep work other teams don't have time for, digging into a bucket's access pattern, chasing a number until it reconciles, and taking ideas from identification through to a realized dollar figure"*—felt like reading a log of my favorite work over the past year.

As a **FinOps Certified Practitioner (FOCP)** and DevSecOps/FinOps Engineer managing a 4-account AWS organization at Colektia, I love both the deep technical investigation and the cross-functional communication with Engineering, Finance, and Leadership:

- **Chasing a number until it reconciles & shipping the fix:** When a secondary AWS account spiked **+145.8%**, I traced a `$1,010` `NatGateway-Bytes` charge in Cost Explorer down to `CloudWatch` (`1.07 TB/day`, `~22 TB/mo` at `$0.045/GB`) and `CloudTrail` (`GetDownloadUrlForLayer`), discovering **31 stuck ECS Fargate tasks in an infinite retry loop** pulling 785 MB ECR images through a NAT Gateway. I terminated the stuck tasks, cleaned up DynamoDB state locks, and deployed **VPC Endpoints (ECR API/DKR, S3, Secrets Manager, CloudWatch Logs)** in production.
- **Digging into S3 bucket access patterns & log ingestion:** I audited 19 S3 buckets and diagnosed that a `$5,548/mo` S3 Data Lake bill was driven by ~5.8B daily `GET/LIST` requests from unpartitioned Athena scans rather than storage volume, while cutting **CloudWatch/Lambda log spend by ~40%**, right-sizing **Amazon ElastiCache by 50%**, and cleaning up orphaned **EBS volumes**.
- **Realized commitment savings:** I led our commitment renewal end-to-end, securing **~$2,500 USD/month in recurring AWS Compute Savings Plan savings** (at 99.3% utilization) and evaluating 3 billing partners for leadership.

I thrive in async, remote-first cultures and would love to help Supabase maximize the efficiency of every cloud dollar.

Best regards,
**Felipe Vergara Peñaloza**

---

## Nota para el recruiter / Hiring Manager en LinkedIn (≤ 300 caracteres)
Hi! Your FinOps Engineer JD ("digging into a bucket's access pattern & chasing a number until it reconciles") describes my exact daily work. I'm FOCP-certified, saved ~$2,500/mo on AWS Savings Plans, cut logs 40%, and fixed a +145% NAT/ECS spike via VPC Endpoints. Just applied!

---

## Respuestas listas para el formulario de Supabase (Ashby)

### 1. Describe a time you chased a cloud cost anomaly from identification to a realized dollar figure.
When our secondary AWS account experienced a **+145.8% monthly cost spike** (ECS up +627% and EC2-Other up +107%), I didn't stop at a high-level dashboard recommendation:
1. I broke down `EC2-Other` by `USAGE_TYPE` in Cost Explorer and isolated `$1,010` in `NatGateway-Bytes`.
2. I queried CloudWatch `BytesInFromDestination` on the NAT Gateway and reconciled the exact volume (`~22 TB` in May, peaking at `1.07 TB/day × $0.045/GB = $1,010`).
3. Using AWS CLI across ECS, EventBridge, DynamoDB, and CloudTrail (`GetDownloadUrlForLayer`), I proved that **31 Fargate tasks (4 vCPU / 30 GB)** were trapped in an infinite retry loop without a timeout, repeatedly downloading data and pulling ~785 MB ECR images across the NAT Gateway because ECR/S3 VPC Endpoints existed in `eu-central-1` but were missing in `us-east-1`.
4. **Shipped fix:** I scripted the termination of the 31 zombie tasks, cleaned the stale lock entries in DynamoDB, and deployed the missing **Interface & Gateway VPC Endpoints (`ecr.api`, `ecr.dkr`, `s3`, `secretsmanager`, `logs`)** in `us-east-1`.
5. Separately, on our main account, I led the renewal of our expiring commitments into a new **AWS Compute Savings Plan delivering ~$2,500 USD/month in realized savings** (up from ~$2,000/mo at 99.3% utilization), cut **CloudWatch/Lambda logging costs by ~40%**, and right-sized **ElastiCache by 50% (`r6g.xlarge → r6g.large`)**.

### 2. How do you approach AWS vs. GCP cost optimization?
My primary production depth is in **AWS** (Cost Explorer, CUR, Savings Plans, EC2/ECS/EKS/Lambda/ElastiCache right-sizing, S3 lifecycle & request diagnostics, NAT/VPC Endpoints, CloudWatch ingestion, and Python/Bash/Lambda/Terraform automation). Through my **FinOps Certified Practitioner (FOCP)** training and data analytics background (SQL/Python), I apply the exact same FinOps mechanics to **GCP**: mapping AWS Savings Plans/RIs to GCP **Committed Use Discounts (spend- and resource-based CUDs)**, AWS CUR/Athena to **GCP Billing Export to BigQuery**, and S3 lifecycle tiers to **GCS Standard/Nearline/Coldline/Archive**.

### 3. Tell us about your experience working in an async and/or remote environment. What practices or approaches have worked well for you? What challenges have you faced?
I have worked 100% remotely since 2019 across distributed teams operating in multiple countries and time zones (Chile, Mexico, Peru, and the US).

What works best for me in an async environment is **writing self-contained, decision-ready technical artifacts** that unblock other teams without requiring a meeting. For example, when I run FinOps investigations on our AWS accounts, I don't just drop a Slack message saying "NAT Gateway or CloudWatch costs are high." I write a structured doc that includes: (1) the exact dollar impact and daily Cost Explorer/CloudWatch trend, (2) the root-cause evidence (e.g., the exact CloudTrail API event or pod log causing the spend), (3) copy-pasteable AWS CLI/code remediation steps, and (4) pre-change and post-change verification queries plus rollback guardrails. That allows backend, DevOps, and finance stakeholders to review, approve, or execute asynchronously in a single pass. I also rely heavily on automated event-driven alerting (CloudWatch/GuardDuty → EventBridge → SNS → incident.io with time-window schedulers) so systems surface high-signal issues without manual polling.

The main challenge I have faced in remote/async FinOps work is **getting cross-functional buy-in for cost fixes without positional authority**—when engineering teams are busy shipping features, a cost ticket can easily sit in a backlog. I overcame this by doing the heavy lifting ("the schlep") upfront: proving that a fix is low-risk with concrete telemetry (like showing 0 evictions on an oversized ElastiCache cluster or verifying no downstream Subscription Filters exist before cutting verbose Lambda logs) and handing teams the exact 1-command fix or PR so saying "yes" takes them five minutes.

### 4. Have you made any open source contributions in the past that you'd like to share with us?
While most of my production code lives in private company repositories, I am a heavy daily user and advocate of open-source cloud, security, and data tooling—including **DuckDB** (for local zero-compute AWS CUR billing analysis), **Wazuh** (open-source SIEM/XDR, where I author custom XML detection rules and operational runbooks), **Prometheus/Grafana/FluentBit**, **Trivy**, and **Asterisk/Kamailio**. On my GitHub (`https://github.com/felipevergara19`), I also build and maintain modular, open-standard agentic runbooks (`SKILL.md` workflows and Python scripts) for automating FinOps cost-anomaly audits, incident triage, and cloud security reviews.

### 5. Where did you hear about this vacancy?
Supabase Careers (Ashby job board) / Jobicy Remote FinOps listings.
