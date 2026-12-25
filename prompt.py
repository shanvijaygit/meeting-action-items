"""Prompt and response parsing for transcript extraction."""

import json


SYSTEM_PROMPT = """You extract action items from meeting transcripts.
Return only one JSON object with this shape:
{"action_items":[{"task":"...","owner":"person or null","due_date":"wording from transcript or null","evidence":"short exact quote"}]}

Rules:
- Include only concrete work that a participant explicitly accepts or commits to.
- Do not turn suggestions, questions, possibilities, topics, or unassigned discussion into commitments.
- Use null for an owner or deadline that is not explicit. Preserve relative deadline wording; do not calculate dates.
- Keep each task concise and faithful to the transcript. Do not infer missing details.
- Every item must include a short exact quote that supports the task and, when possible, its owner.
- If there are no qualifying commitments, return {"action_items":[]}."""


def parse_response(content):
    """Parse model JSON, allowing a surrounding Markdown code fence."""
    content = content.strip()
    if content.startswith("```"):
        content = content.split("\n", 1)[1]
        if content.rstrip().endswith("```"):
            content = content.rstrip()[:-3].strip()
    data = json.loads(content)
    if not isinstance(data, dict) or not isinstance(data.get("action_items"), list):
        raise ValueError("Model response must be an object with an action_items array")
    for item in data["action_items"]:
        if not isinstance(item, dict) or not all(
            key in item for key in ("task", "owner", "due_date", "evidence")
        ):
            raise ValueError("Each action item must include task, owner, due_date, and evidence")
        if not isinstance(item["task"], str) or not item["task"].strip():
            raise ValueError("Each action item must have a non-empty task")
        for key in ("owner", "due_date", "evidence"):
            if item[key] is not None and not isinstance(item[key], str):
                raise ValueError(f"{key} must be a string or null")
    return data
