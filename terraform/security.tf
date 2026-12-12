resource "aws_security_group" "app" {
  name        = "${local.name_prefix}-sg"
  description = "Least-privilege security group for Career Agent (${var.env}) - no SSH, restricted dashboard access"
  vpc_id      = data.aws_vpc.platform.id

  ingress {
    description = "Career Agent Web Dashboard and API (restricted CIDR)"
    from_port   = var.app_port
    to_port     = var.app_port
    protocol    = "tcp"
    cidr_blocks = [var.allowed_cidr]
  }

  egress {
    description = "HTTPS outbound for ECR, SSM, Docker Hub, ATS APIs, and AI providers"
    from_port   = 443
    to_port     = 443
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }

  egress {
    description = "HTTP outbound for OS package mirrors"
    from_port   = 80
    to_port     = 80
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }

  tags = {
    Name = "${local.name_prefix}-sg"
  }
}
