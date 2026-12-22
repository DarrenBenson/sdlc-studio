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
import loader  # noqa: E402
from test_critic_verdict_provenance import _critic, _write  # noqa: E402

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


def _record(base: Path, root: Path, unit: str, *models: str):
    flags = []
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
