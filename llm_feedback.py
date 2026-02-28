import os
import logging
import json
from typing import Dict
from dotenv import load_dotenv
import openai

logger = logging.getLogger(__name__)
load_dotenv()
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
if OPENAI_API_KEY:
    openai.api_key = OPENAI_API_KEY


DEFAULT_MODEL = os.getenv("OPENAI_MODEL", "gpt-3.5-turbo")


def request_feedback(payload: Dict) -> Dict:
    """Send metrics and transcript to OpenAI and return structured feedback JSON.

    Expects payload keys: transcript, scores (dict), emotion, confidence
    """
    try:
        if not OPENAI_API_KEY:
            logger.warning("OPENAI_API_KEY not set, returning basic canned feedback.")
            return {
                "behavioral_analysis": "OpenAI key not configured.",
                "communication_feedback": "Enable OPENAI_API_KEY to receive detailed feedback.",
                "confidence_feedback": "N/A",
                "tone_analysis": "N/A",
                "star_suggestion": "N/A",
                "improved_answer": "N/A",
            }

        system_prompt = (
            "You are an expert interview coach. Receive a JSON payload with transcript and scores and return a JSON object"
            " with keys: behavioral_analysis, communication_feedback, confidence_feedback, tone_analysis, star_suggestion, improved_answer."
            " Provide concise actionable advice and a STAR-structured suggestion for improvement."
        )

        user_message = "Here is the payload:\n" + json.dumps(payload, indent=2)

        response = openai.ChatCompletion.create(
            model=DEFAULT_MODEL,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_message},
            ],
            temperature=0.7,
            max_tokens=800,
        )
        text = response["choices"][0]["message"]["content"].strip()

        # Try to parse JSON from model output; fall back to raw text
        try:
            parsed = json.loads(text)
            return parsed
        except Exception:
            return {"improved_answer": text, "raw_text": text}

    except Exception as e:
        logger.exception("LLM feedback request failed: %s", e)
        return {
            "behavioral_analysis": "Error contacting LLM.",
            "communication_feedback": str(e),
            "confidence_feedback": "Error",
            "tone_analysis": "Error",
            "star_suggestion": "Error",
            "improved_answer": "Error",
        }


if __name__ == "__main__":
    example = {
        "transcript": "Thank you for having me. I am excited about the role.",
        "scores": {"confidence": 72},
        "emotion": "happy",
        "confidence": 72,
    }
    print(request_feedback(example))
"""LLM-powered feedback module for AI Smart Interview Coach.

Uses OpenAI GPT (gpt-4o / gpt-4o-mini) to generate structured
interview feedback based on analysis results.
"""

import json
import os
from typing import Any, Dict, Optional

from dotenv import load_dotenv

# Support both new and classic OpenAI clients, but fail gracefully if unavailable
try:  # New-style client (openai>=1.x)
    from openai import OpenAI  # type: ignore[attr-defined]

    _HAS_NEW_CLIENT = True
    _OPENAI_AVAILABLE = True
except Exception:  # pragma: no cover
    try:
        import openai  # type: ignore

        _HAS_NEW_CLIENT = False
        _OPENAI_AVAILABLE = True
    except Exception:
        OpenAI = None  # type: ignore[assignment]
        openai = None  # type: ignore[assignment]
        _HAS_NEW_CLIENT = False
        _OPENAI_AVAILABLE = False


load_dotenv()


def _get_api_key() -> Optional[str]:
    """Return OpenAI API key from environment or None if missing."""
    return os.getenv("OPENAI_API_KEY")


def _build_prompt(data: Dict[str, Any]) -> Dict[str, Any]:
    """Build system and user messages for GPT call."""
    system_msg = (
        "You are a professional interview coach. "
        "Analyze the candidate’s response using communication psychology and "
        "hiring standards. Provide structured, actionable, and constructive feedback. "
        "You MUST respond with valid JSON ONLY, no explanation, no markdown, "
        "matching this exact schema: {"
        "  'behavioral_analysis': str,"
        "  'communication_feedback': str,"
        "  'confidence_feedback': str,"
        "  'tone_analysis': str,"
        "  'star_suggestion': str,"
        "  'improved_answer': str"
        "}."
    )

    user_payload = {
        "Transcript": data.get("transcript", ""),
        "Emotion": data.get("emotion", ""),
        "Eye Contact Score": data.get("eye_contact_score", 0),
        "Filler Words": data.get("filler_count", 0),
        "Clarity Score": data.get("clarity_score", 0),
        "Confidence Score": data.get("confidence_score", 0),
    }

    user_msg = (
        "Analyze the following interview response and return JSON using the specified schema. "
        "User input: " + json.dumps(user_payload)
    )

    return {
        "system": system_msg,
        "user": user_msg,
    }


def _parse_json_response(text: str) -> Dict[str, Any]:
    """Best-effort JSON parsing: extract first {...} block and json.loads it."""
    text = text.strip()

    # Strip code fences if present
    if text.startswith("```"):
        text = text.strip("`\n ")
        if "{" in text:
            text = text[text.find("{") :]

    # Isolate JSON block
    start = text.find("{")
    end = text.rfind("}")
    if start != -1 and end != -1 and end > start:
        text = text[start : end + 1]

    try:
        data = json.loads(text)
        if isinstance(data, dict):
            return data
    except Exception:
        pass

    # Fallback empty structure
    return {
        "behavioral_analysis": "",
        "communication_feedback": "",
        "confidence_feedback": "",
        "tone_analysis": "",
        "star_suggestion": "",
        "improved_answer": "",
    }


def generate_llm_feedback(data_dict: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    """Generate structured LLM feedback.

    Args:
        data_dict: expected keys:
            transcript, emotion, eye_contact_score, filler_count,
            clarity_score, confidence_score

    Returns:
        Dict matching required JSON schema, or None if API unavailable.
    """
    # If OpenAI client is not installed, skip LLM feedback entirely.
    if not _OPENAI_AVAILABLE:
        return None

    api_key = _get_api_key()
    if not api_key:
        return None

    msgs = _build_prompt(data_dict)

    try:
        if _HAS_NEW_CLIENT:
            client = OpenAI(api_key=api_key)  # type: ignore
            resp = client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {"role": "system", "content": msgs["system"]},
                    {"role": "user", "content": msgs["user"]},
                ],
                temperature=0.4,
            )
            content = resp.choices[0].message.content or "{}"
        else:  # classic openai package
            openai.api_key = api_key  # type: ignore[attr-defined]
            resp = openai.ChatCompletion.create(  # type: ignore[attr-defined]
                model="gpt-4o-mini",
                messages=[
                    {"role": "system", "content": msgs["system"]},
                    {"role": "user", "content": msgs["user"]},
                ],
                temperature=0.4,
            )
            content = resp["choices"][0]["message"]["content"]

        parsed = _parse_json_response(content or "{}")

        # Ensure all required keys exist
        for key in [
            "behavioral_analysis",
            "communication_feedback",
            "confidence_feedback",
            "tone_analysis",
            "star_suggestion",
            "improved_answer",
        ]:
            parsed.setdefault(key, "")

        # Optional bonus: strengthen motivation when confidence is low
        try:
            if float(data_dict.get("confidence_score", 0)) < 50:
                extra = (
                    " Remember: every strong communicator started somewhere. "
                    "Focus on one specific improvement per practice session and track your progress."
                )
                parsed["confidence_feedback"] = (
                    (parsed.get("confidence_feedback", "") + extra).strip()
                )
        except Exception:
            pass

        return parsed

    except Exception:
        # Fail gracefully: caller will show 'LLM feedback unavailable'
        return None

