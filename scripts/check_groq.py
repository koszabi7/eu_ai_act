"""Quick check that the Groq API key in .env works. Stdlib only."""
import json
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path

MODEL = os.environ.get("GROQ_MODEL", "openai/gpt-oss-120b")


def load_env(path: Path) -> None:
    if not path.exists():
        return
    for line in path.read_text().splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        os.environ.setdefault(k.strip(), v.strip().strip("'\""))


load_env(Path(__file__).resolve().parent.parent / ".env")
key = os.environ.get("GROQ_API_KEY")
if not key:
    sys.exit("GROQ_API_KEY not found (.env or environment).")

body = json.dumps(
    {"model": MODEL, "messages": [{"role": "user", "content": "Reply with exactly one word: OK"}]}
).encode()
req = urllib.request.Request(
    "https://api.groq.com/openai/v1/chat/completions",
    data=body,
    headers={
        "Content-Type": "application/json",
        "Authorization": f"Bearer {key}",
        "User-Agent": "eu-ai-act-navigator-test/0.1",
    },
)

try:
    with urllib.request.urlopen(req, timeout=30) as r:
        data = json.load(r)
    print(f"SUCCESS ({MODEL}): {data['choices'][0]['message']['content'].strip()}")
except urllib.error.HTTPError as e:
    print(f"FAILED: HTTP {e.code}\n{e.read().decode()[:500]}")
    sys.exit(1)
except Exception as e:
    print(f"FAILED: {e}")
    sys.exit(1)
