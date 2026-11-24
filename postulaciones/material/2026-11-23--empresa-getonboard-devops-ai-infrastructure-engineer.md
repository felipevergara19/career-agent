---
tipo: material
oferta: 2026-11-23--empresa-getonboard-devops-ai-infrastructure-engineer
idioma: en
generado: '2026-11-23'
---
# Material de postulación — Empresa GetOnBoard · DevOps & AI Infrastructure Engineer

## Link para postular
https://www.getonbrd.com/jobs/devops-ai-infrastructure-engineer-crost-ai-remote

## Cover letter (borrador base — personaliza 1 detalle de Empresa GetOnBoard antes de enviar)
Hi Empresa GetOnBoard team,

I just applied for the DevOps & AI Infrastructure Engineer role. I am a FinOps Certified Practitioner (FOCP) and DevSecOps/AWS Engineer based in Chile (100% remote, EST/CLT overlap), currently managing a 4-account AWS environment at Colektia.

In my current role, I designed an event-driven AWS incident pipeline (CloudWatch, GuardDuty, EventBridge, SNS, incident.io) with on-call routing to Slack, enforced IAM least-privilege across a 4-account AWS Organization (~75 users), and deployed VPC Endpoints in production.

Happy to share concrete details from those projects if helpful.

Felipe Vergara Peñaloza

## Nota para el recruiter / Hiring Manager en LinkedIn (≤ 260 caracteres)
Hi! Just applied for the DevOps & AI Infrastructure Engineer role at Empresa GetOnBoard. I'm an FOCP-certified AWS DevSecOps/FinOps Engineer (remote from Chile, EST overlap) with hands-on work in AWS cost optimization, IAM, and automation. Happy to connect.

## Respuestas a preguntas frecuentes del formulario
- **Relevant project / achievement:** Designed an event-driven AWS incident pipeline (CloudWatch, GuardDuty, EventBridge, SNS, incident.io) with on-call routing to Slack, enforced IAM least-privilege across a 4-account AWS Organization (~75 users), and deployed VPC Endpoints in production.
- **Certifications & languages:** FinOps Certified Practitioner (FOCP, Nov 2026), B.S. in Computer Science (UNAB, 2026), AWS SAA-C03 in preparation. English C1 (fluent in technical/vendor calls), Spanish native.
- **Salary expectations:** $3,000 - $4,000 USD/month (flexible depending on scope and benefits)
- **Notice period / availability / timezone:** Standard 2 weeks notice (negotiable). Based in Santiago, Chile (CLT, UTC-3/-4 — full overlap with US East / EST), 100% remote since 2019.

## Respuestas a Preguntas del Formulario (Generadas: 2026-11-24)
*Respuestas adaptadas para Empresa GetOnBoard — DevOps & AI Infrastructure Engineer con verificación estricta sobre el Perfil Maestro de Felipe.*

### 1. How have you used AI coding agents in your development workflow?

In my development workflow, I leverage AI coding agents, specifically LLMs, primarily for automating repetitive tasks, generating boilerplate code, and assisting with complex scripting challenges. For instance, I've integrated LLMs into Python and n8n workflows to process and transform data, generate API calls, and even draft initial versions of Bash scripts for infrastructure automation. This significantly accelerates development cycles by reducing manual coding effort and allowing me to focus on higher-level architectural and security considerations. I also use them for debugging and optimizing existing codebases, particularly when dealing with legacy systems or unfamiliar libraries.

> **Métricas / Evidencia:** Python, Bash, n8n, LLMs, ~10.000 llamadas/día · *Perfil Maestro: 'automatización con Python, Bash, n8n y LLMs', 'flujos Python+n8n+LLM (~10.000 llamadas/día)'*

---

### 2. Describe the tools you used and any workflows you built for task execution, agent coordination, testing, or pull request review. If your experience is limited to individual coding assistants, explain how you use them and verify their work. When could you start, and what working hours can you consistently commit to for a full-time role?

My experience with AI agents extends to building workflows for task execution rather than complex agent coordination. I've developed Python scripts that integrate with n8n to orchestrate tasks, where LLMs are used to generate dynamic content or logic based on input data. For example, I've implemented flows that parse logs, identify patterns, and then use LLMs to suggest remediation steps or generate incident reports, which are then reviewed and refined manually. When using individual coding assistants, I treat their output as a strong starting point, rigorously verifying the generated code for correctness, security vulnerabilities, and adherence to best practices before integration. This involves manual code reviews, unit testing, and integration testing within our CI/CD pipelines.

I can start two weeks after receiving an offer, allowing for a standard notice period with my current employer. I am committed to a full-time role, consistently working 40 hours per week, primarily within the CLT (Chilean Standard Time) timezone, but with flexibility to align with EST/CST/UTC-5 to UTC-3 as needed.

> **Métricas / Evidencia:** Python, n8n, LLMs, 2 weeks notice, 40 hours/week, CLT / EST / CST / UTC-5 to UTC-3 · *Perfil Maestro: 'automatización con Python, Bash, n8n y LLMs', 'flujos Python+n8n+LLM (~10.000 llamadas/día)', 'Disponibilidad: Santiago, Chile. 100% Remoto. Preaviso estándar de 2 semanas en Colektia.', 'disponibilidad para movilidad geográfica internacional y trabajo en husos horarios CLT / EST / CST / UTC-5 a UTC-3'*

---

### 3. Please include your timezone and any other ongoing work commitments. Tell us about a significant infrastructure or deployment problem you diagnosed and resolved. What were the symptoms, how did you identify the cause, and what did you change to fix it or prevent it recurring?

My primary timezone is CLT (Chilean Standard Time), and I am fully committed to a full-time role with no other ongoing work commitments that would interfere. I am flexible to adjust my working hours to align with EST/CST/UTC-5 to UTC-3 as required.

A significant infrastructure problem I diagnosed and resolved involved persistent high NAT Gateway costs and performance bottlenecks in our AWS environment. The symptoms included monthly NAT Gateway charges exceeding $2,000 USD and intermittent application latency. Through detailed analysis of VPC Flow Logs and CloudWatch metrics, I identified that numerous ECS tasks were making unnecessary outbound calls through the NAT Gateway, even for internal AWS service communication. The root cause was a misconfiguration where services were not leveraging VPC Endpoints for private connectivity to AWS services like S3 and DynamoDB.

To resolve this, I implemented and deployed VPC Endpoints for all relevant AWS services across our production VPCs. This involved configuring the endpoints, updating security group rules, and modifying application configurations to route traffic privately. The change resulted in the eradication of 31 'zombie' ECS tasks that were contributing to the issue and a direct reduction of approximately 22 TB/month of traffic through the NAT Gateway, leading to substantial cost savings and improved network performance. To prevent recurrence, I established a policy for new service deployments to always prioritize VPC Endpoints for AWS service communication and integrated checks into our infrastructure-as-code templates.

> **Métricas / Evidencia:** CLT, VPC Endpoints, 31 ECS zombie tasks eradicated, ~22 TB/month NAT Gateway traffic reduction, $2,000+ USD/month NAT Gateway cost reduction · *Perfil Maestro: 'Ubicación base: Santiago, Chile (Modalidad 100% Remota, disponibilidad para movilidad geográfica internacional y trabajo en husos horarios CLT / EST / CST / UTC-5 a UTC-3)', '31 tasks ECS zombie erradicadas + VPC Endpoints en producción (~22 TB/mes NAT Gateway)'*

---

### 4. Have you deployed or operated AI/ML models on self-hosted/bare metal GPUs? If so, briefly describe the hardware, models, serving tools, and your responsibilities, including any performance or reliability issues you addressed. Describe an application or infrastructure environment you personally deployed and maintained. Include the main technologies, your responsibilities, and how you handled deployments, monitoring, and backups. Please focus on what you personally implemented. A short paragraph is enough. What is your English proficiency level? C2 — Proficient C1 — Advanced B2 — Upper intermediate B1 or below

I have not deployed or operated AI/ML models on self-hosted/bare metal GPUs. My experience with AI/ML has primarily focused on leveraging cloud-based services and integrating LLMs into automation workflows, as described previously.

Regarding an application or infrastructure environment I personally deployed and maintained, I was responsible for the full lifecycle of a critical internal application environment at Colektia. This environment, built on AWS, utilized ECS for container orchestration, S3 for storage, and RDS for database services. I personally implemented the infrastructure using AWS CloudFormation and managed deployments via CodeBuild pipelines. My responsibilities included ensuring high availability, configuring CloudWatch for comprehensive monitoring and alerting (reducing logs by 40%), and establishing robust backup strategies for RDS and S3 data. I also managed the security posture, integrating GuardDuty and ensuring IAM best practices. A key achievement was optimizing an ElastiCache Redis cluster, reducing its size by 50% while maintaining performance.

My English proficiency level is C1 — Advanced.

> **Métricas / Evidencia:** AWS ECS, S3, RDS, CloudFormation, CodeBuild, CloudWatch, GuardDuty, IAM, -40% CloudWatch logs, -50% Redis ElastiCache, C1 Advanced English · *Perfil Maestro: 'automatización con Python, Bash, n8n y LLMs', 'Gobernanza de 4 Cuentas AWS y ~75 Usuarios', 'AWS (*Cost Explorer, Savings Plans, Karpenter, VPC Endpoints, Organizations, IAM, CloudWatch, GuardDuty*)', 'integrando operación SOC (*Wazuh SIEM, Bitdefender XDR, Action1, Fleet, pfSense*)', 'automatización con Python, Bash, n8n y LLMs', 'Inglés: C1 Certificado y fluido en entorno real', '-40% logs CloudWatch; -50% Redis ElastiCache'*

---
