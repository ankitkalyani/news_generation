# ai_analyzer.py  ──  Auto key rotation between multiple Gemini keys
import json
import os
import time
from typing import Any, Dict

from dotenv import load_dotenv
from google import genai

load_dotenv()


def _get_keys() -> list:
    """Load all available Gemini API keys from .env"""
    keys = []
    # Support up to 5 keys: GEMINI_API_KEY_1 through GEMINI_API_KEY_5
    for i in range(1, 6):
        key = os.getenv(f"GEMINI_API_KEY_{i}")
        if key:
            keys.append(key)
    # Also support the original single key name as fallback
    if not keys:
        key = os.getenv("GEMINI_API_KEY")
        if key:
            keys.append(key)
    return keys


# Track which key index we're currently using (shared across calls)
_current_key_index = 0


def analyze_article(system_prompt: str, user_prompt: str) -> Dict[str, Any]:
    global _current_key_index

    keys = _get_keys()
    if not keys:
        raise ValueError("No Gemini API keys found in .env file!")

    combined = f"{system_prompt}\n\n{user_prompt}"

    # Try all keys, rotating when one hits rate limit
    keys_tried = 0
    attempt    = 0

    while keys_tried < len(keys) * 3:  # max 3 rounds through all keys
        current_key = keys[_current_key_index % len(keys)]
        client      = genai.Client(api_key=current_key)
        key_label   = f"Key {(_current_key_index % len(keys)) + 1}/{len(keys)}"

        try:
            response = client.models.generate_content(
                model="gemini-2.5-flash",
                contents=combined
            )
            # Success!
            break

        except Exception as e:
            err = str(e)

            if "429" in err:
                # Rotate to next key immediately
                _current_key_index += 1
                next_label = f"Key {(_current_key_index % len(keys)) + 1}/{len(keys)}"
                print(f"    {key_label} rate limited → switching to {next_label}")
                keys_tried += 1
                time.sleep(3)  # small pause before trying next key

            elif "503" in err or "UNAVAILABLE" in err:
                wait = 20 * (attempt + 1)
                print(f"    Gemini busy ({key_label}). Waiting {wait}s...")
                time.sleep(wait)
                attempt += 1
                keys_tried += 1

            else:
                raise  # unknown error — stop

            if keys_tried >= len(keys) * 3:
                print("    All keys exhausted. Skipping this article.")
                return {}

    # Parse response
    raw_content = response.text.strip()

    if raw_content.startswith("```"):
        raw_content = raw_content.split("\n", 1)[1]
        raw_content = raw_content.rsplit("```", 1)[0].strip()

    try:
        parsed = json.loads(raw_content)
    except json.JSONDecodeError:
        return {}

    headline          = str(parsed.get("headline", "")).strip()
    summary           = str(parsed.get("summary", "")).strip()
    engagement_reason = str(parsed.get("engagement_reason", "")).strip()
    workflow_angle    = str(parsed.get("workflow_angle", "")).strip()
    linkedin_hook     = str(parsed.get("linkedin_hook", "")).strip()
    sectors           = parsed.get("sectors", [])
    if not isinstance(sectors, list):
        sectors = []

    try:
        score = float(parsed.get("relevance_score", 0))
    except (TypeError, ValueError):
        score = 0.0
    score = round(max(0.0, min(10.0, score)), 1)

    breakdown = parsed.get("score_breakdown", {})
    score_breakdown = {
        "company_tier":    int(breakdown.get("company_tier", 0)),
        "impact_type":     int(breakdown.get("impact_type", 0)),
        "domain_match":    int(breakdown.get("domain_match", 0)),
        "trending_signal": float(breakdown.get("trending_signal", 0)),
    }

    return {
        "headline":          headline,
        "summary":           summary,
        "relevance_score":   score,
        "score_breakdown":   score_breakdown,
        "sectors":           sectors,
        "engagement_reason": engagement_reason,
        "workflow_angle":    workflow_angle,
        "linkedin_hook":     linkedin_hook,
    }
