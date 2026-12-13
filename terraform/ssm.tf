resource "random_password" "postgres" {
  length  = 24
  special = false
}

resource "random_password" "neo4j" {
  length  = 24
  special = false
}

resource "aws_ssm_parameter" "postgres_password" {
  name        = "${local.ssm_prefix}/postgres_password"
  description = "PostgreSQL password for Career Agent (${var.env})"
  type        = "SecureString"
  value       = random_password.postgres.result
}

resource "aws_ssm_parameter" "neo4j_password" {
  name        = "${local.ssm_prefix}/neo4j_password"
  description = "Neo4j password for Career Agent (${var.env})"
  type        = "SecureString"
  value       = random_password.neo4j.result
}

resource "aws_ssm_parameter" "database_url" {
  name        = "${local.ssm_prefix}/database_url"
  description = "PostgreSQL connection URI for Career Agent (${var.env})"
  type        = "SecureString"
  value = var.enable_rds ? (
    "postgresql://career:${random_password.postgres.result}@${aws_db_instance.postgres[0].endpoint}/career_agent?sslmode=require"
    ) : (
    "postgresql://career:${random_password.postgres.result}@postgres:5432/career_agent"
  )
}
