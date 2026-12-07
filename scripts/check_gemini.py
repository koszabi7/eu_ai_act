"""Quick check that the Gemini API key in .env works. Stdlib only."""
import json
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path

MODEL = os.environ.get("GEMINI_MODEL", "gemini-flash-latest")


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
key = os.environ.get("GEMINI_API_KEY")
if not key:
    sys.exit("GEMINI_API_KEY not found (.env or environment).")

url = f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent"
body = json.dumps(
    {"contents": [{"parts": [{"text": "Reply with exactly one word: OK"}]}]}
).encode()
req = urllib.request.Request(
    url, data=body, headers={"Content-Type": "application/json", "x-goog-api-key": key}
)

try:
    with urllib.request.urlopen(req, timeout=30) as r:
        data = json.load(r)
    text = data["candidates"][0]["content"]["parts"][0]["text"].strip()
    print(f"SUCCESS ({MODEL}): {text}")
except urllib.error.HTTPError as e:
    print(f"FAILED: HTTP {e.code}\n{e.read().decode()[:500]}")
    sys.exit(1)
except Exception as e:
    print(f"FAILED: {e}")
    sys.exit(1)
