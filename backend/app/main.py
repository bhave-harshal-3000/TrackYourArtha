from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.database import engine, Base
from app.routes.subscriptions import router as subscription_router

# ──────────────────────────────────────────────
# Create FastAPI application
# ──────────────────────────────────────────────

app = FastAPI(
    title=settings.APP_NAME,
    description="Subscription Tracker & Renewal Dashboard API",
    version="1.0.0",
)

# ──────────────────────────────────────────────
# CORS — allow frontend to call the API
# ──────────────────────────────────────────────

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Permissive for local dev; lock down in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ──────────────────────────────────────────────
# Register routes
# ──────────────────────────────────────────────

app.include_router(subscription_router, prefix="/api", tags=["Subscriptions"])

# ──────────────────────────────────────────────
# Startup — create tables if they don't exist
# ──────────────────────────────────────────────

@app.on_event("startup")
def on_startup():
    """Create all database tables on application startup."""
    Base.metadata.create_all(bind=engine)


# ──────────────────────────────────────────────
# Health check
# ──────────────────────────────────────────────

@app.get("/api/health", tags=["Health"])
def health_check():
    """Simple health check endpoint."""
    return {"status": "healthy", "app": settings.APP_NAME}
