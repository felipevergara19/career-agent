variable "aws_region" {
  description = "AWS region where resources are deployed"
  type        = string
  default     = "us-east-1"
}

variable "env" {
  description = "Deployment environment (staging or prod)"
  type        = string

  validation {
    condition     = contains(["staging", "prod"], var.env)
    error_message = "env must be either 'staging' or 'prod'."
  }
}

variable "vpc_name" {
  description = "Name tag of the existing platform VPC to reuse"
  type        = string
  default     = "knack-sandbox-vpc"
}

variable "instance_type" {
  description = "EC2 instance type (Free Tier: t3.micro or t2.micro)"
  type        = string
  default     = "t3.micro"
}

variable "root_volume_size_gb" {
  description = "Root EBS volume size in GB (keep <= 15 GB per env so staging+prod <= 30 GB Free Tier)"
  type        = number
  default     = 15
}

variable "allowed_cidr" {
  description = "CIDR block allowed to access the Career Agent dashboard (port 8000)"
  type        = string
  default     = "127.0.0.1/32"
}

variable "app_port" {
  description = "Port exposed by FastAPI / Uvicorn"
  type        = number
  default     = 8000
}

variable "enable_cloudflare_tunnel" {
  description = "When true, closes all inbound ports on EC2 Security Group (traffic flows exclusively through Cloudflare Tunnel)"
  type        = bool
  default     = false
}

variable "enable_rds" {
  description = "When true, provisions a Free Tier RDS PostgreSQL 16 instance in private subnets (use only in prod to stay within 1 free RDS instance)"
  type        = bool
  default     = false
}
