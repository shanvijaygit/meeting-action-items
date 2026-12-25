"""Run the production prompt against all reference cases using the configured LLM."""

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from llm import extract_action_items  # noqa: E402


def contains(value, phrase):
    return phrase.casefold() in (value or "").casefold()


def evaluate(case, result):
    items = result["action_items"]
    failures = []
    for expected in case["expected"]:
        match = next(
            (
                item for item in items
                if contains(item["task"], expected["task_contains"])
                and contains(item["owner"], expected["owner_contains"])
            ),
            None,
        )
        if not match:
            failures.append(
                f"missing task/owner: {expected['task_contains']} / {expected['owner_contains']}"
            )
            continue
        due = expected["due_contains"]
        if due is None and match["due_date"] is not None:
            failures.append(f"unexpected deadline for {expected['task_contains']}: {match['due_date']}")
        elif due and not contains(match["due_date"], due):
            failures.append(f"missing deadline phrase {due!r} for {expected['task_contains']}")
    for phrase in case["forbidden_task_phrases"]:
        if any(contains(item["task"], phrase) for item in items):
            failures.append(f"unassigned discussion promoted to task: {phrase}")
    for item in items:
        evidence = item["evidence"]
        if not evidence or not contains(case["transcript"], evidence):
            failures.append(f"evidence is missing or not an exact transcript quote: {item['task']}")
    if len(items) > len(case["expected"]):
        failures.append(f"expected at most {len(case['expected'])} items, got {len(items)}")
    return failures


def main():
    cases = json.loads((ROOT / "cases.json").read_text(encoding="utf-8"))
    passed = 0
    for case in cases:
        print(f"\n[{case['id']}] {case['title']}")
        result = extract_action_items(case["transcript"])
        print(json.dumps(result, indent=2, ensure_ascii=False))
        failures = evaluate(case, result)
        if failures:
            print("FAIL: " + "; ".join(failures))
        else:
            passed += 1
            print("PASS")
    print(f"\nPrompt checks: {passed}/{len(cases)} cases passed")
    return 0 if passed == len(cases) else 1


if __name__ == "__main__":
    raise SystemExit(main())
