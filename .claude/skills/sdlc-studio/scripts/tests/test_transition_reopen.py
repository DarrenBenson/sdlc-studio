"""Unit tests for transition.py: a Done story is reopened only on an explicit `--force` (D0718).

Every move from Done to a status that is not terminal is refused without `--force`, whichever
status it names, so Done to Draft and then Draft to Ready cannot reopen a groomed story unasked.
`--force` reopens it and records the waiver in the `Forced-override` field. A re-set of Done and
a move to another terminal status are not reopens and are not asked.

Run from the repo root:
    python3 -m pytest .claude/skills/sdlc-studio/scripts/tests/test_transition_reopen.py
"""
from __future__ import annotations

import contextlib
import importlib.util
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path

DIR = Path(__file__).resolve().parent.parent


def _load(name, rel):
    spec = importlib.util.spec_from_file_location(name, DIR / rel)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


tr = _load("transition", "transition.py")
sys.path.insert(0, str(DIR / "lib"))
import sdlc_md  # noqa: E402

#: Every story status that is not terminal, written out rather than derived from the code under
#: test, so a vocabulary change that drops one is seen by the coverage check below.
NON_TERMINAL = ("Proposed", "Draft", "Ready", "Planned", "In Progress", "Review", "Blocked",
                "Deferred")


def _story_repo(root: Path, status: str = "Done") -> Path:
    """A groomed story (Affects and Points met) with a GREEN verify report, so the only thing
    that can stand between Done and the target is the reopen refusal."""
    sd = root / "sdlc-studio" / "stories"
    sd.mkdir(parents=True, exist_ok=True)
    (root / "src").mkdir(exist_ok=True)
    (root / "src" / "thing.py").write_text("x = 1\n", encoding="utf-8")
    (sd / "US0001-x.md").write_text(
        f"# US0001: s\n\n> **Status:** {status}\n> **Affects:** src/thing.py\n"
        "> **Points:** 3\n\n## Acceptance Criteria\n\n### AC1\n- **Verify:** shell true\n",
        encoding="utf-8")
    (sd / "_index.md").write_text(
        "# Stories\n\n## Summary\n\n| Status | Count |\n| --- | --- |\n"
        f"| {status} | 1 |\n\n## All\n\n| ID | Title | Status |\n| --- | --- | --- |\n"
        f"| [US0001](US0001-x.md) | s | {status} |\n", encoding="utf-8")
    rp = root / "sdlc-studio" / ".local" / "verify-report.json"
    rp.parent.mkdir(parents=True, exist_ok=True)
    rp.write_text(json.dumps({"stories": {"US0001-x": {"failed": 0, "stale": 0,
                                                       "failures": []}}}), encoding="utf-8")
    return root


def _cli(root, *argv) -> tuple[int, str]:
    """Drive `transition.py` through its shipped entry point; stdout and stderr merged."""
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
        try:
            code = tr.main(["--root", str(root), *argv])
        except SystemExit as exc:
            code = int(exc.code or 0)
    return code, buf.getvalue()


def _story(root: Path) -> str:
    return (root / "sdlc-studio" / "stories" / "US0001-x.md").read_text(encoding="utf-8")


class ReopenFromDoneTests(unittest.TestCase):

    def test_the_list_covers_every_non_terminal_story_status(self) -> None:
        vocab = sdlc_md.status_vocab("story")
        self.assertEqual(set(NON_TERMINAL),
                         {s for s in vocab if not sdlc_md.is_terminal_status("story", s)})

    def test_every_move_out_of_done_needs_force(self) -> None:
        for target in NON_TERMINAL:
            with self.subTest(target=target), tempfile.TemporaryDirectory() as d:
                root = _story_repo(Path(d))
                before = _story(root)
                code, out = _cli(root, "set", "--id", "US0001", "--status", target, "--dry-run")
                self.assertNotEqual(code, 0, f"a dry run predicted Done to {target}: {out}")
                code, out = _cli(root, "set", "--id", "US0001", "--status", target)
                self.assertNotEqual(code, 0, f"Done to {target} reopened unasked: {out}")
                self.assertIn("reopen", out)
                self.assertIn("--force", out)
                self.assertEqual(_story(root), before, "a refusal wrote the story")
                code, out = _cli(root, "set", "--id", "US0001", "--status", target, "--force")
                self.assertEqual(code, 0, f"--force did not reopen Done to {target}: {out}")
                text = _story(root)
                self.assertEqual(sdlc_md.extract_field(text, "Status"), target)
                self.assertIn("Forced-override", text, "the forced reopen was not recorded")
                self.assertIn("reopen", sdlc_md.extract_field(text, "Forced-override"))
        with tempfile.TemporaryDirectory() as d:
            # Done, Draft, Ready: the first step is the reopen, so the walk stops at Done.
            root = _story_repo(Path(d))
            code, out = _cli(root, "set", "--id", "US0001", "--status", "Draft")
            self.assertNotEqual(code, 0, out)
            code, out = _cli(root, "set", "--id", "US0001", "--status", "Ready")
            self.assertNotEqual(code, 0, out)
            self.assertEqual(sdlc_md.extract_field(_story(root), "Status"), "Done")

    def test_a_re_set_of_done_and_a_terminal_move_are_not_reopens(self) -> None:
        for target in ("Done", "Won't Implement", "Superseded"):
            with self.subTest(target=target), tempfile.TemporaryDirectory() as d:
                root = _story_repo(Path(d))
                code, out = _cli(root, "set", "--id", "US0001", "--status", target)
                self.assertEqual(code, 0, f"Done to {target} was refused: {out}")
                self.assertNotIn("reopen", out)
                self.assertNotIn("Forced-override", _story(root))

    def test_a_move_out_of_another_status_is_not_asked(self) -> None:
        # The refusal is about leaving Done, so the same target from Review is let through.
        with tempfile.TemporaryDirectory() as d:
            root = _story_repo(Path(d), status="Review")
            code, out = _cli(root, "set", "--id", "US0001", "--status", "In Progress")
            self.assertEqual(code, 0, out)
            self.assertNotIn("reopen", out)


if __name__ == "__main__":
    unittest.main()
