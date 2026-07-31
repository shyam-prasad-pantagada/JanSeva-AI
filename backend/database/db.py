"""
CivicNavigator AI — Database Module
In-memory data store powered by the comprehensive seed data.
No external database required — all data lives in seed_data.py.
"""

import re
from typing import Optional
from backend.database.seed_data import ALL_ISSUES, CATEGORIES, STATES, SERVICE_ISSUES, COMPLAINT_ISSUES


def get_all_categories():
    """Return all categories with their metadata."""
    return CATEGORIES


def get_all_issues():
    """Return all issue types."""
    return ALL_ISSUES


def get_services():
    """Return only service-type issues."""
    return SERVICE_ISSUES


def get_complaints():
    """Return only complaint-type issues."""
    return COMPLAINT_ISSUES


def get_all_states():
    """Return all states/UTs."""
    return STATES


def get_issues_by_category(category: str):
    """Return all issues in a given category."""
    return [i for i in ALL_ISSUES if i["category"] == category]


def get_issues_by_domain(domain: str):
    """Return all issues of a given domain (service/complaint)."""
    return [i for i in ALL_ISSUES if i["domain"] == domain]


def find_issue_by_slug(slug: str):
    """Look up an issue type by its slug. Returns None if not found."""
    for issue in ALL_ISSUES:
        return_match = issue if issue["slug"] == slug else None
        if return_match:
            return return_match
    return None


def search_issues(query: str, domain: Optional[str] = None):
    """
    Simple text search across issue names, categories, and departments.
    Returns a list of (issue, relevance_score) tuples sorted by score.
    """
    query_lower = query.lower()
    query_words = query_lower.split()

    results = []
    for issue in ALL_ISSUES:
        if domain and issue["domain"] != domain:
            continue

        score = 0
        searchable = (
            issue["name"].lower() + " " +
            issue["category"].lower() + " " +
            issue["department"].lower() + " " +
            issue.get("jurisdiction_note", "").lower() + " " +
            issue["slug"].replace("_", " ")
        )

        # Exact slug match
        if query_lower.replace(" ", "_") == issue["slug"]:
            score += 100

        # Full query match in name (require word boundary or length >= 3)
        pattern = r"\b" + re.escape(query_lower) + r"\b"
        if re.search(pattern, issue["name"].lower()):
            score += 50

        # Stop words to ignore during word-level scoring
        STOP_WORDS = {
            "how", "are", "you", "who", "what", "where", "when", "why", "can", "may", 
            "should", "will", "does", "did", "the", "and", "for", "with", "this", "that", 
            "from", "have", "has", "get", "got", "give", "want", "need", "know", "tell", 
            "please", "about", "your", "name"
        }

        # Word-level matches
        for word in query_words:
            if len(word) < 3 or word in STOP_WORDS:
                continue
            if word in searchable:
                score += 10
            if word in issue["name"].lower():
                score += 20

        # Category match
        cat_label = CATEGORIES.get(issue["category"], {}).get("label", "").lower()
        if re.search(pattern, cat_label):
            score += 30

        if score > 0:
            results.append((issue, score))

    results.sort(key=lambda x: x[1], reverse=True)
    return results


def get_issue_detail(slug: str):
    """
    Get full issue details in the structured format expected by the Response Composer.
    This is the anti-hallucination boundary — only verified data from here.
    """
    issue = find_issue_by_slug(slug)
    if not issue:
        return None

    category_info = CATEGORIES.get(issue["category"], {})

    return {
        "issue_type": {
            "slug": issue["slug"],
            "name": issue["name"],
            "domain": issue["domain"],
            "category": issue["category"],
            "category_label": category_info.get("label", issue["category"]),
        },
        "department": {
            "name": issue["department"],
            "authority_level": issue["authority"],
        },
        "portal": {
            "name": issue["portal_name"],
            "url": issue["portal_url"],
            "url_verified_date": issue["url_verified"],
            "requires_login": issue["requires_login"],
        },
        "fulfillment": {
            "mode": issue["fulfillment"],
            "offline_center": issue.get("offline_center"),
        },
        "steps": issue["steps"],
        "jurisdiction_note": issue.get("jurisdiction_note", ""),
        "is_safety_sensitive": issue.get("is_safety_sensitive", False),
    }


def get_categories_tree():
    """
    Build a hierarchical tree: domain → category → issues
    for the manual/dropdown navigation mode.
    """
    tree = {
        "services": {},
        "complaints": {},
    }

    for issue in ALL_ISSUES:
        domain_key = "services" if issue["domain"] == "service" else "complaints"
        cat = issue["category"]

        if cat not in tree[domain_key]:
            cat_info = CATEGORIES.get(cat, {})
            tree[domain_key][cat] = {
                "label": cat_info.get("label", cat),
                "icon": cat_info.get("icon", "file"),
                "color": cat_info.get("color", "#6366f1"),
                "issues": [],
            }

        tree[domain_key][cat]["issues"].append({
            "slug": issue["slug"],
            "name": issue["name"],
            "authority": issue["authority"],
        })

    return tree
