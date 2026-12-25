import json
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import llm  # noqa: E402
from prompt import SYSTEM_PROMPT  # noqa: E402


class LlmClientTests(unittest.TestCase):
    def test_sends_system_prompt_and_parses_provider_response(self):
        response_body = json.dumps({
            "choices": [{
                "message": {
                    "content": '{"action_items":[{"task":"Send notes","owner":"Ari","due_date":null,"evidence":"I will send notes"}]}'
                }
            }]
        }).encode()

        class FakeResponse:
            def __enter__(self):
                return self

            def __exit__(self, *args):
                return False

            def read(self):
                return response_body

        with patch.dict("os.environ", {"OPENAI_API_KEY": "test-key"}):
            with patch.object(llm, "urlopen", return_value=FakeResponse()) as mocked_urlopen:
                result = llm.extract_action_items("Ari: I will send notes.")

        request = mocked_urlopen.call_args.args[0]
        payload = json.loads(request.data)
        self.assertIn(SYSTEM_PROMPT, payload["messages"][0]["content"])
        self.assertIn("Ari: I will send notes.", payload["messages"][1]["content"])
        self.assertEqual(result["action_items"][0]["owner"], "Ari")


if __name__ == "__main__":
    unittest.main()
