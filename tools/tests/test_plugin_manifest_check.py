"""Tests for tools/plugin_manifest_check.py and the four plugin manifests it holds."""
from __future__ import annotations

import importlib.util
import json
import os
import re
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
        self.assertEqual(entry["source"], "./.claude/skills/sdlc-studio")
        self.assertIs(entry["strict"], False)
        self.assertEqual(entry["skills"], ["./"])

    def test_the_declared_skills_path_holds_skill_md(self):
        entry = _load(".claude-plugin/marketplace.json")["plugins"][0]
        root = ROOT / entry["source"]
        self.assertEqual(root, ROOT / SKILL)
        self.assertFalse(root.is_symlink())
        self.assertTrue((root / "SKILL.md").is_file())
        self.assertFalse((ROOT / "plugin").exists())
        self.assertNotIn("skills", _load(".claude-plugin/plugin.json"))


class AgentPluginsTests(unittest.TestCase):
    def test_root_plugin_json_matches_the_skill(self):
        pkg = _package()
        agent = _load("plugin.json")
        self.assertEqual(agent["name"], pkg["name"])
        self.assertEqual(agent["version"], pkg["version"])
        self.assertEqual(agent["version"], _load(".claude-plugin/plugin.json")["version"])
        self.assertNotIn("extensions", agent)
        link = ROOT / "skills" / "sdlc-studio"
        self.assertTrue(link.is_symlink())
        self.assertEqual(link.resolve(), (ROOT / SKILL).resolve())
        self.assertTrue((link / "SKILL.md").is_file())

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
        self.assertNotIn("skills", gem)
        self.assertTrue((ROOT / "skills" / "sdlc-studio" / "SKILL.md").is_file())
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
        (self.copy / "skills").mkdir(parents=True)
        (self.copy / "skills" / "sdlc-studio").symlink_to("../.claude/skills/sdlc-studio")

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

    def _refused(self, rel: str, edit, *needles: str):
        path = self.copy / rel
        original = path.read_text()
        data = json.loads(original)
        edit(data)
        path.write_text(json.dumps(data))
        result = self._run()
        path.write_text(original)
        self.assertEqual(result.returncode, 1, rel)
        for needle in (rel, *needles):
            self.assertIn(needle, result.stderr)
        self.assertEqual(self._run().returncode, 0)

    def test_each_claude_branch_refuses_its_own_drift(self):
        self._refused(".claude-plugin/plugin.json", lambda d: d.update(name="other"), "name 'other'")
        self._refused(".claude-plugin/plugin.json", lambda d: d.update(version="0.0.1"), "version '0.0.1'")
        market = ".claude-plugin/marketplace.json"
        self._refused(market, lambda d: d["plugins"][0].update(name="other"), "name 'other'")
        self._refused(market, lambda d: d["plugins"][0].update(version="0.0.1"), "version '0.0.1'")
        self._refused(market, lambda d: d["plugins"].append(dict(d["plugins"][0])), "exactly one plugin")
        self._refused(market, lambda d: d["plugins"][0].update(source="./"), "source './'",
                      "'./.claude/skills/sdlc-studio'")
        self._refused(market, lambda d: d["plugins"][0].update(strict=True), "strict True")
        self._refused(market, lambda d: d["plugins"][0].pop("skills"), "skills ['./']")

    def test_each_other_manifest_refuses_its_own_name_and_version(self):
        for rel in ("plugin.json", "gemini-extension.json"):
            self._refused(rel, lambda d: d.update(name="other"), "name 'other'")
            self._refused(rel, lambda d: d.update(version="0.0.1"), "version '0.0.1'")

    def test_a_skill_folder_without_skill_md_is_refused(self):
        (self.copy / SKILL / "SKILL.md").unlink()
        result = self._run()
        self.assertEqual(result.returncode, 1)
        self.assertIn(f"{SKILL}/SKILL.md: missing, install.sh copies {SKILL}", result.stderr)

    def test_a_symlink_or_a_missing_folder_on_the_plugin_root_path_is_refused(self):
        claude = self.copy / ".claude"
        moved = self.copy / "elsewhere"
        claude.rename(moved)
        claude.symlink_to("elsewhere")
        first = self._run()
        self.assertEqual(first.returncode, 1)
        self.assertIn("plugin root ./.claude/skills/sdlc-studio reaches .claude, which is not a real "
                      "directory", first.stderr)
        claude.unlink()
        gone = self._run()
        self.assertIn("reaches .claude, which is not a real directory", gone.stderr)
        moved.rename(claude)
        self.assertEqual(self._run().returncode, 0)

    def test_the_scan_loop_reports_each_model_in_each_manifest(self):
        for rel in pmc.MANIFESTS:
            for key in ("model", "defaultModel", "modelId", "reasoning_effort"):
                self._refused(rel, lambda d, key=key: d.update({key: "x"}),
                              f"{rel}: names a model, tier or effort at /{key}")
            self._refused(rel, lambda d: d.update(description="runs on o3"), "names a model, tier or effort at")

    def test_the_scan_sees_more_key_and_value_shapes(self):
        for node in ({"defaultModel": "x"}, {"a": {"modelId": "x"}}, {"reasoning_effort": "x"},
                     {"a": "kimi-k2"}, {"a": "o3"}, {"a": "deepseek-v3"}, {"a": ["kimi"]}):
            self.assertTrue(pmc.model_mentions(node), node)
        self.assertEqual(pmc.model_mentions({"name": "sdlc-studio", "keywords": ["tools", "go"]}), [])

    def test_a_leftover_plugin_folder_is_refused(self):
        (self.copy / "plugin" / "docs").mkdir(parents=True)
        extra = self._run()
        self.assertEqual(extra.returncode, 1)
        self.assertIn("plugin/: present", extra.stderr)

    def test_a_plugin_root_reached_through_a_symlink_is_refused(self):
        real = self.copy / SKILL
        moved = self.copy / "elsewhere"
        real.rename(moved)
        real.symlink_to("../../elsewhere")
        result = self._run()
        self.assertEqual(result.returncode, 1)
        self.assertIn(".claude/skills/sdlc-studio, which is not a real directory", result.stderr)

    def test_a_skills_entry_that_is_not_the_skill_symlink_is_refused(self):
        for where in ("skills",):
            link = self.copy / where / "sdlc-studio"
            link.unlink()
            link.mkdir()
            copied = self._run()
            self.assertEqual(copied.returncode, 1, where)
            self.assertIn(f"{where}/sdlc-studio: not a symlink", copied.stderr)
            link.rmdir()
            link.symlink_to("../.claude/skills")
            elsewhere = self._run()
            self.assertEqual(elsewhere.returncode, 1, where)
            self.assertIn(f"{where}/sdlc-studio: resolves to", elsewhere.stderr)
            link.unlink()
            link.symlink_to("../.claude/skills/sdlc-studio")
        self.assertEqual(self._run().returncode, 0)


def _symlinks_in(*rels: str) -> dict[str, str]:
    """Every symlink at or under the given repository paths, with its target."""
    found: dict[str, str] = {}
    for rel in rels:
        top = ROOT / rel
        if top.is_symlink():
            found[rel] = top.readlink().as_posix()
        for where, dirs, files in os.walk(top):
            for entry in (*dirs, *files):
                path = Path(where) / entry
                if path.is_symlink():
                    found[path.relative_to(ROOT).as_posix()] = path.readlink().as_posix()
    return found


class SymlinkFreeInstallTests(unittest.TestCase):
    """A checkout that keeps no symlinks (Git for Windows default) holds each as a text file of its target."""

    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.copy = Path(self._tmp.name) / "repo"
        for rel in (*pmc.MANIFESTS, "package.json", "install.sh", f"{SKILL}/SKILL.md"):
            dest = self.copy / rel
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(ROOT / rel, dest)
        for rel, target in _symlinks_in("skills").items():
            dest = self.copy / rel
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_text(target, encoding="utf-8")

    def _run(self):
        return subprocess.run(
            [sys.executable, str(ROOT / "tools" / "plugin_manifest_check.py"), "--root", str(self.copy)],
            capture_output=True, text=True)

    def test_the_claude_plugin_root_holds_the_skill_without_symlinks(self):
        entry = json.loads((self.copy / ".claude-plugin/marketplace.json").read_text())["plugins"][0]
        root = self.copy / entry["source"]
        self.assertTrue(root.is_dir())
        self.assertEqual(root.resolve(), (self.copy / SKILL).resolve())
        step = self.copy
        for part in Path(entry["source"]).parts:
            step = step / part
            self.assertFalse(step.is_symlink(), step)
            self.assertTrue(step.is_dir(), step)
        for declared in entry["skills"]:
            self.assertTrue((root / declared / "SKILL.md").is_file(), declared)
        # the real skill folder, which is the whole root, holds no project records or repository files
        self.assertEqual(root.relative_to(self.copy).as_posix(), SKILL)
        shipped = {p.name for p in (ROOT / SKILL).iterdir()}
        self.assertIn("SKILL.md", shipped)
        self.assertEqual(shipped & {"sdlc-studio", "docs", "tools", "plugin", "package.json", "CLAUDE.md",
                                    "install.sh", ".git"}, set())
        self.assertFalse((ROOT / "plugin").exists())
        # the real tree has no symlink under the skill folder to turn into a file
        self.assertEqual(_symlinks_in(SKILL), {})
        # and the Claude route does not read the text-file symlink the other routes keep
        self.assertTrue((self.copy / "skills" / "sdlc-studio").is_file())

    def test_a_skill_entry_that_is_a_file_is_refused(self):
        self.assertEqual(pmc.check(ROOT), [])
        refused = self._run()
        self.assertEqual(refused.returncode, 1)
        self.assertIn("skills/sdlc-studio: a plain file", refused.stderr)
        self.assertIn("core.symlinks", refused.stderr)
        # the Claude route alone is installable from that checkout
        self.assertNotIn(".claude-plugin/marketplace.json", refused.stderr)

    def test_install_page_keeps_install_sh_the_supported_path(self):
        text = " ".join((ROOT / "docs" / "INSTALL.md").read_text(encoding="utf-8").split())
        self.assertIn("`install.sh` still works for every harness and stays the supported path.", text)

    def test_harnesses_page_describes_the_routes_as_the_tree_holds_them(self):
        text = " ".join((ROOT / "docs" / "harnesses.md").read_text(encoding="utf-8").split())
        self.assertIn("marketplace entry is sourced from the skill folder itself, so it needs no symlink.", text)
        self.assertIn("need a checkout that keeps symlinks", text)
        self.assertIn("holds each manifest to the skill's name and version and the `skills/sdlc-studio` "
                      "link to the folder `install.sh` copies.", text)
        self.assertNotIn("`skills/` links", text)

    def test_install_page_names_the_symlink_requirement(self):
        text = " ".join((ROOT / "docs" / "INSTALL.md").read_text(encoding="utf-8").split())
        match = re.search(r"Agent Plugins and Gemini routes need a checkout that keeps symlinks "
                          r"\(`core\.symlinks`[^.]*\)[^.]*\.[^.]*`install\.sh` needs none", text)
        self.assertIsNotNone(match, "INSTALL.md must state the symlink requirement and that install.sh needs none")


if __name__ == "__main__":
    unittest.main()
