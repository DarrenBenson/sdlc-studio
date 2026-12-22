"""`small_change.py check` names every reason a change does not fit the small-change path, in one
pass and writing nothing, and `start` refuses on the same reasons."""
from __future__ import annotations

import contextlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path

SCR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(SCR))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import gitutil  # noqa: E402
import small_change  # noqa: E402
from lib import run_state  # noqa: E402

# test-census-subject: .claude/skills/sdlc-studio/scripts/small_change.py


def _cli(argv: list[str]) -> tuple[int, str, str]:
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        rc = small_change.main(argv)
    return rc, out.getvalue(), err.getvalue()


def _write(root: Path, rel: str, text: str) -> None:
    path = root / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def _unit(root: Path, uid: str, affects: str, kind: str = "bugs", extra: str = "") -> None:
    prefix = "US" if kind == "stories" else "BG"
    _write(root, f"sdlc-studio/{kind}/{uid}-a-unit.md",
           f"# {uid}: a unit\n\n> **Status:** {'Ready' if prefix == 'US' else 'Open'}\n"
           f"> **Affects:** {affects}\n\n{extra}## Acceptance Criteria\n\n- **AC1:** it works\n"
           "  - **Verify:** grep -q fixed src/a.py\n")


def _project(d: str, config: str = "") -> Path:
    root = gitutil.committed_repo(d, {"src/a.py": "broken\n", "src/b.py": "b\n",
                                      "src/c.py": "c\n"})
    if config:
        _write(root, "sdlc-studio/.config.yaml", config)
    return root


def _commit(root: Path) -> str:
    gitutil.git(["add", "-A"], root)
    gitutil.git(["commit", "-q", "--allow-empty", "-m", "chore: state"], root)
    return gitutil.git(["rev-parse", "HEAD"], root).stdout.decode().strip()


def _tree(root: Path) -> dict[str, bytes]:
    return {str(p.relative_to(root)): p.read_bytes() for p in sorted(root.rglob("*"))
            if p.is_file() and ".git" not in p.relative_to(root).parts}


class SmallChangeDisqualifierTests(unittest.TestCase):

    def setUp(self) -> None:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = tmp.name

    def check(self, root: Path, uid: str) -> tuple[int, str]:
        rc, out, err = _cli(["check", "--unit", uid, "--root", str(root)])
        return rc, out + err

    def test_more_production_files_than_the_limit_is_refused(self) -> None:
        root = _project(self.tmp)
        _unit(root, "BG0001", "src/a.py, src/new_module.py")
        rc, out = self.check(root, "BG0001")
        self.assertNotEqual(rc, 0)
        for needle in ("src/a.py", "src/new_module.py", "limit is 1"):
            self.assertIn(needle, out)
        # positive control: one production file plus its test and a page is one file
        _unit(root, "BG0002", "src/a.py, src/tests/test_a.py, docs/a.md")
        self.assertEqual(self.check(root, "BG0002")[0], 0)

    def test_each_protected_surface_is_refused(self) -> None:
        root = _project(self.tmp, "small_change:\n  protected: ['src/b*.py']\n")
        _unit(root, "BG0001", "src/b.py")
        _unit(root, "BG0002", "docs/spec/design.md")
        _unit(root, "US0001", "src/c.py", kind="stories",
              extra="**Affects production runtime:** true\n\n")
        rc, out = self.check(root, "BG0001")
        self.assertNotEqual(rc, 0)
        self.assertIn("src/b.py matches the protected glob src/b*.py", out)
        rc, out = self.check(root, "BG0002")
        self.assertNotEqual(rc, 0)
        self.assertIn("matches the spec glob", out)
        self.assertIn("docs/spec/design.md", out)
        rc, out = self.check(root, "US0001")
        self.assertNotEqual(rc, 0)
        self.assertIn("Affects production runtime", out)
        # positive control: the same story with the field false fits
        _unit(root, "US0002", "src/c.py", kind="stories",
              extra="**Affects production runtime:** false\n\n")
        self.assertEqual(self.check(root, "US0002")[0], 0)

    def test_each_collision_with_a_run_is_refused(self) -> None:
        root = _project(self.tmp)
        _unit(root, "BG0001", "src/a.py")
        _unit(root, "BG0002", "src/b.py")
        _unit(root, "BG0003", "src/b.py, docs/x.md")
        run_state.write(root, {"run_id": "RUN-A", "outcome": run_state.RUNNING,
                               "batch": ["BG0001", "BG0003"]})
        rc, out = self.check(root, "BG0001")
        self.assertNotEqual(rc, 0)
        self.assertIn("run RUN-A holds BG0001", out)
        rc, out = self.check(root, "BG0002")
        self.assertNotEqual(rc, 0)
        self.assertIn("run RUN-A holds BG0003, which also declares src/b.py", out)
        # a unit outside the batch with its own file fits, so the two arms above are the run's
        _unit(root, "BG0004", "src/c.py")
        self.assertEqual(self.check(root, "BG0004")[0], 0)
        run_state.write(root, {})
        _write(root, "sdlc-studio/reports/runs/RUN-B.json", json.dumps(
            {"run_id": "RUN-B", "outcome": run_state.RUNNING, "report": "RPT-1"}))
        rc, out = self.check(root, "BG0004")
        self.assertNotEqual(rc, 0)
        self.assertIn("run RUN-B awaits signature of its report RPT-1", out)

    def test_every_reason_is_named_in_one_pass_by_both_verbs(self) -> None:
        root = _project(self.tmp, "small_change:\n  protected: ['src/b*.py']\n")
        _unit(root, "BG0001", "src/b.py, src/new.py, docs/spec/design.md")
        _commit(root)
        before = _tree(root)
        rc, out = self.check(root, "BG0001")
        self.assertNotEqual(rc, 0)
        keys = ("[production-files]", "[protected-path]", "[spec-path]")
        for key in keys:
            self.assertIn(key, out)
        self.assertEqual(_tree(root), before)
        rc, _out, err = _cli(["start", "--unit", "BG0001", "--root", str(root)])
        self.assertNotEqual(rc, 0)
        for key in keys:
            self.assertIn(key, err)
        self.assertEqual(_tree(root), before)

    def test_a_change_that_outgrew_its_declaration_no_longer_qualifies(self) -> None:
        root = _project(self.tmp)
        _unit(root, "BG0001", "src/a.py")
        _commit(root)
        self.assertEqual(_cli(["start", "--unit", "BG0001", "--root", str(root)])[0], 0)
        _commit(root)
        self.assertEqual(self.check(root, "BG0001")[0], 0)
        (root / "src" / "a.py").write_text("fixed\n", encoding="utf-8")
        self.assertEqual(self.check(root, "BG0001")[0], 0)
        (root / "src" / "c.py").write_text("edited\n", encoding="utf-8")
        rc, out = self.check(root, "BG0001")
        self.assertNotEqual(rc, 0)
        self.assertIn("no longer qualifies", out)
        self.assertIn("src/c.py", out)
        self.assertNotIn("src/b.py", out)


if __name__ == "__main__":
    unittest.main()
