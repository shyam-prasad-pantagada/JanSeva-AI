"""
CivicNavigator AI — Portal Mapper
The anti-hallucination boundary. Pure deterministic lookup.
Takes classified intent and returns verified portal/department/steps data.
NEVER generates data — only returns what exists in the verified database.
"""

from backend.database.db import get_issue_detail, search_issues


def map_to_portal(intent_data: dict, jurisdiction_data: dict) -> dict:
    """
    Look up the correct portal, department, and procedure from the verified database.
    This is the single source of truth — the anti-hallucination boundary.
    
    Returns a structured result that the Response Composer will use to generate
    the user-facing response. Any field not found is explicitly null, never guessed.
    """
    slug = intent_data.get("intent_slug", "unknown")

    # Primary lookup: by slug
    detail = get_issue_detail(slug)

    if detail:
        return {
            "found": True,
            "data": detail,
            "alternatives": _get_alternatives(intent_data, exclude_slug=slug),
            "jurisdiction_confidence": jurisdiction_data.get("confidence", 0),
            "jurisdiction_note": jurisdiction_data.get("note"),
        }

    # If slug not found, try search-based matching
    query = intent_data.get("original_query", "")
    if query:
        search_results = search_issues(query)
        if search_results:
            best_slug = search_results[0][0]["slug"]
            detail = get_issue_detail(best_slug)
            if detail:
                return {
                    "found": True,
                    "data": detail,
                    "alternatives": [
                        {"slug": r[0]["slug"], "name": r[0]["name"]}
                        for r in search_results[1:4]
                    ],
                    "jurisdiction_confidence": min(jurisdiction_data.get("confidence", 0), 0.6),
                    "jurisdiction_note": "Matched by search — please verify this is the right service/complaint.",
                    "match_method": "search_fallback",
                }

    # Nothing found
    return {
        "found": False,
        "data": None,
        "alternatives": _get_alternatives(intent_data),
        "jurisdiction_confidence": 0,
        "jurisdiction_note": "Could not find a matching service or complaint in our verified database.",
    }


def _get_alternatives(intent_data: dict, exclude_slug: str = None):
    """Get alternative issue matches based on category or search."""
    alternatives = []
    matched = intent_data.get("matched_issues", [])

    for m in matched[:3]:
        if m["slug"] != exclude_slug:
            alternatives.append({
                "slug": m["slug"],
                "name": m["name"],
            })

    return alternatives


def get_portal_for_manual_selection(slug: str) -> dict:
    """
    Direct lookup for manual/dropdown mode — no search needed.
    """
    detail = get_issue_detail(slug)
    if detail:
        return {
            "found": True,
            "data": detail,
            "alternatives": [],
            "jurisdiction_confidence": 1.0,
            "jurisdiction_note": None,
        }

    return {
        "found": False,
        "data": None,
        "alternatives": [],
        "jurisdiction_confidence": 0,
        "jurisdiction_note": "Issue type not found.",
    }
