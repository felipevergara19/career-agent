output "instance_id" {
  description = "EC2 instance ID (used by SSM deployment)"
  value       = aws_instance.app.id
}

output "public_ip" {
  description = "Public IP of the Career Agent EC2 instance"
  value       = aws_instance.app.public_ip
}

output "dashboard_url" {
  description = "URL of the Career Agent dashboard"
  value       = "http://${aws_instance.app.public_ip}:${var.app_port}"
}

output "ecr_repository_url" {
  description = "ECR repository URL for Career Agent container images"
  value       = aws_ecr_repository.app.repository_url
}

output "ssm_prefix" {
  description = "SSM Parameter Store prefix for runtime secrets"
  value       = local.ssm_prefix
}

output "backups_bucket_name" {
  description = "S3 bucket name for encrypted daily backups"
  value       = aws_s3_bucket.backups.id
}

output "rds_endpoint" {
  description = "RDS PostgreSQL endpoint (when enable_rds = true)"
  value       = var.enable_rds ? aws_db_instance.postgres[0].endpoint : ""
}
