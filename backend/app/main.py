
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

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


@app.get("/", tags=["System"])
def welcome():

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
