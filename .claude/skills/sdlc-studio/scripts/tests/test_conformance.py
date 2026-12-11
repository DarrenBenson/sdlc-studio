"""Unit tests for conformance.py (RED first - the script does not exist yet).

Run from the repo root:
    python3 -m unittest discover -s .claude/skills/sdlc-studio/scripts/tests
"""
from __future__ import annotations

import contextlib
import importlib.util
import io
import json
import subprocess
import sys
import tempfile
import shutil
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))  # tests/ dir, for the sibling helper
import gitutil  # noqa: E402 - confined git for the fixture repos below

SCRIPT = Path(__file__).resolve().parent.parent / "conformance.py"


def _load():
    spec = importlib.util.spec_from_file_location("conformance", SCRIPT)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    sys.modules["conformance"] = mod
    spec.loader.exec_module(mod)
    return mod


def _story(root, num, *, epic=True, ac=True, verify=True, status="Ready", verified="yes"):
    d = root / "sdlc-studio" / "stories"
    d.mkdir(parents=True, exist_ok=True)
    lines = [f"# US{num:04d}: sample", "", f"> **Status:** {status}"]
    if epic:
        lines.append("> **Epic:** [EP0001: x](../epics/EP0001-x.md)")
    lines.append("")
    if ac:
        lines += ["## Acceptance Criteria", "", "### AC1: works", "- **Given** a thing"]
        if verify:
            lines.append("- **Verify:** shell echo ok")
        if status == "Done":
            lines.append(f"- **Verified:** {verified} (2026-01-01)")
    (d / f"US{num:04d}-sample.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def _units(root):
    return {u["id"]: u for u in _load().detect_conformance(root)["units"]}


class StageTests(unittest.TestCase):
    def test_full_story_all_stages_true(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            _story(root, 1)
            u = _units(root)["US0001"]
            self.assertTrue(u["conformant"])
            self.assertEqual(u["missing"], [])
            self.assertTrue(all(u["stages"][s] for s in ("decomposed", "specified", "verifiable")))

    def test_missing_stage_flagged(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            _story(root, 1, epic=False)
            u = _units(root)["US0001"]
            self.assertFalse(u["conformant"])
            self.assertIn("decomposed", u["missing"])

    def test_draft_story_is_conformant_on_decomposed_alone(self) -> None:
        # CR0342: an ungroomed Draft story (a fresh refine output with placeholder ACs) needs only
        # `decomposed` - specified/verifiable are the Definition-of-Ready bar, required once it is
        # Ready+. So a large refined backlog does not read as non-conformant before it is groomed.
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            _story(root, 1, status="Draft", ac=False, verify=False)
            u = _units(root)["US0001"]
            self.assertTrue(u["conformant"], u["missing"])
            self.assertEqual(u["missing"], [])

    def test_ready_story_still_requires_specified_and_verifiable(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            _story(root, 1, status="Ready", verify=False)
            u = _units(root)["US0001"]
            self.assertFalse(u["conformant"])
            self.assertIn("verifiable", u["missing"])

    def test_done_must_be_verified(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            _story(root, 1, status="Done", verified="no")
            u = _units(root)["US0001"]
            self.assertFalse(u["conformant"])
            self.assertIn("verified", u["missing"])


def _record_verdict(root, unit, verdict="approve", reviewer="independent-critic", author="builder"):
    spec = importlib.util.spec_from_file_location("critic", SCRIPT.parent / "critic.py")
    m = importlib.util.module_from_spec(spec)
    sys.modules["critic"] = m
    spec.loader.exec_module(m)
    # Independence floor (CR0117): the critic stage needs author != reviewer, so the helper
    # records distinct ids by default; self-review/missing-author cases are covered in test_critic.
    # Dated on `REPAIR_VERB_RETIRED`, never today: the census reads a REJECT dated before it as
    # critiqued on the repair-ledger licence (US0914), and these tests judge current work.
    from unittest import mock  # noqa: PLC0415
    with mock.patch.object(m.sdlc_md, "now_date", return_value=m.REPAIR_VERB_RETIRED):
        m.record_verdict(root, unit, verdict, reviewer=reviewer, author=author)


class SpecifiedStageTests(unittest.TestCase):
    def test_prose_bullet_ac_section_is_specified(self) -> None:
        # An AC section of prose bullets (no ACn id) still counts as specified.
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            sd = root / "sdlc-studio" / "stories"
            sd.mkdir(parents=True)
            (sd / "US0001-x.md").write_text(
                "# US0001: s\n\n> **Status:** Ready\n> **Epic:** [EP0001](../epics/EP0001-x.md)\n\n"
                "## Acceptance Criteria\n\n- New byModel strategy in group.ts\n- Unit-tested: counts match\n\n"
                "## Notes\n\nx\n", encoding="utf-8")
            u = _units(root)["US0001"]
            self.assertTrue(u["stages"]["specified"])

    def test_empty_ac_section_not_specified(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            sd = root / "sdlc-studio" / "stories"
            sd.mkdir(parents=True)
            (sd / "US0001-x.md").write_text(
                "# US0001: s\n\n> **Status:** Ready\n> **Epic:** [EP0001](../epics/EP0001-x.md)\n\n"
                "## Acceptance Criteria\n\n## Notes\n\nx\n", encoding="utf-8")
            u = _units(root)["US0001"]
            self.assertFalse(u["stages"]["specified"])

    def test_placeholder_only_ac_not_specified_or_verifiable(self) -> None:
        # CR0056: a fresh scaffold whose AC/Verify slots are still {{...}} is NOT specified
        # and NOT verifiable - it cannot reach Done.
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            sd = root / "sdlc-studio" / "stories"
            sd.mkdir(parents=True)
            (sd / "US0001-x.md").write_text(
                "# US0001: s\n\n> **Status:** Draft\n> **Epic:** [EP0001](../epics/EP0001-x.md)\n\n"
                "## Acceptance Criteria\n\n### AC1: {{define}}\n\n- **Given** {{context}}\n"
                "- **When** {{action}}\n- **Then** {{outcome}}\n- **Verify:** {{check}}\n", encoding="utf-8")
            u = _units(root)["US0001"]
            self.assertFalse(u["stages"]["specified"])
            self.assertFalse(u["stages"]["verifiable"])

    def test_one_real_ac_among_placeholders_is_specified(self) -> None:
        # A real Verify/AC line still counts even if a sibling slot is a placeholder.
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            sd = root / "sdlc-studio" / "stories"
            sd.mkdir(parents=True)
            (sd / "US0001-x.md").write_text(
                "# US0001: s\n\n> **Status:** Ready\n> **Epic:** [EP0001](../epics/EP0001-x.md)\n\n"
                "## Acceptance Criteria\n\n### AC1: login works\n\n- **Given** a real precondition\n"
                "- **Verify:** pytest tests/test_login.py\n", encoding="utf-8")
            u = _units(root)["US0001"]
            self.assertTrue(u["stages"]["specified"])
            self.assertTrue(u["stages"]["verifiable"])


    def test_placeholder_with_trailing_punct_not_specified(self) -> None:
        # CR0056 (critic): `{{x}}.` is not real content - conformance must agree with validate.
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            sd = root / "sdlc-studio" / "stories"; sd.mkdir(parents=True)
            (sd / "US0001-x.md").write_text(
                "# US0001: s\n\n> **Status:** Draft\n> **Epic:** [EP0001](../epics/EP0001-x.md)\n\n"
                "## Acceptance Criteria\n\n### AC1: {{define}}.\n\n- **Verify:** {{check}}.\n", encoding="utf-8")
            u = _units(root)["US0001"]
            self.assertFalse(u["stages"]["specified"])
            self.assertFalse(u["stages"]["verifiable"])


class CritiqueStageTests(unittest.TestCase):
    def test_done_without_verdict_not_conformant(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            _story(root, 1, status="Done", verified="yes")  # no critic verdict
            u = _units(root)["US0001"]
            self.assertFalse(u["conformant"])
            self.assertIn("critiqued", u["missing"])

    def test_done_with_approve_verdict_conformant(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            _story(root, 1, status="Done", verified="yes")
            _record_verdict(root, "US0001", "approve")
            u = _units(root)["US0001"]
            self.assertNotIn("critiqued", u["missing"])
            self.assertTrue(u["stages"]["critiqued"])

    def test_done_with_reject_verdict_not_conformant(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            _story(root, 1, status="Done", verified="yes")
            _record_verdict(root, "US0001", "reject")
            u = _units(root)["US0001"]
            self.assertIn("critiqued", u["missing"])  # unresolved REJECT

    def test_new_self_review_not_conformant(self) -> None:
        # CR0117: a NEW self-review (reviewer == author, no grandfather) never clears.
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            _story(root, 1, status="Done", verified="yes")
            _record_verdict(root, "US0001", "approve", reviewer="dani", author="dani")
            u = _units(root)["US0001"]
            self.assertIn("critiqued", u["missing"])  # self-review blocked

    def test_pre_gate_unit_is_grandfathered(self) -> None:
        # A unit closed before the gate (PRE_GATE marker, prior risk-scaled policy)
        # is grandfathered conformant even though it is not real independence.
        import importlib.util
        spec = importlib.util.spec_from_file_location(
            "critic", Path(__file__).resolve().parent.parent / "critic.py")
        critic = importlib.util.module_from_spec(spec); spec.loader.exec_module(critic)
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            _story(root, 1, status="Done", verified="yes")
            _record_verdict(root, "US0001", "approve",
                            reviewer="self-review (light, docs)", author=critic.PRE_GATE)
            u = _units(root)["US0001"]
            self.assertNotIn("critiqued", u["missing"])  # grandfathered
            self.assertTrue(u["stages"]["critiqued"])


class ReconciledStageTests(unittest.TestCase):
    def test_done_with_index_drift_not_reconciled(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            _story(root, 1, status="Done", verified="yes")
            _record_verdict(root, "US0001", "approve")  # isolate the reconciled stage
            # index says Ready while the file says Done -> status-mismatch
            (root / "sdlc-studio" / "stories" / "_index.md").write_text(
                "# Stories\n\n| ID | Title | Status |\n|---|---|---|\n"
                "| [US0001](US0001-sample.md) | sample | Ready |\n", encoding="utf-8")
            u = _units(root)["US0001"]
            self.assertIn("reconciled", u["missing"])
            self.assertFalse(u["stages"]["reconciled"])

    def test_done_absent_from_index_not_reconciled(self) -> None:
        # A Done story missing from the index (missing-row) is not reconciled.
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            _story(root, 1, status="Done", verified="yes")
            _record_verdict(root, "US0001", "approve")
            (root / "sdlc-studio" / "stories" / "_index.md").write_text(
                "# Stories\n\n| ID | Title | Status |\n|---|---|---|\n", encoding="utf-8")
            u = _units(root)["US0001"]
            self.assertIn("reconciled", u["missing"])


class GuidanceTests(unittest.TestCase):
    def test_guidance_printed_for_missing_stage(self) -> None:
        import io
        from contextlib import redirect_stdout
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            _story(root, 1, epic=False)  # missing decomposed
            buf = io.StringIO()
            with redirect_stdout(buf):
                _load().main(["check", "--root", str(root)])
            out = buf.getvalue()
            self.assertIn("Guidance:", out)
            self.assertIn("decomposed ->", out)


class CliTests(unittest.TestCase):
    def test_exit_and_shape(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            _story(root, 1)
            _story(root, 2, epic=False)
            mod = _load()
            rc = mod.main(["check", "--root", str(root), "--format", "json"])
            self.assertEqual(rc, 1)  # US0002 is non-conformant
            data = mod.detect_conformance(root)
            self.assertIn("units", data)
            # `global_failures` (US0217) counts repo-wide failures attributed once rather
            # than charged to every unit; the gate adds it to `nonconformant` so that
            # reporting a failure differently never enforces less.
            self.assertEqual(set(data["summary"]),
                             {"total", "conformant", "nonconformant", "exempt", "ungroomed",
                              "global_failures", "judged", "advisory", "waived",
                              # A waiver no judged unit carries is still in force. This lane
                              # judges STORIES, so one scoped to a bug or a change request
                              # produced no line at all and sat silent.
                              "waived_unattributed",
                              # Done stories passed on the repair-ledger licence (US0914).
                              "licensed"})


class WaiverInForceIsAlwaysReportedTests(unittest.TestCase):
    """BG0369. US0525 has the lane read recorded waivers and report a waived unit as waived,
    naming the decision. The report is built from this lane's UNITS, which are stories - so a
    waiver scoped to a bug or a change request emitted nothing at all and sat silently in
    force, which is the outcome the story exists to prevent."""

    def _repo(self, scope: str, status: str = "Draft") -> Path:
        d = Path(tempfile.mkdtemp(prefix="waiver_"))
        self.addCleanup(__import__("shutil").rmtree, d, ignore_errors=True)
        ws = d / "sdlc-studio"
        (ws / "stories").mkdir(parents=True)
        (ws / "stories" / "US0001-a-story.md").write_text(
            f"# US0001: a story\n\n> **Status:** {status}\n> **Epic:** EP0001\n",
            encoding="utf-8")
        (ws / "stories" / "_index.md").write_text(
            "# Story Index\n\n| ID | Title | Status |\n| --- | --- | --- |\n"
            f"| [US0001](US0001-a-story.md) | a story | {status} |\n", encoding="utf-8")
        # Six columns: `list_decisions` reads id, decision, rationale, status, supersedes, date.
        (ws / "decisions.md").write_text(
            "# Decisions\n\n| ID | Decision | Rationale | Status | Supersedes | Date |\n"
            "| --- | --- | --- | --- | --- | --- |\n"
            f"| D0001 | waiver: rule:conformance:verified{scope} | grandfathered | accepted "
            "| - | 2026-07-29 |\n", encoding="utf-8")
        return d

    def test_a_waiver_no_judged_unit_carries_is_reported(self) -> None:
        mod = _load()
        result = mod.detect_conformance(self._repo(":BG0042"))
        rows = result["waivers_unattributed"]
        self.assertTrue(rows, "a waiver scoped to a bug produced no report line at all")
        self.assertEqual("D0001", rows[0]["decision"])
        self.assertEqual(1, result["summary"]["waived_unattributed"])

    def test_the_report_names_it(self) -> None:
        import contextlib
        import io
        mod = _load()
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            mod.main(["--root", str(self._repo(":BG0042")), "check"])
        printed = out.getvalue()
        self.assertIn("WAIVED verified", printed)
        self.assertIn("D0001", printed)
        self.assertIn("NOT carried by any unit this lane judges", printed)

    def test_a_waiver_a_judged_unit_does_carry_is_not_double_reported(self) -> None:
        """The discriminating half: a waiver already attributed per unit must not appear twice,
        or the new line becomes noise on every run and gets read past."""
        mod = _load()
        # DONE, not Draft. The lane judges delivered units, so a Draft fixture carried no
        # waiver at all - which is why the assertion below could sit behind a condition that
        # was never true and nobody noticed for a whole sprint.
        result = mod.detect_conformance(self._repo(":US0001", status="Done"))
        carried = [w for u in result["units"] for w in (u["waived"] or [])]
        # The POSITIVE CONTROL first. The only assertion used to sit behind `if carried:`,
        # which is False for this fixture - so the test iterated to nothing and passed however
        # the code behaved. An assertion guarded by a condition the fixture cannot meet is not
        # a guard; it is a comment that runs.
        self.assertTrue(carried,
                        "the fixture carries no per-unit waiver, so the discriminating "
                        "assertion below would never run")
        self.assertEqual([], result["waivers_unattributed"],
                         "a waiver reported per unit was reported unattributed as well")


try:
    import yaml as _yaml  # noqa: F401
    HAS_YAML = True
except ImportError:
    HAS_YAML = False


@unittest.skipUnless(HAS_YAML, "adopt_after reads .config.yaml (needs PyYAML)")
class AdoptCutoffTests(unittest.TestCase):
    """conformance.adopt_after exempts pre-adoption stories (CR0027)."""

    def _config(self, root: Path, body: str) -> None:
        (root / "sdlc-studio").mkdir(parents=True, exist_ok=True)
        (root / "sdlc-studio" / ".config.yaml").write_text(body, encoding="utf-8")

    def test_pre_cutoff_story_is_exempt(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            _story(root, 1, epic=False, ac=False)   # would be non-conformant
            _story(root, 10, epic=False, ac=False)  # non-conformant, judged
            self._config(root, "conformance:\n  adopt_after: US0005\n")
            units = _units(root)
            self.assertTrue(units["US0001"]["exempt"])
            self.assertTrue(units["US0001"]["conformant"])   # exempt -> not failing
            self.assertEqual(units["US0001"]["missing"], [])
            self.assertFalse(units["US0010"]["exempt"])
            self.assertFalse(units["US0010"]["conformant"])  # still judged + failing
            summ = _load().detect_conformance(root)["summary"]
            self.assertEqual(summ["exempt"], 1)
            self.assertEqual(summ["nonconformant"], 1)

    def test_post_cutoff_story_is_still_judged(self) -> None:
        """The other half of the cutoff, asserted on its own selector (US0635).

        AC1's test carried both claims, so the exemption and the judgement shared one verifier
        and a regression in either failed both without saying which. This one asserts only that
        a story AT OR AFTER the cutoff is still judged, still non-conformant, and still counted
        as such - the direction that matters, because a cutoff that exempts everything is the
        failure a pre-cutoff assertion alone cannot see.
        """
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            _story(root, 10, epic=False, ac=False)
            self._config(root, "conformance:\n  adopt_after: US0005\n")
            units = _units(root)
            self.assertFalse(units["US0010"]["exempt"])
            self.assertFalse(units["US0010"]["conformant"])
            self.assertTrue(units["US0010"]["missing"],
                            "a judged non-conformant story named nothing missing")
            self.assertEqual(_load().detect_conformance(root)["summary"]["nonconformant"], 1)

    def test_no_cutoff_judges_all(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            _story(root, 1, epic=False, ac=False)
            self.assertFalse(_units(root)["US0001"]["exempt"])
            self.assertFalse(_units(root)["US0001"]["conformant"])

    def test_cmd_check_exits_zero_when_all_nonconformant_are_exempt(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            _story(root, 1, epic=False, ac=False)   # would fail, but exempt
            self._config(root, "conformance:\n  adopt_after: US0005\n")
            mod = _load()
            args = mod.build_parser().parse_args(["check", "--root", str(root)])
            self.assertEqual(args.func(args), 0)  # nothing judged-and-failing

    def test_bare_int_cutoff_now_exempts(self) -> None:
        # BG0039: a bare integer cutoff was silently dropped (id_number("5") -> None);
        # it must now exempt pre-cutoff stories exactly as the prefixed form does.
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            _story(root, 1, epic=False, ac=False)
            _story(root, 10, epic=False, ac=False)
            self._config(root, "conformance:\n  adopt_after: 5\n")  # bare int
            units = _units(root)
            self.assertTrue(units["US0001"]["exempt"])
            self.assertFalse(units["US0010"]["exempt"])

    def test_boundary_id_itself_is_exempt(self) -> None:
        # BG0039: <= alignment - the cutoff id itself is grandfathered, not judged.
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            _story(root, 5, epic=False, ac=False)
            self._config(root, "conformance:\n  adopt_after: 5\n")
            self.assertTrue(_units(root)["US0005"]["exempt"])

    def test_unparseable_cutoff_raises_not_silent(self) -> None:
        # LL0008: a typo'd cutoff must fail loud, NOT silently judge everything.
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            _story(root, 1, epic=False, ac=False)
            self._config(root, "conformance:\n  adopt_after: oops\n")
            with self.assertRaises(ValueError):
                _load().detect_conformance(root)

    def _v3_stories(self, root: Path) -> None:
        stories = root / "sdlc-studio" / "stories"
        stories.mkdir(parents=True, exist_ok=True)
        for rid in ("US-01KX00AAAA", "US-01KZ00AAAA"):  # a bucket before, a bucket after
            (stories / f"{rid}-s.md").write_text(f"# {rid}: s\n\n> **Status:** Ready\n\n",
                                                 encoding="utf-8")

    def test_v3_cutoff_refused_on_schema_v2_project(self) -> None:
        # A v3 cutoff sits above every sequential id, so on a v2 project it would exempt them
        # all, those not minted yet included. Refuse it with the engagement floor's remedy,
        # in the library call and through the CLI (a non-zero exit, no verdict printed).
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            _story(root, 10, epic=False, ac=False)  # non-conformant: must not be exempted
            self._config(root, "conformance:\n  adopt_after: BG-01KX95QP\n")
            with self.assertRaises(ValueError) as ctx:
                _load().detect_conformance(root)
            self.assertIn("not on schema v3", str(ctx.exception))
            self.assertIn("use a bare integer (103) or a prefixed id", str(ctx.exception))
            proc = subprocess.run([sys.executable, str(SCRIPT), "check", "--root", str(root)],
                                  capture_output=True, text=True, env=gitutil.git_env())
            self.assertNotEqual(proc.returncode, 0)
            self.assertIn("use a bare integer (103) or a prefixed id", proc.stderr)
            self.assertNotIn("exempt", proc.stdout)

    def test_v3_cutoff_refused_on_v2_project_with_explicit_schema_2(self) -> None:
        # `schema_version: 2` written out is the same as the default: still refused.
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            _story(root, 10, epic=False, ac=False)
            self._config(root, "schema_version: 2\nconformance:\n  adopt_after: BG-01KX95QP\n")
            with self.assertRaises(ValueError):
                _load().detect_conformance(root)

    def test_sequential_cutoff_still_accepted_on_schema_v2_project(self) -> None:
        # The refusal is for a v3 id only: a prefixed id and a bare integer still parse.
        for cutoff in ("US0005", "5"):
            with tempfile.TemporaryDirectory() as d:
                root = Path(d)
                _story(root, 1, epic=False, ac=False)
                self._config(root, f"conformance:\n  adopt_after: {cutoff}\n")
                self.assertTrue(_units(root)["US0001"]["exempt"], cutoff)

    def test_v3_cutoff_honoured_on_schema_v3_project(self) -> None:
        # On schema v3 the cutoff reads as it always did: an id in an earlier timestamp bucket
        # is exempt and one in a later bucket is judged.
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            self._v3_stories(root)
            self._config(root, "schema_version: 3\nconformance:\n  adopt_after: BG-01KX95QP\n")
            units = _units(root)
            self.assertTrue(units["US-01KX00AAAA"]["exempt"])
            self.assertFalse(units["US-01KZ00AAAA"]["exempt"])
            self.assertFalse(units["US-01KZ00AAAA"]["conformant"])


def _critic_mod():
    spec = importlib.util.spec_from_file_location("critic", SCRIPT.parent / "critic.py")
    m = importlib.util.module_from_spec(spec)
    sys.modules["critic"] = m
    spec.loader.exec_module(m)
    return m


def _frozen_sprint_review(root: Path, units: str, findings: str) -> None:
    """A sprint-level APPROVE row as the retired `sprint-review` verb wrote it, dated before
    `critic.REPAIR_VERB_RETIRED`, so the frozen ledger still reads it."""
    path = root / "sdlc-studio" / "reviews" / "sprint-review-record.md"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("| Base | Reviewer | Author | Verdict | Date | Units | Findings |\n"
                    "| --- | --- | --- | --- | --- | --- | --- |\n"
                    f"| - | qa-seat | builder | APPROVE | 2026-07-18 | {units} | {findings} |\n",
                    encoding="utf-8")


class SprintReviewCritiquedTests(unittest.TestCase):
    """US0247 / RFC0046 option B: a recorded sprint-level adversarial full-diff review satisfies
    the per-unit `critiqued` gate for the units in its range (a covered unit needs no individual
    APPROVE), while a per-unit REJECT is still repaired per unit. No verb writes the ledger now
    (US0918); a row dated before `critic.REPAIR_VERB_RETIRED` is read frozen."""

    def test_sprint_review_clears_critiqued_for_covered_unit(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            _story(root, 101, status="Done")           # NO per-unit verdict
            _frozen_sprint_review(root, "US0101", "full-diff pass; none blocking")
            u = _units(root)["US0101"]
            self.assertTrue(u["stages"]["critiqued"])

    def test_SprintReview_does_not_override_a_per_unit_reject(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            _story(root, 101, status="Done")
            _record_verdict(root, "US0101", "reject")  # latest per-unit verdict is REJECT
            _frozen_sprint_review(root, "US0101", "range looks fine overall")
            u = _units(root)["US0101"]
            self.assertFalse(u["stages"]["critiqued"])   # REJECT repairs per unit
            self.assertIn("critiqued", u["missing"])


class SprintIndexTests(unittest.TestCase):
    """BG1183: the census answers `critic.sprint_review_for` from one read of the frozen
    sprint-review ledger. US0102 is covered by an APPROVE and then by a later REJECT, so the
    latest covering row decides it; US0103's only row is dated after `REPAIR_VERB_RETIRED`, so
    nothing covers it."""

    LEDGER = ("| Base | Reviewer | Author | Verdict | Date | Units | Findings |\n"
              "| --- | --- | --- | --- | --- | --- | --- |\n"
              "| - | qa-seat | builder | APPROVE | 2026-07-10 | US0101, US0102 | none blocking |\n"
              "| - | qa-seat | builder | REJECT | 2026-07-18 | US0102 | a real defect |\n"
              "| - | qa-seat | builder | APPROVE | 2026-10-01 | US0103 | none blocking |\n")

    def _repo(self, root: Path) -> None:
        for num in (101, 102, 103):
            _story(root, num, status="Done")
        path = root / "sdlc-studio" / "reviews" / "sprint-review-record.md"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(self.LEDGER, encoding="utf-8")

    def test_the_census_reads_the_ledger_once_and_answers_as_critic_does(self) -> None:
        """Fails on a census with no index (the ledger read once per Done unit, three times),
        and on an index that keeps the first covering row: US0102 then reads its APPROVE and
        its `critiqued` stage turns true, where `critic.sprint_review_for` answers the REJECT."""
        conf = _load()
        critic = conf.critic
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            self._repo(root)
            ledger = critic.sprint_review_path(root)
            reads = []
            real = critic._read_rows
            with mock.patch.object(critic, "_read_rows",
                                   lambda path, cols: (reads.append(path), real(path, cols))[1]):
                indexed = conf.detect_conformance(root)["units"]
            self.assertEqual(1, reads.count(ledger))
            with mock.patch.object(conf, "_sprint_review_for", critic.sprint_review_for):
                direct = conf.detect_conformance(root)["units"]
            self.assertEqual(direct, indexed)
            stages = {u["id"]: u["stages"]["critiqued"] for u in indexed}
            self.assertEqual({"US0101": True, "US0102": False, "US0103": False}, stages)

    def test_the_index_is_disarmed_after_the_census_returns_or_raises(self) -> None:
        """Fails on an index left armed after a census, which would answer a later caller from
        a ledger read before that caller's writes."""
        conf = _load()
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            self._repo(root)
            conf.detect_conformance(root)
            self.assertIsNone(conf._SPRINT_INDEX)
            with mock.patch.object(conf.reconcile, "detect_type", side_effect=ValueError("x")):
                with self.assertRaises(ValueError):
                    conf.detect_conformance(root)
            self.assertIsNone(conf._SPRINT_INDEX)

    def test_an_index_armed_for_another_root_is_not_read(self) -> None:
        """Fails on an index answered for any root: a census over one tree would hand its rows
        to a caller asking about another."""
        conf = _load()
        critic = conf.critic
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            self._repo(root)
            conf._SPRINT_INDEX = {"root": str(root / "elsewhere"), "rows": {"US0102": {"x": 1}}}
            try:
                got = conf._sprint_review_for(root, "US0102")
            finally:
                conf._SPRINT_INDEX = None
            self.assertEqual(critic.sprint_review_for(root, "US0102"), got)
            self.assertEqual("REJECT", got["verdict"])


class GlobalAttributionTests(unittest.TestCase):
    """US0217: a repo-GLOBAL failure is one fact about the repo, not a defect in each unit.

    The `documented` stage is a repo-wide floor: one uncatalogued command failed it for
    every Done unit, so a single doc gap rendered as 118 non-conformant units - a true
    count of a misleading thing, which buried every genuine per-unit finding (L-0084).

    The report must attribute it once WITHOUT enforcing less: the gate still blocks, and
    the CLI still exits non-zero. Reporting better must never mean gating weaker."""

    def _conformant_done_repo(self, root, n=3, doc_ok=False):
        """n Done stories that are conformant except for the repo-wide doc floor.

        `doc_coverage` is a shared module object in sys.modules, so stubbing its `check`
        leaks into every later test in the process unless it is restored - patch and
        register the undo together so the two can never drift apart.
        """
        mod = _load()
        original = mod.doc_coverage.check
        self.addCleanup(setattr, mod.doc_coverage, "check", original)
        rows = []
        for i in range(1, n + 1):
            _story(root, i, status="Done", verified="yes")
            _record_verdict(root, f"US{i:04d}", "approve")
            rows.append(f"| [US{i:04d}](US{i:04d}-sample.md) | sample | Done |")
        (root / "sdlc-studio" / "stories" / "_index.md").write_text(
            "# Stories\n\n| ID | Title | Status |\n|---|---|---|\n" + "\n".join(rows) + "\n",
            encoding="utf-8")
        # The stub returns the module's REAL contract, findings included - a stub narrower
        # than the thing it stands in for tests a shape the caller never receives.
        findings = [] if doc_ok else [{"kind": "command-uncatalogued", "name": "widget",
                                       "blocking": True, "detail": "widget is uncatalogued"}]
        mod.doc_coverage.check = lambda _r: {"ok": doc_ok, "findings": findings,
                                             "applicable": True}
        return mod

    def test_global_failure_reported_once(self) -> None:
        """AC1: one entry in `globals`, and no unit charged with it."""
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            mod = self._conformant_done_repo(root, n=3, doc_ok=False)
            result = mod.detect_conformance(root)
            docs = [g for g in result["globals"] if g["stage"] == "documented"]
            self.assertEqual(len(docs), 1)
            self.assertTrue(docs[0]["remedy"])
            for u in result["units"]:
                self.assertNotIn("documented", u["missing"])
            self.assertEqual(result["summary"]["nonconformant"], 0)

    def test_unit_records_global_separately(self) -> None:
        """AC2: nothing is hidden - it moves to `missing_global`."""
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            mod = self._conformant_done_repo(root, n=2, doc_ok=False)
            for u in mod.detect_conformance(root)["units"]:
                self.assertIn("documented", u["missing_global"])
                self.assertFalse(u["stages"]["documented"])

    def test_global_failure_still_blocks(self) -> None:
        """AC3: the gate lane counts it and the CLI exits non-zero."""
        import io
        from contextlib import redirect_stdout
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            mod = self._conformant_done_repo(root, n=3, doc_ok=False)
            result = mod.detect_conformance(root)
            self.assertEqual(result["summary"]["global_failures"], 1)
            # the gate's own arithmetic: per-unit + global, so it still fails
            self.assertGreater(
                result["summary"]["nonconformant"] + result["summary"]["global_failures"], 0)
            with redirect_stdout(io.StringIO()) as buf:
                rc = mod.main(["check", "--root", str(root)])
            self.assertEqual(rc, 1)
            self.assertIn("REPO-WIDE documented", buf.getvalue())

    def test_per_unit_gaps_unaffected(self) -> None:
        """AC4: with no repo-wide failure, per-unit reporting is exactly as before."""
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            mod = self._conformant_done_repo(root, n=1, doc_ok=True)
            _story(root, 9, status="Done", verified="no")   # a genuine per-unit gap
            result = mod.detect_conformance(root)
            self.assertEqual(result["globals"], [])
            self.assertEqual(result["summary"]["global_failures"], 0)
            u9 = next(u for u in result["units"] if u["id"] == "US0009")
            self.assertIn("verified", u9["missing"])
            self.assertEqual(u9["missing_global"], [])


class StampResolutionTests(unittest.TestCase):
    """BG0256: conformance must not count a Done story verified on a dead pointer."""

    def test_a_done_story_stamped_against_a_selector_that_resolves_to_nothing_is_not_verified(self) -> None:
        """The two calls differ in ONE argument. Everything else - the stamps, the index, the
        drift set - is held identical, so the assertion cannot pass on some other stage's
        behaviour. Without that, a fixture with unrelated conformance gaps would report
        `verified: False` either way and the test would prove nothing."""
        conformance = _load()
        dead = conformance._done_stages(".", "US9001", ["yes", "yes"], False, set(), True,
                                        dead_stamps=1)
        live = conformance._done_stages(".", "US9001", ["yes", "yes"], False, set(), True,
                                        dead_stamps=0)
        self.assertFalse(dead[0], "a green resting on a selector that selects nothing counted as verified")
        self.assertTrue(live[0], "a live stamp stopped counting as verified - the sign is flipped")


def _ungroomed_story(root, num) -> None:
    """A refine-minted ungroomed story: its Acceptance Criteria are the placeholder marker
    (`sdlc_md.UNGROOMED_AC_MARKER`) rather than authored criteria."""
    marker = _load().sdlc_md.UNGROOMED_AC_MARKER
    d = root / "sdlc-studio" / "stories"
    d.mkdir(parents=True, exist_ok=True)
    (d / f"US{num:04d}-sample.md").write_text(
        f"# US{num:04d}: sample\n\n> **Status:** Draft\n"
        "> **Epic:** [EP0001: x](../epics/EP0001-x.md)\n\n"
        f"## Acceptance Criteria\n\n{marker}\n", encoding="utf-8")


def _legacy_skeleton_story(root, num) -> None:
    """A story minted BEFORE the ungroomed marker existed: its Acceptance Criteria are the bare
    `{{...}}` template scaffold. Every pre-existing refined story in a real workspace has this
    shape, and it is the one the marker-only count could not see."""
    d = root / "sdlc-studio" / "stories"
    d.mkdir(parents=True, exist_ok=True)
    (d / f"US{num:04d}-sample.md").write_text(
        f"# US{num:04d}: sample\n\n> **Status:** Draft\n"
        "> **Epic:** [EP0001: x](../epics/EP0001-x.md)\n\n"
        "## Acceptance Criteria\n\n### AC1: {{define}}\n\n"
        "- **Given** {{context}}\n- **When** {{action}}\n- **Then** {{outcome}}\n"
        "- **Verify:** {{executable check}}\n", encoding="utf-8")


class UngroomedMarkerTests(unittest.TestCase):
    """US0411: the count of ungroomed stories is machine-visible - conformance counts them by the
    marker, so an operator sees a refined backlog's grooming debt rather than meeting it at plan."""

    def test_ungroomed_stories_are_counted_by_their_marker(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            # Deliberately UNEQUAL groomed (3) and ungroomed (2), so a count that measured the
            # wrong set (the groomed ones) would read 3, not 2.
            _story(root, 1)                 # groomed (real ACs)
            _story(root, 2)                 # groomed
            _story(root, 5)                 # groomed
            _ungroomed_story(root, 3)       # ungroomed marker
            _ungroomed_story(root, 4)       # ungroomed marker
            result = _load().detect_conformance(root)
            self.assertEqual(result["summary"]["ungroomed"], 2)
            flagged = {u["id"] for u in result["units"] if u["ungroomed"]}
            self.assertEqual(flagged, {"US0003", "US0004"})
            # a groomed story is not miscounted, and the marker does not read as a specified AC
            self.assertFalse(_units(root)["US0003"]["stages"]["specified"])

    def test_the_legacy_placeholder_scaffold_is_counted_as_ungroomed_too(self) -> None:
        """BG0276: the count knew only the marker, so it reported ZERO ungroomed while a real
        workspace held 31 legacy-scaffold stories. Both shapes are the same debt."""
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            # Three shapes, deliberately unequal, so a counter that sees only ONE reads a
            # different number: 2 groomed, 3 marker, 1 legacy scaffold -> 4 ungroomed.
            _story(root, 1)
            _story(root, 2)
            _ungroomed_story(root, 3)
            _ungroomed_story(root, 4)
            _ungroomed_story(root, 5)
            _legacy_skeleton_story(root, 6)
            result = _load().detect_conformance(root)
            self.assertEqual(result["summary"]["ungroomed"], 4)
            flagged = {u["id"] for u in result["units"] if u["ungroomed"]}
            self.assertEqual(flagged, {"US0003", "US0004", "US0005", "US0006"})

    def test_a_groomed_story_quoting_a_placeholder_is_not_counted(self) -> None:
        """The precision half: a REAL criterion beside a quoted `{{...}}` is groomed. Without
        this the fix would trade a false zero for a false alarm."""
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            dd = root / "sdlc-studio" / "stories"
            dd.mkdir(parents=True, exist_ok=True)
            (dd / "US0007-sample.md").write_text(
                "# US0007: sample\n\n> **Status:** Draft\n"
                "> **Epic:** [EP0001: x](../epics/EP0001-x.md)\n\n"
                "## Acceptance Criteria\n\n### AC1: the template renders {{placeholder}} verbatim\n\n"
                "- **Given** a template\n- **Then** it renders\n"
                "- **Verify:** pytest tests/test_t.py::T::t\n", encoding="utf-8")
            result = _load().detect_conformance(root)
            self.assertEqual(result["summary"]["ungroomed"], 0)


class DiffScopedConformanceTests(unittest.TestCase):
    """US0354 AC2: `detect_conformance(..., changed=True)` judges only the units this working
    tree touched. The narrowing is a REPORTING scope over the per-unit ledger only - a repo-global
    stage (a missing story index, an uncatalogued command) must still be counted and still fail,
    or the scoped mode becomes a way to hide one.

    Every fixture below is a REAL git repo, because the behaviour under test is "what changed".
    """

    def _repo(self, t) -> Path:
        """Two stories committed, no `stories/_index.md` - so the repo-global `reconciled`
        stage fails for the Done unit while the per-unit ledger has its own separate fault."""
        root = Path(t)
        _story(root, 1, status="Ready")                   # will be touched: judged
        _story(root, 2, status="Done", verify=False)      # untouched: advisory
        gitutil.git(["init", "-q"], cwd=root)
        gitutil.git(["add", "-A"], cwd=root)
        gitutil.git(["commit", "-qm", "baseline"], cwd=root)
        return root

    def _touch(self, root: Path, num: int) -> None:
        p = root / "sdlc-studio" / "stories" / f"US{num:04d}-sample.md"
        p.write_text(p.read_text(encoding="utf-8") + "\n<!-- edited -->\n", encoding="utf-8")

    def test_untouched_unit_is_advisory_but_a_global_stage_still_fails(self) -> None:
        mod = _load()
        with tempfile.TemporaryDirectory() as t:
            root = self._repo(t)
            self._touch(root, 1)
            res = mod.detect_conformance(root, changed=True)
            units = {u["id"]: u for u in res["units"]}

            # The untouched unit is REPORTED - with its real per-unit fault named ...
            self.assertTrue(units["US0002"]["scoped_out"])
            self.assertIn("verifiable", units["US0002"]["missing"])
            # ... and it is NOT charged to the count that decides the exit code.
            self.assertEqual(res["summary"]["nonconformant"], 0)
            self.assertEqual(res["summary"]["advisory"], 1)
            self.assertEqual(res["summary"]["judged"], 1)

            # The repo-global stage is STILL counted and STILL fails the command.
            self.assertEqual(res["summary"]["global_failures"], 1)
            self.assertEqual([g["stage"] for g in res["globals"]], ["reconciled"])
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                rc = mod.main(["check", "--root", str(root), "--changed"])
            self.assertEqual(rc, 1)                      # the global blocks a scoped run
            out = buf.getvalue()
            self.assertIn("US0002", out)                 # what it scoped, named
            self.assertIn("REPO-WIDE reconciled", out)   # what still blocks, named

            # The scoped run and the full run AGREE on the unit both judged.
            full = mod.detect_conformance(root)
            full_units = {u["id"]: u for u in full["units"]}
            self.assertEqual(units["US0001"]["missing"], full_units["US0001"]["missing"])
            self.assertEqual(units["US0001"]["stages"], full_units["US0001"]["stages"])
            self.assertEqual(full["summary"]["global_failures"], 1)
            # ... and the full run charges the untouched fault, so the scope is what moved it.
            self.assertEqual(full["summary"]["nonconformant"], 1)

            # Scoping never turns a REAL failure green: bring the same unit into the diff and
            # the same fault is counted again, from the same code path.
            self._touch(root, 2)
            again = mod.detect_conformance(root, changed=True)
            self.assertEqual(again["summary"]["nonconformant"], 1)
            self.assertFalse({u["id"]: u for u in again["units"]}["US0002"]["scoped_out"])

    def test_a_degraded_probe_falls_back_to_the_whole_workspace(self) -> None:
        """The central risk, refused: with no git there is no diff, and a scope derived from an
        unanswered probe is an EMPTY scope wearing a green tick. Unknown must mean judge
        everything, and the report must say the probe degraded."""
        mod = _load()
        with tempfile.TemporaryDirectory() as t:
            root = Path(t)                              # deliberately NOT a git repo
            _story(root, 1, status="Ready")
            _story(root, 2, status="Done", verify=False)
            res = mod.detect_conformance(root, changed=True)
            self.assertTrue(res["scope"]["degraded"])
            self.assertEqual(res["summary"]["advisory"], 0)
            self.assertEqual(res["summary"]["judged"], 2)
            self.assertEqual(res["summary"]["nonconformant"], 1)
            self.assertFalse(any(u["scoped_out"] for u in res["units"]))

    def test_a_scoped_out_unit_never_claims_a_stage_it_did_not_judge(self) -> None:
        """The expensive per-unit probes (stamp resolution, the critic ledger) are SKIPPED for a
        unit outside the diff - so those stages must read `not judged`, never a pass."""
        mod = _load()
        with tempfile.TemporaryDirectory() as t:
            root = self._repo(t)
            self._touch(root, 1)
            res = mod.detect_conformance(root, changed=True)
            u2 = {u["id"]: u for u in res["units"]}["US0002"]
            for stage in mod.UNJUDGED_WHEN_SCOPED:
                self.assertIsNone(u2["stages"][stage], stage)
                self.assertNotIn(stage, u2["missing"])
            self.assertEqual(sorted(res["scope"]["unjudged_stages"]),
                             sorted(mod.UNJUDGED_WHEN_SCOPED))

            # The other half: a stage that costs NOTHING to judge is still judged, on its real
            # value. Skipping those would report `documented` as missing for every untouched
            # Done unit - claiming a failure in a stage nobody examined - and would drop the
            # repo-global finding that has to survive the narrowing.
            self.assertIs(u2["stages"]["documented"], True)
            self.assertNotIn("documented", u2["missing"])
            self.assertIs(u2["stages"]["reconciled"], False)   # the missing story index
            self.assertIn("reconciled", u2["missing_global"])


class BackfillRemedyTests(unittest.TestCase):
    """CR0368: the backfill remedy is aimed at the stage it clears, never printed under a
    failure it cannot touch."""

    def _report(self, root: Path) -> str:
        mod = _load()
        args = mod.build_parser().parse_args(["check", "--root", str(root)])
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            args.func(args)
        return buf.getvalue()

    def test_backfill_remedy_is_withheld_when_no_unit_misses_verified(self) -> None:
        """CR0368's second half: `run verify_ac and back-annotate` is the remedy for the
        VERIFIED stage. Printed under a missing-critiqued failure it sends the operator at
        the wrong gate, which is what cost a source dive."""
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            _story(root, 101, status="Done", verified="yes")
            mod = _load()
            res = mod.detect_conformance(root)
            u = {x["id"]: x for x in res["units"]}["US0101"]
            self.assertNotIn("verified", u["missing"])
            self.assertIn("critiqued", u["missing"])
            self.assertNotIn(mod.REMEDY_BACKFILL, self._report(root))
            self.assertNotIn(mod.REMEDY_BACKFILL, mod.remedy_detail(res))

    def test_backfill_remedy_still_offered_when_a_unit_does_miss_verified(self) -> None:
        """The other side of the same gate: withholding it always would delete a correct
        remedy rather than aim it."""
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            _story(root, 101, status="Done", verified="no")
            mod = _load()
            res = mod.detect_conformance(root)
            self.assertIn("verified", {x["id"]: x for x in res["units"]}["US0101"]["missing"])
            self.assertIn(mod.REMEDY_BACKFILL, self._report(root))
            self.assertIn(mod.REMEDY_BACKFILL, mod.remedy_detail(res))


class DocCoverageGapNamedTests(unittest.TestCase):
    """CR0338 residual: the repo-wide doc-coverage finding told the operator to run
    `doc_coverage.py` to learn what was undocumented - information this run already had in
    hand. The finding names the items."""

    def _skill(self, root: Path, commands: tuple[str, ...]) -> None:
        sd = root / ".claude" / "skills" / "sdlc-studio"
        (sd / "help").mkdir(parents=True, exist_ok=True)
        (sd / "scripts").mkdir(parents=True, exist_ok=True)
        rows = "\n".join(f"| `{c}` | a type |" for c in commands)
        (sd / "SKILL.md").write_text(
            f"# S\n\n## Type Reference\n\n| Type | What |\n| --- | --- |\n{rows}\n\n"
            "## Full Reference\n", encoding="utf-8")
        (sd / "help" / "help.md").write_text("# help\n", encoding="utf-8")
        # A per-command help page each, so the fixture's ONLY gap is the catalogue one this
        # test is about: the lane also resolves every Type Reference command to `help/<cmd>.md`.
        for c in commands:
            (sd / "help" / f"{c}.md").write_text(f"# {c}\n", encoding="utf-8")
        (sd / "reference-scripts.md").write_text("# scripts\n", encoding="utf-8")

    def test_the_undocumented_items_are_named_not_merely_counted(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            self._skill(root, ("widget", "sprocket"))
            _story(root, 1, status="Done")   # `documented` is a Done-only stage
            g = next(x for x in _load().detect_conformance(root)["globals"]
                     if x["stage"] == "documented")
            for name in ("widget", "sprocket"):
                self.assertIn(name, g["reason"])
            self.assertIn("2 undocumented", g["reason"])
            # The remedy must not send the operator off to rediscover what is already named.
            self.assertNotIn("to name the gap", g["remedy"])


class DocDriftResidualTests(unittest.TestCase):
    """US0369 AC2: every residual CR0365's evidence sweep recorded carries a written
    disposition. Silence is what let twelve requests derive Complete over unmet criteria,
    so the check reads the SOURCE table rather than a hand-kept list - a residual added to
    CR0365 later and left undispositioned fails here."""

    REPO = Path(__file__).resolve().parents[5]
    CR = REPO / "sdlc-studio" / "change-requests"
    STORY = REPO / "sdlc-studio" / "stories"
    VOCAB = ("corrected", "refiled", "declined")

    def _rows(self, text: str, heading: str) -> list[list[str]]:
        rows, inside = [], False
        for line in text.splitlines():
            if line.startswith("#"):
                inside = line.strip().lstrip("# ").strip().lower() == heading.lower()
                continue
            if not (inside and line.startswith("|")):
                continue
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if not cells or set("".join(cells)) <= set("- :"):
                continue          # the separator row
            rows.append(cells)
        return rows[1:]           # drop the header

    def _one(self, base: Path, prefix: str) -> Path:
        hits = sorted(base.glob(f"{prefix}*.md"))
        self.assertEqual(len(hits), 1, f"expected exactly one {prefix} file, got {hits}")
        return hits[0]

    def test_every_residual_is_corrected_or_declined_with_a_reason(self) -> None:
        # This suite ships to consuming projects, which have no CR0365 of their own. Absent
        # the source table there is nothing to check, and skipping says so rather than
        # passing quietly; in THIS repo both files exist, so the check runs for real.
        if not sorted(self.CR.glob("CR0365*.md")):
            self.skipTest("no CR0365 in this workspace - the residual sweep is repo-specific")
        source = self._rows(self._one(self.CR, "CR0365").read_text(encoding="utf-8"),
                            "The residuals")
        expected = {r[0] for r in source}
        self.assertGreater(len(expected), 1, "CR0365's residual table did not parse")

        text = self._one(self.STORY, "US0369").read_text(encoding="utf-8")
        recorded = self._rows(text, "Residual disposition")
        seen = {r[0] for r in recorded}
        self.assertEqual(seen, expected,
                         "a residual in CR0365 has no disposition row (or vice versa)")
        for from_, disposition, reason in ((r[0], r[1], r[2]) for r in recorded):
            self.assertIn(disposition.lower(), self.VOCAB,
                          f"{from_}: '{disposition}' is not one of {self.VOCAB}")
            # A disposition with no reason is silence wearing a label.
            self.assertGreaterEqual(len(reason), 30, f"{from_}: reason too thin to be one")


def _decisions_mod():
    spec = importlib.util.spec_from_file_location("decisions", SCRIPT.parent / "decisions.py")
    m = importlib.util.module_from_spec(spec)
    sys.modules["decisions"] = m
    spec.loader.exec_module(m)
    return m


def _waive(root, subject, rationale="recorded, reasoned, inherited debt") -> str:
    return _decisions_mod().record_waiver(root, subject, rationale)["id"]


def _index(root, statuses: dict) -> None:
    """A story index matching the fixture, so the repo-global `reconciled` stage is clean and
    the waiver under test is the only thing moving the verdict."""
    rows = "".join(f"| [US{n:04d}](US{n:04d}-sample.md) | sample | {s} |\n"
                   for n, s in sorted(statuses.items()))
    (root / "sdlc-studio" / "stories" / "_index.md").write_text(
        "# Stories\n\n| ID | Title | Status |\n|---|---|---|\n" + rows, encoding="utf-8")


class WaiverTests(unittest.TestCase):
    """US0525 / CR0460: the lane reads the recorded waivers. D0074 waived the pre-two-role
    critic debt through the sanctioned `decisions waive` path and the lane never read it, so
    the waived units were reported non-conformant on every clean-tree run - which is the state
    a close runs in, so the escape hatch the gate's own remedy text recommends was invisible
    precisely when it was needed."""

    def test_a_waived_unit_reports_as_waived_naming_the_decision(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            _story(root, 1, status="Done")          # Done, no critic verdict -> missing critiqued
            _index(root, {1: "Done"})
            did = _waive(root, "rule:conformance:critiqued:US0001")
            mod = _load()
            res = mod.detect_conformance(root)
            u = {x["id"]: x for x in res["units"]}["US0001"]
            self.assertEqual([w["stage"] for w in u["waived"]], ["critiqued"])
            self.assertEqual(u["waived"][0]["decision"], did)   # the decision is NAMED
            self.assertNotIn("critiqued", u["missing"])
            self.assertTrue(u["conformant"], u["missing"])
            self.assertEqual(res["summary"]["nonconformant"], 0)
            self.assertEqual(res["summary"]["waived"], 1)
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                rc = mod.main(["check", "--root", str(root)])
            out = buf.getvalue()
            self.assertEqual(rc, 0, out)            # a waived unit does not block the lane
            self.assertIn(did, out)                 # ... and the report says which decision
            self.assertIn("waived", out.lower())

    def test_an_unwaived_unit_is_still_reported(self) -> None:
        """A waiver NARROWS the finding rather than silencing the lane: it clears the stage it
        names, for the units it covers, and nothing else."""
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            _story(root, 1, status="Done", verify=False)   # missing verifiable AND critiqued
            _story(root, 2, status="Done")                 # missing critiqued, covered
            _story(root, 3, status="Done")                 # missing critiqued, OUTSIDE the scope
            _index(root, {1: "Done", 2: "Done", 3: "Done"})
            _waive(root, "rule:conformance:critiqued:US0001-US0002")   # an id range, as recorded
            res = _load().detect_conformance(root)
            units = {x["id"]: x for x in res["units"]}
            # covered on the stage named, still reported on the stage it was not
            self.assertEqual([w["stage"] for w in units["US0001"]["waived"]], ["critiqued"])
            self.assertIn("verifiable", units["US0001"]["missing"])
            self.assertFalse(units["US0001"]["conformant"])
            self.assertTrue(units["US0002"]["conformant"])
            # outside the waiver's scope: judged exactly as before
            self.assertEqual(units["US0003"]["waived"], [])
            self.assertIn("critiqued", units["US0003"]["missing"])
            self.assertEqual(res["summary"]["nonconformant"], 2)

    def test_a_ulid_scoped_waiver_covers_its_unit(self) -> None:
        """A v3 ULID id carries the same dash a range does. Read as a range it resolves to
        nothing and the waiver covers nobody - silently, and on the newest ids, which is the
        shape BG0318 already cost this gate once."""
        mod = _load()
        ulid = "US-01JQK3F8"
        waivers = [{"stage": "critiqued", "scope": ulid.lower(), "decision": "D0009"}]
        self.assertEqual(mod.waived_stages(waivers, ulid, ["critiqued"]),
                         [{"stage": "critiqued", "decision": "D0009"}])
        # ... and it covers that unit ONLY
        self.assertEqual(mod.waived_stages(waivers, "US-01JQK3F9", ["critiqued"]), [])
        self.assertEqual(mod.waived_stages(waivers, "US0288", ["critiqued"]), [])

    def test_a_scope_that_resolves_to_nothing_covers_nothing(self) -> None:
        """A scope tail naming neither a unit nor a range must narrow to nobody, never widen to
        everybody: a misspelled waiver is a waiver of nothing, not a waiver of the whole rule."""
        mod = _load()
        waivers = [{"stage": "critiqued", "scope": "pre-two-role", "decision": "D0074"}]
        for rid in ("US0288", "US0103", "US-01JQK3F8"):
            self.assertEqual(mod.waived_stages(waivers, rid, ["critiqued"]), [], rid)
        # the bare rule, with no tail at all, is the deliberate way to waive it everywhere
        every = [{"stage": "critiqued", "scope": "", "decision": "D0074"}]
        self.assertEqual([w["decision"] for w in mod.waived_stages(every, "US0288", ["critiqued"])],
                         ["D0074"])

    def test_the_waiver_holds_on_a_clean_tree(self) -> None:
        """The defect's actual shape: it only appeared to pass when there was a diff to scope
        to. A close runs on a CLEAN tree, where the lane judges the whole workspace - so the
        waiver must hold identically in both."""
        mod = _load()
        with tempfile.TemporaryDirectory() as t:
            root = Path(t)
            _story(root, 1, status="Done")
            _index(root, {1: "Done"})
            did = _waive(root, "rule:conformance:critiqued:US0001")
            gitutil.git(["init", "-q"], cwd=root)
            gitutil.git(["add", "-A"], cwd=root)
            gitutil.git(["commit", "-qm", "baseline"], cwd=root)

            clean = mod.detect_conformance(root, changed=True)   # nothing changed: a close
            self.assertTrue(clean["scope"]["degraded"])          # no diff -> judged everything
            self.assertEqual(clean["summary"]["judged"], 1)      # ... so it WAS judged
            u = {x["id"]: x for x in clean["units"]}["US0001"]
            self.assertEqual([w["decision"] for w in u["waived"]], [did])
            self.assertEqual(clean["summary"]["nonconformant"], 0)
            self.assertEqual(clean["summary"]["global_failures"], 0)

            p = root / "sdlc-studio" / "stories" / "US0001-sample.md"
            p.write_text(p.read_text(encoding="utf-8") + "\n<!-- edited -->\n", encoding="utf-8")
            dirty = mod.detect_conformance(root, changed=True)
            self.assertFalse(dirty["scope"]["degraded"])
            d_unit = {x["id"]: x for x in dirty["units"]}["US0001"]
            self.assertEqual(u["waived"], d_unit["waived"])      # identical in both
            self.assertEqual(dirty["summary"]["nonconformant"], 0)


class TierCoverageTests(unittest.TestCase):
    """US0641: the third step, and the only one that makes the other two worth anything.

    Deriving a tier and recording it buys nothing until something REFUSES on it. `critic brief
    --tier` was never recorded, never read and never checked, so a reviewer could take the
    bounded pass on the riskiest unit in a batch and no gate downstream could tell.
    """

    def _unit(self, root: Path, uid: str, *, heavy: bool) -> None:
        d = root / "sdlc-studio" / "stories"
        d.mkdir(parents=True, exist_ok=True)
        if heavy:
            for i in range(5):
                fp = root / f"src/mod{i}.py"
                fp.parent.mkdir(parents=True, exist_ok=True)
                fp.write_text("def f():\n" + "    if True:\n        pass\n" * 40,
                              encoding="utf-8")
            affects = ", ".join(f"src/mod{i}.py" for i in range(5))
            points = 13
        else:
            fp = root / "docs" / "note.md"
            fp.parent.mkdir(parents=True, exist_ok=True)
            fp.write_text("a note\n", encoding="utf-8")
            affects, points = "docs/note.md", 1
        (d / f"{uid}-x.md").write_text(
            f"# {uid}: sample\n\n> **Status:** Done\n> **Affects:** {affects}\n"
            f"> **Points:** {points}\n\n## Acceptance Criteria\n\n### AC1: works\n"
            f"- **Given** a thing\n- **Verify:** shell echo ok\n"
            f"- **Verified:** yes (2026-01-01)\n", encoding="utf-8")

    def test_a_light_verdict_does_not_cover_a_full_tier_unit(self) -> None:
        """Mutant: ignore the tier in coverage - the light verdict reads as coverage, and the
        whole of the deriving and recording buys exactly nothing."""
        with tempfile.TemporaryDirectory() as d:
            root, mod = Path(d), _load()
            self._unit(root, "US0002", heavy=True)
            self.assertEqual(mod.critic.tier_for(root, "US0002"), "full",
                             "the fixture does not band high - it proves nothing")
            mod.critic.record_verdict(root, "US0002", "approve", reviewer="qa", author="dev",
                                      tier="light")
            v = mod.critic.verdict_for(root, "US0002")
            self.assertFalse(mod.tier_covers(root, "US0002", v))
            self.assertFalse(mod.verdict_half_ok(root, "US0002", sprint_covers=False))
            # ...and the operator is told WHICH thing is missing, not sent to look for an
            # approval that is sitting in the log
            unmet = mod.critiqued_unmet(root, "US0002")
            self.assertIn(mod.HALF_TIER, unmet)
            self.assertNotIn(mod.HALF_VERDICT, unmet)

    def test_an_explicitly_chosen_light_tier_still_does_not_cover(self) -> None:
        """An operator's `--tier light` records a CHOICE, and the choice is visible - but it does
        not stand the gate down. A gate an operator can disarm with an undeclared flag is not a
        gate; standing it down is what a recorded decision is for.

        Mutant: compare the cell without splitting the `(explicit)` suffix off - `light
        (explicit)` stops matching `light`, and an explicit choice silently clears the gate that
        the identical derived choice does not. Found by mutation; no test reached this cell
        shape before.
        """
        with tempfile.TemporaryDirectory() as d:
            root, mod = Path(d), _load()
            self._unit(root, "US0002", heavy=True)
            mod.critic.record_verdict(root, "US0002", "approve", reviewer="qa", author="dev",
                                      tier="light", tier_explicit=True)
            self.assertIn("explicit", mod.critic.verdict_for(root, "US0002")["tier"])
            self.assertFalse(mod.verdict_half_ok(root, "US0002", sprint_covers=False))

    def test_a_full_verdict_covers_a_full_tier_unit(self) -> None:
        """The positive control. Without it a predicate that refuses every tiered verdict
        passes the criterion above for the wrong reason."""
        with tempfile.TemporaryDirectory() as d:
            root, mod = Path(d), _load()
            self._unit(root, "US0002", heavy=True)
            mod.critic.record_verdict(root, "US0002", "approve", reviewer="qa", author="dev",
                                      tier="full")
            self.assertTrue(mod.verdict_half_ok(root, "US0002", sprint_covers=False))

    def test_a_light_verdict_covers_a_low_band_unit(self) -> None:
        """The point of the whole slice: a small unit stops paying a large unit's review.
        Mutant: demand `full` everywhere - the tiering is a no-op wearing a config key."""
        with tempfile.TemporaryDirectory() as d:
            root, mod = Path(d), _load()
            self._unit(root, "US0003", heavy=False)
            self.assertEqual(mod.critic.tier_for(root, "US0003"), "light")
            mod.critic.record_verdict(root, "US0003", "approve", reviewer="qa", author="dev",
                                      tier="light")
            self.assertTrue(mod.verdict_half_ok(root, "US0003", sprint_covers=False))

    def test_a_verdict_recorded_without_a_tier_still_covers(self) -> None:
        """Mutant: treat absent as light - the rule applies backwards, every historical verdict
        on a medium-or-worse unit stops covering, and the gate re-opens the closed corpus for a
        fact nobody could have recorded.

        BOTH spellings of absent, because they are written by different eras and only testing
        one leaves the other reachable: the current writer puts this file's `-` ABSENT marker in
        the cell, and a row from before the column existed carries no cell at all. The first
        version of this test covered only the `-` case, and the mutation pass found it.
        """
        with tempfile.TemporaryDirectory() as d:
            root, mod = Path(d), _load()
            self._unit(root, "US0002", heavy=True)
            mod.critic.record_verdict(root, "US0002", "approve", reviewer="qa", author="dev")
            self.assertEqual(mod.critic.verdict_for(root, "US0002")["tier"], "-")
            self.assertTrue(mod.verdict_half_ok(root, "US0002", sprint_covers=False))
        with tempfile.TemporaryDirectory() as d:
            root, mod = Path(d), _load()
            self._unit(root, "US0002", heavy=True)
            path = mod.critic.verdicts_path(root, "delivery")
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(
                "# Critic Verdicts\n\n"
                "| Unit | Verdict | Reviewer | Author | Date | Brief | Issues |\n"
                "| --- | --- | --- | --- | --- | --- | --- |\n"
                "| US0002 | APPROVE | qa | dev | 2026-07-01 | abc123abc123 | - |\n",
                encoding="utf-8")
            self.assertEqual(mod.critic.verdict_for(root, "US0002")["tier"], "")
            self.assertTrue(mod.verdict_half_ok(root, "US0002", sprint_covers=False),
                            "a verdict from before the column existed stopped covering")

    # BG1167 (absorbing BG1052): a light APPROVE whose band later derives full. Three small
    # declared modules and four criteria band low (light); one of them grown to cognitive 40,
    # or a fourth such module added to the Affects, bands medium (full).
    _SMALL = "def f():\n    return 1\n"
    _HEAVY = "def f():\n" + "    if True:\n        pass\n" * 40

    def _write_drift_unit(self, root: Path, affects: list[str]) -> None:
        criteria = "".join(f"### AC{i}: works\n- **Given** a thing\n- **Verify:** shell echo ok\n"
                           f"- **Verified:** yes (2026-01-01)\n" for i in range(1, 5))
        (root / "sdlc-studio" / "stories" / "US0004-sample.md").write_text(
            f"# US0004: sample\n\n> **Status:** Done\n> **Epic:** [EP0001: x](../epics/EP0001-x.md)"
            f"\n> **Affects:** {', '.join(affects)}\n\n## Acceptance Criteria\n\n{criteria}",
            encoding="utf-8")

    def _commit(self, root: Path, message: str) -> None:
        gitutil.git(["add", "-A"], cwd=root)
        gitutil.git(["commit", "-qm", message], cwd=root)

    def _approved_light(self, root: Path, affects: list[str], tier_explicit: bool = False,
                        commit: bool = True, delivered: bool = True):
        """US0004, Done and otherwise conformant, declaring `affects`, approved light and, unless
        `commit` is false, committed; `delivered` false leaves no commit before the approval.
        Returns the loaded conformance module."""
        for name in ("a", "b", "c", "d"):
            fp = root / "src" / f"{name}.py"
            fp.parent.mkdir(parents=True, exist_ok=True)
            fp.write_text(self._SMALL, encoding="utf-8")
        (root / "sdlc-studio" / "stories").mkdir(parents=True, exist_ok=True)
        self._write_drift_unit(root, affects)
        _index(root, {4: "Done"})
        gitutil.git(["init", "-q"], cwd=root)
        if delivered:
            self._commit(root, "US0004 delivered")
        mod = _load()
        self.assertEqual(mod.critic.tier_for(root, "US0004"), "light",
                         "the fixture does not start light - it proves nothing")
        mod.critic.record_verdict(root, "US0004", "approve", reviewer="qa", author="dev",
                                  brief="0123456789ab", tier="light",
                                  tier_explicit=tier_explicit)
        if commit:
            self._commit(root, "US0004 approved light")
        return mod

    def _census_unit(self, mod, root: Path) -> dict:
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            mod.main(["check", "--root", str(root), "--format", "json"])
        return {u["id"]: u for u in json.loads(out.getvalue())["units"]}["US0004"]

    def test_a_later_units_edit_to_a_shared_file_does_not_fail_a_light_approve(self) -> None:
        """AC1. Mutant: re-derive the band from today's tree alone (the pre-BG1167
        `tier_covers`) - another unit's growth of src/a.py fails a review that was right."""
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            affects = ["src/a.py", "src/b.py", "src/c.py"]
            mod = self._approved_light(root, affects)
            (root / "src" / "a.py").write_text(self._HEAVY, encoding="utf-8")
            self._commit(root, "US0005 grows src/a.py")
            self.assertEqual(mod.critic.tier_for(root, "US0004"), "full",
                             "the later edit does not raise the band - it proves nothing")
            unit = self._census_unit(mod, root)
            self.assertTrue(unit["conformant"], unit["missing"])
            self.assertEqual(unit["critiqued_missing"], [])

    def test_done_stages_names_the_depth_half_for_a_shallow_independent_approve(self) -> None:
        """AC2. Mutant: `_done_stages` names HALF_VERDICT for every unmet `critiqued` - the
        census sends the reviewer to find an independent APPROVE already on file."""
        with tempfile.TemporaryDirectory() as d:
            root, mod = Path(d), _load()
            self._unit(root, "US0002", heavy=True)
            mod.critic.record_verdict(root, "US0002", "approve", reviewer="qa", author="dev",
                                      tier="light")
            *_, unmet = mod._done_stages(root, "US0002", ["yes"], False, set(), True)
            self.assertEqual(unmet, [mod.HALF_TIER])
            # the census's own output, not only the helper it calls
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                mod.main(["check", "--root", str(root), "--format", "json"])
                unit = {u["id"]: u for u in json.loads(out.getvalue())["units"]}["US0002"]
            self.assertIn("critiqued", unit["missing"])
            self.assertEqual(unit["critiqued_missing"], [mod.HALF_TIER])
            # the control: no APPROVE at all still owes the verdict itself
            mod.critic.record_verdict(root, "US0002", "reject", reviewer="qa", author="dev",
                                      issues="[new] it does not work (a.py:1)", tier="full")
            *_, unmet = mod._done_stages(root, "US0002", ["yes"], False, set(), True)
            self.assertEqual(unmet, [mod.HALF_VERDICT])

    def _widen(self, root: Path, commit: bool = True) -> None:
        """US0004's own Affects gain a heavy fourth module, which bands it full."""
        (root / "src" / "d.py").write_text(self._HEAVY, encoding="utf-8")
        self._write_drift_unit(root, ["src/a.py", "src/b.py", "src/c.py", "src/d.py"])
        if commit:
            self._commit(root, "US0004 repair widens its Affects")

    def _shallow_clone(self, root: Path, dest: Path, depth: int) -> Path:
        gitutil.git(["clone", "-q", "--depth", str(depth), f"file://{root}", str(dest)],
                    cwd=dest.parent)
        shallow = gitutil.git(["rev-parse", "--is-shallow-repository"], cwd=dest)
        self.assertEqual(shallow.stdout.strip(), b"true", "the clone is not shallow")
        return dest

    def test_a_units_own_affects_widening_still_owes_the_deeper_review(self) -> None:
        """AC3, in the full history and in a `--depth 1` clone of it. Mutants: judge only that
        a commit recorded the verdict, never the Affects there (a widened unit keeps its light
        review); read the Affects at HEAD rather than before the recording commit (today's
        Affects always equal themselves); read them at the recording commit and trust a shallow
        clone (its boundary commit appears to add the ledger, so it reads today's Affects)."""
        with tempfile.TemporaryDirectory() as d, tempfile.TemporaryDirectory() as c:
            root = Path(d)
            mod = self._approved_light(root, ["src/a.py", "src/b.py", "src/c.py"])
            self._widen(root)
            self.assertEqual(mod.critic.tier_for(root, "US0004"), "full",
                             "the widening does not raise the band - it proves nothing")
            clone = self._shallow_clone(root, Path(c) / "clone", 1)
            for where in (root, clone):
                unit = self._census_unit(mod, where)
                self.assertFalse(unit["conformant"], where.name)
                self.assertEqual(unit["missing"], ["critiqued"])
                self.assertEqual(unit["critiqued_missing"], [mod.HALF_TIER])

    def test_a_widening_committed_with_the_light_approve_row_owes_the_deeper_review(self) -> None:
        """The row and the unit's own widening land in one commit, so the Affects are read at
        that commit's parent. Mutant: read them at the recording commit itself - the widened
        Affects equal themselves and the light APPROVE counts."""
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            mod = self._approved_light(root, ["src/a.py", "src/b.py", "src/c.py"],
                                       commit=False)
            self._widen(root, commit=False)
            self._commit(root, "US0004 approved light; its repair widens its Affects")
            self.assertEqual(mod.critic.tier_for(root, "US0004"), "full")
            self.assertEqual(self._census_unit(mod, root)["critiqued_missing"], [mod.HALF_TIER])

    def test_the_oldest_commit_on_a_brief_fingerprint_is_the_recording_commit(self) -> None:
        """A second light APPROVE on the same brief, committed after the unit's own widening,
        moves the fingerprint's count again. The brief both rows reviewed was cut before the
        first, so the oldest commit decides. Mutant: take the newest (`commits[-1]`) - its parent
        carries the widened Affects and the light APPROVE counts."""
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            mod = self._approved_light(root, ["src/a.py", "src/b.py", "src/c.py"])
            self._widen(root)
            mod.critic.record_verdict(root, "US0004", "approve", reviewer="eng", author="dev",
                                      brief="0123456789ab", tier="light")
            self._commit(root, "US0004 eng approves light on the same brief")
            self.assertEqual(self._census_unit(mod, root)["critiqued_missing"], [mod.HALF_TIER])

    def test_a_shallow_clone_that_skips_its_boundary_commit_still_fails_towards_full(self) -> None:
        """With `log.showRoot` false, git's pickaxe skips a shallow clone's grafted boundary, so
        it names only the later same-brief row, whose parent is in the clone and carries the
        widened Affects. Only the shallow-clone check stops that counting. Mutant: drop it."""
        with tempfile.TemporaryDirectory() as d, tempfile.TemporaryDirectory() as c:
            root = Path(d)
            mod = self._approved_light(root, ["src/a.py", "src/b.py", "src/c.py"])
            self._widen(root)
            mod.critic.record_verdict(root, "US0004", "approve", reviewer="eng", author="dev",
                                      brief="0123456789ab", tier="light")
            self._commit(root, "US0004 eng approves light on the same brief")
            clone = self._shallow_clone(root, Path(c) / "clone", 2)
            gitutil.git(["config", "log.showRoot", "false"], cwd=clone)
            self.assertEqual(self._census_unit(mod, clone)["critiqued_missing"], [mod.HALF_TIER])

    def test_a_units_own_affects_narrowing_keeps_its_light_approve(self) -> None:
        """A dropped file is not a widening: the light review saw every file still declared.
        Mutant: demand the two Affects be equal rather than today's within the recorded."""
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            mod = self._approved_light(root, ["src/a.py", "src/b.py", "src/c.py", "src/d.py"])
            self._write_drift_unit(root, ["src/a.py", "src/b.py", "src/c.py"])
            (root / "src" / "a.py").write_text(self._HEAVY, encoding="utf-8")
            self._commit(root, "US0004 drops src/d.py; US0005 grows src/a.py")
            self.assertEqual(mod.critic.tier_for(root, "US0004"), "full")
            self.assertTrue(self._census_unit(mod, root)["conformant"])

    def test_an_explicit_light_tier_is_not_excused_by_an_unchanged_scope(self) -> None:
        """An operator's `--tier light` was never derived from the band, so an unchanged scope
        says nothing about the band it was taken at. Mutant: drop the explicit check - the
        operator's choice clears the gate whenever the Affects stand still."""
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            mod = self._approved_light(root, ["src/a.py", "src/b.py", "src/c.py"],
                                       tier_explicit=True)
            (root / "src" / "a.py").write_text(self._HEAVY, encoding="utf-8")
            self._commit(root, "US0005 grows src/a.py")
            self.assertEqual(self._census_unit(mod, root)["critiqued_missing"], [mod.HALF_TIER])

    def test_a_light_approve_git_cannot_place_owes_the_deeper_review(self) -> None:
        """Fails towards full when git cannot name the recording commit: a row with no brief
        fingerprint, a row recorded but not yet committed, and a clone whose shallowness git
        does not answer. Mutants: read no commit as no change of scope; ask only whether the
        clone answers `true` (no answer then reads as a full history)."""
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            mod = self._approved_light(root, ["src/a.py", "src/b.py", "src/c.py"])
            (root / "src" / "a.py").write_text(self._HEAVY, encoding="utf-8")
            self._commit(root, "US0005 grows src/a.py")
            v = mod.critic.verdict_for(root, "US0004")
            self.assertTrue(mod.tier_covers(root, "US0004", v), "the control does not cover")
            real_git = mod.critic._git

            def unanswered(where, *args):
                if args[:2] == ("rev-parse", "--is-shallow-repository"):
                    return subprocess.CompletedProcess(args, 128, b"", b"fatal: no answer")
                return real_git(where, *args)
            with mock.patch.object(mod.critic, "_git", unanswered):
                self.assertFalse(mod.tier_covers(root, "US0004", v), "no shallowness answer")
            for brief in ("", "fedcba987654"):   # no fingerprint; one no commit carries
                mod.critic.record_verdict(root, "US0004", "approve", reviewer="qa",
                                          author="dev", brief=brief, tier="light")
                v = mod.critic.verdict_for(root, "US0004")
                self.assertFalse(mod.tier_covers(root, "US0004", v), brief or "no brief")

    def test_a_row_in_the_first_commit_has_no_parent_to_read(self) -> None:
        """The repository's first commit carries the light APPROVE row, so no parent says what
        the unit declared before it, and that fails towards full even when another unit's edit
        alone raised the band. Mutant: read the recording commit itself when it has no parent."""
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            mod = self._approved_light(root, ["src/a.py", "src/b.py", "src/c.py"],
                                       delivered=False)
            (root / "src" / "a.py").write_text(self._HEAVY, encoding="utf-8")
            self._commit(root, "US0005 grows src/a.py")
            self.assertEqual(self._census_unit(mod, root)["critiqued_missing"], [mod.HALF_TIER])


class VerifierGroomingTests(unittest.TestCase):
    """BG0636: `unit_is_ungroomed` never asked whether a criterion could be EXECUTED.

    It tested three shapes - no criteria at all, the story placeholder, and every criterion
    tool-derived - and executability was not among them. So a unit whose criteria carried no
    `- **Verify:**` line at all passed grooming, `sprint plan` reported it plannable, and
    `_done_verify_gate` was inert precisely BECAUSE zero non-manual verifiers were declared:
    the unit reached a terminal status on a hand-stamped `Verification depth` with nothing run.

    The vacuous case is the one that matters most and is easiest to miss. A rule phrased "every
    criterion carries a verifier" is TRUE over an empty list, and the shipped `corpus-scan`
    counts 61 bug files whose criteria section parses to no blocks at all - the largest
    sub-population, and the one a per-criterion rule waves through.
    """

    _CRIT = "- [ ] **AC1** given x, when y, then z\n"
    _VERIFY = "  - **Verify:** pytest tests/test_x.py::T::test_y\n"

    @staticmethod
    def _bug(body):
        return ("# BG0900: a finding\n\n> **Status:** Open\n> **Severity:** Medium\n"
                "> **Points:** 2\n> **Affects:** a.py\n\n## Summary\n\n"
                "the close counted advisory lanes as outstanding blockers\n\n"
                "## Acceptance Criteria\n\n" + body + "\n## Revision History\n")

    def _ask(self, body):
        conformance = _load()
        return conformance.unit_is_ungroomed("bug", self._bug(body))

    def test_a_criterion_with_no_verifier_is_ungroomed(self) -> None:
        # AC3's predicate half. The criterion is authored prose - not a placeholder, not
        # derived - so none of the three existing shapes catches it.
        ungroomed, why = self._ask(self._CRIT)
        self.assertTrue(ungroomed, "a criterion nobody can execute passed grooming")
        self.assertTrue(why, "the reason must be named, not left blank")

    def test_a_verifier_bearing_unit_stays_groomed(self) -> None:
        # AC6. The control: answering ungroomed for everything satisfies the rows above.
        ungroomed, why = self._ask(self._CRIT + self._VERIFY)
        self.assertFalse(ungroomed, f"a verifiable unit was refused: {why}")

    def test_a_section_that_parses_to_nothing_is_ungroomed(self) -> None:
        """AC5. The vacuous case - 61 bug files are in it.

        `## Acceptance Criteria` holding prose that parses to ZERO criterion blocks. A
        per-criterion rule is vacuously true here, so without an explicit answer this
        sub-population stays groomed and the control above cannot see it.
        """
        ungroomed, why = self._ask("Whoever picks this up agrees the contract before starting.\n")
        self.assertTrue(ungroomed,
                        "a criteria section that parses to no criteria passed grooming - the "
                        "vacuous case a per-criterion rule cannot see")
        self.assertTrue(why)

    def test_a_manual_marker_is_still_groomed(self) -> None:
        """The declared-manual escape. Some criteria are genuinely not executable, and the
        rule is 'state how it is checked', not 'everything must be automatable'. Without this
        the gate refuses honest work and the next operator switches it off."""
        ungroomed, why = self._ask(self._CRIT + "  - **Verify:** manual\n")
        self.assertFalse(ungroomed, f"a declared-manual criterion was refused: {why}")

    def test_the_refused_population_matches_the_shipped_scan(self) -> None:
        """AC7. The SETS are compared. The first cut asserted only that the refused set was
        non-empty and that a string appeared in the scan's output, and a comment claimed a
        check the code below never performed - so a mutant refusing all 391 units instead of
        92 passed it. A count would be no better: this sprint's own closures move it.

        The relation is SUBSET, not equality, and deliberately: the predicate also refuses the
        vacuous case (a criteria section parsing to no blocks), which `corpus-scan` counts in a
        different bucket. So every id the predicate refuses for `no-verifier` must be one the
        shipped scan does NOT report as verifier-bearing - that is the disagreement AC7 exists
        to forbid, and it is checkable as a set.
        """
        repo = Path(__file__).resolve().parents[5]
        bugs = repo / "sdlc-studio" / "bugs"
        self.assertTrue(bugs.is_dir(), f"live corpus not found at {bugs}")
        conformance = _load()
        import importlib.util as _il  # noqa: PLC0415
        _s = _il.spec_from_file_location("verify_ac", SCRIPT.parent / "verify_ac.py")
        verify_ac = _il.module_from_spec(_s)
        swap = mock.patch.dict(sys.modules)
        swap.start()
        self.addCleanup(swap.stop)
        sys.modules["verify_ac"] = verify_ac
        _s.loader.exec_module(verify_ac)

        refused, verifier_bearing = set(), set()
        for f in bugs.glob("BG*.md"):
            if f.name == "_index.md":
                continue
            text = f.read_text(encoding="utf-8", errors="replace")
            rid = f.name.split("-")[0]
            ungroomed, why = conformance.unit_is_ungroomed("bug", text)
            if ungroomed and why == "no-verifier":
                refused.add(rid)
            blocks = verify_ac.parse_story(text)
            if blocks and any(str(getattr(b, "verifier", "") or "").strip() for b in blocks):
                verifier_bearing.add(rid)

        self.assertTrue(refused,
                        "the predicate refused nothing over the live corpus, so this row "
                        "proves nothing about the population")
        self.assertTrue(verifier_bearing,
                        "no unit in the corpus carries a verifier, so the control below is "
                        "vacuous - check the parser, not the predicate")
        overlap = sorted(refused & verifier_bearing)
        self.assertEqual(
            [], overlap,
            f"{len(overlap)} unit(s) are refused as carrying no verifier while the parser reads "
            f"a verifier on them: {overlap[:8]}. Two counters disagreeing about one corpus is "
            f"the defect class this unit sits in.")


class UnevaluableTests(unittest.TestCase):
    """BG0628: the conformance figure was a function of tree COMPLETENESS, not of the corpus.

    `verified` is unmet when a unit's stamped verifiers do not resolve, and `selector_resolves`
    returned False both for a test file that exists and will not collect and for one the tree
    does not hold. So the same 814 units scored 304, 671 or 732 conformant depending only on
    which directories had been copied, and nothing in the output said which reading you had -
    while the summary went on to recommend `backfill` and a cutoff, which are correct advice for
    debt and useless for a partial tree.

    The reviewers this repository instructs to copy the tree before running anything are exactly
    the readers who got the wrong number. Two did in one session and both reported it as fact.
    """

    _SCRIPT = Path(__file__).resolve().parent.parent / "conformance.py"

    @staticmethod
    def _story(root, *, present: bool):
        (root / "sdlc-studio" / "stories").mkdir(parents=True, exist_ok=True)
        (root / "sdlc-studio" / ".config.yaml").write_text(
            "schema_version: 3\n", encoding="utf-8")
        if present:
            (root / "tests").mkdir(parents=True, exist_ok=True)
            (root / "tests" / "test_present.py").write_text(
                "def test_x():\n    assert True\n", encoding="utf-8")
            sel = "pytest tests/test_present.py::test_x"
        else:
            sel = "pytest tests/test_absent.py::test_x"
        (root / "sdlc-studio" / "stories" / "US0001-a.md").write_text(
            "# US0001: a\n\n> **Status:** Done\n> **Epic:** EP0001\n\n"
            "## Acceptance Criteria\n\n- [x] **AC1** given x, when y, then z\n"
            f"  - **Verify:** {sel}\n  - **Verified:** yes (2026-09-02)\n", encoding="utf-8")
        return root

    def test_an_unresolvable_selector_reports_unevaluable_not_non_conformant(self) -> None:
        # AC1. The unit is named in its own bucket and kept OUT of the non-conformant count.
        conformance = _load()
        with tempfile.TemporaryDirectory() as d:
            root = self._story(Path(d), present=False)
            result = conformance.detect_conformance(root)
            un = result.get("unevaluable") or []
            self.assertTrue(un, "the unit whose test file is absent was not reported unevaluable")
            self.assertEqual("US0001", un[0]["id"])
            # The VERIFIED stage specifically. Asserting overall conformance would be wrong
            # here and would also pass for the wrong reason: this minimal fixture misses
            # `critiqued` (it carries no APPROVE verdict), which has nothing to do with BG0628.
            missing = next(u["missing"] for u in result["units"] if u["id"] == "US0001")
            self.assertNotIn("verified", missing,
                             f"an unevaluable stamp was scored as unmet verification, so the "
                             f"figure is still a function of tree completeness: {missing}")

    def test_a_resolving_selector_that_fails_is_still_non_conformant(self) -> None:
        """AC2. The paired control, and the half that must not be softened. Reporting every
        unit unevaluable would satisfy AC1 on its own and disable the lane."""
        conformance = _load()
        with tempfile.TemporaryDirectory() as d:
            root = self._story(Path(d), present=True)
            result = conformance.detect_conformance(root)
            self.assertEqual([], result.get("unevaluable") or [],
                             "a unit whose test file IS present was reported unevaluable")

    def test_the_check_names_the_unevaluable_population_before_its_verdict(self) -> None:
        """AC3, through the shipped command. The line must appear on the page a reader sees,
        not merely in the JSON - the mis-reading this fixes happened to people reading the
        summary line."""
        import subprocess  # noqa: PLC0415
        with tempfile.TemporaryDirectory() as d:
            root = self._story(Path(d), present=False)
            r = subprocess.run(
                [sys.executable, str(self._SCRIPT), "check", "--root", str(root)],
                capture_output=True, text=True, timeout=300, check=False)
            page = r.stdout + r.stderr
            self.assertIn("NOT EVALUABLE HERE", page, page)
            self.assertIn("test_absent.py", page, page)
            # BEFORE the verdict, which is the half the criterion names and an `assertIn`
            # cannot see. A review moved the whole block to the end of `cmd_check`, after every
            # non-conformant line and both remedies, and the test stayed green - so the reader
            # who took an incomplete tree for debt would still have done so.
            page_lines = [ln for ln in page.splitlines() if ln.strip()]
            said_at = next(i for i, ln in enumerate(page_lines) if "NOT EVALUABLE HERE" in ln)
            verdicts = [i for i, ln in enumerate(page_lines)
                        if "non-conformant" in ln or "missing " in ln or "remedy" in ln]
            if verdicts:
                self.assertLess(said_at, min(verdicts),
                                f"the unevaluable line came AFTER a verdict, so a reader meets "
                                f"the number before the caveat:\n{page}")

    def test_a_partial_tree_does_not_change_the_non_conformant_count(self) -> None:
        """AC4, the bug's own reproduction, as a PROPERTY over two trees.

        The measurement that made this a bug: 732/0/exit-0 against 304/428/exit-1 for the same
        814 units. The fixture is small, but the claim is the one that matters - the count is a
        fact about the corpus, not about which directories were copied.
        """
        conformance = _load()
        with tempfile.TemporaryDirectory() as d:
            full = self._story(Path(d) / "full", present=True)
            partial = self._story(Path(d) / "partial", present=False)
            # Compared on the VERIFIED stage, not on the bare count. Both fixtures miss
            # `critiqued` for an unrelated reason, so a count comparison is equal before the
            # fix as well as after - it would have passed vacuously.
            def verified_misses(root):
                return sorted(u["id"] for u in conformance.detect_conformance(root)["units"]
                              if "verified" in u.get("missing", []))
            a, b = verified_misses(full), verified_misses(partial)
            self.assertEqual(a, b,
                             f"the units failing VERIFICATION moved with tree completeness: "
                             f"{a} in a complete tree, {b} in a partial one")
            self.assertEqual([], b, "a partial tree still scored a verification failure")


class RetiredUnbuiltTests(unittest.TestCase):
    """BG0669: a story retired unbuilt (Superseded, Won't Implement) owes `decomposed` alone.

    The AC-stage exemption covered only the pre-groomed statuses, so retiring a refine skeleton
    moved it OUT of the exemption and the gate demanded criteria of work nobody will do - the
    commit carrying the retirement was refused, and three skeletons closed only under waivers.
    """

    REPO = Path(__file__).resolve().parents[5]
    LIVE_IDS = ("US0719", "US0797", "US0798")
    WITHDRAWN = ("D0187", "D0188", "D0189", "D0190", "D0191", "D0192")

    @staticmethod
    def _retired(root: Path, num: int, status: str, *, epic: bool = True,
                 criteria: str = "marker") -> None:
        """A story at `status`: `marker` carries the refine ungroomed marker as its criteria,
        `none` has no `## Acceptance Criteria` section at all."""
        d = root / "sdlc-studio" / "stories"
        d.mkdir(parents=True, exist_ok=True)
        lines = [f"# US{num:04d}: sample", "", f"> **Status:** {status}"]
        if epic:
            lines.append("> **Epic:** [EP0001: x](../epics/EP0001-x.md)")
        lines.append("")
        if criteria == "marker":
            lines += ["## Acceptance Criteria", "", _load().sdlc_md.UNGROOMED_AC_MARKER]
        else:
            lines += ["## Summary", "", "Retired before anyone groomed it."]
        (d / f"US{num:04d}-sample.md").write_text("\n".join(lines) + "\n", encoding="utf-8")

    @staticmethod
    def _unit(mod, root: Path, rid: str) -> dict:
        return {u["id"]: u for u in mod.detect_conformance(root)["units"]}[rid]

    def _assert_retired_clean(self, u: dict, status: str) -> None:
        self.assertEqual(status, u["status"])
        # Judged, not waved through by an adoption cutoff or a scope.
        self.assertFalse(u["exempt"], "the fixture was exempted by a cutoff, so nothing was judged")
        self.assertFalse(u["scoped_out"])
        # The fixture genuinely lacks both criteria stages, so conformance can only come from
        # the exemption and not from the story having been specified after all.
        self.assertFalse(u["stages"]["specified"])
        self.assertFalse(u["stages"]["verifiable"])
        self.assertTrue(u["conformant"], u["missing"])
        for stage in ("specified", "verifiable"):
            self.assertNotIn(stage, u["missing"])
            self.assertNotIn(stage, [w["stage"] for w in u["waived"]])
        self.assertEqual([], u["waived"])

    def test_a_superseded_skeleton_is_conformant(self) -> None:
        """AC1. Mutant: the exemption adds only Won't Implement, so a Superseded skeleton is
        still charged `specified` and `verifiable`."""
        mod = _load()
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            self._retired(root, 1, "Superseded")
            u = self._unit(mod, root, "US0001")
            self.assertTrue(u["ungroomed"], "the fixture is not the refine marker shape")
            self._assert_retired_clean(u, "Superseded")
            # Through the shipped entry point too: the lane passes the retirement.
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                rc = mod.main(["check", "--root", str(root)])
            self.assertEqual(0, rc, buf.getvalue())

    def test_a_wont_implement_skeleton_is_conformant(self) -> None:
        """AC2. Mutant: the pre-groomed tuple is extended with Superseded alone, so a Won't
        Implement skeleton is still charged the criteria stages."""
        mod = _load()
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            self._retired(root, 1, "Won't Implement")
            u = self._unit(mod, root, "US0001")
            self.assertTrue(u["ungroomed"], "the fixture is not the refine marker shape")
            self._assert_retired_clean(u, "Won't Implement")

    def test_a_done_story_without_criteria_is_still_refused(self) -> None:
        """AC3, the paired control. Mutant: the exemption reads the unfiltered story terminal
        set, so Done is exempted from the criteria stages too. Asserted on `specified` and
        `verifiable` by name: `verified` and `critiqued` would make a Done story non-conformant
        on their own, so non-conformance alone would pass that mutant."""
        mod = _load()
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            _story(root, 1, status="Done", ac=False, verify=False)   # no criteria section
            self._retired(root, 2, "Done")                            # the marker, at Done
            for rid in ("US0001", "US0002"):
                u = self._unit(mod, root, rid)
                self.assertEqual("Done", u["status"])
                self.assertFalse(u["exempt"])
                self.assertFalse(u["conformant"], rid)
                self.assertIn("specified", u["missing"], rid)
                self.assertIn("verifiable", u["missing"], rid)

    def test_the_exempt_set_is_derived_from_the_vocabulary(self) -> None:
        """AC4. Mutants: a hard-coded status tuple; a set computed once at import; an exemption
        built from `is_decision_terminal` alone. The patches land AFTER the module is loaded, so
        an import-time constant cannot see them."""
        from unittest import mock
        mod = _load()
        sm = mod.sdlc_md
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            self._retired(root, 1, "Superseded")
            self._retired(root, 2, "Cancelled")
            # Unpatched: Superseded is exempt, and Cancelled is no status at all.
            self.assertTrue(self._unit(mod, root, "US0001")["conformant"])
            self.assertEqual("Unknown", self._unit(mod, root, "US0002")["status"])

            dropped = sm.TERMINAL_STATUS["story"] - {"Superseded"}
            with mock.patch.dict(sm.TERMINAL_STATUS, {"story": dropped}):
                u = self._unit(mod, root, "US0001")
                self.assertEqual("Superseded", u["status"])
                self.assertFalse(u["conformant"])
                self.assertIn("specified", u["missing"])
                self.assertIn("verifiable", u["missing"])

            vocab = sm.STATUS_VOCAB["story"] + ["Cancelled"]
            terminal = sm.TERMINAL_STATUS["story"] | {"Cancelled"}
            with mock.patch.dict(sm.STATUS_VOCAB, {"story": vocab}), \
                    mock.patch.dict(sm.TERMINAL_STATUS, {"story": terminal}):
                u = self._unit(mod, root, "US0002")
                self.assertEqual("Cancelled", u["status"])
                self.assertTrue(u["conformant"], u["missing"])
                self.assertNotIn("specified", u["missing"])
                self.assertNotIn("verifiable", u["missing"])
                self.assertEqual([], u["waived"])

            # Restored: the patches did not leak.
            self.assertTrue(self._unit(mod, root, "US0001")["conformant"])

    def _covering(self, mod, result: dict, ids) -> list[dict]:
        """The unattributed waivers explicitly scoped to any of `ids`."""
        return [w for w in result["waivers_unattributed"]
                if w["scope"] and any(mod._scope_covers(w["scope"], rid) for rid in ids)]

    def test_the_retired_skeletons_need_no_waiver(self) -> None:
        """AC5. Mutants: the six waivers left accepted with no superseding row; the six rows
        deleted outright; their Status flipped by hand with no superseding row; the criteria
        stages cleared by synthetic `waived` entries rather than dropped from `required`."""
        mod = _load()
        # Positive control first, in a fixture: an accepted waiver scoped to a retired skeleton
        # it no longer covers IS reported unattributed, so the absence asserted on the live log
        # below is one this assertion can see.
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            self._retired(root, 1, "Superseded")
            did = _waive(root, "rule:conformance:specified:US0001")
            res = mod.detect_conformance(root, scope_ids={"US0001"})
            self.assertIn(did, [w["decision"] for w in res["waivers_unattributed"]])
            self.assertEqual([did], [w["decision"] for w in self._covering(mod, res, ["US0001"])])
            self.assertEqual([], {u["id"]: u for u in res["units"]}["US0001"]["waived"])

        # This suite ships to consuming projects, which hold none of these units or rulings.
        stories = self.REPO / "sdlc-studio" / "stories"
        if not all(sorted(stories.glob(f"{rid}-*.md")) for rid in self.LIVE_IDS):
            self.skipTest("the retired skeletons are specific to this repository")
        dec = _decisions_mod()
        rows = {r["id"]: r for r in dec.list_decisions(self.REPO)}
        num = mod.sdlc_md.id_number
        for did in self.WITHDRAWN:
            self.assertIn(did, rows, f"{did} is gone from the log - withdrawn with no record")
            self.assertEqual("superseded", rows[did]["status"], did)
            later = [r["id"] for r in rows.values()
                     if r["supersedes"] == did and num(r["id"]) > num(did)]
            self.assertTrue(later, f"no later decision names {did} in its Supersedes cell")

        res = mod.detect_conformance(self.REPO, scope_ids=set(self.LIVE_IDS))
        units = {u["id"]: u for u in res["units"]}
        for rid in self.LIVE_IDS:
            u = units[rid]
            self.assertEqual("Superseded", u["status"], rid)
            self.assertFalse(u["exempt"], f"{rid} is exempt by cutoff, so nothing was judged")
            self.assertTrue(u["conformant"], (rid, u["missing"]))
            self.assertEqual([], u["waived"], rid)
        unattributed = {w["decision"] for w in res["waivers_unattributed"]}
        self.assertEqual(set(), unattributed & set(self.WITHDRAWN))
        # And no FRESH accepted waiver, under a new id, scoped to any of the three.
        self.assertEqual([], self._covering(mod, res, self.LIVE_IDS))

    def test_a_retired_story_with_no_criteria_section_is_conformant(self) -> None:
        """AC6. Mutant: the exemption also requires `story_is_ungroomed`, so a retired story with
        no criteria heading at all is charged both stages."""
        mod = _load()
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            self._retired(root, 1, "Superseded", criteria="none")
            u = self._unit(mod, root, "US0001")
            self.assertFalse(mod.story_is_ungroomed(
                (root / "sdlc-studio" / "stories" / "US0001-sample.md").read_text(encoding="utf-8")),
                "the fixture reads as ungroomed, so it cannot tell status from grooming shape")
            self.assertFalse(u["ungroomed"])
            self._assert_retired_clean(u, "Superseded")

    def test_a_retired_story_still_owes_decomposed(self) -> None:
        """AC7. Mutant: `required` is emptied for a retired status, dropping `decomposed` with
        the two criteria stages."""
        mod = _load()
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            self._retired(root, 1, "Superseded", epic=False)
            u = self._unit(mod, root, "US0001")
            self.assertEqual("Superseded", u["status"])
            self.assertFalse(u["exempt"])
            self.assertFalse(u["conformant"])
            self.assertIn("decomposed", u["missing"])
            self.assertEqual(["decomposed"], u["missing"])



class RepairApproveCoverageTests(unittest.TestCase):
    """US1357: a derived light APPROVE on a unit whose band tiers full counts when its reviewer's
    previous row on the unit is a REJECT recorded at full with no `[regression]` finding, and the
    unit's Affects have not widened since that REJECT's row was committed. The APPROVE's own row
    is committed only in the widened repair's paperwork cases, where a repair that adds a file
    is counted; in every other case HEAD's `_scope_not_widened` path cannot count it, so each
    exercises the new path alone."""

    UID = "US0002"
    CRITIC = Path(__file__).resolve().parent.parent / "critic.py"

    def _commit(self, root: Path, message: str, *paths: str) -> None:
        gitutil.git(["add", "-A", *paths], cwd=root)
        gitutil.git(["commit", "-qm", message], cwd=root)

    def _rejected(self, root: Path, *, tier: str = "full", explicit: bool = False,
                  tag: str = "[new]", commit: bool = True, verdict: str = "reject"):
        """US0002, banding full and delivered in a repository, rejected by `qa` at `tier`, the
        REJECT's row committed unless `commit` is false; the loaded conformance module."""
        TierCoverageTests._unit(self, root, self.UID, heavy=True)
        gitutil.git(["init", "-q"], cwd=root)
        self._commit(root, "US0002 delivered")
        mod = _load()
        self.assertEqual("full", mod.critic.tier_for(root, self.UID), "premise: a full band")
        mod.critic.record_verdict(root, self.UID, verdict, reviewer="qa", author="dev",
                                  issues=(f"{tag} it does not work (src/mod0.py:1)"
                                          if verdict == "reject" else "none"),
                                  brief="0123456789ab", tier=tier, tier_explicit=explicit)
        if commit:
            self._commit(root, "docs(US0002): record the REJECT")
        return mod

    def _approved(self, mod, root: Path, *, reviewer: str = "qa",
                  explicit: bool = False) -> dict:
        if reviewer == "qa":
            mod.critic.record_verdict(root, self.UID, "approve", reviewer=reviewer,
                                      author="dev", brief="ba9876543210", tier="light",
                                      tier_explicit=explicit)
        else:   # written by hand: `record` refuses a round two from another reviewer
            with mod.critic.verdicts_path(root).open("a", encoding="utf-8") as fh:
                fh.write(f"| {self.UID} | APPROVE | {reviewer} | dev | 2026-11-30 | "
                         f"ba9876543210 | light | - | none |\n")
        return mod.critic._live_verdict_rows(root, self.UID)[-1]

    def _record(self, root: Path, *args: str) -> subprocess.CompletedProcess:
        return subprocess.run([sys.executable, "-B", str(self.CRITIC), "record", "--unit",
                               self.UID, *args, "--root", str(root)], capture_output=True,
                              text=True, timeout=300, env=gitutil.git_env(), check=False)

    def test_a_light_repair_approve_counts_after_its_reviewers_full_reject(self) -> None:
        """Mutants: each guard removed in turn (the derived tier, the same reviewer, a REJECT
        rather than any row, the REJECT's
        first word `full`, no `[regression]`, the widening check, the REJECT's row placed in
        history); the first word read whole, so `full (explicit)` fails."""
        def covers(why: str, want: bool, approve: dict = {}, **reject) -> None:
            with tempfile.TemporaryDirectory() as d:
                root = Path(d)
                mod = self._rejected(root, **reject)
                if approve.get("widen"):
                    (root / "src" / "mod5.py").write_text("x = 1\n", encoding="utf-8")
                    story = root / "sdlc-studio" / "stories" / f"{self.UID}-x.md"
                    story.write_text(story.read_text(encoding="utf-8").replace(
                        "src/mod4.py", "src/mod4.py, src/mod5.py"), encoding="utf-8")
                    self._commit(root, "US0002 repair widens its Affects", "src",
                                 "sdlc-studio/stories")
                row = self._approved(mod, root, reviewer=approve.get("reviewer", "qa"),
                                     explicit=approve.get("explicit", False))
                if approve.get("paperwork"):
                    self._commit(root, "docs(US0002): record the APPROVE")
                self.assertEqual(want, mod.tier_covers(root, self.UID, row), why)

        covers("a derived light APPROVE answering its reviewer's full [new] REJECT", True)
        covers("a full (explicit) REJECT is full", True, explicit=True)
        covers("an explicit light APPROVE", False, {"explicit": True})
        covers("a REJECT holding a [regression]", False, tag="[regression]")
        covers("a REJECT recorded at light", False, tier="light")
        covers("an APPROVE from another reviewer", False, {"reviewer": "qa-two"})
        covers("its reviewer's previous row a full APPROVE, not a REJECT", False,
               verdict="approve")
        covers("Affects widened since the REJECT", False, {"widen": True})
        # a repair that adds a file counts once the paperwork commit records the APPROVE, in
        # drive's order (the REJECT's row committed with it) and with the REJECT's committed first
        for commit in (False, True):
            covers(f"a widened repair after its paperwork, REJECT committed first: {commit}",
                   True, {"widen": True, "paperwork": True}, commit=commit)
        covers("the REJECT's row not yet committed", False, commit=False)

    def test_record_says_the_count_waits_on_the_paperwork_commit(self) -> None:
        """Drive's order: the REJECT's row is still uncommitted when the repair's light APPROVE
        is recorded, so `critic.py record` names the paperwork commit, not a deeper review; with
        the REJECT committed it says nothing. A `[regression]` REJECT, and a shallow clone whose
        HEAD ledger already holds the REJECT's row, keep "Brief the deeper review". Mutants: the
        pending words given whatever the ledger facts; given whenever history cannot place the
        REJECT's row."""
        approve = ("--verdict", "approve", "--reviewer", "qa", "--author", "dev",
                   "--issues", "none", "--brief", "ba9876543210", "--tier", "light")
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            self._rejected(root)
            said = self._record(root, *approve)
            self.assertEqual(0, said.returncode, said.stderr)
            self.assertNotIn("does not count it", said.stderr)
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            self._rejected(root, commit=False)
            (root / "src" / "mod0.py").write_text("x = 2\n", encoding="utf-8")
            self._commit(root, "fix(US0002): the repair", "src")
            said = self._record(root, *approve)
            self.assertEqual(0, said.returncode, said.stderr)
            self.assertIn("counts once the paperwork commit records qa's REJECT of US0002",
                          said.stderr)
            self.assertNotIn("Brief the deeper review", said.stderr)
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            mod = self._rejected(root, tag="[regression]", commit=False)
            self._approved(mod, root)
            self.assertIn("Brief the deeper review", mod.critic.under_depth_notice(root, self.UID))
        with tempfile.TemporaryDirectory() as d, tempfile.TemporaryDirectory() as c:
            mod = self._rejected(Path(d))
            clone = Path(c) / "clone"
            gitutil.git(["clone", "-q", "--depth", "1", f"file://{d}", str(clone)], cwd=Path(c))
            self._approved(mod, clone)
            notice = mod.critic.under_depth_notice(clone, self.UID) or ""
            self.assertIn("Brief the deeper review", notice)
            self.assertNotIn("paperwork commit", notice)


if __name__ == "__main__":
    unittest.main()
