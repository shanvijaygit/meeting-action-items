# Meeting Action Items

Turn a meeting transcript into a short, evidence-backed list of commitments, owners, and deadlines. The app uses an OpenAI-compatible chat-completions API when configured; a clearly labeled fixture mode lets anyone try the end-to-end UI without a key.

## Run the demo

Requires Python 3.10+ and no packages.

```bash
python app.py
```

Open [http://localhost:8000](http://localhost:8000), choose one of the sample transcripts, and click **Extract in demo mode**. This mode returns saved outputs for those examples; it does not pretend to call a language model. To analyze your own transcript, configure a provider below and choose **Use LLM**.

## Use a language model

The app sends the transcript and the prompt in `prompt.py` to an OpenAI-compatible `/chat/completions` endpoint. Set the key and, optionally, the endpoint and model:

```bash
export OPENAI_API_KEY="your-api-key"
export LLM_MODEL="gpt-4o-mini" # optional
export LLM_BASE_URL="https://api.openai.com/v1" # optional
python app.py
```

The key stays on the server and is never sent to the browser. The app does not save transcripts. Treat meeting text as sensitive and use a provider approved for your organization.

## Prompt checks on realistic cases

`cases.json` contains three anonymized, realistic meeting scenarios: clear commitments, conditional/relative commitments, and discussion without an accepted assignment. The expected outputs are hand-authored reference labels, not model results.

Run the local checks (no key/network required):

```bash
python -m unittest discover -s tests -v
```

To run the actual prompt against all cases and see per-case pass/fail checks, configure the same environment variables and run:

```bash
python scripts/evaluate_prompt.py
```

The evaluator checks expected task/owner/deadline phrases and verifies that unassigned discussion is not promoted to an action. It prints each case's extracted items and a summary; model outputs can vary, so review the results rather than treating this small set as a benchmark.
