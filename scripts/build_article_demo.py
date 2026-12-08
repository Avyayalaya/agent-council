"""Build the website's read-only data from the retained article review."""
import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RECORDS = ROOT / "examples" / "article-review" / "recorded"
TARGET = ROOT / "_data" / "article_review.json"
ROLES = [
    ("skeptic", "Skeptic", "Does the conclusion follow?"),
    ("voice_identity", "Voice", "Does this sound like the supplied writer?"),
    ("evidence", "Evidence", "Which claims does the supplied support establish?"),
    ("strategy", "Strategy", "Does this help the reader make the intended decision?"),
]


def load(name):
    return json.loads((RECORDS / name).read_text(encoding="utf-8"))


def build():
    verdict = load("verdict.json")
    roles = []
    for key, label, responsibility in ROLES:
        result = verdict["deliberators"][key]
        roles.append({
            "id": key, "name": label, "responsibility": responsibility,
            "r1": load(f"r1-{key}.json"), "r2": load(f"r2-{key}.json"),
            "metadata": result,
            "score_delta": result["r2_score"] - result["r1_score"],
            "block_changed": result["r2_would_block"] != result["r1_would_block"],
        })
    return {"run": load("run.json"), "roles": roles, "verdict": verdict,
            "adjudicator": load("adjudicator-retry.json"),
            "initial_adjudicator": load("adjudicator-initial-invalid.json")}


def serialized():
    return json.dumps(build(), ensure_ascii=False, indent=2) + "\n"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Fail if the generated website data is stale.")
    args = parser.parse_args()
    expected = serialized()
    if args.check:
        if not TARGET.is_file() or TARGET.read_text(encoding="utf-8") != expected:
            raise SystemExit("Article website data is stale. Run python scripts/build_article_demo.py")
        print("Article website data matches the retained recording.")
    else:
        TARGET.parent.mkdir(exist_ok=True)
        TARGET.write_text(expected, encoding="utf-8")
        print(TARGET)
