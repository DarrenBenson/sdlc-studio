"""BG1866: the review-currency carve-out reads a real acceptance-criteria edit as review
content whatever the repository's git configuration says about how diffs are drawn.

`_close_owned_change_only` excuses a unit whose only change since the review anchor is close
bookkeeping. It read `git diff` as configured, so under `color.ui=always` every line carried
escape codes, under `diff.external` another tool's output replaced the diff, and under a
textconv driver the converted text could hide the edit. In each case it read no changed line,
returned True, and the lane passed an edited criterion as unchanged.
"""
from __future__ import annotations

import importlib.util
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gitutil  # noqa: E402 - confined git for the fixture repos below

# test-census-subject: .claude/skills/sdlc-studio/scripts/gate.py

SCRIPT = Path(__file__).resolve().parent.parent / "gate.py"


def _load():
    spec = importlib.util.spec_from_file_location("gate_bg1866", SCRIPT)
    mod = importlib.util.module_from_spec(spec)
    sys.modules["gate_bg1866"] = mod
    spec.loader.exec_module(mod)
    return mod


gate = _load()


class CloseOwnedUnderGitConfigTests(unittest.TestCase):
    def _edited(self, d: str, config: list[tuple[str, str]], attributes: str = "") -> tuple:
        """A repo whose story had its AC rewritten after the base commit, with `config` set."""
        root = Path(d)
        (root / "sdlc-studio" / "stories").mkdir(parents=True)
        gitutil.git(["init", "-q"], cwd=root)
        gitutil.git(["config", "user.email", "t@example.com"], cwd=root)
        gitutil.git(["config", "user.name", "t"], cwd=root)
        story = root / "sdlc-studio" / "stories" / "US0002-y.md"
        story.write_text("# US0002: y\n\n> **Status:** Review\n\n### AC1: old\n",
                         encoding="utf-8")
        gitutil.git(["add", "-A"], cwd=root)
        gitutil.git(["commit", "-q", "-m", "seed"], cwd=root)
        base = gitutil.git(["rev-parse", "HEAD"], cwd=root).stdout.strip()
        story.write_text("# US0002: y\n\n> **Status:** Review\n\n### AC1: REWRITTEN\n",
                         encoding="utf-8")
        gitutil.git(["add", "-A"], cwd=root)
        gitutil.git(["commit", "-q", "-m", "an AC edit"], cwd=root)
        for key, value in config:
            gitutil.git(["config", key, value], cwd=root)
        if attributes:
            (root / ".git" / "info").mkdir(parents=True, exist_ok=True)
            (root / ".git" / "info" / "attributes").write_text(attributes, encoding="utf-8")
        return root, story, base

    def test_color_ui_always_still_reads_the_edit(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            root, story, base = self._edited(d, [("color.ui", "always")])
            self.assertFalse(gate._close_owned_change_only(root, story, base),
                             "an AC edit is review content under color.ui=always")

    def test_diff_external_still_reads_the_edit(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            root, story, base = self._edited(d, [("diff.external", "true")])
            self.assertFalse(gate._close_owned_change_only(root, story, base),
                             "an AC edit is review content under diff.external")

    def test_a_textconv_driver_still_reads_the_edit(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            root, story, base = self._edited(d, [("diff.flat.textconv", "cat /dev/null #")],
                                             attributes="*.md diff=flat\n")
            self.assertFalse(gate._close_owned_change_only(root, story, base),
                             "an AC edit is review content under a textconv driver")


if __name__ == "__main__":
    unittest.main()
