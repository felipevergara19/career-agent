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
