"""US1457: `repo_map.py blast --unit <id>` writes a blast-radius note for a unit's Affects.

Each case builds a throwaway git project, runs the shipped `build` and `blast` verbs in-process
and reads what they print: four groups (callers, entry points, shipped docs, pinning tests),
each entry a `path:line` at the line it stands for; a 300-token cap that counts what it drops;
and exit 2 with no note for a missing map, an unknown unit or a unit with no Affects.
"""
# test-census-subject: .claude/skills/sdlc-studio/scripts/repo_map.py
from __future__ import annotations

import contextlib
import importlib.util
import io
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gitutil  # noqa: E402 - confined git for the fixture repo

_SCRIPT = Path(__file__).resolve().parent.parent / "repo_map.py"
_spec = importlib.util.spec_from_file_location("repo_map", _SCRIPT)
assert _spec and _spec.loader
repo_map = importlib.util.module_from_spec(_spec)
sys.modules["repo_map"] = repo_map
_spec.loader.exec_module(repo_map)

STORY = "# {id}: a unit\n\n> **Status:** Ready\n> **Affects:** {affects}\n"


def _story(uid: str, affects: str) -> str:
    return STORY.format(id=uid, affects=affects)


def _project(root: Path, files: dict[str, str]) -> None:
    """A committed repository holding `files` (so `git ls-files` lists them)."""
    gitutil.committed_repo(root, files)
    gitutil.git(["add", "-A"], root)


def _run(root: Path, *argv: str) -> tuple[int, str, str]:
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        rc = repo_map.main(["--root", str(root), *argv])
    return rc, out.getvalue(), err.getvalue()


def _group(note: str, name: str) -> list[str]:
    """The lines under one group heading, stripped."""
    lines = note.splitlines()
    start = lines.index(f"{name}:") + 1
    out = []
    for line in lines[start:]:
        if not line.startswith("  "):
            break
        out.append(line.strip())
    return out


BASE = {
    "src/core.py": "def run():\n    return 1\n",
    "src/util.py": "import core\n\nHELPER = core.run\n",
    "src/cli.py": "import sys\nfrom core import run\n\nif __name__ == \"__main__\":\n    run()\n",
    "docs/guide.md": "# Guide\n\nThe engine lives in core.py.\n",
    "sdlc-studio/notes.md": "core.py is named here but this is the project's own paperwork.\n",
    "tests/test_core.py": "import unittest\nimport core\n",
    "tests/test_pinned.py": "# test-census-subject: src/core.py\nimport unittest\n",
    "tests/test_other.py": "# test-census-subject: src/other.py\nimport unittest\n",
    "sdlc-studio/stories/US0001-unit.md": _story("US0001", "src/core.py, src/util.py"),
    "sdlc-studio/stories/US0002-lonely.md": _story("US0002", "src/lonely.py"),
    "sdlc-studio/stories/US0003-bare.md": "# US0003: bare\n\n> **Status:** Ready\n",
    "src/lonely.py": "x = 1\n",
}


class BlastRadiusNoteTests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory(prefix="blast_note_")
        self.addCleanup(self._tmp.cleanup)
        self.root = Path(self._tmp.name) / "proj"

    def build(self, files: dict[str, str]) -> None:
        _project(self.root, files)
        rc, _, err = _run(self.root, "build")
        self.assertEqual(rc, 0, err)

    def test_the_note_names_each_kind_as_path_line(self) -> None:
        self.build(BASE)
        rc, out, err = _run(self.root, "blast", "--unit", "US0001")
        self.assertEqual((rc, err), (0, ""))
        self.assertEqual(out.splitlines()[0], "Blast radius for US0001")
        self.assertEqual(_group(out, "Callers"), ["src/cli.py:2"])
        self.assertEqual(_group(out, "Entry points"), ["src/cli.py:4"])
        self.assertEqual(_group(out, "Shipped docs"), ["docs/guide.md:3"])
        self.assertEqual(_group(out, "Pinning tests"), ["tests/test_core.py:2", "tests/test_pinned.py:1"])
        # No Affects file is a caller of itself, and the project's own paperwork is no shipped doc.
        self.assertNotIn("src/util.py", out)
        self.assertNotIn("sdlc-studio/notes.md", out)
        self.assertNotIn("test_other", out)

    def test_the_note_is_capped_at_300_tokens_and_counts_what_it_drops(self) -> None:
        files = dict(BASE)
        for n in range(60):
            files[f"src/callers/caller_module_{n:02d}.py"] = "import core\n"
        for n in range(30):
            files[f"docs/page_{n:02d}.md"] = "core.py again\n"
        self.build(files)
        rc, out, err = _run(self.root, "blast", "--unit", "US0001")
        self.assertEqual((rc, err), (0, ""))
        self.assertLessEqual(len(out), 1200)
        from lib import resume_brief  # noqa: PLC0415 - the estimator the cap is counted by
        self.assertLessEqual(resume_brief.estimate_tokens(out), 300)
        totals = {"Callers": 61, "Shipped docs": 31}
        for name, total in totals.items():
            lines = _group(out, name)
            self.assertRegex(lines[-1], r"^and \d+ more$", name)
            kept = lines[:-1]
            left = int(lines[-1].split()[1])
            self.assertEqual(len(kept) + left, total, name)
            self.assertEqual(kept, sorted(kept), name)
        callers = _group(out, "Callers")[:-1]
        self.assertEqual(callers[0], "src/callers/caller_module_00.py:1")
        # The short groups stay whole: nothing dropped, so no `and N more`.
        self.assertEqual(_group(out, "Entry points"), ["src/cli.py:4"])
        # A unit with no reach prints `none found` under each group.
        rc, out, err = _run(self.root, "blast", "--unit", "US0002")
        self.assertEqual((rc, err), (0, ""))
        for name in ("Callers", "Entry points", "Shipped docs", "Pinning tests"):
            self.assertEqual(_group(out, name), ["none found"], name)

    def test_a_python_caller_is_reported_at_its_import_not_an_earlier_docstring(self) -> None:
        files = dict(BASE)
        files["src/a.py"] = '"""Reads settings from core and more."""\n\nimport core\n\nfrom core import run\n'
        self.build(files)
        rc, out, err = _run(self.root, "blast", "--unit", "US0001")
        self.assertEqual((rc, err), (0, ""))
        self.assertIn("src/a.py:3", _group(out, "Callers"))
        self.assertNotIn("src/a.py:1", _group(out, "Callers"))

    def test_a_missing_map_unknown_unit_or_no_affects_is_refused(self) -> None:
        _project(self.root, BASE)
        rc, out, err = _run(self.root, "blast", "--unit", "US0001")
        self.assertEqual((rc, out), (2, ""))
        self.assertIn("repo_map.py build", err)
        rc, _, err = _run(self.root, "build")
        self.assertEqual(rc, 0, err)
        # Positive control: with the map built the same unit is answered.
        self.assertEqual(_run(self.root, "blast", "--unit", "US0001")[0], 0)
        rc, out, err = _run(self.root, "blast", "--unit", "US9999")
        self.assertEqual((rc, out), (2, ""))
        self.assertIn("US9999", err)
        rc, out, err = _run(self.root, "blast", "--unit", "US0003")
        self.assertEqual((rc, out), (2, ""))
        self.assertIn("Affects", err)
        self.assertNotIn("Traceback", err)


if __name__ == "__main__":
    unittest.main()
