resource "aws_db_subnet_group" "postgres" {
  count       = var.enable_rds ? 1 : 0
  name        = "${local.name_prefix}-pg-subnets"
  description = "Private subnets for Career Agent RDS PostgreSQL (${var.env})"
  subnet_ids  = sort(data.aws_subnets.private.ids)

  tags = {
    Name = "${local.name_prefix}-pg-subnets"
  }
}

resource "aws_security_group" "rds" {
  count       = var.enable_rds ? 1 : 0
  name_prefix = "${local.name_prefix}-rds-sg-"
  description = "Allow PostgreSQL 5432 exclusively from Career Agent EC2 (${var.env})"
  vpc_id      = data.aws_vpc.platform.id

  lifecycle {
    create_before_destroy = true
  }

  tags = {
    Name = "${local.name_prefix}-rds-sg"
  }
}

resource "aws_vpc_security_group_ingress_rule" "rds_from_app" {
  count                        = var.enable_rds ? 1 : 0
  security_group_id            = aws_security_group.rds[0].id
  description                  = "PostgreSQL from Career Agent EC2 security group only"
  from_port                    = 5432
  to_port                      = 5432
  ip_protocol                  = "tcp"
  referenced_security_group_id = aws_security_group.app.id
}

resource "aws_db_instance" "postgres" {
  count                     = var.enable_rds ? 1 : 0
  identifier                = "${local.name_prefix}-pg"
  engine                    = "postgres"
  engine_version            = "16"
  instance_class            = "db.t4g.micro"
  allocated_storage         = 20
  storage_type              = "gp2"
  storage_encrypted         = true
  db_name                   = "career_agent"
  username                  = "career"
  password                  = random_password.postgres.result
  port                      = 5432
  publicly_accessible       = false
  multi_az                  = false
  db_subnet_group_name      = aws_db_subnet_group.postgres[0].name
  vpc_security_group_ids    = [aws_security_group.rds[0].id]
  backup_retention_period   = 1
  skip_final_snapshot       = var.env != "prod"
  final_snapshot_identifier = var.env == "prod" ? "${local.name_prefix}-final-snapshot" : null
  deletion_protection       = false
  apply_immediately         = true

  tags = {
    Name = "${local.name_prefix}-pg"
  }
}
