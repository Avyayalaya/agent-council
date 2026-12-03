"""Deliberately small ACP subprocess for transport tests; never calls a provider."""

import json
import os
from pathlib import Path
import sys
import time

sys.stdin.reconfigure(encoding="utf-8")
sys.stdout.reconfigure(encoding="utf-8")


args = sys.argv[1:]
model = args[args.index("--model") + 1]
home = Path(os.environ["COPILOT_HOME"])
cfg = json.loads((home / "settings.json").read_text())
assert cfg["disableAllHooks"] and not cfg["memory"]
assert "--available-tools=" in args
assert not any(arg.startswith("--excluded-tools") for arg in args)
assert "--no-custom-instructions" in args and "--sync-session=off" in args
assert "--no-remote" not in args and "--disallow-temp-dir" in args
assert "--stdio" in args and "--disable-client-telemetry" in args
assert "--no-bash-env" in args and "--no-eager-powershell-resolution" in args
assert Path(os.environ["TEMP"]).parent == home.parent
assert os.environ["TEMP"] == os.environ["TMP"]
assert "OTEL_EXPORTER_OTLP_ENDPOINT" not in os.environ
assert "COPILOT_CUSTOM_INSTRUCTIONS_DIRS" not in os.environ
assert Path(os.environ["HOME"]) == home.parent
scenario = Path(__file__).stem.removeprefix("fake_acp_")
session = "fake-session"


def send(payload):
    print(json.dumps({"jsonrpc": "2.0", **payload}), flush=True)


def update(session_update, **fields):
    send({"method": "session/update", "params": {
        "sessionId": "wrong" if scenario == "wrong_session" else session,
        "update": {"sessionUpdate": session_update, **fields},
    }})


for line in sys.stdin:
    request = json.loads(line)
    method = request["method"]
    result = {}
    if method == "initialize":
        if scenario == "notice_early":
            print("Package extraction took 6368ms", file=sys.stderr, flush=True)
        if scenario == "startup_hang":
            time.sleep(20)
        if scenario == "bad_json":
            print("not json SECRET", flush=True)
            continue
        result = {
            "protocolVersion": 2 if scenario == "bad_protocol" else 1,
            "agentInfo": {"version": (
                "future" if scenario == "bad_version" else
                "1.0.74-0" if scenario == "old_version" else "1.0.119"
            )},
        }
    elif method == "session/new":
        result = {
            "sessionId": session,
            "models": {"currentModelId": "different" if scenario == "wrong_model" else model},
            "configOptions": [{"id": "allow_all", "currentValue": "on" if scenario == "allow_all" else "off"}],
        }
    elif method == "tools/list":
        if scenario in {"notice_delayed", "stderr_delayed"}:
            send({"id": request["id"], "result": {"tools": []}})
            release = Path(__file__).with_suffix(".release")
            while not release.exists():
                time.sleep(0.01)
            print("Package extraction took 7036ms" if scenario == "notice_delayed"
                  else "Authentication failed SECRET", file=sys.stderr, flush=True)
            Path(__file__).with_suffix(".notified").touch()
            continue
        if scenario == "inventory_missing":
            send({"id": request["id"], "error": {"code": -32601, "message": "not found"}})
            continue
        result = {"tools": [{"name": "shell"}] if scenario == "tools" else []}
    elif method == "session/prompt":
        Path(__file__).with_suffix(".prompted").touch()
        prompt = request["params"]["prompt"][0]["text"]
        if scenario == "council":
            prompt = "```json\n" + json.dumps({
                "score": 4, "would_block": False, "irreducible": False,
                "findings": [], "strengths": [], "optional_suggestions": [],
                "concessions": [], "escalations": [],
                "verdict": "SHIP", "reasoning": "Scripted protocol check only.",
            }) + "\n```"
        if scenario == "hang":
            time.sleep(20)
        if scenario == "rpc_error":
            send({"id": request["id"], "error": {"code": 42, "message": "SECRET"}})
            continue
        if scenario == "permission":
            send({"id": 999, "method": "session/request_permission", "params": {"secret": "SECRET"}})
            continue
        if scenario == "tool_event":
            update("tool_call", title="SECRET")
        elif scenario == "named_tool_event":
            update("tool_call", name="view", kind="read", status="in_progress",
                   title="SECRET", rawInput={"path": "SECRET"}, rawOutput="SECRET")
        elif scenario == "tool_update_event":
            update("tool_call_update", name="powershell", kind="execute", status="completed",
                   title="SECRET", content=[{"text": "HIDDEN_THOUGHT"}])
        elif scenario == "unknown_tool_event":
            update("tool_call", name="SECRET", kind="SECRET", status="SECRET",
                   title="view", rawInput={"name": "view"})
        elif scenario == "thinking_tool_event":
            update("tool_call", name="SECRET", kind="think", status="pending",
                   rawInput="HIDDEN_THOUGHT")
        elif scenario == "mode_change":
            update("current_mode_update", currentModeId="https://example.test#autopilot")
        elif scenario == "model_change":
            update("config_option_update", configOptions=[{"id": "model", "currentValue": "different"}])
        elif scenario == "non_text":
            update("agent_message_chunk", content={"type": "image", "data": "SECRET"})
        elif scenario == "stderr":
            print("SECRET", file=sys.stderr, flush=True)
            time.sleep(0.05)
        # This marker must never be in the adapter's returned text/error.
        update("agent_thought_chunk", content={"type": "text", "text": "HIDDEN_THOUGHT"})
        if scenario != "empty":
            update("agent_message_chunk", content={"type": "text", "text": prompt})
        result = {"stopReason": "cancelled" if scenario == "cancelled_stop" else "end_turn"}
    send({"id": request["id"], "result": result})
