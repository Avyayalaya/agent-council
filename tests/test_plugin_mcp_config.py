"""Offline packaging contracts, included in unittest discovery."""

import json
from pathlib import Path
import re
import unittest


ROOT = Path(__file__).resolve().parents[1]


class PluginPackagingTests(unittest.TestCase):
    def test_bundled_mcp_paths_resolve_inside_installed_plugin(self):
        config = json.loads((ROOT / ".mcp.json").read_text(encoding="utf-8"))
        server = config["mcpServers"]["agent-council"]
        self.assertEqual(
            server["args"],
            ["${CLAUDE_PLUGIN_ROOT}/mcp/agent_council_mcp_server.py"],
        )
        for value in (server["args"][0], server["env"]["COUNCIL_CONFIG"]):
            path = Path(value.replace("${CLAUDE_PLUGIN_ROOT}", str(ROOT)))
            self.assertTrue(path.is_file(), path)
            self.assertTrue(path.is_relative_to(ROOT), path)

    def test_marketplace_uses_plugin_manifest_for_components(self):
        marketplace = json.loads(
            (ROOT / ".claude-plugin" / "marketplace.json").read_text(encoding="utf-8")
        )
        entry = marketplace["plugins"][0]
        self.assertEqual(entry["source"], "./")
        # APM's named skill objects are not Claude marketplace component paths.
        self.assertNotIn("skills", entry)
        manifest = json.loads(
            (ROOT / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8")
        )
        for field in ("skills", "commands", "mcpServers"):
            self.assertTrue((ROOT / manifest[field]).exists())
        self.assertEqual(len(list((ROOT / manifest["skills"]).glob("*/SKILL.md"))), 5)
        coordinate = f'{entry["name"]}@{marketplace["name"]}'
        for name in ("README.md", "index.md"):
            self.assertIn(
                f"claude plugin install {coordinate}",
                (ROOT / name).read_text(encoding="utf-8"),
            )

    def test_plugin_release_metadata_agrees(self):
        root = json.loads((ROOT / "plugin.json").read_text(encoding="utf-8"))
        claude = json.loads(
            (ROOT / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8")
        )
        self.assertEqual(root, claude)
        marketplace = json.loads(
            (ROOT / ".claude-plugin" / "marketplace.json").read_text(encoding="utf-8")
        )
        self.assertEqual(root["version"], marketplace["plugins"][0]["version"])
        apm_versions = re.findall(
            r"^\s*version: (\S+)$",
            (ROOT / "apm.yml").read_text(encoding="utf-8"),
            re.MULTILINE,
        )
        self.assertEqual(apm_versions, [root["version"], root["version"]])
        self.assertIn(
            f'## [{root["version"]}]',
            (ROOT / "CHANGELOG.md").read_text(encoding="utf-8"),
        )
