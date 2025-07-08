FROM python:3.13-alpine

RUN apk add --no-cache build-base libffi-dev openssl-dev

WORKDIR /app

RUN pip install uv

COPY pyproject.toml uv.lock ./

RUN uv pip install --system --no-cache -e .

COPY . .

ENV PYTHONPATH=src

ENTRYPOINT ["python3", "src/testronaut/main.py"]
