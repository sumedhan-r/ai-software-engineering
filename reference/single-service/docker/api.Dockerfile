# HTTP API image. Build context is reference/single-service/ (see ../compose.yaml):
#   docker build -f docker/api.Dockerfile .
FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1

WORKDIR /app

COPY backend/pyproject.toml backend/README.md /build/
COPY backend/src/ /build/src/
RUN pip install --no-cache-dir /build && rm -rf /build

EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
