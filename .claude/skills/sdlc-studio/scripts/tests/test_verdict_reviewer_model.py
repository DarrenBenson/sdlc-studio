"""A recorded verdict states the reviewing agent's model and harness, or `unknown`.

`critic.py record --from-verdict` reads the model id from the briefed reviewer agent's own
transcript, never from the main thread or configuration, and writes it after the writer tokens
of the row's `Source` cell with the harness. A store that gives neither records `unknown` and
still records. A row recorded before the tokens existed reads `unknown` and keeps its identity.

Every case drives the shipped `critic.py` in a throwaway project; transcripts are fixtures.
"""
# test-census-subject: .claude/skills/sdlc-studio/scripts/lib/verdict_provenance.py
from __future__ import annotations

import contextlib
import hashlib
import io
import os
import subprocess
import sys
import tempfile
import unittest
import unittest.mock
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import loader  # noqa: E402
import test_lane_accept as lane_base  # noqa: E402
from test_critic_verdict_provenance import (  # noqa: E402
    _block, _brief, _critic, _env, _project, _session, _show_line)

critic = loader.load_script("critic")
MAIN_MODEL, REVIEWER_MODEL, DEFAULT_MODEL = ("claude-sonnet-5-5", "claude-haiku-5",
                                             "claude-opus-5-5")


def _retarget(t, agent, model: str | None) -> None:
    """Make every record of `agent`'s transcript (None: the main thread) name `model`, or none."""
    swap = f'"model":"{model}",' if model else ""
    t.files[agent] = [ln.replace(f'"model":"{DEFAULT_MODEL}",', swap) for ln in t.files[agent]]


class _BoundVerdict(unittest.TestCase):

    def _bound(self, d: str, unit: str = "US0001"):
        base = Path(d)
        root, cwd, home = base / "proj", base / "elsewhere", base / "home"
        for p in (root, cwd, home):
            p.mkdir()
        _project(root, unit)
        path, stem, argv = _brief(cwd, root, unit)
        written = _block(unit, stem)
        path.write_text(written, encoding="utf-8")
        return base, root, cwd, home, path, argv, written

    def _record(self, cwd, root, argv, env):
        r = _critic(cwd, *argv, "--reviewer", "qa-seat", "--author", "builder (engineering)",
                    "--root", str(root), env=env)
        self.assertEqual(0, r.returncode, r.stdout + r.stderr)
        return r


class ReviewerModelTests(_BoundVerdict):

    def test_a_bound_row_names_the_reviewing_agents_model_and_harness(self) -> None:
        """AC1. Mutants: the main thread's model written for the row; no model token; `show`
        silent on it."""
        with tempfile.TemporaryDirectory() as d:
            base, root, cwd, home, path, argv, written = self._bound(d)
            t = _session(base / "t", root, path, written)
            _retarget(t, None, MAIN_MODEL)
            _retarget(t, "r1", REVIEWER_MODEL)
            r = self._record(cwd, root, argv, _env(t.flush(), home))
            row = critic.read_verdicts(root)[-1]
            got = critic.row_models(row)
            self.assertEqual((REVIEWER_MODEL, "claude"), (got["reviewer_model"], got["harness"]))
            self.assertEqual(["harness:claude", f"reviewer-model:{REVIEWER_MODEL}"],
                             row["source"].split()[-2:])
            self.assertNotIn(MAIN_MODEL, row["source"])
            self.assertIn(REVIEWER_MODEL, r.stdout)
            line = _show_line(cwd, root, "US0001")
            self.assertIn(REVIEWER_MODEL, line)
            self.assertIn("claude", line)
            self.assertNotIn(MAIN_MODEL, line)

    def test_a_store_giving_no_model_records_unknown(self) -> None:
        """AC2. Mutants: a guessed model; a blank cell; the record refused."""
        with tempfile.TemporaryDirectory() as d:
            base, root, cwd, home, path, argv, written = self._bound(d)
            folder = _session(base / "t1", root, path, written).flush()
            r = self._record(cwd, root, argv, _env(folder, home, harness="cursor"))
            got = critic.row_models(critic.read_verdicts(root)[-1])
            self.assertEqual(("unknown", "cursor"), (got["reviewer_model"], got["harness"]))
            self.assertRegex(r.stdout, r"its model is unknown on cursor: cursor's store is not")
        with tempfile.TemporaryDirectory() as d:
            base, root, cwd, home, path, argv, written = self._bound(d)
            t = _session(base / "t2", root, path, written)
            _retarget(t, "r1", None)
            r = self._record(cwd, root, argv, _env(t.flush(), home))
            row = critic.read_verdicts(root)[-1]
            self.assertIn("reviewer-model:unknown", row["source"].split())
            self.assertIn("agent:r1", row["source"].split())
            self.assertEqual("unknown", critic.row_models(row)["reviewer_model"])
            self.assertRegex(r.stdout, r"model is unknown on claude: agent r1's transcript "
                                       r"names no model")

    def test_an_older_row_reads_unknown_and_its_identity_holds(self) -> None:
        """AC3. Mutants: an old row raising; Source or Issues read as a model; `Source` added to
        the identity digest."""
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            ledger = critic.verdicts_path(root)
            ledger.parent.mkdir(parents=True)
            ledger.write_text(
                "# Critic verdicts\n\n" + critic._TABLE
                + "| US0001 | APPROVE | qa-seat | eng-seat | 2026-01-01 | - | full | - | none |\n"
                + "| US0002 | APPROVE | qa-seat | eng-seat | 2026-01-01 | - | full "
                  "| sha256:0123456789abcdef x.txt session:s agent:a1 | none |\n"
                + "| US0003 | APPROVE | qa-seat | eng-seat | 2026-01-01 | - | full "
                  "| sha256:0123456789abcdef x.txt harness:claude reviewer-model:claude-opus-5-5 "
                  "| none |\n"
                + "| US0004 | APPROVE | qa-seat | eng-seat | 2026-01-01 | - | none |\n"
                + "| US0005 | APPROVE | qa-seat | eng-seat | 2026-01-01 | none |\n",
                encoding="utf-8")
            rows = {r["unit"]: r for r in critic.read_verdicts(root)}
            self.assertEqual(5, len(rows))
            for unit in ("US0001", "US0002", "US0004", "US0005"):
                got = critic.row_models(rows[unit])
                self.assertEqual(("unknown", "unknown"),
                                 (got["reviewer_model"], got["author_model"]), unit)
                self.assertEqual("unknown", got["harness"])
            self.assertEqual("claude-opus-5-5",
                             critic.row_models(rows["US0003"])["reviewer_model"])
            cells = ["US0001", "APPROVE", "qa-seat", "eng-seat", "2026-01-01", "", "full", "none"]
            digest = hashlib.sha256("\x1f".join(cells).encode()).hexdigest()[:16]
            self.assertEqual(digest, critic.row_identity(rows["US0001"]))
            self.assertEqual(critic.row_identity({**rows["US0003"], "source": "-"}),
                             critic.row_identity(rows["US0003"]))
            for unit, row in rows.items():
                self.assertTrue(critic.independence(row["reviewer"], row["author"],
                                                    row.get("source", ""))[0], unit)
                self.assertEqual(1, critic.rounds_spent(critic.delivery_rounds(root, unit)), unit)



class UnknownModelWarningTests(_BoundVerdict):
    """An unknown reviewer model is said when it is recorded, and the brief asks for it."""

    WARNS = r"(?m)^\s*(?:critic\.py record: )?WARNING: \S+'s reviewer model is recorded as unknown"

    def test_every_recording_route_warns_when_the_model_is_unknown(self) -> None:
        """AC1: a bound verdict file, a transcribed verdict, and `sprint.py lane accept`.
        MUTANTS: the warning only on a bound row; `lane accept` keeps record's stderr back."""
        with tempfile.TemporaryDirectory() as d:
            base, root, cwd, home, path, argv, written = self._bound(d)
            env = _env(_session(base / "t", root, path, written).flush(), home, harness="cursor")
            self.assertRegex(self._record(cwd, root, argv, env).stderr, self.WARNS)
            typed = _critic(cwd, "record", "--unit", "US0001", "--verdict", "APPROVE",
                            "--reviewer", "qa-seat", "--author", "builder (engineering)",
                            "--root", str(root), env=env)
            self.assertEqual(0, typed.returncode, typed.stderr)
            self.assertRegex(typed.stderr, self.WARNS)
        lane = lane_base.LaneAcceptTests()
        lane.setUp()
        self.addCleanup(lane._tmp.cleanup)
        verdict = lane_base._write(lane.root, "verdicts/a.txt", lane_base.APPROVE)
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err), \
                unittest.mock.patch.dict(os.environ, {
                    "SDLC_STUDIO_TRANSCRIPTS": str(lane.root / "none")}):
            lane_base.sprint.main(["lane", "accept", "--unit", lane_base.GREEN, "--verdict",
                                   str(verdict), "--reviewer", "qa-seat (qa)", "--author",
                                   lane_base.AUTHOR, "--root", str(lane.root)])
        self.assertIn("APPROVE recorded", out.getvalue() + err.getvalue())
        self.assertRegex(err.getvalue(), self.WARNS)

    def test_the_warning_names_the_flag_and_a_known_model_is_silent(self) -> None:
        """AC2. MUTANTS: the warning names no flag; it prints for a model the transcript names,
        or for one the flag gives."""
        for given in ("read", "flag", "neither"):
            with self.subTest(given=given), tempfile.TemporaryDirectory() as d:
                base, root, cwd, home, path, argv, written = self._bound(d)
                env = _env(_session(base / "t", root, path, written).flush(), home,
                           **({} if given == "read" else {"harness": "cursor"}))
                flag = ["--reviewer-model", REVIEWER_MODEL] if given == "flag" else []
                said = self._record(cwd, root, [*argv, *flag], env).stderr
                if given == "neither":
                    self.assertRegex(said, self.WARNS + ".*--reviewer-model <id>")
                else:
                    self.assertNotIn("reviewer model is recorded as unknown", said)

    def test_the_warning_names_no_step_the_ledger_refuses(self) -> None:
        """BG2157. MUTANT: the warning says to name the model by recording the verdict again. A
        bound file recorded again with the flag is refused, and the row stands as written."""
        with tempfile.TemporaryDirectory() as d:
            base, root, cwd, home, path, argv, written = self._bound(d)
            env = _env(_session(base / "t", root, path, written).flush(), home, harness="cursor")
            said = self._record(cwd, root, argv, env).stderr
            self.assertIn("This row stays as it is: give `--reviewer-model <id>` with the next "
                          "verdict you record", said)
            self.assertNotIn("critic.py record --reviewer-model", said.split("WARNING: ")[-1])
            before = critic.read_verdicts(root)
            again = _critic(cwd, *argv, "--reviewer", "qa-seat", "--author", "builder (engineering)",
                            "--root", str(root), "--reviewer-model", REVIEWER_MODEL, env=env)
            self.assertNotEqual(0, again.returncode, again.stdout)
            self.assertEqual(before, critic.read_verdicts(root))

    def test_every_recording_command_can_name_the_model(self) -> None:
        """BG2182: `sprint.py lane accept` and the close that records a review. MUTANTS: either
        drops the flag; the close writes an unknown model without a word; the close passes over
        a family setting that refuses an unknown one."""
        for given in (True, False):
            flag = ["--reviewer-model", REVIEWER_MODEL] if given else []
            want = REVIEWER_MODEL if given else "unknown"
            with self.subTest(route="lane accept", given=given):
                lane = lane_base.LaneAcceptTests()
                lane.setUp()
                self.addCleanup(lane._tmp.cleanup)
                verdict = lane_base._write(lane.root, "verdicts/a.txt", lane_base.APPROVE)
                err = io.StringIO()
                with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(err), \
                        unittest.mock.patch.dict(os.environ, {
                            "SDLC_STUDIO_TRANSCRIPTS": str(lane.root / "none")}):
                    lane_base.sprint.main(["lane", "accept", "--unit", lane_base.GREEN, "--verdict",
                                           str(verdict), "--reviewer", "qa-seat (qa)", "--author",
                                           lane_base.AUTHOR, "--root", str(lane.root), *flag])
                self.assertEqual(want, critic.row_models(
                    critic.read_verdicts(lane.root)[-1])["reviewer_model"], err.getvalue())
                (self.assertNotRegex if given else self.assertRegex)(err.getvalue(), self.WARNS)
            for script, close in (("artifact.py", ["close"]), ("transition.py", ["set", "--status", "Won't Implement"])):
                with self.subTest(route=script, given=given), tempfile.TemporaryDirectory() as d:
                    _base, root, *_rest = self._bound(d)
                    status = ["--status", "Won't Implement"] if script == "artifact.py" else []
                    done = subprocess.run(
                        [sys.executable, str(loader.SCRIPTS_DIR / script), *close, *status, "--id", "US0001",
                         "--verdict", "APPROVE", "--reviewer", "qa-seat (qa)", "--author",
                         "builder (engineering)", "--root", str(root), *flag],
                        capture_output=True, text=True)
                    rows = critic.read_verdicts(root)
                    self.assertTrue(rows, done.stderr)
                    self.assertEqual(want, critic.row_models(rows[-1])["reviewer_model"], done.stderr)
                    (self.assertNotRegex if given else self.assertRegex)(done.stderr, self.WARNS)

    def _close(self, root, script, status, *flag):
        argv = ["close"] if script == "artifact.py" else ["set"]
        return subprocess.run(
            [sys.executable, str(loader.SCRIPTS_DIR / script), *argv, "--status", status, "--id",
             "US0001", "--verdict", "APPROVE", "--reviewer", "qa-seat (qa)", "--author",
             "builder (engineering)", "--root", str(root), *flag], capture_output=True, text=True)

    def test_a_close_holds_the_model_to_a_plain_id(self) -> None:
        """BG2182, round 2. Both closes take the value as `critic.py record` does. MUTANTS: either
        close writes it unchecked, so a second token is a waiver nobody gave; the placeholder a
        brief prints is recorded as a model."""
        for script in ("artifact.py", "transition.py"):
            for value in ("claude opus 5", "gpt-5 family-waiver:D9", "gpt-5.4 author-model:claude-x"):
                with self.subTest(script=script, value=value), tempfile.TemporaryDirectory() as d:
                    root = self._bound(d)[1]
                    done = self._close(root, script, "Won't Implement", "--reviewer-model", value)
                    self.assertEqual(2, done.returncode, done.stderr)
                    self.assertIn("is not a plain id", done.stderr)
                    self.assertEqual([], critic.read_verdicts(root))
            with self.subTest(script=script, value="placeholder"), tempfile.TemporaryDirectory() as d:
                root = self._bound(d)[1]
                done = self._close(root, script, "Won't Implement", "--reviewer-model", "<model id>")
                self.assertRegex(done.stderr, self.WARNS)
                self.assertEqual("unknown", critic.row_models(
                    critic.read_verdicts(root)[-1])["reviewer_model"])

    def test_a_refused_close_warns_of_no_row(self) -> None:
        """BG2182, round 2. MUTANT: the transition says a row stays as it is, and withdraws it."""
        with tempfile.TemporaryDirectory() as d:
            root = self._bound(d)[1]
            done = self._close(root, "transition.py", "Done")
            self.assertEqual(1, done.returncode, done.stdout + done.stderr)
            self.assertEqual([], critic.read_verdicts(root))
            self.assertNotRegex(done.stderr, self.WARNS)

    def test_a_close_that_fails_with_its_row_kept_warns(self) -> None:
        """BG2186. An index that is not UTF-8 fails the move after its status write, which keeps the
        verdict. MUTANT: the row is left reading `unknown` without a word."""
        for flag in ((), ("--reviewer-model", REVIEWER_MODEL)):
            with self.subTest(flag=flag), tempfile.TemporaryDirectory() as d:
                root = self._bound(d)[1]
                (root / "sdlc-studio" / "stories" / "_index.md").write_bytes(b"| US0001 | \xff |\n")
                done = self._close(root, "transition.py", "Won't Implement", *flag)
                self.assertEqual(1, done.returncode, done.stdout + done.stderr)
                self.assertEqual(1, len(critic.read_verdicts(root)))
                (self.assertNotRegex if flag else self.assertRegex)(done.stderr, self.WARNS)

    def test_a_failed_carry_warns_of_the_row_it_keeps(self) -> None:
        """BG2188. A REJECT at the cap is written before its carry. MUTANT: `critic.py record`, or the
        close, passes over the unknown model when the carry fails."""
        import artifact
        import critic as live  # the module the close imports
        args = ["--id", "US0001", "--verdict", "REJECT", "--reviewer", "qa-seat (qa)", "--author",
                "builder (engineering)", "--issues", "[regression] it breaks"]
        for main, argv in ((live.main, ["record", "--unit", *args[1:]]),
                           (artifact.main, ["close", "--status", "Won't Implement", *args])):
            for flag in ([], ["--reviewer-model", REVIEWER_MODEL]):
                with self.subTest(route=argv[0], flag=flag), tempfile.TemporaryDirectory() as d, \
                        unittest.mock.patch.object(live, "_carry_if_capped", side_effect=live.CarryFailed(
                            "the carry broke")):
                    root, err = self._bound(d)[1], io.StringIO()
                    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(err), \
                            contextlib.suppress(live.CarryFailed, SystemExit):
                        main([*argv, "--root", str(root), *flag])
                    self.assertEqual(1, len(live.read_verdicts(root)), err.getvalue())
                    (self.assertNotRegex if flag else self.assertRegex)(err.getvalue(), self.WARNS)

    def test_the_briefs_record_command_carries_the_flag(self) -> None:
        """AC3, for a brief of one unit and of several. Run as printed, the unfilled value is no
        model. MUTANTS: the flag dropped; the placeholder refused, or recorded as a model id."""
        with tempfile.TemporaryDirectory() as d:
            base, root, cwd, home, path, argv, written = self._bound(d)
            self.assertEqual("<model id>", argv[argv.index("--reviewer-model") + 1])
            env = _env(_session(base / "t", root, path, written).flush(), home, harness="cursor")
            self.assertRegex(self._record(cwd, root, argv, env).stderr, self.WARNS)
            self.assertEqual("unknown", critic.row_models(
                critic.read_verdicts(root)[-1])["reviewer_model"])
            story = next((root / "sdlc-studio" / "stories").glob("US0001*.md"))
            second = story.with_name(story.name.replace("US0001", "US0002"))
            second.write_text(story.read_text(encoding="utf-8").replace("US0001", "US0002"),
                              encoding="utf-8")
            both = _critic(cwd, "brief", "--unit", "US0001", "--unit", "US0002", "--seat", "qa",
                           "--root", str(root), env=env)
            self.assertEqual(0, both.returncode, both.stderr)
            self.assertEqual(2, both.stderr.count("--reviewer-model '<model id>'"), both.stderr)


if __name__ == "__main__":
    unittest.main()
