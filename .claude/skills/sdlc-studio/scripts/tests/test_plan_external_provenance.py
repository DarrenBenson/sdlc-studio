"""`sprint.py plan` names each unit of external provenance and refuses it until confirmed.

Driven through `sprint.main`, the shipped entry point, over a throwaway tree holding one
ordinary story, one stamped `Provenance: external`, and one that delivers a stamped request.
"""
# test-census-subject: .claude/skills/sdlc-studio/scripts/sprint.py
from __future__ import annotations

import contextlib
import io
import json
import sys
import tempfile
import unittest
import unittest.mock
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import loader  # noqa: E402

sprint = loader.load_script("sprint")

_SKILL = Path(__file__).resolve().parent.parent.parent
_AC = ("\n## Acceptance Criteria\n\n### AC1: it behaves as recorded\n\n"
       "- **Given** the recorded state\n- **Verify:** shell true\n")
_STATE = Path("sdlc-studio/.local/run-state.json")
_PLAN = Path("sdlc-studio/.local/sprint-plan.json")


def _story(root: Path, num: int, *, stamp: bool = False, delivers: str = "") -> None:
    (root / "src").mkdir(exist_ok=True)
    (root / "src" / f"s{num}.py").write_text("", encoding="utf-8")
    d = root / "sdlc-studio" / "stories"
    d.mkdir(parents=True, exist_ok=True)
    extra = ("> **Provenance:** external\n" if stamp else "") + (
        f"> **Delivers:** {delivers}\n" if delivers else "")
    (d / f"US{num:04d}-x.md").write_text(
        f"# US{num:04d}: s\n\n> **Status:** Ready\n{extra}> **Affects:** src/s{num}.py\n"
        f"> **Points:** 2\n{_AC}", encoding="utf-8")


def _cr(root: Path) -> None:
    d = root / "sdlc-studio" / "change-requests"
    d.mkdir(parents=True, exist_ok=True)
    (d / "CR0001-x.md").write_text(
        "# CR-0001: r\n\n> **Status:** Approved\n> **Priority:** P1\n> **Type:** Improvement\n"
        "> **Size:** S\n> **Provenance:** external\n> **Affects:** src/s3.py\n\n## Summary\n\ns\n",
        encoding="utf-8")


def _run(root: Path, *argv: str) -> tuple[int, str, str]:
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err), \
            unittest.mock.patch.object(sys, "stdin", io.StringIO("")):
        rc = sprint.main([*argv, "--root", str(root)])
    return rc, out.getvalue(), err.getvalue()


class PlanExternalProvenanceTests(unittest.TestCase):

    def setUp(self) -> None:
        d = tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.root = Path(d.name)
        _story(self.root, 1)
        _story(self.root, 2, stamp=True)
        _story(self.root, 3, delivers="CR0001")
        _cr(self.root)
        self.work = self.root / "work.txt"
        self.work.write_text("US0001\nUS0002\nUS0003\n", encoding="utf-8")

    def _plan(self, *extra: str, write: bool = True) -> tuple[int, str, str]:
        return _run(self.root, "plan", "--worklist", str(self.work), "--no-fetch",
                    "--skip-personas", "--sprint-goal", "every story is done",
                    *(["--write"] if write else []), *extra)

    def _confirmed(self) -> list:
        return json.loads((self.root / _STATE).read_text())["external_confirmed"]

    def test_the_plan_names_and_refuses_each_external_unit(self) -> None:
        rc, out, err = self._plan()
        self.assertNotEqual(rc, 0, out + err)
        said = out + err
        self.assertIn("US0002 - external through the unit itself; admit it with "
                      "--confirm-external US0002", said)
        self.assertIn("US0003 - external through CR0001, the request it delivers; admit it with "
                      "--confirm-external US0003", said)
        self.assertNotIn("US0001", said)
        self.assertFalse((self.root / _STATE).exists())   # no run opened
        self.assertFalse((self.root / _PLAN).exists())    # nothing written before the refusal
        # Positive control: the same batch with no external unit plans and opens its run.
        self.work.write_text("US0001\n", encoding="utf-8")
        rc, out, err = self._plan()
        self.assertEqual(rc, 0, out + err)
        self.assertTrue((self.root / _STATE).exists())

    def test_a_confirmation_admits_only_its_unit_and_is_recorded(self) -> None:
        rc, out, err = self._plan("--confirm-external", "US0002")
        self.assertNotEqual(rc, 0, out + err)
        self.assertIn("--confirm-external US0003", out + err)
        self.assertNotIn("--confirm-external US0002", out + err)
        self.assertFalse((self.root / _STATE).exists())
        # An id that is not an external unit of the batch is refused by name, not ignored.
        rc, out, err = self._plan("--confirm-external", "US0002", "--confirm-external", "US0003",
                                  "--confirm-external", "US0001")
        self.assertNotEqual(rc, 0, out + err)
        self.assertIn("--confirm-external names US0001, which is not external unit(s)", out + err)
        self.assertFalse((self.root / _STATE).exists())
        # Positive control: both named (repeatable) opens the run and records them.
        rc, out, err = self._plan("--confirm-external", "US0002", "--confirm-external", "US0003")
        self.assertEqual(rc, 0, out + err)
        self.assertEqual(self._confirmed(), ["US0002", "US0003"])

    def test_the_preview_says_it_and_an_ordinary_batch_is_silent(self) -> None:
        rc, out, err = self._plan(write=False)
        self.assertEqual(rc, 0, out + err)
        self.assertIn("external provenance (a preview; --write would refuse):", out)
        self.assertIn("--confirm-external US0002", out)
        self.assertIn("--confirm-external US0003", out)
        self.assertFalse((self.root / _STATE).exists())
        self.work.write_text("US0001\n", encoding="utf-8")
        rc, out, err = self._plan(write=False)
        self.assertEqual(rc, 0, out + err)
        self.assertNotIn("external", (out + err).lower())
        rc, out, err = self._plan("--confirm-external", "US0001", write=False)
        self.assertEqual(rc, 0, out + err)   # a preview exits as one does, but names the stray id
        self.assertIn("--confirm-external names US0001, which is not external unit(s)", out)

    def test_the_reference_states_the_gate(self) -> None:
        text = " ".join((_SKILL / "reference-story.md").read_text(encoding="utf-8").split())
        self.assertIn("`sprint.py plan --write` refuses a batch holding a unit of external "
                      "provenance, stamped itself or delivering a request so stamped, until "
                      "`--confirm-external <id>` names it; the flag is repeatable, an id that is "
                      "not an external unit of the batch is refused, and the run records the "
                      "ids confirmed.", text)


if __name__ == "__main__":
    unittest.main()
