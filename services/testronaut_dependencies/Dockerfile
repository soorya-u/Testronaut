FROM python:3.13-slim

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1 \
  PYTHONUNBUFFERED=1 

RUN apt update

RUN pip install uv

COPY services/testronaut_dependencies/pyproject.toml services/testronaut_dependencies/uv.lock* ./testronaut_dependencies/

RUN uv pip install --system --no-cache -e ./testronaut_dependencies

COPY services/testronaut_dependencies/app ./testronaut_dependencies/app

RUN touch testronaut_dependencies/__init__.py

ENV PYTHONPATH="/app"

EXPOSE 10000

ENTRYPOINT ["uv", "run", "/app/testronaut_dependencies/app/main.py", "--host", "0.0.0.0", "--port", "10000"]
