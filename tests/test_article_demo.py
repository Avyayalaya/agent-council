"""Offline integrity checks for the public article's actual review trail."""
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import unittest

from agent_council.config import load_config, validate_config
from agent_council.schema import validate

ROOT = Path(__file__).resolve().parents[1]
EXAMPLE = ROOT / "examples" / "article-review"
RECORDS = EXAMPLE / "recorded"
ROLES = ("skeptic", "voice_identity", "evidence", "strategy")


def load(name):
    return json.loads((RECORDS / name).read_text(encoding="utf-8"))


def text_hash(path):
    return hashlib.sha256(path.read_text(encoding="utf-8").encode("utf-8")).hexdigest()


class ArticleDemoTests(unittest.TestCase):
    def test_accepted_rounds_and_rejected_synthesis_are_preserved(self):
        for round_num in (1, 2):
            for role in ROLES:
                with self.subTest(role=role, round=round_num):
                    self.assertEqual(validate(load(f"r{round_num}-{role}.json"), role, round_num), (True, []))
        valid, errors = validate(load("adjudicator-initial-invalid.json"), "adjudicator", 3)
        self.assertFalse(valid)
        self.assertEqual(errors, load("run.json")["initial_synthesis_errors"])
        self.assertEqual(validate(load("adjudicator-retry.json"), "adjudicator", 3), (True, []))

    def test_shared_packets_and_input_hashes_match_captured_records(self):
        for filename, expected in (
            ("shared-r1-packet.md", [load(f"r1-{role}.json") for role in ROLES]),
            ("adjudicator-input.md", [load(f"r{n}-{role}.json") for n in (1, 2) for role in ROLES]),
        ):
            text = (RECORDS / filename).read_text(encoding="utf-8")
            self.assertEqual([json.loads(s) for s in re.findall(r"```json\s*(.*?)\s*```", text, re.S)], expected)
        run = load("run.json")
        self.assertEqual(text_hash(EXAMPLE / "article-v1.md"), run["artifact_text_sha256"])
        self.assertEqual(text_hash(EXAMPLE / "voice-v1.md"), run["voice_text_sha256"])
        self.assertEqual(text_hash(RECORDS / "effective-brief.md"), run["review_brief_sha256"])
        for name, expected in run["response_text_sha256"].items():
            self.assertEqual(text_hash(RECORDS / name), expected, name)

    def test_website_data_is_an_exact_derivative_not_reauthored_reviews(self):
        spec = importlib.util.spec_from_file_location("build_article_demo", ROOT / "scripts" / "build_article_demo.py")
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        self.assertEqual((ROOT / "_data" / "article_review.json").read_text(encoding="utf-8"), module.serialized())
        for role in module.build()["roles"]:
            self.assertEqual(role["r1"], load(f"r1-{role['id']}.json"))
            self.assertEqual(role["r2"], load(f"r2-{role['id']}.json"))

    def test_public_inputs_and_config_are_portable_and_scoped(self):
        config = load_config(EXAMPLE / "council.example.yaml")
        self.assertEqual(validate_config(config), [])
        refs = [ref for role in config["deliberators"] for ref in role.get("context_refs", [])]
        self.assertEqual([(EXAMPLE / ref).resolve() for ref in refs], [(EXAMPLE / "voice-v1.md").resolve()])
        for path in EXAMPLE.rglob("*"):
            if path.is_file():
                text = path.read_text(encoding="utf-8")
                self.assertNotRegex(text, r"(?i)C:\\+Users\\|Agent_Prime|session-state|gh[pousr]_[A-Za-z0-9]{20,}")
        self.assertNotEqual(text_hash(EXAMPLE / "article-v2.md"), load("verdict.json")["artifact_sha256"])


if __name__ == "__main__":
    unittest.main()
