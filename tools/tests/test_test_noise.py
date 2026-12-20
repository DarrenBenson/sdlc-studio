"""Unit tests for tools/test_noise.py - the green-run noise detector (RED first).

The class these lock: a PASSING suite must say nothing. A diagnostic that escapes an
expected-failure fixture trains everyone to skim past `error`, which is the reflex that
lets a real one through. The shipped detector matched exactly one shape - `ERROR` or
`WARN` followed by an absolute path - and caught almost none of the 233 lines this repo's own suite
was leaking, because the real leaks are lowercase `error:`, `warning:`, `usage:` and
tool-prefixed messages.
"""
from __future__ import annotations

import importlib.util
import os
import sys
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent.parent / "test_noise.py"


def _load():
    spec = importlib.util.spec_from_file_location("test_noise", SCRIPT)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    sys.modules["test_noise"] = mod
    spec.loader.exec_module(mod)
    return mod


tn = _load()

# Real lines this repo's suite printed during a fully green run.
OBSERVED_LEAKS = [
    "error: reviewer == author - independence is the floor; a self-review never clears",
    "command_audit: 1 broken tool(s) (--strict)",
    "warning: could not load .config.yaml (config loading needs PyYAML); using defaults",
    "sprint-review refused: reviewer 'bob' == author - a sprint-level self-review",
    "usage: python3 -m unittest record [-h] --unit UNIT",
    "issue #42 not found via gh for CR-0002; skipping",
    "gh issue create failed: denied",
    "failed to create issue for CR-0001",
    "ERROR   /tmp/x/sdlc-studio/bugs/BG0001-x.md: [evidence-present] bug has no evidence",
    "WARN    /tmp/x/sdlc-studio/bugs/BG0002-y.md: [pseudo-verify] line 36",
]

# Lines a unittest run legitimately prints. Flagging any of these would make the gate
# fire on every green run, which is how a guard gets switched off.
RUNNER_OUTPUT = [
    "....................",
    "..s..x..",
    "----------------------------------------------------------------------",
    "======================================================================",
    "Ran 3048 tests in 116.245s",
    "OK",
    "OK (skipped=1)",
    "FAILED (failures=2)",
    "",
    "FAIL: test_thing (tests.test_x.ThingTests.test_thing)",
    "ERROR: test_other (tests.test_x.OtherTests.test_other)",
    "Traceback (most recent call last):",
    '  File "/x/tests/test_x.py", line 12, in test_thing',
    "    self.assertEqual(1, 2)",
    "AssertionError: 1 != 2",
    "During handling of the above exception, another exception occurred:",
]


class NoiseShapeDetectorTests(unittest.TestCase):
    """AC2: the detector catches the leak shapes this suite actually produces."""

    def test_every_observed_leak_is_detected(self) -> None:
        missed = [l for l in OBSERVED_LEAKS if not tn.leaked_lines(l)]
        self.assertEqual(missed, [], f"{len(missed)} real leak shape(s) undetected")

    def test_no_runner_output_is_flagged(self) -> None:
        false = [l for l in RUNNER_OUTPUT if tn.leaked_lines(l)]
        self.assertEqual(false, [], f"{len(false)} legitimate runner line(s) flagged")

    def test_the_original_single_shape_still_matches(self) -> None:
        """The shape the shipped guard caught must not be lost while broadening."""
        self.assertTrue(tn.leaked_lines("ERROR   /tmp/x/a.md: [rule] message"))
        self.assertTrue(tn.leaked_lines("WARN    /tmp/x/a.md: [rule] message"))

    def test_a_multiline_block_returns_each_leak_once(self) -> None:
        text = "\n".join(["....", "error: boom", "OK", "warning: hmm", "Ran 3 tests in 0.1s"])
        self.assertEqual(tn.leaked_lines(text), ["error: boom", "warning: hmm"])

    def test_a_clean_run_returns_nothing(self) -> None:
        self.assertEqual(tn.leaked_lines("\n".join(RUNNER_OUTPUT)), [])

    def test_an_assertion_message_mentioning_error_is_not_a_leak(self) -> None:
        """A failure's own text is the runner reporting, not a tool leaking."""
        self.assertEqual(tn.leaked_lines("AssertionError: error: expected this"), [])

    def test_detection_is_anchored_not_substring(self) -> None:
        """A sentence merely containing the word must not fire, or the gate cries wolf."""
        self.assertEqual(tn.leaked_lines("the parser reports an error: this is prose"), [])


class RunnerExclusionCannotSwallowLeaksTests(unittest.TestCase):
    """The exclusion list is the dangerous half: anything it swallows is invisible for ever.

    The first version excluded `\\s.*` (ANY indented line) and `\\w*(?:Error|...)` where the
    `\\w*` matches empty. So indenting a leak, or capitalising it, disarmed the gate - the
    same shape as a vacuity gate any tool printing "N passed" could switch off. Two real
    leaks in this repo's own suite were invisible purely because they were indented.
    """

    DISARMED = [
        "  error: leaked at /tmp/x",                       # indented
        "\terror: leaked at /tmp/x",                       # tab-indented
        "Error: leaked at /tmp/x",                         # capitalised
        "ERROR: gh issue create failed",                   # upper-case
        "  warning: /tmp/x/LESSONS-SUMMARY.md does not exist",
        "capacity: this batch does not fit. Cut it, or raise the appetite deliberately",
    ]

    def test_indenting_or_capitalising_a_leak_does_not_hide_it(self) -> None:
        missed = [l for l in self.DISARMED if not tn.leaked_lines(l)]
        self.assertEqual(missed, [], f"{len(missed)} leak(s) disarmed by the exclusion list")

    def test_the_runner_s_own_failure_header_is_still_excluded(self) -> None:
        """`ERROR: test_x (a.b.C.test_x)` is unittest naming a test, not a tool leaking.
        Distinguished by SHAPE - name then a dotted path in brackets - not by the word."""
        self.assertEqual(tn.leaked_lines("ERROR: test_thing (tests.test_x.T.test_thing)"), [])
        self.assertEqual(tn.leaked_lines("FAIL: test_thing (tests.test_x.T.test_thing)"), [])

    def test_an_exception_repr_is_excluded_but_a_bare_Error_is_not(self) -> None:
        """`AssertionError:` is a Python repr. A bare `Error:` is nobody's exception."""
        self.assertEqual(tn.leaked_lines("AssertionError: 1 != 2"), [])
        self.assertEqual(tn.leaked_lines("ValueError: bad input"), [])
        self.assertTrue(tn.leaked_lines("Error: something a tool printed"))


class NoiseBaselineTests(unittest.TestCase):
    """The ratchet. This repo leaks 233 lines today; requiring zero before the gate can
    run at all would mean the gate never runs, which is the state it is in now. The
    baseline grandfathers the current count and fails on an INCREASE, so the debt is
    visible and cannot grow."""

    def test_a_count_at_the_baseline_passes(self) -> None:
        self.assertTrue(tn.within_baseline(233, 233))

    def test_a_count_below_the_baseline_passes(self) -> None:
        self.assertTrue(tn.within_baseline(200, 233))

    def test_a_count_above_the_baseline_fails(self) -> None:
        self.assertFalse(tn.within_baseline(284, 233))

    def test_no_baseline_means_zero_tolerated(self) -> None:
        """A project adopting the gate clean must not inherit a silent allowance."""
        self.assertFalse(tn.within_baseline(1, None))
        self.assertTrue(tn.within_baseline(0, None))

# ---- BG0644: the ratchet holds a selection to the SUM of its modules' budgets ----------------

REPO = Path(__file__).resolve().parents[2]
SKILL_TESTS = REPO / "tools" / "skill-tests.sh"


def _leaky_module(n_leaks: int) -> str:
    """A passing test module whose tests print `n_leaks` warning-shaped lines to stderr."""
    body = ["import sys, unittest", "", "", "class Leaky(unittest.TestCase):"]
    for i in range(max(n_leaks, 1)):
        line = 'sys.stderr.write("warning: fixture leak\\n")' if i < n_leaks else "pass"
        body += [f"    def test_{i}(self):", f"        {line}", ""]
    return "\n".join(body) + "\n"


def _git(cwd: Path, *args: str) -> None:
    import subprocess
    subprocess.run(["git", "-C", str(cwd), *args], check=True, capture_output=True, text=True,
                   env={**os.environ, "GIT_CONFIG_GLOBAL": "/dev/null", "GIT_CONFIG_SYSTEM": "/dev/null",
                        "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t", "GIT_COMMITTER_NAME": "t",
                        "GIT_COMMITTER_EMAIL": "t@t"})


class _BudgetFixture:
    """A throwaway skill tree with leaky test modules and a COMMITTED budget file in its own repo."""

    def __init__(self, leaks: dict[str, int], budget: dict[str, int]) -> None:
        import json, tempfile
        self.tmp = Path(tempfile.mkdtemp(prefix="noise_budget_"))
        self.skill = self.tmp / "skill"
        (self.skill / "tests").mkdir(parents=True)
        for mod, n in leaks.items():
            (self.skill / "tests" / f"{mod}.py").write_text(_leaky_module(n), encoding="utf-8")
        self.repo = self.tmp / "repo"
        self.repo.mkdir()
        _git(self.repo, "init", "-q", "-b", "main")
        self.budget = self.repo / "test-noise-baseline.json"
        self.budget.write_text(json.dumps(budget), encoding="utf-8")
        _git(self.repo, "add", "-A"); _git(self.repo, "commit", "-q", "-m", "budget")

    def run_script(self, *mods: str, budget_path=None):
        import subprocess
        env = {**os.environ, "TEST_NOISE_BUDGET_FILE": str(budget_path or self.budget)}
        return subprocess.run(["bash", str(SKILL_TESTS), str(self.skill), *mods],
                              capture_output=True, text=True, env=env, cwd=str(REPO), timeout=600)

    def cleanup(self) -> None:
        import shutil
        shutil.rmtree(self.tmp, ignore_errors=True)


class SelectionBudgetTests(unittest.TestCase):
    """BG0644 AC1-AC3, through `tools/skill-tests.sh` over a fixture suite."""

    def test_a_selection_over_its_summed_budget_refuses_through_the_script(self) -> None:
        """AC1. MUTANTS: (1) hold the selection to `_total` - today's absolute check in the new
        file's clothing (8 leaks under a total of 20 passes); (2) hold the selection to the
        LARGEST selected entry (the printed figure names 3, not 6); (3) print the count and
        budget without the leaked lines."""
        fx = _BudgetFixture({"test_a": 4, "test_b": 4}, {"_total": 20, "test_a": 3, "test_b": 3})
        try:
            r = fx.run_script("test_a.py", "test_b.py")
            out = r.stdout + r.stderr
            self.assertNotEqual(0, r.returncode, out)
            self.assertIn("summed budget of 6", out, out)
            self.assertIn("test_a=3", out); self.assertIn("test_b=3", out)
            self.assertIn("printed 8 diagnostic line(s)", out, out)
            # The script echoes the suite's own output BEFORE the noise report, so the leaked
            # line is asserted inside the report, not anywhere in the combined output.
            report = out.split("test-noise: a PASSING run printed", 1)[1]
            self.assertIn("warning: fixture leak", report, "the leaked lines were not listed in the report:\n" + out)
            self.assertIn("recorded in", report, "the refusal does not name the budget file:\n" + out)
        finally:
            fx.cleanup()

    def test_a_full_run_over_the_total_still_refuses(self) -> None:
        """AC2. MUTANT: apply no ceiling when no selection is given."""
        fx = _BudgetFixture({"test_a": 4, "test_b": 4}, {"_total": 5, "test_a": 9, "test_b": 9})
        try:
            r = fx.run_script()
            out = r.stdout + r.stderr
            self.assertNotEqual(0, r.returncode, out)
            self.assertIn("full-run total of 5", out, out)
        finally:
            fx.cleanup()

    def test_a_run_within_budget_passes_and_an_unrecorded_module_contributes_zero(self) -> None:
        """AC3. MUTANTS: (1) refuse whenever the count is above zero (the within-budget run dies);
        (2) default an unrecorded module's budget to the largest recorded entry (test_c, with 2
        leaks against a largest entry of 3, would pass). The within-budget count (4) sits strictly
        between the largest selected entry (3) and the sum (6), so AC1's largest-entry mutant also
        dies here on a VERDICT."""
        fx = _BudgetFixture({"test_a": 2, "test_b": 2, "test_c": 2},
                            {"_total": 20, "test_a": 3, "test_b": 3})
        try:
            ok = fx.run_script("test_a.py", "test_b.py")
            self.assertEqual(0, ok.returncode, ok.stdout + ok.stderr)
            self.assertIn("declared debt, not a new leak", ok.stdout + ok.stderr)
            alone = fx.run_script("test_c.py")
            out = alone.stdout + alone.stderr
            self.assertNotEqual(0, alone.returncode, out)
            self.assertIn("no entry, contributing zero: test_c", out, out)
        finally:
            fx.cleanup()


class BudgetShrinksOnlyTests(unittest.TestCase):
    """BG0644 AC4-AC5: `budget-check` against the committed file, and its callers."""

    def _check(self, path) -> tuple[int, str]:
        import subprocess
        r = subprocess.run([sys.executable, str(SCRIPT), "--budget-check", str(path)],
                           capture_output=True, text=True)
        return r.returncode, r.stdout + r.stderr

    def test_a_raised_or_new_module_budget_is_refused_and_a_shrink_is_accepted(self) -> None:
        """AC4. MUTANTS: (1) compare the committed and working sets of entry NAMES only (a raised
        count passes); (2) refuse every difference from the committed file (a lowered entry is
        refused too)."""
        import json
        fx = _BudgetFixture({"test_a": 1}, {"_total": 10, "test_a": 3, "test_b": 2})
        try:
            def write(d):
                fx.budget.write_text(json.dumps(d), encoding="utf-8")
            write({"_total": 10, "test_a": 4, "test_b": 2})
            rc, out = self._check(fx.budget); self.assertEqual(1, rc, out); self.assertIn("test_a raised 3 -> 4", out)
            write({"_total": 11, "test_a": 3, "test_b": 2})
            rc, out = self._check(fx.budget); self.assertEqual(1, rc, out); self.assertIn("_total raised 10 -> 11", out)
            write({"_total": 10, "test_a": 3, "test_b": 2, "test_c": 3})
            rc, out = self._check(fx.budget); self.assertEqual(1, rc, out); self.assertIn("new entry test_c=3", out)
            for accepted in ({"_total": 9, "test_a": 2, "test_b": 2},      # lowered
                             {"_total": 10, "test_a": 3},                   # vanished
                             {"_total": 10, "test_a": 3, "test_b": 2, "test_c": 0}):  # new at zero
                write(accepted)
                rc, out = self._check(fx.budget); self.assertEqual(0, rc, out)
            fresh = fx.tmp / "fresh"; fresh.mkdir(); _git(fresh, "init", "-q", "-b", "main")
            (fresh / "b.json").write_text(json.dumps({"_total": 1, "x": 1}), encoding="utf-8")
            rc, out = self._check(fresh / "b.json"); self.assertEqual(0, rc, "an introduced file was refused:\n" + out)
            bare = fx.tmp / "bare"; bare.mkdir()
            (bare / "b.json").write_text(json.dumps({"_total": 1}), encoding="utf-8")
            rc, out = self._check(bare / "b.json"); self.assertEqual(1, rc, out); self.assertIn("not inside a git work tree", out)
            # a committed version that is not a budget is refused by name, never read as absent
            corrupt = fx.tmp / "corrupt"; corrupt.mkdir(); _git(corrupt, "init", "-q", "-b", "main")
            (corrupt / "b.json").write_text("[1, 2]", encoding="utf-8")
            _git(corrupt, "add", "-A"); _git(corrupt, "commit", "-q", "-m", "bad")
            (corrupt / "b.json").write_text(json.dumps({"_total": 1}), encoding="utf-8")
            rc, out = self._check(corrupt / "b.json"); self.assertEqual(1, rc, out); self.assertIn("not a budget", out)
            (corrupt / "b.json").write_text("{not json", encoding="utf-8"); _git(corrupt, "add", "-A"); _git(corrupt, "commit", "-q", "-m", "worse")
            (corrupt / "b.json").write_text(json.dumps({"_total": 1}), encoding="utf-8")
            rc, out = self._check(corrupt / "b.json"); self.assertEqual(1, rc, out); self.assertIn("is not JSON", out)
            # a note key is allowed and ignored by the arithmetic
            write({"_note": "why", "_total": 10, "test_a": 3, "test_b": 2})
            rc, out = self._check(fx.budget); self.assertEqual(0, rc, out)
        finally:
            fx.cleanup()

    def test_the_script_and_this_tree_both_run_budget_check(self) -> None:
        """AC5. MUTANTS: (1) remove the `budget-check` invocation from the script; (2) move it after
        the suite (a `Ran N tests` line precedes the refusal); (3) fall back to the scalar when the
        budget file is unreadable (an absent path runs the suite instead of refusing)."""
        import json
        fx = _BudgetFixture({"test_a": 1}, {"_total": 10, "test_a": 3})
        try:
            fx.budget.write_text(json.dumps({"_total": 10, "test_a": 4}), encoding="utf-8")
            r = fx.run_script("test_a.py")
            out = r.stdout + r.stderr
            self.assertNotEqual(0, r.returncode, out)
            self.assertIn("test_a raised 3 -> 4", out, out)
            self.assertNotIn("Ran ", out, "the suite ran before the budget was checked:\n" + out)
            absent = fx.run_script("test_a.py", budget_path=fx.tmp / "no-such-budget.json")
            out = absent.stdout + absent.stderr
            self.assertNotEqual(0, absent.returncode, out)
            self.assertIn("cannot be read", out, out)
            rc, out = self._check(fx.tmp / "no-such-budget.json")
            self.assertEqual(2, rc, "an unreadable budget file must exit 2 by the tool's own contract:\n" + out)
            self.assertNotIn("Ran ", out, "an unreadable budget fell back to running the suite:\n" + out)
        finally:
            fx.cleanup()
        rc, out = self._check(REPO / "tools" / "test-noise-baseline.json")
        self.assertEqual(0, rc, "this tree's budget file has grown against HEAD:\n" + out)


RUN_SUITE = REPO / "tools" / "run-suite.sh"
SKILL_TESTS_DIR = ".claude/skills/sdlc-studio/scripts/tests"


class OneNoiseGateTests(unittest.TestCase):
    """US1264: the push's noise gate and CI's unittest check hold a green run to one rule, kept in
    tools/test_noise.py, and tools/run-suite.sh holds no second copy of it."""

    def _push_tree(self, leaks: int, budget: dict, detector=None) -> Path:
        """A project tree with one skill test module leaking `leaks` lines, this repository's
        run-suite.sh and test_noise.py (its detector optionally rewritten), and the budget."""
        import json, tempfile
        d = tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        root = Path(d.name)
        (root / SKILL_TESTS_DIR).mkdir(parents=True)
        (root / SKILL_TESTS_DIR / "test_a.py").write_text(_leaky_module(leaks), encoding="utf-8")
        (root / "tools").mkdir()
        src = (REPO / "tools" / "test_noise.py").read_text(encoding="utf-8")
        if detector:
            old, new = detector
            self.assertEqual(1, src.count(old), "premise: the detector text moved")
            src = src.replace(old, new)
        (root / "tools" / "test_noise.py").write_text(src, encoding="utf-8")
        (root / "tools" / "test-noise-baseline.json").write_text(json.dumps(budget), encoding="utf-8")
        _git(root, "init", "-q", "-b", "main")
        return root

    def _push(self, root: Path):
        import subprocess
        return subprocess.run(["bash", str(RUN_SUITE), "--noise-gate", sys.executable, "-B", "-m", "pytest",
                               "-q", "-p", "no:cacheprovider", f"{SKILL_TESTS_DIR}/test_a.py"],
                              cwd=root, capture_output=True, text=True, timeout=300)

    def test_ci_and_push_run_the_same_noise_gate_and_agree(self) -> None:
        """AC1. MUTANTS: (1) the push judges with its own count, not `verdict`; (2) the push's
        refusal drops the module that printed; (3) `main` judges by a ceiling other than
        `verdict`'s (a leak over budget passes CI); (4) the push passes a run over the budget."""
        budget = {"_total": 2, "test_a": 2}
        for leaks, refused in ((4, True), (2, False)):
            fx = _BudgetFixture({"test_a": leaks}, budget)
            self.addCleanup(fx.cleanup)
            ci = fx.run_script()
            root = self._push_tree(leaks, budget)
            push = self._push(root)
            self.assertEqual(refused, ci.returncode != 0,
                             f"CI's unittest check, {leaks} leaks:\n{ci.stdout}{ci.stderr}")
            self.assertEqual(refused, push.returncode != 0,
                             f"the push's noise gate, {leaks} leaks:\n{push.stdout}{push.stderr}")
            if refused:
                self.assertIn("test_a 4", push.stdout, "the push's refusal does not name the test module")
                self.assertIn("warning: fixture leak", push.stdout)
            else:
                self.assertIn("[PASS] green-run noise gate", push.stdout)
        # both verdicts come from the one function
        budget_map = tn.read_budget(_BudgetFixture({}, budget).budget)
        for count in (2, 3):
            self.assertEqual(count <= 2, tn.verdict(count, budget_map, None)[0])

    def test_run_suite_holds_no_second_copy_of_the_noise_gate(self) -> None:
        """AC2. MUTANTS: (1) the capture plugin is written inline in run-suite.sh again; (2) run-suite.sh
        reads `leaked_lines` or `budget_for` itself; (3) the push reads a detector of its own, so a
        change to test_noise.py's `_LEAK` alone leaves the push judging by the old rule."""
        text = RUN_SUITE.read_text(encoding="utf-8")
        for copy in ("pytest_runtest_logreport", "pytest_sessionfinish", "def ", "import json",
                     "leaked_lines", "budget_for", "read_budget", "NOISE_PLUGIN", "<<'PY'"):
            self.assertNotIn(copy, text, f"run-suite.sh holds its own `{copy}`: a second copy of the gate")
        self.assertIn("test_noise.py", text)
        # a change to the detector in tools/test_noise.py alone reaches the push
        base = self._push(self._push_tree(4, {"_total": 2, "test_a": 2}))
        self.assertNotEqual(0, base.returncode, "premise: the leaky fixture is refused\n" + base.stdout)
        blind = self._push_tree(4, {"_total": 2, "test_a": 2},
                                detector=("        if _LEAK.match(stripped):", "        if False:"))
        r = self._push(blind)
        self.assertEqual(0, r.returncode, "the push did not follow test_noise.py's detector:\n" + r.stdout)


class ShardedNoiseGateTests(unittest.TestCase):
    """The sharded run's noise gate: each shard records, one combine judges."""

    TESTS = Path(".claude") / "skills" / "sdlc-studio" / "scripts" / "tests"

    def _tree(self, tmp: Path, budget: dict) -> Path:
        import json
        root = tmp / "proj"
        (root / self.TESTS).mkdir(parents=True)
        (root / "tools").mkdir()
        for mod in ("test_a", "test_b"):
            (root / self.TESTS / f"{mod}.py").write_text(
                "def test_one():\n    print('warning: fixture leak')\n    print('warning: another')\n",
                encoding="utf-8")
        (root / "tools" / "test-noise-baseline.json").write_text(json.dumps(budget), encoding="utf-8")
        return root

    def _record(self, root: Path, record_dir: Path, module: str) -> None:
        """One shard: pytest over its module with the capture plugin armed, nothing judged."""
        import subprocess
        record_dir.mkdir(parents=True)
        plugin = tn.write_pytest_plugin(record_dir)
        env = {**os.environ, "SDLC_GREEN_NOISE_LOG": str(record_dir / "printed.jsonl"),
               "PYTEST_PLUGINS": tn.PYTEST_PLUGIN_NAME, "PYTHONPATH": str(record_dir)}
        self.assertTrue(Path(plugin).exists())
        r = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider",
                            str(self.TESTS / f"{module}.py")], cwd=root, env=env,
                           capture_output=True, text=True, timeout=120, check=False)
        self.assertEqual(0, r.returncode, r.stdout + r.stderr)

    def test_the_combine_judges_every_shard_once_and_refuses_a_missing_one(self) -> None:
        """AC4. MUTANTS: (1) judge each shard alone against `_total` (the union of 4 lines over a
        total of 3 passes); (2) judge fewer records than shards as a selection; (3) judge the union
        against the sum of module entries, not `_total`; (4) read a missing shard's record as
        silence."""
        import json
        import subprocess
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            tmp = Path(d)
            root = self._tree(tmp, {"_total": 3, "test_a": 9, "test_b": 9})
            records = tmp / "records"
            self._record(root, records / "noise-shard-1", "test_a")
            self._record(root, records / "noise-shard-2", "test_b")
            # each shard alone is under the total; together they are over it
            for one in ("noise-shard-1", "noise-shard-2"):
                rc, out = tn.judge_shard_logs(records / one, 1, root)
                self.assertEqual(0, rc, out)
            rc, out = tn.judge_shard_logs(records, 2, root)
            self.assertEqual(1, rc, out)
            self.assertIn("full run", out)
            self.assertIn("test_a", out)
            self.assertIn("test_b", out)
            self.assertIn("recorded full-run total of 3", out)
            # through the command the combine job runs
            cmd = [sys.executable, str(SCRIPT), "--judge-shards", str(records), "--shards", "2",
                   "--root", str(root)]
            red = subprocess.run(cmd, capture_output=True, text=True, check=False)
            self.assertEqual(1, red.returncode, red.stdout + red.stderr)
            # positive control: the same records within a budget that covers the union
            (root / "tools" / "test-noise-baseline.json").write_text(json.dumps({"_total": 4}), encoding="utf-8")
            green = subprocess.run(cmd, capture_output=True, text=True, check=False)
            self.assertEqual(0, green.returncode, green.stdout + green.stderr)
            self.assertIn("PASS", green.stdout)
            # a shard's record missing: refused as unjudgeable, naming the count, never judged
            missing = [sys.executable, str(SCRIPT), "--judge-shards", str(records / "noise-shard-1"),
                       "--shards", "2", "--root", str(root)]
            lost = subprocess.run(missing, capture_output=True, text=True, check=False)
            self.assertEqual(1, lost.returncode, lost.stdout + lost.stderr)
            self.assertIn("1 shard record(s)", lost.stdout)
            self.assertIn("2 shard(s)", lost.stdout)
            self.assertNotIn("PASS", lost.stdout)
            # the budget file is not changed here: a raised entry is still refused
            fx = _BudgetFixture({}, {"_total": 3})
            try:
                fx.budget.write_text(json.dumps({"_total": 4}), encoding="utf-8")
                self.assertEqual(["_total raised 3 -> 4: the budget may only fall - capture the leak instead"],
                                 tn.budget_check(fx.budget))
            finally:
                fx.cleanup()


def _check_every_collected_module_has_a_noise_budget_entry() -> None:
    """Every skill test module a full run collects is named in the budget file, so a module that
    starts leaking is held against its own entry rather than read as "no entry, contributing
    zero". The modules are collected as the judge does (`test_*.py` in the skill tests directory),
    and the file is read through the judge's own reader."""
    tests = REPO / SKILL_TESTS_DIR
    collected = sorted(p.stem for p in tests.glob("test_*.py"))
    assert len(collected) > 100, f"premise: the full run collects {len(collected)} module(s) from {tests}"
    budget = tn.read_budget(REPO / "tools" / "test-noise-baseline.json")
    missing = [m for m in collected if m not in budget]
    assert missing == [], (f"{len(missing)} collected test module(s) have no entry in "
                           f"tools/test-noise-baseline.json; record each at 0 or capture its leaks: "
                           + ", ".join(missing))
    for name in ("test_bug_reach", "test_finding_origin", "test_lean_report", "test_validate_bug_reach"):
        assert name in collected, f"premise: {name} is no longer a collected module"
        assert budget[name] == 0, f"{name} is budgeted at {budget[name]}, not 0"


def test_every_collected_module_has_a_noise_budget_entry() -> None:
    """BG2033 AC1 and AC2, as pytest collects them. MUTANTS: (1) drop one module's entry from the
    file; (2) collect nothing (the premise guard refuses a vacuous pass); (3) record a named module
    above zero."""
    _check_every_collected_module_has_a_noise_budget_entry()


class NoiseBudgetEntryTests(unittest.TestCase):
    """The same check as a class `unittest` loads by its dotted name, so the commit gate selects
    it as `tools/tests/test_test_noise.py::NoiseBudgetEntryTests` and it runs under pytest on the
    gate host and under the unittest lane where pytest is absent. It drives no pytest itself."""

    def test_every_collected_module_has_a_noise_budget_entry(self) -> None:
        _check_every_collected_module_has_a_noise_budget_entry()


if __name__ == "__main__":
    unittest.main()
