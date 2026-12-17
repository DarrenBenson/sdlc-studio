"""BG0985: `sprint close --dry-run` previews a non-blocking pre-flight row as what it is.

The pre-flight carries rows that say they do not hold the close (the gate's review-current lane
reports cadence debt and lets the close proceed). The dry run copied every row into its preview
as a refusal, so it printed `STOP gate: ... (reported, not blocking)`, counted a refusal and
exited 1 for a close that would proceed. Driven through `sprint.main(["close", "--dry-run"])` on
the lean close fixture with every chain step stubbed green and the pre-flight's rows fixed, so
the pre-flight row is the only thing the preview can refuse on.

BG1851 adds two of the preview's disagreements with the real close: reconcile drift (the close
carries it as a known issue) and the validate lane's scope (the preview's pre-flight judged the
whole workspace on a clean tree).

BG1945 ends the row-at-a-time fixes: `cmd_close` runs every chain step and carries each failure
to the report, so a failing chain step, or a pre-flight row for a chain step (a gate lane, an
uncovered unit, a checklist row, a stop-ship ruling), previews as carried. Per D0734 a held row
keeps its STOP only where `cmd_close` stops before its chain: no run state, no sprint goal, a
retro unnamed or not found, an unjudged goal, or a stage no list names. A status, Done-gate or
installed-copy row is a note.

MUTANTS, each of which a test here fails on: (1) every row is a refusal again; (2) the advisory
row is dropped from the preview rather than shown; (3) every row is advisory, so a blocking row
previews as a pass; (4) the gate step is left out whenever the pre-flight carries any gate row,
blocking or not; (5) the advisory row loses its `note` icon; (6) the advisory row is shown
without its remedy; (7) a failing chain step or a chain-stage pre-flight row previews as a STOP;
(8) a held row the close stops on previews as carried or as a note; (9) a row the close
proceeds over previews as a STOP.
"""
# test-census-subject: .claude/skills/sdlc-studio/scripts/sprint.py
from __future__ import annotations

import contextlib
import io
import json
import re
import sys
import tempfile
import unittest
import unittest.mock
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gitutil  # noqa: E402 - the confined git the fixture repo is built with
import test_lean_close as lean  # noqa: E402 - the close fixture and its green chain, shared

ADVISORY = "review-current: CADENCE DEBT (reported, not blocking) - so the close proceeds"
HELD = "review-coverage: US0101 is covered by no independent review"


def _preview(row: dict) -> tuple[int, str]:
    """`close --dry-run` over the lean fixture, its pre-flight returning `row` alone."""
    mod = lean._live("sprint")
    pre = {"blockers": [row], "ready": not row.get("blocking", True), "gate_ran": True}
    with tempfile.TemporaryDirectory() as d:
        root = Path(d)
        lean._fixture(root)
        out = io.StringIO()
        with lean._green_steps(mod), \
                unittest.mock.patch.object(mod, "close_preflight", lambda *a, **k: pre), \
                contextlib.redirect_stdout(out), contextlib.redirect_stderr(io.StringIO()):
            rc = mod.main(["close", "--retro", "RETRO0001", "--dry-run", "--root", str(root)])
    return rc, out.getvalue()


class CloseDryRunNonBlockingTests(unittest.TestCase):

    def test_advisory_row_not_a_refusal(self) -> None:
        rc, out = _preview({"stage": "gate", "detail": ADVISORY, "remedy": "refresh the anchor",
                            "blocking": False})
        self.assertNotIn("STOP", out, f"a row that holds nothing previews as a refusal:\n{out}")
        self.assertIn(ADVISORY, out, f"the advisory row is not shown at all:\n{out}")
        self.assertIn(f"  note gate, reported not blocking: {ADVISORY}\n", out,
                      f"the advisory row is not a `note` line saying it does not hold the "
                      f"close:\n{out}")
        self.assertIn(f"  note gate, reported not blocking: {ADVISORY}\n"
                      f"       -> refresh the anchor\n", out,
                      f"the advisory row lost the remedy it carries:\n{out}")
        self.assertRegex(out, r"ok   gate: ", "the gate step went missing from the preview")
        self.assertIn("dry run CLEAN", out, out)
        self.assertNotIn("refusal(s)", out, out)
        self.assertEqual(0, rc, f"a close that would proceed previews as refused:\n{out}")

    def test_blocking_row_still_refuses_outside_the_chain(self) -> None:
        """A held row the close stops on before its chain keeps its STOP, flagged or not."""
        # `later-stage` is one no list names yet. `retro` turns on the retro on disk, so
        # `RetroRowParityTests` covers it through the real pre-flight.
        for stage in ("run-state", "sprint-goal", "goal-verdict", "later-stage"):
            for flag in ({"blocking": True}, {}):
                with self.subTest(stage=stage, flag=flag):
                    rc, out = _preview({"stage": stage, "detail": HELD, "remedy": "x", **flag})
                    self.assertIn(f"STOP {stage}: {HELD}", out, out)
                    self.assertIn("dry run: 1 refusal(s)", out, out)
                    self.assertNotIn("ok   prerequisites", out,
                                     f"a STOP beside a claim that nothing stops:\n{out}")
                    self.assertEqual(1, rc, out)

    def test_a_row_the_close_proceeds_over_is_not_a_stop(self) -> None:
        """D0734: a held row the close neither stops on nor raises in a chain step."""
        for stage in ("status", "done-gate", "installed-copy"):
            with self.subTest(stage=stage):
                rc, out = _preview({"stage": stage, "detail": HELD, "remedy": "fix it"})
                self.assertIn(f"the close does not stop on it: {HELD}\n       -> fix it\n",
                              out, out)
                self.assertNotRegex(out, r"(?m)^  STOP ", out)
                self.assertEqual(0, rc, out)

    def test_chain_stage_rows_preview_as_carried(self) -> None:
        """A held row for a chain step previews as the close treats that step: carried."""
        for stage, detail in (("review-coverage", HELD), ("gate", "lint: 3 findings"),
                              ("checklist", "known-issues: BG0001 is ruled STOP-SHIP in the "
                                            "retro's carried-issues table")):
            with self.subTest(stage=stage):
                rc, out = _preview({"stage": stage, "detail": detail, "remedy": "fix it"})
                self.assertIn(f"  note {stage}, carried to the report: {detail}\n"
                              f"       -> fix it\n", out, out)
                self.assertNotRegex(out, r"(?m)^  STOP ", out)
                self.assertIn("dry run CLEAN", out, out)
                self.assertEqual(0, rc, out)


#: One compulsory row nobody has run and nobody has waived, in the shape `checklist` returns.
_NOT_RUN = {
    "items": [{"id": "tick-verification", "title": "ticked criteria are verified",
               "value": "not run", "detail": "", "state": "not-run"}],
    "outstanding": ["tick-verification"],
    "expired": [], "stop_ship": [], "pending_in_close": [],
}


def _boom(*_a, **_k):
    raise OSError("boom")


class DryRunAgreesWithCloseOnChecklistTests(unittest.TestCase):
    """The preview and the real close treat an outstanding checklist row the same way."""

    def _both(self, ck: dict | None = None, fail: bool = False
              ) -> tuple[tuple[int, str], tuple[int, str, str], str]:
        ck = ck or _NOT_RUN
        mod = lean._live("sprint")
        report = lean._live("sprint_report")

        def no_hold(*_a, **_k) -> dict:
            return {"unanswered": [], "rulings_from": None}

        with tempfile.TemporaryDirectory() as d, \
                unittest.mock.patch.object(report, "checklist", _boom if fail else
                                           (lambda *a, **k: ck)), \
                unittest.mock.patch.object(mod, "unanswered_units", no_hold):
            root = Path(d)
            lean._fixture(root)
            out = io.StringIO()
            # An uncomposable checklist makes the preflight's own row a refusal, which hides
            # the chain step's verdict: leave the preflight clean so the step is what shows.
            rows = [] if fail else mod._checklist_blockers(root, "RETRO0001", lean._read(root))
            pre = {"blockers": rows, "ready": bool(fail), "gate_ran": True}
            with lean._green_steps(mod, real=("checklist",)), \
                    unittest.mock.patch.object(mod, "close_preflight", lambda *a, **k: pre), \
                    contextlib.redirect_stdout(out), contextlib.redirect_stderr(io.StringIO()):
                dry_rc = mod.main(["close", "--retro", "RETRO0001", "--dry-run",
                                   "--root", str(root)])
            real_rc, real_out, real_err = lean._close(root, real=("checklist",))
            page = "" if fail else report.render_checklist(ck)
        return (dry_rc, out.getvalue()), (real_rc, real_out, real_err), page

    def test_outstanding_row_is_treated_alike_by_preview_and_close(self) -> None:
        (dry_rc, dry_out), (real_rc, real_out, real_err), page = self._both()
        self.assertEqual(0, real_rc, real_err)
        self.assertIn("carried to the report", real_err)
        self.assertEqual(0, dry_rc, f"the preview refuses a row the close carries:\n{dry_out}")
        self.assertNotIn("STOP", dry_out, dry_out)
        self.assertNotIn("refusal(s)", dry_out, dry_out)
        self.assertIn("carried to the report", dry_out, dry_out)
        self.assertIn("tick-verification", dry_out, dry_out)
        for text in (dry_out, real_out, real_err, page):
            self.assertNotRegex(text, r"(?i)\bclose refuses\b", text)

    def test_carried_line_has_the_note_icon_and_the_label(self) -> None:
        """Each surface on its own: the icon without the label, and the label without the
        summary sentence, would each pass a test that only reads the other."""
        (_, dry_out), _, _ = self._both()
        self.assertRegex(dry_out, r"(?m)^  note checklist, carried to the report: ", dry_out)
        self.assertNotIn("  ? ", dry_out, dry_out)

    def test_summary_states_the_count_the_close_files(self) -> None:
        for n in (1, 2):
            with self.subTest(rows=n):
                ids = ["tick-verification", "closing-review"][:n]
                ck = {**_NOT_RUN, "outstanding": ids,
                      "items": [{"id": i, "title": f"{i} title", "value": "not run",
                                 "detail": "", "state": "not-run"} for i in ids]}
                (dry_rc, dry_out), (real_rc, real_out, real_err), _ = self._both(ck)
                filed = re.search(r"finished with (\d+) known issue", real_out + real_err)
                self.assertIsNotNone(filed, real_out + real_err)
                said = re.search(r"(\d+) outstanding checklist item\(s\) above are carried",
                                 dry_out)
                self.assertIsNotNone(said, f"the preview states no count:\n{dry_out}")
                self.assertEqual(int(filed.group(1)), int(said.group(1)), dry_out)
                self.assertEqual(n, int(said.group(1)), dry_out)

    def test_uncomposable_checklist_previews_without_an_outstanding_count(self) -> None:
        (_, dry_out), (real_rc, _, real_err), _ = self._both(fail=True)
        self.assertEqual(0, real_rc, real_err)
        self.assertIn("checklist, carried to the report: the sprint checklist could not be "
                      "composed", dry_out)
        self.assertNotIn("outstanding checklist", dry_out, dry_out)

    def test_stop_ship_ruling_previews_as_the_close_carries_it(self) -> None:
        (dry_rc, dry_out), (real_rc, _, real_err), _ = self._both(
            {**_NOT_RUN, "stop_ship": ["BG0001"]})
        self.assertEqual(0, real_rc, real_err)
        self.assertRegex(real_err, r"checklist: \d+ known issue\(s\), carried to the report",
                         "the premise: the real close carries a stop-ship ruling")
        self.assertEqual(0, dry_rc, dry_out)
        self.assertNotRegex(dry_out, r"(?m)^  STOP ", dry_out)
        self.assertRegex(dry_out, r"note checklist, carried to the report: known-issues: BG0001 "
                                  r"is ruled STOP-SHIP", dry_out)

    def test_uncomposable_checklist_is_not_called_an_outstanding_item(self) -> None:
        mod = lean._live("sprint")
        steps = [{"step": "checklist", "status": "carried", "remedy": "",
                  "detail": "the sprint checklist could not be composed: OSError: boom"}]
        out = mod.dry_run_report(mod._dry_run_result(steps, None))
        self.assertNotIn("outstanding checklist", out, out)


#: A story whose Status is no status at all: one validation error, in an artefact no close of the
#: lean fixture's run touches.
_BAD_STORY = ("# US0999: stray\n\n> **Status:** Bananas\n> **Points:** 3\n> **Epic:** EP0001\n\n"
              "## Acceptance Criteria\n\n### AC1: works\n- **Verify:** shell true\n")


def _clean_repo_with_stray_error(root: Path) -> Path:
    """The lean fixture plus one invalid artefact, all committed: a CLEAN working tree."""
    lean._fixture(root)
    stray = root / "sdlc-studio" / "stories" / "US0999-stray.md"
    stray.write_text(_BAD_STORY, encoding="utf-8")
    gitutil.git(["init", "-q"], cwd=root)
    gitutil.git(["add", "-A"], cwd=root)
    gitutil.git(["commit", "-qm", "base"], cwd=root)
    return stray


def _validate_only_gate(mod):
    """`gate.run_gate` limited to the validate lane, every other argument passed through."""
    gate = lean._live("gate")
    real = gate.run_gate

    def run(root, *a, **k):
        k["only"] = ["validate"]
        # Lanes the close binds cannot be deselected, so the binding arguments are dropped;
        # `validate_scope` is the one argument under test and is passed through untouched.
        k.update(require_retro=None, require_review=False, conformance_scope=None)
        return real(root, *a, **k)
    return unittest.mock.patch.object(gate, "run_gate", run)


def _validate_rows(pre: dict) -> list[dict]:
    return [b for b in pre["blockers"] if b["stage"] == "gate"
            and b["detail"].startswith("validate:")]


class DryRunAgreesWithCloseOnReconcileAndValidateTests(unittest.TestCase):
    """BG1851: the preview and the close reach one verdict on reconcile drift and on validate."""

    def _reconcile(self, dry: bool) -> tuple[int, str, str]:
        mod = lean._live("sprint")
        # The `reconcile` the close calls is the one `sprint` bound at its import, which is not
        # `sys.modules`' entry once another test has put a fresh module there (BG1329).
        reconcile = mod.reconcile
        item = [{"kind": "epic-status-stale", "id": "EP0001", "type": "epics",
                 "fix": "set Status to Done"}]
        with tempfile.TemporaryDirectory() as d, \
                unittest.mock.patch.object(mod, "_derive_close_parents", lambda *a, **k: None), \
                unittest.mock.patch.object(reconcile, "detect_all",
                                           lambda *a, **k: ({}, item)), \
                unittest.mock.patch.object(reconcile, "derivable_request_drift",
                                           lambda *a, **k: []):
            root = Path(d)
            lean._fixture(root)
            if not dry:
                return lean._close(root, real=("reconcile",))
            out, err = io.StringIO(), io.StringIO()
            pre = {"blockers": [], "ready": True, "gate_ran": True}
            with lean._green_steps(mod, real=("reconcile",)), \
                    unittest.mock.patch.object(mod, "close_preflight", lambda *a, **k: pre), \
                    contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
                rc = mod.main(["close", "--retro", "RETRO0001", "--dry-run",
                               "--root", str(root)])
            return rc, out.getvalue(), err.getvalue()

    def test_the_drift_preview_holds_after_a_reload(self) -> None:
        """An earlier test can leave another `reconcile` in `sys.modules` (the reload BG1329
        named); a fresh import there stands in for it, so the preview holds in any test order."""
        import importlib.util  # noqa: PLC0415 - only this test builds a second module
        spec = importlib.util.find_spec("reconcile")
        fresh = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(fresh)
        with unittest.mock.patch.dict(sys.modules, {"reconcile": fresh}):
            self.test_reconcile_drift_is_previewed_as_carried_not_refused()

    def test_reconcile_drift_is_previewed_as_carried_not_refused(self) -> None:
        real_rc, real_out, real_err = self._reconcile(dry=False)
        self.assertEqual(0, real_rc, real_err)
        self.assertRegex(real_err, r"reconcile: 1 known issue\(s\), carried to the report",
                         "the premise: the real close carries the drift as a known issue")
        rc, out, _ = self._reconcile(dry=True)
        self.assertRegex(out, r"(?m)^  note reconcile, carried to the report: "
                              r"epic-status-stale EP0001: set Status to Done$", out)
        self.assertNotIn("STOP", out, f"the preview refuses what the close carries:\n{out}")
        self.assertNotIn("refusal(s)", out, out)
        self.assertIn("dry run CLEAN", out, out)
        self.assertIn("-> `reconcile.py detect` explains each kind", out,
                      f"the carried line lost its remedy:\n{out}")
        self.assertEqual(0, rc, out)

    def test_validate_preview_is_scoped_as_the_real_gate_scopes_it(self) -> None:
        mod = lean._live("sprint")
        gate = lean._live("gate")
        with tempfile.TemporaryDirectory() as d, _validate_only_gate(mod):
            root = Path(d)
            _clean_repo_with_stray_error(root)
            # The premise, probed: the whole-workspace judgement the preview used to make.
            whole = mod.close_preflight(root, "RETRO0001", record_cost=False)
            self.assertTrue(_validate_rows(whole), "the fixture's stray error is not judged "
                            f"by the unscoped pre-flight: {whole['blockers']}")
            self.assertIn("no diff to scope to", _validate_rows(whole)[0]["detail"])
            pre = mod.close_preflight(root, "RETRO0001", record_cost=False, writes_anchor=True)
            self.assertEqual([], _validate_rows(pre), pre["blockers"])
            # The close's gate step, run as the close runs it: the tree now holds the close's
            # own paperwork, so the lane is scoped to the diff.
            retro = next((root / "sdlc-studio" / "retros").glob("RETRO0001*.md"))
            retro.write_text(retro.read_text(encoding="utf-8") + "\n", encoding="utf-8")
            step = gate.run_gate(str(root), only=["validate"])
            lane = next(c for c in step["checks"] if c["check"] == "validate")
            self.assertEqual("pass", lane["status"], lane)
            self.assertEqual(0, lane["count"], lane)
            # And end to end: `close --dry-run` prints no STOP for the lane.
            gitutil.git(["checkout", "--", "."], cwd=root)
            out = io.StringIO()
            with lean._green_steps(mod), contextlib.redirect_stdout(out), \
                    contextlib.redirect_stderr(io.StringIO()):
                mod.main(["close", "--retro", "RETRO0001", "--dry-run", "--root", str(root)])
            self.assertNotIn("gate, carried to the report: validate", out.getvalue(),
                             f"the preview lists a lane the close's gate does not fail:\n"
                             f"{out.getvalue()}")

    def test_an_error_in_what_the_close_writes_is_still_judged(self) -> None:
        """The scope is the close's own recorded output, not nothing: an artefact the run
        records as written by the close stays judged in the preview, as the gate judges it."""
        mod = lean._live("sprint")
        gate = lean._live("gate")
        with tempfile.TemporaryDirectory() as d, _validate_only_gate(mod):
            root = Path(d)
            stray = _clean_repo_with_stray_error(root)
            rel = stray.relative_to(root).as_posix()
            state = lean._read(root)
            state[mod.CLOSE_OUTPUT_KEY] = [rel]
            (root / "sdlc-studio" / ".local" / "run-state.json").write_text(
                json.dumps(state), encoding="utf-8")
            gitutil.git(["add", "-A"], cwd=root)
            gitutil.git(["commit", "-qm", "record"], cwd=root)
            stray.write_text(_BAD_STORY + "\n", encoding="utf-8")
            real = gate.run_gate(str(root), only=["validate"])
            real_lane = next(c for c in real["checks"] if c["check"] == "validate")
            self.assertEqual("fail", real_lane["status"], f"the premise: {real_lane}")
            gitutil.git(["checkout", "--", "."], cwd=root)
            pre = mod.close_preflight(root, "RETRO0001", record_cost=False, writes_anchor=True)
            self.assertTrue(_validate_rows(pre),
                            f"the preview does not judge what the close writes: {pre['blockers']}")

    def test_an_uncommitted_artefact_is_judged_as_the_close_judges_it(self) -> None:
        """A dirty tree: the named scope is added to the diff, never put in its place, so an
        uncommitted invalid story the close's gate step fails is carried in the preview too."""
        mod = lean._live("sprint")
        gate = lean._live("gate")
        with tempfile.TemporaryDirectory() as d, _validate_only_gate(mod):
            root = Path(d)
            stray = _clean_repo_with_stray_error(root)
            gitutil.git(["rm", "-q", "--cached", stray.relative_to(root).as_posix()], cwd=root)
            gitutil.git(["commit", "-qm", "unstage the stray"], cwd=root)
            self.assertTrue(stray.exists(), "the stray story is uncommitted, still on disk")
            real = gate.run_gate(str(root), only=["validate"])
            real_lane = next(c for c in real["checks"] if c["check"] == "validate")
            self.assertEqual("fail", real_lane["status"], f"the premise: {real_lane}")
            pre = mod.close_preflight(root, "RETRO0001", record_cost=False, writes_anchor=True)
            rows = _validate_rows(pre)
            self.assertTrue(rows, f"the preview drops the diff it must add to: {pre['blockers']}")
            self.assertIn("1 validation error(s)", rows[0]["detail"], rows[0])
            out = io.StringIO()
            with lean._green_steps(mod), contextlib.redirect_stdout(out), \
                    contextlib.redirect_stderr(io.StringIO()):
                mod.main(["close", "--retro", "RETRO0001", "--dry-run", "--root", str(root)])
            self.assertIn("note gate, carried to the report: validate", out.getvalue(),
                          out.getvalue())
            # The fixture's retro and done-gate rows set the exit code; the lane must not.
            self.assertNotRegex(out.getvalue(), r"(?m)^  STOP gate", out.getvalue())

    def test_an_unanswered_git_probe_judges_the_whole_workspace(self) -> None:
        """No git to ask: the diff-scoped lane judges everything, so the preview does too."""
        mod = lean._live("sprint")
        with tempfile.TemporaryDirectory() as d, _validate_only_gate(mod):
            root = Path(d)
            lean._fixture(root)
            (root / "sdlc-studio" / "stories" / "US0999-stray.md").write_text(
                _BAD_STORY, encoding="utf-8")
            pre = mod.close_preflight(root, "RETRO0001", record_cost=False, writes_anchor=True)
            rows = _validate_rows(pre)
            self.assertTrue(rows, f"an unexamined workspace previewed as a pass: {pre['blockers']}")
            self.assertNotIn("not judged here", rows[0]["detail"], rows[0])


class CarriedStepParityTests(unittest.TestCase):
    """BG1945: each chain step, failing, is carried by the real close and previewed as carried.

    Derived from `_CLOSE_CHAIN`, so a step added to the chain is covered without an edit here.
    The real close's premise is asserted per step, so the test fails if the close ever stops on
    a step rather than passing for a preview that merely agrees with itself."""

    @staticmethod
    def _failing(mod, step: str):
        detail = f"{step} broke in the fixture"
        return unittest.mock.patch.object(mod, "_close_" + step.replace("-", "_"),
                                          lambda *a, **k: (False, detail, "mend it")), detail

    def _real(self, step: str) -> tuple[int, str]:
        mod = lean._live("sprint")
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            lean._fixture(root)
            out, err = io.StringIO(), io.StringIO()
            failing, _ = self._failing(mod, step)
            # The pre-flight is stubbed clean, as in the preview below, so the step under test
            # is the one thing that fails.
            pre = {"blockers": [], "ready": True, "gate_ran": True}
            with lean._green_steps(mod), failing, \
                    unittest.mock.patch.object(mod, "close_preflight", lambda *a, **k: pre), \
                    contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
                rc = mod.main(["close", "--retro", "RETRO0001", "--root", str(root)])
        return rc, err.getvalue()

    def _dry(self, step: str) -> tuple[int, str, str]:
        mod = lean._live("sprint")
        failing, detail = self._failing(mod, step)
        pre = {"blockers": [], "ready": True, "gate_ran": True}
        if step in mod.DRY_RUN_FROM_PREFLIGHT:
            # Not re-run against the copy: its verdict is the pre-flight's own gate rows.
            pre = {"blockers": [{"stage": step, "detail": detail, "remedy": "mend it"}],
                   "ready": False, "gate_ran": True}
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            lean._fixture(root)
            out = io.StringIO()
            with lean._green_steps(mod), failing, \
                    unittest.mock.patch.object(mod, "close_preflight", lambda *a, **k: pre), \
                    contextlib.redirect_stdout(out), contextlib.redirect_stderr(io.StringIO()):
                rc = mod.main(["close", "--retro", "RETRO0001", "--dry-run",
                               "--root", str(root)])
        return rc, out.getvalue(), detail

    def test_every_carried_step_previews_as_carried(self) -> None:
        mod = lean._live("sprint")
        self.assertIn("retro-validate", mod._CLOSE_CHAIN, "the chain this test walks is empty")
        for i, step in enumerate(mod._CLOSE_CHAIN, start=1):
            with self.subTest(step=step):
                real_rc, real_err = self._real(step)
                self.assertEqual(0, real_rc, f"the premise: the close stops on {step}:\n"
                                             f"{real_err}")
                self.assertRegex(real_err, rf"close \[{i}/{len(mod._CLOSE_CHAIN)}\] "
                                           rf"{re.escape(step)}: \d+ known issue\(s\), "
                                           rf"carried to the report",
                                 f"the premise: the close does not carry {step}")
                rc, out, detail = self._dry(step)
                self.assertIn(f"  note {step}, carried to the report: {detail}\n"
                              f"       -> mend it\n", out,
                              f"the preview does not carry {step} as the close does:\n{out}")
                self.assertNotIn("STOP", out, f"the preview refuses {step}:\n{out}")
                self.assertNotIn("refusal(s)", out, out)
                self.assertIn("dry run CLEAN", out, out)
                self.assertEqual(0, rc, f"the preview of a close that exits 0 exits {rc}:\n{out}")


class RetroRowParityTests(unittest.TestCase):
    """BG1945: the real pre-flight raises a `retro` row both for a retro the close stops on
    (unnamed or not found) and for a present retro's content, which it carries at
    retro-validate. Driven through the real pre-flight and the real retro-validate step."""

    def _close(self, *argv: str, retro_text: str | None) -> tuple[int, str]:
        mod = lean._live("sprint")
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            lean._fixture(root)
            path = root / "sdlc-studio" / "retros" / "RETRO0001-lean.md"
            if retro_text is None:
                path.unlink()
            else:
                path.write_text(retro_text, encoding="utf-8")
            out = io.StringIO()
            with lean._green_steps(mod, real=("retro-validate",)), \
                    contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
                rc = mod.main(["close", *argv, "--root", str(root)])
        return rc, out.getvalue()

    def test_a_present_retros_content_errors_are_carried_not_stopped(self) -> None:
        broken = "# RETRO0001: lean\n\n## Delivered\n\n- US0101\n"
        rc, out = self._close("--retro", "RETRO0001", retro_text=broken)
        self.assertEqual(0, rc, out)
        self.assertRegex(out, r"retro-validate: \d+ known issue\(s\), carried to the report",
                         "the premise: the close carries this retro's gaps")
        rc, out = self._close("--retro", "RETRO0001", "--dry-run", retro_text=broken)
        self.assertIn("note retro-validate, carried to the report: RETRO0001: missing section",
                      out, out)
        self.assertNotRegex(out, r"(?m)^  STOP ", out)
        self.assertEqual(0, rc, out)

    def test_a_retro_unnamed_or_not_found_stops_both(self) -> None:
        for argv in (("--retro", "RETRO0001"), ()):
            with self.subTest(named=bool(argv)):
                rc, out = self._close(*argv, retro_text=None)
                self.assertNotEqual(0, rc, f"the premise: the close stops:\n{out}")
                rc, out = self._close(*argv, "--dry-run", retro_text=None)
                self.assertRegex(out, r"(?m)^  STOP retro: ", out)
                self.assertEqual(1, rc, out)


class CloseDryRunStopTests(unittest.TestCase):
    """BG2062: a preview that says STOP never also says CLEAN or that every prerequisite is met."""

    def _preview_with(self, **patches) -> tuple[int, str, dict]:
        mod = lean._live("sprint")
        pre = {"blockers": [], "ready": True, "gate_ran": True}
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            lean._fixture(root)
            out = io.StringIO()
            with lean._green_steps(mod), \
                    unittest.mock.patch.object(mod, "close_preflight", lambda *a, **k: pre), \
                    unittest.mock.patch.multiple(mod, **patches), \
                    contextlib.redirect_stdout(out), contextlib.redirect_stderr(io.StringIO()):
                result = mod.close_dry_run(root, "RETRO0001")
                rc = mod.main(["close", "--retro", "RETRO0001", "--dry-run", "--root", str(root)])
        return rc, out.getvalue(), result

    def test_a_stop_preview_is_never_also_clean(self) -> None:
        for name in ("_identity_refusal", "_refuse_batch_repair"):
            with self.subTest(stop=name):
                rc, out, result = self._preview_with(
                    **{name: lambda *a, **k: "close REFUSED: held"})
                self.assertIn("STOP", out, out)
                self.assertNotIn("dry run CLEAN", out, out)
                self.assertNotIn("every prerequisite the close stops on is met", out, out)
                self.assertFalse(result["clean"], result)
                self.assertEqual(1, rc, out)

    def test_identity_change_stop_is_not_reported_clean(self) -> None:
        rc, out, result = self._preview_with(
            _identity_refusal=lambda *a, **k: "close REFUSED: the git identity changed")
        self.assertIn("STOP git-identity: close REFUSED: the git identity changed", out, out)
        self.assertNotIn("CLEAN", out, out)
        self.assertEqual(["git-identity"], [b["step"] for b in result["blockers"]])
        self.assertEqual(1, rc, out)

    def test_no_stop_leaves_the_preview_clean(self) -> None:
        rc, out, result = self._preview_with(
            _identity_refusal=lambda *a, **k: None, _refuse_batch_repair=lambda *a, **k: None)
        self.assertTrue(result["clean"], out)
        self.assertEqual(0, rc, out)


class RunGateValidateScopeGuardTests(unittest.TestCase):
    """`run_gate`'s `validate_scope` replaces only the shipped lane, and never at a release."""

    _OK = staticmethod(lambda *_a, **_k: {"count": 0, "blocking": True, "detail": ""})

    def test_a_release_still_judges_the_whole_workspace(self) -> None:
        gate = lean._live("gate")
        with tempfile.TemporaryDirectory() as d, \
                unittest.mock.patch.object(gate, "_verify_acs", self._OK), \
                unittest.mock.patch.object(gate, "_review_legs", self._OK), \
                unittest.mock.patch.object(gate, "_versions_strict", self._OK), \
                unittest.mock.patch.object(gate, "_changelog_fragments", self._OK):
            root = Path(d)
            _clean_repo_with_stray_error(root)
            rep = gate.run_gate(str(root), checks={"validate": gate.DEFAULT_CHECKS["validate"]},
                                release=True, validate_scope={"sdlc-studio/.local/none.md"})
        lane = next(c for c in rep["checks"] if c["check"] == "validate")
        self.assertEqual("fail", lane["status"], f"a release judged the named scope: {lane}")
        self.assertNotIn("not judged here", lane["detail"], lane)

    def test_an_injected_validate_lane_is_left_alone(self) -> None:
        gate = lean._live("gate")
        calls: list[str] = []

        def own(r):
            calls.append(r)
            return {"count": 0, "blocking": True, "detail": "the caller's own lane"}
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            _clean_repo_with_stray_error(root)
            rep = gate.run_gate(str(root), checks={"validate": own},
                                validate_scope={"sdlc-studio/.local/none.md"})
        lane = next(c for c in rep["checks"] if c["check"] == "validate")
        self.assertEqual([str(root)], calls, "the injected lane was swapped out")
        self.assertEqual("the caller's own lane", lane["detail"], lane)


if __name__ == "__main__":
    unittest.main()
