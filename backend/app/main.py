import os

from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app.config import settings
from app.api.analyze import router as analyze_router


app = FastAPI(
    title="BriefReady AI API",
    description=(
        "AI-powered project requirement analysis "
        "and brief generation assistant "
        "by Team ByteDetectives."
    ),
    version=settings.app_version
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173"
    ],
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["*"]
)


app.include_router(analyze_router)


SERVE_FRONTEND = (
    os.getenv("SERVE_FRONTEND", "0") == "1"
)

FRONTEND_DIR = (
    Path(__file__).resolve().parents[2]
    / "frontend"
    / "dist"
)


if SERVE_FRONTEND:

    if not (FRONTEND_DIR / "index.html").is_file():

        raise RuntimeError(
            "Production frontend build is missing."
        )

    if (
        settings.ai_provider == "groq"
        and not settings.groq_api_key.get_secret_value()
    ):

        raise RuntimeError(
            "Groq API key is not configured."
        )


@app.get("/", tags=["System"])
def welcome():

    if SERVE_FRONTEND:

        return FileResponse(
            FRONTEND_DIR / "index.html"
        )

    return {
        "project": "BriefReady AI",
        "team": "ByteDetectives",
        "version": settings.app_version,
        "message": "Welcome to BriefReady AI Backend"
    }


@app.get("/api/health", tags=["System"])
def health_check():

    return {
        "status": "healthy",
        "service": "BriefReady AI Backend",
        "version": settings.app_version
    }


if SERVE_FRONTEND:

    app.mount(
        "/",
        StaticFiles(
            directory=str(FRONTEND_DIR),
            html=True
        ),
        name="frontend"
    )