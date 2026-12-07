"""Read-only process receipts, not source attestation or credential diagnostics."""

from __future__ import annotations

from datetime import datetime, timezone
import hashlib
import marshal
import os
from pathlib import Path
import re
import subprocess
import sys
import types
import uuid

from agent_council.config import load_config, validate_config


def _hash_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _code_hash(module: types.ModuleType) -> str:
    """Fingerprint actual function code objects held by this interpreter."""
    digest = hashlib.sha256()
    for name, value in sorted(vars(module).items()):
        members = [(name, value)]
        if isinstance(value, type) and value.__module__ == module.__name__:
            members = [(f"{name}.{key}", member) for key, member in sorted(vars(value).items())]
        for key, member in members:
            if isinstance(member, (staticmethod, classmethod)):
                member = member.__func__
            if isinstance(member, types.FunctionType) and member.__module__ == module.__name__:
                digest.update(key.encode("utf-8"))
                # Reference-sharing flags depend on live reference counts.
                digest.update(marshal.dumps(member.__code__, 2))
    return digest.hexdigest()


def _safe_id(value) -> str | None:
    if (isinstance(value, str)
            and re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._:/-]{0,199}", value)
            and not re.search(r"(?:gh[pousr]_|github_pat_)", value)):
        return value
    return None


class ProcessProvenance:
    """Capture startup files separately from loaded-code fingerprints.

    Files can change underneath a running server. Neither a checkout revision
    nor a disk hash proves which top-level statements were executed.
    """

    def __init__(self, server_path: Path, server_module: types.ModuleType) -> None:
        self.identity = uuid.uuid4().hex
        self.started_at = datetime.now(timezone.utc).isoformat()
        self.server_path = server_path.resolve()
        self.modules = {
            name: module for name, module in list(sys.modules.items())
            if module is not None and (name == "agent_council" or name.startswith("agent_council."))
            and getattr(module, "__file__", None)
        }
        self.modules["mcp_server"] = server_module
        self.startup = self._observe()
        try:
            result = subprocess.run(
                ["git", "--no-optional-locks", "-C", str(self.server_path.parent.parent),
                 "rev-parse", "HEAD"],
                capture_output=True, timeout=2, check=False,
            )
            revision = result.stdout.decode("ascii", errors="replace").strip()
            self.checkout_revision = revision if re.fullmatch(r"[0-9a-f]{40,64}", revision) else None
        except (OSError, subprocess.TimeoutExpired):
            self.checkout_revision = None

    def _observe(self) -> dict:
        records = {}
        for name, module in sorted(self.modules.items()):
            path = self.server_path if name == "mcp_server" else Path(module.__file__).resolve()
            try:
                disk_hash = _hash_file(path)
            except OSError:
                disk_hash = None
            records[name] = {
                "path": str(path), "disk_sha256": disk_hash,
                "loaded_function_code_sha256": _code_hash(module),
            }
        return records

    def describe(self, config_path: Path) -> dict:
        # Capture the bytes parsed for this receipt; never return contents,
        # context_refs, flags, environment, accounts or arbitrary config values.
        config_path = config_path.resolve()
        config_bytes = config_path.read_bytes()
        config_hash = hashlib.sha256(config_bytes).hexdigest()
        cfg = load_config(config_path)
        if config_path.read_bytes() != config_bytes:
            raise RuntimeError("Configuration changed while computing provenance; retry")
        errors = validate_config(cfg)
        if errors:
            raise ValueError("Selected configuration is invalid; run validate-config locally")
        runtime = cfg.get("runtime") or {}
        roles = [*cfg["deliberators"], {"id": "adjudicator", **cfg["adjudicator"]}]
        prompts = []
        for index, role in enumerate(roles):
            path = Path(role["prompt"]).expanduser()
            if not path.is_absolute():
                path = config_path.parent / path
            prompts.append({
                "slot": index, "role": role.get("id") if role.get("id") in {
                    "skeptic", "voice_identity", "evidence", "strategy", "adjudicator"
                } else None,
                "sha256": _hash_file(path),
                "declared_model": _safe_id(role.get("model")),
            })
        current = self._observe()
        return {
            "schema_version": 1,
            "process": {
                "pid": os.getpid(), "instance_id": self.identity,
                "started_at": self.started_at, "interpreter": sys.executable,
                "python_version": sys.version.split()[0],
            },
            "checkout_revision_at_start": self.checkout_revision,
            "revision_scope": "checkout declaration only, not loaded-source attestation",
            "startup_modules": self.startup, "current_modules": current,
            "module_files_unchanged": all(
                current[k]["disk_sha256"] is not None
                and current[k]["disk_sha256"] == v["disk_sha256"]
                for k, v in self.startup.items()
            ),
            "loaded_function_code_unchanged": all(
                current[k]["loaded_function_code_sha256"] == v["loaded_function_code_sha256"]
                for k, v in self.startup.items()
            ),
            "selected_configuration": {
                "path_identity_sha256": hashlib.sha256(str(config_path).encode("utf-8")).hexdigest(),
                "sha256": config_hash, "adapter": runtime.get("type") if runtime.get("type") in {
                    "claude_cli", "copilot_acp", "mock_cli", "ollama", "lmstudio", "gh_models"
                } else None,
                "declared_model": _safe_id(runtime.get("model")), "prompts": prompts,
            },
            "limits": [
                "This receipt is emitted by this process, not a separate import probe.",
                "Disk hashes and checkout revision are not proof that source equals loaded bytecode.",
                "Loaded fingerprints cover function code, not all mutable globals or provider behavior.",
                "Config/prompt hashes describe the selected files now, not a completed review.",
                "No credentials, corpus content, raw flags, environment or full configuration returned.",
            ],
        }
