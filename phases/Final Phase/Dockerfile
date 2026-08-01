FROM python:3.12-slim
WORKDIR /app
COPY . .
RUN pip install --no-cache-dir -r requirements.txt
EXPOSE 8000 8002
CMD ["uvicorn","telecom_agent.api.app:app","--host","0.0.0.0","--port","8000"]
