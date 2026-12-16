"""`sprint batch add` says what its Affects check did, and names an entry that is no path.

Under `sprint.affects_check: warn` the unit is added and each Affects finding is a labelled
warning saying so, so no line of the output reads as a refusal. An Affects entry of words and
spaces with no file shape is named as not a path wherever a finding is printed (`batch add`,
the plan's advisory and its refusal under `block`), and is never told that a file the unit
creates is fine; an entry with no whitespace, such as `Makefile`, is always a path. Driven through `sprint.main` in throwaway roots.
"""
from __future__ import annotations

import contextlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import loader  # noqa: E402

sprint = loader.load_script("sprint")

_CREATES = "(a file the unit CREATES is fine)"
_NOT_A_PATH = "HA scripts foo / bar"


def _main(*argv: str) -> tuple[int, str]:
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        rc = sprint.main(list(argv))
    return rc, out.getvalue() + err.getvalue()


def _bug(root: Path, num: int, affects: str, verify: str = "pytest src/thing.py") -> None:
    d = root / "sdlc-studio" / "bugs"
    d.mkdir(parents=True, exist_ok=True)
    (d / f"BG{num:04d}-x.md").write_text(
        f"# BG{num:04d}: b\n\n> **Status:** Open\n> **Severity:** Medium\n"
        f"> **Affects:** {affects}\n> **Points:** 2\n\n## Acceptance Criteria\n\n"
        f"### AC1: it works\n\n- **Then** it works\n- **Verify:** {verify}\n",
        encoding="utf-8")


def _repo(root: Path, mode: str, affects: str, verify: str = "pytest src/thing.py") -> None:
    """A run open over a clean BG0001, under `mode`, with BG0002 declaring `affects`."""
    (root / "src").mkdir(parents=True, exist_ok=True)
    (root / "src" / "thing.py").write_text("x = 1\n", encoding="utf-8")
    (root / "src" / "other.py").write_text("y = 1\n", encoding="utf-8")
    _bug(root, 1, "src/thing.py")
    _bug(root, 2, affects, verify)
    (root / "w.txt").write_text("BG0001\n", encoding="utf-8")
    rc, text = _main("plan", "--worklist", str(root / "w.txt"), "--write", "--no-fetch",
                     "--root", str(root))
    assert rc == 0, text
    (root / "sdlc-studio" / ".config.yaml").write_text(
        f"sprint:\n  affects_check: {mode}\n", encoding="utf-8")


def _batch(root: Path) -> list:
    return json.loads(
        (root / "sdlc-studio" / ".local" / "run-state.json").read_text())["batch"]


def _changes(root: Path) -> list:
    state = json.loads((root / "sdlc-studio" / ".local" / "run-state.json").read_text())
    return [(c["id"], c.get("reason")) for c in state.get("batch_changes") or []
            if c["action"] == "add"]


class BatchAddWordingTests(unittest.TestCase):

    def test_a_warned_add_says_it_added_the_unit(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            _repo(root, "warn", "src/thing.py, src/GHOST.py", verify="pytest src/other.py")
            rc, text = _main("batch", "add", "BG0002", "--reason", "t", "--root", str(root))
            self.assertEqual(0, rc, text)
            self.assertIn("BG0002", _batch(root))
            findings = [ln for ln in text.splitlines()
                        if "not on disk" in ln or "undeclared" in ln]
            self.assertEqual(2, len(findings), text)       # one per kind of Affects finding
            for line in findings:
                self.assertTrue(line.startswith("  warning: BG0002"), line)
                self.assertIn("added anyway", line)
            self.assertIn("src/GHOST.py " + _CREATES, findings[0])
            self.assertIn("src/other.py", findings[1])
            self.assertNotIn("REFUSED", text)
        with tempfile.TemporaryDirectory() as d:
            # under `block` the same finding is still the refusal it was, and nothing is added
            root = Path(d)
            _repo(root, "block", "src/thing.py, src/GHOST.py")
            rc, text = _main("batch", "add", "BG0002", "--reason", "t", "--root", str(root))
            self.assertEqual(2, rc, text)
            self.assertIn("sprint batch add REFUSED BG0002", text)
            self.assertNotIn("warning:", text)
            self.assertNotIn("added anyway", text)
            self.assertEqual(["BG0001"], _batch(root))

    def test_a_non_path_affects_is_named_as_not_a_path(self) -> None:
        for mode in ("warn", "block"):
            with self.subTest(mode=mode), tempfile.TemporaryDirectory() as d:
                root = Path(d)
                _repo(root, mode, f"src/thing.py, {_NOT_A_PATH}, src/GHOST.py, docs/My Notes.md")
                _rc, text = _main("batch", "add", "BG0002", "--reason", "t",
                                  "--root", str(root))
                line = next(ln for ln in text.splitlines() if "not on disk" in ln)
                self.assertIn(f"not a path: {_NOT_A_PATH}", line)
                self.assertNotIn(f"{_NOT_A_PATH} {_CREATES}", line)
                self.assertNotIn(f"{_NOT_A_PATH}, ", line)
                if mode == "warn":
                    # a path, spaced or not, is still told a file the unit creates is fine
                    self.assertIn(f"src/GHOST.py, docs/My Notes.md {_CREATES}", line)
                else:
                    self.assertIn("src/GHOST.py, docs/My Notes.md", line)
                    self.assertNotIn(_CREATES, line)
        for mode in ("warn", "block"):
            with self.subTest(plan=mode), tempfile.TemporaryDirectory() as d:
                # the plan's own Affects advisory says the same, and so does its refusal
                root = Path(d)
                _repo(root, mode, f"src/thing.py, {_NOT_A_PATH}")
                (root / "w.txt").write_text("BG0002\n", encoding="utf-8")
                rc, text = _main("plan", "--worklist", str(root / "w.txt"), "--no-fetch",
                                 "--root", str(root))
                self.assertEqual(2 if mode == "block" else 0, rc, text)
                line = next(ln for ln in text.splitlines() if "not on disk" in ln)
                self.assertIn(f"not a path: {_NOT_A_PATH}", line)
                self.assertNotIn(_CREATES, line)

    def test_an_extension_less_path_is_still_a_path(self) -> None:
        """A path with no space and no extension (`Makefile`, `bin/tool`) is a path: only an
        entry holding whitespace can be named as not a path."""
        for mode in ("warn", "block"):
            with self.subTest(mode=mode), tempfile.TemporaryDirectory() as d:
                root = Path(d)
                _repo(root, mode, "src/thing.py, Makefile, bin/tool")
                _rc, text = _main("batch", "add", "BG0002", "--reason", "t",
                                  "--root", str(root))
                line = next(ln for ln in text.splitlines() if "not on disk" in ln)
                self.assertIn("Makefile, bin/tool", line)
                self.assertNotIn("not a path", line)
                if mode == "warn":
                    self.assertIn(f"Makefile, bin/tool {_CREATES}", line)

    def test_batch_add_without_reason_is_refused(self) -> None:
        for extra in ([], ["--reason", "   "], ["--format", "json"]):
            with self.subTest(extra=extra), tempfile.TemporaryDirectory() as d:
                root = Path(d)
                _repo(root, "warn", "src/thing.py")
                rc, text = _main("batch", "add", "BG0002", *extra, "--root", str(root))
                self.assertEqual(2, rc, text)
                self.assertIn("sprint batch add: --reason is required", text)
                self.assertEqual(["BG0001"], _batch(root))
                self.assertEqual([], _changes(root))
                rc, text = _main("batch", "add", "BG0002", "--reason", "found mid-run",
                                 "--root", str(root))
                self.assertEqual(0, rc, text)
                self.assertEqual([("BG0002", "found mid-run")], _changes(root))

    def test_add_epic_and_swap_record_a_reason_on_every_unit(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            _repo(root, "warn", "src/thing.py")
            stories = root / "sdlc-studio" / "stories"
            stories.mkdir(parents=True)
            (stories / "US0001-s.md").write_text(
                "# US0001: s\n\n> **Status:** Ready\n> **Epic:** EP0001\n> **Points:** 1\n"
                "> **Affects:** src/thing.py\n\n## Acceptance Criteria\n\n"
                "- [ ] **AC1** it behaves\n  - **Verify:** shell true\n", encoding="utf-8")
            epic = ("batch", "add-epic", "--epic", "EP0001", "--root", str(root))
            rc, text = _main(*epic, "--reason", "the epic joined")
            self.assertEqual(0, rc, text)
            rc, text = _main("batch", "swap", "--out", "BG0001", "--in", "BG0002",
                             "--reason", "blocker first", "--root", str(root))
            self.assertEqual(0, rc, text)
            self.assertEqual([("US0001", "the epic joined"), ("BG0002", "swap: blocker first")],
                             _changes(root))
            rc, text = _main("batch", "drop", "US0001", "--reason", "t", "--root", str(root))
            self.assertEqual(0, rc, text)
            rc, text = _main(*epic)          # no --reason: the epic is the recorded cause
            self.assertEqual(0, rc, text)
            self.assertEqual(("US0001", "batch add-epic EP0001 at status Ready"),
                             _changes(root)[-1])


def test_batch_add_without_reason_is_refused() -> None:
    """BG2024's Verify selector names the test at module level; unittest runs the method."""
    BatchAddWordingTests("test_batch_add_without_reason_is_refused").debug()


if __name__ == "__main__":
    unittest.main()
