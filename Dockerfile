# Stage 1: Build React frontend

FROM node:22-bookworm-slim AS frontend-builder

WORKDIR /build/frontend

COPY frontend/package.json frontend/package-lock.json ./

RUN npm ci --include=dev

COPY frontend/ ./

RUN npm run build


# Stage 2: Python backend

FROM python:3.13-slim

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

ENV SERVE_FRONTEND=1
ENV PUBLIC_DEMO=1

WORKDIR /app/backend

COPY backend/requirements.txt ./

RUN python -m pip install --no-cache-dir -r requirements.txt

COPY backend/ ./

COPY --from=frontend-builder /build/frontend/dist /app/frontend/dist

RUN useradd --create-home appuser

USER appuser

EXPOSE 10000

CMD ["sh", "-c", "exec uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-10000} --workers 1 --no-access-log"]