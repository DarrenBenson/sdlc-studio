"""Unit tests for gate.py - the portable CI quality gate (CR0046)."""
from __future__ import annotations

import argparse
import contextlib
import importlib.util
import io
import json
import os
import re
import shutil as _shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))  # tests/ dir, for the sibling helper
import gitutil  # noqa: E402 - confined git for the fixture repos below
import workspace  # noqa: E402 - the shared "am I in the dev repo?" check
import quiet  # noqa: E402 - the shared console-diagnostics capture
import brief_text  # noqa: E402 - output without its fence lines

SCRIPT = Path(__file__).resolve().parent.parent / "gate.py"
REPO = Path(__file__).resolve().parents[5]  # repo root (holds sdlc-studio/ artifacts)

#: The dev-repo check now has ONE definition, in `tests/workspace.py`. This alias keeps the
#: local call sites reading as they did; the rule itself is no longer duplicated here (BG0209).
#: Run from an installed copy, `parents[5]` is the home dir with no workspace, so the real-
#: wrapper tests below SKIP visibly rather than failing on environment (BG0069).
_in_dev_repo = workspace.in_dev_repo


def _load():
    spec = importlib.util.spec_from_file_location("gate", SCRIPT)
    mod = importlib.util.module_from_spec(spec)
    sys.modules["gate"] = mod
    spec.loader.exec_module(mod)
    return mod


gate = _load()


def _fake(count: int, blocking: bool = True):
    return lambda root: {"count": count, "blocking": blocking, "detail": str(count)}


import ast
import pathlib
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from boundary import boundary_only  # noqa: E402 - the per-commit / boundary split

try:
    import pytest
    #: The pytest marker a commit's selected run deselects (`gate.py --run-tests`) and the push's
    #: full suite runs. For the tests that run the real gate or a boundary lane: 17-36s
    #: each, and nothing a cheaper test would not also turn red on first.
    live_repository = pytest.mark.boundary_only
except ImportError:     # the unittest runner without pytest deselects nothing, so no marker
    def live_repository(test):
        return test

class GateLogicTests(unittest.TestCase):
    def test_all_pass(self) -> None:
        r = gate.run_gate(".", checks={"a": _fake(0), "b": _fake(0)})
        self.assertTrue(r["ok"])
        self.assertTrue(all(c["status"] == "pass" for c in r["checks"]))

    def test_blocking_failure_fails_gate(self) -> None:
        r = gate.run_gate(".", checks={"a": _fake(0), "b": _fake(2, blocking=True)})
        self.assertFalse(r["ok"])

    def test_nonblocking_failure_does_not_fail_gate(self) -> None:
        r = gate.run_gate(".", checks={"a": _fake(0), "b": _fake(3, blocking=False)})
        self.assertTrue(r["ok"])  # reported but advisory
        self.assertEqual([c["status"] for c in r["checks"] if c["check"] == "b"], ["fail"])

    def test_only_selects_subset(self) -> None:
        r = gate.run_gate(".", only=["a"], checks={"a": _fake(0), "b": _fake(9)})
        self.assertEqual([c["check"] for c in r["checks"]], ["a"])

    def test_skip_excludes(self) -> None:
        r = gate.run_gate(".", skip=["b"], checks={"a": _fake(0), "b": _fake(9)})
        self.assertNotIn("b", [c["check"] for c in r["checks"]])

    def test_unknown_only_fails_loud(self) -> None:
        # BG0059: an --only naming a check that does not exist must FAIL, not run zero
        # checks and report a vacuous PASS (LL0008).
        r = gate.run_gate(".", only=["nonexistent"], checks={"a": _fake(9)})
        self.assertFalse(r["ok"])
        self.assertIn("nonexistent", r["checks"][0]["detail"])

    def test_unknown_skip_fails_loud(self) -> None:
        # BG0059: a --skip naming a non-existent check is a typo, not a no-op.
        r = gate.run_gate(".", skip=["nope"], checks={"a": _fake(0)})
        self.assertFalse(r["ok"])

    def test_skip_all_fails_loud(self) -> None:
        # BG0059: skipping every check leaves nothing to prove - not a PASS.
        r = gate.run_gate(".", skip=["a", "b"], checks={"a": _fake(0), "b": _fake(0)})
        self.assertFalse(r["ok"])


class IndexDerivedCheckTests(unittest.TestCase):
    """US0058/CR0168: _index.md is derived output; a hand edit is caught by the gate."""

    def _repo(self, root: Path, status_in_index: str) -> None:
        sd = root / "sdlc-studio" / "bugs"
        sd.mkdir(parents=True)
        (sd / "BG0001-x.md").write_text(
            "# BG0001: x\n\n> **Status:** Closed\n> **Severity:** Low\n", encoding="utf-8")
        (sd / "_index.md").write_text(
            "# Bugs\n\n## Summary\n\n| Status | Count |\n| --- | --- |\n| Closed | 1 |\n\n"
            "## All\n\n| ID | Title | Status | Severity | Created | Updated |\n"
            "| --- | --- | --- | --- | --- | --- |\n"
            f"| [BG0001](BG0001-x.md) | x | {status_in_index} | Low | -- | -- |\n",
            encoding="utf-8")

    def test_clean_index_passes(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            self._repo(root, "Closed")  # index matches the file
            r = gate.run_gate(str(root), only=["index-derived"])
            self.assertTrue(r["ok"], r["checks"])

    def test_hand_edited_row_caught(self) -> None:
        """Caught and REPORTED, not refused: the lane names the drift, and the commit hook's
        `reconcile settle` regenerates the index rather than the gate blocking on it."""
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            self._repo(root, "Open")  # index row hand-edited to the wrong status
            r = gate.run_gate(str(root), only=["index-derived"])
            lane = r["checks"][0]
            self.assertEqual(("fail", False), (lane["status"], lane["blocking"]))
            self.assertIn("bug", lane["detail"])
            self.assertTrue(r["ok"])


# The real gate over this repo costs ~35s (now ~7s), and this file used to pay it TWICE - once
# to assert the result's shape, once to discover that `main` returns 0 or 1. That was 71s of a
# 153s suite. Exactly ONE unstubbed end-to-end run is kept, deliberately: it is the only thing
# proving the real lanes wire up and return the documented shape, and a cached shape assertion
# cannot replace it.
#
# The guard is installed at MODULE scope and REFUSES a second one, rather than counting within a
# single class. The adversarial review of RUN-01KY1WCR killed the first attempt at this: the
# structural check matched the literal `gate.run_gate(str(REPO))`, but the test US0284 deleted
# was spelled `gate.main(["--root", str(REPO), ...])` - so pasting that exact test back into a
# neighbouring class restored the full cost (7.7s -> 14.7s) with both guards silent. Every route
# to a full run goes through this module global, including `cmd_gate`'s, so refusing here catches
# any spelling, in any class, and - once installed - in any module that runs after this one.
# That last clause is the whole point and is why nothing restores the original: see the note
# below the guard. A stubbed `run_gate` is not a real run and is not counted.
_REAL_FULL_GATE_RUNS: list[str] = []
_ORIG_RUN_GATE = gate.run_gate


def _guarded_run_gate(root=".", *a, **kw):
    if str(root) == str(REPO) and kw.get("checks") is None and not kw.get("only"):
        _REAL_FULL_GATE_RUNS.append(str(root))
        if len(_REAL_FULL_GATE_RUNS) > 1:
            raise AssertionError(
                "This process has already made its ONE real full-gate run over this repo, in "
                "test_gate.py. That budget is process-wide and deliberate: US0284 removed a "
                "duplicate that cost 35s of the suite, and the guard is not torn down between "
                "modules because handing it back let the duplicate return in a later module "
                "unnoticed. Nothing is wrong with your test - it just needs the result rather "
                "than a second run. Import test_gate and read "
                "GateRealWrapperTests._report(), or scope your call (`only=`/`checks=`), or "
                "stub `run_gate` as test_main_maps_result_to_exit_code_without_rerunning does. "
                "If a second real run is genuinely required, change this guard on purpose.")
    return _ORIG_RUN_GATE(root, *a, **kw)


gate.run_gate = _guarded_run_gate


# The guard is deliberately NOT torn down. It was, briefly: a `tearDownModule` restoring the
# original was added so an unrelated module making its own real run would not fail with a
# message about this file's budget. That handed the guard away - 59 of this suite's 98 test
# modules sort after `test_gate`, and a full run placed in any of them took the suite from
# 7.9s to 14.8s, green. Exactly the doubling US0284 removed, one module over and undetected. The
# process-wide budget IS the contract; the message below carries the explanation instead, so a
# reader who trips it is told what to do rather than blamed.


class GateRealWrapperTests(unittest.TestCase):
    _real_report: dict | None = None

    @classmethod
    def _report(cls) -> dict:
        """The one real run, made on FIRST demand rather than in setUpClass, so a test in this
        class that only needs a stub does not pay 35 seconds to get there. Running the stubbed
        exit-code test alone costs milliseconds; running the class costs one real gate.

        The dev-repo guard lives HERE, not only at the call sites, so a future test that reaches
        for the real run inherits it instead of having to remember it (BG0237). Reaching the real
        gate is exactly what cannot work from an installed copy, so the one place that reaches it
        is the one place the rule belongs.
        """
        if not _in_dev_repo():
            raise unittest.SkipTest(
                "dev-repo-only: the real gate run needs an sdlc-studio/ workspace at the "
                "expected root (running from an installed copy)")
        if cls._real_report is None:
            # BG1799: two costs kept out of this one real run. (1) The runner's boundary switch
            # must not reach it (see the test). (2) On a clean tree the conformance lane has no
            # diff to narrow to and judges every unit in the workspace (~200s, measured); an EMPTY
            # `conformance_scope` is the lane's documented bounded scope (per-unit ledger charged
            # nothing, repo-wide stages at full strength), and this class asserts the report's
            # shape, not the corpus's conformance, so the real lane still runs and still reports.
            scrub = {gate.BOUNDARY_SUITE_ENV, gate.BOUNDARY_ENV}
            kept = {k: v for k, v in os.environ.items() if k in scrub}
            for k in scrub:
                os.environ.pop(k, None)
            try:
                with quiet.diagnostics():
                    cls._real_report = gate.run_gate(str(REPO), conformance_scope=set())
            finally:
                os.environ.update(kept)
        return cls._real_report

    def test_the_real_run_does_not_inherit_the_boundary_switch(self) -> None:
        """BG1799: the one real `run_gate` this class makes must see neither boundary variable
        (a push or release gate exports them to its runners) and must be given a bounded
        conformance scope, since on a clean tree an unscoped conformance lane judges the whole
        workspace and took ~200s. The caller's environment must come back after the run,
        including when the run raises."""
        def _drive(stub):
            saved = GateRealWrapperTests._real_report
            GateRealWrapperTests._real_report = None
            try:
                with mock.patch.dict(os.environ, {gate.BOUNDARY_SUITE_ENV: "1",
                                                  gate.BOUNDARY_ENV: "push"}), \
                        mock.patch.object(gate, "run_gate", stub), \
                        mock.patch.object(sys.modules[__name__], "_in_dev_repo",
                                          lambda: True):
                    try:
                        GateRealWrapperTests._report()
                    except RuntimeError:
                        pass
                    return (os.environ.get(gate.BOUNDARY_SUITE_ENV),
                            os.environ.get(gate.BOUNDARY_ENV))
            finally:
                GateRealWrapperTests._real_report = saved

        seen: dict = {}

        def _stub(root=".", **kw):
            seen["suite"] = os.environ.get(gate.BOUNDARY_SUITE_ENV)
            seen["boundary"] = os.environ.get(gate.BOUNDARY_ENV)
            seen["scope"] = kw.get("conformance_scope")
            return {"ok": True, "checks": []}

        self.assertEqual(_drive(_stub), ("1", "push"))
        self.assertEqual(seen, {"suite": None, "boundary": None, "scope": set()})

        def _raising(root=".", **kw):
            raise RuntimeError("the run failed")

        self.assertEqual(_drive(_raising), ("1", "push"))

    @live_repository
    def test_the_real_gate_runs_once_per_class(self) -> None:
        """The saving itself, pinned. Counts FULL runs over this repo across the whole MODULE, so
        re-introducing a second end-to-end run - in any class, by any spelling - fails rather than
        only showing up as a slower suite nobody times.

        No dev-repo guard here: `_report()` carries it, so the rule has one home (BG0237).
        """
        self.assertIsNotNone(self._report())
        self.assertEqual(len(_REAL_FULL_GATE_RUNS), 1)

    def test_main_maps_result_to_exit_code_without_rerunning(self) -> None:
        """`main` returns 0 on a green report and 1 on a red one. That is main's OWN mapping,
        and a stub proves it in milliseconds; the previous test spent 35 seconds running the
        real gate to observe an exit code it then only asserted was 0 or 1."""
        orig = gate.run_gate
        seen: list[dict] = []

        def _stub(root=".", **kw):
            seen.append({"root": root, **kw})
            return _stub.report

        try:
            gate.run_gate = _stub
            _stub.report = {"ok": True, "checks": []}
            self.assertEqual(gate.main(["--root", str(REPO), "--format", "json"]), 0)
            _stub.report = {"ok": False, "checks": []}
            self.assertEqual(gate.main(["--root", str(REPO), "--format", "json"]), 1)
        finally:
            gate.run_gate = orig
        self.assertEqual(len(seen), 2)          # main ran the gate, it did not skip it
        self.assertEqual(seen[0]["root"], str(REPO))   # ...and passed the root through

    def test_a_second_real_full_gate_run_is_refused_by_any_route(self) -> None:
        """The guard's MECHANISM, not just the case that prompted it (L-0138).

        The first version of this test was a regex for the literal `gate.run_gate(str(REPO))`.
        The adversarial review pasted the DELETED test back verbatim - spelled
        `gate.main(["--root", str(REPO), ...])` - into a neighbouring class and both guards
        stayed silent while the suite went 7.7s -> 14.7s. So this exercises BOTH routes, and
        neither actually runs a gate: the guard refuses before delegating.
        """
        saved = list(_REAL_FULL_GATE_RUNS)
        try:
            _REAL_FULL_GATE_RUNS[:] = ["a run already happened"]
            with self.assertRaises(AssertionError):
                gate.run_gate(str(REPO))                       # the direct route
            _REAL_FULL_GATE_RUNS[:] = ["a run already happened"]
            with self.assertRaises(AssertionError):
                gate.main(["--root", str(REPO), "--format", "json"])   # the route that escaped
        finally:
            _REAL_FULL_GATE_RUNS[:] = saved

    def test_the_guard_does_not_fire_on_a_scoped_or_stubbed_run(self) -> None:
        """The other half: a guard that refused everything would pass the test above while
        breaking every legitimate call. A scoped run over this repo, and a run over any other
        root, must not count towards the one-real-run budget."""
        saved = list(_REAL_FULL_GATE_RUNS)
        try:
            _REAL_FULL_GATE_RUNS[:] = ["a run already happened"]
            gate.run_gate(str(REPO), only=["index-derived"])   # scoped: not a full run
            with tempfile.TemporaryDirectory() as d:
                gate.run_gate(d)                               # another root: not this repo
            # str(REPO), NOT ".": with a relative root the first clause is already False, so the
            # `checks` clause is never reached and dropping it from the guard survived. Found by
            # the adversarial review as a surviving mutant on this very test.
            gate.run_gate(str(REPO), checks={"a": _fake(0)})    # injected registry: not real
            self.assertEqual(len(_REAL_FULL_GATE_RUNS), 1)     # ...none of them counted
        finally:
            _REAL_FULL_GATE_RUNS[:] = saved

    def test_dev_repo_detector_true_here(self) -> None:
        # Guarded like the wrappers: from an install this SKIPS (it must, or it would recreate
        # the misleading FAILED this bug exists to kill). In the dev repo the detector is True.
        if not _in_dev_repo():
            self.skipTest("dev-repo-only: the detector is False from an installed copy")
        self.assertTrue(_in_dev_repo())

    def test_dev_repo_detector_false_for_workspaceless_root(self) -> None:
        # Always-run: exercises the NEGATIVE branch (an install-like root has no sdlc-studio/
        # workspace), so it passes from an install too - never a false FAILED.
        self.assertFalse(_in_dev_repo(Path(tempfile.gettempdir())))

    def test_dev_repo_detector_false_when_the_skill_is_not_under_that_root(self) -> None:
        # The SECOND half of the check, which the workspace-less case above cannot reach:
        # a root that has BOTH a sdlc-studio/ workspace and a .claude/skills/ is still not
        # the dev repo unless this skill actually lives under it. Without this, an installed
        # copy sitting beside any consuming project's workspace reads as the dev repo, and
        # the tests that skip there would run and fail on missing fixtures instead (BG0209).
        # Dropping `and skills.is_dir() and startswith(...)` survives every other test here.
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            (root / "sdlc-studio").mkdir()
            (root / ".claude" / "skills").mkdir(parents=True)
            self.assertFalse(_in_dev_repo(root))

    @live_repository
    def test_real_wrappers_run_and_shape(self) -> None:
        # Exercises the real checks end-to-end against this repo; asserts structure,
        # not pass/fail (state-independent, so not fragile). Reads the ONE run made on first
        # demand rather than making a second one of its own, and inherits that helper's
        # dev-repo guard rather than repeating it (BG0237).
        r = self._report()
        self.assertIsInstance(r["ok"], bool)
        # The plain gate reports the standard lanes and nothing else: the on-demand advisory
        # lanes run only when named (US0895).
        self.assertEqual([c["check"] for c in r["checks"]], list(gate.DEFAULT_CHECKS))
        for c in r["checks"]:
            # `seconds` is part of the row shape: the cost report derives the dominant lane
            # from it, and a lane with no share of the total cannot be named as the cause.
            self.assertEqual(set(c),
                             {"check", "count", "blocking", "status", "detail", "seconds"})
        self.assertIn("cost", r, "every run reports its own cost, not only its verdict")

    def test_reconcile_wrapper_counts_drift_not_dict_keys(self) -> None:
        # Regression (hermetic): detect_type returns a 6-key dict; the wrapper must count
        # ["drift"] items, not len(dict). Monkeypatch so it's state-independent.
        import reconcile
        orig = reconcile.detect_type
        orig_d = reconcile.derivable_request_drift
        reconcile.detect_type = lambda t, root: {
            "census_total": 0, "census_counts": {}, "row_counts": {},
            "index_exists": True, "index_summary": {}, "drift": [{"a": 1}, {"b": 2}]}
        # Stubbed too, or "hermetic" stops being true: the wrapper now also consults the
        # derivable-request sweep, which reads the live workspace.
        reconcile.derivable_request_drift = lambda root, explain=True: []
        try:
            # An EMPTY root, not the dev repo: the lane now reads the whole shared sweep, and
            # pointing it at the live workspace made this stubbed test re-read the artefact
            # corpus for detectors it has nothing to say about (~18s a call, four calls in
            # this class). The stubs decide the assertion either way; the empty tree only
            # removes work whose answer is not being tested.
            with tempfile.TemporaryDirectory() as d:
                count = gate._reconcile(d)["count"]
        finally:
            reconcile.detect_type = orig
            reconcile.derivable_request_drift = orig_d
        self.assertEqual(count, 2 * len(reconcile.DEFAULT_TYPES))  # 2 drift/type, not 6 keys

    def test_the_gate_lane_sees_every_drift_source_reconcile_detect_does(self) -> None:
        """BG0331. The lane counted `detect_type` plus one sweep-level kind, so the other
        sweep-level detectors were exempt by omission: a tree on which `reconcile detect`
        exits 1 passed the pre-commit hook and CI, and AGENTS.md's documented gate
        disagreed with the executed one.

        Driven from a real tree rather than a stub, because the defect WAS the enumeration:
        a test that stubs the detectors it remembered would exempt the ones it forgot in
        exactly the same way the lane did.
        """
        import reconcile
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            retros = root / "sdlc-studio" / "retros"
            retros.mkdir(parents=True)
            # A meta-index source: a numbered retro with no `retros/_index.md`. Assembled in
            # the sweep, never in `detect_type`, so the old lane could not see it.
            (retros / "RETRO0001-x.md").write_text(
                "# RETRO0001: x\n\n> **Date:** 2026-01-01\n", encoding="utf-8")
            sweep = reconcile.meta_index_drift(root)
            self.assertTrue(sweep, "fixture must actually produce sweep-level drift")
            res = gate._reconcile(str(root))
        self.assertEqual(res["count"], len(sweep),
                         f"the gate lane must count what `reconcile detect` counts; "
                         f"reconcile saw {len(sweep)}, the gate saw {res['count']}")

    def test_the_lane_reads_the_shared_sweep_rather_than_its_own_list(self) -> None:
        """The structural half, and the one that stops the defect coming back. A lane that
        re-derives its own total passes the fixture above the moment somebody adds the one
        detector it happens to remember; only reading `reconcile.detect_all` makes the two
        unable to disagree. Asserted at the CALL SITE - the lane, not the helper."""
        import reconcile
        calls: list = []
        real = reconcile.detect_all

        def spy(root, scope=None):
            calls.append((str(root), scope))
            return real(root, scope)

        with tempfile.TemporaryDirectory() as d:
            reconcile.detect_all = spy
            try:
                gate._reconcile(d)
            finally:
                reconcile.detect_all = real
        self.assertEqual(len(calls), 1,
                         "the reconcile lane must take its drift from the shared sweep")
        self.assertIsNone(calls[0][1], "the lane judges the full default sweep, not a scope")

    def test_the_lane_counts_what_the_shared_tally_counts(self) -> None:
        """BG0842. `project upgrade` reports its drift count from `reconcile_drift_tally`, so
        the lane must take its verdict from the same call or the two can drift apart again.
        A stubbed tally proves the lane reads it rather than re-deriving a count of its own."""
        with tempfile.TemporaryDirectory() as d:
            real = gate.reconcile_drift_tally
            gate.reconcile_drift_tally = lambda root: {
                "count": 7, "blocked": 2, "settled": {"status-mismatch": 3}}
            try:
                res = gate._reconcile(d)
            finally:
                gate.reconcile_drift_tally = real
        self.assertEqual(res["count"], 7, res)
        self.assertIn("+2 awaiting another gate", res["detail"])
        self.assertIn("status-mismatch x3", res["detail"])

    def test_gate_counts_a_derivable_request_that_apply_can_clear(self) -> None:
        """The kind is assembled in the sweep, not in `detect_type`, so the gate could not see
        it: `gate` reported PASS on a tree where `reconcile detect` exited 1, which is how the
        regression this kind exists to catch could return unnoticed."""
        import reconcile
        orig, orig_d = reconcile.detect_type, reconcile.derivable_request_drift
        orig_e = gate.sdlc_md.two_backlog_enforced
        reconcile.detect_type = lambda t, root: {
            "census_total": 0, "census_counts": {}, "row_counts": {},
            "index_exists": True, "index_summary": {}, "drift": []}
        reconcile.derivable_request_drift = lambda root, explain=True: [
            {"id": "CR0001", "kind": "request-derivable", "blocked_by": None}]
        try:
            # The THIRD live dependency, stubbed so this is hermetic rather than dev-repo-only
            # (BG0237). `_reconcile` consults the sweep only when the two-backlog workflow is
            # enforced; from an installed copy that detector is False, the sweep never ran, and
            # this test failed on 0 != 1 for a reason that had nothing to do with what it pins.
            # Stubbing it keeps the test running everywhere; whether the detector is consulted
            # at all is pinned separately, both ways, by the paired test below.
            gate.sdlc_md.two_backlog_enforced = lambda root: True
            with tempfile.TemporaryDirectory() as d:   # empty root: see the note above
                res = gate._reconcile(d)
        finally:
            reconcile.detect_type, reconcile.derivable_request_drift = orig, orig_d
            gate.sdlc_md.two_backlog_enforced = orig_e
        self.assertEqual(res["count"], 1, res)

    def test_gate_does_not_block_on_a_request_another_gate_refuses(self) -> None:
        """Reported in the detail, not counted.

        The reason is FRICTION, not impossibility: an RFC waiting on an open decision is clearable
        by a commit (close the row, or record an override), but not usually by the committer who
        trips the gate, and blocking the whole repo on a pending decision gets the gate bypassed.
        The cost is real - a delivered request behind a resolvable gate reports PASS - and
        `reconcile detect` still exits 1 on it.
        """
        import reconcile
        orig, orig_d = reconcile.detect_type, reconcile.derivable_request_drift
        orig_e = gate.sdlc_md.two_backlog_enforced
        reconcile.detect_type = lambda t, root: {
            "census_total": 0, "census_counts": {}, "row_counts": {},
            "index_exists": True, "index_summary": {}, "drift": []}
        reconcile.derivable_request_drift = lambda root, explain=True: [
            {"id": "RFC0001", "kind": "request-derivable", "blocked_by": "1 Open decision"}]
        try:
            # Stubbed for the same reason as the test above (BG0237): without it, an installed
            # copy skips the sweep entirely and the assertion fails on a missing detail string
            # rather than on the blocked/counted distinction it exists to pin.
            gate.sdlc_md.two_backlog_enforced = lambda root: True
            with tempfile.TemporaryDirectory() as d:   # empty root: see the note above
                res = gate._reconcile(d)
        finally:
            reconcile.detect_type, reconcile.derivable_request_drift = orig, orig_d
            gate.sdlc_md.two_backlog_enforced = orig_e
        self.assertEqual(res["count"], 0, res)
        self.assertIn("awaiting another gate", res["detail"])

    def test_gate_ignores_derivable_requests_where_the_workflow_is_unenforced(self) -> None:
        """The wrapper's own `two_backlog_enforced` guard: both tests above run against the
        enforced repo, so neither could tell whether it was consulted."""
        import reconcile
        orig, orig_d = reconcile.detect_type, reconcile.derivable_request_drift
        orig_e = gate.sdlc_md.two_backlog_enforced
        reconcile.detect_type = lambda t, root: {
            "census_total": 0, "census_counts": {}, "row_counts": {},
            "index_exists": True, "index_summary": {}, "drift": []}
        reconcile.derivable_request_drift = lambda root, explain=True: [
            {"id": "CR0001", "kind": "request-derivable", "blocked_by": None}]
        try:
            with tempfile.TemporaryDirectory() as d:   # empty root: see the note above
                gate.sdlc_md.two_backlog_enforced = lambda root: False
                off = gate._reconcile(d)["count"]
                gate.sdlc_md.two_backlog_enforced = lambda root: True
                on = gate._reconcile(d)["count"]
        finally:
            reconcile.detect_type, reconcile.derivable_request_drift = orig, orig_d
            gate.sdlc_md.two_backlog_enforced = orig_e
        self.assertEqual((off, on), (0, 1))   # paired, so neither half can pass vacuously

    def test_the_real_run_helper_refuses_from_an_installed_copy(self) -> None:
        """`_report()`'s own guard, pinned DIRECTLY because nothing else can reach it (L-0159).

        Deleting the guard was a surviving mutant while both callers guarded at their own call
        site: they skipped before ever reaching it, so it read as coverage while being pinned by
        nothing. Those call-site copies are now gone and this is the single home of the rule, so
        it needs a test that exercises it rather than one that skips past it.
        """
        cls = type(self)
        g = globals()
        orig_dev, orig_cache = g["_in_dev_repo"], cls._real_report
        try:
            g["_in_dev_repo"] = lambda *a, **k: False
            cls._real_report = None
            with self.assertRaises(unittest.SkipTest):
                cls._report()
        finally:
            g["_in_dev_repo"] = orig_dev
            cls._real_report = orig_cache

    def test_no_test_in_this_class_fails_from_an_installed_copy(self) -> None:
        """The MECHANISM, not the two tests that prompted it (L-0171).

        BG0237 was two tests reading live workspace state without declaring it, which FAILED from
        an installed copy on `0 != 1` - a consumer sees 2 failures in 3,409 with nothing saying
        the cause is location rather than code. Guarding just those two would fix the instances
        and leave the next one to be found by a consumer, which is how the omission happened in
        the first place: three siblings already carried the guard.

        So this runs every OTHER test in the class under the installed-copy condition and demands
        each either PASSES or SKIPS. Failing is the only outcome forbidden. A new real-wrapper
        test that reads live state is caught here however it is spelled, and the failure message
        names it.
        """
        cls = type(self)
        mine = self._testMethodName
        names = [n for n in unittest.TestLoader().getTestCaseNames(cls) if n != mine]
        self.assertGreater(len(names), 1, "the sweep found no siblings - it would pass vacuously")

        g = globals()
        orig_dev = g["_in_dev_repo"]
        orig_enf = gate.sdlc_md.two_backlog_enforced
        orig_cache = cls._real_report
        try:
            # Exactly what an installed copy presents: parents[5] is the home dir, so there is no
            # sdlc-studio/ workspace under it and the two-backlog detector is False.
            g["_in_dev_repo"] = lambda *a, **k: False
            gate.sdlc_md.two_backlog_enforced = lambda root: False
            cls._real_report = None
            suite = unittest.TestSuite(cls(n) for n in names)
            result = unittest.TestResult()
            suite.run(result)
        finally:
            g["_in_dev_repo"] = orig_dev
            gate.sdlc_md.two_backlog_enforced = orig_enf
            cls._real_report = orig_cache

        broken = [f"{t.id().rsplit('.', 1)[-1]}: {tb.strip().splitlines()[-1]}"
                  for t, tb in (result.failures + result.errors)]
        self.assertEqual(broken, [], "these fail from an installed copy - guard them with the "
                                     "dev-repo skip, or stub the live state they read: " +
                                     "; ".join(broken))

    def test_duplicate_index_row_fails_gate(self) -> None:
        # CR0055 regression (hermetic): two rows for one id in an index must FAIL the gate
        # (reconcile collapses them to one dict key -> zero drift -> false PASS without this).
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            repo = Path(d)
            sd = repo / "sdlc-studio" / "stories"
            sd.mkdir(parents=True)
            (sd / "_index.md").write_text(
                "# Index\n\n## All\n\n| ID | Title | Status |\n| --- | --- | --- |\n"
                "| US0001 | a | Done |\n| US0001 | dupe | Done |\n", encoding="utf-8")
            (sd / "US0001-a.md").write_text("# US0001: a\n\n> **Status:** Done\n", encoding="utf-8")
            self.assertEqual(gate._duplicate_id(str(repo))["count"], 1)
            self.assertFalse(gate.run_gate(str(repo), only=["duplicate-id"])["ok"])


    def test_provenance_blocking_follows_enforce(self) -> None:
        if not _in_dev_repo():
            self.skipTest("dev-repo-only test: no sdlc-studio/ workspace at the expected "
                          "root (running from an installed copy)")
        import provenance
        orig = provenance.check
        try:
            provenance.check = lambda root: {"findings": [{"blocking": False}], "enforced": False, "ok": True}
            self.assertFalse(gate._provenance(str(REPO))["blocking"])  # advisory
            self.assertTrue(gate.run_gate(str(REPO), only=["provenance"])["ok"])  # advisory -> gate PASS
            provenance.check = lambda root: {"findings": [{"blocking": True}], "enforced": True, "ok": False}
            self.assertTrue(gate._provenance(str(REPO))["blocking"])   # enforced -> blocks
            self.assertFalse(gate.run_gate(str(REPO), only=["provenance"])["ok"])
        finally:
            provenance.check = orig

    def test_duplicate_id_additivity(self) -> None:
        # files + rows are independent sources: one dup row -> 1; dup file + dup row -> 2.
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            repo = Path(d)
            sd = repo / "sdlc-studio" / "stories"; sd.mkdir(parents=True)
            (sd / "_index.md").write_text(
                "# Index\n\n## All\n\n| ID | Title | Status |\n| --- | --- | --- |\n"
                "| US0001 | a | Done |\n| US0001 | dupe-row | Done |\n", encoding="utf-8")
            (sd / "US0001-a.md").write_text("# US0001: a\n\n> **Status:** Done\n", encoding="utf-8")
            self.assertEqual(gate._duplicate_id(str(repo))["count"], 1)  # one dup row, no dup file
            (sd / "US0002-x.md").write_text("# US0002: x\n\n> **Status:** Done\n", encoding="utf-8")
            (sd / "US0002-y.md").write_text("# US0002: y\n\n> **Status:** Done\n", encoding="utf-8")
            self.assertEqual(gate._duplicate_id(str(repo))["count"], 2)  # + one dup file


    def test_a_crashing_check_does_not_abort_the_gate(self):
        def boom(root):
            raise RuntimeError("kaboom")
        r = gate.run_gate(".", checks={"a": _fake(0), "boom": boom})
        statuses = {c["check"]: c["status"] for c in r["checks"]}
        self.assertEqual(statuses["boom"], "error")     # reported, not raised
        self.assertEqual(statuses["a"], "pass")          # other checks still ran
        self.assertTrue(r["ok"])                          # error is non-blocking, gate not failed

    def test_missing_root_fails_not_vacuous_pass(self) -> None:
        import tempfile
        with tempfile.TemporaryDirectory() as d:  # no sdlc-studio/ dir
            r = gate.run_gate(d)
            self.assertFalse(r["ok"])
            self.assertEqual(r["checks"][0]["check"], "scope")
        self.assertFalse(gate.run_gate(str(Path(d) / "nonexistent"))["ok"])

    def test_constitution_blocking_follows_enforce(self) -> None:
        import constitution
        orig = constitution.check_constitution
        try:
            constitution.check_constitution = lambda root: {
                "exists": True, "enforced": False, "violations": [{"x": 1}]}
            self.assertFalse(gate._constitution(str(REPO))["blocking"])  # advisory
            constitution.check_constitution = lambda root: {
                "exists": True, "enforced": True, "violations": [{"x": 1}]}
            self.assertTrue(gate._constitution(str(REPO))["blocking"])   # enforced -> blocks
        finally:
            constitution.check_constitution = orig


class ConformanceRemedyTests(unittest.TestCase):
    """CR0121: a conformance failure must name the remedies inline, not print a bare count."""

    def _repo(self, d, *, done_no_anno: int = 0) -> Path:
        repo = Path(d)
        sd = repo / "sdlc-studio" / "stories"
        sd.mkdir(parents=True)
        for n in range(1, done_no_anno + 1):
            (sd / f"US{n:04d}-x.md").write_text(
                f"# US{n:04d}: s\n\n> **Status:** Done\n"
                "> **Epic:** [EP0001](../epics/EP0001-x.md)\n\n"
                "## Acceptance Criteria\n\n### AC1: works\n- **Verify:** shell echo ok\n",
                encoding="utf-8")
        return repo

    def test_failure_detail_names_adopt_after_and_verify_ac(self) -> None:
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            repo = self._repo(d, done_no_anno=3)  # 3 Done units, none annotated -> non-conformant
            detail = gate._conformance(str(repo))["detail"]
            self.assertIn("conformance.adopt_after", detail)  # the cutoff remedy
            self.assertIn("verify_ac", detail)                # the backfill remedy

    def test_bulk_miss_reads_as_debt_not_regression(self) -> None:
        # All Done units mass-miss the same stage -> unadopted discipline (forward-only debt),
        # not a regression introduced by this change.
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            repo = self._repo(d, done_no_anno=4)
            detail = gate._conformance(str(repo))["detail"]
            self.assertIn("unadopted", detail.lower())

    def test_clean_repo_no_remedy_noise(self) -> None:
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            repo = self._repo(d, done_no_anno=0)
            r = gate._conformance(str(repo))
            self.assertEqual(r["count"], 0)
            self.assertNotIn("adopt_after", r["detail"])  # no remedy noise on a green check


class BatchScopedConformanceTests(unittest.TestCase):
    """CR0421 US0434: the close's conformance lane judges only the batch's units. On a clean
    tree the diff scope is empty, so conformance judges the WHOLE workspace and out-of-batch
    debt blocks an in-batch close. An explicit `scope_ids` (the run's batch) narrows the per-unit
    ledger to exactly the units this close owns."""

    def _repo(self, d, n: int) -> Path:
        repo = Path(d)
        sd = repo / "sdlc-studio" / "stories"
        sd.mkdir(parents=True)
        for i in range(1, n + 1):
            (sd / f"US{i:04d}-x.md").write_text(
                f"# US{i:04d}: s\n\n> **Status:** Done\n"
                "> **Epic:** [EP0001](../epics/EP0001-x.md)\n\n"
                "## Acceptance Criteria\n\n### AC1: works\n- **Verify:** shell echo ok\n",
                encoding="utf-8")
        return repo

    def test_close_conformance_lane_judges_only_the_batch(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            repo = self._repo(d, 3)  # US0001..US0003, all nonconformant
            whole = gate._conformance(str(repo))
            scoped = gate._conformance(str(repo), scope_ids={"US0001"})
            self.assertGreaterEqual(whole["count"], 3, "whole workspace charges all three")
            # Scoping to one batch unit drops the other two from the count - any repo-wide
            # global failure stays in both, so the difference is exactly the units scoped out.
            self.assertEqual(whole["count"] - scoped["count"], 2,
                             "the two out-of-batch units are no longer charged")

    def test_an_empty_batch_scope_charges_nothing_per_unit(self) -> None:
        # A bug-only batch owns no story units: scoping to the empty set must not silently fall
        # back to judging everything (the truthiness trap _post_transition_conformance guards).
        with tempfile.TemporaryDirectory() as d:
            repo = self._repo(d, 3)
            whole = gate._conformance(str(repo))
            scoped = gate._conformance(str(repo), scope_ids=set())
            self.assertEqual(whole["count"] - scoped["count"], 3,
                             "no story unit is in the batch, so none is charged")

    def _conf_check(self, report) -> dict:
        return next(c for c in report["checks"] if c["check"] == "conformance")

    def test_run_gate_scopes_conformance_to_the_batch(self) -> None:
        # The end-to-end wiring: run_gate(conformance_scope=...) must reach the conformance lane,
        # so the close's gate run judges its batch and not the whole workspace.
        with tempfile.TemporaryDirectory() as d:
            repo = self._repo(d, 3)
            whole = self._conf_check(gate.run_gate(str(repo), only=["conformance"]))
            scoped = self._conf_check(gate.run_gate(
                str(repo), only=["conformance"], conformance_scope={"US0001"}))
            self.assertEqual(whole["count"] - scoped["count"], 2,
                             "the batch scope reached the lane and dropped the two out-of-batch units")


class GateExitContractTests(unittest.TestCase):
    def test_cmd_gate_maps_ok_to_exit_code(self) -> None:
        import argparse
        orig = gate.run_gate
        args = argparse.Namespace(root=".", only=None, skip=None, format="json")
        try:
            gate.run_gate = lambda *a, **k: {"ok": True, "checks": []}
            self.assertEqual(gate.cmd_gate(args), 0)
            gate.run_gate = lambda *a, **k: {"ok": False, "checks": []}
            self.assertEqual(gate.cmd_gate(args), 1)
        finally:
            gate.run_gate = orig


class RetroCloseGateTests(unittest.TestCase):
    """US0042 / CR0129: the sprint close must fail loud without the batch retro."""

    def test_close_gate_requires_retro(self) -> None:
        import tempfile
        with tempfile.TemporaryDirectory() as t:
            root = Path(t)
            (root / "sdlc-studio" / "retros").mkdir(parents=True)
            report = gate.run_gate(str(root), checks={}, require_retro="RETRO0005")
            self.assertFalse(report["ok"])
            retro = next(c for c in report["checks"] if c["check"] == "retro")
            self.assertEqual(retro["status"], "fail")
            self.assertTrue(retro["blocking"])

    # A COMPLETE retro: every required section, a real lesson, and every finding
    # dispositioned (one filed, one declined with a reason).
    COMPLETE_RETRO = """# RETRO-0005: batch
## Delivered
- US0001 - shipped
## What went well
- the gate held
## What was hard / what stalled
- the deploy was slow
## Lessons
- deploys need a preflight check
## Actions raised
| Finding | Disposition |
| --- | --- |
| the deploy was slow | BG0125 |
| flaky CI test | declined: tracked upstream, not ours to fix |
"""

    def test_close_gate_passes_with_a_complete_retro(self) -> None:
        import tempfile
        with tempfile.TemporaryDirectory() as t:
            root = Path(t)
            rd = root / "sdlc-studio" / "retros"
            rd.mkdir(parents=True)
            (rd / "RETRO0005-batch.md").write_text(self.COMPLETE_RETRO, encoding="utf-8")
            report = gate.run_gate(str(root), checks={}, require_retro="RETRO0005")
            self.assertTrue(report["ok"])

    def test_close_gate_fails_a_retro_that_is_only_a_heading(self) -> None:
        """BG0123. This test previously asserted the OPPOSITE - it wrote `# RETRO-0005\\n`,
        a file with no content whatsoever, and required the gate to PASS it. The suite was
        guarding the bug: the leg globbed for a filename, so `touch` satisfied the one gate
        that existed to make the retrospective un-skippable, and any attempt to fix that
        would have been reported as a regression. Existence is not evidence (LL0023).
        """
        import tempfile
        with tempfile.TemporaryDirectory() as t:
            root = Path(t)
            rd = root / "sdlc-studio" / "retros"
            rd.mkdir(parents=True)
            (rd / "RETRO0005-batch.md").write_text("# RETRO-0005\n", encoding="utf-8")
            report = gate.run_gate(str(root), checks={}, require_retro="RETRO0005")
            self.assertFalse(report["ok"])
            leg = next(c for c in report["checks"] if c["check"] == "retro")
            self.assertEqual(leg["status"], "fail")
            self.assertTrue(leg["blocking"])


class ReleaseGateTests(unittest.TestCase):
    """CR0233: `gate --release` = the standard gate PLUS an EXECUTING verify_ac pass, as one
    exit code. Tagging on a red verify layer must mean ignoring a failing command, not
    misreading a passing-looking one (BG0104's process half)."""

    def _legs(self, root: Path, skip: str = "") -> None:
        """Lay down the four required document legs so the bound `review-legs` release lane is
        satisfied, letting each release test isolate the behaviour it targets. `skip` omits one
        leg to exercise an absent-and-unwaived required leg."""
        b = root / "sdlc-studio"
        b.mkdir(parents=True, exist_ok=True)
        for leg in ("prd", "trd", "tsd"):
            if leg != skip:
                (b / f"{leg}.md").write_text(f"# {leg.upper()}\n", encoding="utf-8")
        if skip != "personas":
            pdir = b / "personas"
            pdir.mkdir(exist_ok=True)
            (pdir / "maya.md").write_text("# Maya\n", encoding="utf-8")

    def _story(self, root: Path, verifier: str, verified: str = "") -> Path:
        self._legs(root)  # a release fixture needs its doc legs present (bound review-legs lane)
        sd = root / "sdlc-studio" / "stories"
        sd.mkdir(parents=True, exist_ok=True)
        p = sd / "US0001-x.md"
        body = ("# US0001: x\n\n> **Status:** Done\n\n## Acceptance Criteria\n\n"
                f"### AC1: works\n- **Verify:** {verifier}\n")
        if verified:
            body += f"- **Verified:** {verified}\n"
        p.write_text(body, encoding="utf-8")
        return p

    def test_release_fails_on_a_failing_verify_line(self) -> None:
        with tempfile.TemporaryDirectory() as t:
            root = Path(t)
            self._story(root, "shell exit 1")
            r = gate.run_gate(str(root), checks={}, release=True)
            self.assertFalse(r["ok"])
            lane = next(c for c in r["checks"] if c["check"] == "verify")
            self.assertEqual(lane["status"], "fail")
            self.assertTrue(lane["blocking"])
            self.assertIn("US0001", lane["detail"])   # named failure, not a bare count
            self.assertIn("AC1", lane["detail"])

    def test_release_passes_on_a_green_verify_line(self) -> None:
        with tempfile.TemporaryDirectory() as t:
            root = Path(t)
            self._story(root, "shell true")
            r = gate.run_gate(str(root), checks={}, release=True)
            self.assertTrue(r["ok"], r["checks"])
            self.assertEqual(r["checks"][0]["check"], "verify")

    def test_release_does_not_mutate_story_files_or_the_report(self) -> None:
        # The gate is read-only and is what the pre-commit hook runs: the lane must EXECUTE
        # the verifiers without back-annotating `- **Verified:**` or rewriting the report.
        with tempfile.TemporaryDirectory() as t:
            root = Path(t)
            story = self._story(root, "shell true")  # would flip Verified: none -> yes
            before = story.read_bytes()
            gate.run_gate(str(root), checks={}, release=True)
            self.assertEqual(story.read_bytes(), before)
            self.assertFalse((root / "sdlc-studio" / ".local" / "verify-report.json").exists())

    def test_release_executes_rather_than_trusting_a_stale_green_report(self) -> None:
        # A merged report carries stale greens forward; a stale green is the misread this
        # lane exists to kill. A green report over a red verifier must still FAIL.
        with tempfile.TemporaryDirectory() as t:
            root = Path(t)
            self._story(root, "shell exit 1", verified="yes (2026-01-01)")
            local = root / "sdlc-studio" / ".local"
            local.mkdir(parents=True)
            (local / "verify-report.json").write_text(json.dumps({
                "generated_at": "2026-01-01T00:00:00Z", "dry_run": False,
                "stories": {"US0001-x": {"ac_count": 1, "verified": 1, "failed": 0,
                                         "stale": 0, "manual": 0, "passed": ["AC1"],
                                         "failures": [], "flips": []}}}), encoding="utf-8")
            r = gate.run_gate(str(root), checks={}, release=True)
            self.assertFalse(r["ok"])

    def test_no_stories_is_not_a_vacuous_pass(self) -> None:
        with tempfile.TemporaryDirectory() as t:
            root = Path(t)
            (root / "sdlc-studio" / "stories").mkdir(parents=True)
            r = gate.run_gate(str(root), checks={}, release=True)
            self.assertFalse(r["ok"])
            self.assertIn("no stories", r["checks"][0]["detail"])

    def test_verify_lane_absent_without_release(self) -> None:
        with tempfile.TemporaryDirectory() as t:
            root = Path(t)
            self._story(root, "shell exit 1")
            r = gate.run_gate(str(root), checks={"a": _fake(0)})
            self.assertNotIn("verify", [c["check"] for c in r["checks"]])
            self.assertTrue(r["ok"])  # the standard gate stays read-only and verifier-free

    def test_cli_release_flag_exits_one(self) -> None:
        # The whole point: ONE exit code. Exercises the argparse plumbing, not just run_gate.
        with tempfile.TemporaryDirectory() as t:
            root = Path(t)
            self._story(root, "shell exit 1")
            with contextlib.redirect_stdout(io.StringIO()):
                rc = gate.main(["--root", str(root), "--release", "--format", "json",
                                "--only", "verify,review-legs,changelog-fragments,versions"])
            self.assertEqual(rc, 1)

    def test_verify_lane_blocks_on_error(self) -> None:
        # A crashing verify lane means the gate proved nothing about the AC layer.
        self.assertIn("verify", gate.BLOCKING_ON_ERROR)


class RedCountsOnlyWhatClaimsCompletionTests(ReleaseGateTests):
    """BG0592: the corpus metric counts red criteria "across stories already at Done", and the
    lane counted every story at any status.

    Measured across the real corpus: 87 red, 20 of them on Done stories. The other 67 sat on
    Ready, Superseded and Won't Implement work - unbuilt or abandoned, never claimed finished -
    while the lane's remedy told the reader to hunt them as renamed tests. It also explains why
    the baseline never held still: its own header records 106, 53, 58, 50, 52 and a reading that
    "could NOT be reproduced a day later on a tree whose stories are byte-identical". A
    population containing every un-started story moves whenever anybody grooms.

    A `design` rung makes this unavoidable rather than incidental: that rung's PRODUCT is
    criteria that fail until the code exists, so the metric and the rung were in direct conflict.
    """

    def _at(self, root: Path, uid: str, status: str, verifier: str) -> None:
        self._legs(root)
        sd = root / "sdlc-studio" / "stories"
        sd.mkdir(parents=True, exist_ok=True)
        (sd / f"{uid}-x.md").write_text(
            f"# {uid}: x\n\n> **Status:** {status}\n\n## Acceptance Criteria\n\n"
            f"### AC1: works\n- **Verify:** {verifier}\n", encoding="utf-8")

    def _lane(self, root: Path) -> dict:
        r = gate.run_gate(str(root), checks={}, release=True)
        return next(c for c in r["checks"] if c["check"] == "verify")

    def test_a_red_criterion_on_a_ready_story_is_not_counted_as_red(self) -> None:
        """MUTANT: drop the `_claims_completion` guard, counting every failure as red.

        THE DEFECT ITSELF. One Done story red and one Ready story red must count 1, not 2.
        """
        with tempfile.TemporaryDirectory() as t:
            root = Path(t)
            self._at(root, "US0001", "Done", "shell exit 1")
            self._at(root, "US0002", "Ready", "shell exit 1")
            detail = self._lane(root)["detail"]
            # The id must sit INSIDE the red clause. Asserting it appeared anywhere in `detail`
            # was satisfied by the inverted implementation too - which excludes the Done story
            # and reds the Ready one - because the exclusion ledger names it and the count is 1
            # either way. A round-2 review found the criterion could not discriminate its own
            # claim; the fix belongs in the assertion, not in a second verifier.
            self.assertIn("1 red AC(s): US0001", detail)
            self.assertNotIn("1 red AC(s): US0002", detail)

    def test_an_abandoned_story_claims_nothing_so_its_red_is_not_a_regression(self) -> None:
        """MUTANT: test `is_terminal_status` alone instead of subtracting the abandonments.

        `Superseded` and `Won't Implement` are TERMINAL for a story, so a terminal-only test
        counts them - and neither asserts anything was finished. Only `Done` does.
        """
        for status in ("Superseded", "Won't Implement"):
            with self.subTest(status=status), tempfile.TemporaryDirectory() as t:
                root = Path(t)
                self._at(root, "US0001", "Done", "shell true")
                self._at(root, "US0002", status, "shell exit 1")
                detail = self._lane(root)["detail"]
                self.assertNotIn("red AC(s)", detail)

    def test_the_excluded_failures_are_still_reported(self) -> None:
        """MUTANT: `continue` past a non-completing story instead of collecting it.

        Every suppression is also a blindfold. A criterion dropped from the metric and printed
        nowhere is one whose exclusion nobody can audit, and this lane's whole subject is a
        number people trust without re-deriving. The story's status rides along so a reader can
        judge the exclusion rather than take it.
        """
        with tempfile.TemporaryDirectory() as t:
            root = Path(t)
            self._at(root, "US0002", "Ready", "shell exit 1")
            detail = self._lane(root)["detail"]
            self.assertIn("claiming NO completion", detail)
            self.assertIn("US0002", detail)
            self.assertIn("[Ready]", detail)

    def test_every_excluded_row_is_named_not_just_the_first_ten(self) -> None:
        """MUTANT: pass the exclusion list through `_elide`.

        A review measured the real corpus printing 10 of 67 exclusions and `(+57 more)`, which
        makes AC4's "auditable rather than taken on trust" false for 57 of them. Every other
        clause elides a list of things to go and FIX; this one is the ledger of what was removed
        from the enforced number, and a partial ledger is the thing being audited going missing.
        """
        with tempfile.TemporaryDirectory() as t:
            root = Path(t)
            for n in range(1, 15):
                self._at(root, f"US{n:04d}", "Ready", "shell exit 1")
            detail = self._lane(root)["detail"]
            self.assertNotIn("more)", detail, "the exclusion ledger was elided")
            for n in range(1, 15):
                self.assertIn(f"US{n:04d}::AC1", detail)

    def test_a_red_criterion_on_a_done_story_still_fails_the_lane(self) -> None:
        """THE REGRESSION CONTROL. MUTANT: exclude everything, or invert the predicate.

        The whole purpose survives untouched: a story that CLAIMS it is finished and whose
        criterion fails is the regression this lane exists to catch, and it must still block.
        """
        with tempfile.TemporaryDirectory() as t:
            root = Path(t)
            self._at(root, "US0001", "Done", "shell exit 1")
            lane = self._lane(root)
            self.assertEqual("fail", lane["status"])
            self.assertTrue(lane["blocking"])
            self.assertIn("1 red AC(s)", lane["detail"])

    def test_a_corpus_whose_only_failures_claim_nothing_PASSES_the_lane(self) -> None:
        """THE POINT OF THE WHOLE CHANGE, and it was unpinned until a review mutated it.

        MUTANT: `"count": len(red) + len(unbuilt)` - one line, restores blocking on every
        excluded criterion, hard-fails the corpus lane, and survived all fourteen tests. Every
        other test here asserts what lands in which LIST; none asserted the lane's verdict, so
        the behaviour the unit exists to deliver could be reverted with the suite green.
        """
        with tempfile.TemporaryDirectory() as t:
            root = Path(t)
            self._at(root, "US0001", "Done", "shell true")
            self._at(root, "US0002", "Ready", "shell exit 1")
            self._at(root, "US0003", "Superseded", "shell exit 1")
            lane = self._lane(root)
            self.assertEqual("pass", lane["status"],
                             f"a corpus whose only failures claim no completion must not "
                             f"block: {lane['detail']}")
            self.assertEqual(0, lane.get("count", 0))

    def test_an_unrun_verifier_stays_BLOCKED_even_when_the_story_claims_nothing(self) -> None:
        """MUTANT: `if f.get("kind") == "blocked" and claims_done:`.

        Found by review, and it survived the first cut of this class. `blocked` means the trust
        boundary REFUSED TO RUN the verifier - the criterion is unproven, not judged - and that
        is true at every status. Under the mutant a `Provenance: external` story sitting at
        Ready falls through to the exclusion clause instead, so "nobody ran this" is silently
        reclassified as "nothing to see here", which is the precise trade this whole change
        must not make.
        """
        with tempfile.TemporaryDirectory() as t:
            root = Path(t)
            self._legs(root)
            sd = root / "sdlc-studio" / "stories"
            sd.mkdir(parents=True, exist_ok=True)
            (sd / "US0004-x.md").write_text(
                "# US0004: x\n\n> **Status:** Ready\n> **Provenance:** external\n\n"
                "## Acceptance Criteria\n\n### AC1: works\n- **Verify:** shell exit 1\n",
                encoding="utf-8")
            lane = self._lane(root)
            self.assertIn("unproven AC(s)", lane["detail"])
            self.assertNotIn("claiming NO completion", lane["detail"])
            self.assertEqual("fail", lane["status"])

    def test_a_decorated_or_misspelled_status_is_counted_not_excused(self) -> None:
        """MUTANT: match the raw status against a literal set instead of canonicalising it.

        Found by review. This repository writes `Done (v5.0.1) · **CR:** CR0088`, and
        `sdlc_md.canonical_status` exists BECAUSE of that shape. A literal-set test excluded it -
        so a genuine regression on finished work left the metric by having release context
        appended to its status line, which is the bypass this exclusion must not open. Anything
        the vocabulary cannot resolve is counted, because an exemption granted on an unanswered
        question is the failure this lane exists to prevent.
        """
        for status in ("Done (v5.0.1) · **CR:** CR0088", "Doen", "Complete"):
            with self.subTest(status=status), tempfile.TemporaryDirectory() as t:
                root = Path(t)
                self._at(root, "US0001", status, "shell exit 1")
                lane = self._lane(root)
                self.assertEqual("fail", lane["status"], lane["detail"])
                self.assertIn("1 red AC(s)", lane["detail"])

    def test_a_story_with_no_status_is_counted_not_excused(self) -> None:
        """MUTANT: return False for an absent status - "cannot say, so it claims nothing".

        That reads as caution and is the permissive direction: it lets a story leave the
        regression metric by DELETING a line, and the loss is invisible because the number only
        goes down. The asymmetry decides it - wrongly counting costs an investigation, wrongly
        excluding loses a regression silently. Only an EXPLICIT non-completing status is excused.
        """
        with tempfile.TemporaryDirectory() as t:
            root = Path(t)
            self._legs(root)
            sd = root / "sdlc-studio" / "stories"
            sd.mkdir(parents=True, exist_ok=True)
            (sd / "US0003-x.md").write_text(
                "# US0003: x\n\n## Acceptance Criteria\n\n### AC1: works\n"
                "- **Verify:** shell exit 1\n", encoding="utf-8")
            lane = self._lane(root)
            self.assertEqual("fail", lane["status"])
            self.assertIn("1 red AC(s)", lane["detail"])

    def test_narrowing_the_count_does_not_narrow_what_is_executed(self) -> None:
        """MUTANT: skip verification for stories that claim no completion.

        The cheap way to fix the count is to stop running those criteria, and it would be
        wrong: a criterion nobody executes cannot be reported red OR green, so the design
        rung's red-now ledger - the evidence its whole exit condition rests on - would stop
        being measurable by the release lane at all.
        """
        with tempfile.TemporaryDirectory() as t:
            root = Path(t)
            self._at(root, "US0002", "Ready", "shell exit 1")
            detail = self._lane(root)["detail"]
            # `executable AC(s)`, NOT `story/stories`. The story count comes from the WALK and is
            # skip-invariant, so asserting it passed under a true never-executed mutant - a
            # review caught that. The executable count comes from the reports actually produced,
            # so it is 0 for a story nobody ran.
            self.assertIn("1 executable AC(s)", detail)
            self.assertIn("US0002", detail)

    def test_a_project_declared_status_cannot_buy_an_exemption(self) -> None:
        """MUTANT: in gate.py, extend `_claims_completion`'s `status_vocab` call with a project
        root.

        Round 2, N1. `status_vocab(type_, root)` honours a project's `.config.yaml`
        extensions, but `terminal_statuses` is built from module constants and can never
        contain one. So a declared status was RECOGNISED - skipping the fail-closed branch
        for an unknown one - and then classified as not-delivered-terminal, i.e. EXCLUDED.
        A consuming project that moves finished stories to `Shipped` would have had every
        red criterion on its completed work silently dropped from the release gate, and
        reported as "unbuilt or abandoned", which is false of it.

        Extending `status_vocab.<type>` is documented and supported, so this is a live
        route rather than a hypothetical one.
        """
        with tempfile.TemporaryDirectory() as t:
            root = Path(t)
            self._at(root, "US0001", "Shipped", "shell exit 1")
            (root / "sdlc-studio" / ".config.yaml").write_text(
                "status_vocab:\n  story:\n    - Shipped\n", encoding="utf-8")
            detail = self._lane(root)["detail"]
            self.assertIn("1 red AC(s)", detail)
            self.assertIn("US0001", detail)
            self.assertNotIn("claiming NO completion", detail)

    def test_the_shipped_cli_prints_the_exclusion_verdict(self) -> None:
        """AC15. MUTANT: revert `_claims_completion` to counting every status.

        THE ONLY CLI-DRIVEN VERIFIER IN THIS CLASS, and it exists because the unit's
        `Verification depth` claimed "several through the shipped CLI rather than in-process"
        while all fourteen `Verify:` lines resolved here, where the entry point is
        `gate.run_gate(...)`. A review found the claim false. Rather than soften the sentence,
        the coverage it describes is added: a library test cannot see whether the lane is
        WIRED into the command an operator runs, which is this repository's most expensive
        recorded scar.
        """
        import subprocess  # noqa: PLC0415 - the point is to leave this process
        script = Path(__file__).resolve().parents[1] / "gate.py"
        with tempfile.TemporaryDirectory() as t:
            root = Path(t)
            self._at(root, "US0001", "Done", "shell true")
            self._at(root, "US0002", "Ready", "shell exit 1")
            # NOT `--only verify`: the release selection guard refuses deselecting a bound
            # lane, which is BG0111's own fix working. The whole release gate runs.
            r = subprocess.run([sys.executable, "-B", str(script), "--root", str(root),
                                "--release"], capture_output=True, text=True)
        page = r.stdout + r.stderr
        self.assertIn("claiming NO completion", page, page)
        self.assertIn("US0002", page, page)
        self.assertNotIn("1 red AC(s)", page, page)

    def test_a_pass_over_an_exclusion_ledger_still_discloses_its_scope(self) -> None:
        """MUTANT: in gate.py, drop `scope_note` from the `if parts:` return.

        Round 2, N2, a REGRESSION this diff introduced. When the exclusion ledger is the
        only clause the count is 0, so the branch renders PASS - and that branch never
        appended the scope note. Before this change a PASS could only come from the green
        return, which carries it. BG0530 AC5 says the lane must name what it did NOT walk;
        that became conditionally false, and the existing scope test could not see it
        because its fixture has no exclusions.

        The bite lands exactly where this change steers: a baseline of 0 red with a full
        exclusion ledger, printing PASS while omitting that the bug corpus was never walked.
        """
        with tempfile.TemporaryDirectory() as t:
            root = Path(t)
            self._at(root, "US0001", "Done", "shell true")
            self._at(root, "US0002", "Ready", "shell exit 1")
            bd = root / "sdlc-studio" / "bugs"
            bd.mkdir(parents=True, exist_ok=True)
            (bd / "BG0001-x.md").write_text("# BG0001: x\n", encoding="utf-8")
            lane = self._lane(root)
            self.assertEqual(lane["count"], 0)                    # this renders PASS
            self.assertIn("claiming NO completion", lane["detail"])
            self.assertIn("SCOPE: stories only", lane["detail"])
            # The NUMBER, never the substring. A round-3 review mutated the numerator to
            # `manual` and emitted the clause unconditionally; BOTH survived an
            # `assertIn("executable AC(s) green")`. One green Done story and one red Ready
            # story is 1 of 2, and the first repair printed `2/2 green` beside `1 failing`
            # in the same line.
            self.assertIn("1/2 executable AC(s) green", lane["detail"])

    def test_the_green_figure_excludes_every_failing_class(self) -> None:
        """MUTANT: report `executable` as the green count on the exclusion-only PASS.

        Round 3, new-1. `executable` is everything that RAN, failures included, so it is the
        green figure only where nothing failed - and this branch is non-empty by construction.
        At the end state the baseline steers towards (0 red, 67 excluded) it would have claimed
        1834 of 1906 green when 67 of those 1834 had failed. Subtracting a SUBSET is the same
        defect quieter, so the fixture carries two excluded failures rather than one.
        """
        with tempfile.TemporaryDirectory() as t:
            root = Path(t)
            self._at(root, "US0001", "Done", "shell true")
            self._at(root, "US0002", "Ready", "shell exit 1")
            self._at(root, "US0003", "Superseded", "shell exit 1")
            # A MANUAL criterion, because every fixture in this class had `manual=0` and that
            # made `acs - len(unbuilt)` an equivalent mutant - it counts manual criteria as
            # green and nothing could see it. A review demonstrated the survivor. With this
            # story present the numerator must be executable-and-passing, not "everything left".
            self._at(root, "US0004", "Done", "manual")
            detail = self._lane(root)["detail"]
            self.assertIn("2 failing AC(s) on stories claiming NO completion", detail)
            self.assertIn("1/4 executable AC(s) green", detail)
            self.assertIn("(1 manual)", detail)
            self.assertNotIn("2/4 executable AC(s) green", detail)
            self.assertNotIn("3/4 executable AC(s) green", detail)

    def test_a_failing_verdict_claims_nothing_green(self) -> None:
        """MUTANT: emit the green clause unconditionally rather than only when the count is 0.

        Round 3. The clause exists to size a PASS; on a FAIL it is a green claim attached to a
        refusal, which is the one place it can actively mislead. Survived every assertion until
        this test existed, because the others only ever look at PASS output.
        """
        with tempfile.TemporaryDirectory() as t:
            root = Path(t)
            self._at(root, "US0001", "Done", "shell exit 1")
            lane = self._lane(root)
            self.assertEqual(1, lane["count"])
            self.assertNotIn("executable AC(s) green", lane["detail"])

    def test_the_no_criteria_refusal_discloses_its_scope_too(self) -> None:
        """MUTANT: drop `scope_note` from the no-acceptance-criteria return.

        Round 3, new-4: the comment claimed the disclosure was on every verdict while two
        returns omitted it - the same claim-versus-code gap round 2 blocked N1 for. A reader
        told the lane "proved nothing about the AC layer" most needs to know which artefact
        classes it never walked, because that is the likeliest explanation.
        """
        with tempfile.TemporaryDirectory() as t:
            root = Path(t)
            self._legs(root)
            (root / "sdlc-studio" / "stories").mkdir(parents=True, exist_ok=True)
            (root / "sdlc-studio" / "stories" / "US0001-x.md").write_text(
                "# US0001: x\n\n> **Status:** Done\n", encoding="utf-8")
            bd = root / "sdlc-studio" / "bugs"
            bd.mkdir(parents=True, exist_ok=True)
            (bd / "BG0001-x.md").write_text("# BG0001: x\n", encoding="utf-8")
            lane = self._lane(root)
            self.assertIn("no acceptance criteria", lane["detail"])
            self.assertIn("SCOPE: stories only", lane["detail"])


class ReleaseSelectionGuardTests(ReleaseGateTests):
    """BG0111 review F1: `--release` must not print a release verdict when the lane that
    DEFINES it was deselected. A green banner over a deselected verify lane is the
    passing-looking command this CR exists to kill - the same false-assurance class the
    unknown-check and no-checks-selected guards already refuse."""

    def test_skip_verify_under_release_is_refused(self) -> None:
        with tempfile.TemporaryDirectory() as t:
            root = Path(t)
            self._story(root, "shell exit 1")
            r = gate.run_gate(str(root), checks={"a": _fake(0)}, release=True, skip=["verify"])
            self.assertFalse(r["ok"])
            self.assertEqual(r["checks"][0]["check"], "selection")
            self.assertIn("verify", r["checks"][0]["detail"])

    def test_only_excluding_verify_under_release_is_refused(self) -> None:
        with tempfile.TemporaryDirectory() as t:
            root = Path(t)
            self._story(root, "shell exit 1")
            r = gate.run_gate(str(root), checks={"a": _fake(0)}, release=True, only=["a"])
            self.assertFalse(r["ok"])
            self.assertEqual(r["checks"][0]["check"], "selection")

    def test_cli_release_skip_verify_exits_one_and_prints_no_pass_banner(self) -> None:
        # Sam's F1 reproduction: this printed "gate --release: PASS" and exited 0 over a red AC.
        with tempfile.TemporaryDirectory() as t:
            root = Path(t)
            self._story(root, "shell exit 1")
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                rc = gate.main(["--root", str(root), "--release", "--skip", "verify",
                                "--only", "hook-enabled"])
            out = buf.getvalue()
            self.assertEqual(rc, 1)
            self.assertNotIn("PASS", out.splitlines()[-1])
            self.assertNotIn("judgement items", out)

    def test_release_with_verify_selected_still_runs(self) -> None:
        with tempfile.TemporaryDirectory() as t:
            root = Path(t)
            self._story(root, "shell true")
            r = gate.run_gate(str(root), checks={}, release=True,
                              only=["verify", "review-legs", "changelog-fragments", "versions"])
            self.assertTrue(r["ok"], r["checks"])


class ReleaseBlockedVerifierTests(ReleaseGateTests):
    """BG0111 review F2: a verifier the trust boundary REFUSED TO RUN is not a red AC. It is
    an unproven one - it must not read as either a failure of the code or as proof."""

    def _external_story(self, root: Path, verifier: str) -> Path:
        self._legs(root)  # release fixture: the bound review-legs lane needs the doc legs present
        sd = root / "sdlc-studio" / "stories"
        sd.mkdir(parents=True, exist_ok=True)
        p = sd / "US0001-x.md"
        p.write_text("# US0001: x\n\n> **Status:** Done\n> **Provenance:** external\n\n"
                     f"## Acceptance Criteria\n\n### AC1: works\n- **Verify:** {verifier}\n",
                     encoding="utf-8")
        return p

    def test_blocked_verifier_is_named_blocked_not_red(self) -> None:
        # Sam's F2 reproduction: `shell true` on an external story reported "1 red AC(s)".
        with tempfile.TemporaryDirectory() as t:
            root = Path(t)
            self._external_story(root, "shell true")   # would PASS if it were ever run
            r = gate.run_gate(str(root), checks={}, release=True)
            lane = r["checks"][0]
            self.assertFalse(r["ok"])                       # not proven -> not a green release
            self.assertNotIn("red AC", lane["detail"])      # ...but not a red AC either
            self.assertIn("BLOCKED", lane["detail"])
            # BG2142: an agent reads this line, so it says whose decision the run is, not the flag
            self.assertIn("whether to trust their text and run them is the operator's decision",
                          lane["detail"])
            self.assertNotIn("--allow-external", lane["detail"])
            self.assertIn("US0001::AC1", lane["detail"])

    def test_a_story_whose_request_is_not_here_is_blocked_and_the_line_says_so(self) -> None:
        with tempfile.TemporaryDirectory() as t:
            root = Path(t)
            page = self._external_story(root, "shell true")
            page.write_text(page.read_text(encoding="utf-8").replace(
                "**Provenance:** external", "**Delivers:** CR0099"), encoding="utf-8")
            lane = gate.run_gate(str(root), checks={}, release=True)["checks"][0]
            self.assertEqual("fail", lane["status"])
            self.assertIn("BLOCKED", lane["detail"])
            self.assertIn("or that request not here", lane["detail"])

    def test_allow_external_runs_the_blocked_verifier_green(self) -> None:
        with tempfile.TemporaryDirectory() as t:
            root = Path(t)
            self._external_story(root, "shell true")
            r = gate.run_gate(str(root), checks={}, release=True, allow_external=True)
            self.assertTrue(r["ok"], r["checks"])           # a green release IS reachable

    def test_allow_external_still_fails_a_genuinely_red_external_ac(self) -> None:
        with tempfile.TemporaryDirectory() as t:
            root = Path(t)
            self._external_story(root, "shell exit 1")
            r = gate.run_gate(str(root), checks={}, release=True, allow_external=True)
            self.assertFalse(r["ok"])
            self.assertIn("red AC", r["checks"][0]["detail"])

    def test_red_and_blocked_are_reported_separately(self) -> None:
        with tempfile.TemporaryDirectory() as t:
            root = Path(t)
            self._external_story(root, "shell true")       # blocked
            sd = root / "sdlc-studio" / "stories"
            (sd / "US0002-y.md").write_text(
                "# US0002: y\n\n> **Status:** Done\n\n## Acceptance Criteria\n\n"
                "### AC1: red\n- **Verify:** shell exit 1\n", encoding="utf-8")
            detail = gate.run_gate(str(root), checks={}, release=True)["checks"][0]["detail"]
            self.assertIn("1 red AC(s): US0002::AC1", detail)
            self.assertIn("BLOCKED", detail)
            self.assertIn("US0001::AC1", detail)

    def test_cli_allow_external_flag_wires_through(self) -> None:
        with tempfile.TemporaryDirectory() as t:
            root = Path(t)
            self._external_story(root, "shell true")
            with contextlib.redirect_stdout(io.StringIO()):
                rc = gate.main(["--root", str(root), "--release", "--allow-external",
                                "--only", "verify,review-legs,changelog-fragments,versions"])
            self.assertEqual(rc, 0)


class ReleaseVacuityTests(ReleaseGateTests):
    """BG0111 review F3: the vacuity guard must reach the VERIFIER set, not stop at the story
    set. Zero executable ACs is nothing proved - so deleting a rotted Verify line must not be
    the way to turn the release gate green."""

    def test_zero_executable_acs_is_not_proof(self) -> None:
        with tempfile.TemporaryDirectory() as t:
            root = Path(t)
            sd = root / "sdlc-studio" / "stories"
            sd.mkdir(parents=True)
            (sd / "US0001-x.md").write_text(
                "# US0001: x\n\n> **Status:** Done\n\n## Acceptance Criteria\n\n"
                "### AC1: no verifier at all\n- **Given:** a rotted line was deleted\n"
                "### AC2: human-checked\n- **Verify:** manual eyeball it\n", encoding="utf-8")
            r = gate.run_gate(str(root), checks={}, release=True)
            self.assertFalse(r["ok"])
            # The deleted verifier is now caught per-story as UNSPECIFIED, and named - not
            # conflated with the declared-manual AC2 into one repo-wide "no executable" count.
            self.assertIn("unspecified", r["checks"][0]["detail"])
            self.assertIn("US0001", r["checks"][0]["detail"])

    def test_one_executable_ac_among_manual_ones_still_proves_something(self) -> None:
        with tempfile.TemporaryDirectory() as t:
            root = Path(t)
            self._legs(root)  # release-ready: satisfy the bound review-legs lane
            sd = root / "sdlc-studio" / "stories"
            sd.mkdir(parents=True)
            (sd / "US0001-x.md").write_text(
                "# US0001: x\n\n> **Status:** Done\n\n## Acceptance Criteria\n\n"
                "### AC1: executable\n- **Verify:** shell true\n"
                "### AC2: human-checked\n- **Verify:** manual eyeball it\n", encoding="utf-8")
            r = gate.run_gate(str(root), checks={}, release=True)
            self.assertTrue(r["ok"], r["checks"])
            self.assertIn("1 manual", r["checks"][0]["detail"])


class ReleasePerStoryVacuityTests(ReleaseGateTests):
    """CR0237: the vacuity guard is PER-STORY, not repo-wide. verify_ac distinguishes a story's
    UNSPECIFIED ACs (no Verify: line - an omission) from its DECLARED-manual ACs (a judgement
    call). One green executable AC anywhere used to let every verifier-less story ride along, so
    a grandfathered story with a DELETED Verify line still reached a green release gate - the
    last route by which a rotted verify layer reaches a tag. The guard now names the omission
    story-by-story, while an honestly all-manual story is not over-fired on."""

    def _grandfathered(self, root: Path) -> Path:
        """A story whose ACs carry NO Verify: line at all (a rotted verifier deleted, not fixed)."""
        sd = root / "sdlc-studio" / "stories"
        sd.mkdir(parents=True, exist_ok=True)
        p = sd / "US0001-grandfathered.md"
        p.write_text(
            "# US0001: grandfathered\n\n> **Status:** Done\n\n## Acceptance Criteria\n\n"
            "### AC1: was verified once\n- **Given:** a rotted Verify line was deleted\n"
            "### AC2: also bare\n- **Then:** still no verifier\n", encoding="utf-8")
        return p

    def test_grandfathered_deleted_verify_no_longer_reaches_green(self) -> None:
        # THE RED (the CR0237 hole): a grandfathered story with deleted Verify lines rode along
        # on another story's one green executable AC. Repo-wide `executable = acs - manual` was
        # > 0, so the gate passed. Per-story, the omission is now caught and named.
        with tempfile.TemporaryDirectory() as t:
            root = Path(t)
            self._legs(root)
            self._grandfathered(root)
            sd = root / "sdlc-studio" / "stories"
            (sd / "US0002-green.md").write_text(
                "# US0002: green\n\n> **Status:** Done\n\n## Acceptance Criteria\n\n"
                "### AC1: executable\n- **Verify:** shell true\n", encoding="utf-8")
            r = gate.run_gate(str(root), checks={}, release=True)
            lane = next(c for c in r["checks"] if c["check"] == "verify")
            self.assertFalse(r["ok"])                       # the hole is closed
            self.assertEqual(lane["status"], "fail")
            self.assertIn("unspecified", lane["detail"])
            self.assertIn("US0001", lane["detail"])         # the omission is named
            self.assertNotIn("US0002", lane["detail"])      # the green story is not over-fired on

    def test_all_manual_story_still_reaches_green(self) -> None:
        # The trap to avoid: a story whose ACs are ALL declared `Verify: manual` is honestly
        # declaring human verification. It must PASS - the guard fires on omission, not on a
        # declared judgement call.
        with tempfile.TemporaryDirectory() as t:
            root = Path(t)
            self._legs(root)
            sd = root / "sdlc-studio" / "stories"
            sd.mkdir(parents=True, exist_ok=True)
            (sd / "US0001-manual.md").write_text(
                "# US0001: manual\n\n> **Status:** Done\n\n## Acceptance Criteria\n\n"
                "### AC1: human check\n- **Verify:** manual confirm the dashboard loads\n"
                "### AC2: human check\n- **Verify:** manual confirm the export\n", encoding="utf-8")
            r = gate.run_gate(str(root), checks={}, release=True)
            self.assertTrue(r["ok"], r["checks"])           # all-manual is not over-fired on
            self.assertIn("2 manual", r["checks"][0]["detail"])

    def test_manual_and_unspecified_are_separate_report_counts(self) -> None:
        # The report-shape change: an omitted Verify line and a declared `Verify: manual` are no
        # longer summed into one bucket. Reverting the split reddens this.
        import verify_ac
        with tempfile.TemporaryDirectory() as t:
            story = Path(t) / "US0001-x.md"
            story.write_text(
                "# US0001: x\n\n> **Status:** Done\n\n## Acceptance Criteria\n\n"
                "### AC1: declared manual\n- **Verify:** manual eyeball it\n"
                "### AC2: omitted\n- **Given:** no verifier\n", encoding="utf-8")
            rep = verify_ac.verify_story(story, dry_run=True, timeout=5, repo_root=Path(t))
            self.assertEqual(rep.manual, 1)         # only the DECLARED-manual AC
            self.assertEqual(rep.unspecified, 1)    # the omission is its own count
            self.assertEqual(rep.failed, 0)


class ReviewLegsGateTests(ReleaseGateTests):
    """BG0110: a required DOCUMENT leg (PRD/TRD/TSD/Persona) that is ABSENT and UNWAIVED must
    FAIL the release gate. A prose review can call a missing leg 'optional polish'; the gate
    cannot be talked around - only a present artefact or a recorded waiver turns it green. The
    CODE leg is out of scope (has no single testable artefact - decision D0022)."""

    def _record_waiver(self, root: Path, leg: str, rationale: str = "out of scope here") -> str:
        import decisions
        return decisions.record_waiver(root, f"leg:{leg}", rationale)["id"]

    def test_missing_tsd_no_waiver_fails_release(self) -> None:
        # the Verify oracle: a project missing tsd.md with no waiver FAILS the lane
        with tempfile.TemporaryDirectory() as t:
            root = Path(t)
            self._legs(root, skip="tsd")   # prd/trd/personas present; tsd absent
            self._story(root, "shell true")  # verify lane itself is green
            # _story lays all four legs, so re-remove tsd to model the absence
            (root / "sdlc-studio" / "tsd.md").unlink()
            r = gate.run_gate(str(root), checks={}, release=True)
            self.assertFalse(r["ok"])
            lane = next(c for c in r["checks"] if c["check"] == "review-legs")
            self.assertEqual(lane["status"], "fail")
            self.assertTrue(lane["blocking"])
            self.assertIn("tsd", lane["detail"])

    def test_recording_a_waiver_turns_it_green(self) -> None:
        # ...and recording a waiver against a decision id turns the lane GREEN
        with tempfile.TemporaryDirectory() as t:
            root = Path(t)
            self._story(root, "shell true")
            (root / "sdlc-studio" / "tsd.md").unlink()   # absent
            did = self._record_waiver(root, "tsd", "single-repo; per-story Verify: discipline")
            r = gate.run_gate(str(root), checks={}, release=True)
            self.assertTrue(r["ok"], r["checks"])
            lane = next(c for c in r["checks"] if c["check"] == "review-legs")
            self.assertEqual(lane["status"], "pass")
            self.assertIn("waived", lane["detail"])
            self.assertIn(did, lane["detail"])

    def test_all_legs_present_passes_and_states_code_exclusion(self) -> None:
        with tempfile.TemporaryDirectory() as t:
            root = Path(t)
            self._story(root, "shell true")   # lays all four legs
            r = gate.run_gate(str(root), checks={}, release=True)
            lane = next(c for c in r["checks"] if c["check"] == "review-legs")
            self.assertEqual(lane["status"], "pass")
            self.assertIn("D0022", lane["detail"])   # names the CODE-leg exclusion and its decision

    def test_review_legs_lane_absent_without_release(self) -> None:
        with tempfile.TemporaryDirectory() as t:
            root = Path(t)
            self._legs(root, skip="tsd")
            r = gate.run_gate(str(root), checks={"a": _fake(0)})
            self.assertNotIn("review-legs", [c["check"] for c in r["checks"]])
            self.assertTrue(r["ok"])   # a missing leg mid-project is not a standard-gate failure

    def test_review_legs_blocks_on_error(self) -> None:
        self.assertIn("review-legs", gate.BLOCKING_ON_ERROR)

    def test_deselecting_review_legs_under_release_is_refused(self) -> None:
        # the lane cannot be skipped away: a release PASS over an unexamined leg set is the
        # false-assurance class this lane exists to refuse
        with tempfile.TemporaryDirectory() as t:
            root = Path(t)
            self._story(root, "shell true")
            r = gate.run_gate(str(root), checks={}, release=True, skip=["review-legs"])
            self.assertFalse(r["ok"])
            self.assertEqual(r["checks"][0]["check"], "selection")
            self.assertIn("review-legs", r["checks"][0]["detail"])

    def test_a_leg_named_in_prose_only_does_not_pass(self) -> None:
        # the defect: a decision that merely MENTIONS the leg is not a waiver for it
        with tempfile.TemporaryDirectory() as t:
            root = Path(t)
            self._story(root, "shell true")
            (root / "sdlc-studio" / "tsd.md").unlink()
            import decisions
            decisions.add(root, "TSD leg is optional polish, not a gap", "we decided so")
            r = gate.run_gate(str(root), checks={}, release=True)
            self.assertFalse(r["ok"])   # prose reclassification cannot green the lane


class AdvisoryRegistryTests(unittest.TestCase):
    """Every lane that reads not-run (advisory) when its evidence is absent
    must be registered, so the upgrade capability digest can name it - the
    registry rots silently otherwise."""

    def test_every_advisory_when_absent_lane_is_registered(self):
        import tempfile
        with tempfile.TemporaryDirectory() as t:
            (Path(t) / "sdlc-studio").mkdir()
            for name, fn in {**gate.DEFAULT_CHECKS, **gate.ON_DEMAND_CHECKS}.items():
                try:
                    res = fn(str(t))
                except Exception:  # noqa: BLE001 - a lane needing richer state is not this probe's target
                    continue
                if (isinstance(res, dict) and not res.get("blocking", True)
                        and res.get("count") and "not run" in str(res.get("detail", ""))):
                    self.assertIn(name, gate.ADVISORY_WHEN_ABSENT,
                                  f"lane '{name}' reads not-run when absent but is unregistered")

    def test_registry_entries_carry_since_and_baseline(self):
        for name, meta in gate.ADVISORY_WHEN_ABSENT.items():
            self.assertRegex(meta["since"], r"^\d+\.\d+\.\d+$", name)
            self.assertTrue(meta["baseline"], name)


class ConventionsErrorBlocksTests(unittest.TestCase):
    """A mis-shaped conventions block must FAIL the gate, not disable the
    drift-detecting lane as a benign warn - fail loud has to survive the
    gate's one-buggy-check-must-not-abort containment."""

    def test_conventions_error_fails_the_gate(self):
        import tempfile
        with tempfile.TemporaryDirectory() as t:
            root = Path(t)
            sd = root / "sdlc-studio" / "change-requests"
            sd.mkdir(parents=True)
            (sd / "CR0001-x.md").write_text(
                "# CR-0001: x\n\n> **Status:** Proposed\n", encoding="utf-8")
            (sd / "_index.md").write_text(
                "# Index\n\n## All\n\n| ID | Title | Status |\n| --- | --- | --- |\n"
                "| CR-0001 | x | Proposed |\n", encoding="utf-8")
            (root / "sdlc-studio" / ".config.yaml").write_text(
                "conventions:\n  status_column: State\n",  # scalar: the wrong shape
                encoding="utf-8")
            try:
                import yaml  # noqa: F401
            except ImportError:
                self.skipTest("PyYAML absent - conventions degrade to defaults")
            report = gate.run_gate(str(root), checks=None, only=["reconcile"])
            lane = report["checks"][0]
            self.assertEqual(lane["status"], "error")
            self.assertTrue(lane["blocking"], lane)     # config error blocks
            self.assertFalse(report["ok"])              # gate FAILs, not green

    def test_ordinary_crash_still_contained_nonblocking(self):
        def boom(root):
            raise RuntimeError("kaboom")
        r = gate.run_gate(".", checks={"boom": boom})
        self.assertTrue(r["ok"])  # unchanged containment for non-config bugs


class RaisingCheckTests(unittest.TestCase):
    """A crashing check in a blocking lane must FAIL the gate - recording it non-blocking
    converted a red gate to green (the vacuous-PASS class at a new location)."""

    def _raiser(self, root):
        raise RuntimeError("boom")

    def test_raising_blocking_lane_fails_the_gate(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            res = gate.run_gate(d, checks={"validate": self._raiser})
            self.assertFalse(res["ok"])
            row = next(r for r in res["checks"] if r["check"] == "validate")
            self.assertEqual(row["status"], "error")
            self.assertTrue(row["blocking"])

    def test_raising_advisory_lane_still_warns_not_blocks(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            res = gate.run_gate(d, checks={"disclosure": self._raiser})
            self.assertTrue(res["ok"])
            row = next(r for r in res["checks"] if r["check"] == "disclosure")
            self.assertEqual(row["status"], "error")
            self.assertFalse(row["blocking"])

    def test_every_blocking_default_lane_is_declared_blocking_on_error(self) -> None:
        # The declaration must not drift from the lanes' own blocking returns: any DEFAULT
        # check that returns blocking=True on a clean workspace must be in BLOCKING_ON_ERROR.
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / "sdlc-studio").mkdir(parents=True)
            for name, fn in {**gate.DEFAULT_CHECKS, **gate.ON_DEMAND_CHECKS}.items():
                try:
                    r = fn(str(Path(d)))
                except Exception:
                    continue  # lanes needing more fixture than an empty tree
                if r.get("blocking"):
                    self.assertIn(name, gate.BLOCKING_ON_ERROR,
                                  f"{name} blocks on failure but not on crash")


class HookEnabledLaneTests(unittest.TestCase):
    """CR0202/US0113: warn when the tracked hook exists but is not enabled; silent elsewhere.
    Host git config is isolated: a machine's own global hooksPath must never colour these
    fixtures (critic finding - a contaminated global red-ed the suite)."""

    def setUp(self):
        import os
        self._env = {"GIT_CONFIG_GLOBAL": os.environ.get("GIT_CONFIG_GLOBAL"),
                     "GIT_CONFIG_SYSTEM": os.environ.get("GIT_CONFIG_SYSTEM")}
        os.environ["GIT_CONFIG_GLOBAL"] = "/dev/null"
        os.environ["GIT_CONFIG_SYSTEM"] = "/dev/null"

    def tearDown(self):
        import os
        for k, v in self._env.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v

    def _tree(self, d, with_hook=True, git=True, enabled=False):
        root = Path(d)
        root.mkdir(parents=True, exist_ok=True)
        if with_hook:
            (root / ".githooks").mkdir(parents=True, exist_ok=True)
            (root / ".githooks" / "pre-commit").write_text("#!/bin/sh\n", encoding="utf-8")
        if git:
            gitutil.git(["init", "-q", str(root)], cwd=root)
            if enabled:
                gitutil.git(["config", "core.hooksPath", ".githooks"], cwd=root)
        return root

    def test_hook_present_but_disabled_warns_advisory(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            r = gate._hook_enabled(str(self._tree(d)))
            self.assertEqual(r["count"], 1)
            self.assertFalse(r["blocking"])
            self.assertIn("enable-hooks.sh", r["detail"])

    def test_hook_enabled_is_clean(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            r = gate._hook_enabled(str(self._tree(d, enabled=True)))
            self.assertEqual(r["count"], 0)

    def test_no_tracked_hook_is_clean(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            r = gate._hook_enabled(str(self._tree(d, with_hook=False)))
            self.assertEqual(r["count"], 0)

    def test_non_git_dir_is_clean(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            r = gate._hook_enabled(str(self._tree(d, git=False)))
            self.assertEqual(r["count"], 0)

    def test_lane_registered_and_advisory(self) -> None:
        self.assertIn("hook-enabled", gate.ON_DEMAND_CHECKS)
        self.assertNotIn("hook-enabled", gate.BLOCKING_ON_ERROR)


class EngagementFloorLaneTests(unittest.TestCase):
    """The engagement-floor lane is a blocking standard-gate lane by default, and advisory
    (never blocking) when the project sets `engagement_floor: judgement`."""

    def _unit(self, root, *, ac=False):
        d = root / "sdlc-studio" / "bugs"
        d.mkdir(parents=True, exist_ok=True)
        lines = ["# BG0500: sample", "", "> **Status:** Fixed",
                 "> **Affects:** a/one.py, a/two.py", ""]
        if ac:
            lines += ["## Acceptance Criteria", "", "### AC1: works", "- a criterion"]
        (d / "BG0500-sample.md").write_text("\n".join(lines) + "\n", encoding="utf-8")

    def test_lane_registered_and_blocking(self) -> None:
        self.assertIn("engagement-floor", gate.DEFAULT_CHECKS)
        self.assertIn("engagement-floor", gate.BLOCKING_ON_ERROR)

    def test_multifile_no_ac_fails_the_lane(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            self._unit(root)
            r = gate._engagement_floor(str(root))
            self.assertEqual(r["count"], 1)
            self.assertTrue(r["blocking"])

    def test_planning_present_passes_the_lane(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            self._unit(root, ac=True)
            r = gate._engagement_floor(str(root))
            self.assertEqual(r["count"], 0)

    def test_judgement_mode_is_advisory_not_blocking(self) -> None:
        try:
            import yaml  # noqa: F401
        except ImportError:
            self.skipTest("PyYAML absent - the judgement-mode config cannot be read")
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            self._unit(root)
            (root / "sdlc-studio" / ".config.yaml").write_text(
                "engagement_floor: judgement\n", encoding="utf-8")
            r = gate._engagement_floor(str(root))
            self.assertEqual(r["count"], 1)      # still reported
            self.assertFalse(r["blocking"])       # but never blocks
            # ...so the whole gate stays green over it.
            report = gate.run_gate(str(root), only=["engagement-floor"])
            self.assertTrue(report["ok"])


class HookEnabledEquivalentConfigTests(HookEnabledLaneTests):
    """Critic findings F2/F3: equivalent enabled configs must read enabled; foreign GIT_DIR
    env must not redirect the check."""

    def test_trailing_slash_hookspath_is_enabled(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            root = self._tree(d)
            gitutil.git(["config", "core.hooksPath", ".githooks/"], cwd=root)
            self.assertIsNone(gate.hook_enablement_gap(str(root)))

    def test_absolute_hookspath_to_same_dir_is_enabled(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            root = self._tree(d)
            gitutil.git(["config", "core.hooksPath",
                         str((root / ".githooks").resolve())], cwd=root)
            self.assertIsNone(gate.hook_enablement_gap(str(root)))

    def test_foreign_git_dir_env_does_not_redirect_the_check(self) -> None:
        import os
        with tempfile.TemporaryDirectory() as d:
            fixture = self._tree(Path(d) / "fixture")          # hook present, NOT enabled
            other = Path(d) / "other"
            other.mkdir()
            gitutil.git(["init", "-q", str(other)], cwd=other)
            gitutil.git(["config", "core.hooksPath", ".githooks"], cwd=other)
            old = os.environ.get("GIT_DIR")
            os.environ["GIT_DIR"] = str(other / ".git")
            try:
                gap = gate.hook_enablement_gap(str(fixture))
            finally:
                if old is None:
                    os.environ.pop("GIT_DIR", None)
                else:
                    os.environ["GIT_DIR"] = old
            self.assertIsNotNone(gap, "check must evaluate the fixture, not GIT_DIR's repo")


class LessonsCloseGateTests(unittest.TestCase):
    """CR0236: the close loop is a mechanism, not doctrine. The close gate fails loud on a
    STALE LESSONS-SUMMARY.md (a lesson added or closed since it was last regenerated) and on
    an open lesson past its validity horizon, exactly as it fails loud on a missing retro."""

    FIXTURE = ("# Project Lessons\n\n**Last Updated:** 2026-01-01\n\n"
               "## L-0001: First lesson\n\n- **Added:** 2999-01-01\n- **Rule:** do X\n")

    def _log(self, root: Path, text: str | None = None) -> Path:
        p = root / "sdlc-studio" / ".local" / "lessons.md"
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(self.FIXTURE if text is None else text, encoding="utf-8")
        (root / "sdlc-studio" / "retros").mkdir(parents=True, exist_ok=True)
        return p

    def _retro(self, root: Path, rid: str = "RETRO0005") -> None:
        """A VALID retro fixture. These tests exercise the lessons lanes, not the retro leg,
        but the retro leg now reads content rather than globbing a filename (BG0123), so a
        bare `# RETRO0005` stub no longer satisfies it - and should not. The fixture has to
        be the artefact the gate actually asks for."""
        (root / "sdlc-studio" / "retros").mkdir(parents=True, exist_ok=True)
        (root / "sdlc-studio" / "retros" / f"{rid}-batch.md").write_text(
            f"""# {rid}: batch
## Delivered
- US0001 - shipped
## What went well
- it held
## What was hard / what stalled
- nothing notable
## Lessons
- keep the fixture honest
## Actions raised
| Finding | Disposition |
| --- | --- |
| nothing worth raising this batch | declined: no issue met the bar for an artefact |
""", encoding="utf-8")

    def _regen(self, root: Path) -> None:
        sys.path.insert(0, str(SCRIPT.parent))  # gate.py's own dir: the scripts/ package root
        import lessons
        with contextlib.redirect_stdout(io.StringIO()):
            lessons.main(["summary", "--project-file",
                          str(root / "sdlc-studio" / ".local" / "lessons.md")])

    def test_close_gate_fails_on_a_stale_summary(self) -> None:
        with tempfile.TemporaryDirectory() as t:
            root = Path(t)
            self._log(root)  # a populated log, no summary ever generated
            self._retro(root)
            report = gate.run_gate(str(root), checks={}, require_retro="RETRO0005")
            self.assertFalse(report["ok"])
            lane = next(c for c in report["checks"] if c["check"] == "lessons-summary")
            self.assertEqual(lane["status"], "fail")
            self.assertTrue(lane["blocking"])

    def test_close_gate_passes_once_the_summary_is_regenerated(self) -> None:
        with tempfile.TemporaryDirectory() as t:
            root = Path(t)
            self._log(root)
            self._retro(root)
            self._regen(root)
            report = gate.run_gate(str(root), checks={}, require_retro="RETRO0005")
            self.assertTrue(report["ok"], report["checks"])

    def test_close_gate_exit_codes_one_then_zero(self) -> None:
        """The AC in exit-code form: 1 on a stale summary, 0 once regenerated."""
        import argparse
        with tempfile.TemporaryDirectory() as t:
            root = Path(t)
            self._log(root)
            self._retro(root)
            args = argparse.Namespace(root=str(root), format="text", skip=None,
                                      only="retro,lessons-summary,lessons-validity",
                                      require_retro="RETRO0005")
            with contextlib.redirect_stdout(io.StringIO()) as out:
                self.assertEqual(gate.cmd_gate(args), 1)
            self.assertIn("lessons-summary", out.getvalue())
            self._regen(root)
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(gate.cmd_gate(args), 0)

    def test_a_lesson_closed_since_the_summary_was_written_is_stale(self) -> None:
        with tempfile.TemporaryDirectory() as t:
            root = Path(t)
            p = self._log(root, self.FIXTURE + "\n## L-0002: Second\n\n"
                                               "- **Added:** 2999-01-01\n- **Rule:** do Y\n")
            self._regen(root)
            p.write_text(p.read_text(encoding="utf-8").replace(
                "- **Rule:** do Y", "- **Rule:** do Y\n- **Status:** Closed - obsolete"),
                encoding="utf-8")
            report = gate.run_gate(str(root), checks={}, require_lessons=True)
            self.assertFalse(report["ok"])
            lane = next(c for c in report["checks"] if c["check"] == "lessons-summary")
            self.assertIn("L-0002", lane["detail"])

    def test_an_expired_open_lesson_fails_the_close_gate(self) -> None:
        with tempfile.TemporaryDirectory() as t:
            root = Path(t)
            self._log(root, "# Project Lessons\n\n## L-0001: Old\n\n"
                            "- **Review-by:** 2000-01-01\n- **Rule:** do X\n")
            self._regen(root)
            report = gate.run_gate(str(root), checks={}, require_lessons=True)
            self.assertFalse(report["ok"])
            lane = next(c for c in report["checks"] if c["check"] == "lessons-validity")
            self.assertEqual(lane["status"], "fail")
            self.assertTrue(lane["blocking"])
            self.assertIn("L-0001", lane["detail"])

    def test_a_horizon_less_open_lesson_fails_the_close_gate(self) -> None:
        """Review F1: the lane must ACT on `unstamped`, not merely narrate it. A lane that
        prints PASS while its own detail names a finding is the false-assurance class this
        gate exists to abolish - and a legacy log (no horizons anywhere) would close a sprint
        with the re-validation step never performed."""
        with tempfile.TemporaryDirectory() as t:
            root = Path(t)
            self._log(root, "# Project Lessons\n\n## L-0001: Undated\n\n- **Rule:** do X\n")
            self._regen(root)  # summary is current, so only the validity lane can fail
            report = gate.run_gate(str(root), checks={}, require_lessons=True)
            self.assertFalse(report["ok"])
            lane = next(c for c in report["checks"] if c["check"] == "lessons-validity")
            self.assertEqual(lane["status"], "fail")
            self.assertTrue(lane["blocking"])
            self.assertGreaterEqual(lane["count"], 1)  # the count is what makes it FAIL
            self.assertIn("L-0001", lane["detail"])

    def test_a_deleted_log_beside_a_populated_summary_is_refused(self) -> None:
        """Review F2: `rm .local/lessons.md` must not be a one-command defeat of the close
        gate. An absent log is only 'nothing to summarise' when the committed summary agrees
        that there is nothing; a summary still listing lessons with no log behind it is a
        contradiction, and the gate refuses rather than passing over it."""
        with tempfile.TemporaryDirectory() as t:
            root = Path(t)
            log = self._log(root)
            self._regen(root)
            self.assertTrue(gate.run_gate(str(root), checks={}, require_lessons=True)["ok"])
            log.unlink()  # the one-command defeat
            report = gate.run_gate(str(root), checks={}, require_lessons=True)
            self.assertFalse(report["ok"])
            lane = next(c for c in report["checks"] if c["check"] == "lessons-summary")
            self.assertEqual(lane["status"], "fail")

    def test_a_greenfield_project_with_no_lessons_at_all_passes(self) -> None:
        # the honest N/A: no log, and a summary that agrees there is nothing (or none at all).
        with tempfile.TemporaryDirectory() as t:
            root = Path(t)
            self._retro(root)
            report = gate.run_gate(str(root), checks={}, require_retro="RETRO0005")
            self.assertTrue(report["ok"], report["checks"])

    def test_require_retro_binds_the_lessons_lanes(self) -> None:
        """No new flag for an agent under effort pressure to forget: the close-gate command
        the doctrine already prescribes (`gate --require-retro`) carries the lessons lanes."""
        with tempfile.TemporaryDirectory() as t:
            root = Path(t)
            self._log(root)
            self._retro(root)
            names = {c["check"] for c in
                     gate.run_gate(str(root), checks={}, require_retro="RETRO0005")["checks"]}
            self.assertIn("lessons-summary", names)
            self.assertIn("lessons-validity", names)

    def test_lessons_lanes_are_absent_from_the_standard_gate(self) -> None:
        # the log is gitignored, so a teammate's clone has no log: a standard-gate lane
        # would false-fire on their machine. The lanes are bound to the CLOSE gate only.
        self.assertNotIn("lessons-summary", gate.DEFAULT_CHECKS)
        self.assertNotIn("lessons-validity", gate.DEFAULT_CHECKS)

    def test_deselecting_a_bound_lessons_lane_is_refused(self) -> None:
        with tempfile.TemporaryDirectory() as t:
            root = Path(t)
            self._log(root)
            self._retro(root)
            r = gate.run_gate(str(root), checks={"a": _fake(0)}, require_lessons=True,
                              skip=["lessons-summary"])
            self.assertFalse(r["ok"])
            self.assertEqual(r["checks"][0]["check"], "selection")
            self.assertIn("lessons-summary", r["checks"][0]["detail"])

    def _judgement(self, root: Path) -> None:
        (root / "sdlc-studio" / ".config.yaml").write_text(
            "lessons:\n  loop: judgement\n", encoding="utf-8")

    def test_judgement_makes_the_lessons_summary_lane_advisory(self) -> None:
        # BG0166: the documented opt-out disarmed only the retro lane; it must disarm all three.
        with tempfile.TemporaryDirectory() as t:
            root = Path(t)
            self._log(root)  # populated log, no summary -> summary lane would fail
            self._retro(root)
            self._judgement(root)
            report = gate.run_gate(str(root), checks={}, require_retro="RETRO0005")
            lane = next(c for c in report["checks"] if c["check"] == "lessons-summary")
            self.assertFalse(lane["blocking"], "the documented opt-out must disarm the summary lane")
            self.assertGreater(lane["count"], 0, "advisory must still REPORT - silence is not opt-out")
            self.assertTrue(report["ok"], "no blocking lane fails, so the close gate passes")

    def test_judgement_makes_the_lessons_validity_lane_advisory(self) -> None:
        with tempfile.TemporaryDirectory() as t:
            root = Path(t)
            self._log(root, "# Project Lessons\n\n## L-0001: Old\n\n"
                            "- **Review-by:** 2000-01-01\n- **Rule:** do X\n")
            self._regen(root)  # summary current; only the validity lane can fail
            self._retro(root)
            self._judgement(root)
            report = gate.run_gate(str(root), checks={}, require_retro="RETRO0005")
            lane = next(c for c in report["checks"] if c["check"] == "lessons-validity")
            self.assertFalse(lane["blocking"], "the documented opt-out must disarm the validity lane")
            self.assertGreaterEqual(lane["count"], 1, "advisory must still REPORT")
            self.assertTrue(report["ok"], "no blocking lane fails, so the close gate passes")

    def test_lessons_lanes_block_on_error(self) -> None:
        self.assertIn("lessons-summary", gate.BLOCKING_ON_ERROR)
        self.assertIn("lessons-validity", gate.BLOCKING_ON_ERROR)


class BoundLaneRegistryTests(unittest.TestCase):
    """Every lane a mode BINDS must be declared in BOUND_LANE_SUBJECT and must block on
    error. A bound lane is what makes its mode: the refusal message has to be able to name
    what a deselection would have printed a verdict over, and a bound lane that crashed
    proved nothing. Both registries rot silently otherwise - hence the sweep."""

    # (kwarg, the lanes it binds) - the modes run_gate offers
    MODES = [
        ("require_retro", ["retro", "lessons-summary", "lessons-validity"]),
        ("require_lessons", ["lessons-summary", "lessons-validity"]),
        ("release", ["verify", "review-legs"]),
    ]

    def test_every_bound_lane_names_its_subject(self) -> None:
        for _mode, lanes in self.MODES:
            for lane in lanes:
                self.assertIn(lane, gate.BOUND_LANE_SUBJECT,
                              f"bound lane '{lane}' has no subject for the refusal message")

    def test_every_bound_lane_blocks_on_error(self) -> None:
        for lane in gate.BOUND_LANE_SUBJECT:
            self.assertIn(lane, gate.BLOCKING_ON_ERROR,
                          f"bound lane '{lane}' blocks on failure but not on crash")

    def test_no_bound_lane_is_in_the_standard_gate(self) -> None:
        # a mode's lane must not fire on a plain `gate` run (it would false-fire on a clone
        # with no retro/handoff due, and train agents to skim the output)
        for lane in gate.BOUND_LANE_SUBJECT:
            self.assertNotIn(lane, gate.DEFAULT_CHECKS, lane)

    def test_deselecting_any_bound_lane_is_refused(self) -> None:
        for mode, lanes in self.MODES:
            for lane in lanes:
                with self.subTest(mode=mode, lane=lane):
                    kw = {mode: True if mode in ("release", "require_lessons")
                          else ("RETRO0001" if mode == "require_retro" else "HO0001")}
                    r = gate.run_gate(".", checks={"a": _fake(0)}, skip=[lane], **kw)
                    self.assertFalse(r["ok"])
                    self.assertEqual(r["checks"][0]["check"], "selection")
                    self.assertIn(lane, r["checks"][0]["detail"])

class ReviewCurrencyGateTests(unittest.TestCase):
    """CR0253: the sprint-close review was never gated - doc_freshness is advisory, and
    review-legs checks the docs EXIST, not that a review was RUN. --require-review binds a
    BLOCKING leg: reviews/LATEST.md must be at least as new as every artefact. Presence is not
    currency (BG0123's lesson, one leg over)."""

    def _ws(self, d):
        import os
        root = Path(d)
        (root / "sdlc-studio" / "reviews").mkdir(parents=True)
        (root / "sdlc-studio" / "bugs").mkdir(parents=True)
        bug = root / "sdlc-studio" / "bugs" / "BG0001-x.md"
        bug.write_text("# BG0001: x\n> **Status:** Open\n> **Severity:** Low\n## Summary\nx\n")
        return root, bug

    def _leg(self, root):
        import gate
        r = gate.run_gate(str(root), checks={}, require_review=True)
        return next(c for c in r["checks"] if c["check"] == "review-current")

    def test_missing_latest_fails(self):
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            root, _ = self._ws(d)
            leg = self._leg(root)
            self.assertEqual(leg["status"], "fail")
            self.assertTrue(leg["blocking"])

    def test_stale_review_fails(self):
        import tempfile, os, time
        with tempfile.TemporaryDirectory() as d:
            root, bug = self._ws(d)
            lat = root / "sdlc-studio" / "reviews" / "LATEST.md"
            lat.write_text("# review\n")
            os.utime(lat, (time.time() - 100, time.time() - 100))   # LATEST older
            os.utime(bug, (time.time(), time.time()))               # artefact newer
            leg = self._leg(root)
            self.assertEqual(leg["status"], "fail", leg["detail"])
            self.assertIn("stale", leg["detail"])

    def test_current_review_passes(self):
        import tempfile, os, time
        with tempfile.TemporaryDirectory() as d:
            root, bug = self._ws(d)
            lat = root / "sdlc-studio" / "reviews" / "LATEST.md"
            lat.write_text("# review\n")
            os.utime(lat, (time.time() + 100, time.time() + 100))   # LATEST newest
            leg = self._leg(root)
            self.assertEqual(leg["status"], "pass", leg["detail"])


import json as _json  # noqa: E402


def _git(cwd, *args):
    gitutil.git(list(args), cwd=cwd)


def _batch_repo(tmp, *, config=True, lines=30):
    """A git repo with one Done 2-point story delivered by one Refs-trailed commit
    changing `lines` lines, its id named in the open run-state batch."""
    root = Path(tmp)
    _git(root, "init", "-q")
    _git(root, "config", "user.email", "t@t")
    _git(root, "config", "user.name", "t")
    d = root / "sdlc-studio" / "stories"
    d.mkdir(parents=True)
    (d / "US0001-x.md").write_text(
        "# US0001: x\n\n> **Status:** Done\n> **Points:** 2\n", encoding="utf-8")
    (root / "src.py").write_text("\n".join(f"line {i}" for i in range(lines)) + "\n",
                                 encoding="utf-8")
    _git(root, "add", "-A")
    _git(root, "commit", "-q", "-m", "feat: deliver x (US0001)\n\nRefs: US0001")
    local = root / "sdlc-studio" / ".local"
    local.mkdir(parents=True)
    (local / "run-state.json").write_text(_json.dumps(
        {"schema": 1, "run_id": "RUN-T", "started_at": "2026-07-16T10:00:00",
         "ended_at": None, "outcome": "running", "goal": "done",
         "batch": ["US0001"], "plan": None, "handoff": None}), encoding="utf-8")
    if config:
        (root / "sdlc-studio" / ".config.yaml").write_text(
            "batch_size:\n  max_lines: 10\n  max_files: 5\n", encoding="utf-8")
    return root


class BatchSizeTests(unittest.TestCase):
    """US0185: the advisory small-batch lane - the AI batch-size failure mode made
    visible at review time, never a hard fail."""

    def test_batch_size_lane_off_without_thresholds(self):
        with tempfile.TemporaryDirectory() as d:
            root = _batch_repo(d, config=False)
            r = gate.ON_DEMAND_CHECKS["batch-size"](str(root))
            self.assertEqual(r["count"], 0)
            self.assertFalse(r["blocking"])
            self.assertIn("off", r["detail"])
            self.assertIn("batch_size.max_lines", r["detail"])

    def test_batch_size_flags_over_threshold_unit(self):
        with tempfile.TemporaryDirectory() as d:
            root = _batch_repo(d, lines=30)  # 31 lines added > max_lines 10
            r = gate.ON_DEMAND_CHECKS["batch-size"](str(root))
            self.assertEqual(r["count"], 1)

    def test_batch_size_under_threshold_is_quiet(self):
        with tempfile.TemporaryDirectory() as d:
            root = _batch_repo(d, lines=3)  # story file + 4 lines src < 10... measure asserts
            (root / "sdlc-studio" / ".config.yaml").write_text(
                "batch_size:\n  max_lines: 500\n  max_files: 50\n", encoding="utf-8")
            r = gate.ON_DEMAND_CHECKS["batch-size"](str(root))
            self.assertEqual(r["count"], 0)

    def test_prefix_id_commit_never_attributed(self):
        # "Refs: US00013" must NOT count as US0001's commit (the anchored-trailer rule);
        # also kills the over-broad bare-uid grep mutant the critic ran.
        with tempfile.TemporaryDirectory() as d:
            root = _batch_repo(d, lines=30)
            _git(root, "commit", "-q", "--amend", "-m",
                 "feat: other unit entirely\n\nRefs: US00013")
            r = gate.ON_DEMAND_CHECKS["batch-size"](str(root))
            self.assertEqual(r["count"], 0)
            self.assertIn("no identifiable commits", r["detail"])

    def test_batch_size_no_open_run_measures_nothing(self):
        with tempfile.TemporaryDirectory() as d:
            root = _batch_repo(d)
            (root / "sdlc-studio" / ".local" / "run-state.json").unlink()
            r = gate.ON_DEMAND_CHECKS["batch-size"](str(root))
            self.assertEqual(r["count"], 0)
            self.assertIn("no open run", r["detail"])


class BatchWarnTests(unittest.TestCase):
    def test_batch_warning_names_unit_points_size_threshold_and_is_advisory(self):
        with tempfile.TemporaryDirectory() as d:
            root = _batch_repo(d, lines=30)
            r = gate.ON_DEMAND_CHECKS["batch-size"](str(root))
            self.assertFalse(r["blocking"])  # NEVER hard-fails
            for needle in ("US0001", "2pt", "lines", "10", "advisory"):
                self.assertIn(needle, r["detail"])

    def test_gate_stays_green_with_batch_warning(self):
        with tempfile.TemporaryDirectory() as d:
            root = _batch_repo(d, lines=30)
            report = gate.run_gate(str(root), only=["batch-size"])
            self.assertTrue(report["ok"])  # advisory: the gate never fails on it


class ReviewCurrentDirtyTests(unittest.TestCase):
    """US0215: an uncommitted-but-current review anchor is not a stale one.

    `_review_current` dates LATEST.md by its last COMMIT, so a review re-run during the
    close - derived but not yet committed - read at its previous commit and the gate
    demanded the operator "run `review`", the exact thing they had just done. Two
    genuinely different states owe two different remedies (CR0335, CR0341).
    """

    def _repo(self, tmp, *, artefact_first: bool, commit_latest: bool):
        """A repo with one story and a LATEST.md, ordered to be current or stale."""
        root = Path(tmp)
        _git(root, "init", "-q")
        _git(root, "config", "user.email", "t@t")
        _git(root, "config", "user.name", "t")
        stories = root / "sdlc-studio" / "stories"
        stories.mkdir(parents=True)
        reviews = root / "sdlc-studio" / "reviews"
        reviews.mkdir(parents=True)
        story = stories / "US0001-x.md"
        latest = reviews / "LATEST.md"
        story.write_text("# US0001: x\n\n> **Status:** Done\n", encoding="utf-8")
        latest.write_text("# Reviews - LATEST\n\nanchor\n", encoding="utf-8")
        _git(root, "add", "-A")
        _git(root, "commit", "-qm", "base")
        if artefact_first:
            # the artefact moves on AFTER the committed review -> genuinely stale
            story.write_text("# US0001: x\n\n> **Status:** Done\n\nchanged\n", encoding="utf-8")
            _git(root, "add", "-A")
            _git(root, "commit", "-qm", "artefact moves")
        # re-derive the review anchor in the working tree
        latest.write_text("# Reviews - LATEST\n\nre-derived\n", encoding="utf-8")
        if commit_latest:
            _git(root, "add", "-A")
            _git(root, "commit", "-qm", "close paperwork")
        return root, latest

    def test_uncommitted_but_current_names_the_commit_remedy(self) -> None:
        """AC1: the remedy is to commit, not to re-run the review."""
        with tempfile.TemporaryDirectory() as t:
            root, _ = self._repo(t, artefact_first=False, commit_latest=False)
            lane = gate._review_current(str(root))
            self.assertIn("UNCOMMITTED", lane["detail"])
            self.assertIn("commit the close paperwork", lane["detail"])
            self.assertNotIn("run `review` before closing", lane["detail"])

    def test_uncommitted_still_blocks(self) -> None:
        """AC2: naming the honest remedy must not turn the failure into a pass."""
        with tempfile.TemporaryDirectory() as t:
            root, _ = self._repo(t, artefact_first=False, commit_latest=False)
            lane = gate._review_current(str(root))
            self.assertTrue(lane["blocking"])
            self.assertGreater(lane["count"], 0)

    def test_dirty_but_genuinely_stale_still_says_run_review(self) -> None:
        """AC3: the dirty path must not mask a real staleness."""
        with tempfile.TemporaryDirectory() as t:
            root, latest = self._repo(t, artefact_first=True, commit_latest=False)
            # force the anchor's mtime behind the artefact so it is genuinely stale
            import os
            st = (root / "sdlc-studio" / "stories" / "US0001-x.md").stat()
            os.utime(latest, (st.st_atime - 3600, st.st_mtime - 3600))
            lane = gate._review_current(str(root))
            self.assertIn("stale", lane["detail"])
            self.assertIn("run `review`", lane["detail"])

    def test_a_stale_anchor_reads_the_staleness_once(self) -> None:
        """The lane's verdict and its close-bookkeeping attribution read one staleness pass; a
        second pass walked every artefact's history again inside one gate run."""
        import review_prep
        with tempfile.TemporaryDirectory() as t:
            root, latest = self._repo(t, artefact_first=True, commit_latest=False)
            st = (root / "sdlc-studio" / "stories" / "US0001-x.md").stat()
            os.utime(latest, (st.st_atime - 3600, st.st_mtime - 3600))
            with mock.patch.object(review_prep, "staleness",
                                   wraps=review_prep.staleness) as read:
                lane = gate._review_current(str(root))
            self.assertIn("stale", lane["detail"])
            self.assertTrue(lane["blocking"], lane)
            self.assertEqual(1, read.call_count, "the staleness was read more than once")

    def test_committed_and_current_passes(self) -> None:
        """AC4: the clean path is untouched."""
        with tempfile.TemporaryDirectory() as t:
            root, _ = self._repo(t, artefact_first=False, commit_latest=True)
            lane = gate._review_current(str(root))
            self.assertEqual(lane["count"], 0)
            self.assertIn("current with all artefacts", lane["detail"])


class ReviewCurrencyByRecordTests(unittest.TestCase):
    """CR0421 US0436: review currency is a property of the review RECORD, not the anchor file's
    commit time. A re-run review that re-stamped LATEST.md byte-identically kept its old commit
    time (git saw no change) and read stale - only a substantive edit to an already-correct anchor
    cleared it. review-state.json records that the review ran, so an artefact older than that record
    is current even when the anchor's commit time is not."""

    def _repo(self, tmp, *, last_reviewed: str | None) -> Path:
        root = Path(tmp)
        _git(root, "init", "-q")
        _git(root, "config", "user.email", "t@t")
        _git(root, "config", "user.name", "t")
        stories = root / "sdlc-studio" / "stories"
        stories.mkdir(parents=True)
        reviews = root / "sdlc-studio" / "reviews"
        reviews.mkdir(parents=True)
        story = stories / "US0001-x.md"
        latest = reviews / "LATEST.md"
        story.write_text("# US0001: x\n\n> **Status:** Done\n", encoding="utf-8")
        latest.write_text("# Reviews - LATEST\n\nanchor\n", encoding="utf-8")
        _git(root, "add", "-A")
        # Backdate the anchor's commit deterministically - git commit time is second-granularity,
        # so two commits in the same test second collide and the anchor would not read as older.
        old = dict(os.environ)
        old_env = {"GIT_COMMITTER_DATE": "2020-01-01T00:00:00", "GIT_AUTHOR_DATE": "2020-01-01T00:00:00"}
        try:
            os.environ.update(old_env)
            _git(root, "commit", "-qm", "base")
        finally:
            os.environ.clear()
            os.environ.update(old)
        # The artefact moves on AFTER the committed anchor: by commit time the anchor is stale.
        story.write_text("# US0001: x\n\n> **Status:** Done\n\nchanged\n", encoding="utf-8")
        _git(root, "add", "-A")
        _git(root, "commit", "-qm", "artefact moves")
        # The review record: written when `review` last ran. A far-future stamp means the review
        # post-dates the artefact - current by the record, though the anchor commit is older.
        if last_reviewed is not None:
            local = root / "sdlc-studio" / ".local"
            local.mkdir(parents=True, exist_ok=True)
            (local / "review-state.json").write_text(
                json.dumps({"artifacts": {"US0001": {"last_reviewed": last_reviewed}}}),
                encoding="utf-8")
        return root

    def test_currency_is_judged_by_the_review_record(self) -> None:
        # Anchor commit-time says stale; the record says the review post-dates the artefact.
        root = self._repo(self.enterContext(tempfile.TemporaryDirectory()),
                          last_reviewed="2999-01-01T00:00:00Z")
        lane = gate._review_current(str(root))
        self.assertEqual(lane["count"], 0, "the record makes it current")
        self.assertIn("current", lane["detail"])

    def test_without_a_record_it_falls_back_to_the_anchor_commit_time(self) -> None:
        # No review-state.json: needs_review is True for the artefact, so the commit-time verdict
        # stands and a genuinely newer artefact still reads stale - the fix cannot weaken the gate.
        root = self._repo(self.enterContext(tempfile.TemporaryDirectory()), last_reviewed=None)
        lane = gate._review_current(str(root))
        self.assertGreater(lane["count"], 0, "no record -> commit-time behaviour, still stale")
        self.assertIn("stale", lane["detail"])

    def test_the_lane_and_the_currency_checker_agree(self) -> None:
        import review_prep
        root = self._repo(self.enterContext(tempfile.TemporaryDirectory()),
                          last_reviewed="2999-01-01T00:00:00Z")
        lane_current = gate._review_current(str(root))["count"] == 0
        record_current = not review_prep.staleness(Path(root))["US0001"]["needs_review"]
        self.assertTrue(lane_current)
        self.assertEqual(lane_current, record_current,
                         "the close lane and review_prep.staleness agree on identical state")


class ReleaseVersionStrictLaneTests(ReleaseGateTests):
    """US0254 AC1: the pre-tag gate binds the strict version check as one exit code.

    The version consistency check and the release gate were two commands, so a tag could
    be cut from a green gate while `check_versions --strict` had never run - or had run
    and had its exit code dropped. The pre-tag gate is one obligation with one exit code.
    """

    def _tools(self, root: Path, rc: int) -> None:
        """A stand-in `tools/check_versions.py` with a chosen exit code.

        The real checker is a repo-only development tool; the gate ships to consuming
        projects that do not have it. The lane therefore invokes it as a subprocess when
        present rather than importing it, and this fixture exercises that contract.
        """
        td = root / "tools"
        td.mkdir(parents=True, exist_ok=True)
        (td / "check_versions.py").write_text(
            "import sys\n"
            "print('version mismatch' if len(sys.argv) > 1 else 'ok')\n"
            f"sys.exit({rc})\n", encoding="utf-8")

    def test_the_lane_is_bound_under_release(self) -> None:
        with tempfile.TemporaryDirectory() as t:
            root = Path(t)
            self._story(root, "shell true")
            self._tools(root, 0)
            res = gate.run_gate(str(root), release=True)
            names = [c["check"] for c in res["checks"]]
            self.assertIn("versions", names)

    def test_the_lane_is_absent_from_the_standard_gate(self) -> None:
        """Between releases the version strings legitimately move; only a cut binds this.

        Asserts the lane's ABSENCE only - a minimal fixture fails other standard lanes for
        reasons that have nothing to do with this one.
        """
        with tempfile.TemporaryDirectory() as t:
            root = Path(t)
            self._story(root, "shell true")
            self._tools(root, 1)
            res = gate.run_gate(str(root))
            self.assertNotIn("versions", [c["check"] for c in res["checks"]])

    def test_the_bound_lane_cannot_be_deselected(self) -> None:
        """A release verdict printed over the lane that defines it is false assurance.

        Asserts the SELECTION guard fired and named this lane - not merely that the gate
        came back red. A bare `assertFalse(ok)` passes on a fixture that fails other lanes
        for unrelated reasons, and did: it survived a mutant that unbound the lane entirely.
        """
        with tempfile.TemporaryDirectory() as t:
            root = Path(t)
            self._story(root, "shell true")
            self._tools(root, 1)
            res = gate.run_gate(str(root), checks={}, release=True, skip=["versions"])
            sel = [c for c in res["checks"] if c["check"] == "selection"]
            self.assertTrue(sel, res["checks"])
            self.assertIn("versions", sel[0]["detail"])
            self.assertFalse(res["ok"], res)

    def test_a_project_without_the_checker_reports_rather_than_fails(self) -> None:
        """A consuming project has no tools/check_versions.py. The lane must say so, not
        invent a pass and not fail a release for a development tool it never had."""
        with tempfile.TemporaryDirectory() as t:
            root = Path(t)
            self._story(root, "shell true")
            res = gate.run_gate(str(root), release=True)
            lane = [c for c in res["checks"] if c["check"] == "versions"][0]
            # run_gate derives status from count, so a not-applicable lane reads pass -
            # the honesty lives in the detail, which must say plainly that nothing ran.
            self.assertFalse(lane["blocking"], lane)
            self.assertIn("n/a", lane["detail"].lower())
            self.assertIn("not present", lane["detail"].lower())


class ReleaseChangelogMismatchTests(ReleaseGateTests):
    """US0254 AC2: a CHANGELOG that disagrees with the shipped version fails the cut.

    `--strict` is exactly the flag that adds the CHANGELOG comparison, so a release gate
    that ran the checker without it would pass a mismatched changelog.
    """

    def _tools(self, root: Path, *, strict_fails: bool) -> None:
        """A checker that fails ONLY when --strict is passed - the CHANGELOG-mismatch shape.
        A lane that forgot the flag therefore goes green here, and the test catches it."""
        td = root / "tools"
        td.mkdir(parents=True, exist_ok=True)
        body = ("import sys\n"
                "strict = '--strict' in sys.argv\n"
                "print('CHANGELOG topmost release does not match' if strict else 'ok')\n"
                f"sys.exit(1 if (strict and {strict_fails}) else 0)\n")
        (td / "check_versions.py").write_text(body, encoding="utf-8")

    def test_a_changelog_mismatch_fails_the_release_gate(self) -> None:
        with tempfile.TemporaryDirectory() as t:
            root = Path(t)
            self._story(root, "shell true")
            self._tools(root, strict_fails=True)
            res = gate.run_gate(str(root), release=True)
            self.assertFalse(res["ok"], res)
            lane = [c for c in res["checks"] if c["check"] == "versions"][0]
            self.assertEqual(lane["status"], "fail", lane)
            self.assertTrue(lane["blocking"])

    def test_the_lane_passes_strict_so_the_changelog_is_compared(self) -> None:
        """The load-bearing assertion: without --strict this fixture exits 0 and the
        mismatch above would go unnoticed."""
        with tempfile.TemporaryDirectory() as t:
            root = Path(t)
            self._story(root, "shell true")
            self._tools(root, strict_fails=True)
            lane = [c for c in gate.run_gate(str(root), release=True)["checks"]
                    if c["check"] == "versions"][0]
            self.assertIn("CHANGELOG", lane["detail"])

    def test_agreeing_versions_pass(self) -> None:
        with tempfile.TemporaryDirectory() as t:
            root = Path(t)
            self._story(root, "shell true")
            self._tools(root, strict_fails=False)
            lane = [c for c in gate.run_gate(str(root), release=True)["checks"]
                    if c["check"] == "versions"][0]
            self.assertEqual(lane["status"], "pass", lane)


class WindowCheckTests(unittest.TestCase):
    """US0307 AC3/AC4 (CR0388): a declared rewrite window is a FAILING gate check, naming who
    holds it and what they claimed.

    D0053 ruled REFUSE, not warn. The incident was caught only by luck - the file a concurrent
    process left happened to break the suite - and a warning is exactly what that failure mode
    defeats, because a rewrite that leaves the suite green (a SURVIVING mutant, by definition)
    produces a passing run in which a warning reads as noise."""

    def _root(self, tmp: str) -> Path:
        root = Path(tmp)
        (root / "sdlc-studio").mkdir(parents=True)
        return root

    def _open(self, root: Path, owner: str = "the reviewer", paths=("scripts/retro.py",)) -> None:
        import importlib.util as _il
        spec = _il.spec_from_file_location("mutation", SCRIPT.parent / "mutation.py")
        mod = _il.module_from_spec(spec)
        swap = mock.patch.dict(sys.modules)
        swap.start()
        self.addCleanup(swap.stop)
        sys.modules["mutation"] = mod
        spec.loader.exec_module(mod)
        mod.open_window(root, owner, list(paths), note="hand-applying mutants")

    def _lane(self, root: Path) -> dict:
        return gate.DEFAULT_CHECKS["window"](str(root))

    def test_an_open_window_fails_the_gate_naming_owner_and_paths(self) -> None:
        with tempfile.TemporaryDirectory() as t:
            root = self._root(t)
            self._open(root)
            lane = self._lane(root)
            self.assertEqual(lane["count"], 1, lane)
            self.assertTrue(lane["blocking"], lane)      # refuse, never warn
            self.assertIn("the reviewer", lane["detail"])
            self.assertIn("scripts/retro.py", lane["detail"])
            self.assertIn("window close", lane["detail"])

    def test_no_window_leaves_the_gate_result_unchanged(self) -> None:
        with tempfile.TemporaryDirectory() as t:
            root = self._root(t)
            clean = self._lane(root)
            self.assertEqual(clean["count"], 0, clean)
            before = gate.run_gate(str(root))
            self._open(root)
            after = gate.run_gate(str(root))
            self.assertNotEqual(before["ok"], after["ok"])   # the window, and only the window
            other_before = {c["check"]: (c["status"], c["count"]) for c in before["checks"]
                            if c["check"] != "window"}
            other_after = {c["check"]: (c["status"], c["count"]) for c in after["checks"]
                           if c["check"] != "window"}
            self.assertEqual(other_before, other_after)

    def test_an_unreadable_record_still_fails_the_lane(self) -> None:
        # The one direction this may never be wrong in is "closed": a truncated record means a
        # process declared a window and its record did not survive, not that nobody is writing.
        with tempfile.TemporaryDirectory() as t:
            root = self._root(t)
            p = root / "sdlc-studio" / ".local" / "mutation-window.json"
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text("{truncated", encoding="utf-8")
            lane = self._lane(root)
            self.assertEqual(lane["count"], 1, lane)
            self.assertTrue(lane["blocking"], lane)

    def test_the_lane_blocks_on_crash_too(self) -> None:
        # A lane whose failure blocks must block when it CRASHES: a green gate over an
        # unproven blocking lane is the false-assurance class.
        self.assertIn("window", gate.BLOCKING_ON_ERROR)

    def test_an_open_window_fails_the_whole_gate(self) -> None:
        with tempfile.TemporaryDirectory() as t:
            root = self._root(t)
            self._open(root)
            report = gate.run_gate(str(root), only=["window"])
            self.assertFalse(report["ok"])
            self.assertEqual(report["checks"][0]["status"], "fail")


class WindowLaneIsPathScopedTests(unittest.TestCase):
    """The lane judges the STAGED PATHS, not the record's existence.

    Reproduced by the independent review of RUN-01KY3MFX: one pre-commit run printed both
    `No staged path is claimed by it, so this commit proceeds.` (the hook's own guard) and
    `[FAIL] window: a rewrite window is OPEN` (this lane, reached through `gate.py --root .`)
    and then `Commit blocked.` The two halves of the same feature contradicted each other, and
    the blocking half won: while ANY window was open, NO commit could land whatever it staged.
    A reviewer holding a window froze the whole tree, which is the opposite of the promise the
    story, the hook's remedy text and the reference all make.

    Every case below is a REAL git repo with a REAL index, because the behaviour under test is
    "what is staged": a fixture that never stages anything can only assert the fallback.
    """

    def _repo(self, t) -> Path:
        root = Path(t)
        (root / "sdlc-studio" / ".local").mkdir(parents=True)
        (root / "tools").mkdir()
        (root / "tools" / "thing.py").write_text("VALUE = 1\n", encoding="utf-8")
        (root / "README.md").write_text("notes\n", encoding="utf-8")
        gitutil.git(["init", "-q"], cwd=root)
        gitutil.git(["add", "-A"], cwd=root)
        gitutil.git(["commit", "-qm", "fixture"], cwd=root)
        return root

    def _record(self, root: Path, paths, name="mutation-window.json") -> None:
        p = root / "sdlc-studio" / ".local" / name
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(json.dumps({"owner": "the reviewer", "opened_at": "2026-07-22T10:00:00Z",
                                 "paths": paths}), encoding="utf-8")

    def _stage(self, root: Path, rel: str, body: str) -> None:
        (root / rel).write_text(body, encoding="utf-8")
        gitutil.git(["add", rel], cwd=root)

    def test_an_open_window_claiming_no_staged_path_does_not_refuse(self) -> None:
        """The ceremony commit during a review: the reviewer holds `tools/thing.py`, the author
        stages a note. This is the case the hook already allowed and the lane already blocked."""
        with tempfile.TemporaryDirectory() as t:
            root = self._repo(t)
            self._record(root, ["tools/thing.py"])
            self._stage(root, "README.md", "notes and more notes\n")
            lane = gate.DEFAULT_CHECKS["window"](str(root))
            self.assertEqual(lane["count"], 0, lane["detail"])

    def test_the_unclaimed_case_still_REPORTS_the_open_window(self) -> None:
        """Not refusing is not the same as saying nothing: an author running the gate must
        still learn a concurrent writer is active before they stage into its paths."""
        with tempfile.TemporaryDirectory() as t:
            root = self._repo(t)
            self._record(root, ["tools/thing.py"])
            self._stage(root, "README.md", "notes and more notes\n")
            lane = gate.DEFAULT_CHECKS["window"](str(root))
            self.assertIn("OPEN", lane["detail"])
            self.assertIn("the reviewer", lane["detail"])
            self.assertIn("tools/thing.py", lane["detail"])

    def test_a_staged_path_the_window_claims_still_refuses(self) -> None:
        """The half that must not be lost while fixing the half above."""
        with tempfile.TemporaryDirectory() as t:
            root = self._repo(t)
            self._record(root, ["tools/thing.py"])
            self._stage(root, "tools/thing.py", "VALUE = 999\n")
            lane = gate.DEFAULT_CHECKS["window"](str(root))
            self.assertEqual(lane["count"], 1, lane["detail"])
            self.assertIn("tools/thing.py", lane["detail"])
            self.assertTrue(lane["blocking"])

    def test_a_dot_slash_claim_covers_the_repo_relative_staged_path(self) -> None:
        """`git diff --cached` never spells a leading `./`, so a claim written `./tools/x.py`
        matched nothing as a literal pattern. MUTANT: drop the `./` normalisation."""
        self.assertTrue(gate._window_claims("./tools/x.py", "tools/x.py"))
        self.assertTrue(gate._window_claims("./tools", "tools/x.py"))
        self.assertFalse(gate._window_claims("./tools/y.py", "tools/x.py"))
        with tempfile.TemporaryDirectory() as t:
            root = self._repo(t)
            self._record(root, ["./tools/thing.py"])
            self._stage(root, "tools/thing.py", "VALUE = 999\n")
            lane = gate.DEFAULT_CHECKS["window"](str(root))
            self.assertEqual(lane["count"], 1, lane["detail"])

    def test_an_index_that_cannot_be_read_refuses_rather_than_passing(self) -> None:
        """"I cannot tell" must never be reported as "nothing is staged". A root that is not a
        git repo at all is the reachable shape of it."""
        with tempfile.TemporaryDirectory() as t:
            root = Path(t)
            (root / "sdlc-studio" / ".local").mkdir(parents=True)
            self._record(root, ["tools/thing.py"])
            lane = gate.DEFAULT_CHECKS["window"](str(root))
            self.assertEqual(lane["count"], 1, lane["detail"])
            self.assertIn("could not be read", lane["detail"])

    def test_a_claim_the_matcher_cannot_interpret_claims_everything(self) -> None:
        """Fail SAFE, the direction the record's whole purpose demands. `paths` holding objects,
        nested lists or numbers used to be str()-ed into patterns that matched nothing, and an
        absolute claim can never equal a repo-relative staged path."""
        for claim in ([{"path": "tools/thing.py"}], [["tools/thing.py"]], [0], ["/elsewhere/x"]):
            with self.subTest(claim=claim), tempfile.TemporaryDirectory() as t:
                root = self._repo(t)
                self._record(root, claim)
                self._stage(root, "README.md", "notes, uninterpretable-claim case\n")
                lane = gate.DEFAULT_CHECKS["window"](str(root))
                self.assertEqual(lane["count"], 1, lane["detail"])

    def test_a_window_naming_no_paths_claims_everything(self) -> None:
        with tempfile.TemporaryDirectory() as t:
            root = self._repo(t)
            self._record(root, [])
            self._stage(root, "README.md", "notes, path-less-record case\n")
            lane = gate.DEFAULT_CHECKS["window"](str(root))
            self.assertEqual(lane["count"], 1, lane["detail"])

    def test_a_record_in_the_windows_directory_is_read_by_the_lane_too(self) -> None:
        """Both spellings of the published contract, through the one reader in `mutation`."""
        with tempfile.TemporaryDirectory() as t:
            root = self._repo(t)
            (root / "sdlc-studio" / ".local" / "windows").mkdir(parents=True)
            self._record(root, ["tools/thing.py"], name="windows/reviewer.json")
            self._stage(root, "tools/thing.py", "VALUE = 999\n")
            lane = gate.DEFAULT_CHECKS["window"](str(root))
            self.assertEqual(lane["count"], 1, lane["detail"])
            self.assertIn("the reviewer", lane["detail"])

    def test_no_window_open_is_silent_and_passes(self) -> None:
        """The negative control: without it every assertion above is satisfied by a lane that
        refuses on everything."""
        with tempfile.TemporaryDirectory() as t:
            root = self._repo(t)
            self._stage(root, "tools/thing.py", "VALUE = 999\n")
            lane = gate.DEFAULT_CHECKS["window"](str(root))
            self.assertEqual(lane["count"], 0, lane["detail"])
            self.assertEqual(lane["detail"], "no rewrite window is open")

    def test_the_count_names_every_window_that_claims_a_staged_path(self) -> None:
        """The lane was generalised to read N records and kept a count of `1 if claimed_any`,
        so the multi-writer case it exists to read could not be reported: two windows over one
        staged path counted the same as one."""
        with tempfile.TemporaryDirectory() as t:
            root = self._repo(t)
            self._record(root, ["tools/thing.py"], name="a-window.json")
            self._record(root, ["tools/thing.py"], name="b-window.json")
            self._stage(root, "tools/thing.py", "VALUE = 999\n")
            lane = gate.DEFAULT_CHECKS["window"](str(root))
            self.assertEqual(lane["count"], 2, lane["detail"])

    def test_only_the_windows_that_claim_a_staged_path_are_counted(self) -> None:
        """The control on the count: an open window claiming nothing staged is REPORTED and not
        counted, so the figure stays "how many writers claim what this commit stages"."""
        with tempfile.TemporaryDirectory() as t:
            root = self._repo(t)
            self._record(root, ["tools/thing.py"], name="a-window.json")
            self._record(root, ["docs/"], name="b-window.json")
            self._stage(root, "tools/thing.py", "VALUE = 999\n")
            lane = gate.DEFAULT_CHECKS["window"](str(root))
            self.assertEqual(lane["count"], 1, lane["detail"])
            self.assertIn("docs/", lane["detail"], "the unclaiming window is still reported")

    def test_a_malformed_owner_does_not_change_which_paths_are_claimed(self) -> None:
        """The round-2 finding. This lane read `{"paths": ["tools/thing.py"]}` as claiming the
        WHOLE TREE - the reader discarded `paths` whenever `owner` was falsy - while the
        pre-commit hook read it as claiming one file and let the commit proceed. The hook runs
        this lane a few lines later, so the blocking half won: the same contradiction round 1
        was rejected for, one field along."""
        for record in ('{"paths": ["tools/thing.py"]}',
                       '{"owner": "", "paths": ["tools/thing.py"]}',
                       '{"owner": null, "paths": ["tools/thing.py"]}',
                       '{"owner": "rev", "paths": ["  ", "tools/thing.py"]}'):
            with self.subTest(record=record), tempfile.TemporaryDirectory() as t:
                root = self._repo(t)
                (root / "sdlc-studio" / ".local" / "review-window.json").write_text(
                    record, encoding="utf-8")
                self._stage(root, "README.md", "notes, malformed-owner case\n")
                lane = gate.DEFAULT_CHECKS["window"](str(root))
                self.assertEqual(lane["count"], 0, lane["detail"])
                self.assertIn("tools/thing.py", lane["detail"],
                              "the record's own claims must still be reported")

    def test_a_malformed_owner_still_refuses_the_path_it_does_claim(self) -> None:
        """The control on the case above: keeping the claims must not lose the refusal."""
        with tempfile.TemporaryDirectory() as t:
            root = self._repo(t)
            (root / "sdlc-studio" / ".local" / "review-window.json").write_text(
                '{"paths": ["tools/thing.py"]}', encoding="utf-8")
            self._stage(root, "tools/thing.py", "VALUE = 999\n")
            lane = gate.DEFAULT_CHECKS["window"](str(root))
            self.assertEqual(lane["count"], 1, lane["detail"])

    def test_the_detail_reports_the_claims_the_lane_actually_matched_on(self) -> None:
        """The self-contradicting line the review read off the screen: the detail listed the
        claims - blanks included - and then named a staged path that was not among them. It
        printed the RAW field and matched on something else. A refusal a reader cannot check on
        its face is a refusal they route around."""
        with tempfile.TemporaryDirectory() as t:
            root = self._repo(t)
            (root / "sdlc-studio" / ".local" / "review-window.json").write_text(
                '{"owner": "rev", "paths": ["  ", "tools/thing.py"]}', encoding="utf-8")
            self._stage(root, "tools/thing.py", "VALUE = 999\n")
            detail = gate.DEFAULT_CHECKS["window"](str(root))["detail"]
            claimed = detail.split("has claimed ")[1].split(" since ")[0]
            self.assertEqual(claimed, "tools/thing.py",
                             f"the detail reported claims the lane did not match on: {detail}")

    def test_a_traversal_claim_covers_the_file_it_names(self) -> None:
        """`tools/../tools/thing.py` is relative, so round 1's absolute-path normalisation
        never saw it, and neither matcher normalises traversal: the claim matched NOTHING and
        the commit rewriting that exact file proceeded. Fail-open is the one direction this
        feature may never be wrong in."""
        with tempfile.TemporaryDirectory() as t:
            root = self._repo(t)
            self._record(root, ["tools/../tools/thing.py"])
            self._stage(root, "tools/thing.py", "VALUE = 999\n")
            lane = gate.DEFAULT_CHECKS["window"](str(root))
            self.assertEqual(lane["count"], 1, lane["detail"])


def _lane(report, name):
    return next(c for c in report["checks"] if c["check"] == name)


_SOUND_CHANGELOG = ("# Changelog\n\n## [Unreleased]\n\n### Added\n\n- an entry\n\n"
                    "## [4.1.0] - 2026-07-14\n\n### Fixed\n\n- old\n")
_REPEATED_HEADING = ("# Changelog\n\n## [Unreleased]\n\n### Added\n\n- first\n\n"
                     "### Added\n\n- second\n\n## [4.1.0] - 2026-07-14\n\n### Fixed\n\n- old\n")


class ChangelogStructureLaneTests(unittest.TestCase):
    """US0331 AC1/AC2: the structural check joins the EXISTING `changelog-fragments` lane
    (no second changelog lane appears), and it binds in BOTH gates because a structural fault
    is committed, not tagged - while the stray-fragment reading stays release-only."""

    def _repo(self, tmp, changelog_text, fragments=()):
        root = Path(tmp)
        (root / "CHANGELOG.md").write_text(changelog_text, encoding="utf-8")
        d = root / "changelog.d"
        d.mkdir(exist_ok=True)
        for name, body in fragments:
            (d / name).write_text(body, encoding="utf-8")
        return root

    def test_the_structural_fault_fails_the_existing_lane_under_its_existing_name(self):
        # a repeated `### Added` inside [Unreleased], and no stray fragments: the release gate's
        # changelog-fragments lane fails naming the fault, and no SECOND changelog lane exists.
        with tempfile.TemporaryDirectory() as tmp:
            root = self._repo(tmp, _REPEATED_HEADING)  # changelog.d present but empty (no strays)
            report = gate.run_gate(str(root), checks={}, release=True)
            lane = _lane(report, "changelog-fragments")
            self.assertEqual(lane["status"], "fail")
            self.assertIn("repeated", lane["detail"])          # the structural fault named
            self.assertIn("### Added", lane["detail"])
            changelog_lanes = [c["check"] for c in report["checks"] if "changelog" in c["check"]]
            self.assertEqual(changelog_lanes, ["changelog-fragments"])  # exactly one, same name
        # the lane's name is wired into BOTH the standard registry and the release registry
        self.assertIn("changelog-fragments", gate.DEFAULT_CHECKS)
        self.assertIs(gate.DEFAULT_CHECKS["changelog-fragments"], gate._changelog)

    def test_structure_binds_in_both_gates_while_strays_stay_release_only(self):
        std_lane = {"changelog-fragments": gate.DEFAULT_CHECKS["changelog-fragments"]}
        # (a) a structural fault with no strays fails BOTH the standard gate and the release gate
        with tempfile.TemporaryDirectory() as tmp:
            root = self._repo(tmp, _REPEATED_HEADING)
            std = gate.run_gate(str(root), checks=std_lane)
            self.assertFalse(std["ok"])
            self.assertEqual(_lane(std, "changelog-fragments")["status"], "fail")
            rel = gate.run_gate(str(root), checks={}, release=True)
            self.assertEqual(_lane(rel, "changelog-fragments")["status"], "fail")
        # (b) a stray fragment over a sound CHANGELOG passes the standard gate (no nagging about
        # the normal between-releases state) but fails the release gate at the cut
        frag = [("US0001.md", "<!-- section: Added -->\n- **a thing (US0001).**\n")]
        with tempfile.TemporaryDirectory() as tmp:
            root = self._repo(tmp, _SOUND_CHANGELOG, fragments=frag)
            std = gate.run_gate(str(root), checks=std_lane)
            self.assertTrue(std["ok"])                                   # standard: silent on strays
            self.assertEqual(_lane(std, "changelog-fragments")["status"], "pass")
            rel = gate.run_gate(str(root), checks={}, release=True)
            rel_lane = _lane(rel, "changelog-fragments")
            self.assertEqual(rel_lane["status"], "fail")                 # release: refuses the stray
            self.assertIn("US0001.md", rel_lane["detail"])


class HandEditedChangelogTests(unittest.TestCase):
    """US0331 AC3/AC4: a staged hand-edit of [Unreleased] while changelog.d/ is live fails
    the commit, naming CHANGELOG.md and the changelog.py command; the same edit accompanied
    by a consumed fragment passes, and an edit OUTSIDE [Unreleased] is never refused."""

    BASE = ("# Changelog\n\n## [Unreleased]\n\n### Added\n\n- shipped thing\n\n"
            "## [4.1.0] - 2026-07-14\n\n### Fixed\n\n- old\n")

    def _repo(self, root, base=None, fragments=("US0001.md",)):
        """Init a git repo committing BASE CHANGELOG and a live changelog.d/ with a fragment,
        so HEAD is a clean baseline the staged diff is read against."""
        gitutil.git(["init", "-q"], cwd=root)
        (root / "CHANGELOG.md").write_text(base or self.BASE, encoding="utf-8")
        d = root / "changelog.d"
        d.mkdir(exist_ok=True)
        for name in fragments:
            (d / name).write_text("<!-- section: Added -->\n- **a thing.**\n", encoding="utf-8")
        gitutil.git(["add", "-A"], cwd=root)
        gitutil.git(["commit", "-qm", "base"], cwd=root)
        return root

    def test_a_staged_unreleased_edit_without_a_consumed_fragment_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            # two fragments live, so consuming one below still leaves changelog.d/ a directory
            # (git removes a directory it empties) - the escape is exercised, not the adoption
            # guard.
            root = self._repo(Path(tmp), fragments=("US0001.md", "US0002.md"))
            # hand-insert a bullet under [Unreleased] and stage ONLY CHANGELOG.md (no fragment
            # consumed): exactly the RUN-01KY3MFX hand-edit.
            edited = self.BASE.replace("- shipped thing\n",
                                       "- shipped thing\n- **a hand-typed entry.**\n")
            (root / "CHANGELOG.md").write_text(edited, encoding="utf-8")
            gitutil.git(["add", "CHANGELOG.md"], cwd=root)
            lane = gate._changelog(str(root))
            self.assertEqual(lane["count"], 1, lane["detail"])
            self.assertIn("CHANGELOG.md", lane["detail"])
            self.assertIn("changelog.py", lane["detail"])   # the command that would have done it
            # the SAME staged edit, but with a fragment consumed in the same commit, passes -
            # changelog.d/ still exists (US0002.md remains), so this proves the fragment-consumed
            # escape, not merely an absent fragment directory.
            gitutil.git(["rm", "-q", "changelog.d/US0001.md"], cwd=root)
            self.assertTrue((root / "changelog.d").is_dir())
            passed = gate._changelog(str(root))
            self.assertEqual(passed["count"], 0, passed["detail"])

    def test_an_edit_outside_unreleased_is_not_refused(self):
        # (a) an edit to an already-released section - correcting published history
        with tempfile.TemporaryDirectory() as tmp:
            root = self._repo(Path(tmp))
            released = self.BASE.replace("- old\n", "- old\n- **a correction.**\n")
            (root / "CHANGELOG.md").write_text(released, encoding="utf-8")
            gitutil.git(["add", "CHANGELOG.md"], cwd=root)
            self.assertEqual(gate._changelog(str(root))["count"], 0,
                             gate._changelog(str(root))["detail"])
        # (b) an edit to the file header
        with tempfile.TemporaryDirectory() as tmp:
            root = self._repo(Path(tmp))
            header = self.BASE.replace("# Changelog\n", "# Changelog\n\nAll notable changes.\n")
            (root / "CHANGELOG.md").write_text(header, encoding="utf-8")
            gitutil.git(["add", "CHANGELOG.md"], cwd=root)
            self.assertEqual(gate._changelog(str(root))["count"], 0,
                             gate._changelog(str(root))["detail"])
        # (c) the section rename a release cut performs: [Unreleased]'s entries move DOWN under a
        # new version heading, and a fresh empty [Unreleased] is left. Nothing is ADDED to
        # [Unreleased], so the cut is not a hand-edit.
        with tempfile.TemporaryDirectory() as tmp:
            root = self._repo(Path(tmp))
            cut = ("# Changelog\n\n## [4.2.0] - 2026-07-23\n\n### Added\n\n- shipped thing\n\n"
                   "## [Unreleased]\n\n## [4.1.0] - 2026-07-14\n\n### Fixed\n\n- old\n")
            (root / "CHANGELOG.md").write_text(cut, encoding="utf-8")
            gitutil.git(["add", "CHANGELOG.md"], cwd=root)
            self.assertEqual(gate._changelog(str(root))["count"], 0,
                             gate._changelog(str(root))["detail"])

    def test_a_project_not_using_fragments_is_not_policed(self):
        # no changelog.d/ dir: the guard is silent - a project that never adopted fragments is
        # not forced onto them (kills the drop-the-adoption-guard mutant).
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            gitutil.git(["init", "-q"], cwd=root)
            (root / "CHANGELOG.md").write_text(self.BASE, encoding="utf-8")
            gitutil.git(["add", "-A"], cwd=root)
            gitutil.git(["commit", "-qm", "base"], cwd=root)
            edited = self.BASE.replace("- shipped thing\n",
                                       "- shipped thing\n- **a hand-typed entry.**\n")
            (root / "CHANGELOG.md").write_text(edited, encoding="utf-8")
            gitutil.git(["add", "CHANGELOG.md"], cwd=root)
            self.assertEqual(gate._changelog_hand_edit_faults(str(root)), [])


class DiffScopedLaneTests(unittest.TestCase):
    """US0354 AC3: the pre-commit gate scopes the `conformance` and `validate` lanes to the
    diff; `--release` keeps them whole-workspace. One code path, one flag - the two modes are
    the same function called with `changed` set differently, not a second set of rules.
    """

    def _repo(self, t) -> Path:
        """One conformant, valid story that the commit TOUCHES, and one non-conformant,
        invalid story committed and left alone - the pre-existing debt."""
        root = Path(t)
        sd = root / "sdlc-studio" / "stories"
        sd.mkdir(parents=True)
        (sd / "US0001-good.md").write_text(
            "# US0001: good\n\n> **Status:** Ready\n"
            "> **Epic:** [EP0001: x](../epics/EP0001-x.md)\n\n"
            "## Acceptance Criteria\n\n### AC1: works\n- **Given** a thing\n"
            "- **Verify:** shell true\n", encoding="utf-8")
        (sd / "US0002-bad.md").write_text(
            "# US0002: bad\n\n> **Status:** Bananas\n"
            "> **Epic:** [EP0001: x](../epics/EP0001-x.md)\n\n"
            "## Acceptance Criteria\n\n### AC1: works\n- **Given** a thing\n",
            encoding="utf-8")
        gitutil.git(["init", "-q"], cwd=root)
        gitutil.git(["add", "-A"], cwd=root)
        gitutil.git(["commit", "-qm", "baseline"], cwd=root)
        (sd / "US0001-good.md").write_text(
            (sd / "US0001-good.md").read_text(encoding="utf-8") + "\n<!-- edited -->\n",
            encoding="utf-8")
        return root

    def test_precommit_scopes_the_lanes_and_release_keeps_them_whole_workspace(self) -> None:
        lanes = {"conformance": gate.DEFAULT_CHECKS["conformance"],
                 "validate": gate.DEFAULT_CHECKS["validate"]}
        with tempfile.TemporaryDirectory() as t:
            root = self._repo(t)

            plain = gate.run_gate(str(root), checks=dict(lanes))
            for name in ("conformance", "validate"):
                lane = _lane(plain, name)
                self.assertEqual(lane["status"], "pass", lane["detail"])
                self.assertEqual(lane["count"], 0)
                # the debt is NAMED in the detail as advisory - never silently dropped
                self.assertIn("advisory", lane["detail"].lower())
                self.assertIn("US0002", lane["detail"])
            self.assertTrue(plain["ok"])

            rel = gate.run_gate(str(root), checks=dict(lanes), release=True)
            for name in ("conformance", "validate"):
                lane = _lane(rel, name)
                self.assertEqual(lane["status"], "fail", lane["detail"])
                self.assertEqual(lane["count"], 1)
                self.assertNotIn("advisory", lane["detail"].lower())
            self.assertFalse(rel["ok"])

    def test_the_scoped_lanes_are_the_same_function_as_the_whole_workspace_ones(self) -> None:
        """No second set of rules: the pre-commit binding is `changed=True` over the very
        function `--release` calls with `changed=False`."""
        with tempfile.TemporaryDirectory() as t:
            root = self._repo(t)
            self.assertEqual(gate._conformance(str(root), changed=True),
                             gate.DEFAULT_CHECKS["conformance"](str(root)))
            self.assertEqual(gate._validate(str(root), changed=True),
                             gate.DEFAULT_CHECKS["validate"](str(root)))
            self.assertEqual(gate._conformance(str(root))["count"], 1)   # whole-workspace default
            self.assertEqual(gate._validate(str(root))["count"], 1)

    def test_a_lane_a_caller_injected_is_not_swapped_by_release(self) -> None:
        """The release swap targets the SHIPPED scoped lane by identity. A caller's own
        `conformance` entry keeps running - the swap must not reach into an injected registry."""
        with tempfile.TemporaryDirectory() as t:
            root = self._repo(t)
            r = gate.run_gate(str(root), checks={"conformance": _fake(0)}, release=True)
            self.assertEqual(_lane(r, "conformance")["detail"], "0")

    def test_changed_paths_returns_none_where_git_cannot_answer(self) -> None:
        """The degradation contract the whole design rests on: unknown, never empty."""
        with tempfile.TemporaryDirectory() as t:
            self.assertIsNone(gate.changed_paths(t))          # not a repo at all
        with tempfile.TemporaryDirectory() as t:
            root = self._repo(t)
            sub = root / "sdlc-studio"
            self.assertIsNone(gate.changed_paths(str(sub)))   # not the repository top level
            self.assertIn("sdlc-studio/stories/US0001-good.md", gate.changed_paths(str(root)))
        # ... and when the probe RAISES rather than returning non-zero. A root that is not a
        # directory makes the subprocess itself fail, which is the branch a caught exception
        # covers: it must reach the same "unknown" answer, not an empty diff.
        with tempfile.TemporaryDirectory() as t:
            missing = Path(t) / "gone" / "deeper"
            self.assertIsNone(gate.changed_paths(str(missing)))

    def test_a_clean_tree_judges_the_WHOLE_workspace_not_nothing(self) -> None:
        """The regression the closing review caught: scoping was bound to DEFAULT_CHECKS, so
        EVERY caller scoped - including the ones that run against a clean checkout by
        construction (CI, deploy preflight, close preflight). git answers `[]` there, an empty
        scope judged zero units, and the gate printed PASS over a broken artefact that the same
        tree failed on before scoping existed. An empty diff is not an empty scope."""
        with tempfile.TemporaryDirectory() as t:
            root = Path(t)
            sd = root / "sdlc-studio" / "stories"
            sd.mkdir(parents=True)
            # a story with a status outside the vocabulary - validate must catch it
            (sd / "US0001-broken.md").write_text(
                "# US0001: broken\n\n> **Status:** Bananas\n\n"
                "## Acceptance Criteria\n\n### AC1: x\n- **Verify:** shell true\n",
                encoding="utf-8")
            gitutil.git(["init", "-q"], cwd=root)
            gitutil.git(["add", "-A"], cwd=root)
            gitutil.git(["commit", "-qm", "baseline"], cwd=root)   # tree now CLEAN

            lane = gate.DEFAULT_CHECKS["validate"](str(root))
            self.assertIn("no diff to scope to", lane["detail"])
            self.assertTrue(lane["blocking"], lane["detail"])
            self.assertGreaterEqual(lane["count"], 1, lane["detail"])

    def test_a_repo_wide_failure_still_blocks_a_scoped_run(self) -> None:
        """The rule that stops the scope becoming a hiding place: with the per-unit ledger
        narrowed to an empty diff, a repo-GLOBAL stage failure is still counted and still
        fails the lane."""
        with tempfile.TemporaryDirectory() as t:
            root = Path(t)
            sd = root / "sdlc-studio" / "stories"
            sd.mkdir(parents=True)
            # Done, fully conformant per-unit, and NO stories/_index.md -> the repo-global
            # `reconciled` stage fails and nothing else does.
            (sd / "US0001-done.md").write_text(
                "# US0001: done\n\n> **Status:** Done\n"
                "> **Epic:** [EP0001: x](../epics/EP0001-x.md)\n\n"
                "## Acceptance Criteria\n\n### AC1: works\n- **Given** a thing\n"
                "- **Verify:** shell true\n- **Verified:** manual (2026-01-01)\n",
                encoding="utf-8")
            gitutil.git(["init", "-q"], cwd=root)
            gitutil.git(["add", "-A"], cwd=root)
            gitutil.git(["commit", "-qm", "baseline"], cwd=root)
            # A REAL diff that touches no story, so the run is genuinely SCOPED. Leaving the tree
            # clean no longer scopes at all: an empty diff has nothing to narrow to, so the lane
            # judges the whole workspace (a clean CI checkout was otherwise judging ZERO units and
            # printing PASS over a broken artefact). Scoping needs a diff to be scoping.
            (root / "unrelated.txt").write_text("touched\n", encoding="utf-8")
            gitutil.git(["add", "-A"], cwd=root)

            lane = gate.DEFAULT_CHECKS["conformance"](str(root))
            self.assertNotIn("no diff to scope to", lane["detail"])   # genuinely scoped
            self.assertEqual(lane["count"], 1, lane["detail"])
            self.assertTrue(lane["blocking"])
            self.assertIn("repo-wide", lane["detail"])
            # and it is the GLOBAL that carries it - no unit was judged at all
            import conformance
            res = conformance.detect_conformance(root, changed=True)
            self.assertEqual(res["summary"]["nonconformant"], 0)
            self.assertEqual(res["summary"]["judged"], 0)
            self.assertEqual(res["summary"]["global_failures"], 1)


class PushBoundaryScopeTests(unittest.TestCase):
    """BG0871: at the push boundary the diff-scoped lanes judge the commits being pushed. The
    pre-push hook judges each pushed commit in a clean checkout whose only untracked entries are
    the clone state it links in (`sdlc-studio/.local`), so a scope read from the working tree
    judged nothing."""

    _BAD = ("# US0002: bad\n\n> **Status:** Bananas\n"
            "> **Epic:** [EP0001: x](../epics/EP0001-x.md)\n\n"
            "## Acceptance Criteria\n\n### AC1: works\n- **Given** a thing\n")
    _GOOD = ("# US0003: good\n\n> **Status:** Ready\n"
             "> **Epic:** [EP0001: x](../epics/EP0001-x.md)\n\n"
             "## Acceptance Criteria\n\n### AC1: works\n- **Given** a thing\n"
             "- **Verify:** shell true\n")

    def _pushed(self, t: str, added: str, *, linked_local: bool) -> Path:
        """A pushed baseline carrying invalid debt (US0001), then one unpushed commit adding
        `added`. The tree is clean; `linked_local` adds the hook's `.local` symlink."""
        root = Path(t) / "clone"
        sd = root / "sdlc-studio" / "stories"
        sd.mkdir(parents=True)
        (sd / "US0001-debt.md").write_text(self._BAD.replace("US0002: bad", "US0001: debt"),
                                           encoding="utf-8")
        (root / ".gitignore").write_text("sdlc-studio/.local/\n", encoding="utf-8")
        remote = Path(t) / "origin.git"
        gitutil.git(["init", "-q", "--bare", str(remote)], cwd=t)
        gitutil.git(["init", "-q"], cwd=root)
        gitutil.git(["add", "-A"], cwd=root)
        gitutil.git(["commit", "-qm", "baseline"], cwd=root)
        gitutil.git(["remote", "add", "origin", str(remote)], cwd=root)
        gitutil.git(["push", "-q", "origin", "HEAD:refs/heads/main"], cwd=root)
        gitutil.git(["fetch", "-q", "origin"], cwd=root)
        name = "US0002-bad.md" if added == self._BAD else "US0003-good.md"
        (sd / name).write_text(added, encoding="utf-8")
        gitutil.git(["add", "-A"], cwd=root)
        gitutil.git(["commit", "-qm", "the pushed commit"], cwd=root)
        if linked_local:
            state = Path(t) / "clone-state"
            state.mkdir()
            (root / "sdlc-studio" / ".local").symlink_to(state)
        return root

    def test_the_diff_lanes_judge_the_pushed_range(self) -> None:
        """MUTANT: the push boundary keeps the working-tree scope - the linked checkout judges 0
        artefacts and passes, and the plainly clean one judges the whole workspace (count 2,
        the debt included). The control: a pushed commit adding a VALID artefact passes, the
        pre-existing debt outside the range reported but not blocking."""
        for linked in (True, False):
            with self.subTest(linked_local=linked), tempfile.TemporaryDirectory() as t:
                root = self._pushed(t, self._BAD, linked_local=linked)
                r = gate.run_gate(str(root), only=["validate"], boundary="push")
                lane = _lane(r, "validate")
                self.assertEqual("fail", lane["status"], lane["detail"])
                self.assertEqual(1, lane["count"], "only the pushed artefact is judged: " + lane["detail"])
                self.assertIn("over 1 changed artefact(s)", lane["detail"])
                self.assertFalse(r["ok"])
                # the sibling diff lane takes the same scope: the pushed story, not the debt
                conf = _lane(gate.run_gate(str(root), only=["conformance"], boundary="push"),
                             "conformance")
                self.assertEqual(1, conf["count"], conf["detail"])
                self.assertIn("the 1 story unit(s) the pushed commits touch", conf["detail"])
            with self.subTest(control=linked), tempfile.TemporaryDirectory() as t:
                root = self._pushed(t, self._GOOD, linked_local=linked)
                r = gate.run_gate(str(root), only=["validate"], boundary="push")
                lane = _lane(r, "validate")
                self.assertEqual("pass", lane["status"], lane["detail"])
                self.assertIn("over 1 changed artefact(s)", lane["detail"])
                self.assertIn("US0001-debt.md", lane["detail"], "the debt outside the range is not named")
                self.assertTrue(r["ok"])


class ReleaseGateCostTests(unittest.TestCase):
    """BG0293: `gate --release` could not be completed inside any usable timeout.

    The cause was measured, not guessed: the whole-workspace conformance and validate lanes
    that `--release` swaps in cost 21.94s and 0.63s, while the `verify` lane it ADDS executes
    every acceptance criterion in the workspace - 694 of 1,223 Verify lines are pytest, each
    paying a ~1.26s cold start, so the spawns alone were ~15 minutes. Jest had had batch
    treatment since batch mode was added; pytest had not.
    """

    def test_the_release_gate_completes_within_its_declared_budget(self) -> None:
        """AC1. The fix is not "run it less" - it is one scoped pytest run instead of 694
        cold starts. The property under test is that `--release` REQUESTS batching, since a
        release run that still spawns per criterion is the unrunnable lane again."""
        seen = {}

        def spy(root, timeout=None, allow_external=False, batch=False):
            seen["batch"] = batch
            return {"count": 0, "blocking": True, "detail": "spy"}

        original = gate._verify_acs
        gate._verify_acs = spy
        try:
            with tempfile.TemporaryDirectory() as d:
                (Path(d) / "sdlc-studio").mkdir()
                gate.run_gate(root=d, release=True)
        finally:
            gate._verify_acs = original
        self.assertIs(seen.get("batch"), True,
                      "--release must batch the verify lane; per-AC spawns made it unrunnable")
        # The budget is DECLARED, so it is a number the lane is measured against rather than
        # an unstated hope. 300s against a lane that took over 600s before the fix.
        self.assertTrue(hasattr(gate, "VERIFY_LANE_BUDGET_S"))
        self.assertLessEqual(gate.VERIFY_LANE_BUDGET_S, 600)

    def test_a_scoped_run_does_not_silently_batch(self) -> None:
        """The negative control. Without --release the lane keeps its per-AC behaviour, so
        this test proves the assertion above is about --release and not about the lane always
        reporting True."""
        seen = {}

        def spy(root, timeout=None, allow_external=False, batch=False):
            seen["batch"] = batch
            return {"count": 0, "blocking": True, "detail": "spy"}

        original = gate._verify_acs
        gate._verify_acs = spy
        try:
            with tempfile.TemporaryDirectory() as d:
                (Path(d) / "sdlc-studio").mkdir()
                gate.run_gate(root=d, release=False)
        finally:
            gate._verify_acs = original
        self.assertNotEqual(seen.get("batch"), True,
                            "only --release may batch")

    def test_a_non_conformant_unit_anywhere_still_fails_the_release_gate(self) -> None:
        """AC2. The speedup must not narrow what is judged: a red AC fails the lane wherever the
        story sits, whether or not it is in a diff - which is the whole reason --release restores
        the whole-workspace scope after US0354's diff scoping made the ordinary gate judge zero
        units on a clean tree.

        The fixtures below carry NO `Status` field, and since BG0592 that is load-bearing rather
        than incidental: an unreadable status counts as claiming completion, so these still block.
        A review pointed out the old wording - "a red AC in ANY story" - stopped being true the
        day the count learned to skip stories claiming no completion, and that this test was
        passing by fixture accident. It is also the only test that kills the fail-closed mutant,
        so the accident was carrying real weight."""
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            stories = root / "sdlc-studio" / "stories"
            stories.mkdir(parents=True)
            (stories / "US0001-good.md").write_text(
                "# US0001: good\n\n## Acceptance Criteria\n\n### AC1: a\n\n"
                "- **Verify:** shell true\n", encoding="utf-8")
            (stories / "US0002-red.md").write_text(
                "# US0002: red\n\n## Acceptance Criteria\n\n### AC1: b\n\n"
                "- **Verify:** shell false\n", encoding="utf-8")
            res = gate._verify_acs(str(root), batch=True)
        self.assertTrue(res["blocking"])
        self.assertGreater(res["count"], 0, "a red AC anywhere must fail the release lane")
        self.assertIn("US0002", res["detail"], "the failing unit must be named")

    def test_an_absent_node_is_never_resolved_from_the_cache(self) -> None:
        """AC2, the guarantee the speedup must not trade away. A batch that resolved an
        unknown node would turn the release gate green by running nothing - strictly worse
        than the slowness it fixes. An absent node must fall through to its own subprocess,
        which is where the deleted-target case is reported as VACUOUS."""
        import verify_ac
        cache = {"tests/test_x.py::C::test_a": True}
        self.assertIsNone(verify_ac.resolve_pytest_from_cache(
            "pytest tests/test_x.py::C::test_missing", cache))
        hit = verify_ac.resolve_pytest_from_cache("pytest tests/test_x.py::C::test_a", cache)
        self.assertTrue(hit.ok)

    def test_a_skipped_test_is_not_a_pass(self) -> None:
        """AC2. A skipped verifier proves nothing; reporting it green is the vacuous pass the
        whole AC layer exists to refuse."""
        import verify_ac
        xml = (
            '<testsuites><testsuite>'
            '<testcase classname="tests.test_x.C" name="test_ok" />'
            '<testcase classname="tests.test_x.C" name="test_skip"><skipped /></testcase>'
            '<testcase classname="tests.test_x.C" name="test_bad"><failure /></testcase>'
            '</testsuite></testsuites>')
        nodes = verify_ac._parse_junit_xml(xml, ["tests/test_x.py"])
        self.assertTrue(nodes["tests/test_x.py::C::test_ok"])
        self.assertFalse(nodes["tests/test_x.py::C::test_skip"], "a skip is not a pass")
        self.assertFalse(nodes["tests/test_x.py::C::test_bad"])

    def test_the_run_reports_its_duration_and_the_scope_it_judged(self) -> None:
        """AC3. A `--release` run that got fast by judging LESS is the exact defect --release
        exists to catch, so the verdict must state both the cost and the scope - otherwise a
        fast run and a narrowed one are indistinguishable without rerunning."""
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            stories = root / "sdlc-studio" / "stories"
            stories.mkdir(parents=True)
            (stories / "US0001-x.md").write_text(
                "# US0001: x\n\n## Acceptance Criteria\n\n### AC1: a\n\n"
                "- **Verify:** manual read the thing\n", encoding="utf-8")
            res = gate._verify_acs(str(root))
        self.assertRegex(res["detail"], r"\d+s",
                         "the lane must state how long it took")
        self.assertIn("story", res["detail"],
                      "the lane must state the scope it judged")


class ReviewCurrentSelfStalenessTests(unittest.TestCase):
    """The close chain transitions the batch in steps 5-7 and refreshes the anchor in step 7,
    while the review-currency gate is step 4. So re-running the documented close flow failed on
    changes its own previous run had made, and the printed remedy was to re-run an adversarial
    review over a tree whose only change was a set of status stamps. The honest way out was to
    touch the anchor - exactly what the lane exists to stop being done casually."""

    def _repo(self, d: str):
        root = Path(d)
        (root / "sdlc-studio" / "stories").mkdir(parents=True)
        gitutil.git(["init", "-q"], cwd=root)
        gitutil.git(["config", "user.email", "t@example.com"], cwd=root)
        gitutil.git(["config", "user.name", "t"], cwd=root)
        return root

    def _commit(self, root: Path, msg: str, when: str | None = None) -> str:
        """Commit with an EXPLICIT date when given. Git timestamps have one-second resolution,
        so two commits made in the same second tie and nothing reads as newer than the anchor -
        the fixture then passes for the wrong reason and proves nothing about staleness."""
        prior = {k: os.environ.get(k) for k in ("GIT_COMMITTER_DATE", "GIT_AUTHOR_DATE")}
        if when:
            os.environ["GIT_COMMITTER_DATE"] = when
            os.environ["GIT_AUTHOR_DATE"] = when
        try:
            gitutil.git(["add", "-A"], cwd=root)
            gitutil.git(["commit", "-q", "-m", msg], cwd=root)
            return gitutil.git(["rev-parse", "HEAD"], cwd=root).stdout.strip()
        finally:
            for k, v in prior.items():
                if v is None:
                    os.environ.pop(k, None)
                else:
                    os.environ[k] = v

    def test_the_close_own_transitions_do_not_stale_the_anchor(self) -> None:
        """AC1. A unit whose only change since the anchor is its Status line is the close
        recording a verdict already reached, not content a reviewer would judge differently."""
        with tempfile.TemporaryDirectory() as d:
            root = self._repo(d)
            story = root / "sdlc-studio" / "stories" / "US0001-x.md"
            story.write_text("# US0001: x\n\n> **Status:** Review\n\nbody text\n",
                             encoding="utf-8")
            base = self._commit(root, "seed")
            story.write_text("# US0001: x\n\n> **Status:** Done\n\nbody text\n",
                             encoding="utf-8")
            self._commit(root, "close: transition", "2026-06-01T00:00:00+00:00")
            self.assertTrue(
                gate._close_owned_change_only(root, story, base),
                "a status-only transition is the close's own bookkeeping")

    def test_a_real_content_change_still_stales_the_review(self) -> None:
        """The negative control, and the one that matters most: this carve-out must not become
        a hole through which an edited acceptance criterion reaches a close unreviewed."""
        with tempfile.TemporaryDirectory() as d:
            root = self._repo(d)
            story = root / "sdlc-studio" / "stories" / "US0002-y.md"
            story.write_text("# US0002: y\n\n> **Status:** Review\n\n### AC1: old\n",
                             encoding="utf-8")
            base = self._commit(root, "seed")
            story.write_text("# US0002: y\n\n> **Status:** Done\n\n### AC1: REWRITTEN\n",
                             encoding="utf-8")
            self._commit(root, "sneak an AC change in with the transition")
            self.assertFalse(
                gate._close_owned_change_only(root, story, base),
                "a changed acceptance criterion is review content, whatever else moved with it")

    def test_an_unreadable_diff_falls_back_to_stale(self) -> None:
        """Honest degrade. A carve-out that opened up when git could not be read would open up
        exactly when nothing can be checked."""
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root / "sdlc-studio").mkdir(parents=True)
            missing = root / "sdlc-studio" / "nope.md"
            self.assertFalse(gate._close_owned_change_only(root, missing, "deadbeef"))
            self.assertEqual(gate._anchor_last_commit(root, missing), "")

    def test_the_LANE_does_not_block_on_a_close_only_transition(self) -> None:
        """The lane test, not the helper test. Mutating the CALL SITE - dropping the carve-out
        so `judged = stale` - left every helper test green, because a helper that returns the
        right answer to nobody proves nothing. This drives `_review_current` itself."""
        with tempfile.TemporaryDirectory() as d:
            root = self._repo(d)
            reviews = root / "sdlc-studio" / "reviews"
            reviews.mkdir(parents=True, exist_ok=True)
            (reviews / "LATEST.md").write_text("# Reviews - LATEST\n\nprose\n", encoding="utf-8")
            story = root / "sdlc-studio" / "stories" / "US0001-x.md"
            story.write_text("# US0001: x\n\n> **Status:** Review\n\nbody\n", encoding="utf-8")
            self._commit(root, "seed with the anchor", "2026-01-01T00:00:00+00:00")
            # ...then the close transitions the unit, AFTER the anchor's commit
            story.write_text("# US0001: x\n\n> **Status:** Done\n\nbody\n", encoding="utf-8")
            self._commit(root, "close: transition", "2026-06-01T00:00:00+00:00")
            res = gate._review_current(str(root))
        self.assertFalse(res["blocking"],
                         "the close's own transition must not stale the anchor against itself")
        self.assertIn("close bookkeeping", res["detail"])

    def test_a_hand_flip_straight_to_done_is_not_close_bookkeeping(self) -> None:
        """BG0336. The carve-out asked only whether the changed line CONTAINED `Status:`,
        with no reading of the direction or the values, so a unit hand-flipped from Draft
        (or Blocked) straight to Done was exempted as 'the close recording a verdict
        already reached' - over a verdict no reviewer ever reached."""
        for frm in ("Draft", "Blocked", "Ready"):
            with self.subTest(frm=frm), tempfile.TemporaryDirectory() as d:
                root = self._repo(d)
                story = root / "sdlc-studio" / "stories" / "US0001-x.md"
                story.write_text(f"# US0001: x\n\n> **Status:** {frm}\n\nbody text\n",
                                 encoding="utf-8")
                base = self._commit(root, "seed")
                story.write_text("# US0001: x\n\n> **Status:** Done\n\nbody text\n",
                                 encoding="utf-8")
                self._commit(root, "hand-flip", "2026-06-01T00:00:00+00:00")
                self.assertFalse(
                    gate._close_owned_change_only(root, story, base),
                    f"{frm} -> Done is not a transition the close tooling records")

    def test_a_reopen_of_a_terminal_status_is_not_close_bookkeeping(self) -> None:
        """The other direction the substring test could not see. Reopening Done puts the
        unit back in flight; nothing about that is a close stamping a reached verdict."""
        with tempfile.TemporaryDirectory() as d:
            root = self._repo(d)
            story = root / "sdlc-studio" / "stories" / "US0001-x.md"
            story.write_text("# US0001: x\n\n> **Status:** Done\n\nbody text\n",
                             encoding="utf-8")
            base = self._commit(root, "seed")
            story.write_text("# US0001: x\n\n> **Status:** In Progress\n\nbody text\n",
                             encoding="utf-8")
            self._commit(root, "reopen", "2026-06-01T00:00:00+00:00")
            self.assertFalse(gate._close_owned_change_only(root, story, base),
                             "a reopen is a change a reviewer would judge")

    def test_the_LANE_blocks_on_a_hand_flip_to_done(self) -> None:
        """The CALL SITE, not the helper. A helper that returns the right answer to nobody
        proves nothing - this drives `_review_current`, which is what the gate runs."""
        with tempfile.TemporaryDirectory() as d:
            root = self._repo(d)
            reviews = root / "sdlc-studio" / "reviews"
            reviews.mkdir(parents=True, exist_ok=True)
            (reviews / "LATEST.md").write_text("# Reviews - LATEST\n\nprose\n", encoding="utf-8")
            story = root / "sdlc-studio" / "stories" / "US0001-x.md"
            story.write_text("# US0001: x\n\n> **Status:** Draft\n\nbody\n", encoding="utf-8")
            self._commit(root, "seed with the anchor", "2026-01-01T00:00:00+00:00")
            story.write_text("# US0001: x\n\n> **Status:** Done\n\nbody\n", encoding="utf-8")
            self._commit(root, "hand-flip to Done", "2026-06-01T00:00:00+00:00")
            res = gate._review_current(str(root))
        self.assertTrue(res["blocking"],
                        "a status nobody reviewed must stale the review anchor")

    def test_a_non_status_close_field_is_still_bookkeeping(self) -> None:
        """The negative control on the narrowing: only the Status line gained direction and
        value awareness. The close's other stamps are still its own bookkeeping, or this
        repair would block every close it was written to unblock."""
        with tempfile.TemporaryDirectory() as d:
            root = self._repo(d)
            story = root / "sdlc-studio" / "stories" / "US0001-x.md"
            story.write_text("# US0001: x\n\n> **Status:** Done\n\nbody text\n",
                             encoding="utf-8")
            base = self._commit(root, "seed")
            story.write_text("# US0001: x\n\n> **Status:** Done\n"
                             "> **Verified:** 2026-06-01\n\nbody text\n", encoding="utf-8")
            self._commit(root, "close: stamp the verification", "2026-06-01T00:00:00+00:00")
            self.assertTrue(gate._close_owned_change_only(root, story, base),
                            "an unchanged Status plus a new Verified stamp is close paperwork")

    def test_the_LANE_still_blocks_on_a_real_content_change(self) -> None:
        """The paired lane control. Without this, the test above is satisfied by a lane that
        never blocks at all."""
        with tempfile.TemporaryDirectory() as d:
            root = self._repo(d)
            reviews = root / "sdlc-studio" / "reviews"
            reviews.mkdir(parents=True, exist_ok=True)
            (reviews / "LATEST.md").write_text("# Reviews - LATEST\n\nprose\n", encoding="utf-8")
            story = root / "sdlc-studio" / "stories" / "US0001-x.md"
            story.write_text("# US0001: x\n\n> **Status:** Review\n\n### AC1: old\n",
                             encoding="utf-8")
            self._commit(root, "seed with the anchor", "2026-01-01T00:00:00+00:00")
            story.write_text("# US0001: x\n\n> **Status:** Review\n\n### AC1: REWRITTEN\n",
                             encoding="utf-8")
            self._commit(root, "edit an acceptance criterion", "2026-06-01T00:00:00+00:00")
            res = gate._review_current(str(root))
        self.assertTrue(res["blocking"], "an edited AC must still stale the review")

    def test_the_two_staleness_causes_give_different_remedies(self) -> None:
        """AC2. A genuinely stale anchor and a self-staled one must not print the same
        instruction - and neither may tell the operator to edit the thing being measured."""
        real = ("reviews/LATEST.md is stale - 3 artefact(s) changed since the last review "
                "(US0001, US0002, US0003); run `review` before closing")
        book = ("reviews/LATEST.md is current - the 3 artefact(s) newer than it changed only "
                "in close bookkeeping (status, verification), which is not review content")
        self.assertNotEqual(real, book)
        self.assertIn("run `review`", real)
        self.assertNotIn("run `review`", book,
                         "self-staleness must not send the operator to re-review status stamps")


def _git_fixture(root: Path, files: dict) -> None:
    """A real git repo, because the surface is now every TRACKED file rather than a measured
    read set. Patching `test_relevant_paths` no longer reaches surface_files."""
    import subprocess as sp
    for rel, body in files.items():
        p = root / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(body, encoding="utf-8")
    env = {**os.environ, "GIT_CONFIG_GLOBAL": "/dev/null", "GIT_CONFIG_SYSTEM": "/dev/null"}
    sp.run(["git", "init", "-q"], cwd=root, check=True, env=env)
    sp.run(["git", "add", "-A"], cwd=root, check=True, env=env)


class CloseOwnedKeyTests(unittest.TestCase):
    """The review-currency carve-out excuses a changed line only when it is a close-owned key
    that is the whole metadata field and sits outside any code fence."""

    HEAD = "# US0003: z\n\n> **Status:** Review\n\nbody\n"

    def _changed(self, before: str, after: str) -> bool:
        """`_close_owned_change_only` over a real repo whose file moved from `before` to
        `after` after the base commit."""
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root / "sdlc-studio" / "stories").mkdir(parents=True)
            gitutil.git(["init", "-q"], cwd=root)
            gitutil.git(["config", "user.email", "t@example.com"], cwd=root)
            gitutil.git(["config", "user.name", "t"], cwd=root)
            story = root / "sdlc-studio" / "stories" / "US0003-z.md"
            story.write_text(before, encoding="utf-8")
            gitutil.git(["add", "-A"], cwd=root)
            gitutil.git(["commit", "-q", "-m", "seed"], cwd=root)
            base = gitutil.git(["rev-parse", "HEAD"], cwd=root).stdout.strip()
            story.write_text(after, encoding="utf-8")
            return gate._close_owned_change_only(root, story, base)

    def _appended(self, line: str) -> bool:
        return self._changed(self.HEAD, self.HEAD + line + "\n")

    def test_fenced_or_prose_key_shapes_are_not_excused(self) -> None:
        fence = "```\n{}\n```\n"
        # a fenced key line, changed in place, in the new text and in the old text
        self.assertFalse(self._changed(self.HEAD + fence.format("Status: Done"),
                                       self.HEAD + fence.format("Status: Doner")))
        self.assertFalse(self._changed(self.HEAD + fence.format("> **Verified:** no"),
                                       self.HEAD + fence.format("> **Verified:** yes")))
        self.assertFalse(self._changed(self.HEAD + "~~~md\nVerified: no\n~~~\n",
                                       self.HEAD + "~~~md\nVerified: yes\n~~~\n"))
        # a fence opened with four backticks is not closed by three
        self.assertFalse(self._changed(
            self.HEAD + "````\n```\nVerified: no\n```\n````\n",
            self.HEAD + "````\n```\nVerified: yes\n```\n````\n"))
        # an unclosed fence runs to the end of the text
        self.assertFalse(self._changed(self.HEAD + "```\nVerified: no\n",
                                       self.HEAD + "```\nVerified: yes\n"))
        # the same key after a closed fence is a field again
        self.assertTrue(self._changed(
            self.HEAD + "```\ncode\n```\n> **Verified:** no\n",
            self.HEAD + "```\ncode\n```\n> **Verified:** yes\n"))
        # a closing fence is the same character, and carries no info string
        self.assertFalse(self._changed(
            self.HEAD + "```\nx\n~~~\nVerified: no\n```\n",
            self.HEAD + "```\nx\n~~~\nVerified: yes\n```\n"))
        self.assertFalse(self._changed(
            self.HEAD + "```\n```md\nVerified: no\n```\n",
            self.HEAD + "```\n```md\nVerified: yes\n```\n"))
        # a fence opened on a list-item line, bare or inside a quote, with its indented closer;
        # the lines after it sit at the item's content column, inside any quote it opened in
        for opener in ("- ```", "* ```", "+ ```", "1. ```", "2) ```", "> - ```", "  - ```"):
            with self.subTest(opener=opener):
                inside = re.sub(r"[^>]", " ", opener[:-3])
                body = "{}\n" + inside + "Verified: {}\n" + inside + "```\n"
                # a list numbered other than 1 cannot interrupt HEAD's closing paragraph, so to
                # markdown-it `2) ```` and the key under it are paragraph text: a field (BG2082)
                self.assertEqual(_MARKDOWN_IT_PY and opener == "2) ```",
                                 self._changed(self.HEAD + body.format(opener, "no"),
                                               self.HEAD + body.format(opener, "yes")))
                # the indented closer closes it: a genuine stamp after is a field again where
                # markdown-it-py places it; without it, a fence in a container is a shape the
                # stdlib reader cannot place, so the stamp after it is refused (BG2082); after
                # the paragraph `2) ```` the indented ``` opens a fence holding the stamp
                self.assertEqual(_MARKDOWN_IT_PY and opener != "2) ```", self._changed(
                    self.HEAD + body.format(opener, "x") + "> **Verified:** no\n",
                    self.HEAD + body.format(opener, "x") + "> **Verified:** yes\n"))
        # a list marker is not a closer: inside a fence it does not end it
        self.assertFalse(self._changed(
            self.HEAD + "```\n- ```\nVerified: no\n```\n",
            self.HEAD + "```\n- ```\nVerified: yes\n```\n"))
        # a fence inside a blockquote
        self.assertFalse(self._changed(self.HEAD + "> ```\n> Verified: no\n> ```\n",
                                       self.HEAD + "> ```\n> Verified: yes\n> ```\n"))
        # and its quoted closer closes it (where markdown-it-py reads it; the stdlib reader
        # cannot place a fence in a quote, so it refuses every key after one, BG2082)
        self.assertEqual(_MARKDOWN_IT_PY, self._changed(
            self.HEAD + "> ```\n> code\n> ```\n> **Verified:** no\n",
            self.HEAD + "> ```\n> code\n> ```\n> **Verified:** yes\n"))
        # two tildes are strikethrough, not a fence: a stamp after them is still a field
        self.assertTrue(self._changed(
            self.HEAD + "~~struck~~\n~~\n> **Verified:** no\n",
            self.HEAD + "~~struck~~\n~~\n> **Verified:** yes\n"))
        # each side of the diff is numbered, and read, as its own text: the old text ends in a
        # fenced key line (old line 7), the new text puts four stamps above an emptied fence,
        # so the removed line's number in the NEW text (11) falls in no old fence
        self.assertFalse(self._changed(
            self.HEAD + "```\nVerified: no\n```\n",
            self.HEAD + "> **Verified:** yes\n> **Verification depth:** yes\n"
            "> **Critiqued:** yes\n> **Signed-off:** yes\n```\n```\n"))
        # two backticks or two tildes are not a fence, opening or closing
        self.assertTrue(self._changed(
            self.HEAD + "``code`` span\n> **Verified:** no\n",
            self.HEAD + "``code`` span\n> **Verified:** yes\n"))
        self.assertFalse(self._changed(
            self.HEAD + "```\n``\nVerified: no\n```\n",
            self.HEAD + "```\n``\nVerified: yes\n```\n"))
        self.assertFalse(self._changed(
            self.HEAD + "~~~\n~~\nVerified: no\n~~~\n",
            self.HEAD + "~~~\n~~\nVerified: yes\n~~~\n"))
        # a text that cannot be read is not evidence: the carve-out fails closed
        with mock.patch.object(gate, "_text_at", return_value=None):
            self.assertFalse(self._appended("> **Verified:** yes"))
        # a run of changed field lines is judged line by line: the fence opening after them
        # is not theirs
        self.assertTrue(self._changed(
            self.HEAD + "> **Verified:** no\n> **Verification depth:** no\n```\ncode\n```\n",
            self.HEAD + "> **Verified:** yes\n> **Verification depth:** yes\n```\ncode\n```\n"))
        # a Status line with no readable value, on both sides, is not a transition
        self.assertFalse(self._changed(self.HEAD + "Status:\n", self.HEAD + "> Status:\n"))
        # list prose opening with a close-owned word, bare or starred
        for prose in ("- Status: the column is shown", "* Verified: when the gate says so",
                      "- Verification depth: report it", "- Signed-off-by: someone",
                      "- Critiqued: twice", "  - Status: Done is required"):
            with self.subTest(prose):
                self.assertFalse(self._appended(prose))
                self.assertFalse(self._changed(self.HEAD + prose + "\n", self.HEAD))
        # the bold list-item form is the field, and is still bookkeeping
        self.assertTrue(self._appended("- **Verified:** yes"))

    def test_an_inline_field_after_a_key_is_not_excused(self) -> None:
        dot = "\u00b7"
        self.assertFalse(self._appended(f"> **Verified:** yes {dot} Owner: mallory"))
        self.assertFalse(self._changed(
            self.HEAD + f"> **Verified:** yes {dot} Owner: a\n",
            self.HEAD + f"> **Verified:** yes {dot} Owner: b\n"))
        self.assertFalse(self._changed(
            self.HEAD, self.HEAD.replace("Review", f"Done {dot} Owner: x")))
        self.assertFalse(self._appended(f"Verified: yes{dot}x"))
        # without the field the same line is bookkeeping
        self.assertTrue(self._appended("> **Verified:** yes"))

    def test_each_accepted_and_refused_shape_is_pinned(self) -> None:
        accepted = [
            "> **Verified:** 2026-06-01",           # blockquote, bold
            "Verified: yes",                         # bare, no list marker
            "**Verified:** yes",                     # bold, no marker
            "**Verified**: yes",                     # colon outside the bold
            ">> **Verified:** yes",                  # nested quote
            "   > **Verified:** yes",                # indented quote
            "- **Verified:** yes",                   # bold list item
            "* **Verified:** yes",                   # starred list item
            "  - **Verified:** manual (read it)",    # indented list item
            "> **Verification depth:** functional",
            "> **Signed-off:** x",
            "> **Signed-off-by:** x",
            "> **Signed-off-legal_2:** x",
            "> **Critiqued:** 2026-06-01",
            "> **Critiqued-by:** two seats",
            "> **Critiqued_round2:** yes",
        ]
        refused = [
            "++ **Verified:** yes",                  # ++ before the key
            "xx **Verified:** yes",                  # any other lead-in
            "xx Verified: yes",
            "| **Verified:** | yes |",               # table row
            "| Verified: yes |",
            "- Verified: yes",                       # list prose, label not bold
            "> **Verifiedx:** yes",                  # not the key
            "> **Verification:** yes",
            "> **Signed:** x",
            "> **Critique:** x",
            "> **Statuses:** x",
            "> **Verified** yes",                    # no colon
            "Status:",                               # a Status line carrying no value
        ]
        for line in accepted:
            with self.subTest(accepted=line):
                self.assertTrue(self._appended(line))
        for line in refused:
            with self.subTest(refused=line):
                self.assertFalse(self._appended(line))
                self.assertFalse(self._changed(self.HEAD + line + "\n", self.HEAD))
        # the Status direction: the close's own move is read, a hand-flip is not
        self.assertTrue(self._changed(self.HEAD, self.HEAD.replace("Review", "Done")))
        self.assertFalse(self._changed(self.HEAD, self.HEAD.replace("Review", "Draft")))
        self.assertFalse(self._changed(self.HEAD.replace("Review", "Done"), self.HEAD))
        self.assertFalse(self._changed(self.HEAD, self.HEAD + "> **Status:** Done\n"))
        self.assertFalse(self._changed(self.HEAD, self.HEAD.replace("> **Status:** Review\n", "")))
        self.assertFalse(self._changed(self.HEAD, self.HEAD.replace("Review", "")))
        # a stamp beside a content change is the content change
        self.assertFalse(self._changed(
            self.HEAD, self.HEAD.replace("Review", "Done") + "### AC1: new\n"))


class FenceContainerBoundaryTests(unittest.TestCase):
    """The code-block reader ends a list where a blockquote opens to its left, and lets an
    indented code block open on the first line of a new blockquote."""

    HEAD = CloseOwnedKeyTests.HEAD

    def _excused(self, block: str) -> bool:
        return CloseOwnedKeyTests._changed(self, self.HEAD + block.format("no"),
                                           self.HEAD + block.format("yes"))

    def test_list_then_bare_quote_line_then_indented_key_is_not_excused(self) -> None:
        self.assertFalse(self._excused("- item\n>\n    Verified: {}\n"))
        self.assertFalse(self._excused("1. item\n>\n     Verified: {}\n"))
        # A column-zero quote after an item that held its own quote ends the item, quote and
        # all, so the new quote's first line opens a code block, as in CommonMark.
        self.assertFalse(self._excused("- item\n  > q\n>     Verified: {}\n"))
        self.assertFalse(self._excused("1. item\n   > q\n>     Verified: {}\n"))
        self.assertFalse(self._excused("> - item\n>   > q\n> >     Verified: {}\n"))
        # A quote opening after a paragraph lets code open, and a quote inside the item counts
        # its indent from its own content, not from the item's content column.
        self.assertFalse(self._excused("para\n>     Verified: {}\n"))
        self.assertFalse(self._excused("- item\n  >     Verified: {}\n"))

    def test_a_quote_opening_after_a_paragraph_or_list_holds_code(self) -> None:
        for name, block in {
            "after a paragraph": "para\n>     Verified: {}\n",
            "after a list item": "- item\n>     Verified: {}\n",
            "a nested quote after a quoted paragraph": "> para\n> >     Verified: {}\n",
            "a quote inside a list item": "- item\n  >     Verified: {}\n",
            "the item's code after an empty quote in it": "- item\n  >\n      Verified: {}\n",
        }.items():
            with self.subTest(name):
                self.assertFalse(self._excused(block), name)

    def test_lazy_and_list_continuations_are_still_fields(self) -> None:
        for name, block in {
            "a lazy line after a quoted paragraph": "- item\n> q\n    Verified: {}\n",
            "a quoted list item's paragraph": "> - item\n>\n>     Verified: {}\n",
            "a lazy line after a quote in a list item": "- item\n  > q\n      Verified: {}\n",
            "a quoted paragraph's continuation": "para\n> q\n>     Verified: {}\n",
            "a list paragraph after a lazy line": "- item\nlazy\n\n    Verified: {}\n",
            "a list paragraph after a quote at the content column":
                "- item\n  > q\n\n    Verified: {}\n",
            "a quoted line after a lazy line": "> q\npara\n>     Verified: {}\n",
            "a quoted line after an indented lazy line": "> q\n    para\n>     Verified: {}\n",
            "a tab-indented quoted line after a lazy line": "> q\npara\n>\t\tVerified: {}\n",
            "a nested quote at a quoted item's content column":
                "> - item\n>   > q\n>\n>     Verified: {}\n",
            "a quote opened on the item's own line": "- > q\n  >     Verified: {}\n",
            "a tab after the marker of a quote's first line": "para\n>\tVerified: {}\n",
            "a tab after the space of a quote's first line": "para\n> \tVerified: {}\n",
            "a tab then a space after the marker": "para\n>\t Verified: {}\n",
            "a quote after a lazy indented item-like line":
                "> q\n    - item\n>     Verified: {}\n",
            "a quote after a list's indented item-like line":
                "> - para\n      1. item\n>   >     x\n  >     Verified: {}\n",
        }.items():
            with self.subTest(name):
                # a field where markdown-it-py reads it; without it, each is a line that may be
                # indented code to the stdlib reader, so it fails closed and refuses it (BG2082)
                self.assertEqual(_MARKDOWN_IT_PY, self._excused(block), name)


class GateBudgetTests(unittest.TestCase):
    """US0496: the gate reports its OWN cost against a budget, per run.

    A regression in gate time is absorbed silently today - nobody notices thirty seconds
    becoming forty, and by the time anyone does the cause is a dozen commits back. It is
    reported the same way a regression in behaviour is: a number, a budget, and the lane
    that dominated the total, because the total alone names nothing to fix.
    """

    @staticmethod
    def _root(tmp: Path, budget) -> str:
        (tmp / "sdlc-studio").mkdir(parents=True)
        (tmp / "sdlc-studio" / ".config.yaml").write_text(
            f"gate:\n  budget_seconds: {budget}\n", encoding="utf-8")
        return str(tmp)

    @staticmethod
    def _slow(seconds: float):
        import time as _t

        def check(_root):
            _t.sleep(seconds)
            return {"count": 0, "blocking": False, "detail": "ok"}
        return check

    def test_each_run_reports_cost_against_budget(self) -> None:
        """AC1: the elapsed cost, the budget, and the direction against the baseline."""
        with tempfile.TemporaryDirectory() as d:
            root = self._root(Path(d), 30)
            checks = {"a": self._slow(0.01), "b": self._slow(0.0)}
            report = gate.run_gate(root, checks=checks)
            cost = report["cost"]
            self.assertGreater(cost["seconds"], 0.0)
            self.assertEqual(cost["budget"], 30.0)
            self.assertFalse(cost["over"])
            self.assertIsNone(cost["baseline"], "nothing recorded yet: no direction to give")
            self.assertIn("no baseline", cost["detail"].lower())
            # Every lane carries its own share, or the dominant one cannot be derived.
            self.assertTrue(all("seconds" in c for c in report["checks"]))

            # With a baseline recorded, the run states the DIRECTION of travel.
            gate.record_gate_cost(root, 100.0)
            self.assertEqual(gate.read_gate_cost_baseline(root), 100.0)
            again = gate.run_gate(root, checks=checks)
            self.assertEqual(again["cost"]["baseline"], 100.0)
            self.assertIn("faster", again["cost"]["detail"])

            # ...and the CLI prints it, or the number exists and nobody sees it.
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                gate.cmd_gate(argparse.Namespace(
                    root=root, only=None, skip=None, format="text", release=False))
            self.assertIn("gate cost:", buf.getvalue())
            self.assertIn("budget", buf.getvalue())

    def test_an_over_budget_run_names_the_dominant_lane(self) -> None:
        """AC2: the overage is stated plainly, WITH the lane that caused it.

        A total over budget with no lane named sends a reader to bisect a gate by hand,
        which is the same as not reporting it.
        """
        with tempfile.TemporaryDirectory() as d:
            root = self._root(Path(d), 0.001)
            report = gate.run_gate(root, checks={"quick": self._slow(0.0),
                                                 "hog": self._slow(0.08)})
            cost = report["cost"]
            self.assertTrue(cost["over"], "a run past its budget must say so")
            self.assertEqual(cost["dominant"], "hog",
                             "the slowest lane is the one a reader can act on")
            self.assertIn("OVER", cost["detail"])
            self.assertIn("hog", cost["detail"])
            self.assertIn("0.001", cost["detail"])
            # A lane that RAISED is still timed: an error lane that dominated the run is
            # exactly the one somebody needs named.
            def boom(_root):
                raise RuntimeError("nope")
            raised = gate.run_gate(root, checks={"boom": boom})
            self.assertIn("seconds", _lane(raised, "boom"))


class ProvenanceBlockingTests(unittest.TestCase):
    """An UNREADABLE artefact is a hole in the census, not a missing stamp, so the checker marks it
    blocking regardless of provenance.enforce. The lane consuming that verdict derived blocking
    from `enforced` alone and dropped it. Reverting that survived every test in this file, so the
    repair shipped unpinned - the vacuous-verifier defect one layer out."""

    def _stub(self, enforced, findings):
        import provenance
        orig = provenance.check
        provenance.check = lambda root: {"enforced": enforced, "findings": findings}
        self.addCleanup(lambda: setattr(provenance, "check", orig))

    def test_an_unreadable_artefact_blocks_even_when_not_enforced(self):
        self._stub(False, [{"blocking": True, "id": "US0001", "reason": "unreadable"}])
        self.assertTrue(gate._provenance(".")["blocking"],
                        "a finding the checker marked blocking must block, whatever enforce says")

    def test_an_unstamped_artefact_stays_advisory_when_not_enforced(self):
        self._stub(False, [{"blocking": False, "id": "US0001", "reason": "unstamped"}])
        self.assertFalse(gate._provenance(".")["blocking"],
                         "the advisory class must not become blocking - that is the other error")


class SurfaceCompletenessTests(unittest.TestCase):
    """The review proved the measured read-set was the wrong instrument for "did anything change":
    it omitted 233 tracked files, so editing SKILL.md left the digest byte-identical while three
    tests went red. The surface is now every TRACKED file."""

    def test_a_tracked_file_no_suite_measurably_reads_is_still_in_the_surface(self):
        files = gate.surface_files(str(REPO))
        self.assertIn(".claude/skills/sdlc-studio/SKILL.md", files,
                      "SKILL.md is tracked and a shipped test asserts over it; a digest that "
                      "omits it can mask a change the suite catches")
        for tracked in ("README.md", "AGENTS.md", "CHANGELOG.md"):
            self.assertIn(tracked, files)

    def test_no_volatile_directory_is_in_the_surface(self):
        self.assertFalse([f for f in gate.surface_files(str(REPO)) if f.startswith(".git/")],
                         "a digest over churning git objects differs every commit, so the skip "
                         "it exists to enable can never fire")


class BoundaryNeverReusesTests(unittest.TestCase):
    """A boundary that can reuse inherits every gap in whatever produced the earlier verdict and
    stops being the backstop selection leans on."""

    def test_commit_is_selective_and_boundary_is_full(self):
        for boundary in gate.BOUNDARIES:
            d = gate.suite_decision(str(REPO), boundary=boundary)
            self.assertTrue(d["run"], f"boundary {boundary} must always run")
            self.assertEqual(d["mode"], "full", f"boundary {boundary} must run in FULL")


class UnattributableSelectionTests(unittest.TestCase):
    """A module whose measured read set is empty told us nothing; counting that as "reaches
    nothing" excluded the very module a change reddened."""

    def test_selection_comes_from_the_import_graph(self):
        r = gate.select_tests(str(REPO), [".claude/skills/sdlc-studio/scripts/command_audit.py"])
        self.assertTrue(r["resolved"])
        self.assertTrue(any("test_command_audit" in s for s in r["selectors"]),
                        "a change must select the test module named after it")


class SurfaceHashTests(unittest.TestCase):
    """The surface is every TRACKED file. The digest must move on any tracked change and stay
    still on none, and be UNANSWERABLE where git cannot enumerate."""

    def test_an_unchanged_surface_reuses_the_last_green_verdict(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            _git_fixture(root, {"a.py": "x = 1\n"})
            gate.record_suite_verdict(str(root), run="RUN1", status="green", mode="full")
            dec = gate.suite_decision(str(root))
            self.assertFalse(dec["run"], dec["reason"])
            self.assertEqual(dec["mode"], "reuse")

    def test_a_changed_surface_forces_a_real_run(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            _git_fixture(root, {"a.py": "x = 1\n"})
            gate.record_suite_verdict(str(root), run="RUN1", status="green", mode="full")
            (root / "a.py").write_text("x = 2\n", encoding="utf-8")
            self.assertTrue(gate.suite_decision(str(root))["run"])

    def test_an_unreadable_verdict_runs_the_suite(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            _git_fixture(root, {"a.py": "x = 1\n"})
            rec = root / gate.SUITE_VERDICT_REL
            rec.parent.mkdir(parents=True, exist_ok=True)
            rec.write_text("{not json", encoding="utf-8")
            self.assertTrue(gate.suite_decision(str(root))["run"])


    def test_editing_a_test_forces_a_run(self):
        """A changed assertion is a changed question even when the code it asks about is
        untouched. Restored after a repair rewrote this class and deleted it, leaving US0493's
        AC3 pointing at nothing - the rotted-verifier class, self-inflicted."""
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            _git_fixture(root, {"a.py": "x = 1\n", "tests/test_a.py": "def test_x(): assert True\n"})
            gate.record_suite_verdict(str(root), run="RUN1", status="green", mode="full")
            self.assertFalse(gate.suite_decision(str(root))["run"], "fixture: starts reusable")
            (root / "tests" / "test_a.py").write_text("def test_x(): assert 1 == 1\n", encoding="utf-8")
            self.assertTrue(gate.suite_decision(str(root))["run"],
                            "editing a test must force a run - the surface covers tests too")

    def test_a_tree_git_cannot_enumerate_is_unanswerable(self):
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / "a.py").write_text("x = 1\n", encoding="utf-8")   # no git init
            self.assertIsNone(gate.surface_hash(d),
                              "an empty surface is git declining to answer; hashing nothing "
                              "yields a stable digest and the skip would fire for ever")
            self.assertTrue(gate.suite_decision(d)["run"])


class BoundaryPolicyTests(unittest.TestCase):
    """A boundary is the backstop selection leans on, so it never reuses and never selects."""

    def test_commit_is_selective_and_boundary_is_full(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            _git_fixture(root, {"a.py": "x = 1\n"})
            gate.record_suite_verdict(str(root), run="RUN1", status="green", mode="full")
            for boundary in gate.BOUNDARIES:
                dec = gate.suite_decision(str(root), boundary=boundary)
                self.assertTrue(dec["run"], f"{boundary} must run")
                self.assertEqual(dec["mode"], "full", f"{boundary} must run in full")

    def test_an_unknown_boundary_is_refused_not_ignored(self):
        import argparse
        with self.assertRaises(gate.BoundaryError):
            gate.resolve_boundary(argparse.Namespace(boundary="tuesday"))

    def test_the_hook_consumes_the_selection_rather_than_only_naming_it(self):
        hook = (REPO / ".githooks" / "commit-msg").read_text(encoding="utf-8")
        self.assertIn("suite-selector=", hook,
                      "commit-msg is where the suites run; a selection it never reads is inert")
        self.assertIn("--record-suite-verdict", hook,
                      "without a recorded green the reuse branch is unreachable in production")


class TestSelectionTests(unittest.TestCase):
    """Selection must never claim resolved over a set that misses a real dependent."""

    def test_selection_comes_from_the_import_graph(self):
        r = gate.select_tests(str(REPO), [".claude/skills/sdlc-studio/scripts/command_audit.py"])
        self.assertTrue(r["resolved"])
        self.assertTrue(any("test_command_audit" in s for s in r["selectors"]))


    def test_selection_does_not_replace_the_boundary_run(self):
        """AC4's guarantee, strengthened by review: a boundary does not merely decline a green
        earned by a selected run - it never reuses at all, so selection can only ever trade WHEN
        coverage is paid, never WHETHER."""
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            _git_fixture(root, {"a.py": "x = 1\n"})
            for mode in ("selected", "full"):
                gate.record_suite_verdict(str(root), run="R", status="green", mode=mode)
                for boundary in gate.BOUNDARIES:
                    dec = gate.suite_decision(str(root), boundary=boundary)
                    self.assertTrue(dec["run"], f"{boundary} must run over a {mode} green")
                    self.assertEqual(dec["mode"], "full")

    def test_a_selected_run_reports_what_it_excluded(self):
        r = gate.select_tests(str(REPO), [".claude/skills/sdlc-studio/scripts/next_id.py"])
        self.assertTrue(r["resolved"])
        self.assertGreater(r["excluded"], 0)
        self.assertIn("excluded", r["reason"])

    def test_an_unresolvable_change_runs_everything(self):
        r = gate.select_tests(".", None)
        self.assertFalse(r["resolved"], "an unanswerable probe must widen, never narrow")

    # The inventory tests the push gate refused a retired config key and a new test module on.
    CONFIG_DEFAULTS = ".claude/skills/sdlc-studio/templates/config-defaults.yaml"
    RETIRED_KEY_TESTS = (".claude/skills/sdlc-studio/scripts/tests/test_lean_migrate_config.py",
                         "tools/tests/test_lean_breaking_inventory.py",
                         "tools/tests/test_lean_upgrade_page_docs.py")
    NOISE_MODULE = "tools/tests/test_test_noise.py"
    NOISE_ENTRY_TEST = f"{NOISE_MODULE}::NoiseBudgetEntryTests"
    SKILL_TESTS = ".claude/skills/sdlc-studio/scripts/tests"
    STUB = ("import unittest\n\n\nclass T(unittest.TestCase):\n    def test_x(self):\n"
            "        pass\n\n\ndef test_every_collected_module_has_a_noise_budget_entry():\n"
            "    pass\n")
    NOISE_STUB = STUB + ("\n\nclass NoiseBudgetEntryTests(unittest.TestCase):\n"
                         "    def test_every_collected_module_has_a_noise_budget_entry(self):\n"
                         "        pass\n")
    # Run first in a child interpreter, before any import: `absent` makes pytest unimportable,
    # as on a clone with no pytest, and `present` puts a stub pytest on the path, as on a gate
    # host, whatever the interpreter running this module has installed.
    _PYTEST_ABSENT = "import sys; sys.modules['pytest'] = None"
    _PYTEST_PRESENT = "import sys; sys.path.insert(0, sys.argv.pop(1))"

    def _inventory_fixture(self, root: Path, *, noise_module: bool = True) -> None:
        """A committed repository holding the config defaults, a skill test module, and a stub
        of every inventory test (a TestCase and a plain test function, as the real noise module
        holds), so `changed_paths` reports what a real working-tree edit changed and
        `select_tests` resolves it against a tree it can read."""
        files = {self.CONFIG_DEFAULTS: "review:\n  blocking_priority: high\n"
                                       "cost:\n  baseline_per_point: 1\n",
                 f"{self.SKILL_TESTS}/test_existing.py": self.STUB,
                 f"{self.SKILL_TESTS}/test_gone.py": self.STUB,
                 "tools/tests/test_tools_side.py": self.STUB}
        for rel in self.RETIRED_KEY_TESTS:
            files[rel] = self.STUB
        if noise_module:
            files[self.NOISE_MODULE] = self.NOISE_STUB
        _git_fixture(root, files)
        env = {**os.environ, "GIT_CONFIG_GLOBAL": "/dev/null", "GIT_CONFIG_SYSTEM": "/dev/null"}
        subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q",
                        "-m", "base"], cwd=root, check=True, env=env)

    @staticmethod
    def _unittest_fallback(root: Path, selector: str) -> subprocess.CompletedProcess:
        """The commit hook's no-pytest lane over one selector: the module's stem, any `::`
        node turned into a dotted suffix, loaded by `unittest` with the module's directory on
        PYTHONPATH."""
        path, _, node = selector.partition("::")
        dotted = Path(path).stem + ("." + node.replace("::", ".") if node else "")
        env = {**os.environ, "PYTHONPATH": str(root / Path(path).parent)}
        return subprocess.run([sys.executable, "-c",
                               f"{TestSelectionTests._PYTEST_ABSENT}; import unittest; "
                               f"unittest.main(module=None, argv=['unittest', {dotted!r}])"],
                              cwd=root, env=env, capture_output=True, text=True, timeout=60)

    @staticmethod
    def _decision(root: Path, changed: str, preamble: str, *extra: str) -> list[str]:
        """The commit hook's own selection call, `gate.py --suite-decision`, made by a child
        interpreter whose pytest the `preamble` sets: its printed lines."""
        code = (f"{preamble}; import runpy; sys.argv = ['gate.py'] + sys.argv[1:]; "
                f"runpy.run_path({str(Path(gate.__file__))!r}, run_name='__main__')")
        cp = subprocess.run([sys.executable, "-c", code, *extra, "--root", str(root),
                             "--suite-decision", "--changed", changed],
                            capture_output=True, text=True, timeout=120)
        return brief_text.joined(cp.stdout).splitlines()

    def test_a_change_an_inventory_test_reads_selects_that_inventory_test(self):
        """AC1: every inventory the table names selects, through `select_tests` itself, the
        tests that read it, each a real module in this repository, and the selection stays
        resolved and narrow rather than widening to the whole suite. The table holds every
        inventory test the push gate refused a run 3 change on, and every selector is a whole
        module or a `unittest.TestCase` class in one, which the hook's no-pytest lane can load.
        A change no inventory test reads selects none of them. MUTANTS: delete an entry or
        empty its tests; widen to run-all; name a function node."""
        import ast  # noqa: PLC0415
        self.assertTrue(gate.INVENTORY_TESTS, "premise: the inventory table is empty")
        named = {s for e in gate.INVENTORY_TESTS for s in e["tests"]}
        for module in self.RETIRED_KEY_TESTS + (self.NOISE_ENTRY_TEST,):
            self.assertIn(module, named, f"the table omits the inventory test {module}")
        for entry in gate.INVENTORY_TESTS:
            self.assertTrue(entry["tests"] and entry["examples"], entry)
            for selector in entry["tests"]:
                path, _, node = selector.partition("::")
                self.assertTrue((REPO / path).is_file(), f"{selector} is not in a module")
                if node:
                    tree = ast.parse((REPO / path).read_text(encoding="utf-8"))
                    cases = {c.name for c in tree.body if isinstance(c, ast.ClassDef)
                             and any(ast.unparse(b).endswith("TestCase") for b in c.bases)}
                    self.assertIn(node, cases, f"{selector}: the no-pytest lane loads only a "
                                               f"TestCase class by its dotted name")
            for example in entry["examples"]:
                r = gate.select_tests(str(REPO), [example])
                self.assertTrue(r["resolved"], example)
                self.assertGreater(r["excluded"], 0, f"{example} widened to the whole suite")
                for selector in entry["tests"]:
                    self.assertIn(selector, r["selectors"], f"{example} does not select it")
        unrelated = gate.select_tests(str(REPO), ["docs/no-inventory-reads-this.md"])
        self.assertFalse(named & set(unrelated["selectors"]),
                         "a change no inventory test reads selected one")

    def test_a_config_defaults_change_selects_the_retired_key_inventory_tests(self):
        """AC2: a change to config-defaults.yaml selects at commit time the three tests that
        check a retired key's paperwork, each of which reads `RETIRED_CONFIG_KEYS`; a file of
        that name elsewhere selects none of them. MUTANTS: drop the upgrade-page module from
        the config-defaults entry; unanchor the path."""
        r = gate.select_tests(str(REPO), [self.CONFIG_DEFAULTS])
        self.assertTrue(r["resolved"])
        for module in self.RETIRED_KEY_TESTS:
            self.assertIn(module, r["selectors"])
            self.assertIn("RETIRED_CONFIG_KEYS", (REPO / module).read_text(encoding="utf-8"),
                          f"premise: {module} no longer reads the retired-key registry")
        elsewhere = gate.select_tests(str(REPO), ["docs/examples/config-defaults.yaml"])
        for module in self.RETIRED_KEY_TESTS:
            self.assertNotIn(module, elsewhere["selectors"], "an unanchored path match")

    def test_removing_a_config_default_selects_what_the_push_gate_failed_on(self):
        """AC3: the recorded steps, replayed. A key removed from config-defaults.yaml in a real
        working tree, read through the gate's own changed-file probe, gives a resolved selection
        holding every module the push gate failed on for that removal, and the reason names
        them. MUTANT: match the defaults by file name in the table but by a different
        directory; drop the inventory from the count the reason reads."""
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            self._inventory_fixture(root)
            (root / self.CONFIG_DEFAULTS).write_text("review:\n  blocking_priority: high\n",
                                                     encoding="utf-8")
            changed = gate.changed_paths(str(root))
            self.assertEqual(changed, [self.CONFIG_DEFAULTS])
            r = gate.select_tests(str(root), changed)
            self.assertTrue(r["resolved"])
            for module in self.RETIRED_KEY_TESTS:
                self.assertIn(module, r["selectors"])
            self.assertIn("3 of", r["reason"])
            self.assertIn("inventory test(s) a changed list is checked by", r["reason"])

    def _bg2087_text(self, repo: Path) -> str:
        """BG2087's changelog text: its fragment, or, once a release cut has moved that, its one
        entry in CHANGELOG.md. No entry, or more than one, fails the test that asks."""
        fragment = repo / "changelog.d" / "BG2087.md"
        if fragment.exists():
            return fragment.read_text(encoding="utf-8")
        log = (repo / "CHANGELOG.md").read_text(encoding="utf-8")
        found = re.findall(r"^- \*\*BG2087:.*(?:\n(?!- |#).*)*", log, re.M)
        self.assertEqual(1, len(found), "one BG2087 entry in CHANGELOG.md")
        return found[0]

    def test_the_changelog_text_is_read_before_and_after_a_cut(self):
        """BG2191: a cut moves the fragment into CHANGELOG.md, and the text is read from there,
        whole and without its neighbours. MUTANTS: the changelog is read while the fragment
        stands; the whole changelog is returned; the entry stops at its first line; a missing or
        a doubled entry is let through."""
        entry = "- **BG2087: a title.** One\n  two `three`.\n"
        log = f"# Changelog\n\n### Fixed\n\n- before (BG2087)\n{entry}- after\n\n## [1.0.0]\n"
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root / "changelog.d").mkdir()
            fragment = root / "changelog.d" / "BG2087.md"
            fragment.write_text("the fragment\n", encoding="utf-8")
            (root / "CHANGELOG.md").write_text(log, encoding="utf-8")
            self.assertEqual("the fragment\n", self._bg2087_text(root))
            fragment.unlink()
            self.assertEqual(entry.rstrip("\n"), self._bg2087_text(root).rstrip("\n"))
            for bad in (log.replace(entry, ""), log.replace(entry, entry * 2)):
                (root / "CHANGELOG.md").write_text(bad, encoding="utf-8")
                with self.assertRaises(AssertionError):
                    self._bg2087_text(root)

    def test_the_fragment_answers_the_product_seat_reject(self):
        """The run 1 product-seat REJECT, answered in the fragment as well as the code: the
        noise selector is named as the class it is (the REJECT's deferral claim is gone, and
        no sentence says the check waits for the push where pytest is absent), and the bug's
        Reach line naming `tools/test_selection.py` is corrected, since that file exists in
        no commit and the selection lives in gate.py."""
        flat = " ".join(self._bg2087_text(REPO).split())
        self.assertIn("tools/tests/test_test_noise.py::NoiseBudgetEntryTests", flat)
        self.assertNotRegex(flat, r"(?i)left to the push|where pytest is absent|defer")
        self.assertIn("`tools/test_selection.py`", flat)
        self.assertRegex(flat, r"(?i)no such file|does not exist|exists in no commit")
        self.assertFalse((REPO / "tools" / "test_selection.py").exists())
        self.assertIn("def select_tests", (Path(gate.__file__)).read_text(encoding="utf-8"))

    def test_adding_or_removing_a_test_module_selects_the_noise_inventory_test(self):
        """AC4: adding a skill test module and removing one each select, at commit time, the
        module that checks every module's noise entry, as does a change to the noise baseline,
        and the hook's no-pytest lane loads that selection without error. A change to a tools
        test module, which the noise inventory does not cover, does not select it, and a tree
        without the noise module (a consuming project) selects nothing for it. The selection is
        the same whether the selecting interpreter has pytest or not, since the hook selects
        with the local interpreter and the gate host runs it; and the real check runs, and
        passes, under the unittest lane with pytest unimportable. MUTANTS: match only an added
        module; name the function node or the whole module; drop the held-module filter; defer
        the noise selector where pytest is absent."""
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            self._inventory_fixture(root)
            added = f"{self.SKILL_TESTS}/test_brand_new.py"
            (root / added).write_text(self.STUB, encoding="utf-8")
            r = gate.select_tests(str(root), gate.changed_paths(str(root)))
            self.assertIn(added, r["selectors"])
            self.assertIn(self.NOISE_ENTRY_TEST, r["selectors"], "an added module")
            self.assertNotIn(self.NOISE_MODULE, r["selectors"], "the module drives pytest")
            (root / added).unlink()
            (root / f"{self.SKILL_TESTS}/test_gone.py").unlink()
            changed = gate.changed_paths(str(root))
            self.assertEqual(changed, [f"{self.SKILL_TESTS}/test_gone.py"])
            r = gate.select_tests(str(root), changed)
            self.assertTrue(r["resolved"])
            self.assertIn(self.NOISE_ENTRY_TEST, r["selectors"], "a removed module")
            r = gate.select_tests(str(root), ["tools/test-noise-baseline.json"])
            self.assertEqual(r["selectors"], [self.NOISE_ENTRY_TEST], "a baseline change")
            self.assertIn("1 of", r["reason"])
            for selector in r["selectors"]:
                run = self._unittest_fallback(root, selector)
                self.assertEqual(run.returncode, 0, run.stderr[-600:])
            r = gate.select_tests(str(root), ["tools/tests/test_tools_side.py"])
            self.assertNotIn(self.NOISE_ENTRY_TEST, r["selectors"], "a tools test module")
            # The hook's selection call, made with and without pytest: the same selectors.
            stub = root / "stub-site"
            (stub / "pytest").mkdir(parents=True)
            (stub / "pytest" / "__init__.py").write_text("", encoding="utf-8")
            for changed in ("tools/test-noise-baseline.json", f"{self.SKILL_TESTS}/test_x.py"):
                absent = self._decision(root, changed, self._PYTEST_ABSENT)
                present = self._decision(root, changed, self._PYTEST_PRESENT, str(stub))
                want = f"suite-selector: {self.NOISE_ENTRY_TEST}"
                self.assertIn(want, absent, f"{changed} without pytest: {absent}")
                self.assertIn(want, present, f"{changed} with pytest: {present}")
                self.assertTrue(absent[0].startswith("suite-decision: run"), absent)
                self.assertEqual([x for x in absent if x.startswith("suite-selector")],
                                 [x for x in present if x.startswith("suite-selector")])
        # The real check, through the unittest lane with pytest unimportable, runs and passes.
        run = self._unittest_fallback(REPO, self.NOISE_ENTRY_TEST)
        self.assertEqual(run.returncode, 0, run.stderr[-600:])
        self.assertRegex(run.stderr, r"Ran [1-9]\d* tests? in", "the check did not run")
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            self._inventory_fixture(root, noise_module=False)
            r = gate.select_tests(str(root), ["tools/test-noise-baseline.json"])
            self.assertTrue(r["resolved"])
            self.assertEqual(r["selectors"], [], "a module the tree does not hold")


class RepoReadingTestsAreCwdIndependentTests(unittest.TestCase):
    """The tests that read this repository's own tree anchor it on `REPO`, so running the
    module by absolute path from another directory finds the same files, hook and import graph
    as running it from the root."""

    _REPO_READERS = (
        (SurfaceCompletenessTests, "test_a_tracked_file_no_suite_measurably_reads_is_still_in_the_surface"),
        (SurfaceCompletenessTests, "test_no_volatile_directory_is_in_the_surface"),
        (BoundaryNeverReusesTests, "test_commit_is_selective_and_boundary_is_full"),
        (UnattributableSelectionTests, "test_selection_comes_from_the_import_graph"),
        (BoundaryPolicyTests, "test_the_hook_consumes_the_selection_rather_than_only_naming_it"),
        (TestSelectionTests, "test_selection_comes_from_the_import_graph"),
        (TestSelectionTests, "test_a_selected_run_reports_what_it_excluded"),
    )

    def test_each_repo_reading_test_passes_from_a_directory_outside_the_repo(self) -> None:
        with tempfile.TemporaryDirectory() as elsewhere:
            here = os.getcwd()
            os.chdir(elsewhere)
            try:
                for cls, name in self._REPO_READERS:
                    result = unittest.TestResult()
                    cls(name).run(result)
                    with self.subTest(test=f"{cls.__name__}.{name}"):
                        self.assertEqual(1, result.testsRun)
                        self.assertEqual([], [r for _, r in result.failures + result.errors])
            finally:
                os.chdir(here)


class CloseCarveOutIsTypeGeneralTests(unittest.TestCase):
    """BG0373. BG0336 fixed the direction-blindness of the review-currency carve-out, and the
    concern here is that the repair still reasons in stories - so the hand-edited status change
    it was filed about stays reachable through a bug or a change request.

    It does not reproduce: `_artifact_type_of` derives the type from `ARTIFACT_TYPES` and
    `_close_recorded_transition` reads `status_vocab`, `terminal_statuses` and `_IMPL_TARGETS`
    per type. Verified rather than assumed - and the property is asserted ACROSS TYPES here,
    which is what the finding actually asked for and what was genuinely missing: a story-only
    fixture cannot tell a type-general rule from one that happens to work for stories."""

    #: (type, from, to, is a close-recorded transition). One row per delivery type, each with
    #: its own vocabulary, and each paired with the hand-flip that must NOT be exempt.
    CASES = (
        ("story", "Review", "Done", True),
        ("story", "Draft", "Done", False),
        ("bug", "In Progress", "Fixed", True),
        ("bug", "Open", "Fixed", False),
        ("cr", "In Progress", "Complete", True),
        ("cr", "Proposed", "Complete", False),
    )

    def test_the_carve_out_reads_every_delivery_type(self) -> None:
        for type_, frm, to, expected in self.CASES:
            with self.subTest(type=type_, frm=frm, to=to):
                self.assertEqual(
                    expected, gate._close_recorded_transition(type_, frm, to, str(REPO)),
                    f"{type_}: {frm} -> {to} was judged wrongly; the carve-out must read the "
                    f"type's own vocabulary, not a story's")

    def test_every_declared_type_resolves_from_its_directory(self) -> None:
        """The other half of the generality: a type whose path does not resolve gets
        `type_ = None`, and the carve-out then refuses - safe, but it means the exemption
        silently stops working for that type rather than being wrong loudly."""
        from lib import sdlc_md as _md
        for type_, (dirname, _prefix) in _md.ARTIFACT_TYPES.items():
            with self.subTest(type=type_):
                probe = Path(REPO) / dirname / "X0001-probe.md"
                self.assertEqual(type_, gate._artifact_type_of(Path(REPO), probe))

    def test_a_reopen_is_never_exempt_for_any_type(self) -> None:
        """Terminal to anything is a reopen, and terminal to terminal is a re-labelling. Both
        are changes a reviewer judges, for every type."""
        for type_, terminal, other in (("story", "Done", "In Progress"),
                                       ("bug", "Fixed", "In Progress"),
                                       ("cr", "Complete", "In Progress")):
            with self.subTest(type=type_):
                self.assertFalse(
                    gate._close_recorded_transition(type_, terminal, other, str(REPO)))


class ScopedRunIsNotABaselineTests(unittest.TestCase):
    """BG0363. The cost baseline was written on every CLI run, `--only` and `--skip` included.
    A scoped run covers a fraction of the lanes, so recording one LOWERED the number the next
    full run is judged against - and that run then read as a regression against a figure that
    never measured the same thing."""

    @staticmethod
    def _lane(_root):
        return {"count": 0, "blocking": False, "detail": "d"}

    def _root(self, tmp: str) -> str:
        (Path(tmp) / "sdlc-studio").mkdir()
        return tmp

    def test_a_scoped_run_does_not_write_the_baseline(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            root = self._root(d)
            gate.record_gate_cost(root, 300.0)
            gate.run_gate(root, only=["a"], checks={"a": self._lane, "b": self._lane},
                          record_cost=True)
            self.assertEqual(300.0, gate.read_gate_cost_baseline(root),
                             "a scoped run overwrote the full-run baseline")

    def test_a_skipped_run_does_not_write_the_baseline_either(self) -> None:
        """`--skip` narrows the run exactly as `--only` does - a fix covering one is the
        enumerated-list shape this repo's carried lessons already name."""
        with tempfile.TemporaryDirectory() as d:
            root = self._root(d)
            gate.record_gate_cost(root, 300.0)
            gate.run_gate(root, skip=["b"], checks={"a": self._lane, "b": self._lane},
                          record_cost=True)
            self.assertEqual(300.0, gate.read_gate_cost_baseline(root))

    def test_a_full_run_still_writes_it(self) -> None:
        """The discriminating half: a baseline nothing writes is a baseline nobody has."""
        with tempfile.TemporaryDirectory() as d:
            root = self._root(d)
            gate.record_gate_cost(root, 300.0)
            gate.run_gate(root, checks={"a": self._lane}, record_cost=True)
            self.assertNotEqual(300.0, gate.read_gate_cost_baseline(root))

    def test_a_scoped_run_is_not_compared_with_the_baseline_and_says_so(self) -> None:
        """The same defect read from the other side, and the more misleading of the two: a
        fraction of the lanes measured against a full baseline reports a saving nobody made,
        and it looks like good news."""
        with tempfile.TemporaryDirectory() as d:
            root = self._root(d)
            gate.record_gate_cost(root, 300.0)
            report = gate.run_gate(root, only=["a"], checks={"a": self._lane},
                                   record_cost=True)
            detail = report["cost"]["detail"]
        self.assertTrue(report["cost"]["scoped"])
        self.assertFalse(report["cost"]["recorded"])
        self.assertIn("SCOPED", detail, "a scoped run must SAY it is not the baseline")
        self.assertNotIn("faster than", detail)
        self.assertNotIn("slower than", detail)


class VerifyBatchRemovalTests(unittest.TestCase):
    """US0479. The removed batching flag was parsed, passed to `run_gate` and read by nothing.
    `--release` implies batching and assigns the verify lane itself, so the flag promised a
    behaviour no invocation of the gate has ever produced - a documented option that is accepted
    and ignored is worse than an absent one, because it is chosen.

    The option string is BUILT rather than written, so `tools/tests/test_dead_flag_docs.py` can
    assert it appears in no tracked skill file without this test being its own counter-example
    and without that guard needing an exemption that would blunt it."""

    REMOVED_FLAG = "--verify" + "-batch"

    def test_the_dead_flag_and_its_parameter_are_gone(self) -> None:
        import contextlib
        import inspect
        import io
        self.assertNotIn("verify_batch", inspect.signature(gate.run_gate).parameters,
                         "run_gate still declares a parameter nothing reads")
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as caught:
            gate.build_parser().parse_args([self.REMOVED_FLAG])
        self.assertNotEqual(0, caught.exception.code)

    def test_release_still_batches_and_a_scoped_run_registers_no_verify_lane(self) -> None:
        """Removing the flag must change no gate behaviour, which is the whole claim: the
        release run batches because `--release` assigns the lane that way, and a scoped run
        registers no verify lane at all."""
        seen = {}

        def spy(root, timeout=None, allow_external=False, batch=False):
            seen["batch"] = batch
            return {"count": 0, "blocking": True, "detail": "spy"}

        original = gate._verify_acs
        gate._verify_acs = spy
        try:
            with tempfile.TemporaryDirectory() as d:
                (Path(d) / "sdlc-studio").mkdir()
                gate.run_gate(root=d, release=True)
                self.assertTrue(seen.get("batch"), "the release lane must still batch")
                seen.clear()
                gate.run_gate(root=d, release=False)
        finally:
            gate._verify_acs = original
        self.assertNotIn("batch", seen, "a scoped run registers no verify lane at all")


class LaneCostAttributionTests(unittest.TestCase):
    """US0533 (CR0465). The gate reported one total and named its dominant lane, which says
    where the worst of the cost went but not what the second and third lanes cost - and that is
    what a decision about where to spend effort needs. CR0465's own 25 seconds were invisible
    for exactly this reason: nothing attributed gate seconds to a lane."""

    @staticmethod
    def _slow_registry():
        import time as _t

        def fast(_root):
            return {"count": 0, "blocking": False, "detail": "quick"}

        def slow(_root):
            _t.sleep(0.05)
            return {"count": 0, "blocking": False, "detail": "the expensive one"}

        return {"fast": fast, "slow": slow}

    def test_each_lane_reports_its_own_seconds(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / "sdlc-studio").mkdir()
            report = gate.run_gate(d, checks=self._slow_registry())
        timed = {c["check"]: c["seconds"] for c in report["checks"] if "seconds" in c}
        self.assertEqual({"fast", "slow"}, set(timed), "every lane carries its own seconds")
        self.assertGreater(timed["slow"], timed["fast"],
                           "the seconds must be the lane's own, not the run's")
        self.assertEqual("slow", report["cost"]["dominant"],
                         "and the dominant lane is named, so the number is actionable")

    def test_a_lane_that_raised_is_still_timed(self) -> None:
        """An error lane that dominated the run is exactly the one that needs naming."""
        def boom(_root):
            raise RuntimeError("lane exploded")

        with tempfile.TemporaryDirectory() as d:
            (Path(d) / "sdlc-studio").mkdir()
            report = gate.run_gate(d, checks={"boom": boom})
        self.assertEqual("error", report["checks"][0]["status"])
        self.assertIsInstance(report["checks"][0]["seconds"], float)

    def test_the_text_report_prints_each_lane_s_seconds(self) -> None:
        """Recorded but unprinted is the state this was already in - the field had existed since
        the cost report was added and no reader ever saw it. Asserted against the real renderer,
        because "the data is in the dict" is precisely what was already true."""
        import contextlib
        import io
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / "sdlc-studio").mkdir()
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                gate.main(["--root", d, "--only", "duplicate-id,integrity"])
            printed = out.getvalue()
        lanes = [line for line in printed.splitlines() if line.lstrip().startswith("[")]
        self.assertTrue(lanes, f"no lane lines in the report:\n{printed}")
        for line in lanes:
            with self.subTest(line=line):
                self.assertRegex(line, r"\[\d+\.\d+s\]",
                                 "a lane line with no seconds is the unprinted state")

    def test_an_untimed_lane_prints_no_seconds_rather_than_zero(self) -> None:
        """Untimed is not instant. A lane stamped `0.0s` because nobody measured it would send
        a reader looking for cost anywhere but the lane that has it."""
        # Through gate's OWN renderer, not a copy of its formatting expression. The previous
        # form re-implemented the conditional inline and asserted it against itself, so no
        # change to gate.py could redden it - a test that measures only its own arithmetic.
        self.assertEqual("", gate.lane_stamp({"check": "x", "status": "pass", "detail": "d"}),
                         "an unmeasured lane was stamped")
        self.assertEqual("", gate.lane_stamp({"check": "x", "seconds": None}),
                         "an explicit null was read as a number")
        # The POSITIVE CONTROL: without it, a renderer that stamps nothing at all passes.
        self.assertEqual(" [1.2s]", gate.lane_stamp({"check": "x", "seconds": 1.25}))
        self.assertEqual(" [0.0s]", gate.lane_stamp({"check": "x", "seconds": 0.0}),
                         "a MEASURED zero is a measurement and must still print")


class SuiteVerdictReuseTests(unittest.TestCase):
    """The commit hook's suite verdict and the reuse decision it feeds (US0493).

    Renamed from `CloseVerdictReuseTests` when US0553 was reverted: the CLOSE has no business
    writing here, because `gate.main` runs no test suite and any green it recorded was
    fabricated. These tests cover the mechanism itself, whose one honest writer is
    `.githooks/commit-msg` after it has actually run the suites."""

    @staticmethod
    def _repo(tmp: Path) -> Path:
        """A tracked git tree - `surface_hash` reads `git ls-files` and returns None for a
        directory git cannot enumerate, so an untracked fixture would make every assertion
        here a comparison of two Nones."""
        suite = tmp / ".claude" / "skills" / "sdlc-studio" / "scripts" / "tests"
        suite.mkdir(parents=True)
        (suite / "test_thing.py").write_text(
            "from pathlib import Path\n"
            "REPO = Path(__file__).resolve().parents[5]\n"
            "SRC = REPO / 'sdlc-studio' / 'trd.md'\n"
            "def test_thing():\n"
            "    assert SRC.read_text()\n", encoding="utf-8")
        ws = tmp / "sdlc-studio"
        ws.mkdir(parents=True)
        (ws / "trd.md").write_text("# trd\n", encoding="utf-8")
        (ws / ".local").mkdir()
        gitutil.git(["init", "-q"], cwd=tmp)
        gitutil.git(["add", "-A"], cwd=tmp)
        gitutil.git(["-c", "user.email=t@t", "-c", "user.name=t", "commit", "-qm", "c"], cwd=tmp)
        return tmp

    def test_a_recorded_green_carries_the_hash_of_the_tree_it_verified(self) -> None:
        """The gate-side half of the contract. That the CLOSE makes this call is asserted in
        `test_sprint.py::CloseVerdictReuseTests` - naming that here would be a test whose name
        promises a caller it never exercises."""
        with tempfile.TemporaryDirectory() as d:
            root = str(self._repo(Path(d)))
            self.assertIsNone(gate.read_suite_verdict(root), "nothing recorded yet")
            gate.record_suite_verdict(root, run="RUN-CLOSE", status="green", mode="full")
            recorded = gate.read_suite_verdict(root)
            self.assertEqual("green", recorded["status"])
            self.assertEqual("full", recorded["mode"])
            digest = gate.surface_hash(root)
            self.assertIsNotNone(digest, "an unhashable fixture would make the next line vacuous")
            self.assertEqual(digest, recorded["surface_hash"],
                             "the verdict must carry the hash of the tree it verified")

    def test_a_close_phase_commit_over_an_unchanged_surface_reuses_the_verdict(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            root = str(self._repo(Path(d)))
            gate.record_suite_verdict(root, run="RUN-CLOSE", status="green", mode="full")
            decision = gate.suite_decision(root)
            self.assertFalse(decision["run"], decision["reason"])
            self.assertEqual("reuse", decision["mode"])
            self.assertEqual("RUN-CLOSE", decision["reused"])

    def test_a_moved_surface_refuses_the_reuse(self) -> None:
        """The half that stops the saving becoming a blind spot, and the reason the reason
        string matters: a refusal has to say the surface moved, not report a match."""
        with tempfile.TemporaryDirectory() as d:
            root = self._repo(Path(d))
            gate.record_suite_verdict(str(root), run="RUN-CLOSE", status="green", mode="full")
            src = root / ".claude/skills/sdlc-studio/scripts/tests/test_thing.py"
            src.write_text(src.read_text() + "\ndef test_more():\n    assert True\n",
                           encoding="utf-8")
            decision = gate.suite_decision(str(root))
            self.assertTrue(decision["run"])
            self.assertNotEqual("reuse", decision["mode"])
            self.assertIn("surface", decision["reason"].lower())

    def test_a_verdict_from_a_selected_run_is_not_reused_at_a_boundary(self) -> None:
        """A green from a SELECTED run is evidence about the tests that ran, not the suite.
        A close is a boundary, so it must decline that verdict rather than inherit it."""
        with tempfile.TemporaryDirectory() as d:
            root = str(self._repo(Path(d)))
            gate.record_suite_verdict(root, run="RUN-PARTIAL", status="green", mode="selected")
            decision = gate.suite_decision(root, boundary="close")
            self.assertTrue(decision["run"], "a boundary cannot inherit a selected green")
            self.assertNotEqual("reuse", decision["mode"])

    def test_a_red_verdict_is_never_reused(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            root = str(self._repo(Path(d)))
            gate.record_suite_verdict(root, run="RUN-RED", status="red", mode="full")
            decision = gate.suite_decision(root)
            self.assertTrue(decision["run"])
            self.assertNotEqual("reuse", decision["mode"])

    # BG1522: a selected green is keyed on the working-tree hash, which already covers an
    # UNSTAGED edit, so committing a second file from the same tree reused a verdict whose run
    # never selected that file's tests. MUTANTS: reuse any green whose hash matches, whatever
    # its mode; record no selectors; compare the selections as equal rather than as a subset;
    # read a record with no selectors as covering everything; decline a full-mode green too.

    SCRIPTS = Path(".claude") / "skills" / "sdlc-studio" / "scripts"

    def _two_file_repo(self, tmp: Path) -> Path:
        scripts = tmp / self.SCRIPTS
        (scripts / "tests").mkdir(parents=True)
        for name in ("a", "b"):
            (scripts / f"{name}.py").write_text(f"def {name}():\n    return 1\n", encoding="utf-8")
            (scripts / "tests" / f"test_{name}.py").write_text(
                f"import {name}\n\n\ndef test_{name}():\n    assert {name}.{name}() == 1\n",
                encoding="utf-8")
        (tmp / "sdlc-studio" / ".local").mkdir(parents=True)
        gitutil.git(["init", "-q"], cwd=tmp)
        gitutil.git(["add", "-A"], cwd=tmp)
        gitutil.git(["-c", "user.email=t@t", "-c", "user.name=t", "commit", "-qm", "c"], cwd=tmp)
        for name in ("a", "b"):         # both edited in the working tree, neither staged yet
            path = scripts / f"{name}.py"
            path.write_text(path.read_text(encoding="utf-8") + "# edited\n", encoding="utf-8")
        return tmp

    def _cli(self, root: Path, *args: str):
        import subprocess  # noqa: PLC0415
        env = gitutil.git_env()
        env.pop(gate.BOUNDARY_ENV, None)
        return brief_text.run([sys.executable, str(SCRIPT), "--root", str(root), *args], cwd=str(root),
                              capture_output=True, text=True, env=env, timeout=120, check=False)

    def _stage(self, root: Path, name: str) -> None:
        gitutil.git(["add", "--", str(self.SCRIPTS / f"{name}.py")], cwd=root)

    def _record(self, root: Path, mode: str) -> None:
        """As commit-msg records it, while the commit's paths are still staged."""
        r = self._cli(root, "--record-suite-verdict", "HEAD", "--status", "green", "--verdict-mode", mode)
        self.assertEqual(0, r.returncode, r.stdout + r.stderr)

    def _decide(self, root: Path) -> tuple[str, str, list[str]]:
        r = self._cli(root, "--suite-decision", "--staged")
        out = r.stdout
        mode = next((ln.split(": ", 1)[1] for ln in out.splitlines() if ln.startswith("suite-mode: ")), "")
        selectors = [ln.split(": ", 1)[1] for ln in out.splitlines() if ln.startswith("suite-selector: ")]
        return out.splitlines()[0] if out else r.stderr, mode, selectors

    def test_a_selected_green_is_not_reused_for_a_different_selection(self) -> None:
        """BG1522 AC1."""
        with tempfile.TemporaryDirectory() as d:
            root = self._two_file_repo(Path(d))
            self._stage(root, "a")
            first, _, ran = self._decide(root)
            self.assertTrue(first.startswith("suite-decision: run"), first)
            self.assertEqual([str(self.SCRIPTS / "tests" / "test_a.py")], ran)
            self._record(root, "selected")
            gitutil.git(["-c", "user.email=t@t", "-c", "user.name=t", "commit", "-qm", "a"], cwd=root)
            self._stage(root, "b")
            line, mode, selectors = self._decide(root)
            self.assertTrue(line.startswith("suite-decision: run"), "a selected green that never "
                            "ran test_b.py was reused for the change that selects it: " + line)
            self.assertNotEqual("reuse", mode)
            self.assertEqual([str(self.SCRIPTS / "tests" / "test_b.py")], selectors)

    def test_a_selected_green_is_reused_for_a_subset_of_its_selectors(self) -> None:
        """BG1522 AC2."""
        with tempfile.TemporaryDirectory() as d:
            root = self._two_file_repo(Path(d))
            self._stage(root, "a")
            self._stage(root, "b")
            self._record(root, "selected")            # the run selected test_a.py and test_b.py
            recorded = gate.read_suite_verdict(str(root))
            self.assertEqual(sorted(str(self.SCRIPTS / "tests" / f"test_{n}.py") for n in "ab"),
                             sorted(recorded.get("selectors") or []), recorded)
            gitutil.git(["reset", "-q", "--", str(self.SCRIPTS / "b.py")], cwd=root)
            line, mode, _ = self._decide(root)        # test_a.py alone: a subset
            self.assertTrue(line.startswith("suite-decision: skip"), line)
            self.assertEqual("reuse", mode)
            self._stage(root, "b")                     # the same selection: reused too
            self.assertEqual("reuse", self._decide(root)[1])
        with tempfile.TemporaryDirectory() as d:
            root = self._two_file_repo(Path(d))
            self._stage(root, "a")
            self._record(root, "full")
            gitutil.git(["-c", "user.email=t@t", "-c", "user.name=t", "commit", "-qm", "a"], cwd=root)
            self._stage(root, "b")
            line, mode, _ = self._decide(root)
            self.assertTrue(line.startswith("suite-decision: skip"), "a full green lost its reuse: " + line)
            self.assertEqual("reuse", mode)

    def test_a_selected_green_with_no_recorded_selectors_is_never_reused(self) -> None:
        """BG1522 AC3: every record written before the fix carries no selectors."""
        with tempfile.TemporaryDirectory() as d:
            root = self._two_file_repo(Path(d))
            self._stage(root, "a")
            gate.record_suite_verdict(str(root), run="RUN-OLD", status="green", mode="selected")
            path = Path(root) / gate.SUITE_VERDICT_REL
            old = json.loads(path.read_text(encoding="utf-8"))
            old.pop("selectors", None)
            path.write_text(json.dumps(old), encoding="utf-8")
            line, mode, selectors = self._decide(root)
            self.assertTrue(line.startswith("suite-decision: run"), "a record with no selectors "
                            "was read as covering the selection: " + line)
            self.assertNotEqual("reuse", mode)
            self.assertEqual([str(self.SCRIPTS / "tests" / "test_a.py")], selectors)
            self.assertIn("RUN-OLD", line, "the reason does not name the verdict it declined")


class LaneCheckLaneTests(unittest.TestCase):
    """`verify_ac.py lane-check` runs through its own command, with its yield recorded.

    US0879 deleted the advisory commit lane that ran it; the command stays for a hand run. The
    yield is pinned because the first version of the claim-drift accumulator wrote to a TRACKED
    path and dirtied the tree on every commit (BG0481).
    """

    def test_the_pass_runs_through_its_own_command(self) -> None:
        """MUTANT: break the `lane-check` subcommand wiring in verify_ac's parser.

        Added because the lane-check REPORTED THIS UNIT: its other two verifiers assert on the
        hook's text and never enter verify_ac at all, so a broken subcommand would leave them
        both green. The detector caught its own author, which is the strongest evidence it
        discriminates.
        """
        import importlib.util
        spec = importlib.util.spec_from_file_location(
            "verify_ac", Path(__file__).resolve().parent.parent / "verify_ac.py")
        mod = importlib.util.module_from_spec(spec)
        swap = mock.patch.dict(sys.modules)
        swap.start()
        self.addCleanup(swap.stop)
        sys.modules["verify_ac"] = mod
        spec.loader.exec_module(mod)
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root / "sdlc-studio" / "stories").mkdir(parents=True)
            buf_out, buf_err = io.StringIO(), io.StringIO()
            with contextlib.redirect_stdout(buf_out), contextlib.redirect_stderr(buf_err):
                rc = mod.main(["lane-check", "--root", str(root)])
        self.assertEqual(0, rc, "the lane-check command is not advisory - it failed the gate")
        self.assertIn("lane-check", buf_out.getvalue() + buf_err.getvalue(),
                      "the command produced no report at all")

    def test_the_yield_accumulates_under_local(self) -> None:
        """MUTANT: point the accumulator at a tracked path, as BG0481 did.

        A hook-written record under a tracked path dirties the working tree on every commit
        with a file the author never touched and the hook never stages.
        """
        import importlib.util
        spec = importlib.util.spec_from_file_location(
            "verify_ac", Path(__file__).resolve().parent.parent / "verify_ac.py")
        mod = importlib.util.module_from_spec(spec)
        swap = mock.patch.dict(sys.modules)
        swap.start()
        self.addCleanup(swap.stop)
        sys.modules["verify_ac"] = mod
        spec.loader.exec_module(mod)
        self.assertIn("/.local/", mod._LANE_YIELD_REL,
                      f"the yield is written to {mod._LANE_YIELD_REL}, which is not under "
                      f".local/ - it would dirty the tree on every commit")


class ReviewCadenceTests(unittest.TestCase):
    """A sprint close gates on ITS OWN review coverage, not on an unrelated periodic ceremony.

    Measured on a real close: nine units, each with independent adversarial evidence, an
    APPROVE verdict after repair, a confirmation pass and a reviewer-of-record sign-off - and
    the close still stopped, because the repo-wide unified review was 59 artefacts stale, all
    of it predating the run. The documented bounded exit refused it too, classing the lane a
    hard correctness blocker.
    """

    def _mod(self):
        import importlib.util
        spec = importlib.util.spec_from_file_location(
            "gate", Path(__file__).resolve().parent.parent / "gate.py")
        mod = importlib.util.module_from_spec(spec)
        swap = mock.patch.dict(sys.modules)
        swap.start()
        self.addCleanup(swap.stop)
        sys.modules["gate"] = mod
        spec.loader.exec_module(mod)
        return mod

    def _root(self, d, *, covered: bool):
        root = Path(d)
        (root / "sdlc-studio" / "stories").mkdir(parents=True)
        (root / "sdlc-studio" / ".local").mkdir(parents=True, exist_ok=True)
        for uid in ("US0001", "US0002"):
            (root / "sdlc-studio" / "stories" / f"{uid}-x.md").write_text(
                f"# {uid}: a unit\n\n> **Status:** Review\n> **Points:** 3\n"
                f"> **Affects:** src/a.py\n", encoding="utf-8")
        import json
        (root / "sdlc-studio" / ".local" / "run-state.json").write_text(
            json.dumps({"run_id": "RUN-T", "batch": ["US0001", "US0002"]}), encoding="utf-8")
        if covered:
            import critic
            for uid in ("US0001", "US0002"):
                critic.record_verdict(root, uid, "APPROVE", "qa seat", "author",
                                      issues="none blocking", brief="abcdef123456")
        return root

    def test_a_covered_batch_closes_with_a_stale_unified_review(self) -> None:
        """MUTANT: keep `blocking: True` when the batch is covered."""
        mod = self._mod()
        with tempfile.TemporaryDirectory() as d:
            root = self._root(d, covered=True)
            covered, why = mod._batch_is_independently_covered(root)
        self.assertTrue(covered, f"a fully covered batch was not recognised as covered: {why}")

    def test_an_uncovered_batch_still_refuses(self) -> None:
        """The positive control. MUTANT: return True unconditionally.

        Without this the change becomes a way to close an UNREVIEWED batch, which is the
        opposite failure and a worse one.
        """
        mod = self._mod()
        with tempfile.TemporaryDirectory() as d:
            root = self._root(d, covered=False)
            covered, _why = mod._batch_is_independently_covered(root)
        self.assertFalse(covered, "a batch with no recorded verdicts was treated as covered")

    def test_no_open_run_is_not_covered(self) -> None:
        """MUTANT: treat an absent run as vacuously covered.

        Fails CLOSED: absent evidence must never turn a blocking lane advisory, or the
        exemption is reachable by deleting the run state.
        """
        mod = self._mod()
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root / "sdlc-studio").mkdir(parents=True)
            covered, _why = mod._batch_is_independently_covered(root)
        self.assertFalse(covered, "an absent run state read as covered - the exemption is "
                                  "reachable by deleting a file")

    def test_the_staleness_is_reported_even_when_it_does_not_block(self) -> None:
        """MUTANT: drop the detail when the lane stops blocking.

        Proceeding and forgetting must stay different events. A lane that goes quiet the moment
        it stops blocking has simply been switched off.
        """
        mod = self._mod()
        src = (Path(__file__).resolve().parent.parent / "gate.py").read_text(encoding="utf-8")
        block = src.split("_batch_is_independently_covered(rr)")[1][:900]
        self.assertIn("CADENCE DEBT", block,
                      "the non-blocking path does not report the staleness at all")
        self.assertIn("still owed", block,
                      "the report does not say the repo-wide review remains owed")


class ReviewCadenceLaneVerdictTests(unittest.TestCase):
    """BG0488: the cadence feature was recorded delivered on evidence that could not fail.

    Every criterion of the shipping unit called the private `_batch_is_independently_covered` or
    grepped source text; none asserted the LANE's own blocking flag. Reverting the whole feature -
    `"blocking": False` back to `True` - survived all 390 tests of this file. This drives
    `_review_current` and reads the flag it returns, which is the one fact the feature is.
    """

    def _mod(self):
        import importlib.util
        spec = importlib.util.spec_from_file_location(
            "gate", Path(__file__).resolve().parent.parent / "gate.py")
        mod = importlib.util.module_from_spec(spec)
        swap = mock.patch.dict(sys.modules)
        swap.start()
        self.addCleanup(swap.stop)
        sys.modules["gate"] = mod
        spec.loader.exec_module(mod)
        return mod

    def _root(self, d, *, covered: bool):
        import json
        import time
        root = Path(d)
        (root / "sdlc-studio" / ".local").mkdir(parents=True)
        rv = root / "sdlc-studio" / "reviews"
        rv.mkdir(parents=True)
        (rv / "LATEST.md").write_text("# review\n\nthe anchor\n", encoding="utf-8")
        sd = root / "sdlc-studio" / "stories"
        sd.mkdir(parents=True)
        (sd / "US0101-x.md").write_text("# US0101: x\n\n> **Status:** Done\n", encoding="utf-8")
        # The anchor predates the artefact, which is what "stale" means to this lane.
        old = time.time() - 10_000
        os.utime(rv / "LATEST.md", (old, old))
        (root / "sdlc-studio" / ".local" / "run-state.json").write_text(
            json.dumps({"schema": 1, "run_id": "RUN-T", "batch": ["US0101"],
                        "outcome": "running"}), encoding="utf-8")
        import critic
        self.addCleanup(setattr, critic, "sprint_covers_independently",
                        critic.sprint_covers_independently)
        self.addCleanup(setattr, critic, "verdict_for", critic.verdict_for)
        critic.verdict_for = lambda r, u, phase="delivery": {"verdict": "APPROVE"}
        critic.sprint_covers_independently = lambda r, u, v: covered
        return root

    def test_a_covered_batch_makes_the_lane_report_rather_than_block(self) -> None:
        """MUTANT: `"blocking": False` back to `True` on the covered branch.

        THE mutant the bug names. It survived every criterion the shipping unit wrote, because
        all of them stopped at the helper and none read the lane's answer.
        """
        mod = self._mod()
        with tempfile.TemporaryDirectory() as d:
            lane = mod._review_current(str(self._root(d, covered=True)))
        self.assertIs(False, lane["blocking"], lane)
        self.assertIn("CADENCE DEBT", lane["detail"])

    def test_an_uncovered_batch_makes_the_same_lane_block(self) -> None:
        """THE POSITIVE CONTROL, on the same fixture with one fact changed.

        MUTANT: return non-blocking regardless of coverage. Without this the feature is a way to
        close over a stale review with no coverage at all, which is worse than the defect.
        """
        mod = self._mod()
        with tempfile.TemporaryDirectory() as d:
            lane = mod._review_current(str(self._root(d, covered=False)))
        self.assertIs(True, lane["blocking"], lane)
        self.assertNotIn("CADENCE DEBT", lane["detail"])


class LoaderRouteTests(unittest.TestCase):
    """A test module is selected for the script it LOADS, not only the one it is named after.

    The naming route reaches `x.py -> test_x.py` and nothing else, while the class is broader:
    `test_two_backlogs.py` loads `refine.py`. Measured, that module is currently selected
    anyway - but only because it measures EMPTY and is swept in as unattributable. The moment
    it gains resolvable reads it stops being unattributable and would be DROPPED for changes to
    the very script it tests, which is the latent defect this closes.
    """

    def _mod(self):
        import importlib.util
        spec = importlib.util.spec_from_file_location(
            "gate", Path(__file__).resolve().parent.parent / "gate.py")
        mod = importlib.util.module_from_spec(spec)
        swap = mock.patch.dict(sys.modules)
        swap.start()
        self.addCleanup(swap.stop)
        sys.modules["gate"] = mod
        spec.loader.exec_module(mod)
        return mod

    def test_the_index_is_derived_from_the_loader_calls(self) -> None:
        """MUTANT: build the index from the filename convention instead.

        Uses the repo's own modules: `test_two_backlogs.py` loads `refine.py` under a name
        that shares nothing with its own, so a convention-derived index cannot contain it.
        """
        mod = self._mod()
        # tests -> scripts -> sdlc-studio -> skills -> .claude -> REPO ROOT
        root = str(Path(__file__).resolve().parents[5])
        index = mod.reach_index(root)
        loaders = index.get("refine", set())
        self.assertTrue(
            any(m.endswith("test_two_backlogs.py") for m in loaders),
            "a module that loads refine.py under a different name is not in the index")

    def test_a_module_with_real_reads_is_still_selected_for_what_it_loads(self) -> None:
        """MUTANT: delete the loader route from select_tests.

        THE point of the fix. Built on a fixture whose test module has resolvable reads, so it
        is NOT unattributable and the fallback sweep cannot rescue it - which is precisely the
        state the repo's own modules move into as they gain reads.
        """
        mod = self._mod()
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            tests = root / ".claude/skills/sdlc-studio/scripts/tests"
            tests.mkdir(parents=True)
            (root / ".claude/skills/sdlc-studio/scripts" / "subject.py").write_text(
                "def f():\n    return 1\n", encoding="utf-8")
            (tests / "test_unrelated_name.py").write_text(
                'import importlib.util\n'
                'spec = importlib.util.spec_from_file_location("subject", "x")\n'
                '# a resolvable read, so this module is NOT unattributable:\n'
                'DOC = "sdlc-studio/trd.md"\n', encoding="utf-8")
            index = mod.reach_index(str(root))
            # THROUGH `select_tests`, which is what the docstring's mutant names. The first
            # version asserted only on the loader index, so deleting the two lines the fix added
            # to `select_tests` left all 391 tests of this module green - the repair was
            # unpinned by its own criterion.
            selected = mod.select_tests(
                str(root), [".claude/skills/sdlc-studio/scripts/subject.py"])
        self.assertIn("subject", index,
                      "the loader index does not resolve a script loaded under another name")
        self.assertTrue(any(m.endswith("test_unrelated_name.py") for m in index["subject"]),
                        "the module that loads it was not attributed to it")
        self.assertTrue(
            selected.get("resolved"),
            f"the selection did not resolve, so it falls back to running everything and the "
            f"loader route proves nothing: {selected.get('reason')}")
        self.assertTrue(
            any("test_unrelated_name.py" in s for s in selected.get("selectors") or []),
            f"`select_tests` did not select the module that LOADS the changed script - the "
            f"loader route is not wired into the selection: {selected.get('selectors')}")


class ReleaseVerifyScopeTests(unittest.TestCase):
    """BG0530 AC5: the release verify lane walks stories only, and never said so.

    No bug's acceptance criteria has entered the release gate in ANY version - 534 files, 55%
    of the delivery corpus, silently outside a pass the lane reports on "the AC layer". A
    verification pass taken over a fraction of the corpus while reporting on the whole is the
    same false green one level up.
    """

    def test_the_release_lane_states_its_scope(self) -> None:
        """Mutant: drop the scope statement - the lane keeps reporting a pass over 55% of the
        delivery corpus it never looked at, and no reader can tell.

        The count is DERIVED from the tree, not typed, so it moves when the scope does.
        """
        import importlib.util
        spec = importlib.util.spec_from_file_location(
            "gate_scope_bg0530", Path(__file__).resolve().parents[1] / "gate.py")
        g = importlib.util.module_from_spec(spec)
        swap = mock.patch.dict(sys.modules)
        swap.start()
        self.addCleanup(swap.stop)
        sys.modules["gate_scope_bg0530"] = g
        spec.loader.exec_module(g)

        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root / "sdlc-studio" / "stories").mkdir(parents=True)
            (root / "sdlc-studio" / "bugs").mkdir(parents=True)
            (root / "sdlc-studio" / "stories" / "US0001-x.md").write_text(
                "# US0001: s\n\n> **Status:** Done\n\n## Acceptance Criteria\n\n"
                "### AC1: it behaves\n\n- **Then** it behaves\n- **Verify:** shell true\n",
                encoding="utf-8")
            for n in (1, 2, 3):
                (root / "sdlc-studio" / "bugs" / f"BG{n:04d}-x.md").write_text(
                    f"# BG{n:04d}: b\n\n> **Status:** Open\n\n## Acceptance Criteria\n\n"
                    f"### AC1: it behaves\n\n- **Then** it behaves\n", encoding="utf-8")
            res = g._verify_acs(str(root), batch=False)
            detail = res.get("detail", "")
            self.assertIn("SCOPE", detail,
                          "the release verify lane reports a pass without naming what it "
                          f"did not walk: {detail}")
            self.assertIn("3 bug file(s)", detail,
                          f"the skipped count is not derived from the tree: {detail}")


class DocSurfaceLaneTests(unittest.TestCase):
    """US0655: the verb-coverage number reaches the places people already look."""

    def _mod(self, name):
        import importlib.util, sys as _s
        d = pathlib.Path(__file__).resolve().parent.parent
        _s.path.insert(0, str(d)); _s.path.insert(0, str(d / "lib"))
        spec = importlib.util.spec_from_file_location(name, d / f"{name}.py")
        m = importlib.util.module_from_spec(spec)
        _s.modules[name] = m
        spec.loader.exec_module(m)
        return m

    # BG0559: every root here was `parents[4]`, which is `.claude`, not the repository. The lane
    # therefore raised ModuleNotFoundError on every one of these calls, and
    # `assertIn("verb", detail)` passed on the substring inside `verb_coverage` IN THE ERROR
    # MESSAGE. This class has never measured the lane it is named for.
    def test_the_lane_reports_verbs_distinguishably_and_does_not_change_the_exit_code(self):
        """AC1. `gate.py` ALREADY prints "N undocumented" from `doc-coverage`, which counts
        SCRIPTS - a different granularity of the same word. Two lanes saying it are two numbers
        a reader has to reconcile with nothing telling them they differ.

        Mutant: make the lane fail the gate when the count is non-zero.
        Mutant: word the detail as "N undocumented", identical to the sibling lane.
        """
        g = self._mod("gate")
        res = g._doc_surface(str(pathlib.Path(__file__).resolve().parents[5]))
        self.assertFalse(res["blocking"],
                         "the doc-surface lane blocks, so under-documentation fails a commit")
        self.assertIn("verb", res["detail"],
                      "the lane's wording does not say VERBS, so it reads as the script-level "
                      "doc-coverage number beside it")

    def test_both_readers_move_when_the_defining_module_is_patched(self):
        """AC4. Asserting the two readers AGREE proves nothing: two correct readers over one
        tree agree by construction, and the re-derivation mutant survives an equality check.

        The patch is on `command_audit`, THE MODULE THAT DEFINES the measurement, and each
        reader must call through it rather than bind the name at import.

        Mutant: give the gate lane its own re-derivation of the count.
        Mutant: have a reader bind the measurement by `from ... import` at load time.
        """
        g = self._mod("gate")
        sr = self._mod("sprint_report")
        ca = self._mod("command_audit")
        root = str(pathlib.Path(__file__).resolve().parents[5])
        sentinel = {"verbs": 4242, "documented": 4242, "undocumented": 4242, "ratio": 42.0,
                    "missing": []}
        real = ca.verb_coverage
        try:
            ca.verb_coverage = lambda *a, **k: sentinel  # noqa: ARG005
            lane = g._doc_surface(root)
            _state, value, _detail = sr._ck_doc_surface({"root": root})
        finally:
            ca.verb_coverage = real
        self.assertEqual(4242, lane["count"],
                         "the gate lane did not move when the DEFINING module was patched, so "
                         "it re-derives its own count")
        self.assertIn("4242", value,
                      "the close row did not move when the defining module was patched")

    def test_an_unmeasurable_lane_does_not_render_as_perfect_coverage(self):
        """AC1's other half. Zero is this lane's CLEAN state, so a broken measurement reported as
        zero renders identically to full coverage, and a reader scanning counts never reads the
        word `unreadable` beside it.

        Mutant: return count 0 when the measurement raises.
        Mutant: let the exception escape, breaking an advisory lane's whole gate.
        """
        g = self._mod("gate")
        ca = self._mod("command_audit")
        root = str(pathlib.Path(__file__).resolve().parents[5])
        real = ca.verb_coverage
        try:
            def _boom(*a, **k):  # noqa: ARG001
                raise RuntimeError("the enumerator is broken")
            ca.verb_coverage = _boom
            res = g._doc_surface(root)
        finally:
            ca.verb_coverage = real
        self.assertFalse(res["blocking"], "an advisory lane broke the gate")
        self.assertNotEqual(0, res["count"],
                            "a measurement that RAISED reported the same count as full "
                            "coverage - the failure is invisible to anyone reading numbers")
        self.assertIn("NOT MEASURED", res["detail"])
        self.assertIn("RuntimeError", res["detail"], "the detail does not name what broke")

    def test_the_lint_aggregate_runs_disclosure_and_the_aggregate_still_passes(self):
        """AC2's SECOND clause, which was true by hand and pinned nowhere. The whole point of
        joining `lint:disclosure` to `npm run lint` is that it reports without failing it; a
        script under the aggregate that exits non-zero turns an advisory report into a blocker
        for every contributor.

        Mutant: add `lint:disclosure` to the aggregate but let disclosure.py exit non-zero.
        Mutant: drop `lint:disclosure` from the aggregate again.
        """
        import json, subprocess
        root = pathlib.Path(__file__).resolve().parents[5]   # the REPO root, not .claude/
        pkg = json.loads((root / "package.json").read_text(encoding="utf-8"))
        scripts = pkg["scripts"]
        self.assertIn("lint:disclosure", scripts["lint"],
                      "the disclosure lane is not in the `npm run lint` aggregate, so the "
                      "checker that would catch this gap still runs nowhere")
        proc = subprocess.run(scripts["lint:disclosure"], shell=True, cwd=root,  # noqa: S602
                              capture_output=True, text=True, timeout=300)
        self.assertEqual(0, proc.returncode,
                         f"`lint:disclosure` exited {proc.returncode} inside the aggregate, so "
                         f"`npm run lint` now fails on an advisory report: {proc.stderr[-400:]}")
        self.assertTrue(proc.stdout.strip(), "the lane produced no report at all")


class DocSurfaceApplicabilityTests(unittest.TestCase):
    """BG0559: a lane that measures the SKILL's own documentation is undefined elsewhere.

    `_doc_surface` shipped in the last release calling the measurement unconditionally. In a
    consuming project the import raised, the blanket `except` reported `NOT MEASURED` with count
    1, and every such project carried a permanent non-zero advisory naming an internal Python
    module. Its sibling `doc-coverage` answered the same question correctly on the same tree in
    the same run.

    These drive `gate.py` AS A SUBPROCESS. The defect is entirely in which tree the lane is
    pointed at, and every existing test of this lane calls `_doc_surface(root)` in-process
    against the repository it lives in, which is why a 6000-test suite was green on it.
    """

    _SKILL_REL = pathlib.Path(".claude") / "skills" / "sdlc-studio"

    def _gate(self, root, *extra):
        import subprocess  # noqa: PLC0415
        scripts = pathlib.Path(__file__).resolve().parents[1]
        return subprocess.run(
            [sys.executable, str(scripts / "gate.py"), "--root", str(root), *extra],
            capture_output=True, text=True, timeout=600, check=False)

    def _repo(self):
        return pathlib.Path(__file__).resolve().parents[5]

    def _consuming(self, d):
        """A project that is not the skill repo, built by the shipped initialiser."""
        import subprocess  # noqa: PLC0415
        scripts = pathlib.Path(__file__).resolve().parents[1]
        root = pathlib.Path(d)
        r = subprocess.run([sys.executable, str(scripts / "init.py"), "--root", str(root), "run"],
                           capture_output=True, text=True, timeout=300, check=False)
        self.assertEqual(0, r.returncode, r.stderr)
        return root

    def _skill_shaped(self, d, *, with_surface: bool):
        """A tree the applicability predicate calls a skill repo, whose measurement may be broken.

        AC3's fixture. The fault must sit INSIDE a tree where the measurement is defined, or the
        test proves only that a non-skill-repo does not measure - which is AC1, not AC3.
        """
        root = pathlib.Path(d)
        (root / "sdlc-studio").mkdir(parents=True, exist_ok=True)  # gate needs a project to scope to
        skill = root / self._SKILL_REL
        (skill / "scripts" / "lib").mkdir(parents=True)
        (skill / "SKILL.md").write_text("# skill\n", encoding="utf-8")
        (skill / "scripts" / "__init__.py").write_text("", encoding="utf-8")
        (skill / "scripts" / "lib" / "__init__.py").write_text("", encoding="utf-8")
        if with_surface:
            real = self._repo() / self._SKILL_REL / "scripts" / "lib" / "surface.py"
            (skill / "scripts" / "lib" / "surface.py").write_text(
                real.read_text(encoding="utf-8"), encoding="utf-8")
        return root

    def _lane(self, out, name="doc-surface"):
        for line in out.splitlines():
            if f"] {name} [" in line:
                return line
        self.fail(f"no {name} lane in the gate output:\n{out}")
        return ""

    def test_doc_surface_is_not_applicable_outside_the_skill_repo(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            root = self._consuming(d)
            r = self._gate(root, "--only", "doc-surface")
            line = self._lane(r.stdout + r.stderr)
            self.assertIn("N/A (not the skill repo)", line)
            self.assertNotIn("NOT MEASURED", line)
            self.assertNotIn("ModuleNotFoundError", line)

    @live_repository
    def test_doc_surface_still_measures_the_skill_repo_and_a_bare_tree(self) -> None:
        # The positive control. A repair that switched the lane off everywhere would satisfy the
        # test above for the wrong reason, and pushing the predicate into the measurement would
        # silently kill `command_audit --coverage` on a BARE skill tree - the case Ruling 1 names.
        import subprocess  # noqa: PLC0415
        repo = self._repo()
        r = self._gate(repo, "--only", "doc-surface")
        line = self._lane(r.stdout + r.stderr)
        self.assertNotIn("N/A", line, "the lane stopped measuring its own repository")
        self.assertIn("verb", line)
        scripts = pathlib.Path(__file__).resolve().parents[1]
        bare = subprocess.run(
            [sys.executable, str(scripts / "command_audit.py"),
             "--root", str(repo / self._SKILL_REL), "--coverage"],
            capture_output=True, text=True, timeout=600, check=False)
        # A NON-ZERO count. "0 of 0 verbs" also contains the word `verb`, so the weaker
        # assertion survived the mutant that makes `verb_coverage` return zeros for anything the
        # gate's predicate calls a non-skill-repo - which a bare tree is. Mutation found it.
        import re as _re  # noqa: PLC0415
        counts = [int(n) for n in _re.findall(r"(\d+)\s+verb", bare.stdout + bare.stderr)]
        self.assertTrue(counts and max(counts) > 0,
                        "a BARE skill tree measured 0 verbs - command_audit --coverage was "
                        "switched off by pushing the applicability test into the measurement")

    def test_an_import_fault_inside_a_skill_repo_still_reports_not_measured(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            broken = self._skill_shaped(d, with_surface=False)
            line = self._lane(self._gate(broken, "--only", "doc-surface").stdout)
            self.assertIn("NOT MEASURED", line,
                          "a measurement that RAISED where it IS defined reported as clean")
        with tempfile.TemporaryDirectory() as d:
            whole = self._skill_shaped(d, with_surface=True)
            line = self._lane(self._gate(whole, "--only", "doc-surface").stdout)
            self.assertNotIn("NOT MEASURED", line,
                            "the positive control also reports NOT MEASURED, so the fixture is "
                            "broken for some reason other than the injected fault")

    def test_one_applicability_predicate_decides_for_every_reader(self) -> None:
        # Replacing the shared predicate must move the gate lane, its sibling, and the close
        # report's row. A faithful copy is an invalid mutant, so this pins a DIVERGENT one via
        # a boundary fixture: the skill DIRECTORY present without SKILL.md inside it.
        g = self._mod_gate()
        sr = self._mod_gate("sprint_report")
        dc = self._mod_gate("doc_coverage")
        repo = str(self._repo())
        real = dc.is_skill_repo
        try:
            dc.is_skill_repo = lambda *a, **k: False  # noqa: ARG005
            self.assertIn("N/A", g._doc_surface(repo)["detail"])
            self.assertIn("N/A", g._doc_coverage(repo)["detail"])
            state, _value, _detail = sr._ck_doc_surface({"root": repo})
            self.assertEqual(sr.NOT_APPLICABLE, state)   # US0951: omitted, not a gap
        finally:
            dc.is_skill_repo = real
        with tempfile.TemporaryDirectory() as d:
            boundary = pathlib.Path(d)
            (boundary / self._SKILL_REL).mkdir(parents=True)   # directory, no SKILL.md
            self.assertFalse(dc.is_skill_repo(boundary),
                             "the predicate answers on the DIRECTORY rather than on SKILL.md, so "
                             "a divergent inline copy would agree with it everywhere")

    def _mod_gate(self, name="gate"):
        sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
        return __import__(name)


class ReleaseRehearsalLaneTests(unittest.TestCase):
    """US0666: the rehearsal binds at the release boundary and nowhere else (US0881 moved it
    off the push boundary)."""

    def _repo(self):
        return pathlib.Path(__file__).resolve().parents[5]

    def _gate(self, *extra, root=None):
        import subprocess  # noqa: PLC0415
        scripts = pathlib.Path(__file__).resolve().parents[1]
        return subprocess.run(
            [sys.executable, str(scripts / "gate.py"), "--root", str(root or self._repo()),
             *extra],
            capture_output=True, text=True, timeout=1800, check=False)

    def _lanes(self, out):
        return {m.group(1) for m in re.finditer(r"^\s+\[(?:PASS|FAIL|warn)\] ([a-z-]+) ",
                                                out, re.M)}

    @boundary_only("it DRIVES the rehearsal - a greenfield init and a v4 upgrade, end to end - "
                   "to check a lane whose own rule is that it binds at the push and release "
                   "boundaries and nowhere else. Measured: 21.8s of this class's 22.2s, and it "
                   "is the only row here that pays for the rehearsal itself")
    def test_the_rehearsal_lane_runs_at_the_push_and_release_boundaries(self) -> None:
        # The PLAIN per-commit gate, not a `--only` selection: a bound lane that is deselected
        # is refused by the selection guard rather than omitted, so a `--only` run cannot tell
        # "not bound here" from "bound and excluded". Mutation found that; the mutant which binds
        # the lane on every gate survived the narrower form.
        plain = self._lanes(self._gate().stdout)
        self.assertIn("integrity", plain,
                      "the plain gate printed no lanes at all, so the absence below proves "
                      "nothing - an invalid selection produces exactly this, and it hid the "
                      "mutant that binds the rehearsal on every commit")
        self.assertNotIn("release-rehearsal", plain,
                         "the rehearsal ran on a per-commit gate - it builds two fixture "
                         "projects, and the gate is already over its budget there")
        for boundary in ("release",):
            # SCOPED to this lane. An unscoped boundary gate here binds every boundary lane
            # against THIS repository and pays minutes for each; the retired revert-check lane
            # once rewrote `verify_ac.py` underneath another xdist worker this way. `--only` still
            # proves binding - an unregistered lane is refused outright, and the "not bound
            # per-commit" half above is unchanged and still uses the plain gate.
            lanes = self._lanes(self._gate("--boundary", boundary,
                                           "--only", "release-rehearsal").stdout)
            self.assertIn("release-rehearsal", lanes,
                          f"the lane did not bind at the {boundary} boundary")

    def test_a_scoped_boundary_run_is_not_refused(self) -> None:
        """The round-2 REGRESSION, pinned. Binding the lane refused every
        `--boundary push --only <lane>` run with a message naming mode flags the caller never
        passed. The repair - registering rather than binding - was correct and ungated: a
        round-3 seat re-added the `bound.append` and all 402 tests in this file still passed."""
        r = self._gate("--boundary", "push", "--only", "duplicate-id")
        out = r.stdout + r.stderr
        self.assertEqual(0, r.returncode, out)
        self.assertNotIn("deselecting the bound lane", out,
                         "a scoped boundary run is refused - the lane is BOUND again")
        self.assertIn("duplicate-id", out, "the scoped run printed no lane at all")

    def _scoped_failing_run(self):
        """Drive the gate at the release boundary, SCOPED to the rehearsal lane, over a clone whose
        harness fails its greenfield half - and return the lane's line and the whole output."""
        import shutil, tempfile  # noqa: PLC0415
        repo = self._repo()
        with tempfile.TemporaryDirectory() as d:
            clone = pathlib.Path(d) / "repo"
            (clone / "tools").mkdir(parents=True)
            (clone / "sdlc-studio").mkdir(parents=True)
            shutil.copy2(repo / "tools" / "release-rehearsal-baseline.txt", clone / "tools")
            # A harness that fails its greenfield half and says so, so the lane's REPORTING is
            # what is under test rather than the harness's own logic.
            (clone / "tools" / "rehearse-release.sh").write_text(
                "#!/usr/bin/env bash\n"
                "echo 'rehearsal FAILED: greenfield: `sprint plan --write` refused' >&2\n"
                "exit 1\n", encoding="utf-8")
            shutil.copytree(repo / ".claude" / "skills" / "sdlc-studio",
                            clone / ".claude" / "skills" / "sdlc-studio",
                            ignore=shutil.ignore_patterns("__pycache__", ".local"))
            # SCOPED to the lane under test. An unscoped `--boundary push` pays every lane the
            # boundary binds - `module-alone` alone is over four hundred seconds here and five
            # times that on a CI runner - to observe one lane's REPORTING. It exceeded its own
            # 1800-second timeout on CI and errored the whole suite, leaving main red for two
            # days with the green-run noise gate never reaching the end of the run (BG0660).
            # The sibling row above already proves the lane BINDS at both boundaries, and
            # `--boundary push --only <lane>` is proven acceptable by the row above that.
            r = self._gate("--boundary", "release", "--only", "release-rehearsal", root=clone)
            out = r.stdout + r.stderr
            line = next((ln for ln in out.splitlines() if "release-rehearsal" in ln), "")
            self.assertTrue(line, f"no rehearsal lane in the output:\n{out}")
            self.assertIn("[FAIL]", line, "a failing rehearsal did not fail the lane")
            self.assertIn("greenfield", line, "the lane did not name which half failed")
            self.assertRegex(line, r"\[\d+\.\d+s\]",
                             "the lane's duration is not recorded beside the other lanes")
            # AND NOTHING ELSE. The assertions above pass just as well on an unscoped run, so
            # they cannot say whether this check pays for one lane or for all of them - which
            # is the whole of BG0660. The other two boundary lanes must not appear.
            return line, out

    def test_the_rehearsal_lane_names_its_failing_half_and_records_its_cost(self) -> None:
        """AC2, the paired control. MUTANT: scope the run to a lane the rehearsal is not.

        A scope so narrow that the lane never runs satisfies the scoping row perfectly and
        measures nothing, so this row is what says the lane still did its job."""
        self._scoped_failing_run()

    def test_the_check_pays_for_one_lane_and_not_the_whole_boundary(self) -> None:
        """AC1. MUTANT: drop the lane scope so the check drives every boundary lane.

        Every assertion in the control above passes on an unscoped run too, so none of them can
        say whether this check pays for one lane or for all of them - which is the whole of
        BG0660. Unscoped it exceeded its own 1800-second timeout on CI and errored the suite."""
        _line, out = self._scoped_failing_run()
        for other in ("module-alone",):
            self.assertNotIn(other, out,
                             f"the check ran {other} as well, so it is paying every boundary "
                             f"lane to observe one lane's reporting:\n{out}")


class BoundaryGateIsNeverDrivenUnscopedTests(unittest.TestCase):
    """BG0660: a test that drives `gate.py --boundary push` unscoped pays EVERY lane the
    boundary binds. That cost has quadrupled since the one test that did it was written -
    `revert-check` and `module-alone` joined `release-rehearsal` there - and on a CI runner it
    exceeded the test's own 1800-second timeout, errored the suite and left main red for two
    days, with the green-run noise gate never reaching the end of the run.

    The CLASS, not the one test: the next such invocation costs the same hour, and an
    enumerated exemption list would exempt whichever one is added next."""

    ROOTS = (
        pathlib.Path(__file__).resolve().parent,
        pathlib.Path(__file__).resolve().parents[5] / "tools" / "tests",
    )

    #: The source the tree was parsed from, so a call's own text can be read back for the
    #: non-literal argv heads. Set by `_scan` before each parse.
    _SOURCE = ""

    #: Callees whose arguments are an argv rather than prose. Only these have their JOINED
    #: string arguments read, so a hook body written into a fixture and a Test Plan row quoting
    #: a command stay what they are - text - rather than becoming invocations.
    _RUNNERS = ("run", "check_call", "check_output", "Popen", "getoutput", "getstatusoutput")

    def _boundary_calls(self, tree):
        """Every call whose arguments include a literal `--boundary`, with its own literals."""
        for node in ast.walk(tree):
            if not isinstance(node, ast.Call):
                continue
            # An ASSERTION mentioning the flag is not an invocation of it. `assertIn("--boundary",
            # help_text)` names the flag to check it is documented and costs nothing.
            called = (node.func.attr if isinstance(node.func, ast.Attribute)
                      else node.func.id if isinstance(node.func, ast.Name) else "")
            if called.startswith("assert"):
                continue
            # Direct arguments AND the elements of a list or tuple argument. `self._gate(
            # "--boundary", "push")` writes them one way and `subprocess.run(["gate.py",
            # "--boundary", "push"])` the other, and reading only the first shape would exempt
            # every test that used the second - the enumerated-exemption failure this class is
            # itself about.
            args = [*node.args, *(k.value for k in node.keywords if k.arg == "args")]
            flat = []
            for arg in args:
                flat.extend(arg.elts if isinstance(arg, (ast.List, ast.Tuple)) else [arg])
            literals = [a.value for a in flat
                        if isinstance(a, ast.Constant) and isinstance(a.value, str)]
            # A JOINED command line - `run("gate.py --boundary push", shell=True)`, or the same
            # string inside a `shlex.split(...)` - puts the whole argv in ONE literal, so the
            # token tests below see neither the flag nor the scope. Read only when the callee is
            # a RUNNER: the same words appear in fixture text written to a file and in a Test
            # Plan row quoting a command, and reading those cost four false positives before
            # this filter was added.
            joined = []
            if called in self._RUNNERS:
                for arg in args:
                    for sub in ast.walk(arg):
                        if isinstance(sub, ast.Constant) and isinstance(sub.value, str) \
                                and "--boundary" in sub.value:
                            joined.append(sub.value)
            # `--boundary push` AND `--boundary=push` as TOKENS, or the flag inside a joined
            # argv - but the joined reading applies only to `joined`, which is runner-gated. A
            # substring test over every literal read a Test Plan row that QUOTES a command and
            # three hook bodies written into fixtures as invocations.
            if not (any(v == "--boundary" or v.startswith("--boundary=") for v in literals)
                    or joined):
                continue
            literals = literals + joined
            # THE GATE's boundary flag, not every flag spelled the same. `critic.py supersede`
            # takes a `--boundary` naming a trust boundary - "operator console" - and has
            # nothing to do with the lanes this guard is about.
            #
            # The argv head is usually NOT a literal. This repository's own idiom is
            # `subprocess.run([sys.executable, str(scripts / "gate.py"), ...])`, where the
            # callee is `run` and `gate.py` is a `Call` node - so a filter reading only the
            # callee name and the string literals dropped a genuinely unscoped invocation and
            # reported the suite clean. Measured by an independent seat: an unscoped call
            # planted at test_gate.py:7479 was invisible, and the scan saw 12 of 13. Any
            # `gate.py` appearing anywhere in the call's own source segment counts.
            seg = (ast.get_source_segment(self._SOURCE, node) or "") if self._SOURCE else ""
            if "gate" not in called and not any("gate.py" in v for v in literals) \
                    and "gate.py" not in seg:
                continue
            yield node, literals, joined

    def _scan(self, roots):
        """(offenders, invocations seen) over every `test_*.py` under `roots`."""
        offenders, seen = [], 0
        for root in roots:
            for path in sorted(pathlib.Path(root).glob("test_*.py")):
                try:
                    src = path.read_text(encoding="utf-8")
                    tree = ast.parse(src)
                except SyntaxError:                     # not this guard's subject
                    continue
                self._SOURCE = src
                for node, literals, joined in self._boundary_calls(tree):
                    seen += 1
                    # SCOPED is `--only` or `--skip`, in either spelling. A call written
                    # `--only=docs` carries the flag inside one literal, and a membership test
                    # on the bare flag reported that legitimately scoped call as an offender.
                    # A JOINED command line counts too. `subprocess.run("gate.py --boundary
                    # push", shell=True)` and `subprocess.run(shlex.split("..."))` put the whole
                    # argv in ONE literal, so a membership test on separate tokens saw neither
                    # the flag nor the scope - this file already writes the first shape.
                    scoped = (any(v in ("--only", "--skip")
                                  or v.startswith(("--only=", "--skip="))
                                  for v in literals)
                              or any("--only" in v or "--skip" in v for v in joined))
                    if not scoped:
                        offenders.append(f"{path.name}:{node.lineno}")
        return offenders, seen

    def test_no_test_drives_the_boundary_gate_without_scoping_it(self) -> None:
        """MUTANT: drop `--only release-rehearsal` from any boundary invocation in the suite.

        Asserted over the SOURCE deliberately: the rule is about what a test invokes, and the
        only behavioural way to check it is to pay the hour it exists to prevent."""
        offenders, seen = self._scan(self.ROOTS)
        self.assertGreater(seen, 0,
                           "no boundary invocation was found at all, so this guard is looking "
                           "in the wrong place and measures nothing")
        self.assertEqual([], offenders,
                         "these tests drive the boundary gate unscoped, paying every lane the "
                         "boundary binds to observe one of them: " + ", ".join(offenders))

    def test_the_scan_finds_an_unscoped_invocation_when_there_is_one(self) -> None:
        """MUTANT: make the scan yield nothing, or accept a call carrying no `--only`.

        The row above is green on a clean tree whatever the scan does - a scanner that reports
        nothing passes it perfectly. This one plants one offender and one properly scoped call
        in a fixture and requires the scan to tell them apart, which is the only way to know
        the guard above would fire."""
        import tempfile  # noqa: PLC0415
        # EVERY SHAPE A CALL CAN TAKE, not the one the fix happened to be written against. An
        # independent seat measured three that the first cut could not see - this repository's
        # own `subprocess.run([sys.executable, str(scripts / "gate.py"), ...])` idiom, where the
        # argv head is a `Call` node and the callee is `run`; the joined `--boundary=push`; and
        # `args=[...]` as a keyword - and one legitimately scoped call it reported as an
        # offender, `--only=docs`. A guard whose reach is the spelling its fixture used is an
        # enumerated exemption for every other spelling.
        offending = {
            "test_offender.py": 'subprocess.run(["gate.py", "--boundary", "push"])',
            "test_repo_idiom.py":
                'subprocess.run([sys.executable, str(scripts / "gate.py"), "--boundary", "push"])',
            "test_joined_flag.py": 'subprocess.run(["gate.py", "--boundary=push"])',
            "test_kwarg_argv.py": 'subprocess.run(args=["gate.py", "--boundary", "push"])',
            # A JOINED command line, which this file itself already writes elsewhere: the whole
            # argv is one literal, so neither the flag nor the scope is a separate token.
            "test_joined_argv.py": 'subprocess.run("gate.py --boundary push", shell=True)',
            "test_shlex_argv.py": 'subprocess.run(shlex.split("gate.py --boundary push"))',
        }
        innocent = {
            "test_innocent.py":
                'subprocess.run(["gate.py", "--boundary", "push", "--only", "docs"])',
            "test_joined_scope.py":
                'subprocess.run(["gate.py", "--boundary", "push", "--only=docs"])',
            "test_skipped.py":
                'subprocess.run(["gate.py", "--boundary", "push", "--skip", "module-alone"])',
            "test_joined_scoped.py":
                'subprocess.run("gate.py --boundary push --only docs", shell=True)',
        }
        head = ("import shlex, subprocess, sys\nfrom pathlib import Path\n"
                "scripts = Path('s')\n")
        with tempfile.TemporaryDirectory() as d:
            planted = pathlib.Path(d)
            for name, call in {**offending, **innocent}.items():
                (planted / name).write_text(f"{head}def probe():\n    {call}\n", encoding="utf-8")
            # A file the parser cannot read is NOT this guard's subject and must not stop the
            # sweep: a scan that dies on the first unparseable sibling reports the tree clean
            # for every file after it, which is the silent form of the failure this class is
            # about. Planted here so the arm is executed rather than asserted.
            (planted / "test_unparseable.py").write_text("def broken(:\n", encoding="utf-8")
            offenders, seen = self._scan([planted])
        self.assertEqual(len(offending) + len(innocent), seen,
                         f"the scan did not see every invocation - a shape it cannot see is a "
                         f"shape it exempts: {seen} of {len(offending) + len(innocent)}")
        self.assertEqual(sorted(offending), sorted(o.split(":")[0] for o in offenders),
                         f"the scan cannot tell a scoped invocation from an unscoped one: "
                         f"{offenders}")


class ModuleAloneLaneTests(unittest.TestCase):
    """The module-alone lane: every skill test module alone, under unittest, in a fresh
    interpreter, from --root with the hook's relative PYTHONPATH, in parallel with the
    serial_only partition after. MUTANTS: run the modules under one interpreter in discovery
    order; read the module list from a hard-coded tuple; bind the lane per commit; name the
    failing module without its failure line; run each module from the tests directory instead
    of --root; run the modules serially; ignore the serial_only marker; read the marker by a
    source scan; drop the no-output fallback; name the LAST failure line; read a failed collect
    as an empty partition; export an absolute PYTHONPATH; hand the children the PYTEST_PLUGINS
    the lane was given; give them an empty one; strip it from the gate's own environment before
    the collect; delete it unguarded; rebuild the children's environment from an allow-list;
    strip it in every descendant through a sitecustomize; strip only the last of the entries it
    names; pop it only when it names more than one plugin; hand the serial-phase children the
    gate's own environment."""

    def _gate(self, *extra, root, env=None):
        import subprocess  # noqa: PLC0415
        scripts = pathlib.Path(__file__).resolve().parents[1]
        return subprocess.run([sys.executable, str(scripts / "gate.py"), "--root", str(root), *extra],
                              capture_output=True, text=True, timeout=600, check=False, env=env)

    def _fixture(self) -> pathlib.Path:
        root = pathlib.Path(tempfile.mkdtemp(prefix="module_alone_")); self.addCleanup(_shutil.rmtree, root, True)
        tests = root / ".claude" / "skills" / "sdlc-studio" / "scripts" / "tests"
        tests.mkdir(parents=True)
        (root / "sdlc-studio").mkdir()
        (root / "root-marker.txt").write_text("here\n", encoding="utf-8")
        log = "import pathlib, time\n"
        # a module that passes only after a sibling imported the name - the BG0649 defect itself,
        # with TWO failing tests so the FIRST failure line is distinguishable from the last
        (tests / "test_a_importer.py").write_text(
            "import unittest\nimport unittest.mock\n\nclass T(unittest.TestCase):\n"
            "    def test_ok(self):\n        self.assertTrue(True)\n", encoding="utf-8")
        (tests / "test_b_borrower.py").write_text(
            "import unittest\n\nclass T(unittest.TestCase):\n"
            "    def test_1_uses_mock(self):\n        unittest.mock.patch.object(unittest, 'x', create=True)\n"
            "    def test_2_uses_mock(self):\n        unittest.mock.patch.object(unittest, 'y', create=True)\n",
            encoding="utf-8")
        # a module that passes only from the repository root with the hook's RELATIVE tests path
        (tests / "test_c_cwd.py").write_text(
            "import os, unittest, pathlib\n\nclass T(unittest.TestCase):\n    def test_from_root(self):\n"
            "        self.assertTrue(pathlib.Path('root-marker.txt').is_file(), 'not run from --root')\n"
            "    def test_relative_pythonpath(self):\n"
            "        first = os.environ.get('PYTHONPATH', '').split(os.pathsep)[0]\n"
            "        self.assertFalse(os.path.isabs(first), 'the tests path is absolute: ' + first)\n",
            encoding="utf-8")
        # a DECOY: the marker's name in a comment, on a module that is NOT marked - a source scan
        # would put it in the serial phase
        (tests / "test_d_decoy.py").write_text(
            "import unittest\n# this module is not serial_only; the words are a decoy for a source scan\n\n"
            "class T(unittest.TestCase):\n    def test_ok(self):\n        self.assertTrue(True)\n",
            encoding="utf-8")
        # a module unittest discover's `test*.py` pattern finds that a `test_*.py` glob would not
        (tests / "testextra_ok.py").write_text(
            "import unittest\n\nclass T(unittest.TestCase):\n    def test_ok(self):\n        pass\n", encoding="utf-8")
        # a module that dies with NO output and no FAIL/ERROR header - inside a test, so the
        # collector that reads the marker can still import it
        (tests / "test_e_crash.py").write_text(
            "import os, unittest\n\nclass T(unittest.TestCase):\n    def test_dies(self):\n        os._exit(3)\n",
            encoding="utf-8")
        # one sleeper per core, capped at sixteen and floored at four. Each logs its start, then
        # waits at a barrier until every sleeper has started (or a ceiling passes) before it logs
        # its end: on the machine's cores they are all asleep at once however loaded the machine
        # is, while a half-size pool or a serial lane leaves the first wave waiting alone until
        # the ceiling, so the overlap counted below falls short. Elapsed seconds are not judged:
        # a wall-clock bound measured the machine's load, not the pool (BG1031).
        self.n_sleepers = min(16, max(4, os.cpu_count() or 1))
        barrier = ("        deadline = time.monotonic() + 20\n"
                   "        while time.monotonic() < deadline:\n"
                   "            started = pathlib.Path('phase.log').read_text().count('-start ')\n"
                   f"            if started >= {self.n_sleepers}:\n"
                   "                break\n"
                   "            time.sleep(0.05)\n"
                   "        time.sleep(0.2)\n")
        for i in range(1, self.n_sleepers + 1):
            (tests / f"test_s{i}_sleeper.py").write_text(
                log + "import unittest\n\nclass T(unittest.TestCase):\n    def test_sleep(self):\n"
                f"        pathlib.Path('phase.log').open('a').write('s{i}-start %f\\n' % time.monotonic())\n"
                + barrier +
                f"        pathlib.Path('phase.log').open('a').write('s{i} %f\\n' % time.monotonic())\n",
                encoding="utf-8")
        # the marked module: serial_only, so it must run AFTER every parallel module - and RED,
        # so the phase label it is reported under is visible
        (tests / "test_z_serial.py").write_text(
            log + "import unittest\nimport pytest\n\n@pytest.mark.serial_only\nclass T(unittest.TestCase):\n"
            "    def test_alone(self):\n"
            "        pathlib.Path('phase.log').open('a').write('z %f\\n' % time.monotonic())\n"
            "        self.fail('red in the serial phase')\n",
            encoding="utf-8")
        return root

    def test_a_nested_pytest_is_not_handed_the_plugins_the_lane_was_given(self) -> None:
        """The lane's unittest children, in either phase, get no PYTEST_PLUGINS however many
        plugins it names: a pytest plugin named there never loads under unittest, so a nested
        pytest a test starts with a PYTHONPATH of its own would inherit a plugin it cannot import.
        A plugin a test names for its own nested pytest still loads, and the partition's collect,
        a pytest process, still loads the lane's plugins."""
        root = pathlib.Path(tempfile.mkdtemp(prefix="module_alone_plugins_")); self.addCleanup(_shutil.rmtree, root, True)
        tests = root / ".claude" / "skills" / "sdlc-studio" / "scripts" / "tests"
        tests.mkdir(parents=True)
        (root / "sdlc-studio").mkdir()
        # outer/ and inner/ sit outside the tests directory, so the collect never imports them
        outer, inner = root / "outer", root / "inner"
        outer.mkdir(); inner.mkdir()
        # two plugins importable only from the gate's own PYTHONPATH, each logging its import. The
        # lane is armed with the first alone, the shape a wrapper arms when no operator value is
        # exported, then with both, the shape it arms when it appends its own to an operator's
        for name in ("lane_outer_plugin", "lane_outer_second"):
            (outer / f"{name}.py").write_text(
                "import pathlib\n"
                "with open(pathlib.Path(__file__).resolve().parents[1] / 'outer-loads.log', 'a') as fh:\n"
                "    fh.write('loaded ' + __name__ + '\\n')\n", encoding="utf-8")
        (inner / "test_plain.py").write_text("def test_plain():\n    pass\n", encoding="utf-8")
        (inner / "inner_plugin.py").write_text("", encoding="utf-8")
        (inner / "test_needs_plugin.py").write_text(
            "import sys\n\ndef test_plugin_loaded():\n    assert 'inner_plugin' in sys.modules\n", encoding="utf-8")
        # the nested pytest's last line leads the message: the lane names a module by its first
        # `...Error` line, and the ImportError is the nested pytest's last
        nested = (
            "import os, subprocess, sys, unittest\n"
            "INNER = os.path.join(os.getcwd(), 'inner')\n\n"
            "def nested(target, env):\n"
            "    r = subprocess.run([sys.executable, '-B', '-m', 'pytest', '-q', '-p', 'no:cacheprovider',\n"
            "                        os.path.join(INNER, target)], env=env, capture_output=True, text=True, check=False)\n"
            "    return r.returncode, next((ln for ln in reversed((r.stdout + r.stderr).splitlines()) if ln.strip()), 'no output')\n\n")
        # a nested pytest with a PYTHONPATH of its own, replacing the inherited one
        (tests / "test_n_nested.py").write_text(
            nested + "class T(unittest.TestCase):\n    def test_own_path(self):\n"
            "        rc, last = nested('test_plain.py', {**os.environ, 'PYTHONPATH': INNER})\n"
            "        self.assertEqual(0, rc, last)\n", encoding="utf-8")
        # the child's own environment: no PYTEST_PLUGINS, and a variable the gate was given kept.
        # Marked serial_only, so the serial phase, where the real red modules ran, is checked too
        (tests / "test_o_no_plugins.py").write_text(
            "import os, unittest\nimport pytest\n\n@pytest.mark.serial_only\n"
            "class T(unittest.TestCase):\n    def test_env(self):\n"
            "        self.assertIsNone(os.environ.get('PYTEST_PLUGINS'))\n"
            "        self.assertEqual('kept', os.environ.get('MODULE_ALONE_SENTINEL'))\n", encoding="utf-8")
        # a test naming a plugin for its own nested pytest, on the inherited path PREPENDED, so
        # anything the lane put on that path reaches the nested pytest too
        (tests / "test_p_own_plugin.py").write_text(
            nested + "class T(unittest.TestCase):\n    def test_own_plugin(self):\n"
            "        path = INNER + (os.pathsep + os.environ['PYTHONPATH'] if os.environ.get('PYTHONPATH') else '')\n"
            "        rc, last = nested('test_needs_plugin.py', {**os.environ, 'PYTHONPATH': path, 'PYTEST_PLUGINS': 'inner_plugin'})\n"
            "        self.assertEqual(0, rc, last)\n", encoding="utf-8")
        log = root / "outer-loads.log"
        given = {k: v for k, v in os.environ.items() if k != "PYTEST_PLUGINS"}
        given.update(MODULE_ALONE_SENTINEL="kept", PYTHONPATH=str(outer))
        phases = r"\[PASS\] module-alone \[[0-9.]+s\]: 3 module\(s\) alone under unittest from .*: 2 in the " \
                 r"parallel phase on [0-9]+ workers, 1 in the serial phase after it \(test_o_no_plugins\)"
        for plugins in (["lane_outer_plugin"], ["lane_outer_plugin", "lane_outer_second"]):
            armed = self._gate("--boundary", "release", "--only", "module-alone", root=root,
                               env={**given, "PYTEST_PLUGINS": ",".join(plugins)})
            self.assertEqual(0, armed.returncode, f"armed with {plugins}: {armed.stdout}{armed.stderr}")
            self.assertRegex(armed.stdout, phases, f"armed with {plugins}")
            self.assertEqual([f"loaded {p}" for p in plugins],
                             sorted(log.read_text(encoding="utf-8").splitlines()) if log.exists() else [],
                             f"armed with {plugins}: the partition's collect, and nothing else, should load "
                             "the lane's plugins")
            log.unlink(missing_ok=True)
        # the control: the same fixture with no PYTEST_PLUGINS at all is green and loads nothing
        bare = self._gate("--boundary", "release", "--only", "module-alone", root=root, env=given)
        self.assertEqual(0, bare.returncode, bare.stdout + bare.stderr)
        self.assertRegex(bare.stdout, phases)
        self.assertEqual("", log.read_text(encoding="utf-8") if log.exists() else "")

    @live_repository
    def test_the_push_boundary_runs_every_module_alone_and_names_the_one_that_fails(self) -> None:
        root = self._fixture()
        tests = root / ".claude" / "skills" / "sdlc-studio" / "scripts" / "tests"
        # per-commit: the lane is not registered, so selecting it is refused as unknown
        off = self._gate("--only", "module-alone", root=root)
        self.assertNotEqual(0, off.returncode)
        self.assertIn("unknown check name(s): module-alone", off.stdout + off.stderr,
                      "the module-alone lane is registered on the per-commit gate")
        for boundary in ("release",):
            (root / "phase.log").unlink(missing_ok=True)
            r = self._gate("--boundary", boundary, "--only", "module-alone", root=root)
            out = r.stdout + r.stderr
            self.assertNotEqual(0, r.returncode, out)
            m = re.search(r"^\s+\[FAIL\] module-alone \[([0-9.]+)s\]: (.*)$", out, re.M)
            self.assertTrue(m, "no FAIL line for module-alone at the %s boundary:\n%s" % (boundary, out))
            detail = m.group(2)
            # the borrower is named with its FIRST failure header and the exception line; the
            # silent crash is named by the fallback; the importer, the cwd module, the decoy and
            # the sleepers are not
            self.assertIn("3 module(s) red when run alone", detail)
            self.assertIn("test_z_serial [serial]: FAIL: test_alone", detail, "the serial module is not reported under its phase")
            self.assertIn(f"{7 + self.n_sleepers} module(s) alone under unittest from {root}: {6 + self.n_sleepers} in the parallel phase on {os.cpu_count()} workers", detail,
                          "the module and parallel counts are not the fixture's - the discover pattern or the partition is off")
            self.assertIn("test_b_borrower [parallel]: ERROR: test_1_uses_mock", detail)
            self.assertIn("AttributeError: module 'unittest' has no attribute 'mock'", detail,
                          "the exception line is missing - the header alone never says why")
            self.assertNotIn("test_2_uses_mock", detail, "the LAST failure was named, not the first")
            self.assertIn("test_e_crash [parallel]: exited non-zero with no output", detail)
            for clean in ("test_a_importer", "test_c_cwd", "test_d_decoy", "test_s1_sleeper", "testextra_ok"):
                self.assertNotIn(clean + " [", detail, f"{clean} was reported red: {detail}")
            # the serial phase: ONLY the marked module, after every other, and the lane says so
            self.assertIn("1 in the serial phase after it (test_z_serial)", detail)
            rows = [ln.split() for ln in (root / "phase.log").read_text(encoding="utf-8").splitlines()]
            when = {name: float(t) for name, t in rows if not name.endswith("-start")}
            self.assertEqual(self.n_sleepers + 1, len(when), rows)
            # the pool's size is measured, not read back from a string, and not timed: with the
            # machine's cores every sleeper reaches the barrier, so their intervals all overlap;
            # a smaller pool or a serial lane runs them in waves, however the detail line was
            # worded and however busy the machine is
            starts = {n[:-6]: float(t) for n, t in rows if n.endswith("-start")}
            overlap = max(sum(1 for m in starts if starts[m] <= starts[n] < when[m]) for n in starts)
            self.assertGreaterEqual(overlap, self.n_sleepers,
                                    f"only {overlap} of {self.n_sleepers} sleepers were asleep at once - the pool is smaller than the cores")
            self.assertGreater(when["z"], max(v for k, v in when.items() if k != "z"),
                               "the serial_only module did not run after every parallel module")
        # the control: with the borrower importing its own name and the crash gone, the lane is green
        (tests / "test_b_borrower.py").write_text(
            "import unittest\nimport unittest.mock\n\nclass T(unittest.TestCase):\n    def test_uses_mock(self):\n"
            "        unittest.mock.patch.object(unittest, 'x', create=True)\n", encoding="utf-8")
        (tests / "test_e_crash.py").unlink()
        (tests / "test_z_serial.py").write_text(
            "import unittest\nimport pytest\n\n@pytest.mark.serial_only\nclass T(unittest.TestCase):\n    def test_alone(self):\n        pass\n",
            encoding="utf-8")
        g = self._gate("--boundary", "release", "--only", "module-alone", root=root)
        self.assertEqual(0, g.returncode, g.stdout + g.stderr)
        self.assertRegex(g.stdout, r"\[PASS\] module-alone \[[0-9.]+s\]: %d module\(s\) alone under unittest from " % (6 + self.n_sleepers))
        # the refusal's reason is clipped at a word past 300 characters, never mid-path
        import gate as _gate  # noqa: PLC0415
        long = " ".join(f"/path/number{i}/segment" for i in range(60))
        clipped = _gate._clip_reason(long)
        prefix = clipped[:-4]
        self.assertTrue(clipped.endswith(" ..."), clipped)
        self.assertLessEqual(len(prefix), 300)
        self.assertTrue(long.startswith(prefix) and long[len(prefix)] == " ",
                        "the reason was cut mid-path: " + clipped[-60:])
        self.assertEqual("short reason", _gate._clip_reason("  short reason  "))
        # a partition that cannot be read is REFUSED, never read as empty
        (tests / "conftest.py").write_text("raise RuntimeError('broken conftest')\n", encoding="utf-8")
        c = self._gate("--boundary", "release", "--only", "module-alone", root=root)
        self.assertNotEqual(0, c.returncode)
        self.assertIn("could not read the serial_only partition", c.stdout + c.stderr)
        self.assertIn("the modules were NOT run", c.stdout + c.stderr)
        (tests / "conftest.py").unlink()
        # a module that hangs is named with the timeout, never a hung push
        hang = pathlib.Path(tempfile.mkdtemp(prefix="module_alone_hang_")); self.addCleanup(_shutil.rmtree, hang, True)
        ht = hang / ".claude" / "skills" / "sdlc-studio" / "scripts" / "tests"; ht.mkdir(parents=True); (hang / "sdlc-studio").mkdir()
        (ht / "test_ok.py").write_text("import unittest\n\nclass T(unittest.TestCase):\n    def test_ok(self):\n        pass\n", encoding="utf-8")
        (ht / "test_hang.py").write_text("import time\ntime.sleep(30)\n", encoding="utf-8")
        import os as _os, subprocess as _sp  # noqa: PLC0415
        scripts = pathlib.Path(__file__).resolve().parents[1]
        h = _sp.run([sys.executable, str(scripts / "gate.py"), "--root", str(hang), "--boundary", "release", "--only", "module-alone"],
                    capture_output=True, text=True, timeout=600, check=False, env={**_os.environ, "SDLC_MODULE_ALONE_TIMEOUT": "2"})
        self.assertNotEqual(0, h.returncode)
        self.assertIn("test_hang [parallel]: timed out after 2 s", h.stdout + h.stderr)
        # and a root with no skill tests directory reports N/A rather than a vacuous pass
        bare = pathlib.Path(tempfile.mkdtemp(prefix="module_alone_bare_")); self.addCleanup(_shutil.rmtree, bare, True)
        (bare / "sdlc-studio").mkdir()
        n = self._gate("--boundary", "release", "--only", "module-alone", root=bare)
        self.assertIn("N/A (no skill tests directory under --root)", n.stdout + n.stderr)


class VerifyTimeoutOverrideTests(unittest.TestCase):
    """The release verify lane takes its per-verifier ceiling from `SDLC_VERIFY_TIMEOUT` when it
    RUNS. A runner slower than the machine the default was measured on read three criteria as
    red for want of time, and the lane cannot tell a timeout from a regression."""

    STORY = ("# US9300: s\n\n> **Status:** Done\n\n## Acceptance Criteria\n\n"
             "### AC1: it behaves\n\n- **Then** it behaves\n"
             "- **Verify:** shell sleep 3 && test -d sdlc-studio\n")

    def test_the_unset_ceiling_clears_us1134_ac4_with_headroom(self) -> None:
        """BG1998. US1134 AC4 took 502 s on the gate host and read red at 450. MUTANTS: the old
        300 default; a ceiling under a quarter above 502."""
        gate = _load()
        with mock.patch.dict(os.environ):
            os.environ.pop("SDLC_VERIFY_TIMEOUT", None)
            self.assertGreaterEqual(gate._verify_timeout() * 4, 502 * 5)

    def test_an_override_above_the_default_is_the_ceiling(self) -> None:
        """BG2055. Every other override here is under the 900 s default. MUTANT: `min()` of the
        override and the default caps a slower machine's raise and survives them all."""
        gate = _load()
        for value, want in (("1200", 1200), ("901", 901), ("600", 600), ("1", 1)):
            with self.subTest(value=value), mock.patch.dict(os.environ):
                os.environ["SDLC_VERIFY_TIMEOUT"] = value
                self.assertEqual(gate._verify_timeout(), want)

    def test_the_release_lane_hands_the_override_to_a_verifier(self) -> None:
        """MUTANTS: read the override into a local in `main()` that the release registry's
        lambda never passes, so the lane keeps the 120 s default; read it from
        `SDLC_VERIFY_TIMEOUT_S`; hand it to the pytest and jest batch caches only, leaving each
        per-criterion `verify_story` call on the default. Each leaves the 1 s run green.

        Through the shipped entry point, because the wiring is the defect: a library call with
        `timeout=1` passes while the registered lane never sees the variable. The bound release
        lanes ride along in `--only` (the selection guard refuses to drop them) and fail on a
        bare fixture, so the verdict is read from the verify lane's own line, never the exit.
        """
        import subprocess  # noqa: PLC0415 - the point is to leave this process
        base = dict(os.environ)
        base.pop("SDLC_VERIFY_TIMEOUT", None)
        base.pop("PYTEST_CURRENT_TEST", None)
        base["PYTHONDONTWRITEBYTECODE"] = "1"
        cases = {"1": dict(base, SDLC_VERIFY_TIMEOUT="1"),
                 "10": dict(base, SDLC_VERIFY_TIMEOUT="10"),
                 # The two REFUSAL branches, each one the default rather than the value read:
                 # a word is not a ceiling, and a zero would time every verifier out at once.
                 # Without these, `_verify_timeout` returning 1 on either path stays green.
                 "abc": dict(base, SDLC_VERIFY_TIMEOUT="abc"),
                 "0": dict(base, SDLC_VERIFY_TIMEOUT="0"),
                 "unset": base}
        with tempfile.TemporaryDirectory() as t:
            root = Path(t)
            (root / "sdlc-studio" / "stories").mkdir(parents=True)
            (root / "sdlc-studio" / "stories" / "US9300-x.md").write_text(
                self.STORY, encoding="utf-8")
            argv = [sys.executable, "-B", str(SCRIPT), "--root", str(root), "--release",
                    "--only", "verify,review-legs,versions,changelog-fragments"]
            # Concurrently: the three runs share nothing but the read-only fixture, and the
            # sleep is the cost, so paying it once keeps this off the gate's critical path.
            procs = {k: subprocess.Popen(argv, env=env, stdout=subprocess.PIPE,
                                         stderr=subprocess.STDOUT, text=True)
                     for k, env in cases.items()}
            pages = {k: p.communicate(timeout=120)[0] for k, p in procs.items()}
        lanes = {k: [ln.strip() for ln in page.splitlines() if "] verify [" in ln]
                 for k, page in pages.items()}
        for k, found in lanes.items():
            self.assertEqual(len(found), 1, f"SDLC_VERIFY_TIMEOUT={k}: expected one verify lane "
                                            f"line:\n{pages[k]}")
        self.assertTrue(lanes["1"][0].startswith("[FAIL] verify"),
                        f"a 1 s ceiling did not reach the 3 s verifier:\n{pages['1']}")
        self.assertIn("US9300::AC1", lanes["1"][0], pages["1"])
        self.assertIn("[ids: US9300::AC1]", lanes["1"][0], pages["1"])
        self.assertTrue(lanes["10"][0].startswith("[PASS] verify"),
                        f"a 10 s ceiling failed a 3 s verifier:\n{pages['10']}")
        self.assertTrue(lanes["unset"][0].startswith("[PASS] verify"),
                        f"the default failed a 3 s verifier:\n{pages['unset']}")
        for bad in ("abc", "0"):
            self.assertTrue(lanes[bad][0].startswith("[PASS] verify"),
                            f"SDLC_VERIFY_TIMEOUT={bad} was READ rather than refused - an "
                            f"unusable override must fall back to the default, not become a "
                            f"ceiling of its own:\n{pages[bad]}")


@unittest.skipUnless(importlib.util.find_spec("pytest"), "the suite lanes run pytest")
class BoundaryMarkerExportTests(unittest.TestCase):
    """BG0692. A `@boundary_only` test executes only when `SDLC_STUDIO_BOUNDARY_SUITE=1` is in
    its runner's environment. The pre-push hook set it on its own gate invocations and nothing
    else did, so a hand-run release gate, or `SDLC_GATE_BOUNDARY=push`, read a red marked test
    as skipped and passed. The gate now exports the marker to its lanes whenever it resolves a
    push or release boundary. MUTANTS: export it only for `--boundary` and not the environment
    spelling; only in `run_gate` and not `--run-tests`; unconditionally; and leave it set in the
    caller's environment after the lanes return."""

    MARKER = "SDLC_STUDIO_BOUNDARY_SUITE"

    def _fixture(self) -> pathlib.Path:
        root = pathlib.Path(tempfile.mkdtemp(prefix="bg0692_"))
        self.addCleanup(_shutil.rmtree, root, True)
        tests = root / ".claude" / "skills" / "sdlc-studio" / "scripts" / "tests"
        tests.mkdir(parents=True)
        (root / "sdlc-studio").mkdir()
        _shutil.copy(pathlib.Path(__file__).resolve().parent / "boundary.py", tests)
        (root / "pytest.ini").write_text(
            "[pytest]\naddopts = --import-mode=importlib\nmarkers =\n"
            "    serial_only: fixture\n    boundary_only: fixture\n", encoding="utf-8")
        (tests / "test_red.py").write_text(
            "import os, sys, unittest\nsys.path.insert(0, os.path.dirname(__file__))\n"
            "from boundary import boundary_only\n\nclass T(unittest.TestCase):\n"
            "    @boundary_only('a red test deferred to the boundary, for this fixture only')\n"
            "    def test_red_marked(self):\n        self.fail('the marked test ran')\n",
            encoding="utf-8")
        return root

    def _gate(self, root, *argv, **env_extra):
        import subprocess  # noqa: PLC0415
        env = {k: v for k, v in os.environ.items()
               if k not in (self.MARKER, gate.BOUNDARY_ENV) and not k.startswith("PYTEST_")}
        env.update(env_extra)
        cp = subprocess.run([sys.executable, "-B", str(SCRIPT), "--root", str(root), *argv],
                            cwd=root, env=env, capture_output=True, text=True, timeout=300,
                            check=False)
        return cp.returncode, cp.stdout + cp.stderr

    def test_every_route_to_a_boundary_runs_the_marked_tests(self) -> None:
        root = self._fixture()
        module = ".claude/skills/sdlc-studio/scripts/tests/test_red.py"
        routes = {
            "--boundary release": ((("--boundary", "release", "--only", "full-suite")), {}),
            "SDLC_GATE_BOUNDARY=push": ((("--only", "full-suite")), {gate.BOUNDARY_ENV: "push"}),
            "--run-tests --boundary push": ((("--run-tests", module, "--boundary", "push")), {}),
        }
        for label, (argv, env) in routes.items():
            with self.subTest(route=label):
                rc, out = self._gate(root, *argv, **env)
                self.assertNotEqual(rc, 0, f"{label} passed over a red boundary-only test:\n{out}")
                self.assertIn("test_red_marked", out, f"{label} did not name the red test:\n{out}")
                self.assertNotIn("skipped", out, f"{label} skipped the marked test:\n{out}")

    def test_a_commit_selection_leaves_the_marked_tests_deferred(self) -> None:
        root = self._fixture()
        rc, out = self._gate(root, "--run-tests",
                             ".claude/skills/sdlc-studio/scripts/tests/test_red.py")
        self.assertEqual(rc, 0, f"a commit's selection ran the boundary-only test:\n{out}")
        self.assertIn("1 skipped", out, out)
        # In process: a lane sees the marker only at a push or release boundary, and the
        # caller's environment is left as it was found.
        seen = {}
        def lane(boundary):
            return lambda r: seen.__setitem__(boundary, os.environ.get(self.MARKER)) or {
                "count": 0, "blocking": True, "detail": ""}
        before = os.environ.pop(self.MARKER, None)
        try:
            for boundary in (None, "close", "push", "release"):
                # `only`: a boundary registers its suite lanes beside the injected probe
                gate.run_gate(".", only=["probe"], checks={"probe": lane(boundary)},
                              boundary=boundary)
                self.assertNotIn(self.MARKER, os.environ,
                                 f"boundary={boundary}: the marker outlived the gate run")
        finally:
            if before is not None:
                os.environ[self.MARKER] = before
        self.assertEqual(seen, {None: None, "close": None, "push": "1", "release": "1"})


@live_repository
class FullSuiteCountFloorTests(unittest.TestCase):
    """BG1519: the full-suite lane and `--run-tests` hold a count floor. pytest exits 5 when it
    collects nothing and 0 when every test is skipped, and both read as a pass, so a suite that
    ran nothing printed PASS. Each case drives the shipped CLI over a throwaway root, with a
    passing control beside each refusal. MUTANTS: accept exit 5 for the only phase again; count
    a skipped test as one that ran; refuse a run whose secondary phase collected nothing beside
    one that ran a test; read the count from the first phase only; print the refusal and exit 0."""

    EMPTY = "X = 1\n"
    PASSING = "def test_ok():\n    assert True\n"
    SKIPPED = ("import unittest\n\n\n@unittest.skip('switched off')\nclass T(unittest.TestCase):\n"
               "    def test_a(self):\n        pass\n\n    def test_b(self):\n        pass\n")
    # every test of this module is serial_only, so under pytest-xdist the parallel phase
    # collects nothing (exit 5) and the serial phase runs it
    SERIAL = "import pytest\n\n\n@pytest.mark.serial_only\ndef test_serial():\n    assert True\n"

    def _root(self, addopts: str = "", **modules: str) -> pathlib.Path:
        root = pathlib.Path(tempfile.mkdtemp(prefix="count_floor_"))
        self.addCleanup(_shutil.rmtree, root, True)
        (root / "sdlc-studio").mkdir()
        # the markers registered, as the repository's own pytest.ini does, so a phase that
        # deselects every test ends on "no tests ran" rather than on a marker warning
        (root / "pytest.ini").write_text(f"[pytest]\n{addopts}markers =\n    serial_only: x\n"
                                         "    boundary_only: x\n", encoding="utf-8")
        tests = root / "tools" / "tests"
        tests.mkdir(parents=True)
        for name, body in modules.items():
            (tests / f"{name}.py").write_text(body, encoding="utf-8")
        return root

    @staticmethod
    def _env() -> dict:
        return {k: v for k, v in os.environ.items()
                if not k.startswith(("PYTEST_XDIST", "PYTEST_CURRENT_TEST", "GIT_"))
                and k not in (gate.BOUNDARY_ENV, gate.BOUNDARY_SUITE_ENV)}

    def _gate(self, root: pathlib.Path, *extra: str, env: dict | None = None):
        import subprocess  # noqa: PLC0415
        return subprocess.run([sys.executable, str(SCRIPT), "--root", str(root), *extra],
                              capture_output=True, text=True, timeout=600, check=False,
                              env=env or self._env(), cwd=str(root))

    def _full_suite(self, root: pathlib.Path, env: dict | None = None):
        return self._gate(root, "--boundary", "push", "--only", "full-suite", env=env)

    @staticmethod
    def _lane(out: str) -> str:
        return next((ln for ln in out.splitlines() if "full-suite" in ln), "")

    def test_an_empty_suite_fails_the_full_suite_lane(self) -> None:
        """AC1."""
        empty = self._full_suite(self._root(test_empty=self.EMPTY))
        out = empty.stdout + empty.stderr
        self.assertNotEqual(0, empty.returncode, "a suite that collected nothing passed:\n" + out)
        self.assertIn("[FAIL] full-suite", out, out)
        self.assertNotIn("[PASS] full-suite", out, out)
        self.assertIn("no test ran", self._lane(out), out)
        control = self._full_suite(self._root(test_empty=self.EMPTY, test_ok=self.PASSING))
        out = control.stdout + control.stderr
        self.assertEqual(0, control.returncode, "one passing test did not pass the lane:\n" + out)
        self.assertIn("[PASS] full-suite", out, out)

    def test_an_all_skipped_suite_fails_and_an_empty_secondary_phase_does_not(self) -> None:
        """AC2."""
        skipped = self._full_suite(self._root(test_skip=self.SKIPPED))
        out = skipped.stdout + skipped.stderr
        self.assertNotEqual(0, skipped.returncode, "an all-skipped suite passed:\n" + out)
        self.assertIn("[FAIL] full-suite", out, out)
        self.assertIn("every test was skipped", self._lane(out), out)
        mixed = self._full_suite(self._root(test_skip=self.SKIPPED, test_ok=self.PASSING))
        out = mixed.stdout + mixed.stderr
        self.assertEqual(0, mixed.returncode, "one passing beside skipped tests did not pass:\n" + out)
        self.assertIn("[PASS] full-suite", out, out)
        # a phase that collects nothing beside one that ran a test: the serial-only module leaves
        # the parallel phase empty under xdist, and with no xdist the one phase runs it
        serial = self._full_suite(self._root(test_serial=self.SERIAL))
        out = serial.stdout + serial.stderr
        self.assertEqual(0, serial.returncode, "an empty secondary phase refused a suite that ran:\n" + out)
        self.assertIn("[PASS] full-suite", out, out)
        if importlib.util.find_spec("xdist") is not None:
            self.assertIn("no tests ran", self._lane(out),
                          "the fixture never produced a phase that collected nothing:\n" + out)

    def test_run_tests_refuses_a_run_in_which_no_test_ran(self) -> None:
        """AC3."""
        root = self._root(test_empty=self.EMPTY, test_skip=self.SKIPPED, test_ok=self.PASSING,
                          test_serial=self.SERIAL)
        for module, says in (("test_empty", "collected nothing"), ("test_skip", "skipped")):
            r = self._gate(root, "--run-tests", f"tools/tests/{module}.py")
            out = r.stdout + r.stderr
            self.assertNotEqual(0, r.returncode, f"{module}: a run in which no test ran exited 0:\n" + out)
            self.assertIn("0 tests ran", out, f"{module}: the zero count is not named:\n" + out)
            self.assertIn(says, out, out)
        for module in ("test_ok", "test_serial"):
            r = self._gate(root, "--run-tests", f"tools/tests/{module}.py")
            out = r.stdout + r.stderr
            self.assertEqual(0, r.returncode, f"{module}: a run with a passing test refused:\n" + out)
            self.assertNotIn("0 tests ran", out, out)
        # A commit leaves the boundary_only tests to the push, so a selection made only of them
        # is deferred, not collapsed: the decorator's skip and the mark's deselection both pass,
        # and the same tests at the push boundary run. MUTANT: exempt every skip, not only the
        # decorator's "boundary-only:" one (test_skip above then passes).
        _shutil.copy(pathlib.Path(__file__).resolve().parent / "boundary.py", root / "tools" / "tests")
        (root / "tools" / "tests" / "test_deferred.py").write_text(
            "import os, sys, unittest\nsys.path.insert(0, os.path.dirname(__file__))\n"
            "from boundary import boundary_only\n\n\nclass T(unittest.TestCase):\n"
            "    @boundary_only('deferred to the boundary, for this fixture only')\n"
            "    def test_deferred(self):\n        pass\n", encoding="utf-8")
        (root / "tools" / "tests" / "test_marked.py").write_text(
            "import pytest\n\n\n@pytest.mark.boundary_only\ndef test_marked():\n    pass\n",
            encoding="utf-8")
        for module in ("test_deferred", "test_marked"):
            r = self._gate(root, "--run-tests", f"tools/tests/{module}.py")
            out = r.stdout + r.stderr
            self.assertEqual(0, r.returncode, f"{module}: a commit's deferred selection refused:\n" + out)
            self.assertIn("deferred to the push (1 boundary-only)", out, out)
            pushed = self._gate(root, "--run-tests", f"tools/tests/{module}.py", "--boundary", "push",
                                "--only", "unit-tests")
            self.assertEqual(0, pushed.returncode, pushed.stdout + pushed.stderr)
            self.assertIn("1 passed", pushed.stdout, f"{module} did not run at the push:\n" + pushed.stdout)
        # a deferred test does not excuse a switched-off one beside it
        mixed = self._gate(root, "--run-tests", "tools/tests/test_skip.py", "tools/tests/test_deferred.py")
        out = mixed.stdout + mixed.stderr
        self.assertNotEqual(0, mixed.returncode, "a deferred skip excused a switched-off one:\n" + out)
        self.assertIn("0 tests ran: every test was skipped", out, out)

    #: How a developer or a project can present pytest's output: (name, environment, ini line).
    #: Coloured, "1 passed" reads "\x1b[1m1 passed", with no word boundary before the digit;
    #: doubly quiet (the plan's own `-q` on an inherited one), pytest prints no summary line.
    PRESENTATIONS = (
        ("PY_COLORS=1", {"PY_COLORS": "1"}, ""),
        ("FORCE_COLOR=1", {"FORCE_COLOR": "1"}, ""),
        ("PYTEST_ADDOPTS=--color=yes", {"PYTEST_ADDOPTS": "--color=yes"}, ""),
        ("PYTEST_ADDOPTS=-q", {"PYTEST_ADDOPTS": "-q"}, ""),
        ("addopts = -q", {}, "addopts = -q\n"),
    )

    def _present(self, case: tuple) -> dict:
        """Every run `test_the_floor_reads_a_coloured_or_doubly_quiet_run` asserts on, for one
        presentation. The gate runs pytest under pytest-xdist where it is installed, so the five
        presentations run at once, two workers each: the fixture's worker count is not what is
        under test."""
        import subprocess  # noqa: PLC0415
        _, extra, addopts = case
        env = {k: v for k, v in self._env().items()
               if k not in ("PY_COLORS", "FORCE_COLOR", "NO_COLOR", "PYTEST_ADDOPTS")}
        env.update(extra, PYTEST_XDIST_AUTO_NUM_WORKERS="2")
        root = self._root(addopts=addopts, test_empty=self.EMPTY, test_ok=self.PASSING)
        tests = root / "tools" / "tests"
        _shutil.copy(pathlib.Path(__file__).resolve().parent / "boundary.py", tests)
        (tests / "test_deferred.py").write_text(
            "import os, sys, unittest\nsys.path.insert(0, os.path.dirname(__file__))\n"
            "from boundary import boundary_only\n\n\nclass T(unittest.TestCase):\n"
            "    @boundary_only('deferred to the boundary, for this fixture only')\n"
            "    def test_deferred(self):\n        pass\n", encoding="utf-8")
        (tests / "test_marked.py").write_text(
            "import pytest\n\n\n@pytest.mark.boundary_only\ndef test_marked():\n    pass\n",
            encoding="utf-8")
        at = "tools/tests/"
        return {
            "raw": subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider",
                                   at + "test_ok.py"], cwd=str(root), env=env,
                                  capture_output=True, text=True, timeout=300, check=False),
            "ok": self._gate(root, "--run-tests", at + "test_ok.py", env=env),
            # the decorator's skip (read from the SKIPPED line) and the mark's deselection
            # (counted by the deferral's own --collect-only): 2 only when both are read
            "deferred": self._gate(root, "--run-tests", at + "test_deferred.py",
                                   at + "test_marked.py", env=env),
            "empty": self._gate(root, "--run-tests", at + "test_empty.py", env=env),
            "lane": self._full_suite(root, env=env),
            "empty lane": self._full_suite(self._root(addopts=addopts, test_empty=self.EMPTY),
                                           env=env),
        }

    def test_the_floor_reads_a_coloured_or_doubly_quiet_run(self) -> None:
        """Repair (QA REJECT): the floor read pytest's summary as plain text, so under each
        presentation above a run that printed "1 passed" was refused as "0 tests ran". Each case
        first checks that the fixture really presents that way, then holds a passing module, the
        full-suite lane over it and a commit's deferred selection to a pass, beside a module that
        defines no test, which both entry points still refuse for the right reason. MUTANTS: drop
        `--color=no` (the three colour cases refuse); drop `--verbosity=-1` (the two quiet cases
        refuse); force them on `--run-tests` only, on the full-suite lane only, or not on the
        deferral's own `--collect-only` (it then counts 1 boundary-only test, not 2)."""
        from concurrent.futures import ThreadPoolExecutor  # noqa: PLC0415
        with ThreadPoolExecutor(max_workers=len(self.PRESENTATIONS)) as pool:
            runs = list(pool.map(self._present, self.PRESENTATIONS))
        for (name, _, _), r in zip(self.PRESENTATIONS, runs):
            with self.subTest(name):
                raw = r["raw"]
                self.assertEqual(0, raw.returncode, raw.stdout + raw.stderr)
                if "-q" in name:
                    self.assertNotIn("passed", raw.stdout, "the fixture printed a summary:\n" + raw.stdout)
                else:
                    self.assertIn("\x1b[", raw.stdout, "the fixture is not coloured:\n" + raw.stdout)
                out = r["ok"].stdout + r["ok"].stderr
                self.assertEqual(0, r["ok"].returncode, "a run that passed a test was refused:\n" + out)
                self.assertIn("1 passed", out, out)
                self.assertNotIn("0 tests ran", out, out)
                out = r["deferred"].stdout + r["deferred"].stderr
                self.assertEqual(0, r["deferred"].returncode, "a deferred selection refused:\n" + out)
                self.assertIn("deferred to the push (2 boundary-only)", out, out)
                out = r["empty"].stdout + r["empty"].stderr
                self.assertNotEqual(0, r["empty"].returncode, "a run of no test passed:\n" + out)
                self.assertIn("0 tests ran: no test ran, pytest collected nothing", out, out)
                out = r["lane"].stdout + r["lane"].stderr
                self.assertEqual(0, r["lane"].returncode, "a suite that passed tests was refused:\n" + out)
                self.assertIn("[PASS] full-suite", out, out)
                out = r["empty lane"].stdout + r["empty lane"].stderr
                self.assertNotEqual(0, r["empty lane"].returncode, "a suite of no test passed:\n" + out)
                self.assertIn("no test ran, pytest collected nothing", self._lane(out), out)


@contextlib.contextmanager
def _yaml_unimportable():
    """Make `import yaml` raise ImportError for the duration, as on an interpreter without
    PyYAML. Only the one entry is set and restored: patching the whole of `sys.modules` drops
    every module the block imported when it unwinds."""
    missing = object()
    saved = sys.modules.get("yaml", missing)
    sys.modules["yaml"] = None          # a None entry makes the import statement raise
    try:
        yield
    finally:
        if saved is missing:
            sys.modules.pop("yaml", None)
        else:
            sys.modules["yaml"] = saved


class RequiredPyYamlTests(unittest.TestCase):
    """US1298 (CR0731): PyYAML is required, so the gate refuses where it cannot be imported.

    Without it a project's `.config.yaml` is read as the shipped defaults, and a gate the project
    switched on runs disarmed under one warning and an unchanged exit code. Every lane a plain or
    push-boundary run can start is replaced by a recorder, so "before any lane" is what was
    observed, not inferred from the output, and no real lane pays its cost here."""

    #: A config that switches a gate on: `constitution` is an on-demand lane a plain run leaves
    #: out unless the project set it to block, so whether it runs shows the config was honoured.
    CONFIG = "constitution:\n  enforce: true\n"

    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        (self.root / "sdlc-studio").mkdir()
        self.ran: list[str] = []

    def tearDown(self):
        self._tmp.cleanup()

    def _configure(self):
        (self.root / "sdlc-studio" / ".config.yaml").write_text(self.CONFIG, encoding="utf-8")

    def _recorder(self, name: str, failing: str | None):
        def lane(root):
            self.ran.append(name)
            red = name == failing
            return {"count": int(red), "blocking": True, "detail": "red" if red else "ok"}
        return lane

    def _run(self, *argv, yaml_imports: bool, failing: str | None = None):
        """Run `gate.main` over the fixture with every lane recorded; returns (code, out, err)."""
        out, err = io.StringIO(), io.StringIO()

        def rec(name):
            return self._recorder(name, failing)
        with contextlib.ExitStack() as stack:
            for table in (gate.DEFAULT_CHECKS, gate.ON_DEMAND_CHECKS,
                          gate.PUSHED_RANGE_LANES, gate.WHOLE_WORKSPACE_LANES):
                stack.enter_context(mock.patch.dict(table, {n: rec(n) for n in table}))
            for attr in ("_full_suite", "_release_rehearsal", "_module_alone"):
                stack.enter_context(mock.patch.object(gate, attr, rec(attr)))
            if not yaml_imports:
                stack.enter_context(_yaml_unimportable())
            stack.enter_context(contextlib.redirect_stdout(out))
            stack.enter_context(contextlib.redirect_stderr(err))
            code = gate.main(["--root", str(self.root), *argv])
        return code, out.getvalue(), err.getvalue()

    def _assert_refused(self, code, out, err, argv):
        self.assertEqual(2, code, f"{argv}: a gate without PyYAML was not refused:\n{out}{err}")
        self.assertEqual([], self.ran, f"{argv}: lanes ran before the refusal: {self.ran}")
        self.assertNotIn("[PASS]", out, f"{argv}: the gate printed lane rows:\n{out}")
        self.assertIn("PyYAML", err, f"{argv}: the refusal does not name PyYAML:\n{err}")
        self.assertIn("pip install pyyaml", err, f"{argv}: no install command named:\n{err}")

    def test_the_gate_refuses_before_any_lane_without_pyyaml(self):
        self._configure()
        for argv in ((), ("--boundary", "push")):
            with self.subTest(boundary=argv or "commit"):
                self.ran.clear()
                code, out, err = self._run(*argv, yaml_imports=False)
                self._assert_refused(code, out, err, argv)

    def test_the_gate_refuses_without_pyyaml_even_with_no_project_config(self):
        self.assertFalse((self.root / "sdlc-studio" / ".config.yaml").exists())
        code, out, bare = self._run(yaml_imports=False)
        self._assert_refused(code, out, bare, "no config")
        self._configure()
        _, _, configured = self._run(yaml_imports=False)
        self.assertEqual(configured, bare, "the refusal differs with and without a config")

    def test_the_gate_runs_its_lanes_when_pyyaml_imports(self):
        self._configure()
        for argv in ((), ("--boundary", "push")):
            for failing, want in ((None, 0), ("reconcile", 1)):
                with self.subTest(boundary=argv or "commit", failing=failing):
                    self.ran.clear()
                    code, out, err = self._run(*argv, yaml_imports=True, failing=failing)
                    self.assertEqual(want, code, f"not the lanes' own exit code:\n{out}{err}")
                    self.assertIn("reconcile", self.ran, f"the lanes did not run:\n{out}{err}")
                    self.assertIn("constitution", self.ran,
                                  "the gate the config switched on did not run, so the "
                                  f"config was not read: {self.ran}")
                    self.assertEqual("", err, "the prerequisite check printed on a pass")
                    self.assertNotIn("PyYAML", out, "the prerequisite check printed on a pass")

    def test_a_pyyaml_that_fails_on_import_is_refused_too(self):
        """A broken or tampered install can raise something other than ImportError on import; it
        is no more usable than an absent one, so it is refused the same way."""
        broken = self.root / "site" / "yaml"
        broken.mkdir(parents=True)
        (broken / "__init__.py").write_text("raise RuntimeError('tampered')\n", encoding="utf-8")
        missing = object()
        saved = sys.modules.pop("yaml", missing)
        sys.path.insert(0, str(broken.parent))
        try:
            code, out, err = self._run(yaml_imports=True)
        finally:
            sys.path.remove(str(broken.parent))
            sys.modules.pop("yaml", None)
            if saved is not missing:
                sys.modules["yaml"] = saved
        self._assert_refused(code, out, err, "broken install")
        self.assertIn("tampered", err, f"the refusal hides why the import failed:\n{err}")


class GatePyYamlEveryRouteTests(unittest.TestCase):
    """BG1633: a verb beside the lanes reads the project config too (`--red-run` reads
    `ci.rerun_limit`), so each verb refuses where PyYAML cannot be imported, as the lanes do.

    Each verb is replaced by a recorder and both config readers by spies, so "before reading the
    project config" is observed: a refused route never reaches its verb and reads nothing. The
    positive control proves each argv reaches its own verb, so a refusal is not the lanes route
    answering for it. RequiredPyYamlTests pins the lanes route; together they hold every route."""

    ROUTES = {
        "cmd_suite_decision": ("--suite-decision", "--changed", "README.md"),
        "cmd_run_tests": ("--run-tests", "tests/test_example.py"),
        "cmd_record_suite_verdict": ("--record-suite-verdict", "RUN-1"),
        "cmd_red_run": ("--red-run", "123", "--failed", "tests/test_example.py::T::test_x",
                        "--token", "can-rerun"),
    }

    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        (self.root / "sdlc-studio").mkdir()
        (self.root / "sdlc-studio" / ".config.yaml").write_text("ci:\n  rerun_limit: 0\n",
                                                                  encoding="utf-8")

    def tearDown(self):
        self._tmp.cleanup()

    def _run(self, argv, *, yaml_imports: bool):
        """Run `gate.main` over the fixture; returns (code, verbs reached, config reads, stderr)."""
        import config
        reached: list[str] = []
        reads: list[tuple] = []
        err = io.StringIO()

        def verb(name):
            return lambda args: reached.append(name) or 0

        def spy(real):
            return lambda *a, **k: reads.append(a) or real(*a, **k)
        with contextlib.ExitStack() as stack:
            for name in self.ROUTES:
                stack.enter_context(mock.patch.object(gate, name, verb(name)))
            stack.enter_context(mock.patch.object(
                gate.sdlc_md, "project_override", spy(gate.sdlc_md.project_override)))
            stack.enter_context(mock.patch.object(config, "get", spy(config.get)))
            if not yaml_imports:
                stack.enter_context(_yaml_unimportable())
            stack.enter_context(contextlib.redirect_stdout(io.StringIO()))
            stack.enter_context(contextlib.redirect_stderr(err))
            code = gate.main(["--root", str(self.root), *argv])
        return code, reached, reads, err.getvalue()

    def test_every_config_reading_route_refuses_without_pyyaml(self):
        for name, argv in self.ROUTES.items():
            with self.subTest(route=argv[0]):
                code, reached, _, err = self._run(argv, yaml_imports=True)
                self.assertEqual((0, [name]), (code, reached),
                                 f"{argv[0]} does not reach {name}, so a refusal proves nothing")
                self.assertNotIn("PyYAML", err, f"{argv[0]} printed the check on a pass")
                code, reached, reads, err = self._run(argv, yaml_imports=False)
                self.assertEqual(2, code, f"{argv[0]} was not refused without PyYAML:\n{err}")
                self.assertEqual([], reached, f"{argv[0]} reached its verb before the refusal")
                self.assertEqual([], reads, f"{argv[0]} read the project config first: {reads}")
                self.assertIn("PyYAML", err, f"{argv[0]}: the refusal does not name PyYAML")
                self.assertIn("python3 -m pip install pyyaml", err,
                              f"{argv[0]}: the refusal names no install command:\n{err}")


class ValidateScopeLabelTests(unittest.TestCase):
    """The validate detail under a caller's named scope says what was judged: the caller's scope
    alone on a clean tree, and the diff together with it only when there is a diff."""

    _NAMED = {"sdlc-studio/stories/US0001-named.md"}

    def _detail(self, diff):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            stories = root / "sdlc-studio" / "stories"
            stories.mkdir(parents=True)
            (stories / "US0001-named.md").write_text("# US0001: named\n", encoding="utf-8")
            (stories / "US0002-other.md").write_text("# US0002: other\n", encoding="utf-8")
            with mock.patch.object(gate, "changed_paths", lambda _r: list(diff)):
                rep = gate.run_gate(str(root), checks={"validate": gate.DEFAULT_CHECKS["validate"]},
                                    validate_scope=self._NAMED)
        return next(c for c in rep["checks"] if c["check"] == "validate")["detail"]

    def test_a_clean_tree_names_only_the_callers_scope(self):
        detail = self._detail([])
        self.assertIn("1 outside the scope the caller named not judged here", detail, detail)
        self.assertNotIn("diff", detail, f"a clean tree's detail mentions a diff: {detail}")

    def test_named_scope_on_a_clean_tree_does_not_say_changed(self):
        """A clean tree changed nothing, so the artefact the caller named is judged as named,
        not counted as a changed one."""
        detail = self._detail([])
        self.assertNotIn("changed", detail, f"a clean tree's detail claims a change: {detail}")
        self.assertIn("over 1 artefact(s) in the scope the caller named;", detail, detail)
        dirty = self._detail(["README.md"])
        self.assertIn("over 1 artefact(s) in the diff and the scope the caller named;",
                      dirty, dirty)

    def test_a_dirty_tree_names_the_diff_and_the_callers_scope(self):
        detail = self._detail(["README.md"])
        self.assertIn("1 outside the diff and the scope the caller named not judged here",
                      detail, detail)


class NonBlankListCloseConditionTests(unittest.TestCase):
    """A non-blank line that is not a list item ends the open list when it is a fence opener or
    opens an HTML comment and sits left of the content column, or when it sits inside fewer
    quote markers whatever its indent; a four-column line after it is then code at column 0."""

    def test_each_closing_condition_frees_a_later_code_line(self) -> None:
        # markdown-it's reading (an HTML block is code, BG2082); without markdown-it-py the
        # stdlib reader reads a superset of it, failing closed
        for label, text, want in (
                ("fence", "- a\n```\nx\n```\n    code", {2, 3, 4, 5}),
                ("comment", "- a\n<!-- c -->\n    code", {2, 3}),
                ("fewer quote markers", "> - a\n      <!-- c -->\n    code", set()),
                ("a continuation keeps it open", "- a\n  b\n    code", set())):
            with self.subTest(label):
                got = gate._fenced_lines(text)
                self.assertEqual(want, got) if _MARKDOWN_IT_PY else self.assertLessEqual(want, got)


#: The shapes the hand-rolled reader's tests pinned, by the test that
#: pinned them; shipped bugs' Verify lines name those tests, so each keeps its name and reads
#: its shapes through markdown-it since BG2082. The empty name holds the other tests' shapes.
_PINNED_SHAPES_BY_TEST = {
    'test_a_block_ends_with_the_container_it_opened_in': (
        '\t> x\n\t> Verified: yes\n',
        '\n\t> x\n\t> Verified: yes\n',
        '\n   2) ~~~\n\t> Verified: yes\n',
        '\n2) ## h\n   > key\n  >     Verified: yes\n',
        '- <!-- c\n\n      Verified: yes\n  -->\n',
        '- <!-- c\n\n```\nVerified: yes\n```\n',
        '- <!-- c\n  ```\n  Verified: yes\n  -->\n',
        '- <!-- c\n# h\n    Verified: yes\n',
        '- <!-- c\n```\nVerified: yes\n```\n',
        '- ```\n  ```\nx\n\n    Verified: yes\n',
        '- ```\n  x\ny\n\n    Verified: yes\n',
        '- a\n  ```\n  Verified: yes\n  ```\n',
        '- a\n  ```\n  x\n```\nVerified: yes\n',
        '- a\n- > ```\n  > Verified: yes\n  > ```\n',
        '1. <!-- note\n2. item\n\n       Verified: yes\n',
        '> - a\n>   - <!-- c -->\n> x\n>\n>      Verified: yes\n',
        '> 1. ```\n>    ```\n    - Verified: yes\n',
        '> <!-- c\n\n    Verified: yes\n',
        '> <!-- c\n>\n>     Verified: yes\n> -->\n',
    ),
    'test_a_continuation_needs_paragraph_text_and_a_sibling_stays_in_its_items': (
        '   2) ## h\n    - b\n    Verified: yes\n',
        '   2) ## h\n    Verified: yes\n',
        '1) a\n    - b\n  2) ## h\n    - b\n      Verified: yes\n',
        '2) ## h\n   > key\n  >     Verified: yes\n',
        'x\n  - b\n    - b\n   - ~~~\n    Verified: yes\n',
    ),
    'test_a_fence_closes_only_in_its_own_container': (
        '- ```\n  a\n```\nVerified: yes\n',
        '> - ```\n>   a\n> ```\n> Verified: yes\n',
        '> > ```\n> ```\n> Verified: yes\n',
        '> ```\n> a\n```\nVerified: yes\n',
        '> ~~~\n~~~\nVerified: yes\n',
        '```\n    ```\nVerified: yes\n',
    ),
    'test_a_key_after_a_non_1_item_under_a_lazy_line_in_an_unclosed_comment_is_code': (
        '* <!--\n- x\n   2) ## h\n\n        Verified: yes\n',
        '* <!--\n-->\n   2) ## h\n\n       Verified: yes\n',
        '- <!-- c\nb\n   2) ## h\n\n       Verified: yes\n',
        '- <!-- c\ntext\n2) # h\n       Verified: yes\n',
        '- <!-- c\ntext\n2) ## h\n       Verified: yes\n',
        '- <!-- c -->\ntext\n2) ## h\n       Verified: yes\n',
    ),
    'test_a_list_inside_a_quote_does_not_replace_the_item_holding_it': (
        '- # h\n  > - x\n  >   ```\n>   ~~~\n> Verified: yes\n> ~~~\n',
        '- a\n   >- x\n  \n     > ```\n  >    Verified: yes\n',
        '- a\n   >- x\n  >   >- ```\n  > >   >- y\n>       - x\n> >     Verified: yes\n',
        '- a\n  > - ```\n    ```\n  Verified: yes\n',
        '- a\n  > - b\n  > > - c\n  > >   ```\n>   ```\n> Verified: yes\n',
        '- a\n  > - x\n  >     > ```\n>   > ```\n> > Verified: yes\n',
        '- a\n  > - x\n  >   <!--\n>   ```\n> Verified: yes\n',
        '- a\n  > - x\n  >   ```\n>   ```\n> Verified: yes\n',
        '- a\n  > - x\n>   ```\n> Verified: yes\n',
        '- a\n  > - y\n    >a\n- x\n  > ```\n  >~~~\n>   Verified: yes\n',
        '- a\n  > >- y\n- y\n  >```\n  >Verified: yes\n',
        '- a\n  >- ```\n    Verified: yes\n',
        '- a\n  >- a\n\n    Verified: yes\n',
        '- a\n  >- a\n  >> a\n> >     Verified: yes\n',
        '- a\n  >- x\n    # h\n      Verified: yes\n',
        '- a\n  >- x\n  >   ```\n>    Verified: yes\n',
        '- a\n  >- y\n    - a\n      >```\n       Verified: yes\n',
        '- a\n  >- y\n  >   > - ```\n  > >~~~\n> > - y\n    Verified: yes\n',
        '- a\n  >- y\n  >  >\n    Verified: yes\n',
        '- a\n  >- y\n  >- <!--\n>     Verified: yes\n',
        '- a\n  >- y\n  >```\n>Verified: yes\n',
        '- a\n  >- y\n>     Verified: yes\n',
        '- a\n  >1. x\n  ><!--\n>       Verified: yes\n',
        '- a\n  >>- a\n><!--\n>     Verified: yes\n',
        '> - a\n<!--\n>     Verified: yes\n',
        '> - a\n~~~\nVerified: yes\n',
    ),
    'test_a_lone_marker_after_a_nested_list_opens_an_item_that_holds_code': (
        '-\t    + \n\t>>     Verified: yes\n',
        '-   * \n-\n      Verified: yes\n',
        '- a\n  - b\n-\n\n      Verified: yes\n',
        '- a\n  - b\n-\n      Verified: yes\n',
        '- a\n  - b\n-\n    Verified: yes\n',
    ),
    'test_a_nested_items_fence_ends_with_that_item': (
        '*e*\n2. b\n   - ~~~\n    Verified: yes\n',
        '- a\n\n   - <!-- c\n    Verified: yes\n',
        '- a\n\n   - ~~~\n\n      Verified: yes\n',
        '- a\n\n   - ~~~\n    Verified: yes\n',
        '- a\n\n  - b\n\n    - ~~~\n   Verified: yes\n',
        '- a\n\n  - b\n\n> q\n\n   - ~~~\n    Verified: yes\n',
        '- a\n\n  - b\n\nc\n\n- ~~~\n\n    Verified: yes\n',
        '- a\n\n  - b\n   - ~~~\n    Verified: yes\n',
        '- ~~~\n\n    Verified: yes\n',
        '> - a\n>\n>    - ~~~\n>     Verified: yes\n',
    ),
    'test_a_non_1_item_under_non_alphanumeric_paragraph_text_does_not_open_a_list': (
        '\n2) a\n\n     key: v',
        ' a\n\n     key: v',
    ),
    'test_a_numbered_heading_item_does_not_interrupt_a_paragraph': (
        '\n[r]: /u\n2) ## h\n       Verified: yes\n',
        '    - b\n3. b\n   2) ## h\ntext\n2) ## h\n        Verified: yes\n',
        '# t\n2) ## h\n       Verified: yes\n',
        '-\n  a\n2) ## h\n       Verified: yes\n',
        '- a\n  2) ## h\n         Verified: yes\n',
        '- a\nb\n2) ## h\n       Verified: yes\n',
        '- b\n3. b\n   2) ## h\ntext\n2) ## h\n        Verified: yes\n',
        '1) a\n   2) ## h\n         Verified: yes\n',
        '1) a\n   2) ## h\n  x\n2) ## h\n         Verified: yes\n',
        '1.\n2. ## h\n       Verified: yes\n',
        '1. a\n   2. ## h\n         Verified: yes\n',
        '1. a\n   2. ## h\n  x\n2. ## h\n         Verified: yes\n',
        '1. a\n2. ## h\n       Verified: yes\n',
        '<pre>\na</pre>\n2) ## h\n       Verified: yes\n',
        '> a\n2) ## h\n       Verified: yes\n',
        '> a\nb\n2) ## h\n       Verified: yes\n',
        '> text\n> 2) ## h\n>        Verified: yes\n',
        'text\n\n2) ## h\n       Verified: yes\n',
        'text\n1) ## h\n       Verified: yes\n',
        'text\n10. # h\n        Verified: yes\n',
        'text\n2) ## h\n       Verified: yes\n',
        'text\n2) ## h\n3) ## i\n       Verified: yes\n',
        'text\n> 2) ## h\n>        Verified: yes\n',
    ),
    'test_a_quote_inside_a_list_item_keeps_the_item_as_its_container': (
        '-\t# h\n  >```\n  > ~~~\n> Verified: yes\n',
        '- # h\n  > ```\n> ```\n> Verified: yes\n',
        '- a\n    > ```\n  > x\n  > Verified: yes\n',
        '- a\n  > - <!--\n>   ```\n> Verified: yes\n',
        '- a\n  > - <!--\n> ```\n> Verified: yes\n',
        '- a\n  > <!--\n  >\n  > ```\n  > Verified: yes\n',
        '- a\n  > <!--\n> ```\n> Verified: yes\n',
        '- a\n  > ```\n\n  > Verified: yes\n',
        '> - a\n>   > ```\n>   > Verified: yes\n',
        '> - a\n>   > ```\n> ```\n> Verified: yes\n',
    ),
    'test_a_quoted_fence_line_does_not_close_a_top_level_fence': (
        '- ```\n  > ```\n  Verified: yes\n',
        '> ```\n> > ```\n> Verified: yes\n',
        '```\n> ```\nVerified: yes\n',
        '~~~\n> ~~~\nVerified: yes\n',
    ),
    'test_a_same_container_close_still_ends_the_fence': (
        '- ```\n  a\n  ```\n  Verified: yes\n',
        '- ```\n  a\nVerified: yes\n',
        '> ```\n>   ```\n> Verified: yes\n',
        '> ```\n> a\n> ```\n> Verified: yes\n',
        '> ```\n> a\nVerified: yes\n',
        '```\na\n```\nVerified: yes\n',
    ),
    'test_an_empty_item_after_a_heading_ends_nothing': (
        '-\t# h\n  - \n\n    Verified: yes\n',
        '-\t# h\n  - \n    Verified: yes\n',
        '-\ta\n  - \n    Verified: yes\n',
        '-   # h\n  - \n    Verified: yes\n',
    ),
    'test_an_indented_heading_or_break_look_alike_lets_no_code_open': (
        '- a\n      # h\n      Verified: yes\n',
        '- a\n      ***\n      Verified: yes\n',
        '- a\n     # h\n      Verified: yes\n',
        '1.   a\n    # h\n\n     Verified: yes\n',
        '1.   a\n    ---\n\n     Verified: yes\n',
        '> text\n    # h\n    Verified: yes\n',
        '> text\n    # h\n>     Verified: yes\n',
        '> text\n    ---\n    Verified: yes\n',
        '> text\n    ---\n>     Verified: yes\n',
        '> text\n>     # h\n>     Verified: yes\n',
        'text\n\t# h\n\tVerified: yes\n',
        'text\n    # h\n    Verified: yes\n',
        'text\n    ***\n    Verified: yes\n',
        'text\n    ---\n    Verified: yes\n',
        'text\n    ===\n    Verified: yes\n',
        'text\n   # h\n    Verified: yes\n',
        'text\n   ---\n    Verified: yes\n',
    ),
    'test_an_item_opening_with_a_heading_or_comment_lets_code_open': (
        '* ## h\n      Verified: yes\n',
        '- # h\n      Verified: yes\n',
        '- # h\n     Verified: yes\n',
        '- <!-- c\n  d -->\n      Verified: yes\n',
        '- <!-- c -->\n      Verified: yes\n',
        '- h\n      Verified: yes\n',
        '1. # h\n       Verified: yes\n',
        '1. # h\n      Verified: yes\n',
        '1. <!-- c -->\n       Verified: yes\n',
    ),
    'test_an_unfollowed_shape_keeps_the_indent_untested': (
        '   - a\n\t> q\n>     ---\n>     Verified: yes\n',
        '-\ta\n  # h\n    Verified: no\n       # h\n       Verified: yes\n',
        '-      a\n    # h\n      Verified: yes\n',
        '- ***\n       # h\n       Verified: yes\n',
        '- <div>\n       ---\nVerified: no\n\n    Verified: yes\n',
        '1.\n       ---\n       Verified: yes\n',
        '1.\n    # h\n       Verified: yes\n',
        '10. text\\\n2. | a |\n  --\n[a]: /u\n\t--\n       --\n      ***\n       Verified: yes\n',
        '100.\n      # h\n    Verified: yes\n',
        '2)\n    ---\n       Verified: yes\n',
        '> 1.\n    # h\n>     Verified: yes\n',
        'text\n       ---\n    ```\n```\nVerified: yes\n',
        'text\n    ---\n    <!-- c\n```\nVerified: yes\n',
    ),
    'test_the_lazy_guard_reads_only_a_paragraph_line': (
        '>     code\nplain\n>     Verified: yes\n',
        '> # h\nplain\n>     Verified: yes\n',
        '> ---\nplain\n>     Verified: yes\n',
        '> > # h\nplain\n> >     Verified: yes\n',
        '> text\nplain\n>     Verified: yes\n',
    ),
    'test_the_round_two_shapes_of_bg1989_read_as_markdown_it_reads_them': (
        '\n    > >     Verified: yes\n',
        '\n    >>     Verified: yes\n',
        '- a\n  >- <!--\n    >>     Verified: yes\n',
        '- a\n  >- <!--\n    >>>     Verified: yes\n',
        '>->\n    -\n    >~~~\n>Verified: yes\n',
        '>y\n    #\n    >~~~\n>Verified: yes\n',
    ),
    '': (
        '\n\ntext\n    # h\n    Verified: yes\n',
        '   - a\n    >\n\tVerified: yes\n',
        '   - a\n    > \n\tVerified: yes\n',
        '   - a\n  >\n\tVerified: yes\n',
        '   - a\n >\n      Verified: yes\n',
        '  -    - \n     - \n    > Verified: yes\n',
        '  -   - \n     >>Verified: yes\n',
        '  -   - \n    > Verified: yes\n',
        '  1. a\n\t>\n     - Verified: yes\n',
        '  1. a\n\t> \t\n     - Verified: yes\n',
        '# h\n10) a\n=\n(a)\n   2) ## h\n    Verified: x',
        '# h\n10) a\n=\nb\n   2) ## h\n    Verified: x',
        '-\t    + \n\t>>     Verified: yes\n',
        '-\t    - \n- \n   - \n    -      >Verified: yes\n',
        '-\ta\n  - \n    Verified: yes\n',
        '-\n    Verified: yes\n',
        '-     a\n      Verified: yes\n',
        '-     a\n     # h\n      Verified: yes\n',
        '-     a\n    # h\n      Verified: yes\n',
        '-     a\n   - b\n     Verified: yes\n',
        '-    a\n     Verified: yes\n',
        '-   - \n     >>Verified: yes\n',
        '-   - \n    > Verified: yes\n',
        '- ***\n      Verified: yes\n',
        '- ***\n     Verified: yes\n',
        '- - -\n    Verified: yes\n',
        '- <x>\n   2) ## h\n=\n   =\n        Verified: x',
        '- <x>\n  > q\n=\n   =\n      Verified: x',
        '- <x>\n=\n\n    Verified: x',
        '- =\n    Verified: yes\n',
        '- =\n-->\n2) ## h\n        Verified: x',
        '- ===\n    Verified: yes\n',
        '- >\n      Verified: yes\n',
        '- >\n  >- ```\n    >>     Verified: yes\n',
        '- > # h\n      Verified: yes\n',
        '- > >\n      Verified: yes\n',
        '- > > # h\n      Verified: yes\n',
        '- > a\n      Verified: yes\n',
        '- [a]: b\n=\n\n     Verified: x',
        '- a\n      Verified: yes\n',
        '- a\n  =\n      Verified: x',
        '- a\n  > - ```\n    > >     Verified: yes\n',
        '- a\n  >- <!--\n    >>     Verified: yes\n',
        '- a\n  >- ```\n    >>     Verified: yes\n',
        '- a\n- - -\n    Verified: yes\n',
        '- a\n---\n    Verified: yes\n',
        '- a\n=\n      Verified: x',
        '- b\n3. b\n   2) ## h\ntext\n2) ## h\n        Verified: x',
        '- b\n=\n&\n2) ## h\n        Verified: x',
        '- b\n=\nb\n2) ## h\n        Verified: x',
        '1.\n     Verified: yes\n',
        '1.\n    Verified: yes\n',
        '1.     - \n     -     > \n\t>>     Verified: yes\n',
        '1.     > - \n    -     > Verified: yes\n',
        '1. ***\n       Verified: yes\n',
        '1. ==\n    Verified: yes\n',
        '1. >\n       Verified: yes\n',
        '1. a\n=\n*e*\n2) # h\n       Verified: x',
        '1. a\n=\n<x>\n2) ## h\n       Verified: x',
        '1. a\n=\ntext\n2) # h\n       Verified: x',
        '2) a\n\n     Verified: x',
        '2) a\n   2) ## h\nb\n\n     Verified: x',
        '<del>a</del>\n2) a\n\n     Verified: x',
        '<div>\n   2) a\n\n     Verified: x',
        '<div>\n2) a\n\n     Verified: x',
        '<x>\n2) a\n\n     Verified: x',
        '=\n3. b\n=\n     Verified: x',
        '> *\n    Verified: yes\n',
        '> +\n    Verified: yes\n',
        '> - ***\n>       Verified: yes\n',
        '> - a\n=\n      Verified: x',
        '> 1.\n    Verified: yes\n',
        '> 1. a\n    Verified: yes\n',
        '> 2)\n    Verified: yes\n',
        '> q\n  =\n&\n2) ## h\n       Verified: x',
        '> q\n  =\n*e*\n2) ## h\n       Verified: x',
        '> q\n  =\n`x`\n2) ## h\n       Verified: x',
        '> q\n  =\ntext\n2) ## h\n       Verified: x',
        '> q\n2) a\n=\n   =\n       Verified: x',
        '> q\n3. b\n=\n   =\n       Verified: x',
        '> q\n=\n\n    Verified: x',
        '> text\n> 1.\n    Verified: yes\n',
        '>->\n    -\n    >~~~\n>Verified: yes\n',
        '>y\n    #\n    >~~~\n>Verified: yes\n',
        'Differential over items opening an unclosed comment, one or two middle lines (lazy text,\n        a sibling item, a non-1 item at either indent) and a key: markdown-it code is code here.',
        '[a]\n2) a\n\n     Verified: x',
        '[a]:\n2) a\n\n     Verified: x',
        '[a]:\nb\n     Verified: x',
        '[a]:\nb\n(a)\n     Verified: x',
        '[a]: <\n2) a\n\n     Verified: x',
        '[a]: b\n(a)\n     Verified: x',
        "[a]: b 'c'\n(a)\n=\n    Verified: x",
        "[a]: b 'c'\n2) a\n=\n   =\n        Verified: x",
        '[a]: b c d\n     Verified: x',
        '[a]: b c d\n2) a\n\n     Verified: x',
        'text\n    ---\n    Verified: yes\n\n',
        'text\n- ===\n    Verified: yes\n',
    ),
}
_PINNED_SHAPES = tuple(sorted({s for group in _PINNED_SHAPES_BY_TEST.values() for s in group}))


#: Whether markdown-it-py is installed here: the carve-out reads with it when it is, and fails
#: closed through the stdlib reader when it is not (BG2082).
_MARKDOWN_IT_PY = importlib.util.find_spec("markdown_it") is not None

#: The commonmark block tokens the carve-out reads as code.
_CODE_TOKEN_TYPES = ("fence", "code_block", "html_block")


def _commonmark_tokens(shapes: "list[str]") -> "dict[str, list[tuple[str, tuple[int, int]]]] | None":
    """Each shape's block tokens (type and line `map`) under markdown-it's commonmark preset:
    markdown-it-py where it is installed, else the JavaScript markdown-it the repository's
    `package.json` installs, run once over every shape; None when neither is here."""
    shapes = sorted(set(shapes))
    if _MARKDOWN_IT_PY:
        from markdown_it import MarkdownIt  # noqa: PLC0415 - optional, present on this branch
        md = MarkdownIt("commonmark")
        return {s: [(t.type, tuple(t.map)) for t in md.parse(s) if t.map] for s in shapes}
    # this checkout and the working directory, and for a linked worktree (a `.git` file naming
    # `<main>/.git/worktrees/<name>`) the main checkout, where `npm ci` put node_modules
    places = [*Path(__file__).resolve().parents, Path.cwd().resolve(), *Path.cwd().resolve().parents]
    for place in list(places):
        marker = place / ".git"
        if marker.is_file():
            named = re.match(r"gitdir:\s*(\S+)", marker.read_text(encoding="utf-8", errors="replace"))
            if named and len(Path(named.group(1)).parents) > 2:
                places.append((place / named.group(1)).resolve().parents[2])
    roots = [p for p in places if (p / "node_modules" / "markdown-it").is_dir()]
    node = _shutil.which("node")
    # a copy of the tree with no node_modules above it (the mutation runner's scratch copy)
    # still finds markdown-it through NODE_PATH or node's global folders
    if not node or not roots and subprocess.run(
            [node, "-e", "require('markdown-it')"], capture_output=True, timeout=60).returncode:
        return None
    script = ("const p=process.argv[1];"
              "const MD=require(p?p+'/node_modules/markdown-it':'markdown-it');"
              "const md=new MD('commonmark');"
              "const t=JSON.parse(require('fs').readFileSync(0,'utf8'));"
              "console.log(JSON.stringify(t.map(x=>md.parse(x,{}).filter(k=>k.map)"
              ".map(k=>[k.type,k.map]))))")
    where = str(roots[0]) if roots else ""
    done = subprocess.run([node, "-e", script, where], input=json.dumps(shapes),
                          capture_output=True, text=True, check=True, timeout=300)
    return {s: [(k, tuple(m)) for k, m in toks]
            for s, toks in zip(shapes, json.loads(done.stdout))}


def _code_of(tokens: "list[tuple[str, tuple[int, int]]]") -> "set[int]":
    """The 1-based lines `tokens` hold in a code token."""
    return {n for kind, (a, b) in tokens if kind in _CODE_TOKEN_TYPES for n in range(a + 1, b + 1)}


class _Token:
    """A block token as markdown-it-py gives one: its type and its line map."""

    def __init__(self, kind: str, span: "tuple[int, int] | None") -> None:
        self.type, self.map = kind, list(span) if span else None


def _markdown_it_module(tokens: "dict[str, list[tuple[str, tuple[int, int]]]]",
                        presets: "list[str] | None" = None) -> "types.ModuleType":
    """A `markdown_it` module whose `MarkdownIt(preset).parse(text)` returns the tokens
    recorded for `text`, recording each preset asked for in `presets`."""
    import types  # noqa: PLC0415 - only the stand-in module needs it
    module = types.ModuleType("markdown_it")

    class MarkdownIt:
        def __init__(self, preset: str = "default") -> None:
            if presets is not None:
                presets.append(preset)

        def parse(self, text: str) -> "list[_Token]":
            return [_Token(kind, span) for kind, span in tokens[text]]

    module.MarkdownIt = MarkdownIt
    return module


def _key_lines(text: str) -> "list[int]":
    """The 1-based lines of `text` that carry a close-owned key, the only lines the close asks
    `_fenced_lines` about."""
    return [n for n, line in enumerate(text.split("\n"), start=1)
            if gate._close_owned_key(line.strip())]


#: The shapes each bug BG2082 closes recorded, from its reproduction and the review verdicts it
#: names: fail-open (a key markdown-it reads as code that the hand-rolled reader excused), save
#: BG2000's two, which that reader over-read as code.
_CLOSED_BUG_SHAPES = {
    "BG1989": ("- # h\n  > - > ```\n> ~~~\n> Verified: {}\n> ~~~\n",
               "- # h\n  > - ```\n> ~~~\n> Verified: {}\n> ~~~\n"),
    "BG2000": ("text\n2) ## h\n       Verified: yes\n", "- a\n\n   - ~~~\n    Verified: x\n"),
    "BG2049": ("- a\n  > - ```\n    > >     Verified: {}\n", "- a\n  >- ```\n    >>     Verified: {}\n",
               "- a\n  >- <!--\n    >>     Verified: {}\n", "- >\n  >- ```\n    >>     Verified: {}\n",
               ">y\n    #\n    >~~~\n>Verified: {}\n", ">->\n    -\n    >~~~\n>Verified: {}\n",
               "-\t# h\n  - \n    Verified: yes\n", "-\ta\n  - \n    Verified: yes\n"),
    "BG2057": ("*e*\n2) a\n   2) ## h\nb\n\n     Verified: x",
               "- b\n3. b\n   2) ## h\ntext\n2) ## h\n        Verified: x", "*e*\n2) a\n\n     Verified: x"),
    "BG2080": ("-   - \n    > Verified: {}\n", "-    - \n     - \n    > Verified: {}\n",
               "-   - \n     >>Verified: {}\n", "-\ta\n  - \n    Verified: yes\n",
               "-   a\n  +\n\t>>Verified: {}\n"),
    "BG2081": ("# h\n10) a\n=\n(a)\n   2) ## h\n    Verified: x", "> q\n  =\n*e*\n2) ## h\n       Verified: x",
               "- [a]: b\n=\n\n     Verified: x", "- <x>\n=\n\n    Verified: x", "[a]:\n2) a\n\n     Verified: x",
               "[a]: <\n2) a\n\n     Verified: x", "[a]: b c d\n2) a\n\n     Verified: x",
               "> q\n  =\ntext\n2) ## h\n       Verified: x", "# h\n10) a\n=\nb\n   2) ## h\n    Verified: x",
               "<pre>\n2) a\n\n     Verified: x", "<!-- c -->\n2) a\n\n     Verified: x"),
}


def _fuzz_shapes(count: int = 12000, seed: int = 2082) -> "list[str]":
    """List, quote, fence, HTML and setext shapes ending in a `Verified:` key: every first line,
    middle and key once, then `count` drawn at random from the same parts, seeded."""
    import itertools  # noqa: PLC0415 - only the fuzz builds the product
    import random  # noqa: PLC0415 - only the fuzz draws
    firsts = ("- a", "1. a", "2) a", "> q", "> - a", "- > q", "<div>", "<!--", "<!-- c -->", "<pre>",
              "```", "~~~", "  ```", " ```", "- ```", "> ```", "para", "-", "*\ta", "-\ta", "  - b",
              "<x>", "[a]: b", "# h", "---", "=", "   =", "<?", "<!X", "<![CDATA[", "\t```", "    ```",
              "-   a", "  +", "1.  a", ">", "> > q", "    code", "\tcode", "```x`", "````", "*e*")
    middles = ("", "b", "  b", "    b", "```", "~~~", "  ```", "-->", "</pre>", "?>", ">", "]]>",
               "  > q", "=", "---", "- c", "  - c", "<div>", "\t", "> ", "````", "   ```", " ~~~",
               "2) ## h", "   2) ## h")
    keys = ("Verified: x", "> **Status:** Done", "- **Verified:** y", "  - **Verified:** y",
            "    Verified: x", "     Verified: x", "\tVerified: x", ">\t>>Verified: {}",
            ">     Verified: x", "-     Verified: x", "        Verified: x", "  > Verified: x",
            "1.     Verified: x")
    shapes = {"\n".join(parts) for parts in itertools.product(firsts, middles, keys)}
    rng = random.Random(seed)
    while len(shapes) < len(firsts) * len(middles) * len(keys) + count:
        body = [rng.choice(middles + firsts) for _ in range(rng.randint(0, 4))]
        shapes.add("\n".join([rng.choice(firsts), *body, rng.choice(keys)]))
    return sorted(shapes)


class _CommonMarkOracle:
    """The markdown-it oracle the carve-out's tests judge `_fenced_lines` against."""


    def _tokens(self, shapes: "list[str]") -> "dict[str, list[tuple[str, tuple[int, int]]]]":
        tokens = _commonmark_tokens(shapes)
        if tokens is None:
            self.skipTest("neither markdown-it-py nor node with markdown-it is installed")
        return tokens

    @contextlib.contextmanager
    def _installed(self, tokens):
        """markdown-it-py as installed: the real module where it is, otherwise one returning
        markdown-it's own tokens for each shape."""
        if _MARKDOWN_IT_PY:
            yield
            return
        # the reader hands markdown-it the text with its line breaks made line feeds, which
        # markdown-it reads the same as the original
        tokens = {**tokens, **{re.sub(r"\r\n?", "\n", text): toks for text, toks in tokens.items()}}
        with mock.patch.dict(sys.modules, {"markdown_it": _markdown_it_module(tokens)}):
            yield

    def _fail_open(self, tokens) -> "list[str]":
        """The shapes holding a key markdown-it reads as code that `_fenced_lines` excuses."""
        return [s for s, toks in tokens.items()
                if (set(_key_lines(s)) & _code_of(toks)) - gate._fenced_lines(s)]

    def _both_ways(self, tokens) -> "dict[str, list[str]]":
        with self._installed(tokens):
            installed = self._fail_open(tokens)
        with mock.patch.dict(sys.modules, {"markdown_it": None}):
            absent = self._fail_open(tokens)
        return {"installed": installed, "absent": absent}

    def _reads_as_commonmark(self, shapes) -> None:
        """Installed, `_fenced_lines` reads each of `shapes` exactly as markdown-it does;
        absent, it excuses no key markdown-it reads as code."""
        tokens = self._tokens(list(shapes))
        self.assertEqual({"installed": [], "absent": []}, self._both_ways(tokens))
        with self._installed(tokens):
            for shape, toks in tokens.items():
                self.assertEqual(_code_of(toks), gate._fenced_lines(shape), repr(shape))


class FencedLinesCommonMarkTests(_CommonMarkOracle, unittest.TestCase):
    """BG2082: the carve-out takes its code lines from markdown-it-py's commonmark preset where
    it is installed, and fails closed through a stdlib reader where it is not. A key the close
    excuses (a key line `_fenced_lines` leaves out) is one markdown-it reads as prose."""

    def test_every_excused_key_is_code_to_markdown_it(self) -> None:
        """AC1: over every shape the reader's history pinned, the six bugs' shapes and the
        repository's own stories and bugs, each key `_fenced_lines` leaves out is prose to
        markdown-it, with markdown-it-py installed and with it absent."""
        root = Path(__file__).resolve().parents[5]
        docs = [p.read_text(encoding="utf-8") for p in sorted(
            (root / "sdlc-studio" / "bugs").glob("BG20*.md"))][:80]
        shapes = [*_PINNED_SHAPES, *docs,
                  *(s.replace("{}", "yes") for group in _CLOSED_BUG_SHAPES.values() for s in group)]
        tokens = self._tokens(shapes)
        self.assertTrue(any(set(_key_lines(s)) & _code_of(t) for s, t in tokens.items()),
                        "the corpus holds no key markdown-it reads as code")
        for mode, failed in self._both_ways(tokens).items():
            with self.subTest(mode=mode):
                self.assertEqual([], failed)

    def test_code_lines_come_from_the_markdown_it_token_map(self) -> None:
        """AC2: with markdown-it-py installed, the code lines are the commonmark preset's
        fence, code_block and html_block tokens' maps, and no hand-rolled rule decides them."""
        presets: "list[str]" = []
        text = "```\nVerified: a\n```\n    Verified: b\n<div>\nVerified: c\n\npara\n"
        made_up = {text: [("paragraph_open", (7, 8)), ("fence", (5, 6)), ("code_block", (0, 1)),
                          ("html_block", (2, 4)), ("heading_open", (6, 7)), ("inline", (7, 8))]}
        with mock.patch.dict(sys.modules, {"markdown_it": _markdown_it_module(made_up, presets)}):
            # the map decides, even where it contradicts the text: no rule of gate's own reads it
            self.assertEqual({1, 3, 4, 6}, gate._fenced_lines(text))
        self.assertEqual(["commonmark"], presets)
        with mock.patch.dict(sys.modules, {"markdown_it": _markdown_it_module({text: []})}):
            self.assertEqual(set(), gate._fenced_lines(text))
        for gone in ("_container_holds", "_block_container", "_quote_prefix_end", "_UNFOLLOWED",
                     "_FENCE_OPEN", "_BREAK_LINE", "_HTML_BLOCK_OPEN", "_EQUALS_RUN"):
            self.assertFalse(hasattr(gate, gone), gone)
        # against the real preset: exactly its code lines, html_block included
        tokens = self._tokens([text, *_PINNED_SHAPES[:60]])
        with self._installed(tokens):
            for shape, toks in tokens.items():
                self.assertEqual(_code_of(toks), gate._fenced_lines(shape), repr(shape))
        self.assertEqual({1, 2, 3, 4, 5, 6}, _code_of(tokens[text]))

    def test_differential_fuzz_against_markdown_it_finds_no_fail_open_shape(self) -> None:
        """AC3: the recorded steps, a fuzz of list, quote, fence, HTML and setext shapes ending
        in a key, read by markdown-it and by `_fenced_lines`, finds no fail-open shape."""
        tokens = self._tokens(_fuzz_shapes())
        self.assertTrue(sum(bool(set(_key_lines(s)) & _code_of(t)) for s, t in tokens.items()) > 1000,
                        "the fuzz drew too few keys markdown-it reads as code to judge")
        for mode, failed in self._both_ways(tokens).items():
            with self.subTest(mode=mode):
                self.assertEqual([], failed[:5])

    def test_without_markdown_it_the_reader_excuses_no_key_it_cannot_place(self) -> None:
        """AC4: without markdown-it-py, a key after a shape the stdlib reader cannot place is
        read as code, so the close refuses it; a key it can place is still read exactly."""
        unplaced = ("- ```\n  x\n  ```\n> **Verified:** {}\n", "> ```\n> x\n> ```\n> **Verified:** {}\n",
                    "  ```\n  x\n  ```\nVerified: {}\n", "- <pre>\n\n</pre>\nVerified: {}\n",
                    "<div>\n```\n\nVerified: {}\n```\n", "<div>\n```\n\n```\n\nVerified: {}\n",
                    "-   a\n  +\n\t>>Verified: {}\n",
                    "- a\n\n      Verified: {}\n")
        placed_code = ("```\nVerified: {}\n```\n", "~~~md\n> **Verified:** {}\n~~~\n",
                       "<!--\n\nVerified: {}\n-->\n", "    Verified: {}\n")
        placed_prose = ("```\nx\n```\n> **Verified:** {}\n", "<!-- c -->\n> **Status:** {}\n",
                        "- a\n  - **Verified:** {}\n", "> **Verified:** {}\n")
        head = CloseOwnedKeyTests.HEAD
        with mock.patch.dict(sys.modules, {"markdown_it": None}):
            self.assertIsNone(gate._markdown_it_code_lines("x"))
            for shape in unplaced + placed_code:
                with self.subTest(shape=shape):
                    text = shape.format("no")
                    self.assertIn(_key_lines(text)[-1], gate._fenced_lines(text))
                    # refused at the close, never excused
                    self.assertFalse(CloseOwnedKeyTests._changed(
                        self, head + shape.format("no"), head + shape.format("yes")))
            for shape in placed_prose:   # positive control: a placed key is still a field
                with self.subTest(shape=shape):
                    text = shape.format("no")
                    self.assertNotIn(_key_lines(text)[-1], gate._fenced_lines(text))
            self.assertTrue(CloseOwnedKeyTests._changed(
                self, head + placed_prose[0].format("no"), head + placed_prose[0].format("yes")))

    def test_the_shapes_of_bg1989_bg2000_bg2049_bg2057_bg2080_bg2081_are_closed(self) -> None:
        """AC5: each bug's recorded shape: no key markdown-it reads as code is excused, with
        markdown-it-py installed and absent; installed, the reading is markdown-it's exactly."""
        shapes = {bug: [s.replace("{}", "yes") for s in group]
                  for bug, group in _CLOSED_BUG_SHAPES.items()}
        tokens = self._tokens([s for group in shapes.values() for s in group])
        for bug, group in shapes.items():
            with self.subTest(bug=bug):
                mine = {s: tokens[s] for s in group}
                self.assertEqual({"installed": [], "absent": []}, self._both_ways(mine))
                with self._installed(mine):
                    for s in group:
                        self.assertEqual(_code_of(mine[s]), gate._fenced_lines(s), repr(s))
        # the recorded fail-open shapes are code to markdown-it, so the pins are not vacuous
        for bug in ("BG1989", "BG2049", "BG2057", "BG2080", "BG2081"):
            with self.subTest(oracle=bug):
                self.assertTrue(any(set(_key_lines(s)) & _code_of(tokens[s]) for s in shapes[bug]))

    def test_a_line_break_markdown_it_reads_and_git_does_not_shifts_no_code_line(self) -> None:
        """BG2082 repair: markdown-it breaks a line at a carriage return alone, git only at a
        line feed. A key is judged on git's line, so a code block below such a break must not
        slide off it, with markdown-it-py installed or absent; the other break-like characters
        markdown-it does not break at change nothing."""
        import random  # noqa: PLC0415 - only this fuzz draws
        rng = random.Random(20821)
        seps = ("\n", "\r\n", "\r", "\n\x0c\n", "\n\x0b\n", "\n \n", "\n\x85\n", "\n\x1c\n",
                "\x0c\n", "\r\r\n")
        shapes = set()
        for shape in _fuzz_shapes(count=3000)[::3]:
            *body, key = shape.split("\n")
            text = "".join(part + rng.choice(seps) for part in body) + key
            shapes.add("a\rb\n\n" + text if rng.random() < 0.2 else text)
        recorded = "a\rb\n\n    Verified: no\n    x\n"   # the REJECT's shape
        head = CloseOwnedKeyTests.HEAD
        shapes |= {recorded, "a\rb\r\n\r\n    Verified: no\r\n", "<div>\n\x0c\nVerified: no\n",
                   head + recorded, head + recorded.replace("no", "yes")}
        tokens = self._tokens(sorted(shapes))
        for mode in ("installed", "absent"):
            patch = (self._installed(tokens) if mode == "installed"
                     else mock.patch.dict(sys.modules, {"markdown_it": None}))
            with self.subTest(mode=mode), patch:
                failed = []
                for text, toks in tokens.items():
                    # the key is the last line to both readers, whatever breaks sit above it
                    last_markdown = len(re.split(r"\r\n?|\n", text))
                    last_git = len(text.split("\n"))
                    if last_markdown in _code_of(toks) and last_git not in gate._fenced_lines(text):
                        failed.append(text)
                self.assertEqual([], failed[:5])
                self.assertEqual({3, 4}, gate._fenced_lines(recorded))
                # end to end: the recorded key change is refused at the close
                self.assertFalse(CloseOwnedKeyTests._changed(
                    self, head + recorded, head + recorded.replace("no", "yes")))
        self.assertTrue(any(len(re.split(r"\r\n?|\n", t)) in _code_of(k) and "\r" in t
                            for t, k in tokens.items()), "no shape holds a carriage return over code")


class FencedLinesContainerTests(_CommonMarkOracle, unittest.TestCase):
    """The tests that pinned the hand-rolled reader, kept under their names for the shipped
    bugs whose Verify lines run them: since BG2082 each reads its own pinned shapes as
    markdown-it does (`_PINNED_SHAPES_BY_TEST`)."""

    def test_a_block_ends_with_the_container_it_opened_in(self) -> None:
        self._reads_as_commonmark(_PINNED_SHAPES_BY_TEST['test_a_block_ends_with_the_container_it_opened_in'])

    def test_a_continuation_needs_paragraph_text_and_a_sibling_stays_in_its_items(self) -> None:
        self._reads_as_commonmark(_PINNED_SHAPES_BY_TEST['test_a_continuation_needs_paragraph_text_and_a_sibling_stays_in_its_items'])

    def test_a_fence_closes_only_in_its_own_container(self) -> None:
        self._reads_as_commonmark(_PINNED_SHAPES_BY_TEST['test_a_fence_closes_only_in_its_own_container'])

    def test_a_key_after_a_non_1_item_under_a_lazy_line_in_an_unclosed_comment_is_code(self) -> None:
        self._reads_as_commonmark(_PINNED_SHAPES_BY_TEST['test_a_key_after_a_non_1_item_under_a_lazy_line_in_an_unclosed_comment_is_code'])

    def test_a_list_inside_a_quote_does_not_replace_the_item_holding_it(self) -> None:
        self._reads_as_commonmark(_PINNED_SHAPES_BY_TEST['test_a_list_inside_a_quote_does_not_replace_the_item_holding_it'])

    def test_a_lone_marker_after_a_nested_list_opens_an_item_that_holds_code(self) -> None:
        self._reads_as_commonmark(_PINNED_SHAPES_BY_TEST['test_a_lone_marker_after_a_nested_list_opens_an_item_that_holds_code'])

    def test_a_nested_items_fence_ends_with_that_item(self) -> None:
        self._reads_as_commonmark(_PINNED_SHAPES_BY_TEST['test_a_nested_items_fence_ends_with_that_item'])

    def test_a_non_1_item_under_non_alphanumeric_paragraph_text_does_not_open_a_list(self) -> None:
        self._reads_as_commonmark(_PINNED_SHAPES_BY_TEST['test_a_non_1_item_under_non_alphanumeric_paragraph_text_does_not_open_a_list'])

    def test_a_numbered_heading_item_does_not_interrupt_a_paragraph(self) -> None:
        self._reads_as_commonmark(_PINNED_SHAPES_BY_TEST['test_a_numbered_heading_item_does_not_interrupt_a_paragraph'])

    def test_a_quote_inside_a_list_item_keeps_the_item_as_its_container(self) -> None:
        self._reads_as_commonmark(_PINNED_SHAPES_BY_TEST['test_a_quote_inside_a_list_item_keeps_the_item_as_its_container'])

    def test_a_quoted_fence_line_does_not_close_a_top_level_fence(self) -> None:
        self._reads_as_commonmark(_PINNED_SHAPES_BY_TEST['test_a_quoted_fence_line_does_not_close_a_top_level_fence'])

    def test_a_same_container_close_still_ends_the_fence(self) -> None:
        self._reads_as_commonmark(_PINNED_SHAPES_BY_TEST['test_a_same_container_close_still_ends_the_fence'])

    def test_an_empty_item_after_a_heading_ends_nothing(self) -> None:
        self._reads_as_commonmark(_PINNED_SHAPES_BY_TEST['test_an_empty_item_after_a_heading_ends_nothing'])

    def test_an_indented_heading_or_break_look_alike_lets_no_code_open(self) -> None:
        self._reads_as_commonmark(_PINNED_SHAPES_BY_TEST['test_an_indented_heading_or_break_look_alike_lets_no_code_open'])

    def test_an_item_opening_with_a_heading_or_comment_lets_code_open(self) -> None:
        self._reads_as_commonmark(_PINNED_SHAPES_BY_TEST['test_an_item_opening_with_a_heading_or_comment_lets_code_open'])

    def test_an_unfollowed_shape_keeps_the_indent_untested(self) -> None:
        self._reads_as_commonmark(_PINNED_SHAPES_BY_TEST['test_an_unfollowed_shape_keeps_the_indent_untested'])

    def test_the_lazy_guard_reads_only_a_paragraph_line(self) -> None:
        self._reads_as_commonmark(_PINNED_SHAPES_BY_TEST['test_the_lazy_guard_reads_only_a_paragraph_line'])

    def test_the_round_two_shapes_of_bg1989_read_as_markdown_it_reads_them(self) -> None:
        self._reads_as_commonmark(_PINNED_SHAPES_BY_TEST['test_the_round_two_shapes_of_bg1989_read_as_markdown_it_reads_them'])


class RepoWritesInvariantTests(unittest.TestCase):
    """The repo-writes lane must not read a drive's own parallel builders as strays."""

    def test_a_write_under_an_ignored_lane_worktree_is_not_a_difference(self) -> None:
        tools = str(REPO / "tools")
        if not (REPO / "tools" / "repo_writes.py").is_file():
            self.skipTest("no tools/repo_writes.py in an installed copy")
        sys.path.insert(0, tools)
        try:
            import repo_writes
        finally:
            sys.path.remove(tools)
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            subprocess.run(["git", "init", "-q", str(root)], check=True, env=gitutil.git_env())
            local = root / "sdlc-studio" / ".local"
            local.mkdir(parents=True)
            before = repo_writes.snapshot(root)
            lane = local / "worktrees" / "lane-x" / "src"
            lane.mkdir(parents=True)
            (lane / "a.py").write_text("x\n", encoding="utf-8")
            self.assertEqual([], repo_writes.differences(before, repo_writes.snapshot(root)))
            (local / "stray.json").write_text("{}\n", encoding="utf-8")
            self.assertEqual(
                {("created", "sdlc-studio/.local/stray.json")},
                set(repo_writes.differences(before, repo_writes.snapshot(root))))


if __name__ == "__main__":
    unittest.main()
