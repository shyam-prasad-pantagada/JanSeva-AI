"""
CivicNavigator AI — Guardrails
Post-generation validation to ensure safety and accuracy.
"""

import re
from datetime import datetime, timedelta
from backend.config import JURISDICTION_CONFIDENCE_THRESHOLD, STALENESS_THRESHOLD_DAYS


def validate_response(composed_response: dict, portal_result: dict) -> dict:
    """
    Validate the composed response against guardrails:
    1. URL validation — ensure no URLs appear that aren't in the verified data
    2. Confidence thresholding — flag low-confidence results
    3. Staleness detection — flag old verification dates
    
    Returns the response with any necessary modifications or warnings.
    """
    result = composed_response.copy()
    warnings = []

    # Get the set of allowed URLs from the portal result
    allowed_urls = set()
    if portal_result.get("data"):
        data = portal_result["data"]
        if "portal" in data and "url" in data["portal"]:
            allowed_urls.add(data["portal"]["url"])

    # 1. URL validation — check all text fields for URLs
    url_pattern = re.compile(r'https?://[^\s<>"\']+')
    text_fields = ["steps_explanation", "portal_guidance", "caveats", "summary", "department_info"]

    for field in text_fields:
        value = result.get(field)
        if not value or not isinstance(value, str):
            continue

        found_urls = url_pattern.findall(value)
        for url in found_urls:
            # Clean trailing punctuation
            clean_url = url.rstrip('.,;:!?)')

            # Check if this URL is in our allowed set. If portal_result found is False, we allow URLs from AI.
            if not portal_result.get("found"):
                url_allowed = True
            else:
                url_allowed = any(
                    clean_url.startswith(allowed) or allowed.startswith(clean_url)
                    for allowed in allowed_urls
                )

            if not url_allowed:
                # URL not in verified data — flag it
                warnings.append(f"Unverified URL detected and removed: {clean_url}")
                result[field] = value.replace(url, "[link removed — not in verified database]")

    # 2. Confidence thresholding
    confidence = portal_result.get("jurisdiction_confidence", 1.0)
    if confidence < JURISDICTION_CONFIDENCE_THRESHOLD:
        result["low_confidence"] = True
        if not result.get("caveats"):
            result["caveats"] = ""
        if "not fully certain" not in result.get("caveats", "").lower():
            result["caveats"] = (
                "⚠️ I'm not fully certain this is the right department for your case — "
                "this is my best match based on your description. Please verify with the "
                "department directly. " + result.get("caveats", "")
            )

    # 3. Staleness detection
    if portal_result.get("data") and portal_result["data"].get("portal"):
        verified_date_str = portal_result["data"]["portal"].get("url_verified_date")
        if verified_date_str:
            try:
                verified_date = datetime.strptime(verified_date_str, "%Y-%m-%d")
                threshold = datetime.now() - timedelta(days=STALENESS_THRESHOLD_DAYS)

                if verified_date < threshold:
                    result["is_stale"] = True
                    staleness_note = (
                        f"ℹ️ This information was last verified on {verified_date_str}. "
                        "Procedures and portal URLs can change — we recommend double-checking "
                        "on the official portal directly."
                    )
                    if result.get("caveats"):
                        result["caveats"] = staleness_note + " " + result["caveats"]
                    else:
                        result["caveats"] = staleness_note
            except ValueError:
                pass

    result["_guardrail_warnings"] = warnings
    return result
