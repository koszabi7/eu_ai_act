"""Parse data/ai-act/{en,hu}/*.md into data/index.json (SPECIFICATION §3)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from app.corpus import INDEX_PATH, write_index  # noqa: E402

if __name__ == "__main__":
    idx = write_index()
    n = {lang: len(u) for lang, u in idx["units"].items()}
    c = {lang: sum(1 for x in u.values() if x["citable"]) for lang, u in idx["units"].items()}
    print(f"wrote {INDEX_PATH} – units {n}, citable {c}, corpus {idx['corpus_version']}")
