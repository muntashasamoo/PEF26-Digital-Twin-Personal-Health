"""Vercel Serverless Entrypoint for Digital Twin for Personal Health."""
import os
import sys
import traceback

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

try:
    from app.database.db import init_db, seed_demo_data
    from app.main import app

    init_db()
    seed_demo_data()
except Exception:
    from fastapi import FastAPI
    from fastapi.responses import PlainTextResponse

    err_trace = traceback.format_exc()
    app = FastAPI()

    @app.api_route("/{path:path}", methods=["GET", "POST", "PUT", "DELETE", "PATCH", "OPTIONS"])
    def startup_error(path: str = ""):
        return PlainTextResponse(f"Vercel Startup Error:\n\n{err_trace}", status_code=500)
