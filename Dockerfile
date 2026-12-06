
FROM python:3.11-slim

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV VOICEGUARD_DATABASE_URL=sqlite:////app/data/voiceguard.db

COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

COPY src ./src

RUN mkdir -p /app/data

EXPOSE 8000

CMD ["python", "-m", "uvicorn", "voiceguard.main:app", "--app-dir", "src", "--host", "0.0.0.0", "--port", "8000"]
