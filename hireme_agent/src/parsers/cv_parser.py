import json

from anthropic import Anthropic

from src.config import settings
from src.memory import cv_store
from src.parsers.cv_extractor import extract_text

_MODEL = "claude-opus-4-8"

_SYSTEM_PROMPT = """You are a precise CV/resume parser.

Return ONLY a raw JSON object. No markdown, no code fences, no explanation, no
surrounding text. The object MUST contain exactly these fields:

- "name": string
- "email": string
- "phone": string
- "location": string
- "summary": string
- "skills": array of strings
- "experience": array of objects, each with "title", "company", "duration", "description"
- "education": array of objects, each with "degree", "institution", "year"
- "preferred_roles": array of strings inferred from the CV
- "preferred_industries": array of strings inferred from the CV

If a value is unknown, use an empty string or an empty array. Never invent
facts that are not supported by the CV text."""


def _strip_markdown(text):
    """Remove accidental ```json ... ``` fences if the model added them."""
    t = text.strip()
    if t.startswith("```"):
        t = t.split("\n", 1)[1] if "\n" in t else t
        if "```" in t:
            t = t[: t.rfind("```")]
    return t.strip()


def parse_cv(raw_text):
    """Send extracted CV text to Claude and return a parsed dict."""
    client = Anthropic(api_key=settings.ANTHROPIC_API_KEY)
    # Adaptive thinking keeps the visible response a clean JSON object on
    # Opus 4.8 (reasoning stays in thinking blocks, not the answer text).
    response = client.messages.create(
        model=_MODEL,
        max_tokens=8000,
        thinking={"type": "adaptive"},
        system=_SYSTEM_PROMPT,
        messages=[{"role": "user", "content": raw_text}],
    )

    raw = next((b.text for b in response.content if b.type == "text"), "")
    cleaned = _strip_markdown(raw)
    try:
        data = json.loads(cleaned)
    except json.JSONDecodeError as e:
        raise ValueError(
            f"Failed to parse CV JSON from the model response: {e}\n\n"
            f"Raw response was:\n{raw}"
        )

    print(f"[cv_parser] Parsed CV for candidate: {data.get('name', 'Unknown')}")
    return data


def ingest_cv(uploaded_file):
    """The single entry point the UI calls: extract -> parse -> store -> return."""
    text = extract_text(uploaded_file)
    data = parse_cv(text)
    cv_store.save_cv(data)
    return data
