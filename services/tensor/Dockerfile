FROM python:3.12-slim

RUN apt-get update && apt-get install -y --no-install-recommends \
build-essential \
git \
curl \
libffi-dev \
libssl-dev \
rustc \
cargo \
&& rm -rf /var/lib/apt/lists/*

WORKDIR /app

RUN pip install uv

COPY pyproject.toml uv.lock ./

RUN uv pip install --system --no-cache -e .

COPY . .

ENV PYTHONPATH=src
ENV HF_HOME=/app/.cache/huggingface

ARG EMBEDDING_MODEL

ENV EMBEDDING_MODEL=${EMBEDDING_MODEL}

RUN python3 src/testro_tensor/scripts/init.py

ENTRYPOINT ["python3", "src/testro_tensor/main.py"]
