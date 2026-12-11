"""BG1062: `sprint sign` names the `Refs:` trailers its paperwork commit needs.

The seal moves each batch unit not already terminal to its terminal status, so the operator's
paperwork commit stages those unit files. A message that names another unit and not these draws
one `engagement floor (attribution)` advisory per unit moved. The sign now prints, after the
seal, one `Refs: <id>` line per unit it moved, and nothing when it moved none.

These run the real `sprint sign` (`_seal_units` unstubbed) on BG0848's close-and-sign fixture
(`test_lean_sign._SignMovesRun`). MUTANTS, each failed here: no trailer printed (AC1); the whole
batch printed, the unit already terminal included (AC1, AC3); the header printed over an empty
block (AC3); the printed ids not the ones the attribution reads (AC2); a unit the close's retro
carries, which the seal leaves where it stands, named among the trailers (BG1025's carried run,
`test_sign_respects_carried_units._CarriedRun`).
"""
# test-census-subject: .claude/skills/sdlc-studio/scripts/sprint.py
from __future__ import annotations

import contextlib
import io
import os
import re
import subprocess
import sys
import tempfile
import unittest
import unittest.mock
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_lean_sign as signing  # noqa: E402 - BG0848's close-and-sign fixture, shared
import test_sign_respects_carried_units as carrying  # noqa: E402 - BG1025's carried run

import engagement_floor  # noqa: E402

HEADER = "sign: name the units this seal moved in the paperwork commit, one trailer each:"


class _MovesTwo(signing._SignMovesRun):
    """A story at Review and a bug In Progress the seal moves, and a bug already Fixed."""

    UNITS = {"US0101": ("stories", "Ready", "Review"), "BG0101": ("bugs", "Open", "In Progress"),
             "BG0102": ("bugs", "Open", "Fixed")}


class _MovesNone(signing._SignMovesRun):
    """Every unit already at its terminal status before the sign."""

    UNITS = {"US0101": ("stories", "Ready", "Done"), "BG0101": ("bugs", "Open", "Fixed")}


def _refs(out: str) -> list[str]:
    """Every stdout line that is a `Refs:` trailer, bare or not."""
    return [ln for ln in out.splitlines() if ln.startswith("Refs:")]


class SignNamesItsTrailersTests(unittest.TestCase):

    def _signed(self, kind: type) -> tuple[signing._SignMovesRun, str]:
        """Build, close and sign `kind`'s run: `(the run, sign's stdout)`."""
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        run = kind(tmp.name)
        env = unittest.mock.patch.dict(os.environ, run.env, clear=True)
        env.start()
        self.addCleanup(env.stop)
        run.build()
        return run, run.sign(run.close())

    def test_sign_prints_a_refs_trailer_per_unit_it_moved(self) -> None:
        """AC1. The block is the header and then exactly the two moved units' `Refs:` lines,
        one after another, in the batch's order; the unit already Fixed is not named."""
        run, out = self._signed(_MovesTwo)
        self.assertEqual(("Done", "Fixed", "Fixed"),
                         tuple(run.status(u) for u in ("US0101", "BG0101", "BG0102")), out)
        lines = out.splitlines()
        self.assertIn(HEADER, lines, out)
        at = lines.index(HEADER)
        self.assertEqual(["Refs: US0101", "Refs: BG0101"], lines[at + 1:at + 3], out)
        self.assertEqual(["Refs: US0101", "Refs: BG0101"], _refs(out),
                         f"the trailers are not exactly the units the seal moved:\n{out}")
        self.assertEqual(1, lines.count(HEADER), out)

    def test_the_printed_trailers_satisfy_the_attribution_advisory(self) -> None:
        """AC2. The moved units' files staged, under a message naming another bug: with the
        printed trailers appended no note names a moved unit; without them (the control) each
        moved unit draws exactly one note."""
        run, out = self._signed(_MovesTwo)
        subprocess.run(["git", "-C", str(run.root), "add", "-A"], env=run.env, check=True,
                       capture_output=True)
        staged = subprocess.run(["git", "-C", str(run.root), "diff", "--cached", "--name-only"],
                                env=run.env, check=True, capture_output=True,
                                text=True).stdout.splitlines()
        for uid in ("US0101", "BG0101"):
            self.assertTrue(any(re.search(rf"/{uid}-x\.md$", p) for p in staged), staged)
        message = "docs(BG0999): file the bug the sign turned up\n"
        trailers = "\n".join(_refs(out))
        control = engagement_floor.unnamed_unit_attribution(run.root, message)
        self.assertEqual(["BG0101", "US0101"],
                         sorted(n["id"] for n in control if n["id"] in ("US0101", "BG0101")),
                         control)
        named = engagement_floor.unnamed_unit_attribution(run.root, f"{message}\n{trailers}\n")
        self.assertEqual([], [n for n in named if n["id"] in ("US0101", "BG0101")], named)

    def test_a_seal_that_moves_nothing_prints_no_trailers(self) -> None:
        """AC3. Every unit terminal before the sign: no header, no `Refs:` line at all."""
        run, out = self._signed(_MovesNone)
        self.assertEqual(("Done", "Fixed"), (run.status("US0101"), run.status("BG0101")), out)
        self.assertIn("sign: 0 moved to their terminal status, 2 already there", out)
        self.assertNotIn(HEADER, out)
        self.assertEqual([], _refs(out), out)

    def test_a_unit_the_retro_carries_is_not_named(self) -> None:
        """The close's retro carries BG0101, which the seal leaves Open: the trailers name the
        story and the uncarried bug it moved, in the batch's order, and no `Refs:` line names
        BG0101. MUTANT: each carried unit appended to `moved` beside the ones moved."""
        run, out = self._signed(carrying._CarriedRun)
        self.assertEqual(("Done", "Open", "Fixed"),
                         tuple(run.status(u) for u in ("US0101", "BG0101", "BG0102")), out)
        self.assertIn("BG0101 is carried as a known issue by RETRO0001", out)
        self.assertIn(HEADER, out.splitlines(), out)
        self.assertEqual(["Refs: US0101", "Refs: BG0102"], _refs(out),
                         f"the trailers are not exactly the units the seal moved:\n{out}")


V3_STORY, V3_BUG, V3_CARRIED = "US-01M9C8PM", "BG-01M9C8PN", "BG-01M9C8PP"


class _V3Run(signing._SignMovesRun):
    """A schema v3 run: the files carry dashed ids, `norm_id` keys drop the dash."""

    UNITS = {V3_STORY: ("stories", "Ready", "Review"), V3_BUG: ("bugs", "Open", "In Progress"),
             V3_CARRIED: ("bugs", "Open", "Open")}

    def build(self) -> None:
        super().build()
        retro = next((self.root / "sdlc-studio" / "retros").glob("RETRO0001-*.md"))
        text = retro.read_text(encoding="utf-8").replace(
            "> **Date:** 2026-09-23\n",
            f"> **Date:** 2026-09-23\n> **Run:** -\n> **Batch:** {', '.join(self.UNITS)}\n", 1)
        retro.write_text(text + "\n## Known issues carried\n\n"
                         "| ID | Ruling | Ruled by | Date |\n| --- | --- | --- | --- |\n"
                         f"| {V3_CARRIED} | not-stop-ship | Maya | 2026-09-30 |\n",
                         encoding="utf-8")
        self._commit("the retro carries a v3 bug")


def _dashless(unit: str) -> str:
    return unit.replace("-", "")


class SignNamesV3FileIdsTests(unittest.TestCase):

    def _signed(self, refuse: bool = False) -> tuple[_V3Run, int, str, str]:
        """Build, close and sign the v3 run: `(run, exit code, stdout, stderr)`. With `refuse`
        the bug's terminal transition is stubbed to refuse."""
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        run = _V3Run(tmp.name)
        env = unittest.mock.patch.dict(os.environ, run.env, clear=True)
        env.start()
        self.addCleanup(env.stop)
        run.build()
        report = run.close()
        if not refuse:
            return run, 0, run.sign(report), ""
        import transition  # noqa: PLC0415
        real = transition.transition

        def refusing(root, unit, status, *a, **k):
            if signing.sprint.sdlc_md.norm_id(unit) == signing.sprint.sdlc_md.norm_id(V3_BUG):
                raise RuntimeError("gate red")
            return real(root, unit, status, *a, **k)

        run.spend(3000)
        out, err = io.StringIO(), io.StringIO()
        with unittest.mock.patch.object(transition, "transition", refusing), \
                unittest.mock.patch.object(signing.run_state, "_unit_clock",
                                           lambda: "2026-09-30T10:00:00Z"), \
                unittest.mock.patch.object(signing.sprint, "_principal_refusals",
                                           lambda *a, **k: []), \
                contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            rc = signing.sprint.main(["sign", "--report", report, "--principal", "Darren",
                                      "--root", str(run.root)])
        return run, rc, out.getvalue(), err.getvalue()

    def test_v3_sign_lines_and_refs_trailer_name_the_file_id(self) -> None:
        """AC1. The progress line, the carried line and the `Refs:` trailer name each unit by its
        file's id, and no output line carries the dashless key."""
        _run, _rc, out, _err = self._signed()
        self.assertIn(f"sign: {V3_STORY} -> Done", out)
        self.assertIn(f"sign: {V3_BUG} -> Fixed", out)
        self.assertIn(f"sign: {V3_CARRIED} is carried as a known issue by RETRO0001", out)
        self.assertIn(HEADER, out.splitlines(), out)
        self.assertEqual([f"Refs: {V3_STORY}", f"Refs: {V3_BUG}"], _refs(out), out)
        for unit in (V3_STORY, V3_BUG, V3_CARRIED):
            self.assertNotIn(_dashless(unit), out)

    def test_v3_stopped_line_names_the_file_id(self) -> None:
        """AC1. A terminal gate that refuses stops the walk at the unit, named by its file's id."""
        _run, rc, out, err = self._signed(refuse=True)
        self.assertEqual(1, rc, out + err)
        self.assertIn(f"sign STOPPED at {V3_BUG}: Fixed transition refused - gate red", err)
        self.assertNotIn(_dashless(V3_BUG), err + out)


if __name__ == "__main__":
    unittest.main()
