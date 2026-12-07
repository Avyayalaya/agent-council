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
from agent_council.runtimes.copilot_acp import CopilotACPAdapter, _Connection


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
        self.assertIn("explicit-empty", receipt["tool_policy"])
        self.assertIn("opt-in", receipt["remote_policy"])

    async def test_old_overlapping_filter_version_is_refused_before_session_or_prompt(self):
        self.scenario = "old_version"
        with patch("asyncio.create_subprocess_exec", side_effect=self.fake_spawn):
            with self.assertRaisesRegex(RuntimeError, "1.0.119.*unsupported"):
                await self.adapter().preflight()

    async def test_timeout_identifies_safe_phase_and_elapsed_without_provider_text(self):
        for method, phase in (
            ("initialize", "initialize"),
            ("session/new", "session_new"),
            ("tools/list", "tools_list"),
            ("session/prompt", "prompt"),
        ):
            async def fail_at(connection, called, params, **kwargs):
                if called == method:
                    raise asyncio.TimeoutError
                return {
                    "protocolVersion": 1, "agentInfo": {"version": "1.0.119"},
                    "sessionId": "fake-session", "models": {"currentModelId": "chosen-model"},
                    "tools": [],
                }
            with self.subTest(method=method), \
                 patch("asyncio.create_subprocess_exec", side_effect=self.fake_spawn), \
                 patch.object(_Connection, "rpc", fail_at):
                with self.assertRaises(asyncio.TimeoutError) as raised:
                    await self.adapter().invoke("PRIVATE_TEXT", [])
                message = str(raised.exception)
                self.assertIn(f"phase={phase};", message)
                self.assertRegex(message, r"elapsed_seconds=[0-9]+\.[0-9]{3};")
                self.assertIn("startup_limit_seconds=4", message)
                self.assertIn("invoke_limit_seconds=4", message)
                self.assertNotIn("PRIVATE_TEXT", message)
                self.assertNotIn("SECRET", message)

    async def test_exact_native_notice_is_accepted_before_initialize_response(self):
        self.scenario = "notice_early"
        with patch("asyncio.create_subprocess_exec", side_effect=self.fake_spawn):
            receipt = await self.adapter().preflight()
        self.assertEqual(1, receipt["launcher_package_extraction_notices"])
        self.assertFalse(receipt["prompt_sent"])

    async def test_delayed_stderr_is_checked_after_protocol_response(self):
        original_close = _Connection.close

        async def close_after_delivery(connection):
            script = self.root / f"fake_acp_{self.scenario}.py"
            script.with_suffix(".release").touch()
            async def delivered():
                while not script.with_suffix(".notified").exists():
                    await asyncio.sleep(0.01)
            try:
                await asyncio.wait_for(delivered(), 3)
            finally:
                await original_close(connection)

        for scenario in ("notice_delayed", "stderr_delayed"):
            self.scenario = scenario
            with self.subTest(scenario=scenario), \
                 patch("asyncio.create_subprocess_exec", side_effect=self.fake_spawn), \
                 patch.object(_Connection, "close", close_after_delivery):
                if scenario == "notice_delayed":
                    receipt = await self.adapter().preflight()
                    self.assertEqual(1, receipt["launcher_package_extraction_notices"])
                else:
                    with self.assertRaises(RuntimeError) as raised:
                        await self.adapter().preflight()
                    self.assertNotIn("SECRET", str(raised.exception))

    async def test_stderr_rule_is_exact_bounded_and_fragmentation_independent(self):
        cases = [
            (b"Package extraction took 6368ms\n", False),
            (b"Package extraction took 0ms\r\n", False),
            (b"Package extraction took 1ms\n" * 2, True),
            (b"Package extraction took 01ms\n", True),
            (b"Package extraction took 1ms", True),
            (b" Package extraction took 1ms\n", True),
            (b"Package extraction took 1ms SECRET\n", True),
            (b"Package extraction took 1ms\nUnknown tool: view\n", True),
            (b"Permission denied SECRET\n", True),
            (b"Authentication failed SECRET\n", True),
            (b"Informational filter notice: view\n", True),
            (b"SECRET" * 2000 + b"\n", True),
            (b"\x1b[0mPackage extraction took 1ms\n", True),
        ]
        for payload, rejected in cases:
            for fragmented in (False, True):
                with self.subTest(payload=payload[:50], fragmented=fragmented):
                    connection = _Connection()
                    reader = asyncio.StreamReader()
                    connection.process = types.SimpleNamespace(stderr=reader)
                    drain = asyncio.create_task(connection._drain_stderr())
                    for piece in ([payload] if not fragmented else
                                  [payload[i:i + 3] for i in range(0, len(payload), 3)]):
                        reader.feed_data(piece)
                        await asyncio.sleep(0)
                    reader.feed_eof()
                    await drain
                    self.assertEqual(rejected, connection.stderr_seen)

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
        self.scenario = "named_tool_event"
        with patch("asyncio.create_subprocess_exec", side_effect=self.fake_spawn):
            failed = await namespace["council_review"](str(artifact), config=str(path))
        self.assertEqual("INCOMPLETE", failed["verdict"])
        for review in failed["deliberators"].values():
            self.assertIn("event=tool_call; tool=view; kind=read; status=in_progress",
                          review["error"])
            self.assertTrue(review["r1_schema_failed"])
        row = json.loads((self.root / "log.jsonl").read_text().splitlines()[-1])
        for review in row["deliberators"].values():
            self.assertEqual(0, review["reprompts"])
            self.assertIn("adapter raised: RuntimeError", review["schema_errors"])
        self.assertNotIn("SECRET", json.dumps(row))
        for transcript in (self.root / "archive" / failed["span_id"]).glob("*.md"):
            self.assertNotIn("SECRET", transcript.read_text(encoding="utf-8"))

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

    async def test_tool_activity_errors_include_only_bounded_protocol_labels(self):
        cases = (
            ("named_tool_event", "event=tool_call; tool=view; kind=read; status=in_progress"),
            ("tool_update_event", "event=tool_call_update; tool=powershell; kind=execute; status=completed"),
            ("unknown_tool_event", "event=tool_call; tool=unknown; kind=unknown; status=unknown"),
            ("thinking_tool_event", "event=tool_call; tool=unknown; kind=think; status=pending"),
            ("tool_event", "event=tool_call; tool=unknown; kind=unknown; status=unknown"),
        )
        for scenario, labels in cases:
            self.scenario = scenario
            with self.subTest(scenario=scenario), \
                 patch("asyncio.create_subprocess_exec", side_effect=self.fake_spawn):
                with self.assertRaises(RuntimeError) as raised:
                    await self.adapter().invoke("PRIVATE_PROMPT", [])
                self.assertEqual(
                    "copilot_acp reported tool activity; text-only review aborted "
                    f"[{labels}]", str(raised.exception),
                )
                self.assertNotIn("SECRET", str(raised.exception))
                self.assertNotIn("HIDDEN_THOUGHT", str(raised.exception))
                self.assertNotIn("PRIVATE_PROMPT", str(raised.exception))
        connection = _Connection()
        for malformed in (None, [], {"secret": "SECRET"}):
            with self.subTest(malformed=malformed), self.assertRaises(RuntimeError) as raised:
                connection._update({"update": {
                    "sessionUpdate": "tool_call_update",
                    "name": malformed, "kind": malformed, "status": malformed,
                }})
            self.assertIn("tool=unknown; kind=unknown; status=unknown", str(raised.exception))

    async def test_startup_and_prompt_timeout_reap_child(self):
        for scenario, options in (
            ("startup_hang", {"startup_timeout_seconds": 0.1}),
            ("hang", {"timeout_seconds": 5}),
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
            try:
                await asyncio.wait_for(prompted(), 3)
                task.cancel()
                with self.assertRaises(asyncio.CancelledError):
                    await task
            finally:
                if not task.done():
                    task.cancel()
                await asyncio.gather(task, return_exceptions=True)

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
