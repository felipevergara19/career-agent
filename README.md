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
    APP -->|"RLS SET LOCAL app.current_tenant"| PG[("PostgreSQL 16\nRow-Level Security")]
    APP --> NEO[("Neo4j 5\nGraphRAG")]
    APP -->|"data/tenants/{tenant_id}/"| EBS["EBS Cifrado (gp3)"]
```

### Pilares de Seguridad, DevSecOps y FinOps (\$0/mes)
* **Zero Trust & Cero Puertos Entrantes:**
  * Security Group de EC2 (`terraform/security.tf`) con **0 reglas de ingreso abiertas** (`enable_cloudflare_tunnel = true`); sin SSH (puerto 22 cerrado), administración remota 100% vía **AWS SSM**.
  * **Cloudflare Access (SSO)** en el borde + validación criptográfica **RS256 JWT** (`Cf-Access-Jwt-Assertion`) en [`app/auth.py`](app/auth.py) contra JWKS de Cloudflare.
* **Aislamiento Multi-Tenant:**
  * Derivación segura de `tenant_id` a partir del email verificado (`sha256(email)[:16]`), almacenamiento aislado en `tenants/<tenant_id>/` con protección anti *path-traversal*, y **PostgreSQL Row-Level Security (RLS)** en [`scripts/db_sync.py`](scripts/db_sync.py).
  * Middleware [`app/middleware_security.py`](app/middleware_security.py) con *Security Headers* (`HSTS`, `X-Frame-Options: DENY`, `X-Content-Type-Options: nosniff`) y *Audit Logging* JSON estructurado.
* **Infraestructura como Código (Terraform Free Tier):**
  * **Compute & Storage:** EC2 `t3.micro` (15 GB EBS `gp3` cifrado + 2 GB swap), **IMDSv2 obligatorio** (`http_tokens = "required"`), parches automáticos (`dnf-automatic`) y CloudWatch Logs (30 días).
  * **Registry & Secretos:** Amazon ECR con `IMMUTABLE` tags, `scan_on_push = true` y *lifecycle policy* (máx. 2 imágenes); contraseñas de BD autogeneradas en **AWS SSM Parameter Store (`SecureString`)**.
  * **State Remoto:** Backend S3 cifrado con locking nativo (`use_lockfile = true`, sin DynamoDB).
* **Pipeline CI/CD (GitHub Actions + OIDC + Digger + CodeRabbit):**
  * Autenticación **OIDC sin llaves AWS estáticas**, con roles dedicados de mínimo privilegio (`career-agent-gh-plan` y `career-agent-gh-deploy`).
  * **Security Gates en PR y push:** `pytest`, **Trivy** (secretos, misconfiguración IaC, vulnerabilidades de imagen y generación de **SBOM CycloneDX**), **Checkov** (SOC 2 / HIPAA / ISO 27001), **GitGuardian**, **Digger** (`terraform plan` por ambiente) y **CodeRabbit**.
  * **Promoción segura:** `CI` → `Deploy & Test Staging` (pruebas en vivo vía SSM) → `Deploy & Verify Production` (`main`) → **auto-stop de Staging EC2** para mantener el consumo dentro de las 750 h/mes del Free Tier.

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

1. **Roles OIDC (mínimo privilegio):** crea `career-agent-gh-plan` y `career-agent-gh-deploy` en tu cuenta AWS con `token.actions.githubusercontent.com`.
2. **GitHub Environments, Variables y Secrets:**
   * Environments: `staging` y `production`.
   * Variables: `AWS_REGION`, `CF_ACCESS_TEAM_DOMAIN`, `PRIMARY_OWNER_EMAIL`.
   * Secrets: `AWS_PLAN_ROLE_ARN`, `AWS_DEPLOY_ROLE_ARN`, `ALLOWED_CIDR` (opcional si usas Tunnel), `CLOUDFLARE_TUNNEL_TOKEN_PROD`, `CF_ACCESS_AUD_PROD`.
3. **Flujo CI/CD:** abre un PR hacia `main` para validar `Digger` (`staging/plan` y `prod/plan`), `Trivy`, `Checkov`, `GitGuardian` y `pytest`. Al hacer merge a `main`, el pipeline despliega y verifica **Staging** y luego promueve a **Production**.

---

## Estructura del Repositorio

```text
.
├── .github/workflows/
│   ├── ci-cd.yml                   # CI (pytest, Trivy, Checkov, SBOM) + Staging → Prod vía SSM
│   └── digger.yml                  # Terraform Plan/Apply en PRs con Digger (Open-Source)
├── digger.yml                      # Configuración de proyectos staging y prod para Digger
├── .coderabbit.yaml                # Revisión automática de PRs con reglas DevSecOps
├── terraform/                      # IaC AWS Free Tier (EC2, ECR, SG 0-ingress, IAM, SSM, CloudWatch)
│   └── envs/                       # Variables y backends S3 separados para staging y prod
├── app/
│   ├── main.py                     # API FastAPI multi-tenant + Dashboard
│   ├── auth.py                     # Verificación JWT RS256 de Cloudflare Access + aislamiento tenant
│   ├── middleware_security.py      # Security Headers + Audit Logging JSON
│   └── static/index.html           # Frontend Command Center
├── tests/                          # Pruebas smoke y de seguridad/multi-tenant (pytest)
├── Dockerfile                      # Imagen Python 3.12 non-root (appuser) + Chromium + HEALTHCHECK
├── docker-compose.yml              # Stack local (postgres, neo4j, career-app)
├── docker-compose.cloud.yml        # Stack nube hardened (cap_drop ALL, límites RAM, cloudflared)
├── perfil/
│   ├── empresas-target.yaml        # Catálogo de empresas/ATS
│   └── perfil-maestro.example.md   # Plantilla sanitizada de perfil
├── scripts/                        # Motor Python (estado, rastreador ATS, evaluador IA, db_sync, CV PDF)
└── AGENTS.md / DESIGN.md           # Protocolo multi-agente y sistema de diseño
```

---

## Privacidad y Seguridad

* **Cero datos personales o secretos en Git:** `.gitignore` excluye `.env`, `.env.runtime`, `postulaciones/.ai-config.json`, `perfil/*` (excepto ejemplos), `ofertas/`, `cvs-generados/`, `entrevistas/` y `postulaciones/`.
* En la nube, la migración de datos personales se realiza vía transferencia cifrada (S3 privado con SSE-AES256 + URL prefirmada temporal + verificación `SHA-256` por SSM) sin pasar nunca por Git.

---

## Licencia

MIT — revisa [`LICENSE`](LICENSE).
