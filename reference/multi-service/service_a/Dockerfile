# Build from reference/multi-service/ (see compose.yaml), so shared/ is in the build context:
#   docker build -f service_a/Dockerfile .
FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1

WORKDIR /app

COPY shared/ /build/shared/
COPY service_a/ /build/service_a/
RUN pip install --no-cache-dir "/build/shared[fastapi]" /build/service_a && rm -rf /build

EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
