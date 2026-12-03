"""US1373: a lane resumes an agent only while its prompt cache is likely warm.

A cold resume rewrites the agent's whole context (CR0761). `sprint lane brief --repair` and
`sprint drive step` now read the finish time of the unit's last agent against the role's cache
lifetime (`routing.cache_minutes`, five minutes by default): within it they say to resume, past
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
        self.assertIn(f"Unit: {UNIT} ", out)
        self.assertIn(f"[new] {FINDING}", out)
        self.assertEqual({"resumed": 0, "fresh": 1},
                         lanes.agent_counts(root, _live("lib.run_state").read(root)["run_id"]))
        warm = self._rejected("routing:\n  cache_minutes:\n    repair: 2\n")
        lanes.record_agent(warm, UNIT, "builder", "finish", at=_ago(1))
        self.assertIn("Agent: resume the builder", self._lines(_repair_brief(warm)[1])[0])

    def test_within_the_cache_lifetime_the_lane_resumes_the_agent(self) -> None:
        """AC2. MUTANT: a change that starts a fresh agent whatever the time, which loses the
        warm cache. The control: the same finish time, two hours back, against the default
        five minutes is told to start fresh."""
        lanes = _live("lib.lanes")
        root = self._rejected()
        lanes.record_agent(root, UNIT, "builder", "finish", at=_ago(1))
        rc, out, err = _repair_brief(root)
        self.assertEqual(0, rc, out + err)
        said = self._lines(out)
        self.assertEqual(1, len(said), out)
        self.assertIn(f"resume the builder that built {UNIT}", said[0])
        self.assertIn("within the 5-minute cache lifetime", said[0])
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


if __name__ == "__main__":
    unittest.main()
