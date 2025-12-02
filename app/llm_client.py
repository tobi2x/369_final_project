import os
import requests
import json
from dotenv import load_dotenv

load_dotenv()

LLM_URL = os.getenv("LLM_URL")
LLM_MODEL = os.getenv("LLM_MODEL")

SYSTEM_PROMPT = """
You are an API that extracts structured expense data from user text.
Always respond with VALID JSON ONLY. No comments, no explanation, no extra text.

Expected schema:
{
  "items": [
    {
      "amount": number,         // in USD dollars
      "currency": "USD",
      "category": string,       // e.g. "Food & Dining", "Transport", "Utilities", "Entertainment", "Other"
      "merchant": string|null,
      "description": string
    }
  ]
}

Rules:
- Amounts must be numbers, not strings.
- If multiple expenses are mentioned, return multiple objects.
- If no expenses found, return { "items": [] }.
- Do NOT rhyme, do NOT roleplay, do NOT add text outside valid JSON.
"""

class LLMParseError(Exception):
    """Raised when the LLM produces invalid or unparseable output."""
    pass


def call_llm(text: str) -> dict:
    """Send a prompt to the local LLM and return raw JSON output."""
    body = {
        "model": LLM_MODEL,
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": text}
        ],
        "temperature": 0.1,
        "max_tokens": 256,
        "stream": False
    }

    try:
        response = requests.post(LLM_URL, json=body, timeout=10)
        response.raise_for_status()
    except Exception as e:
        raise LLMParseError(f"Failed calling LLM: {e}")

    try:
        content = response.json()["choices"][0]["message"]["content"]
    except Exception:
        raise LLMParseError("LLM returned unexpected response format.")

    return content


def parse_expenses_from_text(text: str) -> dict:
    """Call the LLM and parse its JSON response safely."""
    raw = call_llm(text)

    try:
        parsed = json.loads(raw)
    except json.JSONDecodeError:
        raise LLMParseError(f"LLM returned invalid JSON: {raw}")

    if "items" not in parsed or not isinstance(parsed["items"], list):
        raise LLMParseError("LLM JSON missing 'items' list.")

    return parsed
