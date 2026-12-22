"""`review.reviewer_family` and `review.cross_family` share one family table, and the stricter
setting holds when both are set: `critic.py record` refuses a same-family verdict once, naming
both settings and both models, and an unknown family needs a recorded waiver.
"""
# test-census-subject: .claude/skills/sdlc-studio/scripts/lib/model_family.py
from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import loader  # noqa: E402
from test_critic_verdict_provenance import _critic, _project  # noqa: E402

from lib import model_family  # noqa: E402

critic = loader.load_script("critic")
SEATS = ("--reviewer", "qa-seat", "--author", "builder (engineering)")


def _configure(root: Path, reviewer_family: str, cross_family: str) -> None:
    cfg = root / "sdlc-studio" / ".config.yaml"
    cfg.parent.mkdir(parents=True, exist_ok=True)
    cfg.write_text(f"review:\n  reviewer_family: {reviewer_family}\n"
                   f"  cross_family: {cross_family}\n", encoding="utf-8")


def _record(base: Path, root: Path, unit: str, author_model: str, reviewer_model: str,
            *more: str):
    return _critic(base, "record", "--unit", unit, "--verdict", "APPROVE", *SEATS,
                   "--author-model", author_model, "--reviewer-model", reviewer_model,
                   "--root", str(root), *more)


class MergeTests(unittest.TestCase):

    def test_both_settings_use_the_one_family_table(self) -> None:
        """AC1. Mutants: a second family table in `critic.py` (an id the one table is given
        reads another family under either setting); one setting reading its own."""
        source = (Path(loader.__file__).resolve().parent.parent / "critic.py").read_text(
            encoding="utf-8")
        self.assertNotIn('"claude-"', source)
        self.assertNotIn("'claude-'", source)
        table = {**model_family.FAMILIES, "anthropic": (*model_family.FAMILIES["anthropic"],
                                                         "acme-")}
        for cross in ("off", "block"):
            with tempfile.TemporaryDirectory() as d:
                root = Path(d)
                _project(root, "US0001")
                _configure(root, "different", cross)
                src = "reviewer-model:claude-opus-5-5 author-model:acme-coder-2"
                self.assertIn("reads unknown", critic.family_refusal(root, src) or "")
                with mock.patch.object(model_family, "FAMILIES", table):
                    why = critic.family_refusal(root, src)
                self.assertIn("both anthropic", why or "")

    def test_the_stricter_setting_holds_and_names_both(self) -> None:
        """AC2. Mutants: the looser setting (warn) winning, so the verdict is written; the
        refusal naming one setting; a row written and then refused. Controls: another family
        records; the defaults record a same-family verdict."""
        with tempfile.TemporaryDirectory() as d:
            base = Path(d)
            root = base / "proj"
            root.mkdir()
            _project(root, "US0001", "US0002", "US0003")
            plain = _record(base, root, "US0003", "claude-opus-5-5", "claude-sonnet-5.5")
            self.assertEqual(0, plain.returncode, plain.stdout + plain.stderr)
            _configure(root, "different", "warn")
            r = _record(base, root, "US0001", "claude-opus-5-5", "claude-sonnet-5.5")
            self.assertNotEqual(0, r.returncode)
            for want in ("review.reviewer_family: different", "review.cross_family: warn",
                         "claude-opus-5-5", "claude-sonnet-5.5", "anthropic"):
                self.assertIn(want, r.stderr)
            self.assertEqual(1, r.stderr.count("record refused"), r.stderr)
            self.assertNotIn("WARNING", r.stderr)
            self.assertEqual([], [v for v in critic.read_verdicts(root) if v["unit"] == "US0001"])
            ok = _record(base, root, "US0002", "claude-opus-5-5", "gpt-5.4")
            self.assertEqual(0, ok.returncode, ok.stdout + ok.stderr)

    def test_an_unlisted_single_model_id_reads_unknown_and_takes_a_waiver(self) -> None:
        """AC3. Mutants: grok-4.7 guessed into a family; refused as no vendor's model even with
        the waiver; the waiver admitting the row and leaving no record of itself."""
        with tempfile.TemporaryDirectory() as d:
            base = Path(d)
            root = base / "proj"
            root.mkdir()
            _project(root, "US0001")
            _configure(root, "different", "off")
            r = _record(base, root, "US0001", "claude-opus-5-5", "grok-4.7")
            self.assertNotEqual(0, r.returncode)
            self.assertIn("grok-4.7", r.stderr)
            self.assertIn("reads unknown", r.stderr)
            self.assertIn("never guessed into a family", r.stderr)
            self.assertIn("--family-waiver", r.stderr)
            self.assertEqual([], critic.read_verdicts(root))
            ok = _record(base, root, "US0001", "claude-opus-5-5", "grok-4.7",
                         "--family-waiver", "D0100")
            self.assertEqual(0, ok.returncode, ok.stdout + ok.stderr)
            got = critic.row_models(critic.read_verdicts(root)[-1])
            self.assertEqual(("grok-4.7", "unknown", "D0100"),
                             (got["reviewer_model"], got["reviewer_family"], got["waiver"]))


    def test_a_dry_run_refuses_what_the_record_refuses(self) -> None:
        """A dry run checks the family settings as the record does. Mutant: the dry run skips
        `family_refusal`, so it reports "would be recorded" for a verdict the record refuses.
        Control: another family passes the dry run."""
        with tempfile.TemporaryDirectory() as d:
            base = Path(d)
            root = base / "proj"
            root.mkdir()
            _project(root, "US0001")
            _configure(root, "different", "off")
            dry = _record(base, root, "US0001", "claude-opus-5-5", "claude-sonnet-5.5",
                          "--dry-run")
            self.assertNotEqual(0, dry.returncode, dry.stdout + dry.stderr)
            self.assertNotIn("would be recorded", dry.stdout)
            self.assertIn("review.reviewer_family: different", dry.stdout + dry.stderr)
            ok = _record(base, root, "US0001", "claude-opus-5-5", "gpt-5.4", "--dry-run")
            self.assertEqual(0, ok.returncode, ok.stdout + ok.stderr)
            self.assertIn("would be recorded", ok.stdout)
            self.assertEqual([], [v for v in critic.read_verdicts(root) if v["unit"] == "US0001"])

if __name__ == "__main__":
    unittest.main()
