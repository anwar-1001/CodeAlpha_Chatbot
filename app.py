#!/usr/bin/env python3
"""Web UI for the CodeAlpha chatbot — Python standard library only.

Run:  python3 app.py            (then open http://localhost:8000)
      python3 app.py --cli      (terminal chat instead)
"""
import argparse
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from chatbot import Chatbot, cli

BASE = Path(__file__).resolve().parent
bot = Chatbot()


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path in ("/", "/index.html"):
            body = (BASE / "static" / "index.html").read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        else:
            self.send_error(404)

    def do_POST(self):
        if self.path != "/chat":
            self.send_error(404)
            return
        length = int(self.headers.get("Content-Length", 0))
        try:
            payload = json.loads(self.rfile.read(length) or b"{}")
        except json.JSONDecodeError:
            payload = {}
        message = str(payload.get("message", ""))
        tag, confidence = bot.predict(message)
        body = json.dumps(
            {"reply": bot.reply(message), "intent": tag, "confidence": round(confidence, 2)}
        ).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):  # keep console quiet
        pass


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="CodeAlpha Chatbot")
    parser.add_argument("--cli", action="store_true", help="Run terminal chat")
    parser.add_argument("--port", type=int, default=8000)
    args = parser.parse_args()
    if args.cli:
        cli()
    else:
        print(f"Chatbot running at http://localhost:{args.port}")
        ThreadingHTTPServer(("0.0.0.0", args.port), Handler).serve_forever()
