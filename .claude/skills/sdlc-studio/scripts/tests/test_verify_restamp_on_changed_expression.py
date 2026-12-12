"""A pass under a changed Verify expression restamps the criterion; an unchanged one keeps it."""
from __future__ import annotations

import contextlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import verify_ac  # noqa: E402

OLD_DATE = "2026-08-21"
REPORT_REL = Path("sdlc-studio") / ".local" / "verify-report.json"

STORY = """\
# BG0001: A bug

> **Status:** Open

## Acceptance Criteria

- [ ] **AC1** the first criterion
  - **Verify:** shell {cmd}
  - **Verified:** yes ({date})
  - **Evidence:** the old command ran green on 2026-08-21
- [ ] **AC2** the second criterion
  - **Verify:** shell test 2 -eq 2
  - **Verified:** yes ({date})
"""


def _run(root: Path, *extra: str) -> int:
    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
        return verify_ac.main(["run", "--root", str(root), "--id", "BG0001", *extra])


class _Case(unittest.TestCase):
    def setUp(self) -> None:
        self._td = tempfile.TemporaryDirectory(prefix="verify_restamp_")
        self.root = Path(self._td.name)
        (self.root / "scripts").mkdir()
        (self.root / "scripts" / "repo_map.py").write_text("# marker\n", encoding="utf-8")
        self.bugs = self.root / "sdlc-studio" / "bugs"
        self.bugs.mkdir(parents=True)
        self.path = self.bugs / "BG0001-a-bug.md"
        self.addCleanup(self._td.cleanup)

    def write(self, cmd: str) -> None:
        self.path.write_text(STORY.format(cmd=cmd, date=OLD_DATE), encoding="utf-8")

    def swap_command(self, old: str, new: str) -> None:
        text = self.path.read_text(encoding="utf-8")
        self.assertEqual(text.count(f"shell {old}\n"), 1)
        self.path.write_text(text.replace(f"shell {old}\n", f"shell {new}\n"), encoding="utf-8")

    def lines(self) -> list[str]:
        return self.path.read_text(encoding="utf-8").splitlines()

    def stamp(self, n: int) -> str:
        return [ln for ln in self.lines() if "**Verified:**" in ln][n - 1].strip()


class ChangedExpressionTests(_Case):
    def test_changed_expression_restamps(self) -> None:
        self.write("true")
        self.assertEqual(_run(self.root), 0)           # first run records the expression
        self.assertIn(OLD_DATE, self.stamp(1))         # nothing to compare against: kept
        self.swap_command("true", "test 1 -eq 1")      # a different expression, also passing
        self.assertEqual(_run(self.root), 0)
        today = verify_ac.sdlc_md.now_date()
        self.assertEqual(self.stamp(1), f"- **Verified:** yes ({today})")
        self.assertFalse([ln for ln in self.lines() if "**Evidence:**" in ln],
                         "the earlier expression's evidence stayed attached")
        self.assertIn(OLD_DATE, self.stamp(2))         # the criterion left alone is not touched

    def test_changed_expression_restamps_across_a_failed_run(self) -> None:
        self.write("true")
        _run(self.root)
        self.swap_command("true", "false")
        self.assertEqual(_run(self.root), 1)           # red: downgraded
        self.swap_command("false", "test 1 -eq 1")
        self.assertEqual(_run(self.root), 0)
        self.assertEqual(self.stamp(1), f"- **Verified:** yes ({verify_ac.sdlc_md.now_date()})")
        self.assertFalse([ln for ln in self.lines() if "**Evidence:**" in ln],
                         "the earlier expression's evidence survived an intervening red run")

    def test_changed_expression_restamps_across_a_failed_run_with_one_criterion(self) -> None:
        only = STORY.format(cmd="true", date=OLD_DATE).split("- [ ] **AC2**")[0]
        self.path.write_text(only, encoding="utf-8")
        _run(self.root)
        self.swap_command("true", "false")
        self.assertEqual(_run(self.root), 1)
        self.swap_command("false", "test 1 -eq 1")
        self.assertEqual(_run(self.root), 0)
        self.assertFalse([ln for ln in self.lines() if "**Evidence:**" in ln])
        self.assertEqual(self.stamp(1), f"- **Verified:** yes ({verify_ac.sdlc_md.now_date()})")

    def test_changed_expression_restamps_when_the_old_expression_returns_after_a_red_run(self) -> None:
        self.write("true")
        _run(self.root)
        self.swap_command("true", "false")
        _run(self.root)
        self.swap_command("false", "true")             # back to the expression the evidence is for
        self.assertEqual(_run(self.root), 0)
        self.assertTrue([ln for ln in self.lines() if "**Evidence:**" in ln])

    def test_changed_expression_restamps_second_verify_line(self) -> None:
        text = STORY.format(cmd="true", date=OLD_DATE).replace(
            "  - **Verify:** shell true\n",
            "  - **Verify:** shell true\n  - **Verify:** shell test 3 -eq 3\n")
        self.path.write_text(text, encoding="utf-8")
        _run(self.root)
        self.path.write_text(text.replace("test 3 -eq 3", "test 4 -eq 4"), encoding="utf-8")
        self.assertEqual(_run(self.root), 0)
        self.assertEqual(self.stamp(1), f"- **Verified:** yes ({verify_ac.sdlc_md.now_date()})")

    def test_changed_expression_drops_evidence_wherever_it_sits_and_keeps_siblings(self) -> None:
        text = STORY.format(cmd="true", date=OLD_DATE)
        self.path.write_text(text, encoding="utf-8")
        _run(self.root)
        self.swap_command("true", "test 1 -eq 1")
        text = self.path.read_text(encoding="utf-8").replace(
            "  - **Evidence:** the old command ran green on 2026-08-21\n",
            "  - **Notes:** keep me\n  - **Evidence:** old run\n\n    second paragraph\n"
            "  - **Notes:** keep me too\n")
        text = text.replace("  - **Verified:** yes (2026-08-21)\n  - **Notes:** keep me",
                            "  - **Evidence:** before the stamp\n"
                            "  - **Verified:** yes (2026-08-21)\n  - **Notes:** keep me", 1)
        self.path.write_text(text, encoding="utf-8")
        self.assertEqual(_run(self.root), 0)
        body = "\n".join(self.lines())
        self.assertNotIn("Evidence", body)
        self.assertNotIn("second paragraph", body)
        self.assertIn("keep me too", body)
        self.assertIn("**Notes:** keep me\n", body + "\n")

    def test_changed_expression_leaves_a_hand_verified_stamp(self) -> None:
        self.write("true")
        _run(self.root)
        text = self.path.read_text(encoding="utf-8").replace(
            f"- **Verified:** yes ({OLD_DATE})\n  - **Evidence:**",
            f"- **Verified:** manual ({OLD_DATE})\n  - **Evidence:**")
        self.path.write_text(text, encoding="utf-8")
        self.swap_command("true", "test 1 -eq 1")
        self.assertEqual(_run(self.root), 0)
        self.assertEqual(self.stamp(1), f"- **Verified:** manual ({OLD_DATE})")

    def test_changed_expression_dry_run_writes_nothing(self) -> None:
        self.write("true")
        _run(self.root)
        self.swap_command("true", "test 1 -eq 1")
        before = self.path.read_bytes()
        self.assertEqual(_run(self.root, "--dry-run"), 0)
        self.assertEqual(self.path.read_bytes(), before)


class RestampTests(_Case):
    def test_an_expression_borrowed_from_another_criterion_is_restamped(self) -> None:
        self.write("true")
        _run(self.root)
        self.swap_command("true", "test 2 -eq 2")      # AC1 now reads exactly as AC2 does
        self.assertEqual(_run(self.root), 0)
        self.assertEqual(self.stamp(1), f"- **Verified:** yes ({verify_ac.sdlc_md.now_date()})")
        self.assertFalse([ln for ln in self.lines() if "**Evidence:**" in ln],
                         "the borrowed expression kept the earlier expression's evidence")
        self.assertIn(OLD_DATE, self.stamp(2))         # the criterion it borrowed from is untouched

    def test_two_criteria_that_always_shared_an_expression_keep_their_stamps(self) -> None:
        self.path.write_text(STORY.format(cmd="test 2 -eq 2", date=OLD_DATE), encoding="utf-8")
        _run(self.root)
        before = self.path.read_bytes()
        self.assertEqual(_run(self.root), 0)
        self.assertEqual(self.path.read_bytes(), before)


    def test_a_criterion_that_only_lost_a_sharer_keeps_its_stamp(self) -> None:
        # AC2 and AC3 share one expression; AC1 and AC2 are deleted and AC3 becomes AC1. The new
        # AC1 holds an expression its id did not hold before, but fewer criteria now hold it, so
        # nothing was borrowed and the stamp stays.
        text = STORY.format(cmd="test 7 -eq 7", date=OLD_DATE) + (
            "- [ ] **AC3** the third criterion\n"
            "  - **Verify:** shell test 2 -eq 2\n"
            f"  - **Verified:** yes ({OLD_DATE})\n"
            "  - **Evidence:** the shared command ran green on 2026-08-21\n")
        self.path.write_text(text, encoding="utf-8")
        _run(self.root)
        head, rest = text.split("- [ ] **AC1**")
        survivor = rest.split("- [ ] **AC3**")[1]
        self.path.write_text(head + "- [ ] **AC1**" + survivor, encoding="utf-8")
        self.assertEqual(len([ln for ln in self.lines() if "**Verify:**" in ln]), 1)
        before = self.path.read_bytes()
        self.assertEqual(_run(self.root), 0)
        self.assertEqual(self.path.read_bytes(), before)
        self.assertEqual(self.stamp(1), f"- **Verified:** yes ({OLD_DATE})")
        self.assertEqual(len([ln for ln in self.lines() if "**Evidence:**" in ln]), 1)


class ExpressionSwapLimitTests(_Case):
    def test_two_criteria_that_swap_their_expressions_are_not_restamped(self) -> None:
        # A stated limit: swapping two criteria's expressions leaves every expression and every
        # holder count as it was, which reads exactly like renumbering two unchanged criteria, so
        # neither stamp is re-dated and AC1's evidence stays.
        self.write("true")
        _run(self.root)
        text = self.path.read_text(encoding="utf-8")
        self.assertEqual(text.count("shell true\n"), 1)
        self.assertEqual(text.count("shell test 2 -eq 2\n"), 1)
        swapped = (text.replace("shell true\n", "shell SWAP\n")
                   .replace("shell test 2 -eq 2\n", "shell true\n")
                   .replace("shell SWAP\n", "shell test 2 -eq 2\n"))
        self.path.write_text(swapped, encoding="utf-8")
        before = self.path.read_bytes()
        self.assertEqual(_run(self.root), 0)
        self.assertEqual(self.path.read_bytes(), before)
        self.assertEqual(self.stamp(1), f"- **Verified:** yes ({OLD_DATE})")
        self.assertEqual(self.stamp(2), f"- **Verified:** yes ({OLD_DATE})")
        self.assertEqual(len([ln for ln in self.lines() if "**Evidence:**" in ln]), 1)


class UnchangedExpressionTests(_Case):
    def test_unchanged_expression_keeps_its_stamp(self) -> None:
        self.write("true")
        _run(self.root)
        before = self.path.read_bytes()
        self.assertEqual(_run(self.root), 0)
        self.assertEqual(_run(self.root), 0)
        self.assertEqual(self.path.read_bytes(), before)
        self.assertIn(OLD_DATE, self.stamp(1))

    def test_unchanged_expression_keeps_its_stamp_when_criteria_are_renumbered(self) -> None:
        self.write("true")
        _run(self.root)
        text = self.path.read_text(encoding="utf-8")
        text = text.replace("- [ ] **AC2**", "- [ ] **AC3**").replace("- [ ] **AC1**", "- [ ] **AC2**")
        text = text.replace("## Acceptance Criteria\n\n", "## Acceptance Criteria\n\n"
                            "- [ ] **AC1** a new first criterion\n  - **Verify:** shell test 5 -eq 5\n", 1)
        self.path.write_text(text, encoding="utf-8")
        self.assertEqual(_run(self.root), 0)
        kept = [ln for ln in self.lines() if "**Evidence:**" in ln]
        self.assertEqual(len(kept), 1, "renumbering deleted an unchanged criterion's evidence")
        self.assertEqual(self.stamp(1), f"- **Verified:** yes ({verify_ac.sdlc_md.now_date()})")  # new AC1
        self.assertIn(OLD_DATE, self.stamp(2))
        self.assertIn(OLD_DATE, self.stamp(3))

    def test_unchanged_expression_keeps_its_stamp_with_no_prior_report(self) -> None:
        self.write("true")
        before = self.path.read_bytes()
        self.assertEqual(_run(self.root), 0)
        self.assertEqual(self.path.read_bytes(), before)

    def test_report_records_each_criterion_expression(self) -> None:
        self.write("true")
        _run(self.root)
        entry = json.loads((self.root / REPORT_REL).read_text(encoding="utf-8"))["stories"]
        recorded = entry["BG0001-a-bug"]["verifier_fingerprints"]
        self.assertEqual(set(recorded), {"AC1", "AC2"})
        self.assertNotEqual(recorded["AC1"], recorded["AC2"])  # two different expressions


if __name__ == "__main__":
    unittest.main()
