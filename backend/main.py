from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from core.config import settings
from core.database import create_tables
from routers import auth, tarot, astrology, numerology, readings, tokens, admin

app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register routers
app.include_router(auth.router,       prefix="/api")
app.include_router(tarot.router,      prefix="/api")
app.include_router(astrology.router,  prefix="/api")
app.include_router(numerology.router, prefix="/api")
app.include_router(readings.router,   prefix="/api")
app.include_router(tokens.router,     prefix="/api")
app.include_router(admin.router,      prefix="/api")


@app.get("/api/health")
def health_check():
    return {"status": "ok", "app": settings.app_name, "version": settings.app_version}


@app.on_event("startup")
def on_startup():
    """Tạo bảng DB khi khởi động (idempotent)."""
    create_tables()
