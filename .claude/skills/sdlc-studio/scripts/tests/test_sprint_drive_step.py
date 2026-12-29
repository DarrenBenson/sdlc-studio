"""`sprint drive step --after <agent id>` performs the whole chain after one hand-back and prints
the next prompt's path.

The fixture is `test_sprint_drive`'s repository, open run and stub hook, with a temporary harness
store in place of the operator's: each builder works in a worktree named `agent-<id>`, as the
harness names one, stages its change and hand-in there, and spends tokens in its own transcript
under the orchestrating session's subagents directory, which the landing prices. A reviewer
writes its verdict to the file its prompt names. `lane land`, `critic.py`, `lane accept`,
`lane brief --repair`, `verify_ac.py` and the paperwork commit all run for real.
"""
# test-census-subject: .claude/skills/sdlc-studio/scripts/lib/drive.py
from __future__ import annotations

import ast
import contextlib
import io
import json
import os
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
import unittest
import unittest.mock
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gitutil
import test_meter_reads_true as meter
import test_sprint_drive as walk
from lib import drive, run_state, sdlc_md
from lib.outside_text import unfenced as unfenced

A, B, C, D = walk.A, walk.B, walk.C, "US0104"
APPROVE = "VERDICT: APPROVE\nISSUES: none\nBLOCKING: none\n"
FINDING = "the gate lets a red unit through"
REJECT = f"VERDICT: REJECT\nISSUES: [new] {FINDING}\nBLOCKING: [new] {FINDING}\n"


def lanes_log() -> Path:
    return drive.lanes.AGENTS_LOG


BUILD = meter._usage(40, 400, 5_000, 0, 120_000)  # noqa: SLF001
_VERDICT_AT = re.compile(r"^(/.*/sdlc-studio/reviews/verdicts/.+\.txt)\nUNIT: (\S+)\nBRIEF: (\S+)\s*$",
                         re.M)


class _StepFixture(walk._DriveFixture):  # noqa: SLF001
    UNITS = {A: ["src/a.py"], B: ["src/b.py"], C: ["src/c.py"], D: ["src/shared.py"]}
    WAVES = [[A, B, C], [D]]

    def setUp(self) -> None:
        super().setUp()
        self.tx = meter._Transcripts(self.home / ".claude" / "projects"  # noqa: SLF001
                                     / run_state.harness_project_slug(self.root))
        meter._Transcripts._append(self.tx.main, self.tx._records(  # noqa: SLF001
            "msg_main", meter.MAIN_1, None, str(self.root)))
        # from here the meter reads the fixture store under HOME, as a session's own does
        self.env.pop(run_state.TRANSCRIPTS_ENV)

    def builder(self, agent: str, unit: str, body: str) -> Path:
        """A builder agent's worktree `agent-<agent>`, holding `unit`'s staged change and
        hand-in, and the agent's transcript."""
        wt = self.base / f"agent-{agent}"
        gitutil.git(["worktree", "add", "-q", "-b", f"agent-{agent}", str(wt), "main"], self.root)
        rel = self.UNITS[unit][0]
        for path, text in ((rel, body), (f"changelog.d/{unit}.md", f"{body}")):
            walk._write(wt, path, text)  # noqa: SLF001
            gitutil.git(["add", "--", path], wt)
        lane = "sdlc-studio/.local/lane"
        walk._write(wt, f"{lane}/commit-msg.txt", f"feat({unit}): {body.strip()}\n")  # noqa: SLF001
        claims = [{"surface": "commit message", "claim": "it lands", "ruling": "TRUE"},
                  {"surface": f"changelog.d/{unit}.md", "claim": "it lands", "ruling": "TRUE"}]
        walk._write(wt, f"{lane}/{unit}-claims.json", json.dumps(claims))  # noqa: SLF001
        walk._write(wt, f"{lane}/{unit}-mutants.json", "[]")  # noqa: SLF001
        meter._Transcripts._append(self.tx.subagents / f"agent-{agent}.jsonl",  # noqa: SLF001
                                   self.tx._records(f"msg_{agent}", BUILD, None, str(wt)))  # noqa: SLF001
        return wt

    def step(self, agent: str) -> tuple[int, str, str]:
        return self.run_sprint("drive", "step", "--after", agent)

    def lanes(self) -> dict:
        path = self.root / drive.LANES
        return json.loads(path.read_text(encoding="utf-8")) if path.is_file() else {}

    def briefed(self, agent: str, prompt: str) -> None:
        """Agent `agent`'s transcript, as the harness keeps it, opening on the prompt it was
        given."""
        meter._Transcripts._append(  # noqa: SLF001
            self.tx.subagents / f"agent-{agent}.jsonl",
            [json.dumps({"type": "user", "message": {"role": "user", "content": prompt}})])

    def verdict(self, unit: str, text: str, by: str) -> Path:
        """Reviewer agent `by`, briefed with `unit`'s prompt, writes `text` to the verdict file
        that prompt names."""
        entry = self.lanes()[sdlc_md.norm_id(unit)]
        prompt = (self.root / entry["prompt"]).read_text(encoding="utf-8")
        self.briefed(by, prompt)
        path, uid, stem = _VERDICT_AT.findall(prompt)[-1]
        Path(path).write_text(f"UNIT: {uid}\nBRIEF: {stem}\n{text}", encoding="utf-8")
        return Path(path)

    def rows(self, unit: str) -> list[str]:
        text = walk.critic.verdicts_path(self.root).read_text(encoding="utf-8")
        return [ln for ln in text.splitlines() if ln.startswith(f"| {unit} |")]

    def priced(self, unit: str) -> list[dict]:
        return [r for r in run_state.read(self.root).get(run_state.DELEGATED) or []
                if r.get("unit") == unit and r.get("priced") is not None]

    @staticmethod
    def last(out: str) -> str:
        return out.strip().splitlines()[-1]

    def round_one_reject(self) -> None:
        self.builder("a1", A, "A = 2\n")
        rc, out, err = self.step("a1")
        self.assertEqual(0, rc, out + err)
        self.verdict(A, REJECT, by="ra")
        rc, out, err = self.step("ra")
        self.assertEqual(0, rc, out + err)

    def repair_landed(self) -> tuple[str, str]:
        self.round_one_reject()
        self.builder("a2", A, "A = 3\n")
        rc, out, err = self.step("a2")
        self.assertEqual(0, rc, out + err)
        return out, err


class _CapOfOne(_StepFixture):
    def config(self) -> str:
        return "review:\n  author_self_check: block\n  max_rounds: 1\n"


def resumes(case: unittest.TestCase, record: str) -> list[str]:
    """The one command a stop's record ends on, as argv, once its own script's parser takes it."""
    last = [ln for ln in record.splitlines() if ln.startswith("  resume: ")]
    case.assertEqual(1, len(last), record)
    script, *argv = shlex.split(last[0].removeprefix("  resume: "))
    parser = {"sprint.py": walk.sprint, "critic.py": walk.critic}[script].build_parser()
    parser.parse_args(argv)
    return [script, *argv]


class StopTests(_StepFixture):
    """BG2274. Every stop names a command that resumes it, and a brief that could not be cut is
    named with why."""

    def test_a_stop_owing_many_paths_says_how_to_list_them_all(self) -> None:
        """BG2274. A record holds eight paths; a stop owing more names, outside every fence, the
        command that lists them all. MUTANTS: the paths dropped from the record; the `and N more`
        line dropped; the fenced block named as holding every path it does not."""
        for count in (3, 11):
            with self.subTest(count=count), tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                gitutil.git(["init", "-q"], root)
                folder = root / "sdlc-studio" / "notes"
                folder.mkdir(parents=True)
                owed = [f"sdlc-studio/notes/owed-{n:02d}.md" for n in range(count)]
                for rel in owed:
                    (root / rel).write_text("x\n", encoding="utf-8")
                record = drive.decision_record("US0001", "accept", drive.WARNED, 0,
                                               resume="sprint.py drive",
                                               **drive._still_to_commit(root, "US0001"))  # noqa: SLF001
                outside = "\n".join(unfenced(record))
                fenced = [ln.strip() for ln in record.splitlines()
                          if ln not in outside.split("\n")]
                for rel in owed[:8]:
                    self.assertIn(rel, fenced, record)
                    self.assertNotIn(rel, outside, record)
                listing = "git status --short -uall -- sdlc-studio"
                if count > 8:
                    self.assertIn(f"and {count - 8} more", fenced, record)
                    self.assertIn(listing, outside, record)
                else:
                    self.assertIn("naming the paths in the fenced block", outside, record)
                    self.assertNotIn(listing, outside, record)

    def test_every_stop_prints_a_command_that_resumes(self) -> None:
        """BG2274 AC1. MUTANTS: a stop's resume left as prose or with a placeholder; `lane
        review` printing NOT WRITTEN and not the reason."""
        # a refused landing: the command it names, run as printed once the hook lets it by
        self.refuse.write_text("on\n", encoding="utf-8")
        self.builder("a1", A, "A = 2\n")
        rc, out, err = self.step("a1")
        self.assertNotEqual(0, rc, out + err)
        command = resumes(self, out)
        self.refuse.unlink()
        rc, out, err = self.run_sprint(*command[1:])
        self.assertEqual(0, rc, out + err)
        # a REJECT at the round cap
        self.verdict(A, REJECT, by="ra")
        rc, out, err = self.step("ra")
        self.assertEqual(0, rc, out + err)
        self.builder("a2", A, "A = 3\n")
        rc, out, err = self.step("a2")
        self.assertEqual(0, rc, out + err)
        self.verdict(A, REJECT, by="ra")
        rc, out, err = self.step("ra")
        self.assertNotEqual(0, rc, out + err)
        self.assertEqual(["sprint.py", "lane", "brief"], resumes(self, out)[:3])
        self.every_call_site_names_one()
        self.an_uncut_brief_is_named_with_why()

    def every_call_site_names_one(self) -> None:
        """Each call that builds a stop passes a command of a shipped script, or the one its
        caller was given."""
        tree = ast.parse(Path(drive.__file__).read_text(encoding="utf-8"))
        command = r"f?['\"](sprint|critic)\.py "
        ends = rf"^((w\.)?again if warned else )?(' '\.join\(\[)?({command}|resume$|again$|w\.again$)"
        seen = 0
        for call in ast.walk(tree):
            name = getattr(call.func, "id", "") if isinstance(call, ast.Call) else ""
            if name not in ("decision_record", "_stop_for"):
                continue
            given = [k.value for k in call.keywords if k.arg == "resume"]
            given += call.args[4:5] if name == "_stop_for" else []
            if not given and any(k.arg is None for k in call.keywords):
                continue    # `**owed`, the arguments `_stop_for` gave it, resume among them
            seen += 1
            with self.subTest(line=call.lineno):
                self.assertEqual(1, len(given), ast.unparse(call))
                self.assertRegex(ast.unparse(given[0]), ends)
        self.assertGreater(seen, 10, "no call was read")

    def an_uncut_brief_is_named_with_why(self) -> None:
        saved = f"You are the qa review seat for {B}.\n"
        briefs = self.root / drive.lanes.BRIEFS
        briefs.mkdir(parents=True, exist_ok=True)
        (briefs / f"{B}-qa.txt").write_text(saved, encoding="utf-8")
        refused = subprocess.CompletedProcess([], 2, "", "the cutter is out of paper\n")
        with unittest.mock.patch.object(drive.lanes, "_critic", return_value=refused):
            rc, out, err = self.run_sprint("lane", "review", "--units", B)
        self.assertEqual(0, rc, out + err)
        self.assertFalse((briefs / f"{B}-qa.txt").exists())
        self.assertIn("NOT WRITTEN, for the reason in the fenced block below", out)
        self.assertIn("the cutter is out of paper", out)


class ChangedCriterionTests(_StepFixture):
    """US1384: `drive step`, run again after its accept stopped, marks no criterion the
    reviewer's brief did not carry."""

    def test_a_criterion_reworded_after_the_brief_is_never_marked(self) -> None:
        story = sdlc_md.find_by_id(self.root, A)[0]
        story.write_text(story.read_text(encoding="utf-8").replace("shell true",
                                                                   "manual read it"),
                         encoding="utf-8")
        gitutil.git(["commit", "-q", "-m", "groom", "--", str(story)], self.root)
        self.builder("a1", A, "A = 2\n")
        rc, out, err = self.step("a1")
        self.assertEqual(0, rc, out + err)
        self.verdict(A, APPROVE, by="ra")
        story.write_text(story.read_text(encoding="utf-8").replace("manual read it",
                                                                   "manual another"),
                         encoding="utf-8")
        for _ in range(2):
            rc, out, err = self.step("ra")
            self.assertNotEqual(0, rc, out + err)
            self.assertNotIn("**Verified:** yes", story.read_text(encoding="utf-8"))
            self.assertNotEqual("Done", self.status_at(A))


class SprintDriveStepTests(_StepFixture):

    def test_a_builders_hand_back_is_landed_briefed_and_the_review_prompt_named(self) -> None:
        wt = self.builder("a1", A, "A = 2\n")
        rc, out, err = self.step("a1")
        self.assertEqual(0, rc, out + err)
        self.assertEqual(f"feat({A}): A = 2", self.subjects()[0])
        self.assertFalse(wt.exists(), "the landed worktree was not removed")
        self.assertTrue([r for r in walk.critic.read_self_checks(self.root)
                         if sdlc_md.norm_id(r["unit"]) == A], "no self-check was recorded")
        self.assertIn(f"{A}'s return priced from agent-a1's transcript", out)
        self.assertTrue(self.priced(A), "the return was not priced")
        prompt = Path(self.last(out))
        self.assertTrue(prompt.is_file(), f"the last line names no file: {prompt}")
        brief = (self.root / "sdlc-studio/.local/briefs" / f"{A}-qa.txt").read_text(
            encoding="utf-8")
        self.assertEqual(brief.strip(), prompt.read_text(encoding="utf-8").strip())
        self.assertRegex(brief, rf"\nUNIT: {A}\nBRIEF: ")

    def test_a_reviewers_hand_back_is_accepted_and_the_next_prompt_named(self) -> None:
        for agent, unit, body in (("a1", A, "A = 2\n"), ("b1", B, "B = 2\n")):
            self.builder(agent, unit, body)
            rc, out, err = self.step(agent)
            self.assertEqual(0, rc, out + err)
        self.verdict(A, APPROVE, by="ra")
        rc, out, err = self.step("ra")
        self.assertEqual(0, rc, out + err)
        self.assertEqual("Done", self.status_at(A))
        self.assertTrue(self.subjects()[0].startswith(f"docs({A}): record {A}'s review"))
        self.assertIn("qa-seat-US0101-ra", self.rows(A)[-1])
        # the next prompt is the next unit's builder's, never B's, which is built already
        prompt = Path(self.last(out))
        self.assertTrue(prompt.is_file(), out)
        self.assertIn(f"Unit: {C}\n", prompt.read_text(encoding="utf-8"))
        self.assertFalse((self.root / drive.PROMPTS / f"{B}-build.txt").exists())
        # with every other unit of the wave Done, the wave has ended and the next wave waits
        story = self.root / "sdlc-studio" / "stories" / f"{C}-drive.md"
        story.write_text(story.read_text(encoding="utf-8").replace(
            "**Status:** Ready", "**Status:** Done"), encoding="utf-8")
        gitutil.git(["commit", "-q", "-am", f"chore: {C} is done"], self.root)
        self.verdict(B, APPROVE, by="rb")
        rc, out, err = self.step("rb")
        self.assertEqual(0, rc, out + err)
        self.assertEqual("Done", self.status_at(B))
        self.assertIn("wave 1 of 2 has ended", self.last(out))
        self.assertFalse((self.root / drive.PROMPTS / f"{D}-build.txt").exists())

    def test_a_unit_briefed_outside_drive_is_given_no_second_builder_prompt(self) -> None:
        # the wave's builders are started the usual way, by `lane brief`, which drive's own
        # lane record never sees
        rc, out, err = self.run_sprint("lane", "brief", "--units", A, B, C)
        self.assertEqual(0, rc, out + err)
        self.builder("a1", A, "A = 2\n")
        rc, out, err = self.step("a1")
        self.assertEqual(0, rc, out + err)
        self.verdict(A, APPROVE, by="ra")
        rc, out, err = self.step("ra")
        self.assertEqual(0, rc, out + err)
        self.assertEqual("Done", self.status_at(A))
        # B's and C's builders were briefed and never returned: neither is briefed again
        self.assertFalse(list((self.root / drive.PROMPTS).glob("*-build.txt")), out)
        self.assertFalse(Path(self.last(out)).is_file(), out)
        self.assertIn("waits on", self.last(out))

    def test_a_landing_stopped_after_its_commit_is_resumed_by_the_next_step(self) -> None:
        self.builder("a1", A, "A = 2\n")
        rc, out, err = self.step("a1")
        self.assertEqual(0, rc, out + err)
        # B's commit hook leaves a file no commit carries, made after the check that refuses a
        # builder's leftover: its landing commits, lands and then cannot remove the worktree
        # unforced
        wt = self.builder("b1", B, "B = 2\n")
        walk._write(self.late.parent, self.late.name, "x\n")  # noqa: SLF001
        rc, out, err = self.step("b1")
        self.assertEqual(1, rc, out + err)
        self.assertIn(f"DRIVE STOPPED: {B} at land, {drive.REFUSAL}", out)
        self.assertEqual(f"feat({B}): B = 2", self.subjects()[0])
        # A's APPROVE names no builder prompt for B, which is landed
        self.verdict(A, APPROVE, by="ra")
        rc, out, err = self.step("ra")
        self.assertEqual(0, rc, out + err)
        self.assertFalse((self.root / drive.PROMPTS / f"{B}-build.txt").exists(), out)
        # the repair the record names, then the step it names: the landing is resumed
        (wt / "src" / "loose.py").unlink()
        rc, out, err = self.step("b1")
        self.assertEqual(0, rc, out + err)
        self.assertFalse(wt.exists(), "the resumed landing did not remove the worktree")
        prompt = Path(self.last(out))
        self.assertEqual(f"{sdlc_md.norm_id(B)}-review-r1.txt", prompt.name)
        # and B's reviewer's hand-back is taken
        self.verdict(B, APPROVE, by="rb")
        rc, out, err = self.step("rb")
        self.assertEqual(0, rc, out + err)
        self.assertEqual("Done", self.status_at(B))
        self.assertEqual(1, self.subjects().count(f"feat({B}): B = 2"))

    def test_a_landing_stopped_after_its_worktree_went_is_resumed_from_its_record(self) -> None:
        wt = self.builder("a1", A, "A = 2\n")
        (wt / "sdlc-studio" / ".local" / "lane" / f"{A}-claims.json").unlink()
        rc, out, err = self.step("a1")
        self.assertEqual(1, rc, out + err)
        self.assertEqual(f"feat({A}): A = 2", self.subjects()[0])
        self.assertFalse(wt.exists())
        # the claims are handed in where the landing kept the hand-in, and the step resumes it
        kept = self.root / drive.lanes.LANDED / "agent-a1"
        claims = [{"surface": "commit message", "claim": "it lands", "ruling": "TRUE"},
                  {"surface": f"changelog.d/{A}.md", "claim": "it lands", "ruling": "TRUE"}]
        walk._write(kept, f"{A}-claims.json", json.dumps(claims))  # noqa: SLF001
        rc, out, err = self.step("a1")
        self.assertEqual(0, rc, out + err)
        self.assertEqual(f"{sdlc_md.norm_id(A)}-review-r1.txt", Path(self.last(out)).name)
        self.assertEqual("review", self.lanes()[sdlc_md.norm_id(A)]["stage"])

    def test_a_refused_step_prints_a_decision_record_and_no_prompt_path(self) -> None:
        self.refuse.write_text("on\n", encoding="utf-8")
        self.builder("a1", A, "A = 2\n")
        rc, out, err = self.step("a1")
        self.assertNotEqual(0, rc, out + err)
        self.assertIn(f"DRIVE STOPPED: {A} at land, {drive.REFUSAL}", out)
        self.assertFalse(Path(self.last(out)).is_file())
        self.assertFalse((self.root / drive.PROMPTS).exists(), "a prompt was written")
        self.assertEqual(["chore: the fixture"], self.subjects())
        # an agent the run has no lane for changes nothing
        head = walk._git(self.root, "rev-parse", "HEAD")  # noqa: SLF001
        before = (self.root / drive.LANES).exists()
        rc, out, err = self.step("nobody7")
        self.assertEqual(2, rc, out + err)
        self.assertIn("nobody7", err)
        self.assertEqual("", out)
        self.assertEqual(head, walk._git(self.root, "rev-parse", "HEAD"))  # noqa: SLF001
        self.assertEqual(before, (self.root / drive.LANES).exists())

    def test_a_reject_hand_back_briefs_the_repair_and_names_its_prompt(self) -> None:
        self.builder("a1", A, "A = 2\n")
        rc, out, err = self.step("a1")
        self.assertEqual(0, rc, out + err)
        self.verdict(A, REJECT, by="ra")
        rc, out, err = self.step("ra")
        self.assertEqual(0, rc, out + err)
        self.assertIn("| REJECT |", self.rows(A)[-1])
        self.assertEqual(self.STATUS, self.status_at(A))
        prompt = Path(self.last(out))
        self.assertTrue(prompt.is_file(), out)
        text = prompt.read_text(encoding="utf-8")
        self.assertIn(f"Unit: {A}\n", text)
        # the repair brief, carrying the REJECT's blocking finding verbatim
        self.assertIn(f"--- REPAIR: what this repair of {A} answers, quoted verbatim ---", text)
        self.assertRegex(text, rf"\nBLOCKING \(every finding[^\n]*\n```external-text [^\n]*\n"
                               rf"\[new\] {FINDING}\n")
        # the record's file, which the block names, holds who rejected and when
        self.assertRegex(text, r"(?m)^```external-text [^\n]*\nSource: \S*US0101\S*\n")
        self.assertFalse((self.root / drive.PROMPTS / f"{B}-build.txt").exists())

    def test_a_re_review_past_the_cache_lifetime_goes_to_a_fresh_reviewer(self) -> None:
        """US1373 AC1 and AC3 through drive. The rejecting reviewer finished two hours before
        the repair landed, so the round-two prompt starts a fresh reviewer with the REJECT
        quoted, and a reviewer of the same seat who answers it is accepted. MUTANT: resume the
        old reviewer whatever the time - the prompt opens `For reviewer agent ra`."""
        self.round_one_reject()
        log = self.root / lanes_log()
        rows = [json.loads(ln) for ln in log.read_text(encoding="utf-8").splitlines()]
        for row in rows:
            if row["event"] == "finish" and row["role"] == "reviewer":
                row["at"] = "2020-01-01T00:00:00Z"
        log.write_text("".join(json.dumps(r) + "\n" for r in rows), encoding="utf-8")
        self.builder("a2", A, "A = 3\n")
        rc, out, err = self.step("a2")
        self.assertEqual(0, rc, out + err)
        text = Path(self.last(out)).read_text(encoding="utf-8")
        self.assertTrue(text.startswith("For a fresh reviewer of round 2"), text[:200])
        self.assertIn("start a FRESH agent", text)
        self.assertIn("RE-REVIEW (rejoinder)", text)
        self.assertIn(FINDING, text)
        self.assertNotIn("resume reviewer agent ra", out)
        # the repair went to the builder, finished a moment before its brief, and the reviewer
        # was started fresh
        self.assertEqual({"resumed": 1, "fresh": 1}, drive.lanes.agent_counts(
            self.root, run_state.read(self.root)["run_id"]))
        self.verdict(A, APPROVE, by="rb")
        rc, out, err = self.step("rb")
        self.assertEqual(0, rc, out + err)
        self.assertEqual("Done", self.status_at(A))

    def test_a_repair_hand_back_is_landed_and_the_round_two_prompt_named(self) -> None:
        out, err = self.repair_landed()
        self.assertEqual(f"feat({A}): A = 3", self.subjects()[0])
        self.assertIn(f"{A}'s return priced from agent-a2's transcript", out)
        prompt = Path(self.last(out))
        self.assertTrue(prompt.is_file(), out)
        text = prompt.read_text(encoding="utf-8")
        self.assertTrue(text.startswith("For reviewer agent ra, resumed for round 2"), text[:200])
        self.assertIn("RE-REVIEW (rejoinder)", text)
        self.assertIn(FINDING, text)
        self.assertIn("resume reviewer agent ra", out)
        # the reviewer who rejected is resumed, and its round-two APPROVE is accepted
        self.verdict(A, APPROVE, by="ra")
        rc, out, err = self.step("ra")
        self.assertEqual(0, rc, out + err)
        self.assertEqual("Done", self.status_at(A))
        self.assertEqual(["REJECT", "APPROVE"],
                         [re.search(r"\| (APPROVE|REJECT) \|", r).group(1) for r in self.rows(A)])

    def test_a_reject_at_the_round_cap_stops_with_a_decision_record(self) -> None:
        self.repair_landed()
        self.verdict(A, REJECT, by="ra")
        rc, out, err = self.step("ra")
        self.assertNotEqual(0, rc, out + err)
        self.assertIn(f"DRIVE STOPPED: {A} at accept, {drive.REJECTED}", out)
        self.assertIn("at the review round cap of 2", out)
        self.assertIn("operator's ruling", out)
        self.assertFalse(Path(self.last(out)).is_file())
        self.assertFalse(list((self.root / drive.PROMPTS).glob(f"{A}-repair-r2*")))
        # the cap is the project's own `review.max_rounds`, not a fixed two
        case = _CapOfOne("run")
        case.setUp()
        self.addCleanup(case.tearDown)
        case.builder("a1", A, "A = 2\n")
        rc, out, err = case.step("a1")
        self.assertEqual(0, rc, out + err)
        case.verdict(A, REJECT, by="ra")
        rc, out, err = case.step("ra")
        self.assertNotEqual(0, rc, out + err)
        self.assertIn("at the review round cap of 1", out)
        self.assertFalse(list((case.root / drive.PROMPTS).glob(f"{A}-repair-*")))

    def test_a_reject_sharing_a_held_round_is_not_at_the_cap(self) -> None:
        """BG1661: the cap is judged on the round a REJECT took, not on the rows recorded. An
        APPROVE held for a second seat (`critic.hold_for_second_seat`, as `lane accept` holds a
        high-risk unit's first seat) shares its round with the next seat's REJECT, so that
        REJECT is round 1 and its repair is briefed, not stopped at the cap of 2. MUTANT: count
        the delivery's rows (`len`), which reads two rounds and stops the unit."""
        self.builder("a1", A, "A = 2\n")
        rc, out, err = self.step("a1")
        self.assertEqual(0, rc, out + err)
        err_buf = io.StringIO()
        with contextlib.redirect_stderr(err_buf), contextlib.redirect_stdout(io.StringIO()) as out_buf:
            walk.critic.record_verdict(self.root, A, "APPROVE", "dani (engineering)", "builder")
        warned = err_buf.getvalue() + out_buf.getvalue()
        self.assertIn("WARNING: author 'builder' lacks the `<holder> (<role>)` form", warned)
        walk.critic.hold_for_second_seat(self.root, A)
        self.verdict(A, REJECT, by="ra")
        rc, out, err = self.step("ra")
        self.assertEqual(0, rc, out + err)
        self.assertEqual([1, 1], [r["round"] for r in walk.critic.delivery_rounds(self.root, A)])
        self.assertNotIn("round cap", out)
        prompt = Path(self.last(out))
        self.assertTrue(prompt.is_file(), out)
        self.assertEqual(f"{A}-repair-r1.txt".lower(), prompt.name.lower())
        self.assertIn(f"--- REPAIR: what this repair of {A} answers, quoted verbatim ---",
                      prompt.read_text(encoding="utf-8"))


F1 = "[new] the gate lets a red unit through"
F2 = "[new] the count is off by one"
#: what the ledger's writer changes in a cell: a pipe, a bare URL, an underscore
AWKWARD = "[new] `a | b` and c | d break at https://example.com/x in lane_one"


def block(issues: list[str], blocking: list[str]) -> str:
    return (f"VERDICT: REJECT\nISSUES: {'; '.join(issues)}\n"
            f"BLOCKING: {'; '.join(blocking) or 'none'}\n")


def cell(issues: list[str], blocking: list[str]) -> str:
    """The same block as `critic.py record --issues` takes it."""
    return "; ".join(f"BLOCKING: {f}" if f in blocking else f for f in issues)


class RecordedRejectTests(_StepFixture):
    """BG2263: `drive step --after <reviewer>` for a REJECT already recorded by hand."""

    def built(self) -> None:
        self.builder("a1", A, "A = 2\n")
        rc, out, err = self.step("a1")
        self.assertEqual(0, rc, out + err)
        self.snap = self.base / "snap"
        shutil.copytree(self.root / "sdlc-studio", self.snap)

    def restore(self) -> None:
        shutil.rmtree(self.root / "sdlc-studio")
        shutil.copytree(self.snap, self.root / "sdlc-studio")

    def record(self, reviewer: str, *how: str) -> None:
        done = subprocess.run(
            [sys.executable, str(Path(drive.__file__).parent.parent / "critic.py"), "record",
             "--unit", A, "--reviewer", reviewer, "--author", "agent-a1", *how,
             "--root", str(self.root)], env=self.env, cwd=self.root, capture_output=True,
            text=True)
        self.assertEqual(0, done.returncode, done.stdout + done.stderr)

    def by_hand(self, reviewer: str, issues: list[str], blocking: list[str]) -> None:
        self.record(reviewer, "--verdict", "REJECT", "--issues", cell(issues, blocking))

    def repair_named(self, rc: int, out: str, err: str, rows: int = 1) -> None:
        self.assertEqual(0, rc, out + err)
        self.assertIn("recorded already", out)
        self.assertEqual(rows, len(self.rows(A)))
        self.assertEqual(f"{A}-repair-r1.txt".lower(), Path(self.last(out)).name.lower(), out)

    def stopped_naming(self, who: str, rc: int, out: str, err: str) -> None:
        self.assertNotEqual(0, rc, out + err)
        self.assertNotIn("recorded already", out)
        self.assertIn(who, out + err)
        self.assertEqual("review", self.lanes()[A]["stage"])

    def test_a_written_finding_is_never_dropped(self) -> None:
        """AC1. The table: who recorded the round-one REJECT by hand, and what that row holds,
        against a file holding F1 (blocking) and F2. A row that is not the file's takes
        today's path, which stops naming the seat that must answer. MUTANTS: any REJECT row of
        the round taken as the file's; the blocking or the whole findings left out of the
        comparison."""
        self.built()
        both, one = [F1, F2], [F1]
        other = ["[new] something else entirely"]
        table = (
            #  who recorded, the row's findings, its blocking ones, taken as recorded
            ("dani (engineering)", other, other, False),
            ("qa-by-hand", other, other, False),
            ("qa-seat-first", other, other, False),
            ("security-seat", other, other, False),
            ("qa-by-hand", [F1], one, False),                      # a finding short
            ("qa-by-hand", [F1, F2, other[0]], one, False),        # one more
            ("qa-by-hand", both, one, True),
            ("dani (engineering)", both, one, True),                # nothing would be dropped
            ("security-seat", both, one, True),
        )
        for who, issues, blocking, taken in table:
            with self.subTest(who=who, issues=issues):
                self.restore()
                self.by_hand(who, issues, blocking)
                self.verdict(A, block(both, one), by="ra")
                got = self.step("ra")
                if taken:
                    self.repair_named(*got)
                else:
                    self.stopped_naming(who, *got)
        # an APPROVE is never taken for a REJECT that holds the same findings
        self.restore()
        self.by_hand("qa-by-hand", [F1], [])
        self.verdict(A, f"VERDICT: APPROVE\nISSUES: {F1}\nBLOCKING: none\n", by="ra")
        _rc, out, _err = self.step("ra")
        self.assertNotIn("recorded already", out)

    def test_a_second_seats_different_finding_is_recorded_beside_the_first(self) -> None:
        """AC1 on a high-risk unit: the engineering REJECT recorded by hand leaves the QA file's
        own finding to be recorded beside it."""
        walk._write(self.root, "sdlc-studio/.config.yaml",  # noqa: SLF001
                    "risk:\n  components:\n    src/a.py: high\n" + self.config())
        story = sdlc_md.find_by_id(self.root, A)[0]
        story.write_text(story.read_text(encoding="utf-8").replace(
            "> **Points:**", "> **Risk-class:** high\n> **Points:**"), encoding="utf-8")
        gitutil.git(["commit", "-qam", "chore: high risk"], self.root)
        self.built()
        briefed = subprocess.run(
            [sys.executable, str(Path(drive.__file__).parent.parent / "critic.py"), "brief",
             "--unit", A, "--seat", "engineering", "--root", str(self.root)], env=self.env,
            cwd=self.root, capture_output=True, text=True)
        path, uid, stem = _VERDICT_AT.findall(briefed.stdout)[-1]
        Path(path).write_text(f"UNIT: {uid}\nBRIEF: {stem}\n{block([F1], [F1])}",
                              encoding="utf-8")
        rc, out, err = self.run_sprint("lane", "accept", "--unit", A, "--verdict", path,
                                       "--reviewer", "dani (engineering)")
        self.assertIn("REJECT recorded", out, err)
        self.verdict(A, block([F2], [F2]), by="ra")
        rc, out, err = self.step("ra")
        self.assertEqual(0, rc, out + err)
        self.assertNotIn("recorded already", out)
        self.assertEqual(2, len(self.rows(A)))
        prompt = Path(self.last(out)).read_text(encoding="utf-8")
        self.assertIn(F2, prompt)
        self.assertIn(F1, "".join(self.rows(A)))

    def test_a_row_of_another_round_is_not_this_rounds(self) -> None:
        """AC1. Round one's REJECT, written again for round two, is recorded as round two's.
        Round two has a hand record of its own, so the ledger's latest round is the one awaited.
        MUTANT: the round left out of the match."""
        self.repair_landed()
        self.by_hand("qa-seat-US0101-ra (qa)", [F2], [F2])
        self.verdict(A, REJECT, by="ra")
        rc, out, err = self.step("ra")
        self.assertNotIn("recorded already", out)
        self.assertEqual(2, len(self.rows(A)), out + err)

    def test_a_reject_recorded_by_hand_leads_to_the_repair_prompt(self) -> None:
        """AC2. Each way of recording by hand, the finding holding what the ledger rewrites;
        then no verdict file at all. MUTANT: the file's findings compared as written."""
        self.built()
        both = [AWKWARD, F2]
        for how in ("lane accept", "record --from-verdict a copy", "record --issues"):
            with self.subTest(how):
                self.restore()
                path = self.verdict(A, block(both, [AWKWARD]), by="ra")
                if how == "lane accept":
                    rc, out, err = self.run_sprint(
                        "lane", "accept", "--unit", A, "--verdict", str(path),
                        "--reviewer", "qa-by-hand")
                    self.assertIn("REJECT recorded", out, err)
                elif how == "record --issues":
                    self.by_hand("qa-by-hand", both, [AWKWARD])
                else:
                    copy = self.base / "copy.txt"
                    shutil.copy(path, copy)
                    self.record("qa-by-hand", "--from-verdict", str(copy))
                self.repair_named(*self.step("ra"))
        # no file written: the awaited (qa) seat's REJECT stands for it, another seat's never
        for who, taken in (("dani (engineering)", False), ("security-seat", False),
                           ("qa-by-hand", True)):
            with self.subTest("no file", who=who):
                self.restore()
                path = self.verdict(A, "", by="ra")
                path.unlink()
                self.by_hand(who, [F1], [F1])
                rc, out, err = self.step("ra")
                if taken:
                    self.repair_named(rc, out, err)
                else:
                    self.assertEqual(2, rc, out + err)
                    self.assertNotIn("recorded already", out)

    def test_a_hand_record_the_ledger_has_moved_past_is_not_the_awaited_one(self) -> None:
        """A round-one REJECT that round two's APPROVE has since answered asks for no repair.
        MUTANT: the ledger's latest round not asked."""
        self.built()
        self.by_hand("qa-by-hand", [F1], [F1])
        self.record("qa-by-hand", "--verdict", "APPROVE")
        self.verdict(A, block([F1], [F1]), by="ra")
        rc, out, err = self.step("ra")
        self.assertNotIn("recorded already", out, out + err)

    def test_a_reject_by_hand_at_the_cap_says_the_unit_is_carried(self) -> None:
        """AC2. At a cap of one the hand record carries the unit and drops it from the batch;
        the step still finds its lane and records nothing again, with a verdict file or none."""
        walk._write(self.root, "sdlc-studio/.config.yaml",  # noqa: SLF001
                    "review:\n  author_self_check: block\n  max_rounds: 1\n")
        gitutil.git(["commit", "-qam", "chore: cap of one"], self.root)
        self.built()
        for written in (True, False):
            with self.subTest(written=written):
                self.restore()
                path = self.verdict(A, block([F1], [F1]), by="ra")
                if not written:
                    path.unlink()
                self.by_hand("qa-by-hand", [F1], [F1])
                rc, out, err = self.step("ra")
                self.assertNotEqual(0, rc, out + err)
                self.assertIn("recorded already", out)
                self.assertIn(f"{A} is carried as a known issue in {walk.critic.carried_by(self.root, A)}",
                              out)
                self.assertIn(F1, out)
                self.assertEqual(1, len(self.rows(A)))

    def test_a_different_blocking_finding_is_another_verdict(self) -> None:
        """AC3. The same two findings, another one, both or neither marked BLOCKING. MUTANT:
        the BLOCKING label dropped from both sides."""
        self.built()
        for blocking, taken in (([F2], False), ([F1, F2], False), ([], False), ([F1], True)):
            with self.subTest(blocking=blocking):
                self.restore()
                self.by_hand("qa-by-hand", [F1, F2], blocking)
                self.verdict(A, block([F1, F2], [F1]), by="ra")
                got = self.step("ra")
                if taken:
                    self.repair_named(*got)
                else:
                    self.stopped_naming("qa-by-hand", *got)


def _case(expect: int, after: str = "ra", **how) -> dict:
    """One row of `HAND_BACKS`: the exit expected of `drive step --after <after>`, and the state
    it is run from. `cap` is `review.max_rounds`; `earlier` names a unit holding a REJECT of an
    earlier run; `built` the units awaiting a review (the first by ra, the second by rb); `files`
    what each reviewer wrote; `hand` who recorded which unit's verdict by hand; `dropped` a unit
    taken out of the batch by hand; `round_two` puts the first unit's repair under review."""
    return {"expect": expect, "after": after, "cap": 2, "earlier": None, "built": [A],
            "files": {}, "hand": {}, "dropped": None, "round_two": False, "unit": None,
            "acts": None, "already": False, "says": "", **how}


_REJECTED, _QA = block([F1], [F1]), ("qa-by-hand", "REJECT")
_CARRIED = {"cap": 1, "files": {A: _REJECTED}, "hand": {A: _QA}, "already": True, "acts": A}

#: BG2263: every way a reviewer's hand-back meets a ledger or a second awaiting unit
HAND_BACKS = {
    # carried at the cap, so out of the batch, with and without an earlier run's row
    "carried": _case(1, **_CARRIED),
    "carried, earlier row": _case(
        1, earlier=A, says="round 1 is at the review round cap of 1", **_CARRIED),
    "carried, earlier row, --unit": _case(1, earlier=A, unit=A, **_CARRIED),
    "carried, earlier row, no file": _case(1, earlier=A, **{**_CARRIED, "files": {}}),
    "carried at round two, earlier row": _case(
        1, earlier=A, round_two=True, files={A: _REJECTED}, hand={A: ("lane accept", "")},
        already=True, acts=A, says="round 2 is at the review round cap of 2"),
    # an earlier run's row is never this review's
    "earlier row alone": _case(0, earlier=A, files={A: _REJECTED}, acts=A),
    "earlier row, unit dropped unreviewed": _case(
        2, earlier=A, files={A: _REJECTED}, dropped=A),
    # no file: only the qa seat's REJECT of the round
    "no file, qa approved by hand": _case(2, hand={A: ("qa-by-hand", "APPROVE")}),
    # several units awaiting: a written verdict in the batch wins
    "A written, B carried by hand": _case(
        0, built=[A, B], cap=1, files={A: APPROVE, B: _REJECTED}, hand={B: _QA}, acts=A),
    "A written, B rejected by hand, no file": _case(
        0, built=[A, B], files={A: APPROVE}, hand={B: _QA}, acts=A),
    "A written, B rejected by hand, with its file": _case(
        2, built=[A, B], files={A: APPROVE, B: _REJECTED}, hand={B: _QA}),
    "two written": _case(2, built=[A, B], files={A: APPROVE, B: APPROVE}),
    "none written, B rejected by hand": _case(
        0, "rb", built=[A, B], hand={B: _QA}, already=True, acts=B),
    "none written, B rejected, another reviewer": _case(2, built=[A, B], hand={B: _QA}),
    "none written, both rejected, ra": _case(
        0, built=[A, B], hand={A: _QA, B: _QA}, already=True, acts=A),
    "none written, both rejected, rb": _case(
        0, "rb", built=[A, B], hand={A: _QA, B: _QA}, already=True, acts=B),
}


class HandBackFixture(RecordedRejectTests.__base__):
    """One `HAND_BACKS` row, run; `outcome` is (exit, stdout, stderr)."""

    def runTest(self) -> None:  # pragma: no cover - driven through `run_case`
        pass

    def record(self, unit: str, reviewer: str, *how: str) -> None:
        done = subprocess.run(
            [sys.executable, str(Path(drive.__file__).parent.parent / "critic.py"), "record",
             "--unit", unit, "--reviewer", reviewer, "--author", "agent-a1", *how,
             "--root", str(self.root)], env=self.env, cwd=self.root, capture_output=True,
            text=True)
        self.assertEqual(0, done.returncode, done.stdout + done.stderr)

    def earlier_run(self, unit: str) -> None:
        """A REJECT of `unit` recorded while no run was open, as an earlier run leaves one."""
        state, aside = self.root / "sdlc-studio/.local/run-state.json", self.base / "state"
        shutil.move(state, aside)
        self.record(unit, "qa-old", "--verdict", "REJECT", "--issues", cell([F1], [F1]))
        shutil.move(aside, state)
        gitutil.git(["add", "-A"], self.root)
        gitutil.git(["commit", "-qm", "chore: an earlier run"], self.root)

    def outcome(self, case: dict) -> tuple[int, str, str]:
        walk._write(self.root, "sdlc-studio/.config.yaml",  # noqa: SLF001
                    f"review:\n  author_self_check: block\n  max_rounds: {case['cap']}\n")
        gitutil.git(["commit", "-qam", "chore: cap", "--allow-empty"], self.root)
        if case["earlier"]:
            self.earlier_run(case["earlier"])
        reviewers = dict(zip(case["built"], ("ra", "rb")))
        if case["round_two"]:
            self.repair_landed()
        else:
            for n, unit in enumerate(case["built"]):
                agent = f"{'ab'[n]}1"
                self.builder(agent, unit, f"X = '{agent}'\n")
                rc, out, err = self.step(agent)
                self.assertEqual(0, rc, out + err)
        paths = {}
        for unit, by in reviewers.items():
            paths[unit] = self.verdict(unit, case["files"].get(unit, ""), by=by)
            if unit not in case["files"]:
                paths[unit].unlink()
        for unit, (who, said) in case["hand"].items():
            if who == "lane accept":
                self.run_sprint("lane", "accept", "--unit", unit, "--verdict",
                                str(paths[unit]), "--reviewer", f"qa-seat-{unit}-ra")
            elif said == "APPROVE":
                self.record(unit, who, "--verdict", said)
            else:
                self.record(unit, who, "--verdict", said, "--issues", cell([F1], [F1]))
        if case["dropped"]:
            with unittest.mock.patch.dict(os.environ, self.env, clear=True):
                state = run_state.read(self.root)
                state["batch"] = [u for u in state["batch"] if u != case["dropped"]]
                state.setdefault("batch_changes", []).append(
                    {"action": "drop", "id": case["dropped"], "reason": "by hand"})
                run_state.write(self.root, state)
        named = ["--unit", case["unit"]] if case["unit"] else []
        return self.run_sprint("drive", "step", "--after", case["after"], *named)


def run_case(case: dict) -> tuple[int, str, str, dict]:
    """A fresh fixture run through `case`: exit, stdout, stderr and drive's lane record."""
    fixture = HandBackFixture()
    fixture.setUp()
    try:
        return (*fixture.outcome(case), fixture.lanes())
    finally:
        fixture.tearDown()
        fixture.doCleanups()


class HandBackTests(unittest.TestCase):
    """BG2263. Every row of `HAND_BACKS`, in three groups."""

    def check(self, *starts: str) -> None:
        for name, case in HAND_BACKS.items():
            if not name.startswith(starts):
                continue
            with self.subTest(name):
                rc, out, err, record = run_case(case)
                self.assertEqual(case["expect"], rc, out + err)
                self.assertEqual(case["already"], "recorded already" in out, out + err)
                self.assertIn(case["says"], out)
                if case["acts"]:
                    self.assertNotEqual("review", record[case["acts"]]["stage"], out + err)
                    self.assertTrue(all(e["stage"] == "review" for k, e in record.items()
                                        if k != case["acts"] and k in case["built"]), record)
                elif case["expect"]:        # refused: every review is still awaited
                    self.assertEqual({"review"}, {e["stage"] for e in record.values()}, out + err)

    def test_a_carried_unit_is_found_out_of_the_batch(self) -> None:
        """MUTANTS: the rounds or the cap counted as the ledger counts a dropped unit."""
        self.check("carried")

    def test_a_row_that_answers_no_review_of_this_run_is_left(self) -> None:
        """MUTANTS: an earlier run's rows read; a silent reviewer's latest qa row taken
        whatever it says."""
        self.check("earlier", "no file")

    def test_a_written_verdict_comes_before_a_hand_record(self) -> None:
        """MUTANTS: a hand record making a unit ready beside a written one, or for an agent no
        brief sent to it."""
        self.check("A written", "two written", "none written")


class HandBriefedRepairTests(_StepFixture):
    """BG2240: the repair of a REJECT, briefed by hand rather than by drive."""

    def briefed_by_hand_then_landed(self) -> None:
        rc, out, err = self.run_sprint("lane", "brief", "--repair", "--units", A)
        self.assertEqual(0, rc, out + err)
        self.builder("a2", A, "A = 3\n")
        rc, out, err = self.step("a2")
        self.assertEqual(0, rc, out + err)
        self.assertIn(f"{A}: repair landed; resume reviewer agent ra with its round 2 prompt",
                      out)
        text = Path(self.last(out)).read_text(encoding="utf-8")
        self.assertTrue(text.startswith("For reviewer agent ra, resumed for round 2"),
                        text[:200])
        self.assertIn("RE-REVIEW (rejoinder)", text)
        self.assertEqual("ra", self.lanes()[A]["reviewer"])

    def test_a_hand_briefed_repair_takes_the_next_round(self) -> None:
        """AC1. Drive's own repair brief refused, then a REJECT recorded by hand that drive
        never saw. MUTANTS: the ledger's REJECT not read, the landing asking for the stage alone;
        the reviewer's agent id not taken from its recorded name."""

        def refused(real, root, script, *args, **kw):
            if args[:3] == ("lane", "brief", "--repair"):
                return subprocess.CompletedProcess(args, 2, "", "refused\n")
            return real(root, script, *args, **kw)

        with self.subTest("drive's brief refused"):
            self.builder("a1", A, "A = 2\n")
            rc, out, err = self.step("a1")
            self.assertEqual(0, rc, out + err)
            self.verdict(A, REJECT, by="ra")
            rc, out, err = self.run_sprint("drive", "step", "--after", "ra", wrap=refused)
            self.assertEqual(2, rc, out + err)
            self.assertEqual(drive.REPAIR_OWED, self.lanes()[A]["stage"])
            self.briefed_by_hand_then_landed()
        with self.subTest("recorded by hand"):
            self.tearDown()
            self.doCleanups()
            self.setUp()
            self.builder("a1", A, "A = 2\n")
            rc, out, err = self.step("a1")
            self.assertEqual(0, rc, out + err)
            path = self.verdict(A, REJECT, by="ra")
            rc, out, err = self.run_sprint("lane", "accept", "--unit", A, "--verdict",
                                           str(path), "--reviewer", f"qa-seat-{A}-ra")
            self.assertIn("REJECT recorded", out, err)
            self.briefed_by_hand_then_landed()


class OtherRejecterTests(_StepFixture):
    """BG2240: a REJECT recorded by hand from another seat than qa, from no seat, or from two."""

    def declare_seats(self, high: bool = False) -> None:
        for role, holder in (("qa", "Sam Eriksson"), ("engineering", "Dani Okafor")):
            walk._write(self.root, f"sdlc-studio/personas/seats/{role}.md",  # noqa: SLF001
                        f"<!-- role: {role} -->\n# {holder}\n\n## Lens\n\nChecks the work.\n\n"
                        "## Pushes Back When\n\nx\n\n## Shadow\n\nx\n")
        if high:
            walk._write(self.root, "sdlc-studio/.config.yaml",  # noqa: SLF001
                        "risk:\n  components:\n    src/a.py: high\n" + self.config())
            story = sdlc_md.find_by_id(self.root, A)[0]
            story.write_text(story.read_text(encoding="utf-8").replace(
                "> **Points:**", "> **Risk-class:** high\n> **Points:**"), encoding="utf-8")
        gitutil.git(["add", "-A"], self.root)
        gitutil.git(["commit", "-qm", "chore: seats"], self.root)
        self.builder("a1", A, "A = 2\n")
        rc, out, err = self.step("a1")
        self.assertEqual(0, rc, out + err)

    def reject_by_hand(self, who: str) -> None:
        with unittest.mock.patch.dict(os.environ, self.env, clear=True), \
                contextlib.redirect_stdout(io.StringIO()), \
                contextlib.redirect_stderr(io.StringIO()):
            walk.critic.record_verdict(self.root, A, "REJECT", who, "agent-a1",
                                       issues=f"BLOCKING: {F1}")

    def repaired(self) -> tuple[str, list[str]]:
        """The repair briefed by hand and landed: the step's output and each prompt's text."""
        rc, out, err = self.run_sprint("lane", "brief", "--repair", "--units", A)
        self.assertEqual(0, rc, out + err)
        self.builder("a2", A, "A = 3\n")
        rc, out, err = self.step("a2")
        self.assertEqual(0, rc, out + err)
        self.assertNotIn("landed; the reviewer's prompt", out)
        return out, [Path(ln).read_text(encoding="utf-8") for ln in out.splitlines()
                     if ln.startswith("/") and "-review-r2" in ln]

    def test_an_engineering_reject_is_answered_by_that_seats_rejoinder(self) -> None:
        """AC1. MUTANTS: only the qa seat's REJECT read; the qa rejoinder cut for another seat;
        a name that is no agent id kept in the lane record."""
        self.declare_seats()
        who = "dani (engineering)"
        self.reject_by_hand(who)
        out, prompts = self.repaired()
        self.assertIn(f"reviewer {who}'s REJECT stands", out)
        self.assertEqual(1, len(prompts), out)
        self.assertIn("RE-REVIEW (rejoinder)", prompts[0])
        self.assertIn(F1, prompts[0])
        self.assertIsNone(self.lanes()[A]["reviewer"])
        path, uid, stem = _VERDICT_AT.findall(prompts[0])[-1]
        self.assertIn(f"reviewer: {who}", prompts[0])
        # the instruction is the tool's own, so it stands outside every fence
        self.assertIn(f"--verdict {path} --reviewer <name>", "\n".join(unfenced(prompts[0])))
        Path(path).write_text(f"UNIT: {uid}\nBRIEF: {stem}\n{APPROVE}", encoding="utf-8")
        rc, out, err = self.run_sprint("lane", "accept", "--unit", A, "--verdict", path,
                                       "--reviewer", who)
        self.assertEqual(0, rc, out + err)

    def test_a_seatless_reviewer_is_named_and_given_no_other_brief(self) -> None:
        """AC1. MUTANTS: a reviewer naming no seat passed over; a fresh qa brief printed for
        a REJECT no rejoinder can quote; `lane accept` named, which refuses a seatless name."""
        self.declare_seats()
        self.reject_by_hand("critic-agent")
        out, prompts = self.repaired()
        self.assertIn("reviewer critic-agent's REJECT stands", out)
        self.assertEqual(1, len(prompts), out)
        self.assertIn("reviewer: critic-agent", prompts[0])
        self.assertIn("No re-review brief could be cut", prompts[0])
        self.assertIn(f"critic.py record --unit {A} --from-verdict", "\n".join(unfenced(prompts[0])))
        self.assertNotIn("lane accept", prompts[0])
        self.assertIsNone(_VERDICT_AT.search(prompts[0]), prompts[0])
        self.assertIsNone(self.lanes()[A]["verdict"])

    def test_two_seats_rejects_are_each_named(self) -> None:
        """AC1. The engineering REJECT by hand, then qa's through drive. MUTANTS: one REJECT
        only answered; the drive reviewer's entry lost behind the other."""
        self.declare_seats(high=True)
        briefed = subprocess.run(
            [sys.executable, str(Path(drive.__file__).parent.parent / "critic.py"), "brief",
             "--unit", A, "--seat", "engineering", "--root", str(self.root)], env=self.env,
            cwd=self.root, capture_output=True, text=True)
        path, uid, stem = _VERDICT_AT.findall(briefed.stdout)[-1]
        Path(path).write_text(f"UNIT: {uid}\nBRIEF: {stem}\n{block([F1], [F1])}",
                              encoding="utf-8")
        rc, out, err = self.run_sprint("lane", "accept", "--unit", A, "--verdict", path,
                                       "--reviewer", "dani (engineering)")
        self.assertIn("REJECT recorded", out, err)
        self.verdict(A, block([F2], [F2]), by="ra")
        rc, out, err = self.step("ra")
        self.assertEqual(0, rc, out + err)
        out, prompts = self.repaired()
        self.assertIn("reviewer dani (engineering)'s REJECT stands", out)
        self.assertIn("resume reviewer agent ra", out)
        self.assertEqual(2, len(prompts), out)
        self.assertEqual("ra", self.lanes()[A]["reviewer"])


class RefusedHandBackTests(_StepFixture):
    """BG2273: a reviewer's hand-back naming no unit, refused."""

    def two_built(self) -> None:
        for agent, unit in (("a1", A), ("b1", B)):
            self.builder(agent, unit, f"X = '{agent}'\n")
            rc, out, err = self.step(agent)
            self.assertEqual(0, rc, out + err)

    def refusal(self, agent: str) -> str:
        rc, out, err = self.step(agent)
        self.assertEqual(2, rc, out + err)
        return out + err

    def by_hand(self, unit: str) -> None:
        with unittest.mock.patch.dict(os.environ, self.env, clear=True), \
                contextlib.redirect_stdout(io.StringIO()), \
                contextlib.redirect_stderr(io.StringIO()):
            walk.critic.record_verdict(self.root, unit, "REJECT", "qa-by-hand", "agent-b1",
                                       issues=f"BLOCKING: {F1}")

    def test_the_refusal_names_each_unit_it_could_mean(self) -> None:
        """AC1. MUTANTS: only the unit picked first named; the awaiting units left out of the
        `no lane` refusal; the unread transcript not given as the reason; a unit out of the
        batch given no reason of its own."""
        self.two_built()
        # an unread transcript and nothing written: each unit, and the transcript as the cause
        said = self.refusal("nobody")
        for unit in (A, B):
            self.assertRegex(said, rf"{unit} not taken: agent 'nobody' has no transcript")
        # one verdict written, the other unit's REJECT by hand with no file
        self.verdict(A, APPROVE, by="ra")
        self.verdict(B, "", by="rb").unlink()
        self.by_hand(B)
        said = self.refusal("rb")
        self.assertIn(f"{A}'s verdict file", said)
        self.assertRegex(said, rf"{B} not taken: another unit's written verdict is taken first: "
                               rf"name it with `--unit {B}`")
        # a unit out of the batch, its verdict written and recorded by nobody
        with unittest.mock.patch.dict(os.environ, self.env, clear=True):
            state = run_state.read(self.root)
            state["batch"] = [u for u in state["batch"] if u != A]
            state.setdefault("batch_changes", []).append(
                {"action": "drop", "id": A, "reason": "carried"})
            run_state.write(self.root, state)
        said = self.refusal("ra")
        self.assertIn(f"{A} not taken: it is out of the open run's batch", said)
        self.assertRegex(said, rf"{B} not taken: agent ra's transcript .* does not name")


if __name__ == "__main__":
    unittest.main()
