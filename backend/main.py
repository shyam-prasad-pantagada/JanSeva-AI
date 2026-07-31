"""
CivicNavigator AI (JanSeva AI) — FastAPI Backend
Main application entry point.
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from backend.config import CORS_ORIGINS
from backend.routers import query, categories, health

app = FastAPI(
    title="JanSeva AI — CivicNavigator",
    description="AI-powered civic assistance for Indian citizens. Navigate government services and complaints with verified, hallucination-free guidance.",
    version="1.0.0",
)

# CORS for frontend dev server
app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount routers
app.include_router(query.router)
app.include_router(categories.router)
app.include_router(health.router)


@app.get("/")
async def root():
    return {
        "name": "JanSeva AI — CivicNavigator",
        "version": "1.0.0",
        "docs": "/docs",
        "health": "/api/health",
    }
