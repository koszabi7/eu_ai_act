import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.corpus import Corpus  # noqa: E402

SAMPLES = Path(__file__).parent / "samples"


@pytest.fixture(scope="session")
def corpus():
    return Corpus.load(rebuild=True)


def sample(name: str) -> str:
    return (SAMPLES / name).read_text(encoding="utf-8")


def good_answer(lang="en", **over):
    data = json.loads(sample("good_high_risk_en.json"))
    data["language"] = lang
    data.update(over)
    return json.dumps(data, ensure_ascii=False)
