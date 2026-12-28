"""US1373: a lane resumes an agent only while its prompt cache is likely warm.

A cold resume rewrites the agent's whole context (CR0761). `sprint lane brief --repair` and
`sprint drive step` now read the finish time of the unit's last agent against the role's cache
lifetime (`routing.cache_minutes`, five minutes by default, an hour for a repair): within it they say to resume, past
it they say to start a fresh agent and print the handover, and with no finish time recorded they
resume as before and say the cache's warmth is unknown. A fresh reviewer of the seat that
rejected answers its REJECT, and the report counts resumes and fresh starts apart.

Driven through `sprint.py lane brief`, `critic.py record` and `sprint_report.build_report`, in
throwaway projects. A finish time is logged with an explicit instant, two hours back or now, so
no test waits on a clock.
"""
# test-census-subject: .claude/skills/sdlc-studio/scripts/lib/lanes.py
from __future__ import annotations

import contextlib
import importlib
import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
import unittest.mock
from datetime import datetime, timedelta, timezone
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(SCRIPTS))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import gitutil  # noqa: E402

UNIT = "US0101"
FINDING = "the gate lets a red unit through"


def _live(name: str):
    return sys.modules.get(name) or importlib.import_module(name)


def _write(root: Path, rel: str, body: str) -> None:
    path = root / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(body, encoding="utf-8")


def _ago(minutes: float) -> str:
    return (datetime.now(timezone.utc) - timedelta(minutes=minutes)).strftime("%Y-%m-%dT%H:%M:%SZ")


def _project(root: Path, config: str = "") -> None:
    """A git repository holding one Review story, a QA seat card and an open run."""
    _write(root, ".gitignore", "sdlc-studio/.local/\n")
    _write(root, "src/a.py", "A = 1\n")
    _write(root, "sdlc-studio/personas/seats/qa.md", "<!-- role: qa -->\n# Sam\n\ncharter\n")
    _write(root, f"sdlc-studio/stories/{UNIT}-x.md",
           f"# {UNIT}: x\n\n> **Status:** Review\n> **Points:** 1\n> **Epic:** EP0001\n"
           f"> **Affects:** src/a.py\n\n## Acceptance Criteria\n\n### AC1: it holds\n\n"
           "- **Verify:** shell true\n")
    if config:
        _write(root, "sdlc-studio/.config.yaml", config)
    gitutil.git(["init", "-q", "-b", "main"], root)
    gitutil.git(["add", "-A"], root)
    gitutil.git(["commit", "-q", "-m", "chore: the fixture"], root)
    _live("lib.run_state").open_run(root, batch=[UNIT], goal="g")


def _cli(script: str, root: Path, *argv: str) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, "-B", str(SCRIPTS / script), *argv, "--root",
                           str(root)], capture_output=True, text=True, timeout=300,
                          env=gitutil.git_env(), check=False)


def _record(root: Path, verdict: str, reviewer: str) -> subprocess.CompletedProcess:
    return _cli("critic.py", root, "record", "--unit", UNIT, "--verdict", verdict,
                "--reviewer", reviewer, "--author", "eng-seat", "--issues",
                f"[new] {FINDING}" if verdict == "reject" else "none")


def _repair_brief(root: Path) -> tuple[int, str, str]:
    """`sprint.py lane brief --repair` in-process, its git confined to the fixture."""
    out, err = io.StringIO(), io.StringIO()
    with unittest.mock.patch.dict(os.environ, gitutil.git_env(), clear=True), \
            contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        rc = _live("sprint").main(["lane", "brief", "--units", UNIT, "--repair", "--root",
                                   str(root)])
    return rc, out.getvalue(), err.getvalue()


class ResumeCacheWarmTests(unittest.TestCase):

    def _rejected(self, config: str = "") -> Path:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name).resolve()
        _project(root, config)
        done = _record(root, "reject", "qa-seat-ra")
        self.assertEqual(0, done.returncode, done.stdout + done.stderr)
        return root

    def _lines(self, out: str) -> list[str]:
        return [ln for ln in out.splitlines() if ln.startswith("Agent: ")]

    def test_past_the_cache_lifetime_a_fresh_agent_is_briefed_with_a_short_handover(self) -> None:
        """AC1. MUTANT: HEAD, which prints no choice and so always leaves the old agent to be
        resumed; a lifetime read from nowhere but the default, so the project's own shorter one
        is ignored: three minutes is within the default five and past this two. The control, a
        builder finished a minute ago against the same lifetime of two, is told to resume."""
        lanes = _live("lib.lanes")
        root = self._rejected("routing:\n  cache_minutes:\n    repair: 2\n")
        lanes.record_agent(root, UNIT, "builder", "finish", at=_ago(3))
        rc, out, err = _repair_brief(root)
        self.assertEqual(0, rc, out + err)
        said = self._lines(out)
        self.assertEqual(1, len(said), out)
        self.assertIn("start a FRESH agent, resuming nobody", said[0])
        self.assertIn("past the 2-minute cache lifetime", said[0])
        self.assertNotIn("Agent: resume", out)
        # the handover: the unit's brief, then the REJECT's finding quoted byte for byte
        self.assertIn(f"Unit: {UNIT}\n", out)
        self.assertIn(f"[new] {FINDING}", out)
        self.assertEqual({"resumed": 0, "fresh": 1},
                         lanes.agent_counts(root, _live("lib.run_state").read(root)["run_id"]))
        warm = self._rejected("routing:\n  cache_minutes:\n    repair: 2\n")
        lanes.record_agent(warm, UNIT, "builder", "finish", at=_ago(1))
        self.assertIn("Agent: resume the builder", self._lines(_repair_brief(warm)[1])[0])

    def test_within_the_cache_lifetime_the_lane_resumes_the_agent(self) -> None:
        """AC2. MUTANT: a change that starts a fresh agent whatever the time, which loses the
        warm cache. The control: the same finish time, two hours back, past the default
        hour is told to start fresh."""
        lanes = _live("lib.lanes")
        root = self._rejected()
        lanes.record_agent(root, UNIT, "builder", "finish", at=_ago(1))
        rc, out, err = _repair_brief(root)
        self.assertEqual(0, rc, out + err)
        said = self._lines(out)
        self.assertEqual(1, len(said), out)
        self.assertIn(f"resume the builder that built {UNIT}", said[0])
        self.assertIn("within the 60-minute cache lifetime", said[0])
        self.assertNotIn("FRESH", said[0])
        self.assertEqual({"resumed": 1, "fresh": 0},
                         lanes.agent_counts(root, _live("lib.run_state").read(root)["run_id"]))
        cold = self._rejected()
        lanes.record_agent(cold, UNIT, "builder", "finish", at=_ago(120))
        self.assertIn("start a FRESH agent", self._lines(_repair_brief(cold)[1])[0])

    def _fresh_for_reject(self, root: Path, **over) -> None:
        """The lane's log line for a fresh reviewer briefed to answer the unit's standing REJECT,
        naming that REJECT's reviewer and date as `drive step` writes them."""
        row = _live("critic").verdict_for(root, UNIT)
        fields = {"round": 2, "reject_reviewer": row["reviewer"], "reject_date": row["date"],
                  **over}
        _live("lib.lanes").record_agent(root, UNIT, "reviewer", "fresh", **fields)

    def _done(self, root: Path) -> subprocess.CompletedProcess:
        """The unit's criteria run, then the move to Done, both through their own commands."""
        _cli("verify_ac.py", root, "run", "--id", UNIT)
        return _cli("transition.py", root, "set", "--id", UNIT, "--status", "Done")

    def test_a_fresh_reviewer_of_the_same_seat_answers_its_seats_reject(self) -> None:
        """AC3, in the id shape `lane accept` records (`qa-seat-<unit>-<agent>`), recorded with
        `critic.py record` and then the Done gate (`transition.py`). MUTANT: a record that
        accepts round two only from the agent that wrote round one; a seat read on one side of
        the gate only, so the record admits and Done still refuses the REJECT. The controls: no
        log line, a line naming another REJECT, a reviewer of another seat and the unit's own
        author are each refused, and the Done gate holds the REJECT through all of them."""
        root = self._rejected()
        refused = _record(root, "approve", f"qa-seat-{UNIT}-rb")
        self.assertNotEqual(0, refused.returncode, refused.stdout)
        self.assertIn("must be recorded by qa-seat-ra", refused.stdout + refused.stderr)
        self._fresh_for_reject(root, reject_date="2020-01-01")
        stale = _record(root, "approve", f"qa-seat-{UNIT}-rb")
        self.assertNotEqual(0, stale.returncode, stale.stdout)
        self._fresh_for_reject(root)
        other = _record(root, "approve", f"product-seat-{UNIT}-rb")
        self.assertNotEqual(0, other.returncode, other.stdout)
        self.assertIn("must be recorded by qa-seat-ra", other.stdout + other.stderr)
        own = _cli("critic.py", root, "record", "--unit", UNIT, "--verdict", "approve",
                   "--reviewer", f"qa-seat-{UNIT}-rb", "--author", f"qa-seat-{UNIT}-rb",
                   "--issues", "none")
        self.assertNotEqual(0, own.returncode, own.stdout)
        blocked = self._done(root)
        self.assertNotEqual(0, blocked.returncode, blocked.stdout)
        self.assertIn("unanswered delivery REJECT", blocked.stdout + blocked.stderr)
        answered = _record(root, "approve", f"qa-seat-{UNIT}-rb")
        self.assertEqual(0, answered.returncode, answered.stdout + answered.stderr)
        moved = self._done(root)
        self.assertEqual(0, moved.returncode, moved.stdout + moved.stderr)

    def test_another_agent_of_the_seat_does_not_answer_a_reject_the_log_does_not_name(self) -> None:
        """The base's gate: an APPROVE from another agent of the rejecting seat in a later run,
        with no fresh-reviewer line for that REJECT, leaves it unanswered at `transition.py ->
        Done`, as the same command did before US1373. MUTANT: answer by seat whatever the log
        holds. The control: a line naming that REJECT answers it; a line for another unit's or
        another REJECT's does not."""
        run_state = _live("lib.run_state")
        root = self._rejected()
        run_state.close_run(root, "stopped")
        run_state.open_run(root, batch=[UNIT], goal="g")
        later = _record(root, "approve", f"qa-seat-{UNIT}-rb")
        self.assertEqual(0, later.returncode, later.stdout + later.stderr)
        blocked = self._done(root)
        self.assertNotEqual(0, blocked.returncode, blocked.stdout)
        self.assertIn("unanswered delivery REJECT", blocked.stdout + blocked.stderr)
        _live("lib.lanes").record_agent(root, UNIT, "reviewer", "fresh", round=2,
                                        reject_reviewer="someone else", reject_date="2020-01-01")
        self.assertNotEqual(0, self._done(root).returncode)
        self._fresh_for_reject(root)
        self.assertEqual(0, self._done(root).returncode)

    def test_a_fresh_start_never_admits_the_units_own_author(self) -> None:
        """A fresh line for an engineering REJECT does not admit another engineering-seat
        reviewer who is the unit's author, though the seat matches. MUTANT: drop the author
        test in `critic.fresh_admits`. The control: the same line admits that reviewer once the
        author is someone else."""
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name).resolve()
        _project(root)
        first = _cli("critic.py", root, "record", "--unit", UNIT, "--verdict", "reject",
                     "--reviewer", f"engineering-seat-{UNIT}-ea", "--author", "dev",
                     "--issues", f"[new] {FINDING}")
        self.assertEqual(0, first.returncode, first.stdout + first.stderr)
        self._fresh_for_reject(root)

        def second(author: str) -> subprocess.CompletedProcess:
            return _cli("critic.py", root, "record", "--unit", UNIT, "--verdict", "approve",
                        "--reviewer", f"engineering-seat-{UNIT}-eb", "--author", author,
                        "--issues", "none")

        own = second(f"engineering-seat-{UNIT}-eb")
        self.assertNotEqual(0, own.returncode, own.stdout)
        self.assertIn("must be recorded by", own.stdout + own.stderr)
        fine = second("dev")
        self.assertEqual(0, fine.returncode, fine.stdout + fine.stderr)

    def test_the_report_counts_resumes_and_fresh_starts_separately(self) -> None:
        """AC4. MUTANT: HEAD, which counts neither; a single count of both, which cannot tell
        a resume from a fresh start; counting another run's events. The control: a run with
        neither choice logged shows no section."""
        lanes, sr = _live("lib.lanes"), _live("sprint_report")
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name).resolve()
        _project(root)
        run = _live("lib.run_state").read(root)["run_id"]

        def section() -> dict | None:
            return next((s for s in sr.build_report(root, "RETRO0001")["sections"]
                         if s["key"] == "agent_starts"), None)

        self.assertIsNone(section())
        for event in ("resume", "fresh", "fresh", "fresh"):
            lanes.record_agent(root, UNIT, "repair", event)
        with open(root / lanes.AGENTS_LOG, "a", encoding="utf-8") as fh:
            fh.write(json.dumps({"unit": UNIT, "role": "repair", "event": "fresh",
                                 "at": _ago(5), "run_id": "RUN-OTHER"}) + "\n")
        figures = section()["figures"]
        self.assertEqual(1, figures["agent_resumes"]["value"])
        self.assertEqual(3, figures["agent_fresh_starts"]["value"])
        self.assertIn("agent_starts", sr.SECTIONS_OUTSIDE_THE_DIGEST)
        # at the named Caller: `sprint.py report --id`, text and json, with the same log
        _write(root, "sdlc-studio/retros/RETRO9100-t.md",
               f"# RETRO-9100: a sprint\n\n> **Batch:** {UNIT}\n\n## Delivered\n- shipped\n\n"
               "## What went well\n- good\n\n## What was hard / what stalled\n- hard\n\n"
               "## Lessons\n- a real lesson worth keeping for next time\n\n"
               "## Actions raised\n| Finding | Disposition |\n| --- | --- |\n"
               "| something | declined: not ours |\n")
        text = _cli("sprint.py", root, "report", "--id", "RETRO9100")
        self.assertEqual(0, text.returncode, text.stdout + text.stderr)
        self.assertIn("Agent starts: 1 resumed, 3 fresh", text.stdout)
        as_json = _cli("sprint.py", root, "report", "--id", "RETRO9100", "--format", "json")
        self.assertEqual(0, as_json.returncode, as_json.stdout + as_json.stderr)
        self.assertEqual({"resumed": 1, "fresh": 3}, json.loads(as_json.stdout)["agent_starts"])
        (root / lanes.AGENTS_LOG).write_text("not json\n", encoding="utf-8")
        bare = _cli("sprint.py", root, "report", "--id", "RETRO9100")
        self.assertEqual(0, bare.returncode, bare.stdout + bare.stderr)
        self.assertNotIn("Agent starts", bare.stdout)

    def test_with_no_finish_time_the_lane_resumes_and_says_why(self) -> None:
        """AC5. MUTANT: a guess that starts a fresh agent when no time was recorded, which
        restarts every unit in a harness that records none. The control: an unreadable stamp
        is the same unknown, not a crash and not a fresh start."""
        lanes = _live("lib.lanes")
        root = self._rejected()
        rc, out, err = _repair_brief(root)
        self.assertEqual(0, rc, out + err)
        said = self._lines(out)
        self.assertEqual(1, len(said), out)
        self.assertIn(f"resume the builder that built {UNIT} as before", said[0])
        self.assertIn("finish time was not recorded", said[0])
        self.assertIn("UNKNOWN", said[0])
        self.assertNotIn("FRESH", out)
        self.assertEqual({"resumed": 1, "fresh": 0},
                         lanes.agent_counts(root, _live("lib.run_state").read(root)["run_id"]))
        bad = self._rejected()
        lanes.record_agent(bad, UNIT, "builder", "finish", at="yesterday-ish")
        rc, out, err = _repair_brief(bad)
        self.assertEqual(0, rc, out + err)
        self.assertIn("UNKNOWN", self._lines(out)[0])
        self.assertNotIn("FRESH", out)


    def _builder_finishes(self, root: Path) -> list[dict]:
        lanes = _live("lib.lanes")
        return [r for r in lanes.read_agents(root)
                if r["unit"] == UNIT and r["role"] == "builder" and r["event"] == "finish"]

    def test_a_lane_return_logs_the_builders_finish_time(self) -> None:
        """AC1 (the `lane return` finish writer). MUTANT: the `record_agent` call after
        `sprint.py lane return` removed. The control: a unit the command was not run for logs
        no finish."""
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name).resolve()
        _project(root)
        self.assertEqual([], self._builder_finishes(root))
        done = _cli("sprint.py", root, "lane", "return", "--units", UNIT)
        self.assertEqual(0, done.returncode, done.stdout + done.stderr)
        [row] = self._builder_finishes(root)
        self.assertEqual(_live("lib.run_state").read(root)["run_id"], row["run_id"])
        self.assertTrue(row["at"].endswith("Z"), row)

    def test_drive_logs_the_builders_finish_when_its_hand_back_lands(self) -> None:
        """AC1 (the `drive._after_builder` finish writer), the landing itself stubbed to a clean
        exit. MUTANT: the `record_agent` call in `_after_builder` removed. The control: the same
        call with a worktree that hands in no self-check is refused and logs no finish."""
        drive, lanes = _live("lib.drive"), _live("lib.lanes")
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name).resolve()
        _project(root)
        _write(root, f"{lanes.BRIEFS}/{UNIT}-qa.txt", "the review brief\n")
        wt = root / "wt" / "agent-abc123"
        _write(wt, f"{lanes.HAND_IN}/{UNIT}-claims.json", "[]\n")
        state = _live("lib.run_state").read(root)
        ok = subprocess.CompletedProcess([], 0, "", "")
        with unittest.mock.patch.object(drive, "run_script", return_value=ok):
            drive._after_builder(root, "abc123", wt, state, {})
        [row] = self._builder_finishes(root)
        self.assertEqual("builder", row["role"])
        bare = root / "wt" / "agent-def456"
        bare.mkdir(parents=True)
        with unittest.mock.patch.object(drive, "run_script", return_value=ok):
            with self.assertRaises(drive._Refused):
                drive._after_builder(root, "def456", bare, state, {})
        self.assertEqual(1, len(self._builder_finishes(root)))

    def test_the_cache_boundary_is_warm_at_exactly_the_lifetime_and_cold_one_second_past(self) -> None:
        """AC1 (the `minutes <= limit` boundary of `lanes.cache_decision`), a clock handed in so
        no test waits. MUTANT: `<=` becomes `<`. The control: a second past the lifetime is
        cold, and a finish a second short of it is warm."""
        lanes = _live("lib.lanes")
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name).resolve()
        _project(root)
        lanes.record_agent(root, UNIT, "builder", "finish", at="2030-01-01T00:00:00Z")

        def state(seconds: int) -> str:
            now = datetime(2030, 1, 1, tzinfo=timezone.utc) + timedelta(seconds=seconds)
            return lanes.cache_decision(root, UNIT, "builder", "reviewer", now=now)["state"]

        self.assertEqual(lanes.WARM, state(5 * 60))
        self.assertEqual(lanes.WARM, state(5 * 60 - 1))
        self.assertEqual(lanes.COLD, state(5 * 60 + 1))

    def test_answered_reject_names_the_reject_a_fresh_seat_reviewer_answers(self) -> None:
        """AC1 (the admission branch of `critic.answered_reject`, the reading `conformance`
        takes), with the APPROVE recorded by `critic.py record`. MUTANT: the branch removed, so
        the reviewer is matched by identity only. The control: the identity match, the REJECT's
        own reviewer approving, names the same REJECT."""
        critic = _live("critic")
        root = self._rejected()
        self._fresh_for_reject(root)
        done = _record(root, "approve", f"qa-seat-{UNIT}-rb")
        self.assertEqual(0, done.returncode, done.stdout + done.stderr)
        approve = critic.verdict_for(root, UNIT)
        self.assertEqual("qa-seat-" + UNIT + "-rb", approve["reviewer"])
        previous = critic.answered_reject(root, UNIT, approve)
        self.assertIsNotNone(previous)
        self.assertEqual("qa-seat-ra", previous["reviewer"])
        self.assertEqual("REJECT", previous["verdict"].upper())
        same = self._rejected()
        approved = _record(same, "approve", "qa-seat-ra")
        self.assertEqual(0, approved.returncode, approved.stdout + approved.stderr)
        again = critic.answered_reject(same, UNIT, critic.verdict_for(same, UNIT))
        self.assertEqual("qa-seat-ra", again["reviewer"])

    def test_two_repair_briefs_for_one_unit_count_one_start_in_the_report(self) -> None:
        """AC2, through `sprint.py lane brief --repair` and `sprint.py report`. MUTANT: the
        dedupe removed, so the second print logs a second start. The controls: a brief for a
        cold builder counts one fresh start however often it is printed."""
        root = self._rejected()
        for _ in range(2):
            rc, out, err = _repair_brief(root)
            self.assertEqual(0, rc, out + err)
            self.assertEqual(1, len(self._lines(out)), out)
        _write(root, "sdlc-studio/retros/RETRO9100-t.md",
               f"# RETRO-9100: a sprint\n\n> **Batch:** {UNIT}\n\n## Delivered\n- shipped\n\n"
               "## What went well\n- good\n\n## What was hard / what stalled\n- hard\n\n"
               "## Lessons\n- a real lesson worth keeping for next time\n\n"
               "## Actions raised\n| Finding | Disposition |\n| --- | --- |\n"
               "| something | declined: not ours |\n")
        text = _cli("sprint.py", root, "report", "--id", "RETRO9100")
        self.assertEqual(0, text.returncode, text.stdout + text.stderr)
        self.assertIn("Agent starts: 1 resumed, 0 fresh", text.stdout)
        second = _record(root, "reject", "qa-seat-ra")  # a later REJECT is a repair of its own
        self.assertEqual(0, second.returncode, second.stdout + second.stderr)
        _repair_brief(root)
        run = _live("lib.run_state").read(root)["run_id"]
        self.assertEqual({"resumed": 2, "fresh": 0}, _live("lib.lanes").agent_counts(root, run))
        cold = self._rejected()
        _live("lib.lanes").record_agent(cold, UNIT, "builder", "finish", at=_ago(500))
        _repair_brief(cold)
        _repair_brief(cold)
        run = _live("lib.run_state").read(cold)["run_id"]
        self.assertEqual({"resumed": 0, "fresh": 1}, _live("lib.lanes").agent_counts(cold, run))

    def test_the_shipped_repair_cache_default_is_the_builder_cards_cache_lifetime(self) -> None:
        """AC3. MUTANT: the shipped `routing.cache_minutes.repair` back to 5, which briefs a
        builder finished 30 minutes ago fresh although its card keeps an hour. The control: the
        reviewer, whose card keeps the five-minute default, is still five."""
        card = (SCRIPTS.parent / "templates" / "agents" / "sdlc-builder.md").read_text(
            encoding="utf-8")
        ttl = next(ln.split(":", 1)[1].strip() for ln in card.splitlines()
                   if ln.strip().startswith("cacheTtl:"))
        self.assertEqual("1h", ttl)
        lanes = _live("lib.lanes")
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name).resolve()
        self.assertEqual(60.0, lanes.cache_minutes(root, "repair"))
        self.assertEqual(5.0, lanes.cache_minutes(root, "reviewer"))
        warm = self._rejected()
        lanes.record_agent(warm, UNIT, "builder", "finish", at=_ago(30))
        said = self._lines(_repair_brief(warm)[1])
        self.assertEqual(1, len(said))
        self.assertIn("within the 60-minute cache lifetime", said[0])


    def test_an_unusable_cache_setting_falls_back_to_that_roles_own_shipped_default(self) -> None:
        """BG1813 AC1. MUTANT: the fallback back to one five minutes for every role, which briefs
        a builder finished 30 minutes ago fresh under `{repair: 0}`, a scalar or `{builder: 9}`.
        The control: a usable `repair: 2` is honoured and starts fresh at the same 30 minutes."""
        lanes = _live("lib.lanes")
        on = "routing:\n  enabled: true\n"
        for label, body in (("zero", "  cache_minutes:\n    repair: 0\n"),
                            ("scalar", "  cache_minutes: 60\n"),
                            ("text", "  cache_minutes:\n    repair: soon\n"),
                            ("negative", "  cache_minutes:\n    repair: -3\n"),
                            ("bool", "  cache_minutes:\n    repair: true\n"),
                            ("unset", "  cache_minutes:\n    builder: 9\n")):
            with self.subTest(label):
                root = self._rejected(on + body)
                self.assertEqual(60.0, lanes.cache_minutes(root, "repair"))
                lanes.record_agent(root, UNIT, "builder", "finish", at=_ago(30))
                rc, out, err = _repair_brief(root)
                self.assertEqual(0, rc, out + err)
                said = self._lines(out)
                self.assertEqual(1, len(said), out)
                self.assertIn("within the 60-minute cache lifetime", said[0])
        scalar = self._rejected(on + "  cache_minutes: 60\n")
        self.assertEqual((5.0, 5.0), (lanes.cache_minutes(scalar, "builder"),
                                      lanes.cache_minutes(scalar, "reviewer")))
        control = self._rejected(on + "  cache_minutes:\n    repair: 2\n")
        lanes.record_agent(control, UNIT, "builder", "finish", at=_ago(30))
        self.assertIn("past the 2-minute cache lifetime", self._lines(_repair_brief(control)[1])[0])

    def _fresh_flow(self, reject_author: str = "eng-seat", approver: str = "qa-seat-US0101-rb",
                    approve_author: str = "dev", **over) -> tuple:
        """A qa REJECT by qa-seat-ra (its author as given), the lane's fresh line for it, then
        the APPROVE of `approver` recorded by `critic.py record`: (root, the record's result)."""
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name).resolve()
        _project(root)
        first = _cli("critic.py", root, "record", "--unit", UNIT, "--verdict", "reject",
                     "--reviewer", "qa-seat-ra", "--author", reject_author, "--issues",
                     f"[new] {FINDING}")
        self.assertEqual(0, first.returncode, first.stdout + first.stderr)
        self._fresh_for_reject(root, **over)
        return root, _cli("critic.py", root, "record", "--unit", UNIT, "--verdict", "approve",
                          "--reviewer", approver, "--author", approve_author, "--issues", "none")

    def test_a_fresh_start_admits_a_reviewer_only_within_the_run_that_briefed_it(self) -> None:
        """AC1, through `critic.py record` and `transition.py -> Done`. MUTANT: the run id test
        removed from `lanes.fresh_reviewer_for`, so a line written in a past run admits a later
        run's reviewer. The control: the same line and approver in the run that wrote it answer
        the REJECT and Done passes."""
        run_state = _live("lib.run_state")
        root = self._rejected()
        self._fresh_for_reject(root)
        run_state.close_run(root, "stopped")
        run_state.open_run(root, batch=[UNIT], goal="g")
        later = _record(root, "approve", f"qa-seat-{UNIT}-rb")
        blocked = self._done(root)
        self.assertNotEqual(0, blocked.returncode, later.stdout + blocked.stdout)
        self.assertIn("unanswered delivery REJECT", blocked.stdout + blocked.stderr)
        same = self._rejected()
        self._fresh_for_reject(same)
        self.assertEqual(0, _record(same, "approve", f"qa-seat-{UNIT}-rb").returncode)
        self.assertEqual(0, self._done(same).returncode)

    def test_fresh_admits_refuses_a_reviewer_the_reject_row_names_as_author(self) -> None:
        """AC2. MUTANT: `fresh_admits` checks the APPROVE row's author only. The control: the
        same flow with the REJECT's author someone else admits the approver."""
        root, refused = self._fresh_flow(reject_author=f"qa-seat-{UNIT}-rb")
        self.assertNotEqual(0, refused.returncode, refused.stdout)
        self.assertIn("must be recorded by qa-seat-ra", refused.stdout + refused.stderr)
        self.assertNotEqual(0, self._done(root).returncode)
        _root, fine = self._fresh_flow(reject_author="dev")
        self.assertEqual(0, fine.returncode, fine.stdout + fine.stderr)

    def test_a_fresh_line_must_name_the_rejects_reviewer_and_date(self) -> None:
        """AC3. MUTANTS: the `reject_reviewer` match in `lanes.fresh_reviewer_for` removed; its
        `reject_date` match removed. Each line below names one wrong half beside the right
        other; the control names both."""
        for over in ({"reject_reviewer": "someone else"}, {"reject_date": "2020-01-01"}):
            _root, refused = self._fresh_flow(**over)
            self.assertNotEqual(0, refused.returncode, over)
            self.assertIn("must be recorded by qa-seat-ra", refused.stdout + refused.stderr)
        _root, fine = self._fresh_flow()
        self.assertEqual(0, fine.returncode, fine.stdout + fine.stderr)


    def test_a_unit_done_through_a_fresh_reviewer_stays_conformant_once_the_next_run_opens(self) -> None:
        """BG1808's repair: the line's run is judged against the run that recorded the APPROVE,
        through `critic.py record`, `transition.py` and `conformance.py check`. MUTANT: the line
        is judged against the run open when the ledger is read, so run 2 revokes run 1's
        answer. The control: the same ledger with no fresh line is not conformant."""
        run_state = _live("lib.run_state")
        root = self._rejected()
        self._fresh_for_reject(root)
        self.assertEqual(0, _record(root, "approve", f"qa-seat-{UNIT}-rb").returncode)
        self.assertEqual(0, self._done(root).returncode)
        self.assertEqual(0, _cli("conformance.py", root, "check").returncode)
        run_state.close_run(root, "stopped")
        run_state.open_run(root, batch=["US0999"], goal="g")
        after = _cli("conformance.py", root, "check")
        self.assertEqual(0, after.returncode, after.stdout + after.stderr)
        self.assertNotIn("missing critiqued", after.stdout + after.stderr)
        (root / _live("lib.lanes").AGENTS_LOG).unlink()  # control: without the lane's log
        bare = _cli("conformance.py", root, "check")
        self.assertNotEqual(0, bare.returncode, bare.stdout)

    def test_a_fresh_line_written_outside_any_run_admits_nobody(self) -> None:
        """BG1808 [gap]. MUTANT: the line's null run id is accepted when no run is open. The
        control: the same flow with a run open admits the approver."""
        root = self._rejected()
        (root / _live("lib.run_state").REL).unlink()
        self._fresh_for_reject(root)
        refused = _record(root, "approve", f"qa-seat-{UNIT}-rb")
        self.assertNotEqual(0, refused.returncode, refused.stdout)
        self.assertIn("must be recorded by qa-seat-ra", refused.stdout + refused.stderr)
        again = self._rejected()
        self._fresh_for_reject(again)
        self.assertEqual(0, _record(again, "approve", f"qa-seat-{UNIT}-rb").returncode)


    def test_a_repair_brief_is_printed_over_an_unreadable_run_state(self) -> None:
        """BG1807 repair: `lane brief` and `lane brief --repair` for a unit with a standing
        REJECT print the brief and its Agent line when run-state.json does not parse, as they
        did before the repair dedupe. MUTANT: the `RunStateError` guard in
        `_lane_agent_choice` removed. The control: the same commands over a readable state."""
        root = self._rejected()
        good = _cli("sprint.py", root, "lane", "brief", "--units", UNIT, "--repair")
        self.assertEqual(0, good.returncode, good.stdout + good.stderr)
        (root / _live("lib.run_state").REL).write_text("{not json", encoding="utf-8")
        for extra in (("--repair",), ()):
            done = _cli("sprint.py", root, "lane", "brief", "--units", UNIT, *extra)
            self.assertEqual(0, done.returncode, done.stdout + done.stderr)
            self.assertNotIn("Traceback", done.stderr)
            self.assertIn(f"Unit: {UNIT}\n", done.stdout)
            self.assertEqual(1, len(self._lines(done.stdout)), done.stdout)

    def test_a_repair_brief_printed_in_a_later_run_counts_that_runs_start(self) -> None:
        """BG1807 repair [gap]: the dedupe is within one run. MUTANT: the `run_id` condition of
        the dedupe removed, so the later run's print is taken for the earlier run's start."""
        run_state, lanes = _live("lib.run_state"), _live("lib.lanes")
        root = self._rejected()
        _repair_brief(root)
        first = run_state.read(root)["run_id"]
        run_state.close_run(root, "stopped")
        run_state.open_run(root, batch=[UNIT], goal="g")
        _repair_brief(root)
        second = run_state.read(root)["run_id"]
        self.assertNotEqual(first, second)
        self.assertEqual({"resumed": 1, "fresh": 0}, lanes.agent_counts(root, first))
        self.assertEqual({"resumed": 1, "fresh": 0}, lanes.agent_counts(root, second))


    def _rec(self, root: Path, verdict: str, reviewer: str) -> None:
        done = _record(root, verdict, reviewer)
        self.assertEqual(0, done.returncode, done.stdout + done.stderr)

    def _admitted(self, root: Path) -> list[dict]:
        return [r for r in _live("lib.lanes").read_agents(root) if r["event"] == "admitted"]

    def _next_run_is_conformant(self, root: Path) -> subprocess.CompletedProcess:
        run_state = _live("lib.run_state")
        run_state.close_run(root, "stopped")
        run_state.open_run(root, batch=["US0999"], goal="g")
        return _cli("conformance.py", root, "check")

    def test_every_reject_a_fresh_approve_answers_stays_answered_once_the_next_run_opens(self) -> None:
        """BG1808 round 3, through `critic.py record`, `transition.py` and `conformance.py check`.
        S3a: the fresh reviewer rejects in round 2 and approves in round 3. S3b: a second fresh
        reviewer answers round 3 under `review.max_rounds: 3`. MUTANT: the record logs `admitted`
        for the one REJECT `answered_reject` returns only, so round 1's REJECT is unanswered
        again in run 2. Each case logs one `admitted` event per REJECT answered through a line."""
        # S3a
        root = self._rejected()
        self._fresh_for_reject(root)
        self._rec(root, "reject", f"qa-seat-{UNIT}-rb")
        self._rec(root, "approve", f"qa-seat-{UNIT}-rb")
        self.assertEqual(0, self._done(root).returncode)
        self.assertEqual(0, _cli("conformance.py", root, "check").returncode)
        self.assertEqual(["qa-seat-ra"], [r["reject_reviewer"] for r in self._admitted(root)])
        after = self._next_run_is_conformant(root)
        self.assertEqual(0, after.returncode, after.stdout + after.stderr)
        # S3b
        root = self._rejected("review:\n  max_rounds: 3\n")
        self._fresh_for_reject(root)
        self._rec(root, "reject", f"qa-seat-{UNIT}-rb")
        self._fresh_for_reject(root, round=3)
        self._rec(root, "approve", f"qa-seat-{UNIT}-rc")
        self.assertEqual(0, self._done(root).returncode)
        self.assertEqual(["qa-seat-ra", f"qa-seat-{UNIT}-rb"],
                         [r["reject_reviewer"] for r in self._admitted(root)])
        after = self._next_run_is_conformant(root)
        self.assertEqual(0, after.returncode, after.stdout + after.stderr)
        # a LATER run's APPROVE still leaves the REJECT unanswered (AC1)
        late = self._rejected()
        self._fresh_for_reject(late)
        _live("lib.run_state").close_run(late, "stopped")
        _live("lib.run_state").open_run(late, batch=[UNIT], goal="g")
        self.assertEqual(0, _record(late, "approve", f"qa-seat-{UNIT}-rb").returncode)
        self.assertNotEqual(0, self._done(late).returncode)
        self.assertEqual([], self._admitted(late))

    def test_a_reject_answered_by_its_own_reviewer_logs_no_admission(self) -> None:
        """BG1808 round 3. MUTANT: the own-reviewer skip in `critic.py record` removed, so a
        reviewer answering its own REJECT while a fresh line names it logs an `admitted` event
        that later widens the line. The control: a fresh reviewer's APPROVE logs one."""
        root = self._rejected()
        self._fresh_for_reject(root)
        self._rec(root, "approve", "qa-seat-ra")
        self.assertEqual([], self._admitted(root))
        other = self._rejected()
        self._fresh_for_reject(other)
        self._rec(other, "approve", f"qa-seat-{UNIT}-rb")
        self.assertEqual(1, len(self._admitted(other)))

    def test_an_admission_for_another_unit_or_reject_does_not_admit_a_later_run(self) -> None:
        """BG1808 round 3, M5. MUTANT: the `names(r)` filter on `admitted` events in
        `lanes.fresh_reviewer_for` reduced to the event kind, so any admission in the line's run
        admits a later run's APPROVE. Run 1 holds the line for US0101's REJECT, an admission for
        US0102 and one for another REJECT of US0101; run 2 is open."""
        run_state, lanes = _live("lib.run_state"), _live("lib.lanes")
        root = self._rejected()
        row = _live("critic").verdict_for(root, UNIT)
        self._fresh_for_reject(root)
        lanes.record_admitted(root, "US0102", row)
        lanes.record_admitted(root, UNIT, {"reviewer": "qa-seat-other", "date": row["date"]})
        run_state.close_run(root, "stopped")
        run_state.open_run(root, batch=[UNIT], goal="g")
        self.assertFalse(lanes.fresh_reviewer_for(root, UNIT, row))
        self.assertEqual(0, _record(root, "approve", f"qa-seat-{UNIT}-rb").returncode)
        blocked = self._done(root)
        self.assertNotEqual(0, blocked.returncode, blocked.stdout)
        self.assertIn("unanswered delivery REJECT", blocked.stdout + blocked.stderr)

    def test_a_fresh_approve_admits_its_reject_while_another_seats_reject_stands(self) -> None:
        """BG1808 round 4, S7, through `critic.py record`, `transition.py` and `conformance.py
        check`. Run 1: the engineering reviewer rejects twice, the second REJECT carrying the unit
        at the cap. Run 2, the unit in the batch: qa-seat-ra rejects, a fresh line names that
        REJECT, and qa-seat-US0101-rb's APPROVE is admitted through it while the engineering
        REJECT still stands; the engineering carry-exit APPROVE then lands and Done passes. MUTANT:
        `critic.py record` bounds the admissions by `verdict_for`, which returns the standing
        engineering REJECT, so no `admitted` event is logged and run 3 (batch US0999) fails
        conformance. The control: the ledger without the fresh line is not conformant."""
        run_state = _live("lib.run_state")
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name).resolve()
        _project(root)
        for _ in range(2):
            self._rec(root, "reject", "engineering-seat-ea")
        run_state.close_run(root, "stopped")
        run_state.open_run(root, batch=[UNIT], goal="g")
        self._rec(root, "reject", "qa-seat-ra")
        self._fresh_for_reject(root)
        self._rec(root, "approve", f"qa-seat-{UNIT}-rb")
        self.assertEqual(["qa-seat-ra"], [r["reject_reviewer"] for r in self._admitted(root)])
        self._rec(root, "approve", "engineering-seat-ea")
        done = self._done(root)
        self.assertEqual(0, done.returncode, done.stdout + done.stderr)
        run_state.close_run(root, "stopped")
        run_state.open_run(root, batch=["US0999"], goal="g")
        after = _cli("conformance.py", root, "check")
        self.assertEqual(0, after.returncode, after.stdout + after.stderr)
        (root / _live("lib.lanes").AGENTS_LOG).unlink()  # control: without the lane's log
        bare = _cli("conformance.py", root, "check")
        self.assertNotEqual(0, bare.returncode, bare.stdout)


if __name__ == "__main__":
    unittest.main()
