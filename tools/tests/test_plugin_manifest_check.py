"""Tests for tools/plugin_manifest_check.py and the four plugin manifests it holds."""
from __future__ import annotations

import importlib.util
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
_spec = importlib.util.spec_from_file_location("plugin_manifest_check", ROOT / "tools" / "plugin_manifest_check.py")
assert _spec and _spec.loader
pmc = importlib.util.module_from_spec(_spec)
sys.modules["plugin_manifest_check"] = pmc
_spec.loader.exec_module(pmc)

SKILL = ".claude/skills/sdlc-studio"


def _load(rel: str):
    return json.loads((ROOT / rel).read_text(encoding="utf-8"))


def _package() -> dict:
    return _load("package.json")


class ClaudeManifestTests(unittest.TestCase):
    def test_manifests_match_the_skill_version_and_name(self):
        pkg = _package()
        plugin = _load(".claude-plugin/plugin.json")
        market = _load(".claude-plugin/marketplace.json")
        self.assertEqual(plugin["name"], pkg["name"])
        self.assertEqual(plugin["version"], pkg["version"])
        self.assertEqual(len(market["plugins"]), 1)
        entry = market["plugins"][0]
        self.assertEqual(entry["name"], pkg["name"])
        self.assertEqual(entry["version"], pkg["version"])
        self.assertEqual(entry["source"], "./")

    def test_the_declared_skills_path_holds_skill_md(self):
        plugin = _load(".claude-plugin/plugin.json")
        self.assertEqual(plugin["skills"], ["./" + SKILL])
        self.assertTrue((ROOT / SKILL / "SKILL.md").is_file())
        entry = _load(".claude-plugin/marketplace.json")["plugins"][0]
        self.assertEqual(entry["skills"], ["./" + SKILL])


class AgentPluginsTests(unittest.TestCase):
    def test_root_plugin_json_matches_the_skill(self):
        pkg = _package()
        agent = _load("plugin.json")
        self.assertEqual(agent["name"], pkg["name"])
        self.assertEqual(agent["version"], pkg["version"])
        self.assertEqual(agent["version"], _load(".claude-plugin/plugin.json")["version"])
        self.assertEqual(agent["extensions"][pmc.AGENT_NAMESPACE]["skills"], SKILL)
        self.assertTrue((ROOT / SKILL / "SKILL.md").is_file())

    def test_no_manifest_names_a_model(self):
        for rel in pmc.MANIFESTS:
            self.assertEqual(pmc.model_mentions(_load(rel)), [], rel)
        # positive control: the scan does see a model, a tier and an effort
        self.assertTrue(pmc.model_mentions({"model": "x"}))
        self.assertTrue(pmc.model_mentions({"a": {"effort": "high"}}))
        self.assertTrue(pmc.model_mentions({"a": ["claude-opus-4"]}))
        self.assertTrue(pmc.model_mentions({"a": "grok-4.7"}))


class GeminiExtensionTests(unittest.TestCase):
    def test_extension_manifest_matches_the_skill_and_names_no_model(self):
        pkg = _package()
        gem = _load("gemini-extension.json")
        self.assertEqual(gem["name"], pkg["name"])
        self.assertEqual(gem["version"], pkg["version"])
        self.assertEqual(gem["skills"], SKILL)
        self.assertEqual(pmc.model_mentions(gem), [])


class DriftTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.copy = Path(self._tmp.name) / "repo"
        self.copy.mkdir()
        for rel in (*pmc.MANIFESTS, "package.json", "install.sh"):
            dest = self.copy / rel
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(ROOT / rel, dest)
        skill = self.copy / SKILL
        skill.mkdir(parents=True)
        (skill / "SKILL.md").write_text("---\nname: sdlc-studio\n---\n", encoding="utf-8")

    def _run(self):
        return subprocess.run(
            [sys.executable, str(ROOT / "tools" / "plugin_manifest_check.py"), "--root", str(self.copy)],
            capture_output=True, text=True)

    def test_a_drifted_manifest_is_refused_and_a_clean_copy_passes(self):
        clean = self._run()
        self.assertEqual(clean.returncode, 0, clean.stderr)
        path = self.copy / "gemini-extension.json"
        data = json.loads(path.read_text())
        data["version"] = "0.0.1"
        path.write_text(json.dumps(data))
        drifted = self._run()
        self.assertEqual(drifted.returncode, 1)
        self.assertIn("gemini-extension.json", drifted.stderr)
        self.assertIn("'0.0.1'", drifted.stderr)
        self.assertIn(repr(_package()["version"]), drifted.stderr)

    def test_a_name_or_folder_that_install_sh_does_not_use_is_refused(self):
        sh = self.copy / "install.sh"
        sh.write_text(sh.read_text().replace('SKILL_NAME="sdlc-studio"', 'SKILL_NAME="renamed"'))
        renamed = self._run()
        self.assertEqual(renamed.returncode, 1)
        self.assertIn("'renamed'", renamed.stderr)
        self.assertIn("plugin.json", renamed.stderr)
        sh.write_text(sh.read_text().replace('SKILL_NAME="renamed"', 'SKILL_NAME="sdlc-studio"'))
        self.assertEqual(self._run().returncode, 0)
        path = self.copy / "plugin.json"
        data = json.loads(path.read_text())
        data["extensions"][pmc.AGENT_NAMESPACE]["skills"] = "skills/other"
        path.write_text(json.dumps(data))
        folder = self._run()
        self.assertEqual(folder.returncode, 1)
        self.assertIn("skills/other", folder.stderr)
        self.assertIn(SKILL, folder.stderr)


if __name__ == "__main__":
    unittest.main()
