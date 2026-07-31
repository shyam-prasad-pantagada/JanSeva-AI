"""
CivicNavigator AI — Categories Router
Provides category tree for manual/dropdown navigation mode.
"""

from fastapi import APIRouter
from backend.database.db import get_categories_tree, get_issues_by_category, get_all_issues, get_issue_detail
from backend.database.seed_data import CATEGORIES

router = APIRouter(prefix="/api", tags=["categories"])


@router.get("/categories")
async def get_categories():
    """Return the full category tree for manual mode."""
    return {
        "success": True,
        "tree": get_categories_tree(),
        "categories": CATEGORIES,
    }


@router.get("/issues")
async def get_issues(domain: str = None, category: str = None):
    """Return filtered issues list."""
    issues = get_all_issues()

    if domain:
        issues = [i for i in issues if i["domain"] == domain]
    if category:
        issues = [i for i in issues if i["category"] == category]

    return {
        "success": True,
        "issues": [
            {
                "slug": i["slug"],
                "name": i["name"],
                "domain": i["domain"],
                "category": i["category"],
                "authority": i["authority"],
                "department": i["department"],
                "portal_url": i["portal_url"],
                "fulfillment": i["fulfillment"],
            }
            for i in issues
        ],
        "count": len(issues),
    }


@router.get("/issues/{slug}")
async def get_issue(slug: str):
    """Return full details for a specific issue type."""
    detail = get_issue_detail(slug)
    if not detail:
        return {"success": False, "error": "Issue type not found"}
    return {"success": True, "data": detail}


@router.get("/stats")
async def get_stats():
    """Return statistics about available data."""
    all_issues = get_all_issues()
    services = [i for i in all_issues if i["domain"] == "service"]
    complaints = [i for i in all_issues if i["domain"] == "complaint"]

    return {
        "success": True,
        "total_issues": len(all_issues),
        "total_services": len(services),
        "total_complaints": len(complaints),
        "total_categories": len(CATEGORIES),
        "categories": {k: v["label"] for k, v in CATEGORIES.items()},
    }
