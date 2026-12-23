"""`review.reviewer_family` and `review.cross_family`: both default to doing nothing, `different`
refuses a same-family verdict naming both models, an unknown family needs a recorded waiver that
`critic.py show` prints, and a value outside a setting's vocabulary is refused, not read as off.
"""
# test-census-subject: .claude/skills/sdlc-studio/scripts/critic.py
from __future__ import annotations

import re
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import loader  # noqa: E402
from test_critic_verdict_provenance import _critic, _project  # noqa: E402

critic = loader.load_script("critic")
SKILL = Path(loader.__file__).resolve().parents[2]
SEATS = ("--reviewer", "qa-seat", "--author", "builder (engineering)")


def _configure(root: Path, **review: str) -> None:
    cfg = root / "sdlc-studio" / ".config.yaml"
    cfg.parent.mkdir(parents=True, exist_ok=True)
    cfg.write_text("review:\n" + "".join(f"  {k}: {v}\n" for k, v in review.items()),
                   encoding="utf-8")


def _record(base: Path, root: Path, unit: str, author_model: str, reviewer_model: str, *more):
    return _critic(base, "record", "--unit", unit, "--verdict", "APPROVE", *SEATS,
                   "--author-model", author_model, "--reviewer-model", reviewer_model,
                   "--root", str(root), *more)


def _tree(d: str, *units: str) -> tuple[Path, Path]:
    base = Path(d)
    root = base / "proj"
    root.mkdir()
    _project(root, *units)
    return base, root


class ReviewerFamilyTests(unittest.TestCase):

    def test_the_defaults_change_nothing_and_a_same_family_verdict_records(self) -> None:
        """AC1. Mutants: a default that acts as `different`; a message printed under the
        defaults; the reference or the shipped file stating another default. Control: the
        row counts as the unit's independent review."""
        defaults = (SKILL / "templates" / "config-defaults.yaml").read_text(encoding="utf-8")
        self.assertRegex(defaults, r"(?m)^  reviewer_family: any$")
        self.assertRegex(defaults, r'(?m)^  cross_family: "off"$')
        row = re.search(r"^\| `review\.reviewer_family`, `review\.cross_family` \| `any`, `off` \|",
                        (SKILL / "reference-config.md").read_text(encoding="utf-8"), re.M)
        self.assertTrue(row, "the reference does not state the defaults `any`, `off`")
        with tempfile.TemporaryDirectory() as d:
            base, root = _tree(d, "US0001")
            # a high-risk unit, where a default of `warn` or `block` would act
            (root / "sdlc-studio").mkdir(exist_ok=True)
            (root / "sdlc-studio" / ".config.yaml").write_text(
                "risk:\n  components:\n    src: high\n", encoding="utf-8")
            self.assertTrue(critic._top_class(root, "US0001"))
            r = _record(base, root, "US0001", "claude-opus-5-5", "claude-sonnet-5.5")
            self.assertEqual(0, r.returncode, r.stdout + r.stderr)
            self.assertNotIn("WARNING", r.stderr)
            self.assertNotIn("refused", r.stdout + r.stderr)
            got = critic.read_verdicts(root)[-1]
            self.assertTrue(critic.independence(got["reviewer"], got["author"],
                                                got["source"])[0])

    def test_a_same_family_verdict_is_refused_naming_both(self) -> None:
        """AC2. Mutants: a refusal only when the two ids are identical; a row written and then
        warned about; the other-family verdict refused too; a message naming one model."""
        with tempfile.TemporaryDirectory() as d:
            base, root = _tree(d, "US0001", "US0002")
            _configure(root, reviewer_family="different")
            r = _record(base, root, "US0001", "claude-opus-5-5", "claude-sonnet-5.5")
            self.assertNotEqual(0, r.returncode)
            for want in ("claude-opus-5-5", "claude-sonnet-5.5", "anthropic"):
                self.assertIn(want, r.stderr)
            self.assertEqual([], [v for v in critic.read_verdicts(root)])
            ok = _record(base, root, "US0002", "claude-opus-5-5", "gpt-5.4")
            self.assertEqual(0, ok.returncode, ok.stdout + ok.stderr)
            self.assertEqual(["US0002"], [v["unit"] for v in critic.read_verdicts(root)])

    def test_an_unknown_family_needs_a_recorded_waiver(self) -> None:
        """AC3. Mutants: unknown read as different; the waiver admitting the row without
        recording it; `show` silent on the waiver; the refusal not naming the waiver flag."""
        with tempfile.TemporaryDirectory() as d:
            base, root = _tree(d, "US0001")
            _configure(root, reviewer_family="different")
            r = _record(base, root, "US0001", "claude-opus-5-5", "unknown")
            self.assertNotEqual(0, r.returncode)
            self.assertIn("--family-waiver", r.stderr)
            self.assertEqual([], critic.read_verdicts(root))
            ok = _record(base, root, "US0001", "claude-opus-5-5", "unknown",
                         "--family-waiver", "D0100")
            self.assertEqual(0, ok.returncode, ok.stdout + ok.stderr)
            self.assertEqual("D0100", critic.row_models(critic.read_verdicts(root)[-1])["waiver"])
            shown = _critic(base, "show", "--root", str(root))
            self.assertIn("family waiver D0100", shown.stdout + shown.stderr)

    def test_an_unrecognised_value_is_refused_not_read_as_off(self) -> None:
        """AC4. Mutants: a misspelt value read as `any` or `off`; the refusal missing the key,
        the value or the allowed values; a row written before the refusal; the dry run reading
        the value as off."""
        cases = (("reviewer_family", "diferent", ("review.reviewer_family", "diferent",
                                                  "any", "different")),
                 # BG2181: YAML reads the bare word as False, which only `cross_family` takes
                 ("reviewer_family", "off", ("review.reviewer_family is 'off'", "any", "different")),
                 ("cross_family", "strict", ("review.cross_family", "strict",
                                             "off", "warn", "block")))
        for key, value, wanted in cases:
            with self.subTest(key=key, value=value), tempfile.TemporaryDirectory() as d:
                base, root = _tree(d, "US0001")
                _configure(root, **{key: value})
                for extra in ((), ("--dry-run",)):
                    r = _record(base, root, "US0001", "claude-opus-5-5", "claude-sonnet-5.5",
                                *extra)
                    self.assertNotEqual(0, r.returncode, r.stdout + r.stderr)
                    for want in wanted:
                        self.assertIn(want, r.stdout + r.stderr)
                self.assertEqual([], critic.read_verdicts(root))

    def test_a_bare_off_turns_the_cross_family_check_off(self) -> None:
        """BG2181 control. MUTANT: a bare `off` is refused for the setting that takes it."""
        with tempfile.TemporaryDirectory() as d:
            base, root = _tree(d, "US0001")
            _configure(root, cross_family="off")
            r = _record(base, root, "US0001", "claude-opus-5-5", "claude-sonnet-5.5")
            self.assertEqual(0, r.returncode, r.stdout + r.stderr)


if __name__ == "__main__":
    unittest.main()
