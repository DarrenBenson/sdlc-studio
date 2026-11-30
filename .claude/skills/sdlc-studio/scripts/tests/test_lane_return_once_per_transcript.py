"""BG1786: `sprint lane return --agent` records a transcript once in the run.

A return of the same builder for a second unit recorded the transcript against both, so the
run counted one reading twice (10,880 for one 5,440). A return now records nothing when the run
already holds the transcript against a unit outside the return's own, or against none, and says
so; a return of a unit already holding it replaces that record and says so. The one exemption is
a one-unit return whose unit holds a share of the transcript split by points: the other units'
shares are its own lane's.

Every case drives the command (`sprint.main(["lane", "return", ...])`) over US1091's fixture
harness store (`test_meter_reads_true`) and reads the records and the page the run derives.
"""
# test-census-subject: .claude/skills/sdlc-studio/scripts/sprint.py
from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import test_meter_reads_true as meter  # noqa: E402 - US1091's harness store and workspace
import test_multi_unit_lane_split as mul  # noqa: E402 - the three-unit split fixture
from test_lane_return_agent_prefix import BUILD, _says  # noqa: E402

A, B, C = "US0101", "US0102", "US0103"
REPAIR = meter._usage(30, 300, 2_000, 0, 60_000)
GROWN = meter._usage(20, 200, 1_000, 0, 30_000)
ONE = meter._tokens(meter._parts(BUILD))
WHOLE7 = meter._tokens(meter._sum(mul.lp.BUILD_X, mul.lp.BUILD_Y))
REFUSED = "was not recorded"
HELD = "already recorded"


class ReturnOncePerTranscriptTests(meter._Case):
    def _ret(self, ws, *argv: str) -> str:
        rc, out = ws.lane("return", *argv)
        self.assertEqual(0, rc, out)
        return out

    def _holding(self, ws, agent: str) -> list[dict]:
        """The run's delegated records of `agent`'s transcript."""
        return [r for r in ws.state().get(self.rs.DELEGATED) or []
                if Path(r.get("transcript") or "").name == f"agent-{agent}.jsonl"]

    def _total(self, ws) -> int:
        return self.rs.delegated_total(ws.state())

    def _row_tokens(self, ws, uid: str):
        """`uid`'s agent tokens on the page's `estimates` unit row."""
        rows = next(s for s in ws.page()["sections"] if s["key"] == "estimates")["unit_rows"]
        return next(u for u in rows if u["unit_id"]["value"] == uid)["eu_tokens"]["value"]

    def test_a_second_return_of_one_transcript_counts_once(self) -> None:
        """AC1. MUTANTS: the stray guard removed, so the third return records the transcript
        against US0102 too (10,880, as HEAD did); the same-unit line removed; the outside-units
        test inverted."""
        ws = self.workspace()
        ws.open()
        _says(ws.tx, "b1", "msg_build", BUILD)
        self._ret(ws, "--units", A, "--agent", "b1")
        second = self._ret(ws, "--units", A, "--agent", "b1")
        third = self._ret(ws, "--units", B, "--agent", "b1")
        self.assertEqual([A], [r["unit"] for r in self._holding(ws, "b1")], third)
        self.assertEqual(ONE, self._total(ws))
        self.assertEqual(ONE, self.rs.unit_agent_totals(ws.state())[A]["tokens"])
        self.assertNotIn(B, self.rs.unit_agent_totals(ws.state()))
        self.assertEqual(ONE, self._row_tokens(ws, A))
        self.assertNotIsInstance(self._row_tokens(ws, B), int, "B shows no agent tokens")
        self.assertIn(f"{HELD} against {A}", second)
        self.assertNotIn(REFUSED, second)
        self.assertIn(f"{HELD} in the run against {A}", third)
        self.assertIn(REFUSED, third)
        self.assertIn(f"--units {A},{B} --agent b1", third)

    def test_two_transcripts_for_one_unit_both_count(self) -> None:
        """AC2. MUTANT: the guard keyed on the unit rather than the transcript, which drops the
        repair."""
        ws = self.workspace()
        ws.open()
        _says(ws.tx, "b1", "msg_build", BUILD)
        _says(ws.tx, "b2", "msg_repair", REPAIR)
        first = self._ret(ws, "--units", A, "--agent", "b1")
        second = self._ret(ws, "--units", A, "--agent", "b2")
        both = ONE + meter._tokens(meter._parts(REPAIR))
        self.assertEqual(both, self.rs.unit_agent_totals(ws.state())[A]["tokens"], second)
        self.assertEqual(both, self._total(ws))
        self.assertEqual(meter._priced(meter._parts(BUILD)) + meter._priced(meter._parts(REPAIR)),
                         self.rs.unit_agent_totals(ws.state())[A]["priced"])
        self.assertNotIn(HELD, first + second)

    def test_a_grown_transcript_returned_again_replaces_its_reading(self) -> None:
        """MUTANT: a guard that refuses every holder, its own unit included, so the grown
        reading never replaces the first."""
        ws = self.workspace()
        ws.open()
        _says(ws.tx, "b1", "msg_build", BUILD)
        self._ret(ws, "--units", A, "--agent", "b1")
        _says(ws.tx, "b1", "msg_grown", GROWN)
        out = self._ret(ws, "--units", A, "--agent", "b1")
        [rec] = self._holding(ws, "b1")
        self.assertEqual(meter._tokens(meter._sum(BUILD, GROWN)), rec["tokens"], out)
        self.assertIn(f"{HELD} against {A} as 'sprint lane return (fixed)'", out)

    def test_a_split_lane_is_not_refused(self) -> None:
        """MUTANTS: the split carve-out dropped, so the one-unit `--tokens` return over the
        lane's split records nothing; the guard moved ahead of the kept-share block."""
        ws = mul.MultiUnitLaneSplitTests._three(self, {A: 2, B: 1})
        outs = [self._ret(ws, "--units", A, B, "--agent", "b7"),
                self._ret(ws, "--units", A, "--agent", "b7"),
                self._ret(ws, "--units", A, "--agent", "b7", "--tokens", "12345")]
        self.assertNotIn(REFUSED, "".join(outs))
        recs = {r["unit"]: r for r in self._holding(ws, "b7")}
        self.assertEqual((12345, self.rs.SUPPLIED), (recs[A]["tokens"], recs[A]["provenance"]))
        self.assertIsInstance(recs[B].get(self.rs.APPORTIONED), dict, "B keeps its share")

    def test_two_units_of_a_three_unit_split_are_refused(self) -> None:
        """Product r2. MUTANT: the carve-out widened to returns of several units, so US0101 and
        US0102 re-split the whole transcript while US0103 keeps its share (9,607 for 6,405)."""
        ws = mul.MultiUnitLaneSplitTests._three(self)
        self._ret(ws, "--units", A, B, C, "--agent", "b7")
        out = self._ret(ws, "--units", A, B, "--agent", "b7")
        self.assertIn(f"{REFUSED}: its transcript", out)
        self.assertIn(f"{HELD} in the run against {C}", out)
        self.assertIn(f"--units {A},{B},{C} --agent b7", out, "every holder, once each")
        self.assertEqual(WHOLE7, self._total(ws))
        tokens = self._ret(ws, "--units", A, B, "--agent", "b7", "--tokens", "12345")
        self.assertIn(REFUSED, tokens)
        self.assertEqual(WHOLE7, self._total(ws))

    def test_a_split_unit_returned_with_a_new_partner_is_refused(self) -> None:
        """qa r2. MUTANT: the carve-out keyed on any returned unit holding a share, so US0101
        and US0103 re-split the transcript while US0102 keeps its share (8,540 for 6,405)."""
        ws = mul.MultiUnitLaneSplitTests._three(self)
        self._ret(ws, "--units", A, B, "--agent", "b7")
        out = self._ret(ws, "--units", A, C, "--agent", "b7")
        self.assertIn(f"{HELD} in the run against {B}", out)
        self.assertEqual(WHOLE7, self._total(ws))
        self.assertNotIn(C, {r["unit"] for r in self._holding(ws, "b7")})

    def test_a_seat_record_is_not_counted_again_by_a_return_of_another_unit(self) -> None:
        """US1353's leg. MUTANT: the joint-return suggestion printed for a seat's record, which
        would book the seat's spend to a builder's split."""
        ws = self.workspace()
        ws.open()
        _says(ws.tx, "q1", "msg_seat", REPAIR)
        rec, said = meter._live("critic").approach_spend(ws.root, A, "qa", "q1")
        self.assertIsNotNone(rec, said)
        out = self._ret(ws, "--units", B, "--agent", "q1")
        self.assertIn(f"{HELD} in the run against {A} as 'solution review (qa)'", out)
        self.assertNotIn("--units ", out)
        self.assertEqual(meter._tokens(meter._parts(REPAIR)), self._total(ws))

    def test_a_record_with_no_unit_holds_the_transcript(self) -> None:
        """MUTANT: the no-unit branch dropped, so the return adds the transcript again."""
        ws = self.workspace()
        ws.open()
        _says(ws.tx, "b1", "msg_build", BUILD)
        reading = self.rs.agent_transcript_tokens(ws.root, "b1")
        self.rs.record_delegated_tokens(ws.root, reading["tokens"], agent="agent-b1",
                                        reading=reading,
                                        provenance=self.rs.READ_FROM_TRANSCRIPT)
        out = self._ret(ws, "--units", A, "--agent", "b1")
        self.assertIn(f"{HELD} in the run with no unit", out)
        self.assertNotIn("--units ", out)
        self.assertEqual(ONE, self._total(ws))


if __name__ == "__main__":
    unittest.main()
