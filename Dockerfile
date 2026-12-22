# ==============================================================================
# DeepSupport V5: Unified Multi-Framework Causal & Deep Learning Container
# Basis: Debian 12 (Bookworm) Slim mit Python 3.12
# ==============================================================================

FROM python:3.12-slim

LABEL maintainer="Wilfried Keller"
LABEL description="DeepSupport V5 Research Environment for Causal Inference, Survival Analysis, and Deep Learning"

ENV DEBIAN_FRONTEND=noninteractive
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV PYTHONPATH=/app/src
ENV TF_ENABLE_ONEDNN_OPTS=0

RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    libgomp1 \
    git \
    procps \
    curl \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

RUN pip install --no-cache-dir --upgrade pip

COPY pyproject.toml README.md LICENSE ./
COPY src/ ./src/
COPY tests/ ./tests/

RUN pip install --no-cache-dir --index-url https://download.pytorch.org/whl/cpu torch \
    && pip install --no-cache-dir -e ".[dl,dev]"

CMD ["python", "-m", "deepsupport.runners.run_quickstart_demo"]
