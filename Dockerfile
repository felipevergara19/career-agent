FROM public.ecr.aws/docker/library/python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    CHROME_BIN=/usr/bin/chromium \
    HOME=/tmp

# Dependencias del sistema: Chromium para renderizar CVs HTML -> PDF y curl para healthchecks
RUN apt-get update && apt-get upgrade -y --no-install-recommends && apt-get install -y --no-install-recommends \
    chromium \
    curl \
    fonts-liberation \
    fonts-dejavu-core \
    && rm -rf /var/lib/apt/lists/*

# Usuario no-root (UID 1000 para coincidir con bind-mounts en EC2 y local)
RUN groupadd --gid 1000 appuser \
    && useradd --uid 1000 --gid 1000 --shell /bin/bash --create-home appuser

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copiar únicamente el código del motor y catálogo público de empresas ATS (los datos personales viven en /app/data/tenants/<id>)
COPY AGENTS.md CLAUDE.md agentes.yaml ./
COPY scripts/ ./scripts/
COPY app/ ./app/
COPY .agents/ ./.agents/
RUN mkdir -p /app/.locks /app/logs /app/perfil /app/ofertas /app/cvs-generados /app/postulaciones /app/entrevistas
COPY perfil/empresas-target.yaml ./perfil/empresas-target.yaml
RUN chown -R appuser:appuser /app

USER appuser

EXPOSE 8000

HEALTHCHECK --interval=30s --timeout=5s --start-period=15s --retries=3 \
    CMD curl -fsS http://localhost:8000/api/health || exit 1

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
