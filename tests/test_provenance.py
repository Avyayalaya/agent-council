"""Receipts observe the owning process, not ambient imports or secret settings."""

import asyncio
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import sys
import tempfile
import types
import unittest
from unittest.mock import patch

from agent_council.config import load_config
from agent_council.provenance import ProcessProvenance


ROOT = Path(__file__).resolve().parents[1]


class ProvenanceTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.config = load_config(ROOT / "tests" / "council.example.yaml")
        self.config["runtime"]["secret"] = "SECRET_CREDENTIAL"
        self.config["runtime"]["flags"] = ["SECRET_FLAGS"]
        self.config["runtime"]["model"] = "auto"
        for role in self.config["deliberators"]:
            role["prompt"] = str(ROOT / "prompts" / f"{role['id']}.md")
            role["context_refs"] = [str(self.root / "SECRET_CORPUS_DO_NOT_READ")]
        self.config["adjudicator"]["prompt"] = str(ROOT / "prompts" / "adjudicator.md")
        self.path = self.root / "config.yaml"
        lines = [
            "runtime:", "  type: mock_cli", "  model: auto",
            "  secret: SECRET_CREDENTIAL", "  flags:", "    - SECRET_FLAGS",
            "deliberators:",
        ]
        for role in self.config["deliberators"]:
            lines += [
                f"  - id: {role['id']}", f"    prompt: {role['prompt']}",
                "    context_refs:", f"      - {role['context_refs'][0]}",
            ]
        lines += ["adjudicator:", f"  prompt: {self.config['adjudicator']['prompt']}"]
        self.path.write_text("\n".join(lines), encoding="utf-8")
        self.module_path = self.root / "server.py"
        self.module_path.write_text("def identity():\n    return 'original'\n")
        spec = importlib.util.spec_from_file_location("receipt_test_server", self.module_path)
        self.module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(self.module)
        self.provenance = ProcessProvenance(self.module_path, self.module)

    def test_receipt_is_live_scoped_and_contains_no_private_values(self):
        first = self.provenance.describe(self.path)
        second = self.provenance.describe(self.path)
        self.assertEqual(os.getpid(), first["process"]["pid"])
        self.assertEqual(first["process"]["instance_id"], second["process"]["instance_id"])
        self.assertEqual(sys.executable, first["process"]["interpreter"])
        self.assertTrue(first["module_files_unchanged"])
        self.assertTrue(first["loaded_function_code_unchanged"])
        self.assertTrue(second["loaded_function_code_unchanged"])
        self.assertEqual(hashlib.sha256(self.path.read_bytes()).hexdigest(),
                         first["selected_configuration"]["sha256"])
        self.assertEqual(5, len(first["selected_configuration"]["prompts"]))
        self.assertNotIn("SECRET", json.dumps(first))
        self.assertNotIn(str(self.path), json.dumps(first))

    def test_active_frame_references_do_not_change_loaded_fingerprints(self):
        describe = ProcessProvenance.describe
        code = describe.__code__
        for _ in range(3):
            receipt = describe(self.provenance, self.path)
            self.assertTrue(receipt["loaded_function_code_unchanged"])
        self.assertIs(code, describe.__code__)

    def test_changed_disk_is_not_presented_as_changed_loaded_code(self):
        self.module_path.write_text("def identity():\n    return 'changed on disk'\n")
        receipt = self.provenance.describe(self.path)
        self.assertFalse(receipt["module_files_unchanged"])
        self.assertTrue(receipt["loaded_function_code_unchanged"])
        self.assertEqual("original", self.module.identity())

    def test_changed_loaded_function_is_distinguished_from_disk(self):
        exec("def identity():\n    return 'patched'\n", self.module.__dict__)
        receipt = self.provenance.describe(self.path)
        self.assertTrue(receipt["module_files_unchanged"])
        self.assertFalse(receipt["loaded_function_code_unchanged"])

    def test_actual_mcp_callback_reports_own_process_without_model_call(self):
        import runpy
        class StubMCP:
            def __init__(self, name):
                pass

            def tool(self):
                return lambda function: function

        module = types.ModuleType("mcp.server.fastmcp")
        module.FastMCP = StubMCP
        with patch.dict(sys.modules, {"mcp.server.fastmcp": module}):
            namespace = runpy.run_path(str(ROOT / "mcp" / "agent_council_mcp_server.py"))
        receipt = asyncio.run(namespace["council_provenance"](str(self.path)))
        self.assertEqual(os.getpid(), receipt["process"]["pid"])
        self.assertIn("mcp_server", receipt["startup_modules"])
        self.assertNotIn("runtime_preflight", receipt)
        with self.assertRaisesRegex(ValueError, "only for copilot_acp"):
            asyncio.run(namespace["council_provenance"](str(self.path), True))
