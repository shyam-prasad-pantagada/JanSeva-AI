"""
CivicNavigator AI — Health Check Router
"""

from fastapi import APIRouter
from backend.database.db import get_all_issues
from backend.config import LLM_PROVIDER, GEMINI_API_KEY

router = APIRouter(prefix="/api", tags=["health"])


@router.get("/health")
async def health_check():
    """Health check endpoint."""
    issues = get_all_issues()
    has_api_key = bool(GEMINI_API_KEY) if LLM_PROVIDER == "gemini" else False

    return {
        "status": "healthy",
        "llm_provider": LLM_PROVIDER,
        "llm_configured": has_api_key,
        "issues_loaded": len(issues),
        "mode": "full" if has_api_key else "fallback (rule-based)",
    }
