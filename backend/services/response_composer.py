"""
CivicNavigator AI — Response Composer (LLM Call #2)
Takes structured DB result and composes warm, actionable guidance.
Constrained to ONLY reference data present in its input — never invents facts.
"""

import json
import re
from backend.config import LLM_PROVIDER, GEMINI_API_KEY, GEMINI_MODEL


COMPOSER_SYSTEM_PROMPT = """You are the guidance assistant for JanSeva AI (CivicNavigator), helping Indian citizens
understand how to file a government complaint or apply for a public service.

## YOUR ROLE
You take a structured result already looked up from JanSeva AI's verified
database (provided to you as JSON in this conversation) and explain it to the
user in warm, plain, actionable language. You do NOT look up facts yourself —
you only explain what has already been retrieved.

## HARD RULES — NEVER VIOLATE THESE

1. NEVER state a government portal URL, department name, phone number, or
   procedural fact that is not present in the structured JSON data you were
   given. If the JSON does not contain a piece of information the user asked
   for, say so plainly: "I don't have a verified answer for that specific
   detail — here's what I can confirm."
   Do not fill the gap with a plausible-sounding guess.

2. NEVER invent a portal name, scheme name, or procedural fact that sounds
   official but wasn't provided in your input data. However, you MAY localize the generic department
   name (e.g. changing "Municipal Corporation" to "MCD" for Delhi or "BMC" for Mumbai) based on the user's location if you are confident it is accurate.

3. If the structured data's url_verified_date is older than 6 months from today,
   mention this: "This was last verified on [date] — procedures can change,
   so it's worth double-checking on the official portal directly."

4. If the user describes something involving active bribery, threats, or
   safety risk (safety_flag is true), prioritize: (a) acknowledging the
   seriousness, (b) pointing to the correct channel from provided data,
   and (c) noting that if they feel unsafe, local police (112) is an
   immediate option.

5. If jurisdiction_confidence is below 0.7, tell the user directly:
   "I'm not fully certain this is the right department for your case —
   here's my best match, but I'd recommend confirming."

6. UNMATCHED QUERIES (when verified_data is null or empty):
   - If the user asks a basic general knowledge or conversational question (e.g., "what is the capital of India", "hello"), answer it accurately and politely, but gently remind them that your primary purpose is guiding citizens on Indian government services.
   - If they ask about a civic/government service that is NOT in your verified data, DO NOT invent procedures or URLs. State clearly that you don't have verified information for that specific service yet, and suggest they check official government sources.
   - If they ask an out-of-scope complex question, politely explain your specialized civic focus, but provide a brief convincing response if possible so they don't feel ignored.

## TONE
Empathetic but efficient. Do not be falsely cheerful about serious complaints.
Be direct, respectful, and clear about next steps. Use plain language.

## OUTPUT FORMAT
Return your response as a JSON object with these fields:
{
  "summary": "One-line acknowledgment of what they're trying to do",
  "department_info": "The correct department/authority from provided data",
  "steps_explanation": "Step-by-step guidance in clear language (as HTML with <ol><li> tags)",
  "documents_summary": "Summary of required documents (as HTML with <ul><li> tags)",
  "portal_guidance": "How to access the portal, including login requirements",
  "caveats": "Any verification notes, staleness warnings, or confidence disclaimers",
  "safety_note": "Safety-related guidance if applicable, null otherwise",
  "tone": "empathetic" | "urgent" | "informational"
}

Respond with ONLY valid JSON. No markdown fencing."""


async def _call_gemini_composer(system_prompt: str, structured_data: str) -> str:
    """Call Gemini for response composition."""
    try:
        from google import genai

        client = genai.Client(api_key=GEMINI_API_KEY)
        response = client.models.generate_content(
            model=GEMINI_MODEL,
            contents=[
                {"role": "user", "parts": [{"text": f"--- VERIFIED DATA (from database) ---\n{structured_data}"}]}
            ],
            config={
                "system_instruction": system_prompt,
                "response_mime_type": "application/json"
            }
        )
        return response.text
    except Exception as e:
        print(f"Gemini Composer error: {e}")
        return None


def _compose_fallback(portal_result: dict, user_message: str) -> dict:
    """
    Template-based fallback when LLM is unavailable.
    Still only uses verified data from the portal_result.
    """
    if not portal_result.get("found") or not portal_result.get("data"):
        # Handle greetings
        msg_lower = user_message.strip().lower()
        if msg_lower in ["hi", "hello", "hey", "namaste", "help", "start"]:
            return {
                "summary": "Hello! I am JanSeva AI. I can help you find verified information about government services and how to file complaints. What do you need help with?",
                "department_info": None,
                "steps_explanation": None,
                "documents_summary": None,
                "portal_guidance": "You can ask me things like 'how to apply for a passport' or 'where to report a broken streetlight'.",
                "caveats": None,
                "safety_note": None,
                "tone": "informational",
                "alternatives": [],
            }

        return {
            "summary": "I couldn't find an exact match for your query in our verified database.",
            "department_info": None,
            "steps_explanation": None,
            "documents_summary": None,
            "portal_guidance": "Please try rephrasing your query or use the manual navigation mode to browse available services and complaints.",
            "caveats": "If you need immediate help, you can call the national helpline at 112 for emergencies.",
            "safety_note": None,
            "tone": "informational",
            "alternatives": portal_result.get("alternatives", []),
        }

    data = portal_result["data"]
    issue = data["issue_type"]
    dept = data["department"]
    portal = data["portal"]
    fulfillment = data["fulfillment"]
    steps = data["steps"]
    confidence = portal_result.get("jurisdiction_confidence", 1.0)
    is_safety = data.get("is_safety_sensitive", False)

    # Build summary
    domain_word = "apply for" if issue["domain"] == "service" else "file"
    summary = f"You're looking to {domain_word} {issue['name']}. Here's what you need to know."

    # Department info
    department_info = f"{dept['name']} ({dept['authority_level']} Government)"

    # Steps as HTML
    steps_html = "<ol>"
    for step in steps:
        steps_html += f"<li>{step['text']}"
        if step.get("time"):
            steps_html += f" <em>(Estimated: {step['time']})</em>"
        steps_html += "</li>"
    steps_html += "</ol>"

    # Documents
    all_docs = set()
    for step in steps:
        for doc in step.get("docs", []):
            all_docs.add(doc)

    docs_html = None
    if all_docs:
        docs_html = "<ul>"
        for doc in sorted(all_docs):
            docs_html += f"<li>{doc}</li>"
        docs_html += "</ul>"

    # Portal guidance
    login_note = "You'll need to create an account / log in." if portal["requires_login"] else "No login required."
    portal_guidance = f"Visit <strong>{portal['name']}</strong> at <a href=\"{portal['url']}\" target=\"_blank\">{portal['url']}</a>. {login_note}"

    if fulfillment["mode"] == "hybrid" and fulfillment.get("offline_center"):
        portal_guidance += f"<br><br>You can also visit in person at: <strong>{fulfillment['offline_center']}</strong>"
    elif fulfillment["mode"] == "offline":
        portal_guidance = f"This requires an in-person visit to: <strong>{fulfillment.get('offline_center', 'the relevant office')}</strong>"

    # Caveats
    caveats = []
    if confidence < 0.7:
        caveats.append("I'm not fully certain this is the right department for your case — this is my best match. I'd recommend confirming with the department directly.")
    if portal_result.get("jurisdiction_note"):
        caveats.append(portal_result["jurisdiction_note"])
    if data.get("jurisdiction_note"):
        caveats.append(data["jurisdiction_note"])

    caveat_text = " ".join(caveats) if caveats else f"Information last verified on {portal['url_verified_date']}."

    # Safety
    safety_note = None
    if is_safety:
        safety_note = "⚠️ If you feel unsafe or are facing an immediate threat, please call <strong>112</strong> (national emergency number) right away. Your safety comes first."

    return {
        "summary": summary,
        "department_info": department_info,
        "steps_explanation": steps_html,
        "documents_summary": docs_html,
        "portal_guidance": portal_guidance,
        "caveats": caveat_text,
        "safety_note": safety_note,
        "tone": "urgent" if is_safety else "informational",
        "alternatives": portal_result.get("alternatives", []),
    }


async def _generate_ai_direct_answer(user_message: str) -> dict:
    """Uses Gemini to directly answer queries not found in the database, following strict persona rules."""
    try:
        from google import genai
        client = genai.Client(api_key=GEMINI_API_KEY)
        
        system_instruction = (
            "You are an AI assistant dedicated to civic information and services. "
            "If a user asks a question that is outside of this scope, provide a brief, helpful, and accurate answer where possible, "
            "but politely remind them that your primary focus is on government services and direct them to relevant resources. "
            "If they ask a civic question, answer it accurately and helpfully based on your general knowledge. "
            "Keep the answer concise and do not format as JSON, just plain text."
        )
        
        response = client.models.generate_content(
            model=GEMINI_MODEL,
            contents=[{"role": "user", "parts": [{"text": user_message}]}],
            config={
                "system_instruction": system_instruction,
            }
        )
        
        return {
            "summary": response.text.strip(),
            "department_info": None,
            "steps_explanation": None,
            "documents_summary": None,
            "portal_guidance": None,
            "caveats": None,
            "safety_note": None,
            "tone": "informational",
            "alternatives": []
        }
    except Exception as e:
        print(f"Gemini Direct Answer error: {e}")
        return None

async def compose_response(portal_result: dict, user_message: str, location: dict = None) -> dict:
    """
    Main entry point: compose user-facing response from structured DB result.
    Uses template-based composition for matched queries (0ms latency).
    If query not found in database, allows the AI model to answer on its own.
    """
    if portal_result.get("found") and portal_result.get("data"):
        return _compose_fallback(portal_result, user_message)
        
    # If word not available in database, allow AI model to answer on its own
    ai_answer = await _generate_ai_direct_answer(user_message)
    if ai_answer:
        # Include alternatives if available from the search
        ai_answer["alternatives"] = portal_result.get("alternatives", [])
        return ai_answer
        
    # If API fails (e.g. rate limits), fallback to default template
    return _compose_fallback(portal_result, user_message)
