resource "aws_security_group" "app" {
  name_prefix = "${local.name_prefix}-sg-"
  description = "Least-privilege security group for Career Agent (${var.env}) - no SSH, restricted dashboard access"
  vpc_id      = data.aws_vpc.platform.id
  ingress     = []

  lifecycle {
    create_before_destroy = true
  }

  #trivy:ignore:AWS-0104 -- EC2 requires outbound HTTPS (443) to ECR, SSM, Docker Hub, ATS APIs, and AI providers
  egress {
    description = "HTTPS outbound for ECR, SSM, Docker Hub, ATS APIs, and AI providers"
    from_port   = 443
    to_port     = 443
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }

  #trivy:ignore:AWS-0104 -- Cloudflare Tunnel (cloudflared) requires outbound TCP 7844 to Cloudflare Edge
  egress {
    description = "Cloudflare Tunnel (cloudflared) outbound to Cloudflare Edge"
    from_port   = 7844
    to_port     = 7844
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }

  tags = {
    Name = "${local.name_prefix}-sg"
  }
}

resource "aws_vpc_security_group_ingress_rule" "app_legacy" {
  count             = var.enable_cloudflare_tunnel ? 0 : 1
  security_group_id = aws_security_group.app.id
  description       = "Career Agent Web Dashboard and API (restricted CIDR when Cloudflare Tunnel is disabled)"
  from_port         = var.app_port
  to_port           = var.app_port
  ip_protocol       = "tcp"
  cidr_ipv4         = var.allowed_cidr
}
