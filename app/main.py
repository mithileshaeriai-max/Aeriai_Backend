"""
FastAPI Main Application
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from .database import init_db
from .routes import generate
from .routes import research
from .config import get_settings

settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    print("🚀 Starting AI Question Generator API...")
    init_db()
    print("✅ Database initialized")
    yield
    print("👋 Shutting down...")


app = FastAPI(
    title="AI Question Generator API",
    description="Market research question generation using Claude AI",
    version="2.0.0",
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(generate.router)
app.include_router(research.router)


@app.get("/")
async def root():
    return {
        "status": "online",
        "service": "AI Question Generator",
        "version": "2.0.0",
        "endpoints": {
            "legacy": "/api/v1/generate",
            "research": "/api/v1/research/generate"
        }
    }


@app.get("/health")
async def health():
    return {
        "status": "healthy",
        "database": "connected",
        "ai": "claude"
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=settings.DEBUG)