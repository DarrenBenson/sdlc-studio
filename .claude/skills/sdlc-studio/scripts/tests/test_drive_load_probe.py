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
import unittest
import unittest.mock
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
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


if __name__ == "__main__":
    unittest.main()
