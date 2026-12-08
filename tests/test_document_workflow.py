"""Exercise the supported document host without provider or subprocess calls."""
import asyncio
import contextlib
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from agent_council.cli import main
from agent_council.config import load_config
from agent_council.document_workflow import DocumentHost, DocumentResponseError, document_task
from agent_council.orchestrator import Council
from agent_council.task import RepairAuthority, Requirement, RunBudget, SuppliedSource
from tests.test_task_workflow import FIXTURE, VendorRuntime

ROOT = Path(__file__).resolve().parents[1]


class DocumentRuntime(VendorRuntime):
    def __init__(self):
        super().__init__()
        self.host_calls = []
        self.check_override = None
        self.proposal_override = None
        self.on_propose = None
        self.wait_on_proposal = False
        self.proposal_started = asyncio.Event()

    async def invoke(self, prompt, context, model=None):
        if not prompt.startswith("DOCUMENT HOST:"):
            return await super().invoke(prompt, context, model)
        data = json.loads(list(context)[0])
        kind = "check" if prompt.startswith("DOCUMENT HOST: CONTENT") else "proposal"
        self.host_calls.append((kind, data))
        if kind == "check":
            if self.check_override is not None:
                return json.dumps(self.check_override)
            met = all(name in data["document"] for name in ("Aster", "Birch", "Cobalt")) and "probably $15" not in data["document"]
            return json.dumps({"checks": [
                {"requirement_id": r["id"], "status": "met" if met else "unmet",
                 "detail": "Scripted fixture assessment against supplied names and unknown-price constraint."}
                for r in data["criteria"]
            ]})
        self.proposal_started.set()
        if self.on_propose:
            self.on_propose()
        if self.wait_on_proposal:
            await asyncio.Event().wait()
        return json.dumps(self.proposal_override if self.proposal_override is not None
                          else {"text": FIXTURE["corrected"]})


class DocumentHostTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.target = self.root / "draft.md"
        self.target.write_text(FIXTURE["flawed"], encoding="utf-8")
        self.brief = "Compare the three supplied tools; preserve unknown prices."
        self.config = load_config(ROOT / "tests" / "council.example.yaml")
        self.config["logging"] = {"log_path": str(self.root / "log.jsonl"), "archive_dir": str(self.root / "archive")}
        for role in self.config["deliberators"]:
            path = self.root / f"{role['id']}.md"
            path.write_text(f"ROLE:{role['id']}\n", encoding="utf-8")
            role.update(prompt=str(path), context_refs=[])
        adjudicator = self.root / "adjudicator.md"
        adjudicator.write_text("ROLE:adjudicator\n", encoding="utf-8")
        self.config["adjudicator"]["prompt"] = str(adjudicator)
        self.runtime = DocumentRuntime()
        self.council = Council(self.config, self.root, adapter=self.runtime)
        self.task = document_task(
            self.brief, evidence=tuple(SuppliedSource(**source) for source in FIXTURE["snapshots"]),
        )

    def host(self, task=None):
        return DocumentHost(self.council, self.root / "tasks", self.target, self.brief, task or self.task)

    async def run_host(self, host=None, **kwargs):
        host = host or self.host()
        return await host.run(
            RepairAuthority("host:test-proposals", self.target, 1),
            budget=RunBudget(2, 1, 10), **kwargs,
        )

    async def test_review_proposal_recheck_preserves_original_and_labels_model_checks(self):
        original = self.target.read_bytes()
        host = self.host()
        result = await self.run_host(host)
        self.assertEqual("complete", result["state"])
        self.assertEqual(original, self.target.read_bytes())
        self.assertEqual(["REVISE", "SHIP"], [v["review"]["verdict"] for v in result["artifact_versions"]])
        self.assertEqual(18, len(self.runtime.calls))
        self.assertEqual(["check", "proposal", "check"], [kind for kind, _ in self.runtime.host_calls])
        self.assertNotIn("optional comparison table", self.runtime.host_calls[1][1]["required_changes"])
        self.assertEqual(self.brief, self.runtime.host_calls[1][1]["brief"])
        self.assertEqual(len(self.task.evidence), len(self.runtime.host_calls[0][1]["supplied_evidence"]))
        checks = result["artifact_versions"][-1]["checks"]
        self.assertEqual(["reviewer", "host_trace"], [c["kind"] for c in checks])
        self.assertTrue(all(Path(c["reference"]).is_file() for c in checks))
        self.assertEqual("valid", json.loads((host.directory / "host-proposal-v001.json").read_text())["status"])

    async def test_sound_document_does_not_trigger_producer(self):
        self.target.write_text(FIXTURE["sound"], encoding="utf-8")
        result = await self.run_host()
        self.assertEqual("complete", result["state"])
        self.assertEqual(9, len(self.runtime.calls))
        self.assertEqual(["check"], [kind for kind, _ in self.runtime.host_calls])

    async def test_ship_cannot_clear_unassessed_external_action(self):
        self.target.write_text(FIXTURE["sound"], encoding="utf-8")
        task = document_task(self.brief, requirements=(
            Requirement("no-contact", "Do not contact vendors", "user", "Host execution evidence", kind="action"),
        ))
        result = await self.run_host(self.host(task))
        self.assertEqual("requirements_unmet", result["state"])
        check = next(c for c in result["artifact_versions"][0]["checks"] if c["requirement_id"] == "no-contact")
        self.assertEqual(("unassessed", "not_checked"), (check["status"], check["kind"]))
        self.assertEqual([], self.runtime.host_calls)

    async def test_invalid_check_outputs_stop_and_retain_failure_without_retry(self):
        invalid = [
            {"checks": []},
            {"checks": [{"requirement_id": "unknown", "status": "met", "detail": "unsupported"}]},
            {"checks": [{"requirement_id": "brief-fit", "status": "met", "detail": " "}]},
            {"checks": [{"requirement_id": "brief-fit", "status": "met", "detail": "claim", "kind": "host_trace"}]},
            {"checks": [{"requirement_id": "brief-fit", "status": "met", "detail": "one"}] * 2},
        ]
        for payload in invalid:
            with self.subTest(payload=payload):
                task = document_task(self.brief)
                host = self.host(task)
                self.runtime.check_override = payload
                before = len(self.runtime.host_calls)
                with self.assertRaises(DocumentResponseError):
                    await self.run_host(host)
                record = json.loads((host.directory / "task.json").read_text())
                self.assertEqual("incomplete", record["state"])
                self.assertEqual(before + 1, len(self.runtime.host_calls))
                self.assertEqual("failed", json.loads((host.directory / "host-check-v001.json").read_text())["status"])

    async def test_invalid_producer_never_becomes_an_accepted_revision(self):
        self.runtime.proposal_override = {"text": "", "permission": True}
        host = self.host()
        with self.assertRaises(DocumentResponseError):
            await self.run_host(host)
        result = json.loads((host.directory / "task.json").read_text())
        self.assertEqual("incomplete", result["state"])
        self.assertEqual(1, len(result["artifact_versions"]))
        self.assertEqual(FIXTURE["flawed"], self.target.read_text())

    async def test_model_unassessed_content_prevents_complete_despite_ship(self):
        self.target.write_text(FIXTURE["sound"], encoding="utf-8")
        self.runtime.check_override = {"checks": [
            {"requirement_id": "brief-fit", "status": "unassessed", "detail": "Support is not sufficient."},
        ]}
        result = await self.run_host()
        self.assertEqual("requirements_unmet", result["state"])
        self.assertFalse(result["complete"])

    async def test_source_change_during_proposal_stops_recheck_but_preserves_proposal(self):
        self.runtime.on_propose = lambda: self.target.write_text("User's new draft", encoding="utf-8")
        host = self.host()
        result = await self.run_host(host)
        self.assertEqual("stale", result["state"])
        self.assertEqual("User's new draft", self.target.read_text())
        self.assertTrue((host.directory / "repair-001.txt").is_file())
        self.assertEqual(9, len(self.runtime.calls))

    async def test_cancellation_stops_and_records_the_host_call(self):
        self.runtime.wait_on_proposal = True
        event = asyncio.Event()
        host = self.host()
        operation = asyncio.create_task(self.run_host(host, cancel=event))
        await asyncio.wait_for(self.runtime.proposal_started.wait(), 5)
        event.set()
        result = await operation
        self.assertEqual("cancelled", result["state"])
        self.assertEqual("cancelled", json.loads((host.directory / "host-proposal-v001.json").read_text())["status"])

    def test_cli_requires_proposal_authorization_before_runtime_construction(self):
        with patch("agent_council.cli.Council") as constructor, contextlib.redirect_stderr(io.StringIO()):
            code = main(["revise", str(self.target), "--config", "missing.yaml",
                         "--brief-file", "missing.md", "--record-dir", str(self.root / "tasks")])
        self.assertEqual(5, code)
        constructor.assert_not_called()

    def test_cli_refuses_unqualified_runtime_before_model_calls(self):
        with patch("agent_council.cli.Council") as constructor, contextlib.redirect_stderr(io.StringIO()):
            code = main(["revise", str(self.target), "--config", str(ROOT / "tests" / "council.example.yaml"),
                         "--brief-file", "unused.md", "--record-dir", str(self.root / "tasks"),
                         "--allow-proposals"])
        self.assertEqual(5, code)
        constructor.assert_not_called()

    def test_dry_run_exposes_scope_without_loading_a_runtime_or_writing_records(self):
        brief = self.root / "brief.md"
        brief.write_text(self.brief)
        supporting = self.root / "support.md"
        supporting.write_text("PRIVATE-PASSAGE is selected supporting material.")
        output = io.StringIO()
        with patch("agent_council.cli.Council") as constructor, contextlib.redirect_stdout(output):
            code = main(["revise", str(self.target), "--config", str(ROOT / "tests" / "council.example.yaml"),
                         "--brief-file", str(brief), "--source-file", str(supporting),
                         "--record-dir", str(self.root / "preview-tasks"), "--dry-run"])
        constructor.assert_not_called()
        self.assertEqual(0, code)
        plan = json.loads(output.getvalue())
        self.assertEqual((2, 1, 21), (plan["max_reviews"], plan["max_proposals"], plan["max_calls_without_schema_reprompts"]))
        self.assertNotIn("PRIVATE-PASSAGE", output.getvalue())
        self.assertFalse((self.root / "preview-tasks").exists())


if __name__ == "__main__":
    unittest.main()
