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


class UnchangedExpressionTests(_Case):
    def test_unchanged_expression_keeps_its_stamp(self) -> None:
        self.write("true")
        _run(self.root)
        before = self.path.read_bytes()
        self.assertEqual(_run(self.root), 0)
        self.assertEqual(_run(self.root), 0)
        self.assertEqual(self.path.read_bytes(), before)
        self.assertIn(OLD_DATE, self.stamp(1))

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
