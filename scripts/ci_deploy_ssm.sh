#!/usr/bin/env bash
# Unified, parameterized SSM deployment script for Staging and Production (DRY).
# Required env vars:
#   APP_ENV, AWS_REGION, INSTANCE_ID, ECR_URL, SSM_PREFIX, IMAGE_URI
# Optional env vars:
#   USE_RDS, BACKUPS_BUCKET, CLOUDFLARE_TUNNEL_TOKEN, CF_ACCESS_TEAM_DOMAIN,
#   CF_ACCESS_AUD, PRIMARY_OWNER_EMAIL, GEMINI_API_KEY, OPENROUTER_API_KEY

set -euo pipefail

: "${APP_ENV:?APP_ENV is required (staging|prod)}"
: "${AWS_REGION:?AWS_REGION is required}"
: "${INSTANCE_ID:?INSTANCE_ID is required}"
: "${ECR_URL:?ECR_URL is required}"
: "${SSM_PREFIX:?SSM_PREFIX is required}"
: "${IMAGE_URI:?IMAGE_URI is required}"

REGISTRY="${ECR_URL%/*}"
COMPOSE_B64="$(base64 -w0 docker-compose.cloud.yml)"

MULTI_TENANT="false"
if [ -n "${CF_ACCESS_AUD:-}" ]; then
  MULTI_TENANT="true"
fi

COMPOSE_PROFILES=""
if [ "${USE_RDS:-false}" != "true" ]; then
  COMPOSE_PROFILES="${COMPOSE_PROFILES} --profile local-db"
fi
if [ -n "${CLOUDFLARE_TUNNEL_TOKEN:-}" ]; then
  COMPOSE_PROFILES="${COMPOSE_PROFILES} --profile cloudflare"
fi

echo "=== [${APP_ENV}] Ensuring EC2 ${INSTANCE_ID} is running ==="
STATE="$(aws ec2 describe-instances --region "${AWS_REGION}" --instance-ids "${INSTANCE_ID}" \
  --query "Reservations[0].Instances[0].State.Name" --output text)"
if [ "${STATE}" = "stopped" ]; then
  aws ec2 start-instances --region "${AWS_REGION}" --instance-ids "${INSTANCE_ID}" >/dev/null
  aws ec2 wait instance-running --region "${AWS_REGION}" --instance-ids "${INSTANCE_ID}"
fi

echo "=== [${APP_ENV}] Waiting for SSM agent Online ==="
SSM_ONLINE="false"
for i in $(seq 1 30); do
  STATUS="$(aws ssm describe-instance-information --region "${AWS_REGION}" \
    --filters "Key=InstanceIds,Values=${INSTANCE_ID}" \
    --query "InstanceInformationList[0].PingStatus" --output text || true)"
  if [ "${STATUS}" = "Online" ]; then
    SSM_ONLINE="true"
    echo "SSM Agent is Online"
    break
  fi
  echo "Waiting for SSM agent (${i}/30): ${STATUS}"
  sleep 10
done
if [ "${SSM_ONLINE}" != "true" ]; then
  echo "ERROR: SSM Agent did not come online in time" >&2
  exit 1
fi

echo "=== [${APP_ENV}] Deploying ${IMAGE_URI} via SSM ==="
CMD_ID="$(aws ssm send-command \
  --region "${AWS_REGION}" \
  --instance-ids "${INSTANCE_ID}" \
  --document-name "AWS-RunShellScript" \
  --comment "Deploy Career Agent ${APP_ENV}" \
  --parameters commands="[
    \"set -euo pipefail\",
    \"cloud-init status --wait || true\",
    \"mkdir -p /opt/career-agent/data && chown -R 1000:1000 /opt/career-agent/data\",
    \"echo '${COMPOSE_B64}' | base64 -d > /opt/career-agent/docker-compose.cloud.yml\",
    \"PG_PASS=\$(aws ssm get-parameter --region ${AWS_REGION} --name ${SSM_PREFIX}/postgres_password --with-decryption --query Parameter.Value --output text)\",
    \"NEO_PASS=\$(aws ssm get-parameter --region ${AWS_REGION} --name ${SSM_PREFIX}/neo4j_password --with-decryption --query Parameter.Value --output text)\",
    \"DB_URL=\$(aws ssm get-parameter --region ${AWS_REGION} --name ${SSM_PREFIX}/database_url --with-decryption --query Parameter.Value --output text)\",
    \"cat > /opt/career-agent/.env.runtime <<EOF\",
    \"POSTGRES_USER=career\",
    \"POSTGRES_PASSWORD=\${PG_PASS}\",
    \"POSTGRES_DB=career_agent\",
    \"DATABASE_URL=\${DB_URL}\",
    \"NEO4J_AUTH=neo4j/\${NEO_PASS}\",
    \"BACKUPS_BUCKET=${BACKUPS_BUCKET:-}\",
    \"AWS_REGION=${AWS_REGION}\",
    \"CAREER_APP_IMAGE=${IMAGE_URI}\",
    \"APP_ENV=${APP_ENV}\",
    \"MULTI_TENANT_MODE=${MULTI_TENANT}\",
    \"CF_ACCESS_TEAM_DOMAIN=${CF_ACCESS_TEAM_DOMAIN:-}\",
    \"CF_ACCESS_AUD=${CF_ACCESS_AUD:-}\",
    \"PRIMARY_OWNER_EMAIL=${PRIMARY_OWNER_EMAIL:-}\",
    \"CLOUDFLARE_TUNNEL_TOKEN=${CLOUDFLARE_TUNNEL_TOKEN:-}\",
    \"GEMINI_API_KEY=${GEMINI_API_KEY:-}\",
    \"OPENROUTER_API_KEY=${OPENROUTER_API_KEY:-}\",
    \"EOF\",
    \"chmod 600 /opt/career-agent/.env.runtime\",
    \"if [ -n '${BACKUPS_BUCKET:-}' ]; then mkdir -p /etc/cron.d && echo '0 3 * * * root tar -czf /tmp/ca-bak.tar.gz -C /opt/career-agent data && aws s3 cp /tmp/ca-bak.tar.gz s3://${BACKUPS_BUCKET}/daily/data-\$(date +\\%F).tar.gz --sse AES256 --region ${AWS_REGION} && rm -f /tmp/ca-bak.tar.gz' > /etc/cron.d/career-agent-backup && chmod 644 /etc/cron.d/career-agent-backup; fi\",
    \"aws ecr get-login-password --region ${AWS_REGION} | docker login --username AWS --password-stdin ${REGISTRY}\",
    \"cd /opt/career-agent && docker compose ${COMPOSE_PROFILES} --env-file .env.runtime -f docker-compose.cloud.yml pull\",
    \"cd /opt/career-agent && docker compose ${COMPOSE_PROFILES} --env-file .env.runtime -f docker-compose.cloud.yml up -d --remove-orphans\",
    \"docker image prune -f\",
    \"for i in \$(seq 1 24); do if curl -fsS http://localhost:8000/api/health; then break; fi; sleep 5; done\",
    \"HEALTH=\$(curl -fsS http://localhost:8000/api/health)\",
    \"echo HEALTH=\${HEALTH}\",
    \"echo \${HEALTH} | grep -q '\\\"status\\\":\\\"ok\\\"'\",
    \"echo \${HEALTH} | grep -q '\\\"postgres\\\":true'\",
    \"echo \${HEALTH} | grep -q '\\\"neo4j\\\":true'\"
  ]" \
  --query "Command.CommandId" --output text)"

echo "SSM Command ID: ${CMD_ID}"
EXEC_STATUS="InProgress"
for i in $(seq 1 30); do
  EXEC_STATUS="$(aws ssm get-command-invocation --region "${AWS_REGION}" --command-id "${CMD_ID}" --instance-id "${INSTANCE_ID}" --query "Status" --output text 2>/dev/null || echo "Pending")"
  case "${EXEC_STATUS}" in
    Success|Failed|Cancelled|TimedOut|Undeliverable|Terminated)
      break
      ;;
  esac
  echo "Waiting for SSM command (${i}/30): ${EXEC_STATUS}"
  sleep 10
done
aws ssm get-command-invocation --region "${AWS_REGION}" --command-id "${CMD_ID}" --instance-id "${INSTANCE_ID}"
[ "${EXEC_STATUS}" = "Success" ]
