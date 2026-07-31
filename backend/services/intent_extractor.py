"""
CivicNavigator AI — Intent Extractor (LLM Call #1)
Extracts structured intent from free-text user input.
Output is JSON, not prose — this never faces the user directly.
"""

import json
import re
from typing import Optional
from backend.database.db import search_issues, get_all_issues, CATEGORIES
from backend.config import LLM_PROVIDER, GEMINI_API_KEY, GEMINI_MODEL


INTENT_SYSTEM_PROMPT = """You are the intent extraction module for CivicNavigator AI, a civic assistance platform for Indian citizens.

Your ONLY job is to classify free-text user input into a structured JSON object. You do NOT generate conversational text.

Given a user message, extract:
1. "intent_slug": The most likely matching issue type slug from the known list (provided below). If no match, use "unknown".
2. "domain": "service" or "complaint"  
3. "category": The category key (e.g., "identity_documents", "corruption", "transport")
4. "location": {{"state": "state name or null", "city": "city name or null"}}
5. "urgency": "emergency" | "urgent" | "normal"
6. "confidence": Float 0-1 indicating how confident you are in the classification
7. "safety_flag": Boolean — true if the message describes active threats, violence, bribery in progress, or danger to a person
8. "direct_answer": If the user's query cannot be matched to any of the KNOWN ISSUE SLUGS below, provide a helpful and accurate direct answer here based on your general knowledge. For non-civic queries, answer it but politely remind them of your focus on government services. For civic queries that are not in the known list, answer to the best of your ability but mention that this is general advice and not from the verified database. For queries that DO match a known issue slug, leave this null.

KNOWN ISSUE SLUGS:
{issue_slugs}

KNOWN CATEGORIES:
{category_keys}

RULES:
- If the user mentions corruption, bribery, or a government official demanding money, classify under "corruption" category.
- If the user mentions violence, threats, or immediate danger, set urgency to "emergency" and safety_flag to true.
- If the query could match multiple issues, pick the best match but lower confidence.
- For generic/unclear queries, set intent_slug to "unknown" and confidence below 0.5.
- Always respond with ONLY valid JSON. No markdown, no explanation.

Respond with ONLY a JSON object. Example:
{{"intent_slug": "passport_new", "domain": "service", "category": "identity_documents", "location": {{"state": "Karnataka", "city": "Bangalore"}}, "urgency": "normal", "confidence": 0.95, "safety_flag": false, "direct_answer": null}}
"""


def _build_issue_slug_list():
    """Build the list of known slugs for the system prompt."""
    issues = get_all_issues()
    lines = []
    for issue in issues:
        lines.append(f'- {issue["slug"]}: {issue["name"]} ({issue["domain"]}, {issue["category"]})')
    return "\n".join(lines)


def _build_category_list():
    """Build the list of known categories."""
    lines = []
    for key, val in CATEGORIES.items():
        lines.append(f'- {key}: {val["label"]}')
    return "\n".join(lines)


async def _call_gemini(prompt: str, user_message: str) -> str:
    """Call Gemini API for intent extraction."""
    try:
        from google import genai

        client = genai.Client(api_key=GEMINI_API_KEY)
        response = client.models.generate_content(
            model=GEMINI_MODEL,
            contents=[
                {"role": "user", "parts": [{"text": f"User message: {user_message}"}]}
            ],
            config={
                "system_instruction": prompt,
                "response_mime_type": "application/json"
            }
        )
        return response.text
    except Exception as e:
        print(f"Gemini API error: {e}")
        return None


def _fallback_extraction(user_message: str) -> dict:
    """
    Rule-based fallback when LLM is unavailable.
    Uses keyword matching against the issue database.
    """
    msg_clean = re.sub(r'[^\w\s]', '', user_message.strip().lower())

    # Common conversational responses
    greetings = ["hi", "hello", "hey", "namaste", "help", "start"]
    how_are_you = ["how are you", "how are u", "how r u", "how do you do", "how it goes", "hbu"]
    who_are_you = ["who are you", "who are u", "who r u", "what is your name", "what are you", "who made you"]
    thanks = ["thank you", "thanks", "thx", "thank u"]

    direct_answer = None
    if msg_clean in greetings:
        direct_answer = "Hello! How can I help you today?"
    elif any(phrase in msg_clean for phrase in how_are_you):
        direct_answer = "I'm doing well, thank you! How can I help you today?"
    elif any(phrase in msg_clean for phrase in who_are_you):
        direct_answer = "I am JanSeva AI, an assistant for Indian government services and civic complaints."
    elif any(phrase in msg_clean for phrase in thanks):
        direct_answer = "You're welcome!"

    if direct_answer:
        return {
            "intent_slug": "unknown",
            "domain": "unknown",
            "category": "unknown",
            "location": {"state": None, "city": None},
            "urgency": "normal",
            "confidence": 0.0,
            "safety_flag": False,
            "matched_issues": [],
            "direct_answer": direct_answer
        }

    results = search_issues(user_message)

    if results and results[0][1] >= 25:
        best_match = results[0][0]
        confidence = min(results[0][1] / 100.0, 0.85)

        # Detect safety-sensitive keywords
        safety_keywords = ["bribe", "threat", "violence", "attack", "danger", "harass", "abuse", "unsafe", "emergency"]
        safety_flag = any(kw in user_message.lower() for kw in safety_keywords)

        urgency = "normal"
        if safety_flag:
            urgency = "emergency"
        elif any(w in user_message.lower() for w in ["urgent", "tatkaal", "emergency", "immediately", "asap"]):
            urgency = "urgent"

        # Try to extract location
        from backend.database.seed_data import STATES
        location = {"state": None, "city": None}
        msg_lower = user_message.lower()
        for state in STATES:
            if state["name"].lower() in msg_lower:
                location["state"] = state["name"]
                break
            if state["code"].lower() in msg_lower.split():
                location["state"] = state["name"]
                break

        # Common city detection
        cities = {
            "bangalore": "Karnataka", "bengaluru": "Karnataka", "mumbai": "Maharashtra",
            "delhi": "Delhi", "chennai": "Tamil Nadu", "hyderabad": "Telangana",
            "kolkata": "West Bengal", "pune": "Maharashtra", "ahmedabad": "Gujarat",
            "jaipur": "Rajasthan", "lucknow": "Uttar Pradesh", "kochi": "Kerala",
            "thiruvananthapuram": "Kerala", "bhopal": "Madhya Pradesh",
            "chandigarh": "Chandigarh", "patna": "Bihar", "ranchi": "Jharkhand",
            "dehradun": "Uttarakhand", "shimla": "Himachal Pradesh", "guwahati": "Assam",
            "bhubaneswar": "Odisha", "raipur": "Chhattisgarh", "panaji": "Goa",
            "noida": "Uttar Pradesh", "gurugram": "Haryana", "gurgaon": "Haryana",
            "mysore": "Karnataka", "mysuru": "Karnataka", "coimbatore": "Tamil Nadu",
            "indore": "Madhya Pradesh", "nagpur": "Maharashtra", "vizag": "Andhra Pradesh",
            "visakhapatnam": "Andhra Pradesh", "surat": "Gujarat", "vadodara": "Gujarat",
        }
        for city, state in cities.items():
            if city in msg_lower:
                location["city"] = city.title()
                if not location["state"]:
                    location["state"] = state
                break

        return {
            "intent_slug": best_match["slug"],
            "domain": best_match["domain"],
            "category": best_match["category"],
            "location": location,
            "urgency": urgency,
            "confidence": confidence,
            "safety_flag": safety_flag,
            "matched_issues": [
                {"slug": r[0]["slug"], "name": r[0]["name"], "score": r[1]}
                for r in results[:3]
            ],
        }

    return {
        "intent_slug": "unknown",
        "domain": "unknown",
        "category": "unknown",
        "location": {"state": None, "city": None},
        "urgency": "normal",
        "confidence": 0.0,
        "safety_flag": False,
        "matched_issues": [],
        "direct_answer": None
    }


async def extract_intent(user_message: str) -> dict:
    """
    Main entry point: extract structured intent from user message.
    Uses LLM if available, falls back to rule-based matching.
    """
    # Try LLM-based extraction first
    if LLM_PROVIDER == "gemini" and GEMINI_API_KEY:
        system_prompt = INTENT_SYSTEM_PROMPT.format(
            issue_slugs=_build_issue_slug_list(),
            category_keys=_build_category_list(),
        )

        try:
            response_text = await _call_gemini(system_prompt, user_message)
            if response_text:
                # Clean up response — extract JSON from possible markdown
                cleaned = response_text.strip()
                if cleaned.startswith("```"):
                    cleaned = re.sub(r"^```(?:json)?\s*", "", cleaned)
                    cleaned = re.sub(r"\s*```$", "", cleaned)

                result = json.loads(cleaned)

                # Validate required fields
                required = ["intent_slug", "domain", "category", "confidence"]
                if all(k in result for k in required):
                    # Ensure matched_issues for alternative display
                    if "matched_issues" not in result:
                        search_results = search_issues(user_message)
                        result["matched_issues"] = [
                            {"slug": r[0]["slug"], "name": r[0]["name"], "score": r[1]}
                            for r in search_results[:3]
                        ]
                    return result
        except (json.JSONDecodeError, Exception) as e:
            print(f"LLM extraction failed, falling back to rules: {e}")

    # Fallback to rule-based extraction
    return _fallback_extraction(user_message)
