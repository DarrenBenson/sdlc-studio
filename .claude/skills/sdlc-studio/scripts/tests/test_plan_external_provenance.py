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


def _story(root: Path, num: int, *, stamp: bool = False, delivers: str | list = "",
           uid: str = "") -> str:
    """A Ready story; `delivers` is one value or a list (one `Delivers` line each)."""
    uid = uid or f"US{num:04d}"
    (root / "src").mkdir(exist_ok=True)
    (root / "src" / f"s{num}.py").write_text("", encoding="utf-8")
    d = root / "sdlc-studio" / "stories"
    d.mkdir(parents=True, exist_ok=True)
    lines = [delivers] if isinstance(delivers, str) and delivers else list(delivers or [])
    extra = ("> **Provenance:** external\n" if stamp else "") + "".join(
        f"> **Delivers:** {v}\n" for v in lines)
    (d / f"{uid}-x.md").write_text(
        f"# {uid}: s\n\n> **Status:** Ready\n{extra}> **Affects:** src/s{num}.py\n"
        f"> **Points:** 2\n{_AC}", encoding="utf-8")
    return uid


def _cr(root: Path, num: int = 1, external: bool = True) -> None:
    d = root / "sdlc-studio" / "change-requests"
    d.mkdir(parents=True, exist_ok=True)
    stamp = "> **Provenance:** external\n" if external else ""
    (d / f"CR{num:04d}-x.md").write_text(
        f"# CR-{num:04d}: r\n\n> **Status:** Approved\n> **Priority:** P1\n"
        f"> **Type:** Improvement\n> **Size:** S\n{stamp}> **Affects:** src/s3.py\n\n## Summary\n\ns\n",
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

    # -- the other routes into a run, and the shapes the plan must read -------------------------

    def _open_ordinary(self) -> None:
        """A run open on the ordinary story alone, as the plan opens it."""
        self.work.write_text("US0001\n", encoding="utf-8")
        rc, out, err = self._plan()
        self.assertEqual(rc, 0, out + err)

    def _batch(self, *argv: str) -> tuple[int, str, str]:
        return _run(self.root, "batch", *argv)

    def _state(self) -> dict:
        return json.loads((self.root / _STATE).read_text())

    def test_a_dashed_v3_id_is_admitted_and_shown_as_the_project_spells_it(self) -> None:
        uid = _story(self.root, 4, stamp=True, uid="US-01ABCDEF")
        self.work.write_text(f"{uid}\n", encoding="utf-8")
        rc, out, err = self._plan()
        self.assertNotEqual(rc, 0, out + err)
        self.assertIn("--confirm-external US-01ABCDEF", out + err)
        for spelling in ("US-01ABCDEF", "US01ABCDEF"):
            rc, out, err = self._plan("--confirm-external", spelling)
            self.assertEqual(rc, 0, f"{spelling}: {out}{err}")
            self.assertEqual(self._state()["external_confirmed"], ["US-01ABCDEF"])

    def test_batch_add_swap_and_add_epic_ask_the_same_gate(self) -> None:
        self._open_ordinary()
        rc, out, err = self._batch("add", "US0002", "--reason", "r")
        self.assertEqual(rc, 2, out + err)
        self.assertIn("--confirm-external US0002", err)
        self.assertEqual(self._state()["batch"], ["US0001"])
        rc, out, err = self._batch("swap", "--out", "US0001", "--in", "US0002", "--reason", "r")
        self.assertEqual(rc, 2, out + err)
        self.assertEqual(self._state()["batch"], ["US0001"])
        # A stray id on a batch verb is refused by name too.
        rc, out, err = self._batch("add", "US0002", "--reason", "r", "--confirm-external",
                                   "US0002,US0001")
        self.assertEqual(rc, 2, out + err)
        self.assertIn("names US0001", err)
        # Positive controls: named, each verb admits and records.
        rc, out, err = self._batch("add", "US0002", "--reason", "r", "--confirm-external", "US0002")
        self.assertEqual(rc, 0, out + err)
        self.assertEqual(self._state()["external_confirmed"], ["US0002"])
        rc, out, err = self._batch("swap", "--out", "US0002", "--in", "US0003", "--reason", "r",
                                   "--confirm-external", "US0003")
        self.assertEqual(rc, 0, out + err)
        self.assertEqual(self._state()["external_confirmed"], ["US0003"])   # US0002 left
        epic = self.root / "sdlc-studio" / "epics"
        epic.mkdir(parents=True)
        (epic / "EP0001-x.md").write_text("# EP0001: e\n\n> **Status:** Draft\n", encoding="utf-8")
        _story(self.root, 5, stamp=True)
        text = (self.root / "sdlc-studio" / "stories" / "US0005-x.md")
        text.write_text(text.read_text().replace("> **Status:**", "> **Epic:** EP0001\n> **Status:**", 1))
        rc, out, err = self._batch("add-epic", "--epic", "EP0001")
        self.assertEqual(rc, 2, out + err)
        self.assertIn("--confirm-external US0005", err)
        rc, out, err = self._batch("add-epic", "--epic", "EP0001", "--confirm-external", "US0005")
        self.assertEqual(rc, 0, out + err)
        self.assertEqual(self._state()["external_confirmed"], ["US0003", "US0005"])

    def test_a_re_plan_keeps_the_confirmations_the_run_already_holds(self) -> None:
        self.work.write_text("US0001\nUS0002\n", encoding="utf-8")
        rc, out, err = self._plan("--confirm-external", "US0002")
        self.assertEqual(rc, 0, out + err)
        self.work.write_text("US0001\nUS0003\n", encoding="utf-8")
        rc, out, err = self._plan()
        self.assertNotEqual(rc, 0, "US0003 is not confirmed by US0002's confirmation: " + err)
        rc, out, err = self._plan("--confirm-external", "US0003")
        self.assertEqual(rc, 0, out + err)
        self.assertEqual(self._state()["external_confirmed"], ["US0002", "US0003"])
        # A unit dropped from the batch no longer holds a confirmation.
        rc, out, err = self._batch("drop", "US0002", "--reason", "r")
        self.assertEqual(rc, 0, out + err)
        self.assertEqual(self._state()["external_confirmed"], ["US0003"])

    def test_a_boundary_never_confirms_and_names_the_units_and_the_command(self) -> None:
        for n in (1, 2, 3):
            self.root.joinpath("sdlc-studio", "stories", f"US000{n}-x.md").unlink()
        _story(self.root, 1)
        rc, out, err = _run(self.root, "plan", "--stories", "Ready", "--no-fetch", "--write",
                            "--skip-personas", "--cycles", "2", "--sprint-goal", "every story")
        self.assertEqual(rc, 0, out + err)
        run = self._state()["run_id"]
        _story(self.root, 2, stamp=True)
        _story(self.root, 3, delivers="CR0001")
        stub = unittest.mock.patch.object(sprint, "_boundary_close_down", lambda *a, **k: (0, ""))
        with stub:
            rc, out, err = _run(self.root, "boundary", "--retro", "RETRO0001", "--no-fetch")
        self.assertEqual(rc, 1, out + err)
        for want in ("--confirm-external US0002", "--confirm-external US0003", "boundary --retro"):
            self.assertIn(want, err)
        self.assertNotIn("opened cycle", out)
        # Positive control: named at the boundary, cycle 2 opens and records them.
        with stub:
            rc, out, err = _run(self.root, "boundary", "--retro", "RETRO0001", "--no-fetch",
                                "--confirm-external", "US0002", "--confirm-external", "US0003")
        self.assertEqual(rc, 0, out + err)
        state = self._state()
        self.assertNotEqual(state["run_id"], run)
        self.assertEqual(state["external_confirmed"], ["US0002", "US0003"])

    def test_every_form_of_delivers_is_read_and_a_missing_request_is_named(self) -> None:
        _cr(self.root, 2, external=False)
        shapes = {
            "link": "[CR0001](../change-requests/CR0001-x.md)",
            "list": "CR0002/CR0001",
            "anchor": "CR0001#1",
            "second": ["CR0002", "CR0001"],
        }
        for n, (name, value) in enumerate(shapes.items(), 10):
            uid = _story(self.root, n, delivers=value)
            self.work.write_text(f"{uid}\n", encoding="utf-8")
            rc, out, err = self._plan()
            self.assertNotEqual(rc, 0, f"{name}: {out}{err}")
            self.assertIn(f"{uid} - external through CR0001", err, name)
        # Positive control: an unstamped request named the same ways is not external.
        uid = _story(self.root, 20, delivers=["CR0002", "[CR0002](CR0002-x.md)"])
        self.work.write_text(f"{uid}\n", encoding="utf-8")
        rc, out, err = self._plan()
        self.assertEqual(rc, 0, out + err)
        self.assertNotIn("external", (out + err).lower())
        # A request no file carries is named, not passed in silence.
        uid = _story(self.root, 21, delivers="CR0099")
        self.work.write_text(f"{uid}\n", encoding="utf-8")
        rc, out, err = self._plan()
        self.assertNotEqual(rc, 0, out + err)
        self.assertIn("CR0099, a request no file carries, so its provenance is unknown", err)

    def _with_field(self, num: int, field: str) -> str:
        """Story `num` with `field` (raw metadata text) after its Status line."""
        uid = _story(self.root, num)
        path = self.root / "sdlc-studio" / "stories" / f"{uid}-x.md"
        path.write_text(path.read_text().replace("\n> **Affects:**", f"\n{field}> **Affects:**", 1),
                        encoding="utf-8")
        return uid

    def test_delivers_on_a_metadata_run_or_with_no_mark_or_dashless_names_its_request(self) -> None:
        d = self.root / "sdlc-studio" / "change-requests"
        (d / "CR-01M3CVPV-x.md").write_text(
            "# CR-01M3CVPV: r\n\n> **Status:** Approved\n> **Provenance:** external\n",
            encoding="utf-8")
        shapes = {
            "inline": ("> **Points:** 2 · **Delivers:** CR0001\n", "CR0001"),
            "no mark": ("**Delivers:** CR0001\n", "CR0001"),
            "run, then another field": ("> **Delivers:** CR0001 · **Epic:** EP0077\n", "CR0001"),
            "dashless v3": ("> **Delivers:** CR01M3CVPV\n", "CR-01M3CVPV"),
        }
        for n, (name, (field, source)) in enumerate(shapes.items(), 30):
            uid = self._with_field(n, field)
            self.work.write_text(f"{uid}\n", encoding="utf-8")
            rc, out, err = self._plan()
            self.assertNotEqual(rc, 0, f"{name}: {out}{err}")
            self.assertIn(f"{uid} - external through {source}", err, name)
            self.assertFalse((self.root / _STATE).exists(), name)
            # batch add reads the same field
            self._open_ordinary()
            rc, out, err = self._batch("add", uid, "--reason", "r")
            self.assertEqual(rc, 2, f"{name}: {out}{err}")
            self.assertEqual(self._state()["batch"], ["US0001"], name)
            (self.root / _STATE).unlink()
        # Positive control: the same shapes naming an unstamped request are admitted.
        _cr(self.root, 2, external=False)
        for n, field in enumerate(("> **Points:** 2 · **Delivers:** CR0002\n",
                                   "**Delivers:** CR0002\n"), 40):
            uid = self._with_field(n, field)
            self.work.write_text(f"{uid}\n", encoding="utf-8")
            rc, out, err = self._plan()
            self.assertEqual(rc, 0, out + err)
            (self.root / _STATE).unlink()

    def test_a_middle_dot_list_in_delivers_names_every_request(self) -> None:
        _cr(self.root, 2, external=False)
        one, two = (f"[CR{n:04d}](../change-requests/CR{n:04d}-x.md)" for n in (1, 2))
        for n, value in enumerate(("CR0002 · CR0001", "CR0001 · CR0002", f"{two} · {one}",
                                   f"{one} · {two}"), 60):
            uid = self._with_field(n, f"> **Delivers:** {value}\n")
            self.work.write_text(f"{uid}\n", encoding="utf-8")
            rc, out, err = self._plan()
            self.assertNotEqual(rc, 0, f"{value}: {out}{err}")
            self.assertIn(f"{uid} - external through CR0001", out + err, value)
            self.assertFalse((self.root / _STATE).exists())

    def test_an_id_in_a_note_is_no_missing_request_but_an_external_one_still_counts(self) -> None:
        _cr(self.root, 2, external=False)
        for n, value in enumerate(("CR0002 (absorbing CR0050, see US0044)",
                                   "CR0002 (see [CR0099](../change-requests/CR0099-x.md))"), 70):
            uid = self._with_field(n, f"> **Delivers:** {value}\n")
            self.work.write_text(f"{uid}\n", encoding="utf-8")
            rc, out, err = self._plan()
            self.assertEqual(rc, 0, f"{value}: {out}{err}")
            (self.root / _STATE).unlink()
        uid = self._with_field(72, "> **Delivers:** CR0002 (absorbing CR0001)\n")
        self.work.write_text(f"{uid}\n", encoding="utf-8")
        rc, out, err = self._plan()
        self.assertNotEqual(rc, 0, out + err)
        self.assertIn(f"{uid} - external through CR0001", out + err)
        # outside a note an unresolved id is still refused: a link target's parentheses are no
        # note, nor is one never closed, and an id written both in and outside a note counts
        for n, value in enumerate(("[r](../change-requests/CR0099-x.md)", "CR0002 (and CR0099",
                                   "CR0099 (was CR0099)"), 73):
            uid = self._with_field(n, f"> **Delivers:** {value}\n")
            self.work.write_text(f"{uid}\n", encoding="utf-8")
            rc, out, err = self._plan()
            self.assertNotEqual(rc, 0, f"{value}: {out}{err}")
            self.assertIn("CR0099, a request no file carries", err, value)

    def test_a_request_named_only_in_a_note_and_missing_is_named(self) -> None:
        _cr(self.root, 2, external=False)
        said = "CR0099, a request no file carries, so its provenance is unknown"
        fields = ("the login change (CR0099)",
                  "EP0077 (CR0099)",                                    # an epic is no request
                  "CR0002\n> **Delivers:** the login change (CR0099)")   # judged field by field
        for n, value in enumerate(fields, 80):
            uid = self._with_field(n, f"> **Delivers:** {value}\n")
            self.work.write_text(f"{uid}\n", encoding="utf-8")
            rc, out, err = self._plan()
            self.assertNotEqual(rc, 0, f"{value}: {out}{err}")
            self.assertIn(said, err.replace("EP0077, ", ""), value)
            self.assertFalse((self.root / _STATE).exists(), value)
        # Positive control: the same note naming a request on disk is admitted.
        uid = self._with_field(90, "> **Delivers:** the login change (CR0002)\n")
        self.work.write_text(f"{uid}\n", encoding="utf-8")
        rc, out, err = self._plan()
        self.assertEqual(rc, 0, out + err)

    def test_a_delivers_value_ends_at_the_next_field_and_a_note_is_not_a_request(self) -> None:
        _cr(self.root, 2, external=False)
        for n, field in enumerate(("> **Delivers:** CR0002 · **Epic:** EP0077\n",
                                   "> **Delivers:** CR0002 **Epic:** EP0077\n",
                                   "> **Delivers:** CR0002 (see CR0050) · **Epic:** EP0077\n"), 53):
            uid = self._with_field(n, field)
            self.work.write_text(f"{uid}\n", encoding="utf-8")
            rc, out, err = self._plan()
            self.assertEqual(rc, 0, f"{field}: {out}{err}")
            self.assertNotIn("EP0077", out + err)
            (self.root / _STATE).unlink()
        # Positive control: the next field is where the value ends, so a request named AFTER
        # it on a `·` run is a different field's value and a missing one in the Delivers is named.
        uid = self._with_field(52, "> **Delivers:** CR0099 · **Epic:** EP0077\n")
        self.work.write_text(f"{uid}\n", encoding="utf-8")
        rc, out, err = self._plan()
        self.assertNotEqual(rc, 0, out + err)
        self.assertIn("CR0099, a request no file carries", err)
        self.assertNotIn("EP0077", err)

    def test_the_boundary_stop_does_not_list_a_unit_this_call_confirms(self) -> None:
        for n in (1, 2, 3):
            self.root.joinpath("sdlc-studio", "stories", f"US000{n}-x.md").unlink()
        _story(self.root, 1)
        rc, out, err = _run(self.root, "plan", "--stories", "Ready", "--no-fetch", "--write",
                            "--skip-personas", "--cycles", "2", "--sprint-goal", "every story")
        self.assertEqual(rc, 0, out + err)
        _story(self.root, 2, stamp=True)
        _story(self.root, 3, delivers="CR0001")
        stub = unittest.mock.patch.object(sprint, "_boundary_close_down", lambda *a, **k: (0, ""))

        def listed(text: str) -> str:
            return " ".join(ln for ln in text.splitlines() if "nobody confirmed" in ln)

        with stub:
            rc, out, err = _run(self.root, "boundary", "--retro", "RETRO0001", "--no-fetch",
                                "--confirm-external", "US0002")
        self.assertEqual(rc, 1, out + err)
        stop = listed(out + err)
        self.assertIn("US0003", stop)
        self.assertNotIn("US0002", stop)
        # Positive control: with no confirmation the stop lists both.
        with stub:
            rc, out, err = _run(self.root, "boundary", "--retro", "RETRO0001", "--no-fetch")
        self.assertIn("US0002", listed(out + err))
        self.assertIn("US0003", listed(out + err))

    def test_a_re_plan_of_a_unit_the_run_holds_needs_no_second_confirmation(self) -> None:
        self.work.write_text("US0001\nUS0002\n", encoding="utf-8")
        rc, out, err = self._plan("--confirm-external", "US0002")
        self.assertEqual(rc, 0, out + err)
        rc, out, err = self._plan()
        self.assertEqual(rc, 0, "the run already holds US0002's confirmation: " + out + err)
        self.assertEqual(self._confirmed(), ["US0002"])
        # Positive control: a unit the run does not hold is still refused.
        self.work.write_text("US0001\nUS0002\nUS0003\n", encoding="utf-8")
        rc, out, err = self._plan()
        self.assertNotEqual(rc, 0, out + err)
        self.assertIn("--confirm-external US0003", err)
        self.assertNotIn("--confirm-external US0002", err)

    def test_a_json_preview_keeps_stdout_one_document(self) -> None:
        rc, out, err = self._plan("--format", "json", write=False)
        self.assertEqual(rc, 0, out + err)
        json.loads(out)
        self.assertIn("external provenance (a preview; --write would refuse):", err)

    def test_the_reference_states_the_gate(self) -> None:
        text = " ".join((_SKILL / "reference-story.md").read_text(encoding="utf-8").split())
        self.assertIn("`sprint.py plan --write`, `batch add`, `batch swap --in`, `batch add-epic` "
                      "and the next cycle of `boundary` refuse a unit of external provenance, "
                      "stamped itself or delivering a request so stamped or one no file carries, "
                      "until `--confirm-external <id>` names it; the flag is repeatable, an id "
                      "that is not an external unit is refused, a boundary never confirms one "
                      "itself, and the run records the confirmed ids, keeping them across "
                      "re-plans and batch changes.", text)
        self.assertIn("An id no file carries is passed over only inside a parenthesised note of a "
                      "`Delivers` that also names a request outside one.", text)


if __name__ == "__main__":
    unittest.main()
