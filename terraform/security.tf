resource "aws_security_group" "app" {
  name        = "${local.name_prefix}-sg"
  description = "Least-privilege security group for Career Agent (${var.env}) - no SSH, restricted dashboard access"
  vpc_id      = data.aws_vpc.platform.id

  dynamic "ingress" {
    for_each = var.enable_cloudflare_tunnel ? [] : [1]
    content {
      description = "Career Agent Web Dashboard and API (restricted CIDR when Cloudflare Tunnel is disabled)"
      from_port   = var.app_port
      to_port     = var.app_port
      protocol    = "tcp"
      cidr_blocks = [var.allowed_cidr]
    }
  }

  #trivy:ignore:AWS-0104 -- EC2 requires outbound HTTPS (443) to ECR, SSM, Docker Hub, ATS APIs, and AI providers
  egress {
    description = "HTTPS outbound for ECR, SSM, Docker Hub, ATS APIs, and AI providers"
    from_port   = 443
    to_port     = 443
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }

  tags = {
    Name = "${local.name_prefix}-sg"
  }
}
