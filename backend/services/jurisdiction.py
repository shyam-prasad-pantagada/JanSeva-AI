"""
CivicNavigator AI — Jurisdiction Classifier
Rules engine that classifies jurisdiction (Central/State/Local).
LLM fallback only for genuinely ambiguous cases.
"""

from backend.database.db import find_issue_by_slug


# Rules mapping categories to default jurisdictions
CATEGORY_JURISDICTION_RULES = {
    "identity_documents": "Central",
    "tax_finance": "Central",  # Except property tax → Local
    "transport": "State",
    "certificates": "State",
    "property_land": "State",
    "utilities": "State",
    "social_welfare": "Central",
    "health": "Central",
    "education": "Central",
    "business": "Central",
    "agriculture": "Central",
    "corruption": "Central",  # Unless state-level
    "law_order": "State",
    "consumer_rights": "Central",
    "cyber_crime": "Central",
    "women_child": "Central",
    "environment": "Central",
    "labour": "Central",
    "telecom_postal": "Central",
    "public_grievance": "Central",
    "municipal": "Local",
    "railway": "Central",
    "banking_financial": "Central",
}

# Specific slug overrides
SLUG_JURISDICTION_OVERRIDES = {
    "property_tax": "Local",
    "corruption_state": "State",
    "fir_police": "State",
    "electricity_complaint": "State",
    "electricity_connection": "State",
    "water_connection": "Local",
    "municipal_complaint": "Local",
    "trade_license": "Local",
    "building_permission": "Local",
    "birth_certificate": "Local",
    "death_certificate": "Local",
}


def classify_jurisdiction(intent_data: dict) -> dict:
    """
    Classify jurisdiction based on extracted intent.
    Returns jurisdiction info with confidence.
    """
    slug = intent_data.get("intent_slug", "unknown")
    category = intent_data.get("category", "unknown")
    confidence = intent_data.get("confidence", 0.0)

    # 1. Check slug-level override first (most specific)
    if slug in SLUG_JURISDICTION_OVERRIDES:
        jurisdiction = SLUG_JURISDICTION_OVERRIDES[slug]
        return {
            "jurisdiction": jurisdiction,
            "confidence": min(confidence, 0.95),
            "method": "slug_rule",
            "note": None,
        }

    # 2. Check the issue record itself
    issue = find_issue_by_slug(slug)
    if issue:
        return {
            "jurisdiction": issue["authority"],
            "confidence": min(confidence, 0.95),
            "method": "issue_record",
            "note": issue.get("jurisdiction_note"),
        }

    # 3. Category-level rule
    if category in CATEGORY_JURISDICTION_RULES:
        jurisdiction = CATEGORY_JURISDICTION_RULES[category]
        return {
            "jurisdiction": jurisdiction,
            "confidence": min(confidence * 0.8, 0.7),
            "method": "category_rule",
            "note": "Classified by category — the specific department may vary.",
        }

    # 4. Unknown — low confidence
    return {
        "jurisdiction": "Unknown",
        "confidence": 0.0,
        "method": "unknown",
        "note": "Could not determine jurisdiction. Please specify the type of service or complaint.",
    }
