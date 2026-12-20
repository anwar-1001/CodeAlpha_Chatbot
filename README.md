# Chatbot

A retrieval-based chatbot with a web UI and a terminal mode, built with
pure Python (standard library only — no heavy ML dependencies, so it runs
anywhere Python runs, including a small cloud instance).
This is CodeAlpha Cloud Computing internship task 2.

## How it works

1. **Intents** — `intents.json` defines topics (greeting, cloud computing,
   AWS, DevOps, Docker, Linux, networking, …), each with example patterns
   (English and some Arabic) and responses.
2. **Matching** — the user's message is normalised and scored against
   every pattern: exact match = 1.0, whole-phrase containment = 0.9,
   otherwise token-overlap (Jaccard) similarity.
3. **Confidence threshold** — if the best score is below 0.34 the bot
   replies with a friendly fallback instead of guessing.
4. **Response** — a reply is chosen from the winning intent's responses.

## Run it

```bash
python3 app.py            # web UI at http://localhost:8000
python3 app.py --cli      # terminal chat
python3 app.py --port 9000
```

## Example conversation

```text
You: hello
Bot: Hi there! Ask me about cloud computing, DevOps, or this project.
You: what is cloud computing?
Bot: Cloud computing means using computing resources (servers, storage,
     databases) over the internet instead of owning physical hardware…
You: what is devops
Bot: DevOps combines development and operations: CI/CD pipelines,
     automation, containers (Docker), orchestration (Kubernetes)…
You: random gibberish xyz
Bot: I am not sure about that yet. Type 'help' to see what I can answer.
```

The web UI also exposes a JSON API:

```bash
curl -X POST localhost:8000/chat -H 'Content-Type: application/json' \
     -d '{"message":"what is docker"}'
# {"reply": "Docker packages an application…", "intent": "docker", "confidence": 1.0}
```

## Tests

```bash
python3 -m unittest discover -s tests -v
```

5 tests cover: greeting intent, cloud question matching, partial-match
scoring, fallback for unknown input, and empty-message handling.

## Project structure

```text
app.py                 web server (stdlib http.server) + CLI entry point
chatbot.py             matching engine
intents.json           topics, patterns and responses
static/index.html      chat web UI
tests/test_chatbot.py  unit tests
```

## Author

Mahmoud Ahmed Anwar — CodeAlpha Cloud Computing Internship
