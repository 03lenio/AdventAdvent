# Flask-Backend (reine JSON-API). Das Frontend hat sein eigenes Image: frontend/Dockerfile
FROM python:3.13-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    ADVENT_DB=/data/advent.db

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY backend/ ./backend/

RUN useradd --create-home appuser && mkdir /data && chown appuser /data
USER appuser

VOLUME /data
EXPOSE 8000

# Ein Worker reicht und vermeidet SQLite-Schreibkonflikte; Threads für Parallelität.
CMD ["gunicorn", "--bind", "0.0.0.0:8000", "--workers", "1", "--threads", "4", "backend.app:app"]
