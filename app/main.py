"""
FastAPI Main Application Entry Point for Digital Twin for Personal Health.
Course: Software Engineering Course Project (PEF26)
Group: Muntasha Samoo (S24CSC011) & Zuhaib Rasool (S24CSC018)
"""
import os
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

from app.config import settings
from app.database.db import init_db, seed_demo_data
from app.api.routes_auth import router as auth_router
from app.api.routes_consent import router as consent_router
from app.api.routes_wearables import router as wearables_router
from app.api.routes_twin import router as twin_router
from app.api.routes_alerts import router as alerts_router
from app.api.routes_doctor import router as doctor_router
from app.api.routes_admin import router as admin_router
from app.api.routes_reports import router as reports_router

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: Initialize Database and Seed Baseline Data
    init_db()
    seed_demo_data()
    print("Database initialized and demo data seeded successfully!")
    yield

# Ensure DB is initialized even on serverless runtimes that skip ASGI lifespan
if os.getenv("VERCEL"):
    init_db()
    seed_demo_data()

app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="Software Engineering Course Project - Digital Twin for Personal Health by Muntasha Samoo & ",
    lifespan=lifespan
)

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API Routers
app.include_router(auth_router, prefix=settings.API_PREFIX)
app.include_router(consent_router, prefix=settings.API_PREFIX)
app.include_router(wearables_router, prefix=settings.API_PREFIX)
app.include_router(twin_router, prefix=settings.API_PREFIX)
app.include_router(alerts_router, prefix=settings.API_PREFIX)
app.include_router(doctor_router, prefix=settings.API_PREFIX)
app.include_router(admin_router, prefix=settings.API_PREFIX)
app.include_router(reports_router, prefix=settings.API_PREFIX)

# Static files mount
static_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "static")
if not os.path.exists(static_dir):
    try:
        os.makedirs(static_dir, exist_ok=True)
    except OSError:
        pass
if os.path.exists(static_dir):
    app.mount("/static", StaticFiles(directory=static_dir), name="static")

@app.get("/")
def serve_index():
    index_file = os.path.join(static_dir, "index.html")
    if os.path.exists(index_file):
        return FileResponse(index_file)
    return {"message": "Digital Twin for Personal Health API is operational. Visit /docs for Swagger API UI."}
