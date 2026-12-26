"""US1403: `sprint drive step` reads the load average and the outside test runs before it prints
a builder start, under `sprint.drive_load_mode` (wait | warn | off) and
`sprint.drive_load_threshold`; the one probe is `drive.load_probe`, which US1405 and US1470 call.

Each test fakes the load (`os.getloadavg`) and the outside runs (`drive._outside_test_runs`).
"""
# test-census-subject: .claude/skills/sdlc-studio/scripts/lib/drive.py
from __future__ import annotations

import ast
import subprocess
import sys
import tempfile
import time
import unittest
import unittest.mock
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import gitutil
import test_sprint_drive as walk
import test_sprint_drive_step as stepfx
from lib import drive

SKILL = Path(__file__).resolve().parents[2]
DONE, NEXT = "US0001", "US0002"
RUNS = ["4242 pytest tests/test_big.py"]


class DriveLoadProbeTests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.root = Path(self._tmp.name)
        self.reads: list[str] = []

    def step(self, mode: str, load: float, threshold: float = 4.0) -> list[str]:
        """The lines `drive._next_prompt` prints after DONE is accepted, with the config at
        `mode` and `threshold`, a faked one-minute load and one faked outside pytest run."""
        def loadavg():
            self.reads.append("loadavg")
            return (load, 0.0, 0.0)

        def outside(*_a, **_k):
            self.reads.append("runs")
            return list(RUNS)

        conf = {"sprint.drive_load_mode": mode, "sprint.drive_load_threshold": threshold}
        done = {DONE: ("Done", True), NEXT: ("Ready", False)}
        brief = subprocess.CompletedProcess([], 0, "the brief\n", "")
        patches = [
            unittest.mock.patch.object(drive.os, "getloadavg", loadavg),
            unittest.mock.patch.object(drive, "_outside_test_runs", outside),
            unittest.mock.patch.object(drive, "_configured", lambda _r, key, default=None:
                                       conf.get(key, default)),
            unittest.mock.patch.object(drive, "waves", lambda *_a: [[DONE, NEXT]]),
            unittest.mock.patch.object(drive, "_status", lambda _r, u, *_a: done[u]),
            unittest.mock.patch.object(drive, "_taken", lambda *_a: {}),
            unittest.mock.patch.object(drive, "_affects", lambda *_a: set()),
            unittest.mock.patch.object(drive, "_save", lambda *_a: None),
            unittest.mock.patch.object(drive, "run_script", lambda *_a, **_k: brief),
            unittest.mock.patch.object(drive, "_prompt", lambda r, n, t: r / n),
        ]
        for p in patches:
            p.start()
            self.addCleanup(p.stop)
        return drive._next_prompt(self.root, DONE, {"batch": [DONE, NEXT]}, {})  # noqa: SLF001

    def test_under_threshold_prints_normally(self) -> None:
        """AC1. MUTANTS: the over test read as >= so load at the threshold warns; a warning
        printed whatever the load."""
        out = self.step("wait", 1.0)
        self.assertEqual([f"{NEXT}: the next unit's builder prompt:",
                          str(self.root / f"{NEXT}-build.txt")], out)
        self.assertFalse(drive.load_probe(self.root, "wait", 4.0, load=4.0, runs=[])["over"])

    def test_over_threshold_wait_withholds_the_start(self) -> None:
        """AC2. MUTANTS: wait prints the prompt; the load or the outside run left unnamed."""
        out = self.step("wait", 9.5)
        text = "\n".join(out)
        self.assertIn("9.5", text)
        self.assertIn("4242 pytest tests/test_big.py", text)
        self.assertIn("waiting", text)
        self.assertNotIn("builder prompt:", text)
        self.assertNotIn("-build.txt", text)

    def test_over_threshold_warn_prints_with_a_warning(self) -> None:
        """AC3. MUTANTS: warn withholds the prompt; the warning drops the load or the runs."""
        out = self.step("warn", 9.5)
        text = "\n".join(out)
        self.assertIn("WARNING", text)
        self.assertIn("9.5", text)
        self.assertIn("4242 pytest tests/test_big.py", text)
        self.assertEqual(f"{NEXT}: the next unit's builder prompt:", out[-2])
        self.assertEqual(str(self.root / f"{NEXT}-build.txt"), out[-1])

    def test_off_skips_the_probe_and_the_keys_are_documented(self) -> None:
        """AC4. MUTANTS: off still reads the load; off still reads the runs; a key missing
        from either file."""
        out = self.step("off", 99.0)
        self.assertEqual(f"{NEXT}: the next unit's builder prompt:", out[0])
        self.assertEqual([], self.reads)
        # an unquoted `off` in YAML is the boolean False, which reads as off, not as warn
        self.assertEqual("off", drive.load_probe(self.root, False, 4.0)["mode"])
        self.assertEqual("warn", drive.load_probe(self.root, "loud", 4.0)["mode"])
        defaults = (SKILL / "templates" / "config-defaults.yaml").read_text(encoding="utf-8")
        reference = (SKILL / "reference-config.md").read_text(encoding="utf-8")
        for page in (defaults, reference):
            for key in ("drive_load_threshold", "drive_load_mode"):
                self.assertIn(key, page)
            for value in ("wait", "warn", "off"):
                self.assertIn(value, page)
        self.assertRegex(reference, r"`sprint\.drive_load_mode`.*wait.*warn.*off")

    def test_the_probe_is_a_single_importable_function(self) -> None:
        """AC5. MUTANTS: a second reader of the load average in the module; the probe
        defined at a nested level."""
        src = (Path(drive.__file__)).read_text(encoding="utf-8")
        tree = ast.parse(src)
        top = [n.name for n in tree.body if isinstance(n, ast.FunctionDef)]
        self.assertEqual(1, top.count("load_probe"))
        self.assertEqual(1, src.count("os.getloadavg("))
        self.assertTrue(callable(drive.load_probe))
        got = drive.load_probe(self.root, "wait", 4.0, load=1.0, runs=[])
        self.assertEqual({"mode", "threshold", "load", "runs", "over"}, set(got))
        self.assertFalse(got["over"])
        self.assertTrue(drive.load_probe(self.root, "wait", 4.0, load=4.5, runs=[])["over"])


class LoadProbeExcludeTests(unittest.TestCase):
    def test_the_probe_hands_its_exclusions_to_the_run_scan(self) -> None:
        """MUTANT: the probe scans without the caller's `exclude`."""
        seen = []
        with unittest.mock.patch.object(drive, "_outside_test_runs",
                                        lambda exclude=(): seen.append(set(exclude)) or []):
            drive.load_probe(Path("."), "warn", 4.0, load=9.0, exclude={7, 8})
        self.assertEqual([{7, 8}], seen)


class DriveWaitResumeTests(stepfx._StepFixture):  # noqa: SLF001
    """The real `sprint drive step`, run twice over one hand-back, under mode wait."""

    def config(self) -> str:
        return ("review:\n  author_self_check: block\n"
                "sprint:\n  drive_load_mode: wait\n  drive_load_threshold: 4.0\n")

    def step_under(self, load: float) -> tuple[int, str, str]:
        with unittest.mock.patch.object(drive.os, "getloadavg", lambda: (load, 0.0, 0.0)), \
                unittest.mock.patch.object(drive, "_outside_test_runs", lambda *a, **k: list(RUNS)):
            return self.step("ra")

    def accepted_and_waiting(self) -> None:
        for agent, unit, body in (("a1", stepfx.A, "A = 2\n"), ("b1", stepfx.B, "B = 2\n")):
            self.builder(agent, unit, body)
            rc, out, err = self.step(agent)
            self.assertEqual(0, rc, out + err)
        self.verdict(stepfx.A, stepfx.APPROVE, by="ra")

    def test_a_withheld_start_is_printed_by_the_same_step_run_again(self) -> None:
        """MUTANTS: the hold leaves the unit done so the re-run is refused; the re-run holds
        again under a quiet load."""
        self.accepted_and_waiting()
        rc, out, err = self.step_under(9.0)
        self.assertEqual(0, rc, out + err)
        self.assertIn("waiting:", out)
        self.assertNotIn("builder prompt:", out)
        self.assertEqual("Done", self.status_at(stepfx.A))
        # still loaded: the re-run holds again, with the same words
        rc, out, err = self.step_under(9.0)
        self.assertEqual(0, rc, out + err)
        self.assertIn("waiting:", out)
        self.assertNotIn("builder prompt:", out)
        # the load has fallen: the re-run starts the held agent, as the message says
        rc, out, err = self.step_under(1.0)
        self.assertEqual(0, rc, out + err)
        self.assertNotIn("waiting:", out)
        prompt = Path(self.last(out))
        self.assertTrue(prompt.is_file(), out + err)
        self.assertIn(f"Unit: {stepfx.C} ", prompt.read_text(encoding="utf-8"))

    def test_a_quiet_load_starts_the_agent_at_the_first_run(self) -> None:
        """Positive control: with no hold the first run prints the prompt, so the re-run test
        reads the same prompt a hold only delays."""
        self.accepted_and_waiting()
        rc, out, err = self.step_under(1.0)
        self.assertEqual(0, rc, out + err)
        self.assertIn(f"Unit: {stepfx.C} ", Path(self.last(out)).read_text(encoding="utf-8"))

    def test_the_probe_leaves_out_the_pids_a_caller_names(self) -> None:
        """A caller inside a test run passes `exclude`, so a sibling run of its own is not
        listed; a pytest the caller did not name still is."""
        child = subprocess.Popen(["bash", "-c", "exec -a pytest sleep 30"])  # noqa: S603, S607
        self.addCleanup(child.wait)
        self.addCleanup(child.kill)
        listed = lambda **kw: {int(r.split()[0]) for r in drive._outside_test_runs(**kw)}  # noqa: E731, SLF001
        for _ in range(50):  # the exec has replaced the shell once its name reads pytest
            if child.pid in listed():
                break
            time.sleep(0.02)
        self.assertIn(child.pid, listed())
        self.assertNotIn(child.pid, listed(exclude={child.pid}))


class HeadlessDriveLoadTests(walk._DriveFixture):  # noqa: SLF001
    """The real `sprint drive --harness` reads the load before each builder start (BG2230)."""

    UNITS = {stepfx.A: ["src/a.py"], stepfx.B: ["src/b.py"]}
    WAVES = [[stepfx.A, stepfx.B]]
    mode = "wait"

    def config(self) -> str:
        return ("review:\n  author_self_check: block\n"
                f"sprint:\n  drive_load_mode: '{self.mode}'\n  drive_load_threshold: 4.0\n")

    def under(self, mode: str, *loads: float) -> tuple[int, str, list[float]]:
        """One headless drive under `mode`, the load readings taken from `loads` in turn (the
        last repeating): its exit, its output and the readings it took."""
        self.mode = mode
        walk._write(self.root, "sdlc-studio/.config.yaml", self.config())  # noqa: SLF001
        gitutil.git(["commit", "-q", "--allow-empty", "-am", "chore: mode"], self.root)
        read: list[float] = []

        def loadavg():
            read.append(loads[min(len(read), len(loads) - 1)])
            return (read[-1], 0.0, 0.0)

        with unittest.mock.patch.object(drive.os, "getloadavg", loadavg), \
                unittest.mock.patch.object(drive, "_outside_test_runs", lambda *a, **k: list(RUNS)):
            rc, out, err = self.drive()
        return rc, out + err, read

    def built(self) -> list[str]:
        return [u for u in (stepfx.A, stepfx.B)
                if (self.root / drive.lanes.RUN_WORKTREES / f"lane-{u.lower()}").exists()
                or self.status_at(u) == "Done"]

    def test_the_headless_drive_reads_the_load_before_each_builder(self) -> None:
        """AC1. MUTANTS: the walk reads no load; `wait` starts the builder anyway; a held wave
        printed as ended; one reading stands for every builder."""
        rc, text, read = self.under("wait", 9.5)
        self.assertEqual(0, rc, text)
        self.assertEqual(2, len(read), text)
        for unit in (stepfx.A, stepfx.B):
            self.assertIn(f"{unit}: waiting: the one-minute load average is 9.50", text)
        self.assertIn("4242 pytest tests/test_big.py", text)
        self.assertIn("sprint.py drive --harness claude", text)
        self.assertNotIn("DRIVE STOPPED", text)
        self.assertEqual([], self.sessions(), text)
        rc, text, read = self.under("warn", 9.5)
        self.assertEqual(0, rc, text)
        self.assertEqual(2, len(read), text)
        for unit in (stepfx.A, stepfx.B):
            self.assertIn(f"{unit}: WARNING the one-minute load average is 9.50", text)
        self.assertEqual([stepfx.A, stepfx.B], self.built(), text)

    def test_off_reads_nothing(self) -> None:
        rc, text, read = self.under("off", 99.0)
        self.assertEqual(0, rc, text)
        self.assertEqual([], read)
        self.assertEqual([stepfx.A, stepfx.B], self.built(), text)

    def test_the_pages_name_both_commands(self) -> None:
        """AC2. MUTANT: the configuration row names `drive step` alone."""
        row = next(ln for ln in (SKILL / "reference-config.md").read_text(encoding="utf-8")
                   .splitlines() if ln.startswith("| `sprint.drive_load_mode`"))
        for command in ("`sprint drive step`", "`sprint drive --harness <cli>`"):
            self.assertIn(command, row)


if __name__ == "__main__":
    unittest.main()
