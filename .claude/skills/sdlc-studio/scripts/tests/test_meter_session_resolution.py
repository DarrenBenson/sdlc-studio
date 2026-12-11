"""The token meter reads the LIVE session's transcript, never a frozen one.

A session started in another repository files its transcript under that repository's folder of
the harness's store, while the repository's own folder may hold only an old, finished session.
The meter used to read the own folder's newest file whatever its age, so every stamp read the same
count and the run's spend read zero. The resolution pinned here:

* `SDLC_STUDIO_TRANSCRIPTS` (or an explicit folder) wins, as it always did;
* otherwise the repository's own folder's newest transcript is the session when it was written
  since the run opened (within `LIVE_WITHIN_SECONDS` of now while none is open);
* otherwise a transcript of any other folder of the store, written since then, whose records work
  under this repository's root (a `cwd` below it, or a tool call naming a path below it), the
  newest first;
* otherwise nothing: the stamp is not taken, the plan warns, and the cost reads NOT MEASURED.

Every fixture is a throwaway store under a temporary HOME. Run from the repo root:
    pytest .claude/skills/sdlc-studio/scripts/tests/test_meter_session_resolution.py
"""
# test-census-subject: .claude/skills/sdlc-studio/scripts/lib/run_state.py
from __future__ import annotations

import contextlib
import io
import json
import os
import sys
import tempfile
import time
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_meter_reads_true as meter  # noqa: E402 - the harness transcript fixture, shared
from lib import cost_anatomy, run_state, token_meters  # noqa: E402

_NO_HARNESS = mock.patch.dict(os.environ)
LONG_AGO = 3 * 24 * 3600


def setUpModule() -> None:
    _NO_HARNESS.start()
    for name in token_meters.selection_variables():
        os.environ.pop(name, None)


def tearDownModule() -> None:
    _NO_HARNESS.stop()


def _iso(at: datetime) -> str:
    return at.isoformat(timespec="milliseconds").replace("+00:00", "Z")


class LiveSessionTests(unittest.TestCase):
    """The meter's session is the live one, wherever the harness filed it."""

    def setUp(self) -> None:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = Path(tmp.name)
        self.home = self.tmp / "home"
        self.store = self.home / ".claude" / "projects"
        self.store.mkdir(parents=True)
        env = mock.patch.dict(os.environ, {"HOME": str(self.home)})
        env.start()
        self.addCleanup(env.stop)
        os.environ.pop(run_state.TRANSCRIPTS_ENV, None)
        self.root = self.tmp / "repo"
        (self.root / "sdlc-studio" / "bugs").mkdir(parents=True)
        (self.root / "src").mkdir()
        (self.root / "src" / "bg1.py").write_text("", encoding="utf-8")
        (self.root / "sdlc-studio" / "bugs" / "BG0001-x.md").write_text(
            "# BG0001: b\n\n> **Status:** Open\n> **Severity:** Medium\n> **Affects:** src/bg1.py\n"
            "> **Points:** 2\n\n## Acceptance Criteria\n\n### AC1: it behaves\n\n"
            "- **Verify:** shell true\n", encoding="utf-8")
        self.own = self.store / run_state.harness_project_slug(self.root)
        self.other = self.store / "-work-other-repo"
        self.sprint = meter._live("sprint")

    # ----- fixtures -----

    def _write(self, folder: Path, name: str, messages: list[tuple], *, cwd: str,
               calls: str | None = None, text: str | None = None, age: float | None = None
               ) -> Path:
        """A session transcript of `messages` (id, usage, when) in `folder`. Each assistant
        record carries `cwd`; the first also carries a tool call naming the path `calls`, or a
        text block quoting `text`. `age` backdates the file's modification time, in seconds."""
        folder.mkdir(parents=True, exist_ok=True)
        path = folder / f"{name}.jsonl"
        lines = []
        for n, (msg_id, usage, at) in enumerate(messages):
            content: list = [{"type": "text", "text": text if (text and n == 0) else "ok"}]
            if calls and n == 0:
                content.append({"type": "tool_use", "name": "Read",
                                "input": {"file_path": f"{calls}/src/bg1.py"}})
            lines.append(json.dumps({
                "type": "assistant", "cwd": cwd, "timestamp": _iso(at),
                "message": {"id": msg_id, "model": meter.MODEL, "role": "assistant",
                            "content": content, "usage": dict(usage)}}))
        with path.open("a", encoding="utf-8") as fh:
            fh.write("\n".join(lines) + "\n")
        if age is not None:
            then = time.time() - age
            os.utime(path, (then, then))
        return path

    def _frozen(self, name: str = "old-session") -> Path:
        """The repository's own folder holding one session written three days ago."""
        at = datetime.now(timezone.utc) - timedelta(seconds=LONG_AGO)
        return self._write(self.own, name, [("f1", meter.MAIN_1, at)],
                           cwd=str(self.root), age=LONG_AGO)

    def _live(self, msgs: list[tuple] | None = None, name: str = "live-session",
              folder: Path | None = None, **kw) -> Path:
        now = datetime.now(timezone.utc)
        msgs = msgs or [("l1", meter.MAIN_1, now)]
        return self._write(folder or self.other, name, msgs, cwd="/work/other-repo",
                           calls=kw.pop("calls", str(self.root)), **kw)

    def _open(self) -> dict:
        run_state.open_run(str(self.root), batch=["BG0001"], goal="g")
        return run_state.read(self.root)

    def _plan(self) -> tuple[int, str]:
        buf = io.StringIO()
        with mock.patch.object(sys, "stdin", io.StringIO("")), \
                contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
            rc = self.sprint.main(["plan", "--bugs", "Open", "--write", "--no-fetch",
                                   "--sprint-goal", "every open bug is fixed",
                                   "--root", str(self.root)])
        return rc, buf.getvalue()

    # ----- the criteria -----

    def test_a_frozen_own_folder_transcript_yields_to_the_live_one(self) -> None:
        """AC1. MUTANTS: the own folder's newest file read whatever its age; the other folders
        searched only when the own folder is absent; the live file's count read once and not
        again as it grows."""
        frozen = self._frozen()
        live = self._live()
        state = self._open()
        stamps = state[run_state.TOKEN_STAMPS]
        self.assertEqual([s["kind"] for s in stamps], ["open"], state)
        self.assertEqual(stamps[0]["source"], str(live), "the open stamp names the live file")
        self.assertNotEqual(stamps[0]["source"], str(frozen))
        self._write(self.other, "live-session", [("l2", meter.MAIN_2, datetime.now(timezone.utc))],
                    cwd="/work/other-repo")
        stamp = run_state.stamp_tokens(str(self.root), "report")
        self.assertIsNotNone(stamp)
        self.assertEqual(stamp["source"], str(live))
        self.assertGreater(stamp["tokens"], stamps[0]["tokens"], "the count grows with the file")

    def test_no_live_transcript_is_unmeasured_and_warns(self) -> None:
        """AC2. MUTANTS: the frozen file's count stamped; the warning silent when the folder
        exists; the total read as 0 rather than None."""
        self._frozen()
        self._write(self.other, "elsewhere", [("e1", meter.MAIN_1, datetime.now(timezone.utc))],
                    cwd="/work/other-repo", calls=str(self.root), age=LONG_AGO)
        rc, out = self._plan()
        self.assertEqual(rc, 0, out)
        state = run_state.read(self.root)
        self.assertTrue(state.get("run_id"), out)
        self.assertEqual(state.get(run_state.TOKEN_STAMPS), [], "no stamp from a frozen file")
        said = " ".join(out.split())
        self.assertIn(f"{run_state.TRANSCRIPTS_ENV}=", said, "the warning names the variable")
        self.assertIn("NOT MEASURED", said)
        self.assertIsNone(run_state.stamp_tokens(str(self.root), "report"))
        total = run_state.run_token_total(run_state.read(self.root))
        self.assertIsNone(total["tokens"], "unmeasured is None, never 0")
        self.assertIsNone(total["priced"])
        spend = run_state.spend_now(str(self.root), run_state.read(self.root))
        self.assertIsNone(spend["priced"])
        self.assertIn(run_state.TRANSCRIPTS_ENV, spend["reason"] + said)

    def test_a_close_with_no_live_transcript_warns_and_reads_not_measured(self) -> None:
        """AC2, at the close. MUTANT: the close takes no reading and says nothing."""
        self._frozen()
        cr = meter._live("test_close_cost_regression")
        rc, out = self._plan()
        self.assertEqual(rc, 0, out)
        retros = self.root / "sdlc-studio" / "retros"
        retros.mkdir(parents=True, exist_ok=True)
        (retros / f"{cr.RETRO}-cost.md").write_text(
            cr.RETRO_TEXT.replace("US0101, US0102, US0103", "BG0001"), encoding="utf-8")
        err = io.StringIO()
        with cr._chain_green(self.sprint, real=()), contextlib.redirect_stderr(err), \
                contextlib.redirect_stdout(io.StringIO()), \
                mock.patch.object(sys, "stdin", io.StringIO("")):
            self.sprint.main(["close", "--retro", cr.RETRO, "--goal-verdict", "achieved",
                              "--note", "the batch shipped", "--root", str(self.root)])
        said = " ".join(err.getvalue().split())
        self.assertIn("no closing token reading could be taken", said)
        self.assertIn(f"{run_state.TRANSCRIPTS_ENV}=", said)
        self.assertIn("NOT MEASURED", said)
        page = meter._live("sprint_report").build_report(self.root, cr.RETRO)
        rows = next(x for x in page["sections"] if x["key"] == "estimates")["rows"]
        row = next(r for r in rows if r["est_measure"]["value"] == "Priced cost")
        self.assertNotEqual(row["est_actual"]["value"], 0, row)
        self.assertIn("NOT MEASURED", str(row["est_actual"]["value"]).upper(), row)

    def test_a_cross_source_run_is_priced_from_its_window(self) -> None:
        """AC3. MUTANTS: the closing count minus the baseline's, taken from two files; the
        records before the run's start counted; a closing source with no opening reading left
        uncovered, so the total reads None."""
        base = self._write(self.own, "baseline-session",
                           [("b1", meter.MAIN_1, datetime.now(timezone.utc))],
                           cwd=str(self.root))
        with mock.patch.dict(os.environ, {run_state.TRANSCRIPTS_ENV: str(self.own)}):
            started = self._open()
        self.assertEqual(started[run_state.TOKEN_STAMPS][0]["source"], str(base))
        begun = datetime.fromisoformat(started["started_at"].replace("Z", "+00:00"))
        before = [("w0", meter.AGENT_A, begun - timedelta(minutes=10))]
        inside = [("w1", meter.MAIN_1, begun + timedelta(seconds=20)),
                  ("w2", meter.MAIN_2, begun + timedelta(seconds=40))]
        live = self._live(before + inside)
        stamp = run_state.stamp_tokens(str(self.root), "report")
        self.assertEqual(stamp["source"], str(live))
        total = run_state.run_token_total(run_state.read(self.root))
        window = meter._sum(meter.MAIN_1, meter.MAIN_2)
        self.assertEqual(total["tokens"], meter._tokens(window), total)
        self.assertEqual(total["priced"], meter._priced(window), total)
        self.assertEqual(total["sessions"], [str(live)], "one session covers the run")
        run_state.stamp_tokens(str(self.root), "report")
        kinds = [s["kind"] for s in run_state.read(self.root)[run_state.TOKEN_STAMPS]
                 if s["source"] == str(live)]
        self.assertEqual(kinds, [run_state.WINDOW_OPEN, "report", "report"],
                         "the session opens once, on its first reading")

    def test_a_session_begun_after_the_run_opened_is_counted_whole(self) -> None:
        """MUTANT: a closing source with no record at or before the start is left with no
        opening reading, so the run's total reads None."""
        self._frozen()
        started = self._open()
        begun = datetime.fromisoformat(started["started_at"].replace("Z", "+00:00"))
        self._live([("n1", meter.MAIN_1, begun + timedelta(seconds=5)),
                    ("n2", meter.MAIN_2, begun + timedelta(seconds=9))])
        self.assertIsNotNone(run_state.stamp_tokens(str(self.root), "report"))
        total = run_state.run_token_total(run_state.read(self.root))
        whole = meter._sum(meter.MAIN_1, meter.MAIN_2)
        self.assertEqual(total["priced"], meter._priced(whole), total)

    def test_cost_anatomy_reads_the_live_session(self) -> None:
        """AC4. MUTANT: `anatomy` reads the own folder's newest file."""
        self._frozen()
        live = self._live()
        got = cost_anatomy.anatomy(str(self.root))
        self.assertEqual(Path(got["source"]), live)
        ctx = cost_anatomy.session_context(str(self.root))
        self.assertEqual(ctx["source"], str(live))

    # ----- how a reviewer would break it -----

    def test_the_newest_of_two_live_candidates_is_chosen(self) -> None:
        self._frozen()
        older = self._live(name="older", age=120)
        newer = self._live(name="newer", age=5)
        self.assertEqual(run_state.resolve_session(str(self.root))[0], newer)
        self.assertNotEqual(older, newer)

    def test_a_candidate_quoting_the_root_in_text_only_is_not_live(self) -> None:
        self._frozen()
        self._live(calls="/somewhere/else", text=f"I looked at {self.root}/src/bg1.py")
        file, _folder, reason = run_state.resolve_session(str(self.root))
        self.assertIsNone(file)
        self.assertIn(run_state.TRANSCRIPTS_ENV, reason)

    def test_a_sibling_repository_sharing_the_root_as_a_prefix_is_not_this_one(self) -> None:
        self._frozen()
        self._live(calls=f"{self.root}-two")
        self.assertIsNone(run_state.resolve_session(str(self.root))[0])

    def test_a_cwd_beside_the_root_is_not_below_it(self) -> None:
        self._frozen()
        self._write(self.other, "beside", [("b1", meter.MAIN_1, datetime.now(timezone.utc))],
                    cwd=f"{self.root}-two/src")
        self.assertIsNone(run_state.resolve_session(str(self.root))[0])

    def test_a_cwd_below_the_root_marks_the_session_as_working_here(self) -> None:
        self._frozen()
        live = self._write(self.other, "cwd-session",
                           [("c1", meter.MAIN_1, datetime.now(timezone.utc))],
                           cwd=f"{self.root}/.claude/worktrees/agent-x")
        self.assertEqual(run_state.resolve_session(str(self.root))[0], live)

    def test_the_own_folders_live_transcript_is_still_read(self) -> None:
        live = self._write(self.own, "mine", [("m1", meter.MAIN_1, datetime.now(timezone.utc))],
                           cwd=str(self.root), age=30)
        self._live(age=1)       # a newer one elsewhere that does work here: the newer wins
        self.assertNotEqual(run_state.resolve_session(str(self.root))[0], live)
        for f in self.other.glob("*.jsonl"):
            f.unlink()
        self.assertEqual(run_state.resolve_session(str(self.root))[0], live)
        self.assertEqual(run_state.session_tokens(str(self.root))["source"], str(live))

    def test_a_transcript_last_written_before_the_run_opened_is_rejected(self) -> None:
        live = self._live()
        self._open()
        self.assertEqual(run_state.resolve_session(str(self.root))[0], live)
        then = time.time() - 600          # the run opened after this file was last written
        os.utime(live, (then, then))
        self.assertIsNone(run_state.resolve_session(str(self.root))[0])
        self.assertIsNone(run_state.stamp_tokens(str(self.root), "report"))

    def test_the_variable_wins_over_a_live_candidate_and_a_frozen_folder(self) -> None:
        frozen = self._frozen()
        self._live()
        with mock.patch.dict(os.environ, {run_state.TRANSCRIPTS_ENV: str(self.own)}):
            file, folder, reason = run_state.resolve_session(str(self.root))
            self.assertEqual((file, folder, reason), (frozen, self.own, None))
            self.assertEqual(run_state.session_tokens(str(self.root))["source"], str(frozen))

    def test_an_empty_store_reads_as_no_directory(self) -> None:
        file, folder, reason = run_state.resolve_session(str(self.root))
        self.assertIsNone(file)
        self.assertIn("no harness transcript directory", reason)
        self.assertIsNone(run_state.session_tokens(str(self.root))["tokens"])


if __name__ == "__main__":
    unittest.main()
