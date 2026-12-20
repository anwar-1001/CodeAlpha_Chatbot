"""Retrieval-based chatbot engine.

The user's message is normalised and scored against every pattern in
intents.json using token overlap (Jaccard similarity) with a bonus for
exact / substring matches. The best-scoring intent above a confidence
threshold provides the reply; otherwise a fallback response is returned.
Pure standard library — no heavy ML dependencies.
"""
from __future__ import annotations

import json
import random
import re
from pathlib import Path

BASE = Path(__file__).resolve().parent
FALLBACKS = [
    "Sorry, I did not understand that. Try asking about cloud computing or DevOps.",
    "I am not sure about that yet. Type 'help' to see what I can answer.",
]


def tokenise(text: str) -> set[str]:
    return set(re.findall(r"[a-z0-9\u0600-\u06FF]+", text.lower()))


class Chatbot:
    def __init__(self, intents_path: str | Path = BASE / "intents.json", threshold: float = 0.34):
        data = json.loads(Path(intents_path).read_text(encoding="utf-8"))
        self.intents = data["intents"]
        self.threshold = threshold
        self._rng = random.Random()

    def _score(self, message: str, pattern: str) -> float:
        msg, pat = message.strip().lower(), pattern.strip().lower()
        if msg == pat:
            return 1.0
        if re.search(rf"(?<!\w){re.escape(pat)}(?!\w)", msg) or re.search(
            rf"(?<!\w){re.escape(msg)}(?!\w)", pat
        ):
            return 0.9
        a, b = tokenise(msg), tokenise(pat)
        if not a or not b:
            return 0.0
        return len(a & b) / len(a | b)

    def predict(self, message: str) -> tuple[str, float]:
        """Return (intent_tag, confidence) for a message."""
        best_tag, best_score = "fallback", 0.0
        for intent in self.intents:
            for pattern in intent["patterns"]:
                score = self._score(message, pattern)
                if score > best_score:
                    best_tag, best_score = intent["tag"], score
        if best_score < self.threshold:
            return "fallback", best_score
        return best_tag, best_score

    def reply(self, message: str) -> str:
        if not message or not message.strip():
            return "Please type a message."
        tag, _ = self.predict(message)
        if tag == "fallback":
            return self._rng.choice(FALLBACKS)
        for intent in self.intents:
            if intent["tag"] == tag:
                return self._rng.choice(intent["responses"])
        return self._rng.choice(FALLBACKS)


def cli() -> None:
    bot = Chatbot()
    print("CodeAlpha Chatbot — type 'bye' to exit.")
    while True:
        try:
            message = input("You: ").strip()
        except (EOFError, KeyboardInterrupt):
            break
        if not message:
            continue
        print("Bot:", bot.reply(message))
        if bot.predict(message)[0] == "goodbye":
            break


if __name__ == "__main__":
    cli()
