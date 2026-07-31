"""
CivicNavigator AI — Query Router
Main conversational endpoint — orchestrates the full pipeline.
"""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional

from backend.services.intent_extractor import extract_intent
from backend.services.jurisdiction import classify_jurisdiction
from backend.services.portal_mapper import map_to_portal, get_portal_for_manual_selection
from backend.services.response_composer import compose_response
from backend.services.guardrails import validate_response

router = APIRouter(prefix="/api", tags=["query"])


class QueryRequest(BaseModel):
    message: str
    mode: str = "chat"  # "chat" or "manual"
    manual_slug: Optional[str] = None


class QueryResponse(BaseModel):
    success: bool
    response: Optional[dict] = None
    intent: Optional[dict] = None
    error: Optional[str] = None


# Simple session tracker for handling repeated messages and off-topic streaks
SESSION_TRACKER = {
    "last_msg": "",
    "repeat_count": 0,
    "off_topic_streak": 0
}


@router.post("/query", response_model=QueryResponse)
async def process_query(request: QueryRequest):
    """
    Main endpoint — processes a user query through the full pipeline:
    1. Intent Extraction (LLM call #1 or manual selection)
    2. Jurisdiction Classification (rules engine)
    3. Portal Mapping (deterministic DB lookup)
    4. Response Composition (LLM call #2 or template)
    5. Guardrail Validation
    """
    try:
        if request.mode == "manual" and request.manual_slug:
            # Manual mode — skip intent extraction
            portal_result = get_portal_for_manual_selection(request.manual_slug)
            intent_data = {
                "intent_slug": request.manual_slug,
                "domain": portal_result["data"]["issue_type"]["domain"] if portal_result.get("data") else "unknown",
                "category": portal_result["data"]["issue_type"]["category"] if portal_result.get("data") else "unknown",
                "confidence": 1.0,
                "safety_flag": False,
                "location": {"state": None, "city": None},
                "urgency": "normal",
            }
            jurisdiction_data = {
                "jurisdiction": portal_result["data"]["department"]["authority_level"] if portal_result.get("data") else "Unknown",
                "confidence": 1.0,
                "method": "manual",
                "note": None,
            }
        else:
            # Conversational mode — full pipeline
            # Step 1: Extract intent
            intent_data = await extract_intent(request.message)
            intent_data["original_query"] = request.message

            # Track repetitions and off-topic streaks
            msg_norm = request.message.strip().lower()
            if msg_norm == SESSION_TRACKER["last_msg"]:
                SESSION_TRACKER["repeat_count"] += 1
            else:
                SESSION_TRACKER["last_msg"] = msg_norm
                SESSION_TRACKER["repeat_count"] = 1

            # If the intent extractor provided a direct answer (e.g. for greetings or basic questions)
            if intent_data.get("direct_answer"):
                SESSION_TRACKER["off_topic_streak"] += 1
                guidance = None
                # Show app purpose if user repeats message or stays off-topic continuously
                if SESSION_TRACKER["repeat_count"] >= 2 or SESSION_TRACKER["off_topic_streak"] >= 3:
                    guidance = "I am JanSeva AI (CivicNavigator). My primary purpose is to help Indian citizens find verified government services (e.g. passport, ration card, certificates) and file civic complaints (e.g. streetlights, garbage, water supply)."

                return QueryResponse(
                    success=True,
                    response={
                        "summary": intent_data["direct_answer"],
                        "department_info": None,
                        "steps_explanation": None,
                        "documents_summary": None,
                        "portal_guidance": guidance,
                        "caveats": None,
                        "safety_note": None,
                        "tone": "informational",
                        "alternatives": [],
                        "raw_data": None
                    },
                    intent=intent_data
                )
            else:
                SESSION_TRACKER["off_topic_streak"] = 0

            # Step 2: Classify jurisdiction
            jurisdiction_data = classify_jurisdiction(intent_data)

            # Step 3: Map to portal (anti-hallucination boundary)
            portal_result = map_to_portal(intent_data, jurisdiction_data)

        # Step 4: Compose response
        composed = await compose_response(portal_result, request.message, intent_data.get("location"))

        # Step 5: Validate with guardrails
        validated = validate_response(composed, portal_result)

        # Add raw data for frontend rendering
        validated["raw_data"] = portal_result.get("data")

        return QueryResponse(
            success=True,
            response=validated,
            intent=intent_data,
        )

    except Exception as e:
        print(f"Query processing error: {e}")
        import traceback
        traceback.print_exc()
        return QueryResponse(
            success=False,
            error=f"An error occurred while processing your query. Please try again or use manual mode.",
        )
