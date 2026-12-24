"""The small-change path is written down once, and every step the runbook names runs.

The runbook's section 0 is parsed and its commands are run in order in a real git fixture, so a
row that names a flag its script does not accept, or a table that drops a step, fails here. The
reference page's list of disqualifiers is compared with the set `small_change.py` publishes, and
`sprint.py plan` names the path for a batch of exactly one unit that passes the check.
"""
from __future__ import annotations

import contextlib
import io
import json
import re
import shlex
import subprocess
import sys
import tempfile
import unittest
import unittest.mock
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gitutil  # noqa: E402
import loader  # noqa: E402

# test-census-subject: .claude/skills/sdlc-studio/scripts/sprint.py
SCRIPTS = Path(__file__).resolve().parent.parent
SKILL = SCRIPTS.parent
sprint = loader.load_script("sprint")
small_change = loader.load_script("small_change")
critic = loader.load_script("critic")

RUNBOOK_HEADING = "## 0. A small change, outside a run"
PAGE_ANCHOR = "{#small-change}"

_FINDING = {
    "type": "bug", "title": "The app says broken", "summary": "The app prints broken.",
    "severity": "Low", "steps": "Run the app.", "fix": "Print fixed.",
    "reach": ["src/app.py"], "invariant": "The app prints fixed.",
    "affects": "src/app.py, tests/test_app.py", "points": 1,
    "acs": ["The app says fixed"], "verify": ["shell python3 tests/test_app.py"],
}
_TEST_APP = "import sys\nsys.exit(0 if 'fixed' in open('src/app.py').read() else 1)\n"


def _section(text: str, heading_line: str) -> list[str]:
    """The lines under the `##` heading that contains `heading_line`, up to the next `##`."""
    lines = text.splitlines()
    start = next(i for i, ln in enumerate(lines)
                 if ln.startswith("## ") and heading_line in ln)
    end = next((i for i in range(start + 1, len(lines)) if lines[i].startswith("## ")),
               len(lines))
    return lines[start + 1:end]


def _runbook_rows() -> list[tuple[str, str]]:
    """(do, command) for each row of the runbook's small-change table, in order."""
    text = (SKILL / "reference-sprint-toolchain.md").read_text(encoding="utf-8")
    rows = []
    for ln in _section(text, RUNBOOK_HEADING[3:]):
        if not ln.startswith("|") or ln.startswith("| ---") or ln.startswith("| Do "):
            continue
        cells = [c.strip() for c in ln.strip().strip("|").split(" | ")]
        command = re.fullmatch(r"`(.+)`", cells[1])
        assert command, f"the command cell of {cells[0]!r} is not one code span"
        rows.append((cells[0], command.group(1)))
    return rows


def _page_disqualifiers() -> set[str]:
    """The reasons the page names: each is a `key` followed by its meaning in brackets."""
    text = (SKILL / "reference-sprint.md").read_text(encoding="utf-8")
    return set(re.findall(r"`([a-z]+(?:-[a-z]+)+)` \(", " ".join(_section(text, PAGE_ANCHOR))))


class SmallChangeRunbookTests(unittest.TestCase):

    # ----- AC1 ---------------------------------------------------------------------------

    def _run(self, root: Path, script: str, *args: str) -> subprocess.CompletedProcess:
        return subprocess.run([sys.executable, "-B", str(SCRIPTS / script), *args,
                               "--root", str(root)],
                              capture_output=True, text=True, check=False, timeout=300)

    def _check(self, root: Path) -> int:
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            return small_change.main(["check", "--unit", "BG0001", "--root", str(root)])

    def _commit(self, root: Path, message: str) -> None:
        gitutil.git(["add", "-A"], root)
        gitutil.git(["commit", "-q", "-m", message], root)

    def _bug_text(self, root: Path) -> str:
        return next((root / "sdlc-studio" / "bugs").glob("BG0001-*.md")).read_text(
            encoding="utf-8")

    def test_the_runbook_table_runs_a_bug_to_fixed_end_to_end(self) -> None:
        """AC1. MUTANTS: the table omits `small_change.py start`, so revert-check has no base
        and the transition refuses; a row names a flag its script does not accept. Each row is
        run exactly as the table prints it, filling only its placeholders."""
        rows = _runbook_rows()
        self.assertGreaterEqual(len(rows), 9, rows)
        with tempfile.TemporaryDirectory() as work:
            outside = Path(work) / "outside"
            outside.mkdir()
            root = gitutil.committed_repo(Path(work) / "repo", {"src/app.py": "broken\n",
                                                                "tests/.keep": "\n"})
            doc = outside / "finding.json"
            doc.write_text(json.dumps(_FINDING), encoding="utf-8")
            fill: dict[str, str] = {"<doc>": str(doc), "<seat>": "engineering",
                                    "<status>": "Fixed", "<severity>": "Low"}
            people = {"--reviewer": "Quinn Reviewer (qa)", "--author": "Dani Okafor (engineering)",
                      "--triaged-by": "Quinn Reviewer; persona; v1"}
            verify_runs = 0
            for do, command in rows:
                tokens = shlex.split(command)
                script, verb = tokens[0], tokens[1]
                if script == "verify_ac.py" and verb == "run":
                    verify_runs += 1
                    if verify_runs == 1:
                        (root / "tests" / "test_app.py").write_text(_TEST_APP, encoding="utf-8")
                        self._commit(root, "test: the app says fixed")
                    else:
                        (root / "src" / "app.py").write_text("fixed\n", encoding="utf-8")
                        self._commit(root, "fix: the app says fixed")
                argv = []
                for i, tok in enumerate(tokens[1:], start=1):
                    if tokens[i - 1] in people and "<" in tok:
                        tok = people[tokens[i - 1]]
                    for key, value in fill.items():
                        tok = tok.replace(key, value)
                    self.assertNotIn("<", tok, f"{do!r}: placeholder {tok!r} has no value")
                    argv.append(tok)
                done = self._run(root, script, *argv)
                said = f"{do}: {command}\n{done.stdout}\n{done.stderr}"
                want = 1 if (script == "verify_ac.py" and verb == "run" and verify_runs == 1) else 0
                self.assertEqual(want, done.returncode, said)
                if script == "file_finding.py":
                    fill["<id>"] = re.search(r"filed (BG\d+)", done.stdout).group(1)
                    self._commit(root, "chore: the bug is filed")
                elif script == "small_change.py" and verb == "start":
                    fill["<base>"] = re.search(r"base ([0-9a-f]{40})", done.stdout).group(1)
                    self._commit(root, "chore: the path is started")
                elif script == "critic.py" and verb == "brief":
                    verdict = re.search(r"(\S+/verdicts/\S+\.txt)", done.stdout).group(1)
                    Path(verdict).parent.mkdir(parents=True, exist_ok=True)
                    Path(verdict).write_text("VERDICT: APPROVE\nISSUES: none\nBLOCKING: none\n",
                                             encoding="utf-8")
                    fill["<verdict>"] = verdict
                    fill["<fingerprint>"] = re.search(r"brief fingerprint: (\w+)",
                                                      done.stderr + done.stdout).group(1)
                    fill["<tier>"] = re.search(r"review tier: (\w+)",
                                               done.stderr + done.stdout).group(1)
            self.assertIn("<id>", fill)
            self.assertRegex(self._bug_text(root), r"\*\*Status:\*\* Fixed")
            verdict = critic.verdict_for(root, fill["<id>"])
            self.assertEqual(critic.APPROVE, verdict["verdict"])
            self.assertTrue(critic.is_independent(verdict))
            # the path wrote no run record and no report
            self.assertFalse((root / "sdlc-studio" / ".local" / "run-state.json").exists())
            self.assertFalse((root / "sdlc-studio" / "reports").exists())
            self._commit(root, "chore: the bug is closed")
            detect = subprocess.run(
                [sys.executable, "-B", str(SCRIPTS / "close_owed.py"), "--root", str(root),
                 "detect"], capture_output=True, text=True, check=False, timeout=300)
            self.assertEqual(0, detect.returncode, detect.stdout + detect.stderr)

    # ----- AC2 ---------------------------------------------------------------------------

    def test_the_page_and_the_command_name_the_same_disqualifiers(self) -> None:
        """AC2. MUTANTS: a disqualifier is added to the command and not to the page, or the
        reverse. Compared both ways, by name."""
        page = _page_disqualifiers()
        command = set(small_change.DISQUALIFIERS)
        self.assertTrue(command, "the command publishes no disqualifiers")
        self.assertEqual(set(), command - page, "the command names what the page omits")
        self.assertEqual(set(), page - command, "the page names what the command does not")
        with unittest.mock.patch.dict(small_change.DISQUALIFIERS, {"invented": "x"}):
            self.assertNotEqual(page, set(small_change.DISQUALIFIERS))

    def test_the_page_states_what_the_path_keeps_and_skips(self) -> None:
        """The sentences the page states about the path, pinned whole."""
        page = " ".join(_section((SKILL / "reference-sprint.md").read_text(encoding="utf-8"),
                                  PAGE_ANCHOR))
        for sentence in (
                "One story or bug that declares one production file can skip the run;",
                "an independent review at the tier derived from the unit's risk band through "
                "`critic.py brief` and `critic.py record`",
                "that criterion shown failing at the base with `verify_ac.py revert-check`",
                "and the terminal transition, which holds both the review and the path's limits.",
                "It skips the run, the goal review, the report, the retro and the signature.",
                "No sprint close runs, so what the review finds is recorded in the verdict "
                "ledger and reaches no lessons pass.",
                "The transition into a delivered terminal re-checks every reason except the four "
                "that name a run; a later move between two (Fixed to Verified or Closed) asks only "
                "the review.",
                "The author's own red run is not enough alone."):
            self.assertIn(sentence, page, sentence)
        runbook = (SKILL / "reference-sprint-toolchain.md").read_text(encoding="utf-8")
        self.assertIn("`revert-check` rewrites the unit's production files in the working tree "
                      "while it runs, then\nrestores them: edit and commit nothing until it "
                      "returns.", runbook)

    def test_a_docs_only_change_is_reported_unmeasured_by_revert_check(self) -> None:
        """The page's docs-only sentence: revert-check reverts no markdown and reports that it
        measured nothing, with its own exit code, rather than passing the unit."""
        with tempfile.TemporaryDirectory() as work:
            root = gitutil.committed_repo(Path(work) / "repo", {"docs/a.md": "old\n"})
            bugs = root / "sdlc-studio" / "bugs"
            bugs.mkdir(parents=True)
            (bugs / "BG0001-docs.md").write_text(
                "# BG0001: docs\n\n> **Status:** Open\n> **Severity:** Low\n"
                "> **Affects:** docs/a.md\n\n## Acceptance Criteria\n\n"
                "- **AC1:** the page says new\n  - **Verify:** grep -q new docs/a.md\n",
                encoding="utf-8")
            self._commit(root, "chore: a docs bug")
            done = self._run(root, "verify_ac.py", "revert-check", "--unit", "BG0001",
                             "--base", "HEAD")
            self.assertEqual(3, done.returncode, done.stdout + done.stderr)
            self.assertIn("REPORTED rather than passed", done.stdout)
            self.assertEqual(0, self._check(root))

    # ----- AC3 ---------------------------------------------------------------------------

    def _unit(self, root: Path, num: int, affects: str) -> None:
        bugs = root / "sdlc-studio" / "bugs"
        bugs.mkdir(parents=True, exist_ok=True)
        for rel in affects.split(", "):
            (root / rel).parent.mkdir(parents=True, exist_ok=True)
            (root / rel).write_text("", encoding="utf-8")
        (bugs / f"BG{num:04d}-b.md").write_text(
            f"# BG{num:04d}: b\n\n> **Status:** Open\n> **Severity:** Medium\n"
            f"> **Affects:** {affects}\n> **Points:** 2\n\n## Acceptance Criteria\n\n"
            "### AC1: it behaves\n\n- **Given** the state\n- **Verify:** shell true\n",
            encoding="utf-8")

    def _plan(self, root: Path) -> tuple[int, str, str]:
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err), \
                unittest.mock.patch.object(sys, "stdin", io.StringIO("")):
            rc = sprint.main(["plan", "--bugs", "Open", "--no-fetch", "--root", str(root)])
        return rc, out.getvalue(), err.getvalue()

    def test_plan_names_the_small_path_for_a_qualifying_single_unit(self) -> None:
        """AC3. MUTANT: plan prints nothing about the path. Controls: a batch of two units, a
        unit the check rules out, and a check that cannot run each print no such line and leave
        the plan's exit code alone."""
        line = ("small-change path: BG0001 passes the small-change check, so it can skip the "
                f"run: {sprint.sdlc_md.script_command('small_change.py')} start --unit BG0001")
        with tempfile.TemporaryDirectory() as work:
            root = Path(work)
            self._unit(root, 1, "src/a.py")
            rc, out, err = self._plan(root)
            self.assertEqual(0, rc, err)
            self.assertIn(line, out)
            self.assertEqual(1, out.count("small_change.py start"))
            with unittest.mock.patch.object(small_change, "disqualifiers",
                                            side_effect=small_change.Refusal("no git")):
                rc, out, err = self._plan(root)
            self.assertEqual(0, rc, err)
            self.assertNotIn("small-change path", out)
            self._unit(root, 2, "src/b.py")
            rc, out, err = self._plan(root)
            self.assertEqual(0, rc, err)
            self.assertNotIn("small-change path", out)
        with tempfile.TemporaryDirectory() as work:
            root = Path(work)
            self._unit(root, 1, "src/a.py, src/b.py")
            rc, out, err = self._plan(root)
            self.assertEqual(0, rc, err)
            self.assertNotIn("small-change path", out)
            self.assertNotEqual(0, self._check(root))


if __name__ == "__main__":
    unittest.main()
