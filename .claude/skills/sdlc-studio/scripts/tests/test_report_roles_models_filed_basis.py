"""A page filed before the `roles_models` figure re-derives without it (BG1815).

US1371 added `roles_models` inside the existing Cost by role section. `revalidate` and the sign
check re-derive an unsigned page, so a page filed without the figure must re-derive without it,
while a page filed with it still has it compared.
"""
# test-census-subject: .claude/skills/sdlc-studio/scripts/sprint_report.py
from __future__ import annotations

import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import gitutil  # noqa: E402 - the confined git helper
import sprint  # noqa: E402
import sprint_report as sr  # noqa: E402
import test_report_cache_read_trend as crt  # noqa: E402 - the shared fixture
import test_sprint_report as tsr  # noqa: E402 - the fixture run

AS_OF = crt.AS_OF


def roles_figures(page: dict) -> dict:
    return next(s for s in page["sections"] if s["key"] == "cost_roles")["figures"]


class RolesModelsFiledBasisTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.mkdtemp(prefix="roles-models-")
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.root = Path(self.tmp)
        tsr.fixture_run(self.root)
        crt.stamp_roles(self.root, {"builder": 0.40, "reviewer": 0.30})
        for cmd in (["init", "-q", "."], ["add", "-A"],
                    ["-c", "user.name=t", "-c", "user.email=t@t", "-c", "commit.gpgsign=false",
                     "commit", "-qm", "the delivered batch"]):
            gitutil.git(cmd, self.root, check=False)

    def test_ac1_a_page_filed_without_roles_models_revalidates_and_seals(self) -> None:
        """AC1. MUTANTS: the re-derivation always stating the figure; the gate reading the
        closing reading's split rather than the filed page."""
        before = sr.build_report(self.root, tsr.FIX_RETRO, as_of=AS_OF, roles_models_rule=False)
        self.assertNotIn("roles_models", roles_figures(before))
        rid = sr.file_report(self.root, before)
        check = sr.revalidate(self.root, rid)
        self.assertTrue(check["valid"], check.get("changes"))
        self.assertEqual([], check["changes"])
        self.assertEqual("", sprint._page_no_longer_matches(self.root, rid))

    def test_ac2_control_a_page_filed_with_roles_models_still_compares_it(self) -> None:
        """AC2. MUTANTS: the gate always False; the figure no longer digested."""
        page = sr.build_report(self.root, tsr.FIX_RETRO, as_of=AS_OF)
        self.assertIn("not available", roles_figures(page)["roles_models"]["value"])
        rid = sr.file_report(self.root, page)
        self.assertTrue(sr.revalidate(self.root, rid)["valid"])
        path = sr.report_dir(self.root) / f"{rid}.json"
        stored = json.loads(path.read_text(encoding="utf-8"))
        roles_figures(stored)["roles_models"]["value"] = "builder on x: 1 tokens, $0.01"
        path.write_text(json.dumps(stored), encoding="utf-8")
        check = sr.revalidate(self.root, rid)
        self.assertFalse(check["valid"])
        self.assertIn("roles_models", json.dumps(check))
        self.assertIn("roles_models", sprint._page_no_longer_matches(self.root, rid))


if __name__ == "__main__":
    unittest.main()
