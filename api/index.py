"""Vercel Serverless Entrypoint for Digital Twin for Personal Health."""
from app.database.db import init_db, seed_demo_data
from app.main import app

init_db()
seed_demo_data()
