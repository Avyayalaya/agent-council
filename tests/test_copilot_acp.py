"""Fake subprocess coverage; real-client qualification never sends a prompt."""

import asyncio
import json
import os
from pathlib import Path
import shutil
import sys
import tempfile
import types
import unittest
from unittest.mock import patch

from agent_council.runtimes import build_adapter
from agent_council.runtimes.copilot_acp import CopilotACPAdapter


class CopilotACPTest(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.addCleanup(self.folder.cleanup)
        self.root = Path(self.folder.name)
        self.children = []
        self.scenario = "ok"
        self.spawn = asyncio.create_subprocess_exec
        self.environment = patch.dict(os.environ, {
            "GH_TOKEN": "fake-auth-not-a-real-token",
            "OTEL_EXPORTER_OTLP_ENDPOINT": "https://not-called.invalid",
            "COPILOT_CUSTOM_INSTRUCTIONS_DIRS": "must-not-load",
        })
        self.environment.start()
        self.addCleanup(self.environment.stop)

    def adapter(self, **overrides):
        return CopilotACPAdapter({
            "type": "copilot_acp", "binary": sys.executable, "model": "chosen-model",
            "startup_timeout_seconds": 4, "timeout_seconds": 4, **overrides,
        })

    async def fake_spawn(self, *args, **kwargs):
        script = self.root / f"fake_acp_{self.scenario}.py"
        if not script.exists():
            shutil.copyfile(Path(__file__).with_name("fake_acp.py"), script)
        child = await self.spawn(sys.executable, str(script), *args[1:], **kwargs)
        self.children.append((child, Path(kwargs["env"]["COPILOT_HOME"])))
        return child

    async def asyncTearDown(self):
        for child, home in self.children:
            self.assertIsNotNone(child.returncode, "child was not reaped")
            self.assertFalse(home.exists(), "disposable CLI state survived")

    async def test_complete_large_unicode_prompt_uses_stdin_and_explicit_model_wins(self):
        text = 'Quoted "text"\n' + "\u03b1" * 80000
        with patch("asyncio.create_subprocess_exec", side_effect=self.fake_spawn) as spawn:
            output = await self.adapter().invoke("review instructions", [text], model="override-model")
        self.assertEqual(text + "\n\n---\n\nreview instructions", output)
        self.assertNotIn("HIDDEN_THOUGHT", output)
        args = spawn.call_args.args
        self.assertEqual("override-model", args[args.index("--model") + 1])
        self.assertFalse(any(text in arg for arg in args))

    async def test_preflight_sends_no_prompt_and_reports_missing_inventory_honestly(self):
        self.scenario = "inventory_missing"
        with patch("asyncio.create_subprocess_exec", side_effect=self.fake_spawn):
            receipt = await self.adapter().preflight()
        self.assertTrue(receipt["session_created"])
        self.assertFalse(receipt["prompt_sent"])
        self.assertFalse(receipt["tool_inventory_observed"])
        self.assertIn("not supported", receipt["tool_inventory_limit"])

    async def test_public_mcp_uses_configured_adapter_without_injected_runtime(self):
        import runpy
        from agent_council.config import load_config
        from agent_council.log import CouncilLog

        root = Path(__file__).resolve().parents[1]
        class StubMCP:
            def __init__(self, name):
                pass

            def tool(self):
                return lambda function: function

        module = types.ModuleType("mcp.server.fastmcp")
        module.FastMCP = StubMCP
        with patch.dict(sys.modules, {"mcp.server.fastmcp": module}):
            namespace = runpy.run_path(str(root / "mcp" / "agent_council_mcp_server.py"))
        config = load_config(root / "council.yaml.example")
        config["runtime"] = {"type": "copilot_acp", "binary": sys.executable,
                             "model": "chosen-model", "timeout_seconds": 10}
        config["logging"] = {"log_path": str(self.root / "log.jsonl"),
                             "archive_dir": str(self.root / "archive")}
        for role in config["deliberators"]:
            role["prompt"] = str(root / "prompts" / f"{role['id']}.md")
        config["adjudicator"]["prompt"] = str(root / "prompts" / "adjudicator.md")
        path = self.root / "config.yaml"
        lines = [
            "runtime:", "  type: copilot_acp", f"  binary: {sys.executable}",
            "  model: chosen-model", "  timeout_seconds: 10",
            f"review_brief: {json.dumps(config['review_brief'])}", "deliberators:",
        ]
        for role in config["deliberators"]:
            lines += [f"  - id: {role['id']}", f"    prompt: {role['prompt']}"]
        lines += [
            "adjudicator:", f"  prompt: {config['adjudicator']['prompt']}",
            "logging:", f"  log_path: {self.root / 'log.jsonl'}",
            f"  archive_dir: {self.root / 'archive'}",
        ]
        path.write_text("\n".join(lines), encoding="utf-8")
        artifact = self.root / "artifact.md"
        artifact.write_text("A synthetic text for protocol checks, not quality evidence.")
        self.scenario = "council"
        with patch("asyncio.create_subprocess_exec", side_effect=self.fake_spawn):
            result = await namespace["council_review"](str(artifact), config=str(path))
        self.assertEqual("SHIP", result["verdict"])
        self.assertEqual(9, len(self.children))
        self.assertEqual(CouncilLog.hash_artifact(config["review_brief"]),
                         result["review_brief_sha256"])
        self.assertNotIn("HIDDEN_THOUGHT", (self.root / "log.jsonl").read_text())
        for transcript in (self.root / "archive").rglob("*.md"):
            self.assertNotIn("HIDDEN_THOUGHT", transcript.read_text(encoding="utf-8"))

    async def test_protocol_errors_fail_closed_without_raw_remote_details(self):
        for scenario in (
            "bad_protocol", "bad_version", "bad_json", "wrong_model", "allow_all",
            "tools", "rpc_error", "permission", "tool_event", "wrong_session",
            "non_text", "empty", "cancelled_stop", "mode_change", "model_change", "stderr",
        ):
            self.scenario = scenario
            with self.subTest(scenario=scenario), \
                 patch("asyncio.create_subprocess_exec", side_effect=self.fake_spawn):
                with self.assertRaises(RuntimeError) as raised:
                    await self.adapter().invoke("text", [])
                self.assertNotIn("SECRET", str(raised.exception))
                self.assertNotIn("HIDDEN_THOUGHT", str(raised.exception))

    async def test_startup_and_prompt_timeout_reap_child(self):
        for scenario, options in (
            ("startup_hang", {"startup_timeout_seconds": 0.1}),
            ("hang", {"timeout_seconds": 1}),
        ):
            self.scenario = scenario
            with self.subTest(scenario=scenario), \
                 patch("asyncio.create_subprocess_exec", side_effect=self.fake_spawn):
                with self.assertRaises(asyncio.TimeoutError):
                    await self.adapter(**options).invoke("text", [])
                if scenario == "hang":
                    self.assertTrue((self.root / "fake_acp_hang.prompted").exists())

    async def test_cancellation_reaps_owned_child(self):
        self.scenario = "hang"
        with patch("asyncio.create_subprocess_exec", side_effect=self.fake_spawn):
            task = asyncio.create_task(self.adapter().invoke("text", []))
            async def prompted():
                while not (self.root / "fake_acp_hang.prompted").exists():
                    await asyncio.sleep(0.01)
            await asyncio.wait_for(prompted(), 3)
            task.cancel()
            with self.assertRaises(asyncio.CancelledError):
                await task

    async def test_missing_auth_or_custom_provider_fails_without_launch(self):
        for environment in ({}, {"GH_TOKEN": "fake", "COPILOT_PROVIDER_BASE_URL": "not-used"}):
            with patch.dict(os.environ, environment, clear=True), \
                 patch("asyncio.create_subprocess_exec") as spawn:
                with self.assertRaises(RuntimeError):
                    await self.adapter().invoke("text", [])
                spawn.assert_not_called()

    async def test_launch_failure_and_bad_input_do_not_leak_prompt(self):
        with patch("asyncio.create_subprocess_exec", side_effect=OSError("SECRET")):
            with self.assertRaisesRegex(RuntimeError, "could not start"):
                await self.adapter().invoke("text", [])
        with patch("asyncio.create_subprocess_exec") as spawn:
            with self.assertRaises(UnicodeEncodeError):
                await self.adapter().invoke("\ud800", [])
            spawn.assert_not_called()

    async def test_factory_and_safety_configuration(self):
        adapter = build_adapter({"type": "copilot_acp", "model": "auto"})
        self.assertEqual("copilot_acp", adapter.adapter_name())
        for values in (
            {"model": ""}, {"model": "--provider"}, {"flags": ["--allow-all"]},
            {"invocation_pattern": "args"}, {"timeout_seconds": float("inf")},
            {"timeout_seconds": 0}, {"startup_timeout_seconds": 30},
        ):
            with self.subTest(values=values), self.assertRaises(ValueError):
                self.adapter(**values)
