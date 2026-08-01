FROM python:3.12-slim

WORKDIR /app
COPY deployment_agent ./deployment_agent
COPY pyproject.toml ./pyproject.toml

ENV PHASE8_HOST=0.0.0.0 \
    PHASE8_PORT=8508 \
    PHASE8_LOG_PATH=/app/logs/phase08.jsonl

EXPOSE 8508
CMD ["python", "-m", "deployment_agent"]
