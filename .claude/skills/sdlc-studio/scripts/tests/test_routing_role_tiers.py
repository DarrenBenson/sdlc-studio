"""US1372: `routing.roles` gives each role (builder, repair, reviewer) a tier the project maps to
its own models; the lane brief names it, a role with no mapped model inherits and the brief says
so, and a reviewer below its builder is refused without a recorded decision.

Driven through `sprint.py plan` and `sprint.py lane brief` in-process against a throwaway project;
the repair brief is the dispatch's own record rendered with a repair scope attached.
"""
# test-census-subject: .claude/skills/sdlc-studio/scripts/sprint.py
from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_effort_setting as base  # noqa: E402

REPO = Path(__file__).resolve().parents[5]
MODEL = "acme-mid-7"


def _tier_lines(brief: str) -> list[str]:
    return [ln for ln in brief.splitlines() if ln.startswith("Model tier:")]


def _repair_brief(root: Path) -> str:
    """The brief `lane brief --repair` prints for the unit: its dispatch record, a repair
    scope attached, through the same renderer."""
    sprint = base._live("sprint")
    [rec] = sprint.lane_dispatch(root, [base.UID], "engineering")["briefs"]
    rec["repair"] = {"unit": base.UID, "refusal": None, "reject": None}
    return sprint.lane_brief_text(rec)


@unittest.skipUnless(base.HAVE_YAML, "the project config is read through PyYAML")
class RoutingRoleTiersTests(unittest.TestCase):
    def test_a_role_tier_is_named_in_the_lane_brief_with_the_projects_model(self) -> None:
        """AC1. MUTANTS: the model id dropped from the line; the repair brief naming the builder;
        the plan row carrying no tier."""
        cfg = (f"routing:\n  models: {{medium: {MODEL}}}\n"
               "  roles: {builder: medium, repair: medium}\n")
        with tempfile.TemporaryDirectory() as d:
            root = base._project(d, cfg)
            rc, out, _err = base._plan(root)
            self.assertEqual(rc, 0)
            self.assertEqual(base._row(out)["role_tiers"]["builder"],
                             {"tier": "medium", "model": MODEL})
            [line] = _tier_lines(base._brief(root))
            self.assertIn(f"the builder on the medium tier (model {MODEL})", line)
            self.assertNotIn("repair on", line)
            self.assertIn("the reviewer inherits", line)
            [line] = _tier_lines(_repair_brief(root))
            self.assertIn(f"the repair on the medium tier (model {MODEL})", line)
            self.assertNotIn("builder on", line)

    def test_a_role_with_no_mapped_tier_inherits_and_the_brief_says_so(self) -> None:
        """AC2. MUTANTS: a model id named for a tier the project did not map; a silent brief."""
        with tempfile.TemporaryDirectory() as d:
            [line] = _tier_lines(base._brief(base._project(d)))
            self.assertIn("builder and reviewer inherit the session's model", line)
        cfg = "routing:\n  models: {large: big-1}\n  roles: {builder: medium}\n"
        with tempfile.TemporaryDirectory() as d:
            root = base._project(d, cfg)
            [line] = _tier_lines(base._brief(root))
            self.assertIn("mapped to the medium tier but routing.models declares no model", line)
            self.assertIn("builder and reviewer inherit the session's model", line)
            self.assertNotIn("big-1", line)
            _rc, out, _err = base._plan(root)
            self.assertEqual(base._row(out)["role_tiers"]["builder"],
                             {"tier": "medium", "model": None})

    def test_a_reviewer_below_its_builder_is_refused_without_a_decision_row(self) -> None:
        """AC3. MUTANTS: a smaller reviewer accepted; an absent id accepted; equal tiers
        refused."""
        def cfg(reviewer: str, extra: str = "") -> str:
            return f"routing:\n  roles: {{builder: large, reviewer: {reviewer}{extra}}}\n"
        with tempfile.TemporaryDirectory() as d:
            root = base._project(d, cfg("small"))
            cfg_path = root / "sdlc-studio" / ".config.yaml"
            rc, out, err = base._plan(root)
            self.assertEqual(rc, 2, out + err)
            self.assertIn("small", err)
            self.assertIn("large", err)
            self.assertEqual(out.strip(), "")
            cfg_path.write_text(cfg("small", ", reviewer_below_builder: D0042"), encoding="utf-8")
            rc, _out, err = base._plan(root)
            self.assertEqual(rc, 2)
            self.assertIn("D0042", err)
            (root / "sdlc-studio" / "decisions.md").write_text(
                "# Decisions\n\n| ID | Decision |\n| --- | --- |\n| D0042 | Allowed. |\n",
                encoding="utf-8")
            rc, _out, err = base._plan(root)
            self.assertEqual(rc, 0, err)
            self.assertIn("D0042", err)
            for ok in ("large", "xlarge"):
                cfg_path.write_text(cfg(ok), encoding="utf-8")
                rc, _out, err = base._plan(root)
                self.assertEqual(rc, 0, err)
            cfg_path.write_text("routing:\n  roles: {builder: huge}\n", encoding="utf-8")
            self.assertEqual(base._plan(root)[0], 2)
            cfg_path.write_text("routing:\n  roles: {approver: large}\n", encoding="utf-8")
            rc, _out, err = base._plan(root)
            self.assertEqual(rc, 2)
            self.assertIn("routing.roles.approver", err)

    def test_a_non_mapping_routing_still_briefs_the_lane(self) -> None:
        """Regression: `routing: on` is not a mapping, so no role is mapped; `lane brief` prints
        its brief and exits 0 as it did before role tiers, beside a mapping control.
        MUTANTS: routing.models read off the raw value."""
        with tempfile.TemporaryDirectory() as d:
            root = base._project(d, "routing:\n  models: {medium: m}\n  roles: {builder: medium}\n")
            [line] = _tier_lines(base._brief(root))  # control: a mapping names its role
            self.assertIn("the builder on the medium tier (model m)", line)
        for value in ("on", "[a]"):
            with self.subTest(routing=value), tempfile.TemporaryDirectory() as d:
                root = base._project(d, f"routing: {value}\n")
                brief = base._brief(root)  # raises on a non-zero exit
                self.assertIn(base.UID, brief)
                [line] = _tier_lines(brief)
                self.assertIn("inherit", line)
                self.assertNotIn("medium", line)

    def test_this_repository_routes_builders_and_repairs_as_d0676_rules(self) -> None:
        """AC4: this repository's own config, read through the shipped setting reader."""
        sprint = base._live("sprint")
        setting = sprint.role_tiers(REPO)
        self.assertEqual(setting["roles"]["builder"], {"tier": "medium", "model": "sonnet"})
        self.assertEqual(setting["roles"]["repair"], {"tier": "medium", "model": "sonnet"})
        self.assertEqual(setting["roles"]["reviewer"], {"tier": None, "model": None})
        self.assertEqual(setting["inherit"], ["reviewer"])
        text = sprint.lane_brief_text({"id": "US0001", "criteria": [], "role_tiers": setting})
        self.assertIn("the builder on the medium tier (model sonnet)", text)
        self.assertIn("the reviewer inherits the session's model", text)
        self.assertNotRegex(json.dumps(setting), r"\d{8}")


if __name__ == "__main__":
    unittest.main()
