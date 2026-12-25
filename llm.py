"""Minimal OpenAI-compatible chat completions client using the standard library."""

import json
import os
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from prompt import SYSTEM_PROMPT, parse_response


def extract_action_items(transcript):
    api_key = os.environ.get("OPENAI_API_KEY")
    if not api_key:
        raise RuntimeError("Set OPENAI_API_KEY to analyze a custom transcript with an LLM.")

    base_url = os.environ.get("LLM_BASE_URL", "https://api.openai.com/v1").rstrip("/")
    model = os.environ.get("LLM_MODEL", "gpt-4o-mini")
    body = json.dumps(
        {
            "model": model,
            "temperature": 0,
            "response_format": {"type": "json_object"},
            "messages": [
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": f"Extract action items from this transcript:\n\n{transcript}"},
            ],
        }
    ).encode()
    request = Request(
        f"{base_url}/chat/completions",
        data=body,
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        },
        method="POST",
    )
    try:
        with urlopen(request, timeout=60) as response:
            result = json.loads(response.read())
    except HTTPError as error:
        detail = error.read().decode("utf-8", errors="replace")[:500]
        raise RuntimeError(f"LLM provider returned HTTP {error.code}: {detail}") from error
    except (URLError, TimeoutError) as error:
        reason = getattr(error, "reason", error)
        raise RuntimeError(f"Could not reach LLM provider: {reason}") from error

    try:
        content = result["choices"][0]["message"]["content"]
    except (KeyError, IndexError, TypeError) as error:
        raise RuntimeError("LLM provider returned an unexpected response shape.") from error
    try:
        return parse_response(content)
    except (json.JSONDecodeError, ValueError) as error:
        raise RuntimeError(f"LLM returned invalid action-item JSON: {error}") from error
