"""`small_change.py start` moves a unit to In Progress outside a run and records the commit the
change is measured against as one `Small-change` field, refusing what the path cannot hold."""
from __future__ import annotations

import ast
import contextlib
import io
import re
import shlex
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(SCR))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import gitutil  # noqa: E402
import reconcile  # noqa: E402
import small_change  # noqa: E402

# test-census-subject: .claude/skills/sdlc-studio/scripts/small_change.py


def _cli(argv: list[str]) -> tuple[int, str, str]:
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        rc = small_change.main(argv)
    return rc, out.getvalue(), err.getvalue()


def _unit(kind: str, uid: str, verify: str | None, affects: str = "src/app.py",
          status: str = "Open") -> str:
    ac = ("## Acceptance Criteria\n\n- **AC1:** the app says fixed\n"
          + (f"  - **Verify:** {verify}\n" if verify else ""))
    return (f"# {uid}: a small fix\n\n> **Status:** {status}\n> **Severity:** Low\n"
            f"> **Affects:** {affects}\n\n## Summary\n\nsmall\n\n{ac}")


def _commit(root: Path, message: str) -> str:
    gitutil.git(["add", "-A"], root)
    gitutil.git(["commit", "-q", "-m", message], root)
    return gitutil.git(["rev-parse", "HEAD"], root).stdout.decode().strip()


def _project(d: str, verify: str | None = "grep -q fixed src/app.py") -> Path:
    """One commit holding an unfixed app and an Open bug whose criterion fails on it."""
    root = gitutil.committed_repo(d, {"src/app.py": "broken\n"})
    (root / "sdlc-studio" / "bugs").mkdir(parents=True)
    (root / "sdlc-studio" / "bugs" / "BG0001-a-small-fix.md").write_text(
        _unit("bug", "BG0001", verify), encoding="utf-8")
    _commit(root, "chore: a bug is filed")
    return root


def _bug(root: Path) -> str:
    return (root / "sdlc-studio" / "bugs" / "BG0001-a-small-fix.md").read_text(encoding="utf-8")


def _tree(root: Path) -> dict[str, bytes]:
    return {str(p.relative_to(root)): p.read_bytes() for p in sorted(root.rglob("*"))
            if p.is_file() and ".git" not in p.relative_to(root).parts}


class SmallChangeStartTests(unittest.TestCase):

    def setUp(self) -> None:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = tmp.name

    def test_start_moves_the_unit_and_records_its_base(self) -> None:
        root = _project(self.tmp)
        head = gitutil.git(["rev-parse", "HEAD"], root).stdout.decode().strip()
        rc, out, err = _cli(["start", "--unit", "BG0001", "--root", str(root)])
        self.assertEqual(rc, 0, err)
        text = _bug(root)
        self.assertIn("> **Status:** In Progress", text)
        self.assertIn(f"> **Small-change:** {head}", text)
        for command in ("small_change.py check", "verify_ac.py run", "verify_ac.py revert-check",
                        "transition.py set"):
            self.assertIn(command, out)
        # BG2193: each runs as printed from the project's top. MUTANT: a path short of the script
        scripts = re.findall(r"^  python3 (\S+) ", out, re.M)
        self.assertEqual(len(scripts), 4)
        for script in scripts:
            self.assertTrue(Path(script).is_absolute() and Path(script).is_file(), script)
        # nor does a brief, a refused close or a plan print the short form
        shipped = sorted(Path(__file__).resolve().parent.parent.glob("*.py"))
        self.assertIn("critic.py", [path.name for path in shipped])
        for path in shipped:
            self.assertNotIn("python3 scripts/", path.read_text(encoding="utf-8"), path.name)
            # BG2212: nor the bare form. A path in a docstring or an example names a file
            for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
                if isinstance(node, ast.Constant) and isinstance(node.value, str) \
                        and "\n    " not in node.value:
                    self.assertNotRegex(node.value, r"(?:^|: | with )scripts/\w+\.py\b", path.name)

    def test_the_archive_advice_runs_as_printed_from_the_projects_top(self) -> None:
        """BG2212, by its own steps. MUTANT: the short form, which opens nothing there."""
        advice = reconcile.index_bloat_advisory("bug", self.tmp, {"live_terminal_rows": 99})
        command = shlex.split(re.search(r"(python3 \S+ archive) ", advice).group(1))
        done = subprocess.run([*command, "--help"], cwd=self.tmp, capture_output=True, text=True)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertIn("--release", done.stdout)

    def test_a_request_is_refused_until_refined(self) -> None:
        root = _project(self.tmp)
        cr = root / "sdlc-studio" / "change-requests"
        cr.mkdir(parents=True)
        (cr / "CR0001-a-request.md").write_text(
            "# CR0001: a request\n\n> **Status:** Proposed\n> **Affects:** src/app.py\n",
            encoding="utf-8")
        before = _tree(root)
        rc, _out, err = _cli(["start", "--unit", "CR0001", "--root", str(root)])
        self.assertNotEqual(rc, 0)
        self.assertIn("refine.py apply", err)
        self.assertEqual(_tree(root), before)

    def test_a_unit_without_an_executable_criterion_is_refused(self) -> None:
        for verify in (None, "manual check the page by eye"):
            with self.subTest(verify=verify):
                with tempfile.TemporaryDirectory() as d:
                    root = _project(d, verify)
                    before = _tree(root)
                    rc, _out, err = _cli(["start", "--unit", "BG0001", "--root", str(root)])
                    self.assertNotEqual(rc, 0)
                    self.assertIn("executable criterion", err)
                    self.assertEqual(_tree(root), before)

    def test_a_second_start_keeps_the_first_base(self) -> None:
        root = _project(self.tmp)
        first = gitutil.git(["rev-parse", "HEAD"], root).stdout.decode().strip()
        self.assertEqual(_cli(["start", "--unit", "BG0001", "--root", str(root)])[0], 0)
        (root / "src" / "app.py").write_text("fixed\n", encoding="utf-8")
        later = _commit(root, "fix: the app")
        self.assertNotEqual(first, later)
        rc, _out, err = _cli(["start", "--unit", "BG0001", "--root", str(root)])
        self.assertEqual(rc, 0, err)
        self.assertIn(f"> **Small-change:** {first}", _bug(root))
        self.assertNotIn(later, _bug(root))

    def test_a_base_that_already_holds_the_change_is_refused(self) -> None:
        root = _project(self.tmp)
        base = gitutil.git(["rev-parse", "HEAD"], root).stdout.decode().strip()
        (root / "src" / "app.py").write_text("fixed\n", encoding="utf-8")
        _commit(root, "fix: the app")
        before = _tree(root)
        rc, _out, err = _cli(["start", "--unit", "BG0001", "--root", str(root)])
        self.assertNotEqual(rc, 0)
        self.assertIn("--base <ref>", err)
        self.assertEqual(_tree(root), before)
        # positive control: naming the commit before the fix starts it from there
        rc, _out, err = _cli(["start", "--unit", "BG0001", "--base", base, "--root", str(root)])
        self.assertEqual(rc, 0, err)
        self.assertIn(f"> **Small-change:** {base}", _bug(root))

    def _started(self) -> Path:
        root = _project(self.tmp)
        self.assertEqual(_cli(["start", "--unit", "BG0001", "--root", str(root)])[0], 0)
        return root

    def test_base_replaces_an_old_base_past_an_undeclared_change(self) -> None:
        root = self._started()
        (root / "src" / "c.py").write_text("c\n", encoding="utf-8")
        head = _commit(root, "feat: an unrelated file")
        rc, _out, err = _cli(["start", "--unit", "BG0001", "--root", str(root)])
        self.assertNotEqual(rc, 0)  # positive control: the old base does see src/c.py
        self.assertIn("outgrew-declaration", err)
        rc, _out, err = _cli(["start", "--unit", "BG0001", "--base", "HEAD", "--root", str(root)])
        self.assertEqual(rc, 0, err)
        self.assertIn(f"> **Small-change:** {head}", _bug(root))

    def test_a_first_base_whose_diff_does_not_fit_is_refused_and_not_recorded(self) -> None:
        root = _project(self.tmp)
        base = gitutil.git(["rev-parse", "HEAD"], root).stdout.decode().strip()
        (root / "src" / "c.py").write_text("c\n", encoding="utf-8")
        _commit(root, "feat: an unrelated file")
        before = _tree(root)
        rc, _out, err = _cli(["start", "--unit", "BG0001", "--base", base, "--root", str(root)])
        self.assertNotEqual(rc, 0)
        self.assertIn("src/c.py", err)
        self.assertEqual(_tree(root), before)

    def test_an_uncommitted_fix_is_not_said_to_be_held_by_head(self) -> None:
        root = _project(self.tmp)
        (root / "src" / "app.py").write_text("fixed\n", encoding="utf-8")
        before = _tree(root)
        rc, _out, err = _cli(["start", "--unit", "BG0001", "--root", str(root)])
        self.assertNotEqual(rc, 0)
        self.assertIn("not committed", err)
        self.assertIn("--base HEAD", err)
        self.assertNotIn("HEAD holds the change", err)
        self.assertEqual(_tree(root), before)
        rc, _out, err = _cli(["start", "--unit", "BG0001", "--base", "HEAD", "--root", str(root)])
        self.assertEqual(rc, 0, err)

    def test_only_a_story_or_a_bug_is_started(self) -> None:
        root = _project(self.tmp)
        rfcs = root / "sdlc-studio" / "rfcs"
        rfcs.mkdir(parents=True)
        (rfcs / "RFC0001-an-idea.md").write_text(
            "# RFC0001: an idea\n\n> **Status:** Draft\n> **Affects:** src/app.py\n",
            encoding="utf-8")
        rc, _out, err = _cli(["start", "--unit", "RFC0001", "--root", str(root)])
        self.assertNotEqual(rc, 0)
        self.assertIn("only a story or a bug", err)

    def test_a_finished_unit_is_not_started_again(self) -> None:
        root = _project(self.tmp)
        path = root / "sdlc-studio" / "bugs" / "BG0001-a-small-fix.md"
        path.write_text(path.read_text().replace("Status:** Open", "Status:** Fixed"),
                        encoding="utf-8")
        before = _tree(root)
        rc, _out, err = _cli(["start", "--unit", "BG0001", "--root", str(root)])
        self.assertNotEqual(rc, 0)
        self.assertIn("finished", err)
        self.assertEqual(_tree(root), before)

    def test_start_needs_a_git_tree(self) -> None:
        root = Path(self.tmp)
        (root / "sdlc-studio" / "bugs").mkdir(parents=True)
        (root / "src").mkdir()
        (root / "src" / "app.py").write_text("broken\n", encoding="utf-8")
        (root / "sdlc-studio" / "bugs" / "BG0001-a-small-fix.md").write_text(
            _unit("bug", "BG0001", "grep -q fixed src/app.py"), encoding="utf-8")
        before = _tree(root)
        rc, _out, err = _cli(["start", "--unit", "BG0001", "--root", str(root)])
        self.assertNotEqual(rc, 0)
        self.assertIn("git tree", err)
        self.assertEqual(_tree(root), before)

    def test_a_base_must_resolve_and_be_an_ancestor_of_head(self) -> None:
        root = _project(self.tmp)
        gitutil.git(["checkout", "-q", "-b", "side"], root)
        (root / "src" / "side.py").write_text("s\n", encoding="utf-8")
        side = _commit(root, "feat: a side commit")
        gitutil.git(["checkout", "-q", "main"], root)
        before = _tree(root)
        for ref, said in (("no-such-ref", "does not resolve"), (side, "not an ancestor")):
            with self.subTest(ref=ref):
                rc, _out, err = _cli(["start", "--unit", "BG0001", "--base", ref,
                                      "--root", str(root)])
                self.assertNotEqual(rc, 0)
                self.assertIn(said, err)
                self.assertEqual(_tree(root), before)

    def test_start_says_when_no_protected_surface_is_configured(self) -> None:
        root = _project(self.tmp)
        rc, out, _err = _cli(["start", "--unit", "BG0001", "--root", str(root)])
        self.assertEqual(rc, 0)
        self.assertIn("no protected surfaces are configured", out)


if __name__ == "__main__":
    unittest.main()
