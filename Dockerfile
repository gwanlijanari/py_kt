FROM python:3.12-slim

ENV PYTHONUNBUFFERED=1

WORKDIR /app

COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 8000

CMD ["sh", "-c", "alembic stamp f1290a5378e9 && alembic upgrade head && (celery -A celery_app worker --pool=solo &) && uvicorn main:app --host 0.0.0.0 --port ${PORT:-8080}"]
