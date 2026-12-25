import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from prompt import SYSTEM_PROMPT, parse_response  # noqa: E402
from scripts.evaluate_prompt import evaluate  # noqa: E402


class PromptContractTests(unittest.TestCase):
    def test_prompt_guards_against_invented_assignments(self):
        self.assertIn("Do not turn suggestions", SYSTEM_PROMPT)
        self.assertIn("Use null for an owner or deadline", SYSTEM_PROMPT)
        self.assertIn("short exact quote", SYSTEM_PROMPT)

    def test_parses_plain_and_fenced_json(self):
        response = '{"action_items":[{"task":"Write notes","owner":"Alex","due_date":null,"evidence":"I will write notes"}]}'
        self.assertEqual(len(parse_response(response)["action_items"]), 1)
        self.assertEqual(len(parse_response(f"```json\n{response}\n```")["action_items"]), 1)

    def test_rejects_missing_fields_and_non_object(self):
        with self.assertRaises(ValueError):
            parse_response('{"action_items":[{"task":"Write notes"}]}')
        with self.assertRaises(ValueError):
            parse_response('{"wrong": []}')
        with self.assertRaises(json.JSONDecodeError):
            parse_response("not json")

    def test_reference_cases_cover_positive_and_negative_examples(self):
        cases = json.loads((ROOT / "cases.json").read_text(encoding="utf-8"))
        self.assertEqual(len(cases), 3)
        self.assertTrue(any(case["expected"] for case in cases))
        self.assertTrue(any(not case["expected"] for case in cases))
        for case in cases:
            with self.subTest(case=case["id"]):
                self.assertEqual(evaluate(case, {"action_items": case["demo_output"]}), [])

    def test_evaluator_rejects_unassigned_discussion(self):
        case = {
            "expected": [],
            "forbidden_task_phrases": ["gather pricing"],
            "transcript": "Priya might gather pricing.",
        }
        result = {"action_items": [{"task": "Gather pricing", "owner": None, "due_date": None, "evidence": "might gather pricing"}]}
        self.assertTrue(evaluate(case, result))


if __name__ == "__main__":
    unittest.main()
