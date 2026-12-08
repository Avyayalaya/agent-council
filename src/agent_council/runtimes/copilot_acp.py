"""Text-only Copilot ACP v1 transport; no SDK, shell or prompt argv.

Version-qualified for Copilot CLI 1.0.119. Authentication must already be supplied
through a supported token environment variable. Native saved-account settings
are deliberately not imported into the isolated, disposable CLI home.
"""

from __future__ import annotations

import asyncio
import json
import math
import os
from pathlib import Path
import re
import shutil
import tempfile
from typing import Iterable

from agent_council.runtimes.base import RuntimeAdapter


_QUALIFIED_VERSION = "1.0.119"
_TOKENS = ("COPILOT_GITHUB_TOKEN", "GH_TOKEN", "GITHUB_TOKEN")
_SAFE_ID = re.compile(r"[A-Za-z0-9][A-Za-z0-9._:/-]{0,199}\Z")
_MAX_MESSAGE = 16 * 1024 * 1024
_EXTRACTION_NOTICE = re.compile(rb"Package extraction took (?:0|[1-9][0-9]{0,8})ms\r?\n\Z")
_KNOWN_TOOL_NAMES = frozenset({
    "view", "bash", "ask_user", "create", "edit", "glob", "grep", "list_agents",
    "list_powershell", "powershell", "read_agent", "read_powershell",
    "session_store_sql", "skill", "sql", "stop_powershell", "task", "web_fetch",
    "write_agent",
})
_TOOL_KINDS = frozenset({
    "read", "edit", "delete", "move", "search", "execute", "think", "fetch",
    "switch_mode", "other",
})
_TOOL_STATUSES = frozenset({"pending", "in_progress", "completed", "failed"})


def _tool_label(value: object, allowed: frozenset[str]) -> str:
    return value if isinstance(value, str) and value in allowed else "unknown"


def _positive_timeout(value: object, name: str) -> float:
    if isinstance(value, bool):
        raise ValueError(f"{name} must be finite and positive")
    try:
        result = float(value)
    except (TypeError, ValueError) as error:
        raise ValueError(f"{name} must be finite and positive") from error
    if not math.isfinite(result) or result <= 0:
        raise ValueError(f"{name} must be finite and positive")
    return result


class CopilotACPAdapter(RuntimeAdapter):
    """One fresh, tool-filtered child/session per invocation.

    Arbitrary CLI flags, inherited provider overrides and native saved-account
    fallback are unsupported. No permission request is ever approved. These
    controls are not an OS sandbox or a claim about provider-side retention.
    """

    def __init__(self, config: dict) -> None:
        super().__init__(config)
        self.timeout_seconds = _positive_timeout(
            config.get("timeout_seconds", 180), "runtime.timeout_seconds"
        )
        self.startup_timeout = _positive_timeout(
            config.get("startup_timeout_seconds", 20), "runtime.startup_timeout_seconds"
        )
        if self.startup_timeout > 20:
            raise ValueError("copilot_acp startup_timeout_seconds must be at most 20")
        if self.flags or self.invocation_pattern != "stdin":
            raise ValueError("copilot_acp uses fixed safety flags and stdin; custom flags are unsupported")
        self._model(None)

    def adapter_name(self) -> str:
        return "copilot_acp"

    def _model(self, override: str | None) -> str:
        value = self.default_model if override is None else override
        if not isinstance(value, str) or not _SAFE_ID.fullmatch(value):
            raise ValueError("copilot_acp requires an explicit model ID or 'auto'")
        return value

    def health_check(self) -> bool:
        """No inference: validate isolation, CLI version and ACP session creation.

        Does not prove entitlement or that a subsequent model request succeeds.
        Call preflight() from async hosts; the sync interface cannot nest loops.
        """
        try:
            asyncio.get_running_loop()
        except RuntimeError:
            return bool(asyncio.run(self.preflight())["session_created"])
        raise RuntimeError("Use await adapter.preflight() inside an async host")

    async def preflight(self) -> dict:
        return await self._execute(None, self._model(None))

    async def invoke(
        self, prompt: str, context: Iterable[str], model: str | None = None,
    ) -> str:
        selected = self._model(model)
        text = self.build_full_prompt(prompt, context)
        text.encode("utf-8")  # Fail before launching a child, not mid-stream.
        return await self._execute(text, selected)

    async def _execute(self, text: str | None, model: str):
        if any(k.startswith("COPILOT_PROVIDER_") or k == "COPILOT_PROVIDERS_CONFIG"
               for k in os.environ):
            raise RuntimeError("copilot_acp refuses inherited custom-provider settings; no provider switch attempted")
        if not any(os.environ.get(k) for k in _TOKENS):
            raise RuntimeError(
                "copilot_acp isolation requires an already inherited COPILOT_GITHUB_TOKEN, "
                "GH_TOKEN or GITHUB_TOKEN; native saved-account fallback is unsupported"
            )
        binary = shutil.which(self.binary or "copilot")
        if not binary:
            raise RuntimeError("copilot_acp executable not found")
        with tempfile.TemporaryDirectory(prefix="council-acp-") as directory:
            root = Path(directory)
            home = root / "state"
            workspace = root / "workspace"
            scratch = root / "scratch"
            home.mkdir()
            workspace.mkdir()
            scratch.mkdir()
            (home / "settings.json").write_text(json.dumps({
                "disableAllHooks": True, "memory": False,
                "ide": {"autoConnect": False},
                "customAgents": {"defaultLocalOnly": True},
            }), encoding="utf-8")
            inherited = {
                "PATH", "PATHEXT", "SYSTEMROOT", "WINDIR", "COMSPEC",
                "LANG", "LC_ALL",
                "COPILOT_GITHUB_TOKEN", "GH_TOKEN", "GITHUB_TOKEN",
                "GH_HOST", "COPILOT_GH_HOST", "HTTP_PROXY", "HTTPS_PROXY",
                "ALL_PROXY", "NO_PROXY", "SSL_CERT_FILE", "SSL_CERT_DIR",
                "NODE_EXTRA_CA_CERTS",
            }
            env = {k: v for k, v in os.environ.items() if k.upper() in inherited}
            env.update(
                COPILOT_HOME=str(home), COPILOT_AUTO_UPDATE="false",
                COPILOT_ALLOW_ALL="false", COPILOT_OTEL_ENABLED="false",
                GH_PROMPT_DISABLED="1", HOME=str(root), USERPROFILE=str(root),
                APPDATA=str(home), LOCALAPPDATA=str(home), XDG_CONFIG_HOME=str(home),
                TEMP=str(scratch), TMP=str(scratch),
            )
            # Explicit-empty means no tools since 1.0.115; older versions are refused.
            # Remote control is documented opt-in; no native preferences are imported.
            args = [
                binary, "--acp", "--stdio", "--model", model,
                "--available-tools=", "--disallow-temp-dir",
                "--no-custom-instructions", "--disable-builtin-mcps",
                "--no-auto-update", "--sync-session=off",
                "--disable-client-telemetry", "--no-bash-env",
                "--no-eager-powershell-resolution",
                "--no-ask-user", "--no-color", "--log-level", "none",
            ]
            connection = _Connection()
            started = asyncio.get_running_loop().time()
            try:
                await asyncio.wait_for(
                    connection.start(args, workspace, env, model),
                    timeout=min(self.startup_timeout, self.timeout_seconds) if text is not None
                    else self.startup_timeout,
                )
                if text is None:
                    result = connection.receipt()
                else:
                    remaining = self.timeout_seconds - (asyncio.get_running_loop().time() - started)
                    if remaining <= 0:
                        raise asyncio.TimeoutError
                    result = await asyncio.wait_for(connection.prompt(text), remaining)
            except asyncio.TimeoutError:
                elapsed = asyncio.get_running_loop().time() - started
                raise asyncio.TimeoutError(
                    "copilot_acp deadline exceeded "
                    f"[phase={connection.phase}; elapsed_seconds={elapsed:.3f}; "
                    f"startup_limit_seconds={self.startup_timeout:g}; "
                    f"invoke_limit_seconds={self.timeout_seconds:g}]"
                ) from None
            finally:
                await connection.close()
            if connection.stderr_seen:
                raise RuntimeError("copilot_acp emitted diagnostics; response withheld for inspection")
            return connection.receipt() if text is None else result


class _Connection:
    def __init__(self) -> None:
        self.process = None
        self.stderr_task = None
        self.identifier = 0
        self.session_id = None
        self.version = None
        self.current_model = None
        self.requested_model = None
        self.messages: list[str] = []
        self.output_bytes = 0
        self.stderr_seen = False
        self.extraction_notices = 0
        self.phase = "process_start"

    async def _drain_stderr(self) -> None:
        # Never retain raw diagnostics: they can contain credentials or thoughts.
        pending = b""
        while chunk := await self.process.stderr.read(8192):
            pending += chunk
            while b"\n" in pending:
                line, pending = pending.split(b"\n", 1)
                self._stderr_line(line + b"\n")
            if len(pending) > 80:
                self.stderr_seen = True
                pending = b""
        if pending:
            self.stderr_seen = True

    def _stderr_line(self, line: bytes) -> None:
        # The pinned native launcher reports package extraction outside ACP.
        if self.extraction_notices == 0 and _EXTRACTION_NOTICE.fullmatch(line):
            self.extraction_notices = 1
        else:
            self.stderr_seen = True

    async def start(self, args: list[str], cwd: Path, env: dict, model: str) -> None:
        self.requested_model = model
        try:
            self.process = await asyncio.create_subprocess_exec(
                *args, cwd=cwd, env=env, stdin=asyncio.subprocess.PIPE,
                stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.PIPE,
                limit=_MAX_MESSAGE,
            )
        except OSError as error:
            raise RuntimeError("copilot_acp could not start the configured executable") from error
        self.stderr_task = asyncio.create_task(self._drain_stderr())
        self.phase = "initialize"
        init = await self.rpc("initialize", {
            "protocolVersion": 1,
            "clientCapabilities": {
                "fs": {"readTextFile": False, "writeTextFile": False},
                "terminal": False, "auth": {"terminal": False},
            },
            "clientInfo": {"name": "agent-council", "version": "0.1.1"},
        })
        info = init.get("agentInfo") or {}
        self.version = info.get("version")
        if init.get("protocolVersion") != 1 or self.version != _QUALIFIED_VERSION:
            raise RuntimeError("copilot_acp requires ACP v1 and qualified CLI 1.0.119; older/unqualified versions are unsupported")
        self.phase = "session_new"
        session = await self.rpc("session/new", {"cwd": str(cwd), "mcpServers": []})
        self.session_id = session.get("sessionId")
        if not isinstance(self.session_id, str) or not self.session_id:
            raise RuntimeError("copilot_acp received no session identity")
        self.current_model = (session.get("models") or {}).get("currentModelId")
        if self.current_model != model:
            raise RuntimeError("copilot_acp session did not honour the selected model; no fallback attempted")
        self._check_options(session.get("configOptions", []))
        # Standard ACP has no tools/list. Do not send a slash command that could
        # fall through to inference on another version.
        self.phase = "tools_list"
        response = await self.rpc("tools/list", {"sessionId": self.session_id}, allow_missing=True)
        if response is not None and response.get("tools") != []:
            raise RuntimeError("copilot_acp tool inventory was nonempty or unrecognised")
        self.inventory_observed = response is not None
        if self.stderr_seen:
            raise RuntimeError("copilot_acp emitted startup diagnostics; safety configuration needs inspection")
        self.phase = "ready"

    def _check_options(self, options: list) -> None:
        for option in options:
            if option.get("id") == "allow_all" and option.get("currentValue") != "off":
                raise RuntimeError("copilot_acp refuses allow-all mode")
            if option.get("id") == "mode" and str(option.get("currentValue", "")).endswith("#autopilot"):
                raise RuntimeError("copilot_acp refuses autopilot mode")
            if (option.get("id") == "model" and self.requested_model != "auto"
                    and option.get("currentValue") != self.requested_model):
                raise RuntimeError("copilot_acp model changed; no fallback attempted")

    def receipt(self) -> dict:
        return {
            "transport": "ACP v1 NDJSON stdin/stdout", "cli_version": self.version,
            "session_created": True, "current_model": self.current_model,
            "prompt_sent": False, "tool_policy": "explicit-empty available-tools; no client capabilities",
            "remote_policy": "documented opt-in default; isolated preferences; history sync disabled",
            "tool_inventory_observed": self.inventory_observed,
            "tool_inventory_limit": None if self.inventory_observed else "ACP tools/list not supported",
            "auth_route": "inherited token; no saved-account import",
            "launcher_package_extraction_notices": self.extraction_notices,
        }

    async def rpc(self, method: str, params: dict, *, allow_missing: bool = False):
        self.identifier += 1
        identifier = self.identifier
        wire = json.dumps({
            "jsonrpc": "2.0", "id": identifier, "method": method, "params": params,
        }, ensure_ascii=False).encode("utf-8") + b"\n"
        self.process.stdin.write(wire)
        await self.process.stdin.drain()
        while True:
            try:
                line = await self.process.stdout.readline()
                if not line:
                    raise RuntimeError("copilot_acp closed its protocol stream before responding")
                message = json.loads(line)
            except (ValueError, UnicodeError) as error:
                raise RuntimeError("copilot_acp received malformed or oversized protocol output") from error
            if not isinstance(message, dict) or message.get("jsonrpc") != "2.0":
                raise RuntimeError("copilot_acp received an invalid protocol envelope")
            if "method" in message:
                if "id" in message:
                    # Do not echo raw request params or approve permission.
                    raise RuntimeError("copilot_acp refused a server/client-capability request")
                if message["method"] == "session/update":
                    self._update(message.get("params", {}))
                continue
            if message.get("id") != identifier:
                raise RuntimeError("copilot_acp received an unexpected response identity")
            if "error" in message:
                error = message["error"]
                if allow_missing and isinstance(error, dict) and error.get("code") == -32601:
                    return None
                # Raw RPC errors can echo input, credentials or thought content.
                raise RuntimeError("copilot_acp request failed; remote error text withheld")
            result = message.get("result")
            if not isinstance(result, dict):
                raise RuntimeError("copilot_acp received an invalid response result")
            return result

    def _update(self, params: dict) -> None:
        if self.session_id is not None and params.get("sessionId") != self.session_id:
            raise RuntimeError("copilot_acp received an update for a different session")
        update = params.get("update") or {}
        kind = update.get("sessionUpdate")
        if kind in {"tool_call", "tool_call_update"}:
            # Only bounded protocol labels survive; titles/inputs/results may be private.
            name = _tool_label(update.get("name"), _KNOWN_TOOL_NAMES)
            tool_kind = _tool_label(update.get("kind"), _TOOL_KINDS)
            status = _tool_label(update.get("status"), _TOOL_STATUSES)
            raise RuntimeError(
                "copilot_acp reported tool activity; text-only review aborted "
                f"[event={kind}; tool={name}; kind={tool_kind}; status={status}]"
            )
        if kind == "agent_message_chunk":
            content = update.get("content") or {}
            text = content.get("text")
            if content.get("type") != "text" or not isinstance(text, str):
                raise RuntimeError("copilot_acp received non-text assistant output")
            self.output_bytes += len(text.encode("utf-8"))
            if self.output_bytes > _MAX_MESSAGE:
                raise RuntimeError("copilot_acp response exceeds bounded output size")
            self.messages.append(text)
        elif kind == "config_option_update":
            self._check_options(update.get("configOptions", []))
        elif kind == "current_mode_update":
            if str(update.get("currentModeId", "")).endswith("#autopilot"):
                raise RuntimeError("copilot_acp refuses autopilot mode")
        # In particular, agent_thought_chunk is neither collected nor persisted.

    async def prompt(self, text: str) -> str:
        self.phase = "prompt"
        self.messages = []
        self.output_bytes = 0
        result = await self.rpc("session/prompt", {
            "sessionId": self.session_id, "prompt": [{"type": "text", "text": text}],
        })
        if result.get("stopReason") != "end_turn":
            raise RuntimeError("copilot_acp prompt did not finish normally")
        if self.stderr_seen:
            raise RuntimeError("copilot_acp emitted diagnostics; response withheld for inspection")
        output = "".join(self.messages)
        if not output.strip():
            raise RuntimeError("copilot_acp returned no assistant text")
        return output

    async def close(self) -> None:
        if self.process is None:
            return
        if self.process.stdin is not None:
            self.process.stdin.close()
        if self.process.returncode is None:
            try:
                self.process.kill()
            except ProcessLookupError:
                pass
        try:
            await asyncio.wait_for(self.process.wait(), 5)
            if self.stderr_task is not None:
                await asyncio.wait_for(self.stderr_task, 1)
        except (asyncio.TimeoutError, OSError) as error:
            if self.stderr_task is not None:
                self.stderr_task.cancel()
            raise RuntimeError("copilot_acp child cleanup failed [phase=cleanup]; inspect the owned child process") from error
