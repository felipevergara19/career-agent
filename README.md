# Career Agent System

Plataforma **multi-agente y multi-tenant** para búsqueda inteligente de empleo remoto, evaluación con rúbrica 0–100 asistida por **Neo4j GraphRAG**, generación de CVs optimizados para ATS (Markdown, HTML y PDF) y gestión visual tipo **Command Center**.

Diseñada con arquitectura **Cloud-Native, Zero Trust y DevSecOps (100% AWS Free Tier + Cloudflare Free / \$0/mes)**, desplegada mediante **Terraform + GitHub Actions OIDC (Staging → Production)**, y lista también para ejecutarse localmente en **Docker Compose** o desde consola con agentes IA (**Antigravity**, **Claude Code**, **Cursor**, **Gemini CLI**).

---

## Arquitectura Cloud & Zero Trust

```mermaid
flowchart LR
    U["Usuario (Google / Email OTP)"] -->|HTTPS TLS 1.3| CF["Cloudflare Edge\nDNS · WAF · Zero Trust Access SSO"]
    CF -->|"Cloudflare Tunnel (0 puertos entrantes en EC2)"| CFD["cloudflared\n(Docker en EC2 t3.micro)"]
    CFD -->|"Header: Cf-Access-Jwt-Assertion"| APP["FastAPI (career-app)\nValida JWT RS256 · Headers · Audit Log"]
    APP -->|"RLS SET LOCAL app.current_tenant + SSL"| PG[("Amazon RDS PostgreSQL 16\nFree Tier · Row-Level Security")]
    APP --> NEO[("Neo4j 5\nGraphRAG")]
    APP -->|"data/tenants/{tenant_id}/"| EBS["EBS Cifrado (gp3)"]
    EBS -.->|"Cron diario SSE-AES256 (30d)"| S3B[("S3 Backups Cifrado")]
```

### Pilares de Seguridad, DevSecOps y FinOps (\$0/mes)
* **Zero Trust & Cero Puertos Entrantes:**
  * Security Group de EC2 (`terraform/security.tf`) con **0 reglas de ingreso abiertas** (`enable_cloudflare_tunnel = true`); sin SSH (puerto 22 cerrado), administración remota 100% vía **AWS SSM**.
  * **Cloudflare Access (SSO)** en el borde + validación criptográfica **RS256 JWT** (`Cf-Access-Jwt-Assertion`) en [`app/auth.py`](app/auth.py) contra JWKS de Cloudflare, con tarjeta de sesión y **botón de Logout SSO** (`/cdn-cgi/access/logout`) en la UI.
* **Aislamiento Multi-Tenant:**
  * Derivación segura de `tenant_id` a partir del email verificado (`sha256(email)[:16]`), almacenamiento aislado en `tenants/<tenant_id>/` con protección anti *path-traversal*, tenant `demo` en modo solo lectura y **PostgreSQL Row-Level Security (RLS)** en [`scripts/db_sync.py`](scripts/db_sync.py).
  * Middleware [`app/middleware_security.py`](app/middleware_security.py) con *Security Headers* (`HSTS`, `X-Frame-Options: DENY`, `X-Content-Type-Options: nosniff`, `CSP`) y *Audit Logging* JSON estructurado.
* **Infraestructura como Código (Terraform Free Tier):**
  * **Compute & Storage:** EC2 `t3.micro` (15 GB EBS `gp3` cifrado + 2 GB swap), **IMDSv2 obligatorio** (`http_tokens = "required"`), parches automáticos (`dnf-automatic`) y CloudWatch Logs (30 días).
  * **Base de Datos Persistente (RDS Free Tier):** **Amazon RDS PostgreSQL 16** (`db.t4g.micro`, 20 GB `gp2` cifrado, retención automática 1 día) activo en producción (`enable_rds = true` en `prod.tfvars`, `false` en `staging.tfvars` usando Postgres local en contenedor), accesible únicamente desde el Security Group de la EC2 y con SSL obligatorio (`?sslmode=require`).
  * **Backups Cifrados en S3:** bucket privado por ambiente (`terraform/s3_backups.tf`) con cifrado `AES256`, versionado y *lifecycle* de 30 días, alimentado por cron diario desde [`scripts/ci_deploy_ssm.sh`](scripts/ci_deploy_ssm.sh).
  * **Registry & Secretos:** Amazon ECR con `IMMUTABLE` tags, `scan_on_push = true` y *lifecycle policy* (máx. 2 imágenes); contraseñas y `DATABASE_URL` autogenerados en **AWS SSM Parameter Store (`SecureString`)**.
  * **State Remoto:** Backend S3 cifrado con locking nativo (`use_lockfile = true`, sin DynamoDB).
* **Pipeline CI/CD (GitHub Actions + OIDC + Digger + CodeRabbit):**
  * Autenticación **OIDC sin llaves AWS estáticas**, con roles dedicados de mínimo privilegio (`career-agent-gh-plan` y `career-agent-gh-deploy`). El *Service-Linked Role* global `AWSServiceRoleForRDS` se provisiona una sola vez a nivel de cuenta para no otorgar `iam:CreateServiceLinkedRole` al rol de deploy.
  * **Security Gates en PR y push:** `pytest`, **Trivy** (secretos, misconfiguración IaC, vulnerabilidades de imagen y generación de **SBOM CycloneDX**), **Checkov** (SOC 2 / HIPAA / ISO 27001), **GitGuardian**, **Digger** (`terraform plan` por ambiente) y **CodeRabbit**.
  * **Promoción estricta en 2 etapas (`feature` → `staging` → `main`):** todo PR entra primero a `staging` (ejecuta `CI` + `Deploy & Test Staging` vía [`scripts/ci_deploy_ssm.sh`](scripts/ci_deploy_ssm.sh)); tras validarlo, un PR `staging` → `main` promueve la misma imagen ECR verificada a **Production** y ejecuta **auto-stop de Staging EC2** para mantener el consumo dentro de las 750 h/mes del Free Tier. Detalles en [`docs/CICD_SECURITY_STANDARDS.md`](docs/CICD_SECURITY_STANDARDS.md).

---

## Características del Motor Career Agent

* **Rastreo directo en 12 fuentes vivas (0 tokens de captura):**
  * **ATS oficiales:** Greenhouse, Ashby, Lever, **Teamtailor**, Breezy y SmartRecruiters — configurables en [`perfil/empresas-target.yaml`](perfil/empresas-target.yaml).
  * **Portales remotos públicos:** Get on Board, We Work Remotely, Jobicy, RemoteOK, Remotive y Himalayas.
  * **Filtros duros previos a la IA:** descarta vacantes presenciales/híbridas, restringidas a un país externo (*US Only / EU Only / UK Only*) y cargos fuera de perfil antes de gastar tokens.
* **Matriz Multi-Agente por Rol:**
  * Configura proveedor y modelo distinto por rol (`perfil-tracker`, `buscador-ofertas`, `adaptador-cv`, `preparador-entrevistas`) con **OpenRouter** (incluidos modelos `:free`), **Google Gemini**, **Anthropic Claude**, **OpenAI** u **Ollama local**.
* **Command Center Web (7 módulos):**
  1. **Mi Perfil & CV:** ingesta de LinkedIn PDF/CV, síntesis de **Perfil Maestro + Impact Log en Neo4j** con veracidad estricta y generación de CV Base PDF.
  2. **Tablero Kanban:** Drag & Drop (`Evaluada → CV Listo → Postulado → Entrevista HR → Técnica/Oferta`), desglose 0–100, logros GraphRAG y visor PDF embebido.
  3. **Buscar y Analizar:** lanzador multi-fuente con consola en vivo + analizador de URLs con IA.
  4. **Radar Neo4j:** fortalezas cubiertas vs. brechas de mercado + consultas Cypher.
  5. **Rechazados / Archivo:** historial completo con motivos y restauración en 1 clic.
  6. **API Keys & IA:** gestión de llaves por rol y prueba de conexión.
  7. **Cómo Funciona:** checklist interactivo de puesta en marcha.

---

## Inicio Rápido Local (Docker Compose)

### Requisitos
* Docker y Docker Compose v2+ (`docker compose version`)
* Una API Key de IA — recomendada **OpenRouter** (`https://openrouter.ai/keys`, soporta modelos `:free`) o **Google AI Studio** (`https://aistudio.google.com/apikey`).

### Pasos

```bash
# 1. Clonar el repositorio
git clone https://github.com/felipevergara19/career-agent.git
cd career-agent

# 2. Preparar carpetas locales, .env y plantillas de perfil
chmod +x scripts/setup.sh
./scripts/setup.sh

# 3. Completa tu perfil real (ignorado por Git)
#    - perfil/perfil-maestro.md
#    - perfil/preferencias.md
#    - perfil/empresas-target.yaml

# 4. Construir y levantar PostgreSQL, Neo4j y Career App
docker compose up -d --build

# 5. Sincronizar datos hacia PostgreSQL y Neo4j
docker compose exec -T career-app python3 scripts/db_sync.py --all
```

* **Dashboard Command Center:** `http://localhost:8000`
* **Neo4j Browser:** `http://localhost:7474`

---

## Despliegue en la Nube (AWS Free Tier + Cloudflare Zero Trust)

1. **Roles OIDC y cuenta base (mínimo privilegio):** crea `career-agent-gh-plan` y `career-agent-gh-deploy` en tu cuenta AWS con `token.actions.githubusercontent.com`, junto con el *Service-Linked Role* global `AWSServiceRoleForRDS` (`rds.amazonaws.com`).
2. **GitHub Environments, Variables y Secrets:**
   * Environments: `staging` y `production`.
   * Variables: `AWS_REGION`, `CF_ACCESS_TEAM_DOMAIN`, `PRIMARY_OWNER_EMAIL`.
   * Secrets: `AWS_PLAN_ROLE_ARN`, `AWS_DEPLOY_ROLE_ARN`, `ALLOWED_CIDR` (opcional si usas Tunnel), `CLOUDFLARE_TUNNEL_TOKEN_PROD`, `CF_ACCESS_AUD_PROD`.
3. **Flujo CI/CD en 2 etapas:** abre un PR desde tu rama de trabajo hacia `staging` para validar `Digger` (`staging/plan` y `prod/plan`), `Trivy`, `Checkov`, `GitGuardian` y `pytest`. Al hacer merge a `staging`, se despliega y verifica el ambiente **Staging**. Luego abre un PR `staging` → `main` para promover a **Production** (crea/actualiza RDS, S3 backups, despliega vía SSM sin reconstruir la imagen y apaga la EC2 de staging).

---

## Estructura del Repositorio

```text
.
├── .github/workflows/
│   ├── ci-cd.yml                   # CI (pytest, Trivy, Checkov, SBOM) + Staging → Prod vía SSM
│   └── digger.yml                  # Terraform Plan/Apply en PRs con Digger (Open-Source)
├── digger.yml                      # Configuración de proyectos staging y prod para Digger
├── .coderabbit.yaml                # Revisión automática de PRs con reglas DevSecOps
├── terraform/                      # IaC AWS Free Tier (EC2, RDS, S3 Backups, ECR, SG 0-ingress, IAM, SSM)
│   └── envs/                       # Variables y backends S3 separados para staging y prod
├── docs/
│   └── CICD_SECURITY_STANDARDS.md  # Estándares de seguridad y flujo Staging → Production
├── app/
│   ├── main.py                     # API FastAPI multi-tenant + Dashboard
│   ├── auth.py                     # Verificación JWT RS256 de Cloudflare Access + aislamiento tenant
│   ├── middleware_security.py      # Security Headers + Audit Logging JSON
│   └── static/index.html           # Frontend Command Center + Logout SSO
├── tests/                          # Pruebas smoke y de seguridad/multi-tenant (pytest)
├── Dockerfile                      # Imagen Python 3.12 non-root (appuser) + Chromium + HEALTHCHECK
├── docker-compose.yml              # Stack local (postgres, neo4j, career-app)
├── docker-compose.cloud.yml        # Stack nube hardened (cap_drop ALL, límites RAM, cloudflared, local-db)
├── perfil/
│   ├── empresas-target.yaml        # Catálogo de empresas/ATS
│   └── perfil-maestro.example.md   # Plantilla sanitizada de perfil
├── scripts/                        # Motor Python + ci_deploy_ssm.sh (deploy unificado vía SSM)
└── AGENTS.md / DESIGN.md           # Protocolo multi-agente y sistema de diseño
```

---

## Privacidad y Seguridad

* **Cero datos personales o secretos en Git:** `.gitignore` excluye `.env`, `.env.runtime`, `postulaciones/.ai-config.json`, `perfil/*` (excepto ejemplos), `ofertas/`, `cvs-generados/`, `entrevistas/` y `postulaciones/`.
* En la nube, la migración de datos personales se realiza vía transferencia cifrada (S3 privado con SSE-AES256 + URL prefirmada temporal + verificación `SHA-256` por SSM) sin pasar nunca por Git.

---

## Licencia

MIT — revisa [`LICENSE`](LICENSE).
