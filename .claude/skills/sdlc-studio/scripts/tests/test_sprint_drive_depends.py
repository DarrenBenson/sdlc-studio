"""No route offers or briefs a unit whose `Depends on` is open (US1376): `drive step`, the `drive`
walk, `lane brief` and `lane run`, each through the shipped command.

The fixture is `test_sprint_drive_step`'s repository and open run.
"""
# test-census-subject: .claude/skills/sdlc-studio/scripts/lib/drive.py
from __future__ import annotations

import sys
import tempfile
import threading
import types
import unittest
import unittest.mock
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gitutil
import test_sprint_drive as walk
import test_sprint_drive_step as step_fixture
from lib import drive, sdlc_md

A, B, C, D = step_fixture.A, step_fixture.B, step_fixture.C, step_fixture.D
MISSING = "US0999"


class _Fixture(step_fixture._StepFixture):  # noqa: SLF001
    def depend(self, unit: str, *on: str) -> None:
        path = sdlc_md.find_by_id(self.root, unit)[0]
        lines = path.read_text(encoding="utf-8").split("\n")
        lines.insert(2, f"> **Depends on:** {', '.join(on)}")
        path.write_text("\n".join(lines), encoding="utf-8")
        self.commit()

    def status(self, unit: str, status: str) -> None:
        path = sdlc_md.find_by_id(self.root, unit)[0]
        text = path.read_text(encoding="utf-8")
        was = sdlc_md.extract_field(text, "Status")
        path.write_text(text.replace(f"**Status:** {was}", f"**Status:** {status}"),
                        encoding="utf-8")
        self.commit()

    def commit(self) -> None:
        gitutil.git(["add", "-A", "--", "sdlc-studio"], self.root)
        gitutil.git(["commit", "-qm", "groom"], self.root)


class DependsTests(_Fixture):
    def test_no_route_starts_a_unit_whose_dependencies_are_open(self) -> None:
        self.depend(B, D, MISSING)
        open_said = f"{D} (Ready)"
        missing_said = f"{MISSING} (no artefact has that id)"

        rc, out, err = self.run_sprint("lane", "brief", "--units", B)
        self.assertEqual(2, rc, out + err)
        self.assertIn(f"REFUSED {B} waits on ", err)
        self.assertIn(open_said, err)
        self.assertIn(missing_said, err)
        self.assertNotIn(f"Unit: {B}", out)

        # beside a unit that can start, only the waiting one is refused
        rc, out, err = self.run_sprint("lane", "brief", "--units", B, C)
        self.assertEqual(2, rc, out + err)
        self.assertIn(f"Unit: {C}", out)
        self.assertNotIn(f"Unit: {B}\n", out)

        rc, out, err = self.run_sprint("lane", "run", "--units", B, "--harness", "claude")
        self.assertEqual(2, rc, out + err)
        self.assertIn(f"{B} waits on ", err)
        self.assertIn(open_said, err)

        rc, out, err = self.run_sprint("drive", "--harness", "claude")
        self.assertIn(f"{B}: not started; it waits on ", out, out + err)
        self.assertIn(missing_said, out)
        self.assertFalse((self.root / "sdlc-studio/.local/worktrees/lane-us0102").exists())
        self.assertNotIn(f"{B} build:", out)

    def test_each_route_offers_it_once_the_dependency_is_delivered(self) -> None:
        self.depend(B, D)
        self.status(D, "Done")
        rc, out, err = self.run_sprint("lane", "brief", "--units", B)
        self.assertEqual(0, rc, out + err)
        self.assertIn(f"Unit: {B}\n", out)
        rc, out, err = self.run_sprint("lane", "run", "--units", B, "--harness", "claude")
        self.assertNotIn("waits on", err, out)

    def test_the_walk_builds_a_later_wave_s_dependency_first(self) -> None:
        self.depend(B, D)
        real, started = drive._walk, {}

        def walked(w, unit):
            started[unit] = drive._status(self.root, D)[0]
            real(w, unit)

        with unittest.mock.patch.object(drive, "_walk", walked):
            rc, out, err = self.run_sprint("drive", "--harness", "claude")
        self.assertEqual(0, rc, out + err)
        # Read as each unit starts, not from the printed lines: the accept moves the unit before
        # its own line is printed, so on a loaded host the next unit's line can come first.
        self.assertEqual("Ready", started[D], out)
        self.assertEqual("Done", started[B], out)

    def share(self, *units: str) -> None:
        for unit in units:
            path = sdlc_md.find_by_id(self.root, unit)[0]
            text = path.read_text(encoding="utf-8")
            path.write_text(text.replace("> **Affects:** ", "> **Affects:** src/shared.py, "),
                            encoding="utf-8")
        self.commit()

    def test_a_shared_file_keeps_wave_order_while_the_earlier_unit_waits(self) -> None:
        self.depend(A, D)       # D is a later wave's, so the walk builds it first
        self.share(A, B)
        rc, out, err = self.run_sprint("drive", "--harness", "claude")
        self.assertEqual(0, rc, out + err)
        self.assertLess(out.index(f"{A} land: "), out.index(f"{B} build: "), out)

    def test_a_unit_a_listing_misses_is_not_started_early(self) -> None:
        """A directory listed while another process renames a file into it can leave out a file
        that is there: `unit` is then not found by the first `misses` looks after `arm`."""
        self.depend(A, D)
        self.share(A, B)
        real, left, asked = sdlc_md.find_by_id, {}, threading.Event()

        def listing(root, unit):
            if left.get(unit):
                left[unit] -= 1
                if left[unit] == 90:        # over more than one pass of the walk
                    asked.set()
                return None
            return real(root, unit)

        started = []

        def built(w, unit):
            started.append((unit, drive._status(self.root, D)[0]))
            if unit == D:
                left[A] = 100       # missed for as long as the dependency is not delivered
                w.landed.add(D)
                asked.wait(timeout=5)
                left[A] = 0
                self.status(D, "Done")
            w.landed.add(unit)

        with unittest.mock.patch.object(sdlc_md, "find_by_id", listing), \
                unittest.mock.patch.object(drive, "_walk", built):
            for unit in (A, D):
                left[unit] = 1
                self.assertEqual(f"{D} (Ready)", drive.open_dependencies(self.root, A), unit)
            left[A] = 1
            self.assertIn("src/shared.py", drive._affects(self.root, A))
            left[A] = 100
            self.assertEqual(f"{A} (no artefact has that id)",
                             drive.open_dependencies(self.root, A))
            left.clear()
            w = drive._Wave(self.root, "claude", None, None, [D, A, B])
            self.assertEqual([], drive._run_wave(w))
        self.assertEqual([D, A, B], [unit for unit, _ in started])
        self.assertEqual("Done", dict(started)[A])
        self.assertTrue(asked.is_set(), "the walk asked again while the listing missed it")

    def test_a_unit_that_can_never_start_holds_nothing_behind_it(self) -> None:
        self.depend(A, MISSING)
        self.share(A, B)
        rc, out, err = self.run_sprint("drive", "--harness", "claude")
        self.assertIn(f"{A}: not started; it waits on ", out, out + err)
        self.assertIn(f"{B} build: ", out, out + err)

    def test_a_repair_of_work_already_built_is_still_briefed(self) -> None:
        self.round_one_reject()
        self.depend(A, D)
        for argv in (("lane", "brief", "--units", A),
                     ("lane", "brief", "--repair", "--units", A)):
            rc, out, err = self.run_sprint(*argv)
            self.assertEqual(0, rc, out + err)
            self.assertNotIn("waits on", err)

    def test_a_dependency_closed_without_delivery_still_blocks(self) -> None:
        self.depend(B, D)
        self.status(D, "Superseded")
        rc, out, err = self.run_sprint("lane", "brief", "--units", B)
        self.assertEqual(2, rc, out + err)
        self.assertIn(f"{D} (Superseded)", err)

    def test_drive_step_names_the_wait_and_builds_the_dependency_from_a_later_wave(self) -> None:
        # D sits in the second wave, as a unit `batch add` brought in does
        self.depend(B, D)
        self.depend(C, MISSING)
        self.builder("a1", A, "A = 2\n")
        rc, out, err = self.step("a1")
        self.assertEqual(0, rc, out + err)
        self.verdict(A, step_fixture.APPROVE, by="ra")
        rc, out, err = self.step("ra")
        self.assertEqual(0, rc, out + err)
        self.assertNotIn(f"{B}: the next unit's builder prompt", out)
        self.assertNotIn(f"{C}: the next unit's builder prompt", out)
        self.assertIn(f"{D}: the next unit's builder prompt", out)
        self.builder("a4", D, "D = 2\n")
        rc, out, err = self.step("a4")
        self.assertEqual(0, rc, out + err)
        self.verdict(D, step_fixture.APPROVE, by="rd")
        rc, out, err = self.step("rd")
        self.assertEqual(0, rc, out + err)
        self.assertIn(f"{B}: the next unit's builder prompt", out)
        self.builder("a2", B, "B = 2\n")
        rc, out, err = self.step("a2")
        self.assertEqual(0, rc, out + err)
        self.verdict(B, step_fixture.APPROVE, by="rb")
        rc, out, err = self.step("rb")
        self.assertEqual(0, rc, out + err)
        self.assertIn(f"{C} (waits on {MISSING} (no artefact has that id))", out)


class WaveEndTests(unittest.TestCase):
    """BG2275: the walk's loop, its units' walks and their files stood in for."""

    def wave(self, files: dict, walked, waits, **patched) -> tuple[list[str], list[str]]:
        started: list[str] = []

        def walk_one(w, unit):
            started.append(unit)
            walked(w, unit)
            w.landed.add(unit)

        with tempfile.TemporaryDirectory() as tmp, unittest.mock.patch.multiple(
                drive, _walk=walk_one, _affects=lambda root, unit: files[unit],
                _resume_at=lambda root, unit, wt: "build", open_dependencies=waits, **patched):
            w = drive._Wave(Path(tmp), "claude", None, None, list(files))
            return drive._run_wave(w), started

    def test_a_unit_freed_as_the_last_one_ends_is_started(self) -> None:
        """AC1. A ends after the pass has found it running and asked what B waits on. MUTANT:
        the loop ended on no live thread, whatever was running at the top of the pass."""
        release, over, threads = threading.Event(), [], []

        def walked(w, unit):
            if unit == A:
                threads.append(threading.current_thread())
                release.wait(timeout=5)
                over.append(unit)

        def waits(root, unit):
            if unit != B or over:
                return ""
            if threads:             # A is running: it ends before this pass does
                release.set()
                threads[0].join(timeout=5)
            return f"{A} (Ready)"

        never, started = self.wave({A: {"a"}, B: {"b"}}, walked, waits)
        self.assertEqual(([], [A, B]), (never, started))

    def test_a_unit_that_ends_as_it_starts_frees_the_one_behind_it(self) -> None:
        """AC1. Nothing runs at the top of the pass, and the unit it starts is over before the
        pass ends. MUTANT: the loop ended on `not running` alone."""

        class Ran(threading.Thread):
            def start(self) -> None:
                super().start()
                self.join(timeout=5)

        over = []

        def waits(root, unit):
            return f"{A} (Ready)" if unit == B and not over else ""

        # B is asked before A runs, so the first pass holds it and only a second starts it
        never, started = self.wave({A: {"a"}, B: {"b"}},
                                   lambda w, unit: over.append(unit), waits,
                                   threading=types.SimpleNamespace(
                                       Thread=Ran, Lock=threading.Lock,
                                       Condition=threading.Condition, Event=threading.Event))
        self.assertEqual(([], [A, B]), (never, started))


if __name__ == "__main__":
    unittest.main()
