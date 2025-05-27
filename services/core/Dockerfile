FROM python:3.13-alpine

WORKDIR /app

RUN pip install uv

COPY pyproject.toml .
COPY uv.lock .

RUN uv sync

COPY . .

WORKDIR /app/src

EXPOSE 8000

ENTRYPOINT [ "uv", "run", "fastapi", "run", "testronaut" ]