# Estándares de Seguridad, Ambientes y CI/CD (AWS Free Tier)

Este documento define las reglas obligatorias de arquitectura, seguridad (alineadas a **SOC 2, HIPAA e ISO 27001**) y operación **FinOps (\$0/mes)** para evitar *config drift* y fallos entre `staging` y `prod`.

---

## 1. Reglas de Ambientes (`staging` ↔ `prod`)
1. **Paridad de Configuración (12-Factor App):** `staging` y `prod` deben ejecutar exactamente el mismo flujo de despliegue, flags (`awslogs`, `cloudflared`, `MULTI_TENANT_MODE`) y arquitectura de Security Group. Solo cambian los datos y que `staging` se detiene al finalizar.
2. **Aislamiento de Estado y Secretos:** cada ambiente mantiene su propio `terraform.tfstate` en S3 (`use_lockfile = true`), su propio prefijo SSM (`/career-agent/<env>/*`), su propio Log Group (`/career-agent/<env>/app`) y su propia base de datos con **Row-Level Security (RLS)**.
3. **Cambios seguros en Terraform:** usar `name_prefix` + `lifecycle { create_before_destroy = true }` en recursos con atributos `ForceNew` (como `aws_security_group`) y revisar siempre el comentario de `terraform-plan` (`0 to destroy`) en el PR antes de aprobarlo.

---

## 2. Reglas de Pipeline CI/CD
4. **DRY (Don't Repeat Yourself):** `staging` y `prod` nunca duplican scripts de despliegue. Ambos invocan el mismo script parametrizado ([`scripts/ci_deploy_ssm.sh`](../scripts/ci_deploy_ssm.sh)) pasando únicamente el ambiente.
5. **Build Once, Deploy Many:** la imagen Docker se construye, se escanea con **Trivy** y genera su **SBOM CycloneDX** una sola vez al hacer merge a `staging`; al promover el PR `staging -> main`, `prod` promueve exactamente esa misma imagen verificada desde el ECR de `staging` (sin reconstruir).
6. **Gates de Seguridad obligatorios en PR:** `ruff` + `pytest` + `pip-audit` + Trivy (`secret,misconfig`, imagen en PRs a `staging`) + Checkov (SOC 2 / HIPAA / ISO 27001) + `tflint` + `terraform fmt/validate/plan` (`staging` o `prod` según la rama destino).
7. **Flujo desacoplado (`staging -> main`) y Resiliencia e Idempotencia:**
   - `push` a `staging` despliega solo en `staging` (para validación real); `push` a `main` (vía PR desde `staging`) despliega en `prod` y detiene (`stop`, sin destruir) la EC2 de `staging`.
   - Esperar `cloud-init status --wait` antes de ejecutar `docker compose` vía SSM en instancias recién creadas.
   - Usar tags inmutables únicos (`<sha>-<run_number>`) en ECR (`image_tag_mutability = "IMMUTABLE"`).
   - Usar `paths-ignore: ['*.md']` en `push` para no disparar deploys por cambios de documentación.

---

## 3. Reglas de Seguridad y FinOps (\$0/mes)
8. **OIDC y Mínimo Privilegio (PoLP):** cero llaves AWS estáticas en GitHub; roles OIDC dedicados (`career-agent-gh-plan` y `career-agent-gh-deploy`).
9. **Zero Trust & Cero Puertos Entrantes:** sin SSH (puerto 22 cerrado), sin puertos HTTP públicos cuando `enable_cloudflare_tunnel = true` (todo el tráfico entra por Cloudflare Tunnel + Cloudflare Access SSO con validación JWT RS256), IMDSv2 obligatorio, EBS/ECR/SSM cifrados y contenedores no-root (`cap_drop: [ALL]`, `no-new-privileges`).
10. **Control de Costos Free Tier:**
    - `t3.micro` en `prod` (1 instancia $\le 750$ h/mes gratis; apagable bajo demanda cuando no se usa).
    - Auto-start de `staging` al iniciar pruebas y auto-stop al finalizar `prod` (**\$0 de cómputo en reposo**).
    - EBS de 15 GB por ambiente ($15 + 15 = 30\text{ GB}$ gratis) y *lifecycle policy* de máx. 2 imágenes en ECR ($\le 500\text{ MB}$ gratis).
