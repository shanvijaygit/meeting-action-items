"""Tiny web app for the meeting action-item demo."""

import json
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

from llm import extract_action_items


ROOT = Path(__file__).parent


def load_cases():
    return json.loads((ROOT / "cases.json").read_text(encoding="utf-8"))


class Handler(BaseHTTPRequestHandler):
    def _json(self, status, data):
        body = json.dumps(data).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        path = urlparse(self.path).path
        if path == "/api/examples":
            self._json(
                200,
                [
                    {"id": case["id"], "title": case["title"], "transcript": case["transcript"]}
                    for case in load_cases()
                ],
            )
            return
        if path not in ("/", "/index.html"):
            self._json(404, {"error": "Not found"})
            return
        body = (ROOT / "index.html").read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_POST(self):
        if urlparse(self.path).path != "/api/extract":
            self._json(404, {"error": "Not found"})
            return
        try:
            try:
                length = int(self.headers.get("Content-Length", "0"))
            except ValueError:
                self._json(400, {"error": "Content-Length must be an integer."})
                return
            if length <= 0 or length > 100_000:
                self._json(400, {"error": "Request must contain at most 100 KB of JSON."})
                return
            payload = json.loads(self.rfile.read(length))
            if not isinstance(payload, dict):
                self._json(400, {"error": "Request body must be a JSON object."})
                return
            mode = payload.get("mode")
            if mode == "demo":
                case = next((c for c in load_cases() if c["id"] == payload.get("case_id")), None)
                if not case:
                    self._json(400, {"error": "Choose one of the provided sample transcripts for demo mode."})
                    return
                self._json(200, {"action_items": case["demo_output"], "mode": "demo"})
                return
            if mode != "llm":
                self._json(400, {"error": "Mode must be 'demo' or 'llm'."})
                return
            transcript = payload.get("transcript")
            if not isinstance(transcript, str) or not transcript.strip():
                self._json(400, {"error": "Enter a meeting transcript."})
                return
            if len(transcript) > 50_000:
                self._json(400, {"error": "Transcript must be 50,000 characters or fewer."})
                return
            result = extract_action_items(transcript)
            self._json(200, {**result, "mode": "llm"})
        except json.JSONDecodeError:
            self._json(400, {"error": "Request body must be valid JSON."})
        except (RuntimeError, ValueError) as error:
            self._json(502, {"error": str(error)})

    def log_message(self, fmt, *args):
        print("%s - %s" % (self.address_string(), fmt % args))


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "8000"))
    print(f"Meeting Action Items running at http://localhost:{port}")
    ThreadingHTTPServer(("127.0.0.1", port), Handler).serve_forever()
