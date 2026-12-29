"""A warning at an APPROVE's accept under `sprint.py drive step` names a resume that resumes.

The accept has recorded the verdict and moved the unit when its WARNING stops the step, so the
`lane accept` the record used to name exits 2 ('a verdict file is recorded once'). The record
names what `sprint.py drive` names at the same stop: the unit's paperwork commit, then the same
step again, which takes up the recorded accept rather than recording it twice. The fixture is
`test_sprint_drive_step`'s; one case wraps the step runner to add a WARNING to a green accept.
"""
# test-census-subject: .claude/skills/sdlc-studio/scripts/lib/drive.py
from __future__ import annotations

import json
import re
import shlex
import subprocess
import sys
import unittest
import unittest.mock
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gitutil
import test_sprint_drive_step as stepped
from lib import drive, lanes, sdlc_md

A, B, C = stepped.A, stepped.B, stepped.C
WARNING = "WARNING the verdict was taken against an earlier Affects scope"


def _warn(real, root, script, *args, **kw):
    done = real(root, script, *args, **kw)
    if args[:2] == ("lane", "accept") and A in args and done.returncode == 0:
        done = subprocess.CompletedProcess(done.args, 0, done.stdout,
                                           done.stderr + WARNING + "\n")
    return done


class _Spied(stepped._StepFixture):  # noqa: SLF001
    """A unit landed by `drive step`, its reviewer's verdict written."""

    def reviewed(self, unit: str = A, builder: str = "a1", by: str = "ra",
                 text: str = stepped.APPROVE) -> Path:
        self.builder(builder, unit, f"{unit} = 2\n")
        rc, out, err = self.step(builder)
        self.assertEqual(0, rc, out + err)
        return self.verdict(unit, text, by=by)

    def accept(self, unit: str, verdict: Path | None, *extra: str, stub=None,
               by: str = "qa-seat") -> tuple[int, str, str, list]:
        """`sprint.py lane accept` in process, each script it runs noted with its limit."""
        calls, real = [], lanes._script  # noqa: SLF001

        def spy(root, script, *args, **kw):
            calls.append((script, args, kw.get("timeout", lanes.COMMIT_TIMEOUT)))
            return (stub or real)(root, script, *args, **kw)

        given = ["--verdict", str(verdict), "--reviewer", by] if verdict else []
        with unittest.mock.patch.object(lanes, "_script", spy):
            rc, out, err = self.run_sprint("lane", "accept", "--unit", unit, *given, *extra)
        return rc, out, err, calls


class TimeoutTests(_Spied):
    """US1378 AC1. MUTANTS: a route that drops the `--timeout`; an outer limit left at
    `COMMIT_TIMEOUT` or the step's own."""

    N = 5000

    def config(self) -> str:
        return "review:\n  author_self_check: block\n  gap_hold: on\n"

    def assert_bounded(self, calls: list, route: str) -> None:
        ran = [c for c in calls if c[0] == "verify_ac.py" or c[1][:2] == ("lane", "return")]
        self.assertTrue(ran, f"{route}: no criteria run was seen")
        for script, args, limit in ran:
            self.assertEqual(str(self.N), args[args.index("--timeout") + 1], (route, script))
            self.assertGreater(limit, self.N, (route, script, args))

    def watch(self, seen: list):
        def wrap(real, root, script, *args, **kw):
            if args[:2] == ("lane", "accept"):
                seen.append((args, kw.get("timeout")))
            return real(root, script, *args, **kw)
        return wrap

    def assert_handed_on(self, seen: list) -> None:
        self.assertEqual(1, len(seen), seen)
        args, limit = seen[0]
        self.assertEqual(str(self.N), args[args.index("--timeout") + 1], args)
        # the accept runs the criteria twice, before the move and in the return
        self.assertGreater(limit, 2 * self.N)

    def test_the_timeout_reaches_the_criteria_run_on_every_route(self) -> None:
        seen: list = []
        self.reviewed()
        rc, out, err = self.run_sprint("drive", "step", "--after", "ra", "--timeout", str(self.N),
                                       wrap=self.watch(seen))
        self.assertEqual(0, rc, out + err)
        self.assert_handed_on(seen)
        # `lane accept` itself, on an APPROVE
        verdict = self.reviewed(B, "b1", "rb")
        rc, out, err, calls = self.accept(B, verdict, "--timeout", str(self.N))
        self.assertEqual(0, rc, out + err)
        self.assert_bounded(calls, "approve")
        # on a REJECT whose findings are all pre-existing, which finishes as an APPROVE does
        verdict = self.reviewed(C, "c1", "rc", "VERDICT: REJECT\nISSUES: [pre-existing] old\n"
                                               "BLOCKING: none\n")
        rc, out, err, calls = self.accept(C, verdict, "--timeout", str(self.N))
        self.assert_bounded(calls, "pre-existing")
        # and the close of a gap hold, with no verdict
        unit = stepped.D
        verdict = self.reviewed(unit, "d1", "rd", "VERDICT: APPROVE\nISSUES: [gap] unpinned\n"
                                                  "BLOCKING: none\n")
        rc, out, err, _calls = self.accept(unit, verdict)
        self.assertEqual(1, rc, out + err)
        (self.root / "src" / "shared.py").write_text("closed = 1\n", encoding="utf-8")
        gitutil.git(["commit", "-q", "-m", f"test({unit}): pin it", "--", "src/shared.py"],
                    self.root)
        rc, out, err, calls = self.accept(unit, None, "--timeout", str(self.N))
        self.assertEqual(0, rc, out + err)
        self.assert_bounded(calls, "gap close")
        # each Verify line keeps its own limit
        self.assertGreaterEqual(lanes.criteria_bound(self.root, A, self.N), self.N)

    def test_the_walk_hands_its_timeout_to_the_accept(self) -> None:
        self.spec({u: {"files": {a[0]: f"{u} = 2\n", f"changelog.d/{u}.md": "x\n"}}
                   for u, a in self.UNITS.items()})
        seen: list = []

        def only_a(real, root, script, *args, **kw):
            done = self.watch(seen)(real, root, script, *args, **kw)
            if args[:2] == ("lane", "accept"):
                done = subprocess.CompletedProcess(done.args, 1, "", "stop here\n")
            return done

        self.UNITS = {A: self.UNITS[A]}
        self.run_sprint("drive", "--harness", "claude", "--timeout", str(self.N), wrap=only_a)
        self.assert_handed_on(seen[:1])


class ResumeTests(_Spied):
    """US1378 AC2. MUTANTS: a second row or a replay refusal on the re-run; a resume of another
    file, or of a diff its brief was not cut over."""

    def _red_once(self) -> None:
        """A's criterion fails on its first run only."""
        story = self.root / f"sdlc-studio/stories/{A}-drive.md"
        flag = self.base / "went-red"
        story.write_text(story.read_text(encoding="utf-8").replace(
            "shell true", f"shell test -e {flag} || {{ touch {flag}; exit 1; }}"),
            encoding="utf-8")
        gitutil.git(["commit", "-qam", "docs: a criterion red once"], self.root)

    def test_a_recorded_approve_resumes_at_the_criteria(self) -> None:
        self._red_once()
        self.reviewed()
        rc, out, err = self.step("ra")
        self.assertEqual(1, rc, out + err)
        self.assertEqual(1, len(self.rows(A)))
        rc, out, err = self.step("ra")
        self.assertEqual(0, rc, out + err)
        self.assertIn("already, so nothing is recorded again", out)
        self.assertEqual(1, len(self.rows(A)), self.rows(A))
        self.assertEqual("Done", self.status_at(A))

        # a transition that stopped, resumed by the same `lane accept`
        verdict = self.reviewed(B, "b1", "rb")
        real = lanes._script  # noqa: SLF001

        def no_move(root, script, *args, **kw):
            if script == "transition.py":
                return subprocess.CompletedProcess(args, 1, "", "refused for the test\n")
            return real(root, script, *args, **kw)

        rc, out, err, _calls = self.accept(B, verdict, stub=no_move)
        self.assertEqual(1, rc, out + err)
        self.assertIn("NOT moved", err)
        rc, out, err, calls = self.accept(B, verdict)
        self.assertEqual(0, rc, out + err)
        self.assertIn("already, so nothing is recorded again", out)
        self.assertNotIn("critic.py", [c[0] for c in calls])
        self.assertEqual(1, len(self.rows(B)), self.rows(B))

    def test_another_file_or_another_diff_is_not_resumed(self) -> None:
        verdict = self.reviewed()

        def red(root, script, *args, **kw):
            if script == "verify_ac.py":
                return subprocess.CompletedProcess(args, 1, "", "red for the test\n")
            return lanes._bounded(  # noqa: SLF001
                [sys.executable, str(lanes.SCRIPTS / script), *args, "--root", str(root)],
                300, cwd=str(root), stdout=subprocess.PIPE, stderr=subprocess.PIPE)

        rc, out, err, _calls = self.accept(A, verdict, stub=red)
        self.assertEqual(1, rc, out + err)
        other = self.base / "other.txt"
        other.write_text(verdict.read_text(encoding="utf-8").replace("none", "none ", 1)
                         .replace("ISSUES: none ", "ISSUES: [new] another"), encoding="utf-8")
        rc, out, err, calls = self.accept(A, other)
        self.assertNotIn("already, so nothing", out + err)
        self.assertIn("critic.py", [c[0] for c in calls])
        rows = len(self.rows(A))
        # under `report` a stale self-check refuses nothing, so the brief's digest alone holds
        (self.root / "sdlc-studio" / ".config.yaml").write_text(
            "review:\n  author_self_check: report\n", encoding="utf-8")
        (self.root / "src" / "a.py").write_text("unreviewed = 1\n", encoding="utf-8")
        rc, out, err, calls = self.accept(A, verdict)
        self.assertNotEqual(0, rc, out + err)
        self.assertNotIn("already, so nothing", out + err)
        self.assertEqual(rows, len(self.rows(A)))


class DriveStepAcceptResumeTests(stepped._StepFixture):  # noqa: SLF001

    def _warned(self) -> tuple[str, str]:
        """A's APPROVE accepted under a WARNING; what its record says is done first, the
        paperwork commit, and the command it resumes with."""
        self.builder("a1", A, "A = 2\n")
        rc, out, err = self.step("a1")
        self.assertEqual(0, rc, out + err)
        self.verdict(A, stepped.APPROVE, by="ra")
        rc, out, err = self.run_sprint("drive", "step", "--after", "ra", wrap=_warn)
        self.assertEqual(1, rc, out + err)
        text = "\n".join(self.record_of(out))
        self.assertIn(f"DRIVE STOPPED: {A} at accept, {drive.WARNED}", text)
        self.assertIn(WARNING, text)
        self.assertEqual(1, len(self.rows(A)), "the APPROVE was not recorded")
        self.assertEqual(self.STATUS, self.status_at(A), "the move was committed past the warning")
        return (re.search(r"^  first: (.+)$", text, re.M).group(1),
                re.search(r"^  resume: (.+)$", text, re.M).group(1))

    def _run(self, part: str) -> tuple[int, str, str]:
        """One command of a resume, as the operator runs it: a `sprint.py` command through its
        entry point, anything else in the shell, in the root."""
        if part.startswith("sprint.py "):
            return self.run_sprint(*shlex.split(part)[1:])
        done = subprocess.run(part, shell=True, cwd=self.root, env=self.env,
                              capture_output=True, text=True, check=False)
        return done.returncode, done.stdout, done.stderr

    def _by_hand(self, step: str) -> None:
        """The paperwork commit as the operator makes it from the printed step: what `git status`
        lists under `sdlc-studio/`, less the other unit's, with the message the step gives."""
        self.assertTrue(step.startswith(f"commit {A}'s paperwork by hand: "), step)
        message = re.search(r'`git commit -m "([^"]+)" --`', step).group(1)
        _rc, listed, _err = self._run("git status --porcelain --no-renames -uall -- sdlc-studio")
        paths = [ln[3:] for ln in listed.splitlines() if B not in ln]
        for part in (["git", "add", "--", *paths], ["git", "commit", "-m", message, "--", *paths]):
            rc, out, err = self._run(shlex.join(part))
            self.assertEqual(0, rc, out + err)

    def test_the_printed_resume_resumes_from_the_recorded_accept(self) -> None:
        step, again = self._warned()
        self._by_hand(step)
        rc, out, err = self._run(again)
        self.assertEqual(0, rc, f"`{again}` failed:\n{out}{err}")
        # the step took up the recorded accept: nothing recorded twice, the paperwork at HEAD,
        # and the step ended as an APPROVE's does, on the wave's next builder prompt
        self.assertEqual(1, len(self.rows(A)), self.rows(A))
        self.assertEqual("Done", self.status_at(A))
        self.assertEqual([], [ln for ln in self.dirty() if A in ln])
        self.assertEqual("done", self.lanes()[sdlc_md.norm_id(A)]["stage"])
        prompt = Path(self.last(out))
        self.assertTrue(prompt.is_file(), out)
        self.assertIn(f"Unit: {B}\n", prompt.read_text(encoding="utf-8"))

    def test_a_refused_accept_beside_a_warning_still_names_lane_accept(self) -> None:
        """Only an accept that exited 0 has recorded its verdict: one that refused, WARNING or
        not, is resumed by `lane accept` itself and leaves nothing marked accepted."""
        def refuse(real, root, script, *args, **kw):
            done = real(root, script, *args, **kw)
            if args[:2] == ("lane", "accept") and A in args:
                done = subprocess.CompletedProcess(done.args, 1, done.stdout,
                                                   done.stderr + WARNING + "\n")
            return done

        self.builder("a1", A, "A = 2\n")
        rc, out, err = self.step("a1")
        self.assertEqual(0, rc, out + err)
        self.verdict(A, stepped.APPROVE, by="ra")
        rc, out, err = self.run_sprint("drive", "step", "--after", "ra", wrap=refuse)
        self.assertEqual(1, rc, out + err)
        text = "\n".join(self.record_of(out))
        self.assertIn(f"DRIVE STOPPED: {A} at accept, {drive.REFUSAL}", text)
        self.assertRegex(text, rf"resume: sprint\.py lane accept --unit {A} --verdict ")
        entry = self.lanes()[sdlc_md.norm_id(A)]
        self.assertEqual(("review", None), (entry["stage"], entry["reviewer"]), entry)

    def test_a_rerun_before_the_paperwork_commit_holds_as_drive_does(self) -> None:
        command, _again = self._warned()
        self.assertTrue(command.startswith(f"commit {A}'s paperwork by hand: "), command)
        # the step alone, the warning unanswered: it holds, records nothing again
        rc, out, err = self.step("ra")
        self.assertEqual(1, rc, out + err)
        text = "\n".join(self.record_of(out))
        self.assertIn(f"DRIVE STOPPED: {A} at paperwork, {drive.REFUSAL}", text)
        self.assertIn("uncommitted", text)
        self.assertIn(command, text)
        # naming the unit takes up the same recorded accept, and holds the same way
        rc, out, err = self.run_sprint("drive", "step", "--after", "ra", "--unit", A)
        self.assertEqual(1, rc, out + err)
        self.assertIn(f"DRIVE STOPPED: {A} at paperwork, {drive.REFUSAL}", out)
        self.assertEqual(1, len(self.rows(A)), self.rows(A))
        self.assertEqual(self.STATUS, self.status_at(A))
        self.assertFalse(list((self.root / drive.PROMPTS).glob("*-build.txt")), out)

    def test_only_the_recorded_reviewer_takes_up_the_recorded_accept(self) -> None:
        """A recorded accept is A's reviewer's to resume: another unit's reviewer handing back
        has its own unit accepted, and naming A it is refused. The lane record and A's move are
        written as a warned accept and a landing leave them, and `lane accept` and `lane brief`
        are stood in for by their move and their output's first line, so the case runs in
        seconds."""
        story = lambda unit: self.root / f"sdlc-studio/stories/{unit}-drive.md"  # noqa: E731

        def move(unit: str) -> None:
            text = story(unit).read_text(encoding="utf-8")
            story(unit).write_text(text.replace(f"**Status:** {self.STATUS}", "**Status:** Done"),
                                   encoding="utf-8")

        def entry(unit: str, stage: str, builder: str, reviewer) -> dict:
            verdict = self.root / f"sdlc-studio/reviews/verdicts/{unit}/{unit}-qa.txt"
            verdict.parent.mkdir(parents=True, exist_ok=True)
            prompt = drive.PROMPTS / f"{sdlc_md.norm_id(unit)}-review-r1.txt"
            stepped.walk._write(self.root, prompt.as_posix(),  # noqa: SLF001
                                f"Review {unit}.\n{verdict}\nUNIT: {unit}\nBRIEF: {unit}-qa\n")
            return {"unit": unit, "stage": stage, "round": 1, "builder": builder,
                    "reviewer": reviewer, "verdict": str(verdict), "prompt": prompt.as_posix()}

        def lane(real, root, script, *args, **kw):
            if args[:2] == ("lane", "accept") and args[3] == B:
                move(B)
                return subprocess.CompletedProcess(args, 0, f"{B}: moved to Done\n", "")
            if args[:2] == ("lane", "brief"):
                return subprocess.CompletedProcess(args, 0, f"Unit: {args[-1]} - build it\n", "")
            raise AssertionError(f"drive ran {args}, which this case does not answer")

        stepped.walk._write(self.root, drive.LANES.as_posix(), json.dumps({  # noqa: SLF001
            sdlc_md.norm_id(A): entry(A, "accepted", "a1", "ra"),
            sdlc_md.norm_id(B): entry(B, "review", "b1", None)}))
        self.verdict(A, stepped.APPROVE, by="ra")
        move(A)  # A's accept moved it under the warning; its paperwork commit is unmade
        self.verdict(B, stepped.APPROVE, by="rb")
        rc, out, err = self.run_sprint("drive", "step", "--after", "rb", "--unit", A, wrap=lane)
        self.assertEqual(2, rc, out + err)
        self.assertIn(f"{A} awaits no verdict", err)
        rc, out, err = self.run_sprint("drive", "step", "--after", "rb", wrap=lane)
        self.assertEqual(0, rc, out + err)
        self.assertIn(f"{B} accept: {B}: moved to Done", out)
        self.assertEqual(("Done", self.STATUS), (self.status_at(B), self.status_at(A)))
        record = self.lanes()
        self.assertEqual(("accepted", "ra"), (record[sdlc_md.norm_id(A)]["stage"],
                                              record[sdlc_md.norm_id(A)]["reviewer"]), record)
        self.assertEqual("done", record[sdlc_md.norm_id(B)]["stage"], record)
        self.assertTrue(self.last(out).endswith(f"{sdlc_md.norm_id(C)}-build.txt"), out)


if __name__ == "__main__":
    unittest.main()
