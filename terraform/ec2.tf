resource "aws_cloudwatch_log_group" "app" {
  name              = "/career-agent/${var.env}/app"
  retention_in_days = 30
}

resource "aws_instance" "app" {
  ami                         = data.aws_ami.al2023.id
  instance_type               = var.instance_type
  subnet_id                   = sort(data.aws_subnets.public.ids)[0]
  vpc_security_group_ids      = [aws_security_group.app.id]
  iam_instance_profile        = aws_iam_instance_profile.ec2.name
  associate_public_ip_address = true

  metadata_options {
    http_endpoint               = "enabled"
    http_tokens                 = "required" # Enforce IMDSv2
    http_put_response_hop_limit = 2
  }

  root_block_device {
    volume_type           = "gp3"
    volume_size           = var.root_volume_size_gb
    encrypted             = true
    delete_on_termination = true
  }

  user_data = <<-EOF
    #!/bin/bash
    set -euxo pipefail

    # 1. Configure 2 GB swap so Postgres + Neo4j + FastAPI + Chromium fit comfortably on Free Tier 1 GB RAM
    if [ ! -f /swapfile ]; then
      dd if=/dev/zero of=/swapfile bs=128M count=16
      chmod 600 /swapfile
      mkswap /swapfile
      swapon /swapfile
      echo '/swapfile swap swap defaults 0 0' >> /etc/fstab
    fi

    # 2. Install Docker, Docker Compose v2 plugin & enable automatic security patching (ISO 27001 / SOC 2)
    dnf update -y --security
    dnf install -y docker dnf-automatic
    sed -i 's/upgrade_type = default/upgrade_type = security/' /etc/dnf/automatic.conf
    sed -i 's/apply_updates = no/apply_updates = yes/' /etc/dnf/automatic.conf
    systemctl enable --now dnf-automatic.timer
    systemctl enable --now docker

    mkdir -p /usr/local/lib/docker/cli-plugins
    curl -SL "https://github.com/docker/compose/releases/download/v2.32.4/docker-compose-linux-x86_64" \
      -o /usr/local/lib/docker/cli-plugins/docker-compose
    chmod +x /usr/local/lib/docker/cli-plugins/docker-compose

    # 3. Prepare persistent directories for Career Agent (non-root UID 1000)
    mkdir -p /opt/career-agent/data/{perfil,ofertas,cvs-generados,postulaciones,entrevistas,logs,.locks}
    chown -R 1000:1000 /opt/career-agent/data
  EOF

  user_data_replace_on_change = false

  lifecycle {
    ignore_changes = [ami]
  }

  tags = {
    Name = "${local.name_prefix}-ec2"
  }
}
