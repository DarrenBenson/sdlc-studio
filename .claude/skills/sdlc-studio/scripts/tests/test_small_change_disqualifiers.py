"""`small_change.py check` names every reason a change does not fit the small-change path, in one
pass and writing nothing, and `start` refuses on the same reasons."""
from __future__ import annotations

import contextlib
import io
import json
import sys
import tempfile
import unittest
import unittest.mock
from pathlib import Path

SCR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(SCR))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import gitutil  # noqa: E402
import loader  # noqa: E402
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

    def test_the_page_says_which_undeclared_files_are_caught(self) -> None:
        """BG2177. MUTANT: the page says every undeclared file rules the change out. Each clause of
        its sentence is run: a test, a document and a workspace file do not, and the brief names
        the first two only from a commit that names the unit, unless another unit it names
        declares them."""
        page = (SCR.parent / "reference-sprint.md").read_text(encoding="utf-8")
        self.assertIn("`outgrew-declaration` (production files outside `Affects` changed since the base). A test "
                      "or a markdown file outside `Affects`, or any file under `sdlc-studio/`, does not rule the "
                      "change out. The review brief names one only when it is outside `sdlc-studio/`, its "
                      "commit's subject or `Refs:` line names the unit, and no other unit that commit names "
                      "declares it. Nothing shows any other, so declare every file you change.", page)
        critic = loader.load_script("critic")
        both, docs = {"tests/test_z.py", "README.md"}, {"README.md"}
        for message, named in (("tidy up", set()), ("fix(BG0009): tidy up", set()),
                               ("fix(BG0001): tidy up", both), ("tidy up\n\nRefs: BG0001", both),
                               ("fix(BG0001, BG0002): tidy up", docs)):
            with self.subTest(message), tempfile.TemporaryDirectory() as d:
                root = _project(d)
                _unit(root, "BG0001", "src/a.py")
                _unit(root, "BG0002", "tests/test_z.py")
                base = self.started(root)
                changed = {*both, "sdlc-studio/prd.md"}
                for name in changed:
                    _write(root, name, "edited\n")
                gitutil.git(["add", "-A"], root)
                gitutil.git(["commit", "-q", "-m", message], root)
                self.assertEqual(self.check(root, "BG0001")[0], 0)
                block = critic._undeclared_block(root, "BG0001", "BG0001", base, ["src/a.py"])
                self.assertEqual(named, {n for n in changed if n in block}, block)

    def started(self, root: Path, uid: str = "BG0001") -> str:
        _commit(root)
        rc, _out, err = _cli(["start", "--unit", uid, "--root", str(root)])
        self.assertEqual(rc, 0, err)
        return gitutil.git(["rev-parse", "HEAD"], root).stdout.decode().strip()

    def test_a_base_missing_from_the_clone_is_a_refusal_not_a_pass(self) -> None:
        root = _project(self.tmp)
        _unit(root, "BG0001", "src/a.py")
        self.started(root)
        path = root / "sdlc-studio" / "bugs" / "BG0001-a-unit.md"
        path.write_text(path.read_text().replace("> **Small-change:** ",
                                                 "> **Small-change:** deadbeef"), encoding="utf-8")
        (root / "src" / "c.py").write_text("edited\n", encoding="utf-8")
        rc, out = self.check(root, "BG0001")
        self.assertNotEqual(rc, 0)
        self.assertIn("not a commit in this clone", out)
        self.assertNotIn("fits the small-change path", out)

    def test_a_rename_onto_a_declared_path_counts_the_old_file_as_changed(self) -> None:
        root = _project(self.tmp)
        _unit(root, "BG0001", "src/new.py")
        self.started(root)
        gitutil.git(["mv", "src/b.py", "src/new.py"], root)
        _commit(root)
        rc, out = self.check(root, "BG0001")
        self.assertNotEqual(rc, 0)
        self.assertIn("src/b.py", out)

    def test_protected_given_as_one_string_is_one_glob_and_a_bad_value_is_refused(self) -> None:
        root = _project(self.tmp, 'small_change:\n  protected: "src/a.py"\n')
        _unit(root, "BG0001", "src/a.py")
        rc, out = self.check(root, "BG0001")
        self.assertNotEqual(rc, 0)
        self.assertIn("matches the protected glob src/a.py", out)
        self.assertNotIn("is empty", out)
        for bad in ("5", "[1, 2]", "{a: b}"):
            with self.subTest(value=bad), tempfile.TemporaryDirectory() as d:
                root = _project(d, f"small_change:\n  protected: {bad}\n")
                _unit(root, "BG0001", "src/a.py")
                rc, out = self.check(root, "BG0001")
                self.assertNotEqual(rc, 0)
                self.assertIn("small_change.protected", out)
                rc, _out, err = _cli(["start", "--unit", "BG0001", "--root", str(root)])
                self.assertNotEqual(rc, 0)
                self.assertIn("small_change.protected", err)

    def test_a_bad_file_limit_is_refused_and_a_larger_one_is_honoured(self) -> None:
        root = _project(self.tmp, "small_change:\n  max_production_files: 2\n")
        _unit(root, "BG0001", "src/a.py, src/b.py")
        self.assertEqual(self.check(root, "BG0001")[0], 0)
        with tempfile.TemporaryDirectory() as d:
            root = _project(d, "small_change:\n  max_production_files: many\n")
            _unit(root, "BG0001", "src/a.py")
            rc, out = self.check(root, "BG0001")
            self.assertNotEqual(rc, 0)
            self.assertIn("small_change.max_production_files", out)

    def test_spaces_non_ascii_and_dot_slash_names_compare_as_declared(self) -> None:
        root = _project(self.tmp, "small_change:\n  max_production_files: 3\n")
        (root / "src" / "a b.py").write_text("x\n", encoding="utf-8")
        (root / "src" / "caf\u00e9.py").write_text("x\n", encoding="utf-8")
        _unit(root, "BG0001", "src/a b.py, src/caf\u00e9.py, ./src/a.py")
        self.started(root)
        for name in ("a b.py", "caf\u00e9.py", "a.py"):
            (root / "src" / name).write_text("edited\n", encoding="utf-8")
        rc, out = self.check(root, "BG0001")
        self.assertEqual(rc, 0, out)
        (root / "src" / "other b.py").write_text("x\n", encoding="utf-8")
        rc, out = self.check(root, "BG0001")
        self.assertNotEqual(rc, 0)
        self.assertIn("src/other b.py", out)

    def test_check_refuses_the_units_start_refuses(self) -> None:
        root = _project(self.tmp)
        _write(root, "sdlc-studio/change-requests/CR0001-a-request.md",
               "# CR0001: a request\n\n> **Status:** Proposed\n> **Affects:** src/a.py\n")
        rc, out = self.check(root, "CR0001")
        self.assertNotEqual(rc, 0)
        self.assertIn("refine.py apply", out)
        _unit(root, "BG0001", "src/a.py")
        path = root / "sdlc-studio" / "bugs" / "BG0001-a-unit.md"
        text = path.read_text()
        path.write_text(text.replace("Status:** Open", "Status:** Fixed"), encoding="utf-8")
        rc, out = self.check(root, "BG0001")
        self.assertNotEqual(rc, 0)
        self.assertIn("finished", out)
        path.write_text(text.replace("  - **Verify:** grep -q fixed src/a.py\n", ""),
                        encoding="utf-8")
        rc, out = self.check(root, "BG0001")
        self.assertNotEqual(rc, 0)
        self.assertIn("executable criterion", out)

    def test_a_started_unit_may_be_finished_when_checked(self) -> None:
        root = _project(self.tmp)
        _unit(root, "BG0001", "src/a.py")
        self.started(root)
        path = root / "sdlc-studio" / "bugs" / "BG0001-a-unit.md"
        path.write_text(path.read_text().replace("Status:** In Progress", "Status:** Fixed"),
                        encoding="utf-8")
        self.assertEqual(self.check(root, "BG0001")[0], 0)

    def test_what_is_read_since_the_base(self) -> None:
        for name, content, fits in (
                ("src/new_untracked.py", "x\n", False), ("src/tests/test_x.py", "x\n", True),
                ("docs/page.md", "x\n", True)):
            with self.subTest(name=name), tempfile.TemporaryDirectory() as d:
                root = _project(d)
                _unit(root, "BG0001", "src/a.py")
                self.started(root)
                _write(root, name, content)
                self.assertEqual(self.check(root, "BG0001")[0] == 0, fits)
                _commit(root)
                self.assertEqual(self.check(root, "BG0001")[0] == 0, fits)

    def test_an_unreadable_run_record_is_a_reason(self) -> None:
        root = _project(self.tmp)
        _unit(root, "BG0001", "src/a.py")
        _write(root, "sdlc-studio/.local/run-state.json", "{not json")
        self.assertTrue(run_state.path(root).exists())
        rc, out = self.check(root, "BG0001")
        self.assertNotEqual(rc, 0)
        self.assertIn("[run-unreadable]", out)

    def test_the_empty_protected_note_is_printed_only_when_nothing_is_configured(self) -> None:
        root = _project(self.tmp)
        _unit(root, "BG0001", "src/a.py")
        self.assertIn("no protected surfaces are configured", self.check(root, "BG0001")[1])
        with tempfile.TemporaryDirectory() as d:
            root = _project(d, "small_change:\n  protected: ['nothing/*']\n")
            _unit(root, "BG0001", "src/a.py")
            self.assertNotIn("no protected surfaces", self.check(root, "BG0001")[1])

    def test_each_changed_name_is_read_whole_even_with_spaces_and_accents(self) -> None:
        root = _project(self.tmp)
        (root / "src" / "other b.py").write_text("x\n", encoding="utf-8")
        (root / "src" / "caf\u00e9.py").write_text("x\n", encoding="utf-8")
        _unit(root, "BG0001", "src/a.py")
        self.started(root)
        for name in ("other b.py", "caf\u00e9.py", "c.py"):
            (root / "src" / name).write_text("edited\n", encoding="utf-8")
        rc, out = self.check(root, "BG0001")
        self.assertNotEqual(rc, 0)
        self.assertIn("src/c.py, src/caf\u00e9.py, src/other b.py changed", out)

    def test_a_diff_git_cannot_read_is_a_refusal_naming_git(self) -> None:
        root = _project(self.tmp)
        _unit(root, "BG0001", "src/a.py")
        self.started(root)
        (root / ".git" / "index").write_bytes(b"not an index")
        rc, out = self.check(root, "BG0001")
        self.assertNotEqual(rc, 0)
        self.assertIn("git diff", out)
        self.assertIn("not read as fitting", out)
        self.assertNotIn("fits the small-change path", out)

    def test_every_spelling_of_a_path_reads_as_one_file(self) -> None:
        spellings = ("src/b.py", "./src/b.py", "src//b.py", "src/x/../b.py")
        for glob in ("src/b*.py", "./src/b.py"):
            for spelled in spellings:
                with self.subTest(glob=glob, declared=spelled), \
                        tempfile.TemporaryDirectory() as d:
                    root = _project(d, f"small_change:\n  protected: ['{glob}']\n")
                    _unit(root, "BG0001", spelled)
                    rc, out = self.check(root, "BG0001")
                    self.assertNotEqual(rc, 0)
                    self.assertIn("[protected-path]", out)
                    rc, _out, err = _cli(["start", "--unit", "BG0001", "--root", str(root)])
                    self.assertNotEqual(rc, 0)
        # positive control: an unprotected file in the same spellings fits
        root = _project(self.tmp, "small_change:\n  protected: ['src/b*.py']\n")
        _unit(root, "BG0001", "./src/a.py")
        self.assertEqual(self.check(root, "BG0001")[0], 0)

    def test_one_file_declared_in_several_spellings_is_one_production_file(self) -> None:
        root = _project(self.tmp)
        _unit(root, "BG0001", "src/a.py, ./src/a.py, src//a.py, src/x/../a.py")
        rc, out = self.check(root, "BG0001")
        self.assertEqual(rc, 0, out)
        _unit(root, "BG0002", "src/a.py, ./src/b.py")  # control: two files are still two
        rc, out = self.check(root, "BG0002")
        self.assertNotEqual(rc, 0)
        self.assertIn("limit is 1", out)

    def test_a_path_that_climbs_out_of_the_repository_is_refused(self) -> None:
        root = _project(self.tmp)
        for declared in ("../outside.py", "src/../../outside.py", "/etc/outside.py"):
            with self.subTest(declared=declared):
                _unit(root, "BG0001", declared)
                rc, out = self.check(root, "BG0001")
                self.assertNotEqual(rc, 0)
                self.assertIn("outside the repository", out)
                rc, _out, err = _cli(["start", "--unit", "BG0001", "--root", str(root)])
                self.assertNotEqual(rc, 0)
                self.assertIn("outside the repository", err)

    def test_a_run_share_is_found_whatever_the_spelling(self) -> None:
        for mine, theirs in (("./src/b.py", "src/b.py"), ("src/b.py", "src/x/../b.py")):
            with self.subTest(mine=mine, theirs=theirs), tempfile.TemporaryDirectory() as d:
                root = _project(d)
                _unit(root, "BG0002", mine)
                _unit(root, "BG0003", theirs)
                run_state.write(root, {"run_id": "RUN-A", "outcome": run_state.RUNNING,
                                       "batch": ["BG0003"]})
                rc, out = self.check(root, "BG0002")
                self.assertNotEqual(rc, 0)
                self.assertIn("run RUN-A holds BG0003, which also declares src/b.py", out)

    def test_start_refuses_a_finished_unit_that_already_carries_a_base(self) -> None:
        root = _project(self.tmp)
        _unit(root, "BG0001", "src/a.py")
        self.started(root)
        path = root / "sdlc-studio" / "bugs" / "BG0001-a-unit.md"
        path.write_text(path.read_text().replace("Status:** In Progress", "Status:** Fixed"),
                        encoding="utf-8")
        before = _tree(root)
        rc, _out, err = _cli(["start", "--unit", "BG0001", "--root", str(root)])
        self.assertNotEqual(rc, 0)
        self.assertIn("finished", err)
        self.assertEqual(_tree(root), before)



class OtherUnitsCommitTests(unittest.TestCase):
    """What `check` counts since the base when other units commit to the same trunk."""

    def setUp(self) -> None:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = _project(tmp.name)
        _unit(self.root, "BG0001", "src/a.py")
        _commit(self.root)
        rc, out, err = _cli(["start", "--unit", "BG0001", "--root", str(self.root)])
        self.assertEqual(0, rc, out + err)
        _write(self.root, "src/a.py", "fixed\n")
        self.land("fix(BG0001): the fix")
        self.fixed = self.git("rev-parse", "HEAD")

    def git(self, *args: str) -> str:
        return gitutil.git(list(args), self.root).stdout.decode().strip()

    def land(self, message: str) -> None:
        self.git("add", "-A")
        self.git("commit", "-q", "-m", message)

    def other(self, message: str, text: str = "other\n") -> None:
        _write(self.root, "src/b.py", text)
        self.land(message)

    def check(self) -> tuple[int, str]:
        rc, out, err = _cli(["check", "--unit", "BG0001", "--root", str(self.root)])
        return rc, out + err

    def counts(self) -> None:
        rc, said = self.check()
        self.assertEqual(1, rc, said)
        self.assertIn("src/b.py changed since the base", said)

    def fits(self) -> None:
        rc, said = self.check()
        self.assertEqual(0, rc, said)

    def back(self) -> None:
        self.git("reset", "-q", "--hard", self.fixed)
        self.git("clean", "-fdq", "src")
        self.fits()

    def test_unattributed_and_uncommitted_changes_still_count(self) -> None:
        """AC1. MUTANTS: a commit naming no unit is left out; an uncommitted edit on top of
        another unit's commit is left out with it; a log git cannot read leaves files out."""
        for message in ("chore: tidy", "docs(CR0009): a request is no unit",
                        "feat: tidy\n\nBG0002 is named in prose only"):
            with self.subTest(message=message):
                self.other(message)
                self.counts()
                self.back()
        theirs = "fix(BG0002): theirs"
        for way, tail in (("edited", ()), ("staged", ("add", "src/b.py"))):
            with self.subTest(way=way):
                self.other(theirs)
                self.fits()
                _write(self.root, "src/b.py", "edited after\n")
                if tail:
                    self.git(*tail)
                    _write(self.root, "src/b.py", "other\n")
                self.counts()
                self.back()
        with self.subTest(way="untracked"):
            _write(self.root, "src/new.py", "new\n")
            self.assertIn("src/new.py changed since the base", self.check()[1])
            self.back()
        with self.subTest(way="an unreadable log"):
            self.other(theirs)
            real = small_change._git_names

            def no_log(root, *args):
                if args[0] == "log":
                    raise small_change.Refusal("git log failed")
                return real(root, *args)

            with unittest.mock.patch.object(small_change, "_git_names", side_effect=no_log):
                self.counts()

    def test_another_units_commit_leaves_the_fix_qualified(self) -> None:
        """AC2, by each spelling of an id in the subject or a `Refs:` trailer. MUTANTS: every
        commit counts, as before; the subject alone is read; one spelling of an id is read."""
        for message in ("fix(BG0002): theirs", "fix(bg-0002): theirs",
                        "feat(US-01M8BJ3BXY): theirs", "feat(US01M8BJ3BXY): theirs",
                        "fix: theirs\n\nwhy\n\nRefs: BG0002, US0003",
                        "fix(BG0002, CR0009): theirs"):
            with self.subTest(message=message):
                self.other(message)
                _write(self.root, "src/new name.py", "new\n")
                self.land(message)
                self.fits()
                self.back()

    def test_a_commit_naming_this_unit_or_none_disqualifies(self) -> None:
        """AC3. MUTANTS: a commit naming this unit among others is left out; a file is left out
        when its newest commit is another unit's; a merge is read by its subject."""
        for message in ("fix(BG0001): more", "fix(BG0002, BG-0001): both",
                        "fix(BG0002): theirs\n\nRefs: BG0001"):
            with self.subTest(message=message):
                self.other(message)
                self.counts()
                self.back()
        for first, second in (("fix(BG0001): ours", "fix(BG0002): theirs"),
                              ("fix(BG0002): theirs", "chore: tidy")):
            with self.subTest(first=first, second=second):
                self.other(first)
                self.other(second, "again\n")
                self.counts()
                self.back()
        with self.subTest(way="a merge"):
            self.git("checkout", "-q", "-b", "side")
            self.other("fix(BG0002): theirs")
            self.git("checkout", "-q", "-")
            self.fits()
            self.git("merge", "-q", "--no-ff", "-m", "fix(BG0002): merge theirs", "side")
            self.counts()


if __name__ == "__main__":
    unittest.main()
