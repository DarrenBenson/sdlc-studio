"""`review.cross_family` `block` and `warn` act on high-risk units only: under block the row is
written but is no independent review, under warn it counts, warns and is marked, and a model the
table does not list reads unknown without a refusal or a guessed vendor.
"""
# test-census-subject: .claude/skills/sdlc-studio/scripts/critic.py
from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import json  # noqa: E402
import loader  # noqa: E402
from test_critic_verdict_provenance import _critic, _write  # noqa: E402
from test_lane_accept import APPROVE, GREEN, AcceptFixture, _status  # noqa: E402

from lib import lanes  # noqa: E402

critic = loader.load_script("critic")
SEATS = ("--reviewer", "qa-seat", "--author", "builder (engineering)")


def _tree(d: str, cross: str, *units: str) -> tuple[Path, Path]:
    """A project whose `src/pay` is high-risk. A unit numbered 5000 or more touches it."""
    base = Path(d)
    root = base / "proj"
    _write(root, "sdlc-studio/.config.yaml",
           f"review:\n  cross_family: {cross}\nrisk:\n  components:\n    src/pay: high\n")
    _write(root, "sdlc-studio/personas/seats/qa.md",
           "<!-- role: qa -->\n# Sam - QA amigo\n\ncharter\n\n## Lens\n\nx\n\n"
           "## Pushes Back When\n\nx\n\n## Shadow\n\nx\n")
    for unit in units:
        src = "src/pay/w.py" if unit >= "US5000" else "src/widget.py"
        _write(root, src, "x = 1\n")
        _write(root, f"sdlc-studio/stories/{unit}-widget.md",
               f"# {unit}: widget\n\n> **Status:** Review\n> **Points:** 2\n> **Epic:** EP0001\n"
               f"> **Affects:** {src}\n\n## Acceptance Criteria\n\n### AC1: works\n"
               "- **Verify:** shell true\n")
    return base, root


def _record(base: Path, root: Path, unit: str, *models: str, waiver: str | None = None):
    flags = ["--family-waiver", waiver] if waiver else []
    for flag, value in zip(("--author-model", "--reviewer-model"), models):
        flags += [flag, value]
    return _critic(base, "record", "--unit", unit, "--verdict", "APPROVE", *SEATS, *flags,
                   "--root", str(root))


def _independent(root: Path, unit: str) -> tuple[bool, str]:
    row = [v for v in critic.read_verdicts(root) if v["unit"] == unit][-1]
    return critic.independence(row["reviewer"], row["author"], row["source"])


class BlockTests(unittest.TestCase):

    def test_block_and_warn_act_on_high_risk_units_only(self) -> None:
        """AC5. Mutants: a same-family or unknown-family review clearing a high-risk unit under
        block; block or warn reaching a standard unit; a no-model high-risk record written under
        warn; the warning printed twice or not naming both models; the warn row not marked."""
        with tempfile.TemporaryDirectory() as d:
            base, root = _tree(d, "block", "US5001", "US5002", "US0003", "US5004")
            for unit, models in (("US5001", ("claude-opus-5-5", "claude-sonnet-5.5")),
                                 ("US5002", ("claude-opus-5-5", "unknown")),
                                 ("US0003", ("claude-opus-5-5", "claude-sonnet-5.5")),
                                 ("US5004", ("claude-opus-5-5", "gpt-5.4"))):
                r = _record(base, root, unit, *models)
                self.assertEqual(0, r.returncode, r.stdout + r.stderr)
            same, why = _independent(root, "US5001")
            self.assertFalse(same)
            for want in ("review.cross_family: block", "claude-opus-5-5", "claude-sonnet-5.5"):
                self.assertIn(want, why)
            unknown, why = _independent(root, "US5002")
            self.assertFalse(unknown)
            self.assertIn("review.cross_family: block", why)
            self.assertIn("not both of a known family", why)
            self.assertTrue(_independent(root, "US0003")[0])
            self.assertTrue(_independent(root, "US5004")[0])
        with tempfile.TemporaryDirectory() as d:
            base, root = _tree(d, "warn", "US5001", "US0002", "US5003")
            r = _record(base, root, "US5001", "claude-opus-5-5", "claude-sonnet-5.5")
            self.assertEqual(0, r.returncode, r.stdout + r.stderr)
            self.assertEqual(1, r.stderr.count("WARNING"), r.stderr)
            for want in ("claude-opus-5-5", "claude-sonnet-5.5", "review.cross_family: warn"):
                self.assertIn(want, r.stderr)
            self.assertTrue(_independent(root, "US5001")[0])
            self.assertEqual("same", critic._family_mark(
                critic.read_verdicts(root)[-1]["source"], critic.FAMILY_WARN))
            std = _record(base, root, "US0002", "claude-opus-5-5", "claude-sonnet-5.5")
            self.assertEqual(0, std.returncode, std.stdout + std.stderr)
            self.assertNotIn("WARNING", std.stderr)
            bare = _record(base, root, "US5003")
            self.assertNotEqual(0, bare.returncode)
            for want in ("--author-model", "--reviewer-model"):
                self.assertIn(want, bare.stderr)
            self.assertEqual({"US5001", "US0002"}, {v["unit"] for v in critic.read_verdicts(root)})
            dry = _critic(base, "record", "--unit", "US5003", "--verdict", "APPROVE", *SEATS,
                          "--root", str(root), "--dry-run")
            self.assertNotEqual(0, dry.returncode, dry.stdout + dry.stderr)


def _show(base: Path, root: Path) -> str:
    return _critic(base, "show", "--root", str(root)).stdout


class MarkTests(unittest.TestCase):

    def test_the_marks_and_the_waiver_are_pinned_and_a_waiver_admits_an_unknown_side(self) -> None:
        """Mutants: the family-block or family-warn text dropped from `show`; the waiver branch
        removed from the cross check (an unknown side then reads blocked or warns); a warn record
        naming one model refused; `different` not taking precedence over `cross_family`."""
        with tempfile.TemporaryDirectory() as d:
            base, root = _tree(d, "block", "US5001", "US5002")
            _record(base, root, "US5001", "claude-opus-5-5", "claude-sonnet-5.5")
            ok = _record(base, root, "US5002", "claude-opus-5-5", "grok-4.7",
                         waiver="D0100")
            self.assertEqual(0, ok.returncode, ok.stderr)
            self.assertNotIn("WARNING", ok.stderr)
            self.assertTrue(_independent(root, "US5002")[0])
            shown = _show(base, root)
            self.assertIn("[family-block same]", shown)
            self.assertNotIn("family-block unknown", shown)
        with tempfile.TemporaryDirectory() as d:
            base, root = _tree(d, "warn", "US5001", "US5002", "US5003")
            r = _record(base, root, "US5001", "claude-opus-5-5", "claude-sonnet-5.5")
            self.assertIn("[family-warn same]", _show(base, root))
            wv = _record(base, root, "US5002", "claude-opus-5-5", "grok-4.7",
                         waiver="D0100")
            self.assertEqual(0, wv.returncode, wv.stderr)
            self.assertNotIn("WARNING", wv.stderr)
            one = _record(base, root, "US5003", "claude-opus-5-5")
            self.assertEqual(0, one.returncode, one.stdout + one.stderr)
            self.assertIn("reviewer's model unknown", one.stderr)
            only = _critic(base, "record", "--unit", "US5003", "--verdict", "APPROVE", *SEATS,
                           "--reviewer-model", "gpt-5.4", "--root", str(root), "--dry-run")
            self.assertEqual(0, only.returncode, only.stdout + only.stderr)
            self.assertEqual(0, r.returncode)
        with tempfile.TemporaryDirectory() as d:
            base, root = _tree(d, "warn", "US5001")
            _write(root, "sdlc-studio/.config.yaml", "review:\n  reviewer_family: different\n"
                   "  cross_family: warn\nrisk:\n  components:\n    src/pay: high\n")
            r = _critic(base, "record", "--unit", "US5001", "--verdict", "APPROVE", *SEATS,
                        "--family-waiver", "D0100", "--root", str(root))
            self.assertEqual(0, r.returncode, r.stdout + r.stderr)


class BlockAcceptTests(AcceptFixture, unittest.TestCase):
    """`sprint lane accept` under `review.cross_family: block` on a high-risk unit."""

    def setUp(self) -> None:
        super().setUp()
        _write(self.root, "sdlc-studio/.config.yaml",
               "review:\n  cross_family: block\nrisk:\n  components:\n    src: high\n")
        _write(self.root, "sdlc-studio/personas/seats/engineering.md",
               "<!-- role: engineering -->\n# Dani\n\ncharter\n\n## Lens\n\nx\n\n"
               "## Pushes Back When\n\nx\n\n## Shadow\n\nx\n")
        notes = self.root / "sdlc-studio/.local/briefs.jsonl"
        notes.write_text(notes.read_text(encoding="utf-8") + json.dumps(
            {"fp": self.fp[GREEN], "unit": GREEN, "seat": "engineering", "tier": "full"}) + "\n",
            encoding="utf-8")
        _write(self.root, f"{lanes.RUN_RECORDS}/{GREEN}/s1.json", json.dumps(
            {"unit": GREEN, "harness": "claude", "model": None, "usage_model": "claude-opus-5-5",
             "started_at": "2026-12-22T01:00:00Z", "staged": ["src/a.py"]}))

    def _seat(self, reviewer: str, model: str | None):
        """Accept an APPROVE by `reviewer`, its model given to the record as a transcript would."""
        real = lanes._script

        def stub(root, script, *args, **kw):
            if script == "critic.py" and model:
                args = (*args, "--reviewer-model", model)
            return real(root, script, *args, **kw)
        return self._accept(GREEN, APPROVE, reviewer=reviewer, stub=stub,
                            at=Path(f"verdicts/{reviewer.split()[0]}.txt"))

    def test_two_blocked_approves_leave_the_unit_unmoved_and_say_why(self) -> None:
        for reviewer in ("qa-seat", "eng-seat (engineering)"):
            rc, out, err = self._seat(reviewer, None)
            self.assertEqual(1, rc, out + err)
            self.assertEqual("Review", _status(self.root, GREEN))
            self.assertIn("review.cross_family: block", out + err)
            self.assertIn("NOT moved", out + err)
        self.assertIn("reviewer's model unknown", err)
        self.assertIn("--family-waiver", err)

    def test_one_blocked_and_one_other_family_seat_still_owes_a_seat(self) -> None:
        rc, out, err = self._seat("qa-seat", "gpt-5.4")
        self.assertEqual(1, rc, out + err)
        rc, out, err = self._seat("eng-seat (engineering)", None)
        self.assertEqual(1, rc, out + err)
        self.assertEqual("Review", _status(self.root, GREEN))
        self.assertIn("only the qa seat has approved", out + err)

    def test_two_other_family_seats_move_the_unit(self) -> None:
        self.assertEqual(1, self._seat("qa-seat", "gpt-5.4")[0])
        rc, out, err = self._seat("eng-seat (engineering)", "gemini-3-pro")
        self.assertEqual(0, rc, out + err)
        self.assertEqual("Done", _status(self.root, GREEN))

    def _only_codex(self, staged: list[str]) -> None:
        """The unit's one lane run is a codex run on gpt-5.4 holding `staged`."""
        (self.root / lanes.RUN_RECORDS / GREEN / "s1.json").unlink()
        _write(self.root, f"{lanes.RUN_RECORDS}/{GREEN}/s2.json", json.dumps(
            {"unit": GREEN, "harness": "codex", "model": "gpt-5.4",
             "started_at": "2026-12-22T01:00:00Z", "staged": staged}))

    def _two_claude_seats(self, staged: list[str]) -> tuple[int, str]:
        self._only_codex(staged)
        self._seat("qa-seat", "claude-opus-5-5")
        rc, out, err = self._seat("eng-seat (engineering)", "claude-opus-5-5")
        return rc, out + err

    def test_a_run_that_staged_nothing_names_no_builder_to_the_record(self) -> None:
        """BG2130. Both claude seats' APPROVEs are blocked as an unknown author while the only
        run staged nothing."""
        rc, said = self._two_claude_seats([])
        self.assertNotEqual(0, rc, said)
        self.assertEqual("Review", _status(self.root, GREEN))

    def test_the_same_run_holding_staged_work_names_gpt_and_moves_the_unit(self) -> None:
        """The control: staged work makes the codex run the builder, and claude is another family."""
        rc, said = self._two_claude_seats(["src/a.py"])
        self.assertEqual(0, rc, said)
        self.assertEqual("Done", _status(self.root, GREEN))

    def test_a_misspelt_family_setting_is_a_refusal_naming_the_key(self) -> None:
        for value, want in (("blok", 2), ("block", 1)):
            with self.subTest(value=value):
                _write(self.root, "sdlc-studio/.config.yaml",
                       f"review:\n  cross_family: {value}\nrisk:\n  components:\n    src: high\n")
                rc, out, err = self._seat("qa-seat", None)
                self.assertEqual(want, rc, out + err)
                if want == 2:
                    self.assertIn("cross_family", out + err)
                    self.assertNotIn("Traceback", out + err)
                    self.assertEqual("Review", _status(self.root, GREEN))


class WarnTests(unittest.TestCase):

    def test_an_unlisted_single_model_id_warns_unknown_and_is_not_refused(self) -> None:
        """AC6. Mutants: a vendor family guessed for grok-4.7; the record refused for it; the
        warning silent or naming a vendor fallback. Control: grok-4.7 on both sides still
        warns and records."""
        with tempfile.TemporaryDirectory() as d:
            base, root = _tree(d, "warn", "US5001")
            r = _record(base, root, "US5001", "grok-4.7", "grok-4.7")
            self.assertEqual(0, r.returncode, r.stdout + r.stderr)
            self.assertEqual(1, r.stderr.count("WARNING"), r.stderr)
            self.assertIn("family unknown", r.stderr)
            self.assertIn("grok-4.7", r.stderr)
            for vendor in ("anthropic", "openai", "google", "claude", "gpt"):
                self.assertNotIn(vendor, r.stderr)
            row = critic.read_verdicts(root)[-1]
            self.assertEqual("unknown", critic._family_mark(row["source"], critic.FAMILY_WARN))
            self.assertEqual("unknown", critic.row_models(row)["reviewer_family"])
            self.assertTrue(_independent(root, "US5001")[0])


if __name__ == "__main__":
    unittest.main()
