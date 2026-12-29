"""US1093: `sprint.py lane brief` hands a fresh builder agent everything it needs for one unit.

The brief carries the unit's Affects, one path per line, and a commit step that stages exactly
those paths; the author self-check `critic.author_self_check` prints, verbatim but for its record
line, which names the hand-in files instead (US1120); the hand-in files and the command that runs
the unit's criteria; and the engineering seat card's
work render to adopt. The toolchain runbook's delivery table builds each unit that way: a fresh
agent per unit (a fresh session where the harness has no subagents), waited on by its completion
notification and accepted back through `sprint.py lane return`.

The brief tests drive `sprint.py lane brief` in-process against a throwaway project with an
open run; the runbook test reads THIS repository's shipped runbook, as the criterion names it.
"""
# test-census-subject: .claude/skills/sdlc-studio/scripts/sprint.py
from __future__ import annotations

import contextlib
import importlib
import io
import json
import os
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

critic = loader.load_script("critic")
persona_resolve = loader.load_script("persona_resolve")
sprint = loader.load_script("sprint")
from lib import lanes, run_state, sdlc_md  # noqa: E402

# parents: [0] tests [1] scripts [2] the shipped skill.
SKILL = Path(__file__).resolve().parents[2]
BATCH = ("US0101", "US0102")
# A parenthetical note and a test file and a fragment among the paths: the note is stripped only
# by `affects_files`, and the test file and fragment give the self-check something to name.
AFFECTS = {"US0101": "src/other.py, tests/test_other.py",
           "US0102": "src/app.py (new), tests/test_app.py, changelog.d/US0102.md"}
#: A project engineering seat with its work render and the review render's three sections, the
#: floor the persona standard holds a seat card to before it frames any brief.
PROJECT_SEAT = ("<!-- role: engineering -->\n# Ola - the project's engineer\n\n"
                "## How They Work *(work render)*\n\nSmall diffs, test first.\n"
                "\n## Lens\n\nx\n\n## Pushes Back When\n\nx\n\n## Shadow\n\nx\n")


def _live(name: str):
    """The module the command resolves at call time. Another test module may re-register a
    sibling in `sys.modules`, so a patch on the object loaded here would miss the command."""
    return sys.modules.get(name) or importlib.import_module(name)


def _story(root: Path, uid: str, affects: str | None) -> None:
    d = root / "sdlc-studio" / "stories"
    d.mkdir(parents=True, exist_ok=True)
    field = f"> **Affects:** {affects}\n" if affects is not None else ""
    (d / f"{uid}-x.md").write_text(
        f"# {uid}: x\n\n> **Status:** Ready\n{field}> **Points:** 2\n\n"
        "## Acceptance Criteria\n\n### AC1: it holds\n\n- **Verify:** file src/app.py\n",
        encoding="utf-8")


def _project(d: str, affects: dict[str, str | None] | None = None) -> Path:
    """Two groomed Ready stories and an open run whose batch holds both."""
    root = Path(d) / "repo"
    (root / "src").mkdir(parents=True)
    (root / "src" / "app.py").write_text("x = 1\n", encoding="utf-8")
    for uid in BATCH:
        _story(root, uid, (affects or AFFECTS).get(uid))
    run_state.open_run(root, batch=list(BATCH), goal="g")
    return root


def _brief(root: Path, uid: str) -> str:
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        rc = sprint.main(["lane", "brief", "--units", uid, "--root", str(root)])
    if rc != 0:
        raise AssertionError(f"lane brief refused ({rc}): {err.getvalue()}")
    return out.getvalue()


def _goal_line(text: str) -> str:
    """The goal line of a brief: its first line says it is in the block below, the rule follows,
    then the fence that holds it."""
    lines = text.splitlines()
    assert lines[0] == "Sprint goal: in the fenced block below.", lines[0]
    assert lines[2].startswith("```external-text ") and lines[4] == "```", lines[2:5]
    return lines[3]


def _unit_text(root: Path, uid: str) -> str:
    return (root / "sdlc-studio" / "stories" / f"{uid}-x.md").read_text(encoding="utf-8")


def _listed_affects(out: str) -> list[str]:
    """The paths under the brief's one Affects heading, one per indented line."""
    lines = out.splitlines()
    heads = [i for i, ln in enumerate(lines) if re.fullmatch(r"Affects \(\d+\):", ln)]
    if len(heads) != 1:
        raise AssertionError(f"expected one Affects heading, found {len(heads)}:\n{out}")
    listed = []
    for ln in lines[heads[0] + 1:]:
        if not ln.startswith("  "):
            break
        listed.append(ln.strip())
    return listed


class _Isolated(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        transcripts = Path(self._tmp.name) / "transcripts"
        transcripts.mkdir()
        env = unittest.mock.patch.dict(os.environ,
                                       {run_state.TRANSCRIPTS_ENV: str(transcripts)})
        env.start()
        self.addCleanup(env.stop)


def _review_brief(root: Path, uid: str) -> str:
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        rc = critic.main(["brief", "--unit", uid, "--seat", "qa", "--root", str(root)])
    if rc != 0:
        raise AssertionError(f"critic brief refused ({rc}): {err.getvalue()}")
    return out.getvalue()


def _build_map(root: Path, importers: int) -> None:
    """A repo map in which `src/app.py` has `importers` callers, so its blast note fills the
    300-token cap when there are enough of them."""
    repo_map = loader.load_script("repo_map")
    (root / "tests").mkdir(exist_ok=True)
    for i in range(importers):
        (root / "src" / f"mod_{i:02d}_long_module_name.py").write_text(
            "import app\n", encoding="utf-8")
    with contextlib.redirect_stdout(io.StringIO()):
        if repo_map.main(["build", "--root", str(root)]) != 0:
            raise AssertionError("the fixture's repo map did not build")


class BuilderBriefTests(_Isolated):

    def test_the_brief_names_the_affects_and_stages_only_them(self) -> None:
        """AC1. MUTANTS: the Affects popped from the brief before rendering, as `lane_dispatch`
        did, so no Affects list is printed; the raw field split on commas, which keeps the
        `(new)` note on a path; `git add -A` or `git commit -a` in the commit step, which sweeps
        a concurrent lane's files into this unit's commit; the batch's first unit named for the
        commit subject rather than the one briefed."""
        root = _project(self._tmp.name)
        out = _brief(root, "US0102")
        declared = sdlc_md.affects_files(_unit_text(root, "US0102"))
        self.assertEqual(["src/app.py", "tests/test_app.py", "changelog.d/US0102.md"],
                         declared, "premise: the note is stripped by the shared parser")
        self.assertEqual(declared, _listed_affects(out))
        lines = out.splitlines()
        # the paths are project text, in the fence, so no command is printed for them
        self.assertEqual([], [ln for ln in lines if ln.strip().startswith("git add")], out)
        adds = [i for i, ln in enumerate(lines) if "writing `git add --` yourself" in ln]
        self.assertEqual(1, len(adds), f"expected one staging step:\n{out}")
        [paths] = [ln for ln in lines if ln.startswith("Paths to stage, shell-quoted: ")]
        self.assertEqual(declared, shlex.split(paths.removeprefix("Paths to stage, shell-quoted: ")))
        self.assertIn("US0102", lines[adds[0]], "the commit step names the unit")
        self.assertIn("commit subject", lines[adds[0]])
        self.assertNotIn("US0101", lines[adds[0]])
        for sweep in ("git add -A", "git add .", "git commit -a", "git add --all"):
            self.assertNotIn(sweep, out)

    def test_a_unit_with_no_affects_is_told_so_and_stages_nothing(self) -> None:
        """MUTANT: an empty Affects rendered as an empty list and a bare `git add --`, which
        stages nothing and reads as a step done."""
        root = _project(self._tmp.name, {"US0101": "src/other.py", "US0102": None})
        out = _brief(root, "US0102")
        self.assertEqual([], sdlc_md.affects_files(_unit_text(root, "US0102")), "premise")
        self.assertIn("Affects: NONE DECLARED", out)
        self.assertNotIn("git add", out)
        self.assertIn("declares no Affects, so there is no path to stage", out)

    def test_the_brief_carries_the_self_check_and_the_commands_for_this_unit(self) -> None:
        """AC2. MUTANTS: the self-check steps retyped in sprint.py, so the brief keeps them when
        `author_self_check` changes; the self-check left out; either command carrying another
        unit's id (the batch's first, US0101); a command printed before the self-check."""
        root = _project(self._tmp.name)
        real = critic.author_self_check(root, "US0102")
        out = _brief(root, "US0102")
        # Verbatim but for the hand-in rewrite: US1120 hands the record to `sprint lane land`.
        after = 0
        for ln in (ln for ln in sprint._hand_in_self_check(real, "US0102").splitlines()
                   if "do not record them yourself" not in ln):
            after = out.index(ln, after) + len(ln)
        self.assertNotIn("self-check record", out)
        record = "sdlc-studio/.local/lane/US0102-claims.json"
        verify = "verify_ac.py run --id US0102"
        self.assertGreater(out.find(record, after), -1, "the record command after the self-check")
        self.assertGreater(out.find(verify, after), -1, "the verify command after the self-check")
        named = [ln for ln in out[after:].splitlines()
                 if "-claims.json" in ln or "verify_ac.py" in ln]
        self.assertTrue(named and all("US0101" not in ln for ln in named), named)

        page = "```external-text\n   Pages: docs/REPORT.json, docs/self-check record.md\n```"
        self.assertEqual(sprint._hand_in_self_check(page, "US0102"), page, "a page's own name")

        stub = "STUB SELF-CHECK for {unit}\nsecond line of the stub"
        with unittest.mock.patch.object(
                _live("critic"), "author_self_check", lambda _root, unit: stub.format(unit=unit)):
            changed = _brief(root, "US0102")
        self.assertIn(stub.format(unit="US0102"), changed, "the brief follows the replacement")
        self.assertNotIn(real, changed)
        after = changed.index("second line of the stub")
        self.assertGreater(changed.find(record, after), -1)
        self.assertGreater(changed.find(verify, after), -1)

    def test_the_brief_names_the_engineering_seats_work_render(self) -> None:
        """AC3. MUTANTS: the shipped default's path hard-coded, which shadows the project's own
        seat; the review render named."""
        root = _project(self._tmp.name)
        shipped = persona_resolve.resolve_card(root, "engineering", render="build")
        self.assertEqual(SKILL / "templates" / "personas" / "amigos" / "engineering.md",
                         shipped, "premise: with no project card the shipped default resolves")
        self.assertEqual([str(shipped)], self._seat_paths(_brief(root, "US0101")))

        seats = root / "sdlc-studio" / "personas" / "seats"
        seats.mkdir(parents=True)
        (seats / "ola.md").write_text(PROJECT_SEAT, encoding="utf-8")
        own = persona_resolve.resolve_card(root, "engineering", render="build")
        self.assertEqual(seats / "ola.md", own, "premise: the project card resolves")
        out = _brief(root, "US0101")
        self.assertEqual([str(own)], self._seat_paths(out))
        self.assertNotIn(str(shipped), out)

    def test_a_project_with_no_engineering_card_is_told_so(self) -> None:
        """MUTANT: no seat line when nothing resolves, which reads the same as a brief that
        never looked."""
        root = _project(self._tmp.name)
        with unittest.mock.patch.object(_live("persona_resolve"), "resolve_card",
                                        lambda *a, **k: None):
            out = _brief(root, "US0101")
        self.assertIn("Seat: no engineering seat card resolves", out)

    def test_a_one_unit_schema3_batch_briefed_by_its_hyphenated_id_has_no_seam(self) -> None:
        """BG1302's recorded steps: a schema-3 run opened by `sprint plan --worklist --write`
        holds the id without its hyphen, and the brief asked for by the id as written paired
        the unit with itself."""
        uid = "US-01M6XQJF"
        root = Path(self._tmp.name) / "repo"
        (root / "src").mkdir(parents=True)
        (root / "src" / "app.py").write_text("x = 1\n", encoding="utf-8")
        (root / "sdlc-studio").mkdir()
        (root / "sdlc-studio" / ".config.yaml").write_text("schema_version: 3\n",
                                                           encoding="utf-8")
        _story(root, uid, "src/app.py")
        (root / "w.txt").write_text(uid + "\n", encoding="utf-8")
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            planned = sprint.main(["plan", "--worklist", str(root / "w.txt"), "--write",
                                   "--no-fetch", "--root", str(root)])
            self.assertEqual(0, planned, err.getvalue())
            self.assertEqual(["US01M6XQJF"], run_state.read(root)["batch"])
            out.truncate(0)
            out.seek(0)
            rc = sprint.main(["lane", "brief", "--units", uid, "--format", "json",
                              "--root", str(root)])
        self.assertEqual(0, rc, err.getvalue())
        printed = json.loads(out.getvalue())
        self.assertEqual([], printed["project_text"]["seams"])
        self.assertEqual([[]], [b["project_text"]["seams"] for b in printed["briefs"]])
        self.assertNotIn("Seam with", _brief(root, uid))

    def test_the_brief_lists_the_surfaces_rulings_and_results_the_record_accepts(self) -> None:
        """BG1512 AC2. MUTANTS: the list left out, or a surface, ruling or result named only in
        passing; the values retyped in sprint.py, so the list keeps a value the record stops
        accepting (the patched constants below); a page or a code file of the Affects listed
        when the record would refuse it, or a page it would accept left off."""
        affects = "src/app.py, tests/test_app.py, docs/guide.md, changelog.d/US0102.md"
        root = _project(self._tmp.name, {"US0101": "src/other.py", "US0102": affects})

        def listed(out: str) -> str:
            lines = [ln for ln in out.splitlines() if "The values the record accepts" in ln]
            self.assertEqual(1, len(lines), out)
            return lines[0]

        line = listed(_brief(root, "US0102"))
        live = _live("critic")
        required, optional = live.claim_surfaces(sdlc_md.affects_files(_unit_text(root, "US0102")))
        self.assertEqual(["commit message", "changelog.d/US0102.md"], required, "premise")
        self.assertEqual([*live.CLAIM_SURFACES, "docs/guide.md"], optional, "premise")
        # the fragment and the page are project text: the line points at the block that gives them
        named = [required[0], *live.CLAIM_SURFACES,
                 "each changelog fragment and page in the block below, by its path"]
        self.assertIn("surface: " + "; ".join(named) + ";", line)
        out = _brief(root, "US0102")
        self.assertIn("\nChangelog fragments: changelog.d/US0102.md\n", out)
        self.assertIn("\nPages: docs/guide.md\n", out)
        self.assertIn("ruling: TRUE, FALSE, UNVERIFIABLE,", line)
        self.assertIn("result: killed, survived", line)
        self.assertNotIn("src/app.py", line)
        # a test file is no claim surface; it is named only as where a mutant's test lives
        self.assertNotIn("tests/test_app.py", line.split("; ruling:")[0])
        with unittest.mock.patch.object(live, "MUTANT_RESULTS", ("killed", "survived", "x")), \
                unittest.mock.patch.object(live, "CLAIM_RULINGS", ("TRUE", "MAYBE")):
            drifted = listed(_brief(root, "US0102"))
        self.assertIn("result: killed, survived, x", drifted)
        self.assertIn("ruling: TRUE, MAYBE,", drifted)

    def test_the_hand_in_line_names_the_accepted_rulings_and_test_files(self) -> None:
        """The hand-in line says a ruling is one of the accepted values, written bare, and that
        each mutant's test is a `path::name` in one of the unit's Affects test files, named."""
        affects = "src/app.py, tests/test_app.py, tests/test_more.py, changelog.d/US0102.md"
        root = _project(self._tmp.name, {"US0101": "src/other.py", "US0102": affects})

        def hand_in(out: str) -> str:
            lines = [ln for ln in out.splitlines() if "The values the record accepts" in ln]
            self.assertEqual(1, len(lines), out)
            return lines[0]

        out = _brief(root, "US0102")
        line = hand_in(out)
        self.assertIn("ruling: TRUE, FALSE, UNVERIFIABLE, bare, the evidence in the claim", line)
        self.assertIn("each mutant's test: a `path::name` in one of the unit's Affects test "
                      "files, the test files in the block below", line)
        self.assertIn("\nTest files: tests/test_app.py, tests/test_more.py\n", out)
        self.assertNotIn("src/app.py", line)
        # a unit whose Affects declares no test file is given no test-file rule
        line = hand_in(_brief(root, "US0101"))
        self.assertNotIn("path::name", line)
        self.assertIn("ruling: TRUE, FALSE, UNVERIFIABLE, bare", line)

    def _repo_and_worktree(self) -> tuple[Path, Path]:
        """The project committed on `main`, and a linked worktree on its own branch at main."""
        root = _project(self._tmp.name)
        gitutil.git(["init", "-q", "-b", "main"], root)
        gitutil.git(["add", "-A"], root)
        gitutil.git(["commit", "-q", "-m", "base"], root)
        wt = Path(self._tmp.name) / "wt"
        gitutil.git(["worktree", "add", "-q", "-b", "lane", str(wt), "main"], root)
        return root, wt

    def _brief_in(self, where: Path, uid: str = "US0102") -> tuple[str, list[str]]:
        """`lane brief` run in `where` with git confined to the fixture: (stdout, stderr lines)."""
        out, err = io.StringIO(), io.StringIO()
        with unittest.mock.patch.dict(os.environ, gitutil.git_env(), clear=True), \
                contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            rc = sprint.main(["lane", "brief", "--units", uid, "--root", str(where)])
        self.assertEqual(0, rc, err.getvalue())
        return out.getvalue(), err.getvalue().splitlines()

    @staticmethod
    def _short(where: Path, ref: str) -> str:
        return gitutil.git(["rev-parse", "--short", ref], where, text=True).stdout.strip()

    def test_a_worktree_behind_the_roots_branch_is_warned_with_the_fast_forward(self) -> None:
        root, wt = self._repo_and_worktree()
        story = root / "sdlc-studio" / "stories" / "US0102-x.md"
        story.write_text(story.read_text(encoding="utf-8")
                         + "\n### AC2: it holds again\n\n- **Verify:** file src/app.py\n",
                         encoding="utf-8")
        gitutil.git(["commit", "-q", "-am", "groom US0102"], root)
        out, err = self._brief_in(wt)
        self.assertNotIn("AC2", out)                     # the stale copy is what was briefed
        warned = [ln for ln in err if ln.startswith("WARNING") and "--ff-only" in ln]
        self.assertEqual(1, len(warned), err)
        # the branch's name is project text, so the warning gives the commit
        tip = self._short(root, "main")
        self.assertIn(f"this worktree's HEAD {self._short(wt, 'HEAD')} is not a descendant of "
                      f"{tip}, the main worktree's tip", warned[0])
        self.assertIn(f"`git merge --ff-only {tip}`", warned[0])
        self.assertNotEqual(self._short(wt, "HEAD"), self._short(root, "main"), "premise")
        # the fast-forward it names brings the unit up to date, and the warning goes
        gitutil.git(["merge", "--ff-only", "-q", "main"], wt)
        out, err = self._brief_in(wt)
        self.assertIn("AC2", out)
        self.assertFalse([ln for ln in err if "--ff-only" in ln], err)

    def test_an_up_to_date_worktree_and_the_root_are_not_warned(self) -> None:
        root, wt = self._repo_and_worktree()
        at_tip, err = self._brief_in(wt)
        self.assertFalse([ln for ln in err if "--ff-only" in ln], err)
        here, err = self._brief_in(root)
        self.assertFalse([ln for ln in err if "--ff-only" in ln], err)
        self.assertEqual(here.replace(str(root), "<top>"), at_tip.replace(str(wt), "<top>"))
        # ahead of the tip is not behind it
        (wt / "src" / "app.py").write_text("x = 2\n", encoding="utf-8")
        gitutil.git(["commit", "-q", "-am", "the lane's own work"], wt)
        _out, err = self._brief_in(wt)
        self.assertFalse([ln for ln in err if "--ff-only" in ln], err)
        # the root itself, behind nothing, even with its branch moved past the worktree
        (root / "src" / "app.py").write_text("x = 3\n", encoding="utf-8")
        gitutil.git(["commit", "-q", "-am", "main moves"], root)
        _out, err = self._brief_in(root)
        self.assertFalse([ln for ln in err if "--ff-only" in ln], err)
        # a main worktree on no branch names no branch to fast-forward to
        gitutil.git(["checkout", "-q", "--detach"], root)
        _out, err = self._brief_in(wt)
        self.assertFalse([ln for ln in err if "--ff-only" in ln], err)

    @staticmethod
    def _obligation_rows(out: str) -> list[str]:
        lines = out.splitlines()
        rows = []
        for ln in lines[lines.index("Obligations on this lane:") + 1:]:
            if not ln.startswith("  - "):
                break
            rows.append(ln[4:])
        return rows

    def _committed(self, branch: str) -> Path:
        """The project committed on `branch`, a trunk that need not be called main."""
        root = _project(self._tmp.name)
        gitutil.git(["init", "-q", "-b", branch], root)
        gitutil.git(["add", "-A"], root)
        gitutil.git(["commit", "-q", "-m", "base"], root)
        return root

    def test_the_landing_obligation_names_lane_land_and_no_branch(self) -> None:
        root = self._committed("trunk")
        out, _err = self._brief_in(root)
        rows = self._obligation_rows(out)
        landing = [r for r in rows if "sprint lane land" in r and not r.startswith("QUESTION:")]
        self.assertEqual(1, len(landing), rows)
        self.assertIn("The lane is landed by `sprint lane land` onto the root's branch: open no "
                      "PR and push no branch", landing[0])
        for row in rows:                       # no obligation names a trunk or a fast-forward
            self.assertNotRegex(row, r"\bmain\b")
            self.assertNotIn("fast-forward", row.lower())
        # beside the brief's own instruction to leave the commit to the landing
        self.assertIn("Do not commit and do not record the self-check", out)

    def test_a_main_checkout_lane_is_told_the_orchestrator_commits_it(self) -> None:
        """A unit declaring `Isolation: home` is built in the main checkout, which `lane land`
        refuses, so its landing obligation agrees with its stage line: the orchestrator commits
        it onto the root's branch, with no PR, no pushed branch and the pr-required exception."""
        root = _project(self._tmp.name)
        story = root / "sdlc-studio" / "stories" / "US0102-x.md"
        story.write_text(story.read_text(encoding="utf-8").replace(
            "> **Points:** 2\n", "> **Points:** 2\n> **Isolation:** home\n"), encoding="utf-8")
        out = _brief(root, "US0102")
        rows = self._obligation_rows(out)
        landing = [r for r in rows if "onto the root's branch" in r]
        self.assertEqual([sprint.LANE_HOME_LANDING], landing, rows)
        self.assertIn("the orchestrator commits it onto the root's branch", landing[0])
        self.assertTrue(landing[0].endswith(
            "open no PR and push no branch, unless `release_strategy` is `pr-required`."))
        self.assertNotIn("The lane is landed by `sprint lane land`", out)
        self.assertIn("`sprint lane land` lands only a worktree, so the orchestrator commits", out)
        for row in rows:
            self.assertNotRegex(row, r"\bmain\b")
            self.assertNotIn("fast-forward", row.lower())
        # the control: the same project's worktree lane keeps the landing through `lane land`
        self.assertIn(sprint.LANE_LANDING, self._obligation_rows(_brief(root, "US0101")))

    def test_the_landing_obligation_keeps_the_pr_required_exception(self) -> None:
        out = _brief(_project(self._tmp.name), "US0102")
        landing = [r for r in self._obligation_rows(out)
               if "sprint lane land" in r and not r.startswith("QUESTION:")]
        self.assertEqual(1, len(landing), out)
        self.assertTrue(landing[0].endswith(
            "open no PR and push no branch, unless `release_strategy` is `pr-required`."),
            landing[0])

    def test_the_brief_names_the_fast_forward_step_and_the_base_to_build_on(self) -> None:
        root = self._committed("trunk")
        harness = Path(self._tmp.name) / "harness"      # cut from origin's older commit
        gitutil.git(["worktree", "add", "-q", "--detach", str(harness), "trunk"], root)
        story = root / "sdlc-studio" / "stories" / "US0102-x.md"
        story.write_text(story.read_text(encoding="utf-8") + "\n<!-- groomed -->\n",
                         encoding="utf-8")
        gitutil.git(["commit", "-q", "-am", "groom US0102"], root)
        tip = self._short(root, "trunk")
        step = f"`git merge --ff-only {tip}`"
        for where in (root, harness):                   # printed by the orchestrator or here
            out, _err = self._brief_in(where)
            base = [ln for ln in out.splitlines() if ln.startswith("Base: ")]
            self.assertEqual(1, len(base), out)
            self.assertIn(f"build on commit {tip}, the main worktree's tip", base[0])
            self.assertIn(step, base[0])
            self.assertLess(out.index("Base: "), out.index("Obligations on this lane:"))
        # the step it names puts the harness worktree on the base
        self.assertNotEqual(tip, self._short(harness, "HEAD"), "premise: the worktree is behind")
        gitutil.git(["merge", "--ff-only", "-q", "trunk"], harness)
        self.assertEqual(tip, self._short(harness, "HEAD"))
        # a root on no branch names its commit as the base and the step to it
        gitutil.git(["checkout", "-q", "--detach"], root)
        out, _err = self._brief_in(root)
        self.assertIn(f"Base: build on commit {tip}", out)
        self.assertIn(f"`git merge --ff-only {tip}`", out)

    def test_a_brief_outside_git_names_no_base(self) -> None:
        out = _brief(_project(self._tmp.name), "US0102")
        self.assertNotIn("Base: ", out)

    def _seat_paths(self, out: str) -> list[str]:
        """The card each Seat line names as the work render to adopt."""
        seat = [ln for ln in out.splitlines() if ln.startswith("Seat: ")]
        self.assertEqual(1, len(seat), out)
        self.assertNotIn("review render", seat[0])
        m = re.fullmatch(r"Seat: adopt the work render of the engineering seat card (\S+) - .+",
                         seat[0])
        self.assertIsNotNone(m, seat[0])
        return [m.group(1)]


    def test_the_brief_says_where_a_hand_run_mutant_runs(self) -> None:
        """The lane brief's hand-in instruction for the unit's MUTANTS.json carries critic's
        where-to-run sentence, so a builder runs a mutant the runner cannot run in a worktree,
        never in a copy of the tests alone. Mutant: the sentence put on a line naming
        `self-check record`, which `_hand_in_self_check` replaces, so the brief drops it."""
        root = _project(self._tmp.name)
        out = _brief(root, "US0102")
        mutants = "US0102-mutants.json"
        lines = [ln for ln in out.splitlines()
                 if f"goes in {mutants} as {{mutant, test, result, answer}}" in ln]
        self.assertEqual(1, len(lines), out)
        for want in ("run such a mutant by hand in the lane's own worktree or a detached "
                     "worktree of the repository (`git worktree add --detach`), never in a copy "
                     "of the tests alone",):
            self.assertIn(want, lines[0])
        real = critic.author_self_check(root, "US0102")
        place = real[real.index("run such a mutant by hand"):].split("\n", 1)[0]
        self.assertIn(place, lines[0], "the brief's sentence is not critic's own")
        self.assertNotIn("self-check record", out)

    def _goal(self, root: Path, goal: str | None) -> None:
        run_state.update(root, sprint_goal=goal)

    def test_both_briefs_open_with_the_sprint_goal(self) -> None:
        """AC1 (BG2070: the 200 boundary is pinned by the exact-200 test below). MUTANTS: the goal line moved below the first line of either brief; the goal's
        whitespace left uncollapsed; the cut at 200 characters dropped or its `...` left off; the
        no-goal line dropped from either brief."""
        root = _project(self._tmp.name)
        long_goal = "g" * 150 + " " + "h" * 150
        cases = (("one line", "Agents start sessions from one dashboard",
                  "Sprint goal: Agents start sessions from one dashboard"),
                 ("several lines", "Agents start\n  sessions\n\tfrom one dashboard ",
                  "Sprint goal: Agents start sessions from one dashboard"),
                 ("over 200", long_goal, "Sprint goal: " + ("g" * 150 + " " + "h" * 47)[:197]
                  + "..."),
                 ("none set", None, "Sprint goal: none set for this run"))
        for label, goal, want in cases:
            with self.subTest(case=label):
                self._goal(root, goal)
                for name, text in (("lane", _brief(root, "US0102")),
                                   ("review", _review_brief(root, "US0102"))):
                    first = _goal_line(text)
                    self.assertEqual(want, first, f"{name} brief's goal line")
                    self.assertLessEqual(len(first), len("Sprint goal: ") + 200)
                    self.assertEqual(["Sprint goal: in the fenced block below.", want],
                                     [ln for ln in text.splitlines()
                                      if ln.startswith("Sprint goal:")], name)

    def test_the_goal_and_note_fit_the_brief_byte_ceiling(self) -> None:
        """AC3. MUTANTS: the goal cut at 400 characters; the note's own 300-token cap lifted so
        the brief grows past 1,600 bytes."""
        root = _project(self._tmp.name)
        bare = _brief(root, "US0102")
        # far over the cap, so a cap raised past 200 shows in the size
        self._goal(root, " ".join(["goal"] * 250))
        _build_map(root, 60)
        full = _brief(root, "US0102")
        note = loader.load_script("repo_map").blast_note(root, "US0102")
        self.assertIn(note.rstrip(), full)
        from lib import resume_brief
        self.assertGreater(resume_brief.estimate_tokens(note), 250, "premise: a full note")
        grown = len(full.encode("utf-8")) - len(bare.encode("utf-8"))
        self.assertLessEqual(grown, 1600, f"the goal and note add {grown} bytes")
        self.assertLess(len(full.encode("utf-8")), lanes.BRIEF_MAX_BYTES)


class GoalLineTests(_Isolated):
    """Pins on the goal cut and blast note the goal-line tests above claim to catch."""

    def _goal(self, root: Path, goal: str | None) -> None:
        run_state.update(root, sprint_goal=goal)

    def _grown(self, root: Path, bare: int) -> int:
        return len(_brief(root, "US0102").encode("utf-8")) - bare

    def test_the_cut_is_exactly_200_characters(self) -> None:
        """AC2. MUTANTS: the cut at 199 or 201 characters, or at 200 with no `...`."""
        root = _project(self._tmp.name)
        whole = "a" * 100 + " " + "b" * 99                  # 200 characters
        over = "a" * 100 + " " + "b" * 100                  # 201 characters
        self.assertEqual((200, 201), (len(whole), len(over)))
        for name, make in (("lane", lambda: _brief(root, "US0102")),
                           ("review", lambda: _review_brief(root, "US0102"))):
            self._goal(root, whole)
            self.assertEqual("Sprint goal: " + whole, _goal_line(make()), name)
            self._goal(root, over)
            cut = _goal_line(make())[len("Sprint goal: "):]
            self.assertEqual(200, len(cut), name)
            self.assertEqual(over[:197] + "...", cut, name)

    def test_a_400_cut_breaks_the_byte_ceiling(self) -> None:
        """AC3. MUTANT: the goal cut at 400 characters. A goal and a full note grow the brief
        under 1,300 bytes at the real cut (inside the story's 1,600), and with the cut at 400 they
        do not."""
        root = _project(self._tmp.name)
        bare = len(_brief(root, "US0102").encode("utf-8"))
        self._goal(root, " ".join(["goal"] * 250))
        _build_map(root, 60)
        self.assertLessEqual(self._grown(root, bare), 1300)  # the real cut grows it ~1,207
        # the brief reads the module `lanes` imports, which is not always the loader's copy
        live = sys.modules.get("critic", critic)
        with unittest.mock.patch.object(critic, "GOAL_LINE_MAX", 400), \
                unittest.mock.patch.object(live, "GOAL_LINE_MAX", 400):
            self.assertGreater(self._grown(root, bare), 1300,
                               "a 400 cut passes the byte ceiling")

    def test_a_truncated_blast_note_fails_ac2(self) -> None:
        """AC4. MUTANT: a blast note cut short in either brief. Both briefs must carry the whole
        note `repo_map.blast_note` returns, and a brief built on a cut note does not."""
        root = _project(self._tmp.name)
        _build_map(root, 60)
        repo_map = loader.load_script("repo_map")
        note = repo_map.blast_note(root, "US0102").rstrip()
        for name, make in (("lane", lambda: _brief(root, "US0102")),
                           ("review", lambda: _review_brief(root, "US0102"))):
            self.assertIn(note, make(), name)
            real = repo_map.blast_note
            with unittest.mock.patch.object(
                    sys.modules["repo_map"], "blast_note",
                    lambda r, u, _real=real: _real(r, u)[:len(note) // 2]):
                self.assertNotIn(note, make(), f"{name}: a cut note passes the whole-note check")


#: The rows the deliver table must hold, as (Do, Command, Instead of) cells.
DELIVER_ROWS = (
    ("Build a unit",
     "`sprint.py lane brief --units <id>`, handed to a fresh agent; a harness without "
     "subagents starts a fresh session per unit from the same brief",
     "building it in the orchestrating context"),
    ("Wait for the builder", "its completion notification", "polling its output or sleeping"),
    ("Accept its return", "`sprint.py lane return --units <id>`",
     "reading the builder's diff or transcript into the orchestrating context"),
)


class CommitMessageInvariantTests(_Isolated):
    """BG2046: the brief states the two rules the message-refs lane enforces on a commit message."""

    def test_no_fragment_unit_gets_the_changelog_none_line_and_refs_rule(self):
        with tempfile.TemporaryDirectory() as d:
            root = _project(d)
            out = _brief(root, "US0101")
        self.assertIn("Changelog: none - <reason>", out)
        self.assertIn("`Refs: <id>` trailer per id", out)
        self.assertIn("`Mentions: <id>`", out)

    def test_fragment_unit_is_told_to_stage_its_fragment_instead(self):
        with tempfile.TemporaryDirectory() as d:
            root = _project(d)
            out = _brief(root, "US0102")
        self.assertIn("stage changelog.d/US0102.md", out)
        self.assertNotIn("end the message with the line `Changelog: none", out)
        self.assertIn("`Refs: <id>` trailer per id", out)

    def test_another_units_fragment_in_affects_is_not_the_units_own(self):
        """MUTANT: the fragment test reads any `changelog.d/` path, the shipped fault."""
        with tempfile.TemporaryDirectory() as d:
            root = _project(d, {"US0101": "src/other.py",
                                "US0102": "src/app.py, tests/test_app.py, changelog.d/US0001.md"})
            out = _brief(root, "US0102")
        self.assertIn("Changelog: none - <reason>", out)
        self.assertNotIn("stage changelog.d/US0102.md", out)

    def _message_refs(self, root: Path, staged: list[str], message: str) -> list[str]:
        """What the message-refs check answers for `message` with `staged` in the index."""
        changelog = loader.load_script("changelog")
        (root / "changelog.d").mkdir(exist_ok=True)
        gitutil.git(["init", "-q", "-b", "main"], root)
        for rel in staged:
            path = root / rel
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text("x = 2\n", encoding="utf-8")
        gitutil.git(["add", "--", *staged], root)
        return changelog.required(root, message)

    def test_a_message_the_brief_asks_for_passes_message_refs(self):
        """AC1 by execution: each briefed shape, run through the check the land applies."""
        cases = (
            ("US0101", {"US0101": "src/other.py"}, ["src/other.py"],
             "fix(US0101): x\n\nChangelog: none - no user-visible change\n"),
            ("US0102", {"US0102": "src/app.py, changelog.d/US0001.md"}, ["src/app.py"],
             "fix(US0102): x\n\nChangelog: none - no user-visible change\n"),
            ("US0102", {"US0102": "src/app.py, changelog.d/US0102.md"},
             ["src/app.py", "changelog.d/US0102.md"], "fix(US0102): x\n"),
        )
        for uid, affects, staged, message in cases:
            with self.subTest(uid=uid, affects=affects), tempfile.TemporaryDirectory() as d:
                root = _project(d, {"US0101": "src/other.py", "US0102": "src/app.py", **affects})
                brief = _brief(root, uid)
                self.assertIn(f"stage changelog.d/{uid}.md" if "changelog.d/US0102.md"
                              in affects[uid] else "Changelog: none - <reason>", brief)
                self.assertEqual([], self._message_refs(root, staged, message))

    def test_the_message_the_shipped_fault_asked_for_is_refused(self):
        """The foreign-fragment brief once said to stage a file the unit does not own."""
        with tempfile.TemporaryDirectory() as d:
            root = _project(d)
            faults = self._message_refs(root, ["src/app.py"], "fix(US0102): x\n")
        self.assertTrue(any("changelog.d/US0102.md" in f for f in faults), faults)


class BuilderRunbookTests(unittest.TestCase):

    def test_the_deliver_table_builds_each_unit_in_a_fresh_agent(self) -> None:
        """AC4. MUTANTS: a row missing; a Command cell naming another command; the rule stated as
        prose under the table, which is no row; the build row with no fallback for a harness
        without subagents."""
        text = (SKILL / "reference-sprint-toolchain.md").read_text(encoding="utf-8")
        m = re.search(r"(?ms)^## 3\. Deliver a unit\n(.*?)(?=^## |\Z)", text)
        self.assertIsNotNone(m, "the runbook has no `## 3. Deliver a unit` section")
        tables = list(sdlc_md.iter_tables(m.group(1)))
        self.assertEqual(1, len(tables))
        self.assertEqual(["Do", "Command", "Instead of"], tables[0]["header"])
        rows = [tuple(cells) for _n, cells in tables[0]["rows"]]
        for row in DELIVER_ROWS:
            self.assertIn(row, rows)


class CorrectedClaimTests(unittest.TestCase):
    """US1419: a unit that corrects a claim is briefed with every page that states it."""

    CLAIM = "The gate runs every test on each commit."

    def _fixture(self, d: str) -> Path:
        root = _project(d, {"US0101": "docs/notes.md, src/other.py"})
        seats = root / "sdlc-studio" / "personas" / "seats"
        seats.mkdir(parents=True)
        (seats / "qa.md").write_text(
            "<!-- role: qa -->\n# Sam\n\ncharter\n\n## Lens\n\nx\n\n## Pushes Back When"
            "\n\nx\n\n## Shadow\n\nx\n", encoding="utf-8")
        pages = {
            "docs/notes.md": f"# Notes\n\n{self.CLAIM}\n",
            "docs/guide.md": "# Guide\n\n> Since 2.0 the gate runs **every** nothing.\n\n"
                             f"- {self.CLAIM.lower()}\n",
            "README.md": "Intro. The gate runs every\n> test on each\n  commit, so wait.\n",
            "docs/apart.md": "The gate runs every test\n\non each commit.\n",
            "sdlc-studio/notes.md": f"{self.CLAIM}\n",
        }
        for rel, body in pages.items():
            path = root / rel
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(body, encoding="utf-8")
        for args in (["init", "-q"], ["add", "-A"], ["commit", "-qm", "base"]):
            gitutil.git(args, root)
        return root

    def _briefs(self, root: Path) -> list[str]:
        out = []
        for script, argv in (("sprint.py", ["lane", "brief", "--units", "US0101"]),
                             ("critic.py", ["brief", "--unit", "US0101", "--seat", "qa"])):
            done = subprocess.run(
                [sys.executable, "-B", str(SKILL / "scripts" / script), *argv, "--root",
                 str(root)], capture_output=True, text=True, timeout=200,
                env=gitutil.git_env(), check=False)
            self.assertEqual(0, done.returncode, done.stderr)
            out.append(done.stdout)
        return out

    def test_every_page_that_states_the_claim_is_listed(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            root = self._fixture(d)
            for brief in self._briefs(root):
                self.assertNotIn("Corrected claim", brief)
            story = root / "sdlc-studio" / "stories" / "US0101-x.md"
            story.write_text(story.read_text(encoding="utf-8").replace(
                "> **Points:** 2\n",
                f"> **Points:** 2\n> **Corrects-claim:** {self.CLAIM}\n"), encoding="utf-8")
            outside = " - outside this unit's Affects"
            for brief in self._briefs(root):
                block = brief[brief.index("Corrected claim"):].split("\n")
                self.assertTrue(block[1].startswith("```external-text "), block[1])
                listed = [ln.strip() for ln in block[3:6]]
                self.assertEqual([f"README.md:1{outside}", f"docs/guide.md:5{outside}",
                                  "docs/notes.md:3"], listed)
                self.assertNotIn("docs/apart.md", brief)
                self.assertNotIn("sdlc-studio/notes.md:", brief)

    def test_a_claim_no_page_states_says_so(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            root = self._fixture(d)
            story = root / "sdlc-studio" / "stories" / "US0101-x.md"
            story.write_text(story.read_text(encoding="utf-8").replace(
                "> **Points:** 2\n", "> **Points:** 2\n> **Corrects-claim:** Never said.\n"),
                encoding="utf-8")
            for brief in self._briefs(root):
                self.assertIn("no tracked page states it", brief)


    def test_marks_links_quotes_and_wrapping_do_not_hide_the_claim(self) -> None:
        claim = "Lessons are summarised at the end of each sprint and it's read."
        pages = {
            "a.md": "Lessons are summarised at the end of **each sprint** and it's read.\n",
            "b.md": "Lessons are _summarised_ at the `end` of each sprint and it\u2019s read.\n",
            "c.md": "Lessons are [summarised at\nthe end](x.md#y) of each sprint and it's read.\n",
            "d.md": '"Lessons are summarised at the end of each sprint and it\'s read."\n',
            "e.md": "> *Lessons are summarised at the end of each\n> sprint* and it's "
                    "[read][r].\n",
            "longer.md": "Lessons are summarised at the end of each sprint and it's readable.\n",
            "other.md": "Lessons are summarised at the end of each sprint.\n",
        }
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            for name, body in pages.items():
                (root / name).write_text(body, encoding="utf-8")
            (root / "f.md").write_text("Run `known_issues.py` on each commit, not each "
                                       "committee.\n", encoding="utf-8")
            (root / "g.md").write_text("on each committee\n", encoding="utf-8")
            for args in (["init", "-q"], ["add", "-A"]):
                gitutil.git(args, root)
            for quoted in (claim, f'"{claim}"', f"`{claim}`", claim.replace("each", "**each**")):
                self.assertEqual(sorted({p for p, _ in critic.claim_pages(root, quoted)}),
                                 ["a.md", "b.md", "c.md", "d.md", "e.md"], quoted)
            self.assertEqual(critic.claim_pages(root, "on each commit"), [("f.md", 1)],
                             "whole words only")
            self.assertEqual(critic.claim_pages(root, "known_issues.py on each commit"),
                             [("f.md", 1)], "an underscore inside a word is a letter of it")

class TwoSeatRepairTests(_Isolated):
    """A repair answers every seat that rejected the delivery, not only the last (BG2266)."""

    def _repair(self, root: Path) -> str:
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            rc = sprint.main(["lane", "brief", "--units", "US0101", "--repair",
                              "--root", str(root)])
        self.assertEqual(0, rc, err.getvalue())
        return out.getvalue()

    def _ledger(self, root: Path, *rows: tuple[str, str, str]) -> None:
        """The review ledger two parallel seats leave, as (verdict, reviewer, issues) rows."""
        path = _live("critic").verdicts_path(root)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(
            "# Critic Verdicts\n\n"
            "| Unit | Verdict | Reviewer | Author | Date | Brief | Tier | Source | Issues |\n"
            "| --- | --- | --- | --- | --- | --- | --- | --- | --- |\n"
            + "".join(f"| US0101 | {v} | {who} | builder | 2026-10-01 | - | full | - | {issues} |\n"
                      for v, who, issues in rows), encoding="utf-8")

    def test_both_rejections_are_quoted(self) -> None:
        """Kills: quoting the latest unanswered REJECT alone."""
        root = _project(self._tmp.name)
        self._ledger(root, ("REJECT", "qa-seat", "FINDING-ALPHA"),
                     ("REJECT", "engineering-seat", "FINDING-BETA"))
        out = self._repair(root)
        self.assertIn("FINDING-ALPHA", out)
        self.assertIn("FINDING-BETA", out)

    def test_only_a_reviewers_latest_rejection_is_quoted(self) -> None:
        """Kills: the `same_identity` filter dropped, which quotes each of one reviewer's
        rejections."""
        root = _project(self._tmp.name)
        self._ledger(root, ("REJECT", "qa-seat", "FINDING-ALPHA"),
                     ("REJECT", "qa-seat", "FINDING-BETA"))
        out = self._repair(root)
        self.assertIn("FINDING-BETA", out)
        self.assertNotIn("FINDING-ALPHA", out)

    def test_one_seats_approval_leaves_the_others_rejection_quoted(self) -> None:
        """Kills: stopping at a latest verdict that is an APPROVE, and quoting a REJECT its
        own reviewer has since answered."""
        root = _project(self._tmp.name)
        self._ledger(root, ("REJECT", "qa-seat", "FINDING-ALPHA"),
                     ("REJECT", "engineering-seat", "FINDING-BETA"),
                     ("APPROVE", "engineering-seat", "none"))
        out = self._repair(root)
        self.assertIn("FINDING-ALPHA", out)
        self.assertNotIn("FINDING-BETA", out)


if __name__ == "__main__":
    unittest.main()
