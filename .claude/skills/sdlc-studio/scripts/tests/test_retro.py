"""The retro spine: content validation, disposition, and lesson extraction.

BG0123: the gate's retro leg globbed for a filename, so a 0-byte `RETRO9999.md` returned
`[PASS] retro: batch retro RETRO9999 present`. The one gate that made the retrospective
un-skippable was the one an agent could satisfy with `touch`.

The tests that matter here are NOT the empty-file one. A guard that only catches the total
case is not a guard (LL0015), and the total case is the one that never happens - people who
skip a ceremony under a gate produce the artefact, they do not omit it. So the load-bearing
tests are the partial dodges: a retro that looks complete but left its `{{placeholder}}` in,
left a finding undecided, or declined without giving a reason.
"""
import contextlib
import io
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import retro  # noqa: E402
from lib import sdlc_md  # noqa: E402  (table_cells, for the column-count pin)
import telemetry  # noqa: E402  (the one implementation of the idle-gap deduction)
from lib import run_state  # noqa: E402  (the run a close's token spend is attributed to)

FULL = """# RETRO-9999: a sprint
## Delivered
- US0001 - shipped it
## What went well
- the gate caught it
## What was hard / what stalled
- the deploy was slow
## Lessons
- deploys need a preflight check
## Actions raised
| Finding | Disposition |
| --- | --- |
| the deploy was slow | BG0125 |
| flaky test in CI | declined: tracked upstream, not ours to fix |
"""



def _legacy_row(**cells) -> str:
    """A row positioned against the SHIPPED header, from column names rather than a count.

    These fixtures used to hand-write a fixed run of pipes beside `retro.VELOCITY_HEADER`. That
    pairs a live header with a row of whatever width the row was written at, so adding a column
    silently shifted every cell after it and the tests failed for a reason unrelated to what
    they assert. Built from `_velocity_index` instead, the row is always as wide as the header
    it is read against - which is the only thing that is ever true on disk, since the writer
    emits both together.
    """
    header = next(l for l in retro.VELOCITY_HEADER.splitlines()
                  if l.strip().lower().startswith("| retro"))
    idx = retro._velocity_index(header)
    width = len(retro.sdlc_md.table_cells(header))
    row = ["-"] * width
    for key, value in cells.items():
        pos = idx.get(key)
        if pos is not None:
            row[pos] = str(value)
    return "| " + " | ".join(row) + " |\n"


class RetroBase(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        (self.root / "sdlc-studio" / "retros").mkdir(parents=True)
        self.addCleanup(self.tmp.cleanup)

    def write(self, text: str, rid: str = "RETRO9999") -> None:
        (self.root / "sdlc-studio" / "retros" / f"{rid}-t.md").write_text(text, encoding="utf-8")

    def validate(self, rid: str = "RETRO9999") -> dict:
        return retro.validate(str(self.root), rid)


class ContentIsChecked(RetroBase):
    def test_missing_file_fails(self) -> None:
        self.assertFalse(self.validate()["ok"])

    def test_empty_file_fails(self) -> None:
        """BG0123 itself: the 0-byte file that used to PASS."""
        self.write("")
        res = self.validate()
        self.assertFalse(res["ok"])
        self.assertTrue(any("Actions raised" in e for e in res["errors"]))

    def test_a_complete_retro_passes(self) -> None:
        """The guard must also let the good case through - one that never passes is not a
        gate, it is a wall."""
        self.write(FULL)
        res = self.validate()
        self.assertTrue(res["ok"], res["errors"])
        self.assertEqual(res["lessons"], ["deploys need a preflight check"])
        self.assertEqual(res["filed"], ["BG0125"])
        self.assertEqual(len(res["declined"]), 1)

    def test_a_dropped_section_fails(self) -> None:
        self.write(FULL.replace("## Lessons\n- deploys need a preflight check\n", ""))
        res = self.validate()
        self.assertFalse(res["ok"])
        self.assertTrue(any("'## Lessons'" in e for e in res["errors"]))


class TheDodgesAreCaught(RetroBase):
    """The cases that actually happen: the ceremony performed, the question dodged."""

    def test_placeholder_lesson_is_not_a_lesson(self) -> None:
        self.write(FULL.replace("- deploys need a preflight check", "- {{lesson}}"))
        res = self.validate()
        self.assertFalse(res["ok"])
        self.assertTrue(any("no lesson recorded" in e for e in res["errors"]))

    def test_undecided_finding_blocks(self) -> None:
        self.write(FULL.replace("| BG0125 |", "| {{BG0123 / CR0456 / declined: why not}} |"))
        res = self.validate()
        self.assertFalse(res["ok"])
        self.assertTrue(any("not dispositioned" in e for e in res["errors"]))

    def test_bare_declined_without_a_reason_blocks(self) -> None:
        """Decline is first-class, but it must carry a reason. 'declined' alone is silence
        wearing a decision's clothes."""
        self.write(FULL.replace("| BG0125 |", "| declined |"))
        res = self.validate()
        self.assertFalse(res["ok"])
        self.assertTrue(any("not dispositioned" in e for e in res["errors"]))

    def test_declined_with_a_reason_is_green(self) -> None:
        """Honesty must cost exactly what noise costs, or the gate teaches people to file
        rubbish to get green (RFC0032 D1)."""
        self.write(FULL.replace("| BG0125 |", "| declined: not worth an artefact this sprint |"))
        self.assertTrue(self.validate()["ok"])

    def test_empty_actions_table_blocks(self) -> None:
        """The question must be ANSWERED. An empty table is not 'no'."""
        self.write(FULL.split("## Actions raised")[0] + "## Actions raised\n\n| Finding | Disposition |\n| --- | --- |\n")
        res = self.validate()
        self.assertFalse(res["ok"])
        self.assertTrue(any("no rows" in e for e in res["errors"]))


class Extraction(RetroBase):
    def test_lessons_are_lifted_from_the_retro(self) -> None:
        self.write(FULL)
        self.assertEqual(retro.lessons_in(FULL), ["deploys need a preflight check"])

    def test_placeholder_bullets_are_not_lessons(self) -> None:
        self.assertEqual(retro.lessons_in("## Lessons\n- {{lesson}}\n"), [])

    def test_html_comment_guidance_is_not_a_lesson(self) -> None:
        """The template's own inline guidance must not be extracted as content."""
        self.assertEqual(retro.lessons_in("## Lessons\n- <!-- record it: lessons add -->\n"), [])


WRAPPED = """# RETRO-9999: a sprint
## Delivered
- US0001 - shipped it
## What went well
- fine
## What was hard / what stalled
- nothing
## Lessons
- A plausible story fitted to a real pattern is not a finding. This retro originally recorded that
  the estimator was mis-calibrated, which was a story, not a measurement - the seed correlates
  with cost at r = +0.03.
- deploys need a preflight check

Some prose after the list, which is not a lesson.
## Actions raised
| Finding | Disposition |
| --- | --- |
| nothing | declined: clean sprint |
"""


class ALessonIsTitledFromItsSentenceNotItsLine(RetroBase):
    """A lesson wrapped across three lines was read as its FIRST LINE - so the store held a
    third of it, and the headline stopped mid-clause ("...This retro originally recorded that").
    Those headlines are what `sprint plan` prints as the lessons digest at the top of every plan:
    the surface the whole learning loop exists to serve, and the one an agent under effort
    pressure reads instead of opening the file. A headline that stops mid-clause is skimmed past.

    The defect is invisible unless a lesson happens to be long, which is why it survived - so the
    fixture here is deliberately a WRAPPED one.
    """

    def test_a_wrapped_lesson_is_read_whole_not_to_the_first_line_break(self) -> None:
        found = retro.lessons_in(WRAPPED)
        self.assertEqual(len(found), 2)
        self.assertIn("r = +0.03", found[0], "the rest of the lesson was lost at the wrap")
        self.assertNotIn("\n", found[0])

    def test_the_title_is_the_complete_first_sentence(self) -> None:
        title = retro.lesson_title(retro.lessons_in(WRAPPED)[0])
        self.assertEqual(title, "A plausible story fitted to a real pattern is not a finding.")

    def test_the_title_does_not_depend_on_where_the_author_wrapped(self) -> None:
        """The load-bearing property. Re-wrap the same lesson anywhere and the headline is the
        same headline."""
        one = "- One sentence that is long. And a second one here.\n"
        two = "- One sentence that\n  is long. And a second one here.\n"
        self.assertEqual(retro.lesson_title(retro.lessons_in(f"## Lessons\n{one}")[0]),
                         retro.lesson_title(retro.lessons_in(f"## Lessons\n{two}")[0]))

    def test_prose_after_the_list_is_not_folded_into_the_last_lesson(self) -> None:
        self.assertNotIn("Some prose", " ".join(retro.lessons_in(WRAPPED)))

    def test_an_abbreviation_or_a_decimal_does_not_end_the_sentence(self) -> None:
        self.assertEqual(retro.lesson_title("Check the seed, e.g. max_cognitive, first. Then fit."),
                         "Check the seed, e.g. max_cognitive, first.")
        self.assertEqual(retro.lesson_title("It scored r = 0.03. Not weak - nothing."),
                         "It scored r = 0.03.")

    def test_a_single_sentence_lesson_is_its_own_title_so_the_store_does_not_churn(self) -> None:
        self.assertEqual(retro.lesson_title("deploys need a preflight check"),
                         "deploys need a preflight check")

    def test_the_stored_body_keeps_the_whole_lesson(self) -> None:
        """The headline is a headline. The record is not truncated to it."""
        self.write(WRAPPED)
        args = mock.Mock(root=str(self.root), id="RETRO9999", dry_run=False, format="text")
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(retro.cmd_extract(args), 0)
        import lessons as lessons_mod
        text = lessons_mod.default_project_file(str(self.root)).read_text(encoding="utf-8")
        self.assertIn("## L-0001: A plausible story fitted to a real pattern is not a finding\n",
                      text, "the heading carries the sentence without its full stop (BG1061)")
        self.assertIn("r = +0.03", text, "the body must keep the full text, not just the title")


class CarriedLessonsTests(RetroBase):
    """US0518/CR0464: 252 open lessons sat in the summary, ranked and printed at plan time and
    still not read - a ranking of 252 is not something a working agent holds. The retro must
    CURATE a fixed-size set for the next batch, and the content check must require it, or the
    curation quietly stops being maintained the first sprint somebody is in a hurry.

    The requirement is DERIVED, not universal: curation only means anything when there is more
    than the set can hold. A project with three lessons has nothing to choose between, and a
    ceremony demanded where there is no judgement to make is the theatre that gets bypassed."""

    def log(self, n: int) -> None:
        """A lessons log carrying `n` still-valid lessons."""
        p = self.root / "sdlc-studio" / ".local" / "lessons.md"
        p.parent.mkdir(parents=True, exist_ok=True)
        body = "# Project Lessons\n\n**Last Updated:** 2026-07-28\n"
        for i in range(1, n + 1):
            body += (f"\n## L-{i:04d}: lesson number {i}\n\n"
                     f"- **Added:** 2026-07-28\n- **Rule:** do the {i}th thing\n")
        p.write_text(body, encoding="utf-8")

    def retro_with(self, carried: list[str]) -> str:
        block = "## Carried lessons\n" + "".join(f"- {c}\n" for c in carried)
        return FULL.replace("## Actions raised", block + "## Actions raised")

    def test_a_retro_without_a_curated_set_fails(self) -> None:
        self.log(20)                       # far more lessons than a set can hold
        self.write(FULL)                   # ... and no curation in the retro
        res = self.validate()
        self.assertFalse(res["ok"])
        self.assertTrue(any(retro.CARRIED_SECTION in e for e in res["errors"]), res["errors"])

    def test_an_oversized_carried_set_is_refused(self) -> None:
        self.log(20)
        over = retro.carried_max(str(self.root)) + 1
        self.write(self.retro_with([f"L-{i:04d}: lesson number {i}" for i in range(1, over + 1)]))
        res = self.validate()
        self.assertFalse(res["ok"])
        self.assertTrue(any("carries" in e and str(over) in e for e in res["errors"]),
                        res["errors"])

    def test_a_curated_set_within_the_size_passes(self) -> None:
        self.log(20)
        self.write(self.retro_with([f"L-{i:04d}: lesson number {i}"
                                    for i in range(1, retro.carried_max(str(self.root)) + 1)]))
        res = self.validate()
        self.assertTrue(res["ok"], res["errors"])
        self.assertEqual(len(res["carried"]), retro.carried_max(str(self.root)))

    def test_a_placeholder_set_is_not_a_curated_set(self) -> None:
        self.log(20)
        self.write(self.retro_with(["{{the lessons to carry}}"]))
        res = self.validate()
        self.assertFalse(res["ok"])
        self.assertTrue(any(retro.CARRIED_SECTION in e for e in res["errors"]), res["errors"])

    def test_nothing_to_curate_needs_no_curation(self) -> None:
        """A project holding fewer lessons than the set can carry has no judgement to make; the
        whole log IS the readable set. Demanding a ceremony there is how a gate teaches bypass."""
        self.log(2)
        self.write(FULL)
        self.assertTrue(self.validate()["ok"], self.validate()["errors"])

    def test_no_lessons_log_at_all_needs_no_curation(self) -> None:
        self.write(FULL)
        self.assertTrue(self.validate()["ok"], self.validate()["errors"])


class GateUsesTheContentCheck(RetroBase):
    """The fix must hold at the PUBLIC path, not just in the helper (LL0024)."""

    def test_gate_leg_fails_the_empty_retro(self) -> None:
        import gate
        self.write("")
        res = gate._retro_present(str(self.root), "RETRO9999")
        self.assertGreater(res["count"], 0, "the 0-byte retro must FAIL the gate leg (BG0123)")

    def test_gate_leg_passes_a_complete_retro(self) -> None:
        import gate
        self.write(FULL)
        res = gate._retro_present(str(self.root), "RETRO9999")
        self.assertEqual(res["count"], 0, res["detail"])


class TheOptOutIsHonoured(unittest.TestCase):
    """`lessons.loop: judgement` mirrors the engagement floor's opt-out: the lane still
    REPORTS, it just does not block. A documented setting that nothing reads would be the very
    disease this loop exists to cure."""

    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        (self.root / "sdlc-studio" / "retros").mkdir(parents=True)
        (self.root / "sdlc-studio" / "retros" / "RETRO0001-t.md").write_text("", encoding="utf-8")
        self.addCleanup(self.tmp.cleanup)

    def _leg(self) -> dict:
        import gate
        return gate._retro_present(str(self.root), "RETRO0001")

    def test_enforce_is_the_default_and_blocks(self) -> None:
        leg = self._leg()
        self.assertTrue(leg["blocking"])
        self.assertGreater(leg["count"], 0)

    def test_judgement_reports_but_does_not_block(self) -> None:
        (self.root / "sdlc-studio" / ".config.yaml").write_text(
            "lessons:\n  loop: judgement\n", encoding="utf-8")
        leg = self._leg()
        self.assertFalse(leg["blocking"], "the documented opt-out must actually opt out")
        self.assertGreater(leg["count"], 0, "advisory must still REPORT - silence is not an opt-out")

class ALessonIsAValidDisposition(RetroBase):
    """Some findings are not tickets. The right outcome is a habit, and a habit's durable form
    is a recorded lesson - so an `LL` id disposes of a finding.

    Found by dogfooding: the first retro written with this tool disposed of a finding by
    recording LL0024, and the gate refused it. Refusing would push such findings toward a
    decline (which loses the lesson) or a make-work CR (which is the noise the decline path
    exists to prevent). It is no cheaper to game than declining, which is already free.
    """

    def test_a_lesson_id_disposes_of_a_finding(self) -> None:
        self.write(FULL.replace("| BG0125 |", "| LL0024 - recorded as a cross-project lesson |"))
        res = self.validate()
        self.assertTrue(res["ok"], res["errors"])
        self.assertIn("LL0024", res["filed"])

    def test_declined_for_now_is_not_declined(self) -> None:
        """A disposition must be machine-verifiable. 'declined for now:' reads like a decision
        to a human and is not one to the gate - which is the point: prose that only looks like
        an answer is how findings rot."""
        self.write(FULL.replace("| BG0125 |", "| declined for now: we might revisit |"))
        self.assertFalse(self.validate()["ok"])


class AnExplicitDeclineBeatsAnIdInItsReason(RetroBase):
    """A decline routinely cites the work it defers to: 'declined: belongs to RFC0034
    (CR0257)'. Classifying that as FILED because it contains an id reports the finding as
    ticketed when it was deliberately not - the tally lies in exactly the direction that
    flatters the sprint. The explicit prefix must win.

    Found by dogfooding: the first retro run reported '2 filed, 1 declined' for what was
    1 filed and 2 declined.
    """

    def test_a_decline_citing_an_artefact_id_is_declined_not_filed(self) -> None:
        rows = retro.dispositions_in(
            FULL.replace("| BG0125 |", "| declined: belongs to RFC0034 (CR0257) |"))
        row = next(r for r in rows if r["finding"] == "the deploy was slow")
        self.assertEqual(row["state"], "declined", row)
        self.assertEqual(row["detail"], "belongs to RFC0034 (CR0257)")

    def test_the_tally_counts_it_as_declined(self) -> None:
        """The fix must hold at the PUBLIC path, not just in the helper (LL0024)."""
        self.write(FULL.replace("| BG0125 |", "| declined: belongs to RFC0034 (CR0257) |"))
        res = self.validate()
        self.assertTrue(res["ok"], res["errors"])
        self.assertEqual(res["filed"], [])
        self.assertEqual(len(res["declined"]), 2)

    def test_a_bare_artefact_id_is_still_filed(self) -> None:
        rows = retro.dispositions_in(FULL)
        row = next(r for r in rows if r["finding"] == "the deploy was slow")
        self.assertEqual(row["state"], "filed")
        self.assertEqual(row["detail"], "BG0125")

    def test_an_id_with_prose_is_still_filed(self) -> None:
        rows = retro.dispositions_in(
            FULL.replace("| BG0125 |", "| LL0024 - recorded as a lesson |"))
        row = next(r for r in rows if r["finding"] == "the deploy was slow")
        self.assertEqual(row["state"], "filed")
        self.assertEqual(row["detail"], "LL0024")

    def test_a_bare_declined_is_still_undecided(self) -> None:
        rows = retro.dispositions_in(FULL.replace("| BG0125 |", "| declined |"))
        row = next(r for r in rows if r["finding"] == "the deploy was slow")
        self.assertEqual(row["state"], "undecided")

    def test_a_plain_decline_is_still_declined(self) -> None:
        rows = retro.dispositions_in(
            FULL.replace("| BG0125 |", "| declined: not worth an artefact this sprint |"))
        row = next(r for r in rows if r["finding"] == "the deploy was slow")
        self.assertEqual(row["state"], "declined")
        self.assertEqual(row["detail"], "not worth an artefact this sprint")

    def test_a_placeholder_is_still_undecided(self) -> None:
        rows = retro.dispositions_in(
            FULL.replace("| BG0125 |", "| {{BG0123 / declined: why not}} |"))
        row = next(r for r in rows if r["finding"] == "the deploy was slow")
        self.assertEqual(row["state"], "undecided")


class FixedInSprintIsAThirdDisposition(RetroBase):
    """US0366 / CR0362: a finding FIXED within the sprint is dispositioned, distinctly from
    filed and from declined. A fix closes the finding now; a filing defers it to future work; a
    decline defers it to none. A sprint that repaired eleven findings must not read as having
    declined eleven - so the three states are named separately in every count the close reports."""

    def test_a_fixed_in_sha_is_dispositioned_as_fixed(self) -> None:
        # AC1: records the commit that fixed it, and is green
        rows = retro.dispositions_in(FULL.replace("| BG0125 |", "| fixed-in: a1b2c3d |"))
        row = next(r for r in rows if r["finding"] == "the deploy was slow")
        self.assertEqual(row["state"], "fixed")
        self.assertEqual(row["detail"], "a1b2c3d")

    def test_a_fixed_in_unit_records_the_unit(self) -> None:
        # the commit-OR-unit that fixed it; a unit id in a fixed disposition is a fix, not a filing
        rows = retro.dispositions_in(FULL.replace("| BG0125 |", "| fixed-in: US0375 |"))
        row = next(r for r in rows if r["finding"] == "the deploy was slow")
        self.assertEqual(row["state"], "fixed")
        self.assertEqual(row["detail"], "US0375")

    def test_fixed_is_distinct_from_filed_and_declined(self) -> None:
        # AC2: the gate (via validate) accepts it, and it is NOT counted as filed or declined
        self.write(FULL.replace("| BG0125 |", "| fixed-in: a1b2c3d |"))
        res = self.validate()
        self.assertTrue(res["ok"], res["errors"])
        self.assertEqual(res["fixed"], ["a1b2c3d"])
        self.assertEqual(res["filed"], [])                 # a fix is not a filing
        # FULL's other row is a genuine decline; the fixed row is not folded into it
        self.assertNotIn("the deploy was slow", res["declined"])

    def test_a_bare_fixed_without_a_reference_is_undecided(self) -> None:
        # 'fixed' alone is silence wearing a decision's clothes - the same rule as bare 'declined'
        rows = retro.dispositions_in(FULL.replace("| BG0125 |", "| fixed |"))
        row = next(r for r in rows if r["finding"] == "the deploy was slow")
        self.assertEqual(row["state"], "undecided")

    def test_a_fixed_placeholder_is_undecided(self) -> None:
        rows = retro.dispositions_in(FULL.replace("| BG0125 |", "| fixed-in: {{sha}} |"))
        row = next(r for r in rows if r["finding"] == "the deploy was slow")
        self.assertEqual(row["state"], "undecided")

    def test_the_close_counts_name_the_three_states_separately(self) -> None:
        # AC3: a sprint that repaired findings does not read as having declined them. Build an
        # Actions table with one of each dispositioned state and assert the tri-state counts.
        table = ("## Actions raised\n| Finding | Disposition |\n| --- | --- |\n"
                 "| a filed one | BG0125 |\n"
                 "| a fixed one | fixed-in: a1b2c3d |\n"
                 "| a fixed unit | fixed-in: US0375 |\n"
                 "| a declined one | declined: not worth it |\n")
        text = FULL.split("## Actions raised")[0] + table
        self.write(text)
        res = self.validate()
        self.assertTrue(res["ok"], res["errors"])
        self.assertEqual(len(res["filed"]), 1)
        self.assertEqual(len(res["fixed"]), 2)
        self.assertEqual(len(res["declined"]), 1)
        # and the human-facing dispose output names all three, so a fixed sprint is not read declined
        import contextlib
        import io
        buf = io.StringIO()

        class _Args:
            root = str(self.root)
            id = "RETRO9999"
            format = "text"
        with contextlib.redirect_stdout(buf):
            retro.cmd_dispose(_Args())
        out = buf.getvalue()
        self.assertIn("1 filed", out)
        self.assertIn("2 fixed in-sprint", out)
        self.assertIn("1 declined", out)



# ---------------------------------------------------------------------------
# Estimate vs actual: the loop only closes if an unmeasured unit says so.
# ---------------------------------------------------------------------------

BATCH_RETRO = """# RETRO-9000: a measured sprint

> **Date:** 2026-07-14
> **Batch:** BG0001, CR0001, CR0002
> **Goal:** close the loop

## Delivered
- BG0001 - fixed it
## What went well
- it was measured
## What was hard / what stalled
- nothing
## Lessons
- measure the units
## Actions raised
| Finding | Disposition |
| --- | --- |
| nothing to raise | declined: clean sprint |
"""

UNIT = """# {prefix}-{num}: a unit

> **Status:** Open
> **Severity:** Medium

## Summary
A unit of work.
"""


class AccuracyBase(unittest.TestCase):
    """A FIXTURE telemetry file, never the live one - a test that reads the project's own
    telemetry would pass or fail on what the project happened to do that day."""

    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        for d in ("retros", "bugs", "change-requests", ".local"):
            (self.root / "sdlc-studio" / d).mkdir(parents=True, exist_ok=True)
        (self.root / "sdlc-studio" / "retros" / "RETRO9000-t.md").write_text(
            BATCH_RETRO, encoding="utf-8")
        (self.root / "sdlc-studio" / "bugs" / "BG0001-a.md").write_text(
            UNIT.format(prefix="BG", num="0001"), encoding="utf-8")
        for n in ("0001", "0002"):
            (self.root / "sdlc-studio" / "change-requests" / f"CR{n}-a.md").write_text(
                UNIT.format(prefix="CR", num=n), encoding="utf-8")
        self.addCleanup(self.tmp.cleanup)

    #: The estimator that forecast these fixtures. A LITERAL, not sprint's live constants: a
    #: test that read the constants would move with them, which is the defect under test.
    CONSTANTS = {"BASE_TOKEN_BUDGET": 50_000, "TOKENS_PER_COGNITIVE": 600}
    EST = 50_000  # the forecast recorded for each fixture unit

    def telemetry(self, *records: dict) -> None:
        path = self.root / "sdlc-studio" / ".local" / "telemetry.jsonl"
        path.write_text("".join(json.dumps(r) + "\n" for r in records), encoding="utf-8")

    def forecast(self, *unit_ids: str, tokens: int | None = None,
                 points: dict[str, int] | None = None) -> None:
        """The plan-time forecast, as `sprint plan` records it. A unit without one is
        UNFORECAST and has no prediction to judge - which is a case in its own right.

        `points` is the SIZE the plan recorded. A unit with no recorded points is unsized, and
        nothing invents one for it from the artefact as it stands today."""
        import telemetry as tel
        tel.record_forecasts(str(self.root), [
            {"id": uid, "tokens": tokens if tokens is not None else self.EST,
             "points": (points or {}).get(uid),
             "seed": 0, "seed_source": "none", "constants": dict(self.CONSTANTS),
             "planned_at": "2026-07-14T09:00:00+00:00"} for uid in unit_ids])

    def accuracy(self) -> dict:
        return retro.accuracy(str(self.root), "RETRO9000")

    def unit(self, res: dict, uid: str) -> dict:
        return next(u for u in res["units"] if u["id"] == uid)


class VelocityTests(unittest.TestCase):
    """CR0273/US0175: points-per-elapsed-sprint velocity (ceremony included) as the PRIMARY read;
    points-per-worker-hour secondary; descriptive-only, and honest about a stale run-state."""

    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        for d in ("retros", "bugs", ".local"):
            (self.root / "sdlc-studio" / d).mkdir(parents=True, exist_ok=True)
        (self.root / "sdlc-studio" / "retros" / "RETRO9002-t.md").write_text(
            BATCH_RETRO.replace("BG0001, CR0001, CR0002", "BG0001, BG0002")
                       .replace("RETRO-9000", "RETRO-9002"), encoding="utf-8")
        for num, pts in (("0001", 3), ("0002", 5)):   # 8 delivered points
            (self.root / "sdlc-studio" / "bugs" / f"BG{num}-a.md").write_text(
                f"# BG{num}: a bug\n\n> **Status:** Fixed\n> **Severity:** Low\n"
                f"> **Points:** {pts}\n", encoding="utf-8")
        self.addCleanup(self.tmp.cleanup)

    def _run_state(self, batch, started, ended=None) -> None:
        import json
        st = {"schema": 1, "run_id": "r1", "started_at": started, "ended_at": ended,
              "outcome": None, "goal": None, "batch": batch}
        (self.root / "sdlc-studio" / ".local" / "run-state.json").write_text(json.dumps(st))

    def test_operator_supplied_elapsed_gives_primary_velocity(self) -> None:
        b = retro.accuracy(str(self.root), "RETRO9002", elapsed_hours=2.0)["batch"]
        self.assertEqual(b["delivered_points"], 8)
        self.assertEqual(b["points_per_elapsed_hour"], 4.0)      # 8 / 2h
        self.assertEqual(b["elapsed_source"], "supplied")

    def test_no_elapsed_and_no_matching_run_state_is_unmeasured(self) -> None:
        b = retro.accuracy(str(self.root), "RETRO9002")["batch"]
        self.assertIsNone(b["points_per_elapsed_hour"])
        self.assertIsNone(b["sprint_elapsed_hours"])
        self.assertEqual(b["delivered_points"], 8)               # points known regardless

    def test_stale_run_state_for_a_different_batch_is_ignored(self) -> None:
        # the confounding CR0273 warns about: an old run left open, whose batch is not this sprint's
        self._run_state(["US9999"], "2020-01-01T00:00:00Z")
        b = retro.accuracy(str(self.root), "RETRO9002")["batch"]
        self.assertIsNone(b["points_per_elapsed_hour"])          # not this sprint's elapsed

    def test_matching_run_state_supplies_elapsed(self) -> None:
        self._run_state(["BG0001", "BG0002"], "2026-07-16T00:00:00Z", "2026-07-16T02:00:00Z")
        b = retro.accuracy(str(self.root), "RETRO9002")["batch"]
        self.assertEqual(b["elapsed_source"], "run-state")
        self.assertEqual(b["sprint_elapsed_hours"], 2.0)
        self.assertEqual(b["points_per_elapsed_hour"], 4.0)

    def test_worker_hours_secondary_from_wall_time(self) -> None:
        import telemetry as tel
        tel.record(str(self.root), {"id": "BG0001", "type": "bug", "wall_time_s": 3600, "model": "m"})
        tel.record(str(self.root), {"id": "BG0002", "type": "bug", "wall_time_s": 3600, "model": "m"})
        b = retro.accuracy(str(self.root), "RETRO9002")["batch"]
        self.assertEqual(b["worker_hours"], 2.0)                 # 7200s
        self.assertEqual(b["points_per_worker_hour"], 4.0)       # 8 / 2h

    def test_worker_hours_unmeasured_without_telemetry(self) -> None:
        b = retro.accuracy(str(self.root), "RETRO9002")["batch"]
        self.assertIsNone(b["worker_hours"])
        self.assertIsNone(b["points_per_worker_hour"])

    def test_open_run_state_no_ended_at_is_unmeasured(self) -> None:
        # MINOR-2: an OPEN run (no ended_at) matching this batch must NOT report now-started as
        # clean elapsed - that would count operator-away gaps as sprint time.
        self._run_state(["BG0001", "BG0002"], "2026-07-16T00:00:00Z", ended=None)
        b = retro.accuracy(str(self.root), "RETRO9002")["batch"]
        self.assertIsNone(b["points_per_elapsed_hour"])
        self.assertIsNone(b["sprint_elapsed_hours"])

    def test_explicit_supplied_elapsed_wins_over_run_state(self) -> None:
        # BG0158: an explicit --elapsed-hours is an operator OVERRIDE and wins outright; a matched
        # run-state must never silently override the figure the operator supplied.
        self._run_state(["BG0001", "BG0002"], "2026-07-16T00:00:00Z", "2026-07-16T04:00:00Z")
        b = retro.accuracy(str(self.root), "RETRO9002", elapsed_hours=1.0)["batch"]
        self.assertEqual(b["elapsed_source"], "supplied")    # the operator's override wins
        self.assertEqual(b["sprint_elapsed_hours"], 1.0)

    def test_carried_over_single_unit_run_state_does_not_match(self) -> None:
        # BG0158: run-state batches are CUMULATIVE, so a previous runner sprint's closed run-state
        # can share ONE carried-over (failed-then-redelivered) unit with this sprint. A one-unit
        # intersection must NOT lend that old run's full elapsed - the exact 43h confounder the
        # US0175 check was meant to prevent but only tested against a fully-disjoint batch.
        self._run_state(["OLD1", "OLD2", "OLD3", "BG0001"],
                        "2020-01-01T00:00:00Z", "2020-01-01T09:00:00Z")
        b = retro.accuracy(str(self.root), "RETRO9002")["batch"]
        self.assertIsNone(b["points_per_elapsed_hour"])
        self.assertIsNone(b["sprint_elapsed_hours"])
        self.assertIsNone(b["elapsed_source"])

    def test_cumulative_run_state_covering_all_units_still_matches(self) -> None:
        # The strengthened match must still accept a cumulative run-state that COVERS this sprint's
        # units (the common case: the current run's own state carries earlier ids too).
        self._run_state(["OLDER", "BG0001", "BG0002"],
                        "2026-07-16T00:00:00Z", "2026-07-16T02:00:00Z")
        b = retro.accuracy(str(self.root), "RETRO9002")["batch"]
        self.assertEqual(b["elapsed_source"], "run-state")
        self.assertEqual(b["sprint_elapsed_hours"], 2.0)


class AttemptsReconcileTests(AccuracyBase):
    """MAJOR-3: an attempts-only record (an escalation, no flat tokens) must read MEASURED in the
    estimate-vs-actual ratio with the SUMMED tokens - the same tokens the spend report prices - not
    UNMEASURED-here-but-priced-there."""

    def test_attempts_only_unit_is_measured_with_summed_tokens(self) -> None:
        import telemetry as tel
        self.forecast("BG0001", tokens=300000, points={"BG0001": 3})
        # the fixture BG0001 has a real Points via UNIT template; record an attempts-only actual
        tel.record(str(self.root), {"id": "BG0001", "type": "bug",
                                    "attempts": [{"model": "claude-haiku-4-5", "tokens": 50000},
                                                 {"model": "claude-opus-4-8", "tokens": 200000}]})
        u = next(u for u in retro.accuracy(str(self.root), "RETRO9000")["units"] if u["id"] == "BG0001")
        self.assertEqual(u["state"], "measured")
        self.assertEqual(u["actual_tokens"], 250000)     # summed, matching unit_cost
        # BG0165: a unit delivered across TWO models is itself mixed - its tokens cannot be booked
        # to one model's rate. It is labelled MODEL_MIXED, not the last attempt's model (which
        # would have let the escalation hide as a single-model batch and pool the haiku tokens).
        self.assertEqual(u["model"], retro.MODEL_MIXED)
        self.assertEqual(u["unit_models"], ["claude-haiku-4-5", "claude-opus-4-8"])


class SprintTokenActualTests(unittest.TestCase):
    """CR0278 / US0161: an interactive sprint (no per-unit telemetry) still gets a real
    tokens-per-point when the harness-tracked sprint total is supplied via `--tokens`."""

    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        (self.root / "sdlc-studio" / "retros").mkdir(parents=True)
        (self.root / "sdlc-studio" / "bugs").mkdir(parents=True)
        (self.root / "sdlc-studio" / "retros" / "RETRO9001-t.md").write_text(
            BATCH_RETRO.replace("BG0001, CR0001, CR0002", "BG0001, BG0002")
                       .replace("RETRO-9000", "RETRO-9001"), encoding="utf-8")
        # two delivered bugs carrying real Points (3 + 5 = 8), and NO telemetry (interactive)
        for num, pts in (("0001", 3), ("0002", 5)):
            (self.root / "sdlc-studio" / "bugs" / f"BG{num}-a.md").write_text(
                f"# BG{num}: a bug\n\n> **Status:** Fixed\n> **Severity:** Low\n"
                f"> **Points:** {pts}\n", encoding="utf-8")
        self.addCleanup(self.tmp.cleanup)

    def test_sprint_tokens_gives_a_real_rate_over_delivered_points(self) -> None:
        res = retro.accuracy(str(self.root), "RETRO9001", sprint_tokens=800_000)
        b = res["batch"]
        self.assertEqual(b["delivered_points"], 8)                 # 3 + 5, read from artefacts
        self.assertEqual(b["sprint_actual_tokens"], 800_000)
        self.assertEqual(b["sprint_tokens_per_point"], 100_000)    # 800k / 8
        # per-unit stays honestly UNMEASURED (no telemetry) - the sprint figure is batch-level
        self.assertEqual(res["n_measured"], 0)

    def test_no_tokens_no_sprint_rate(self) -> None:
        b = retro.accuracy(str(self.root), "RETRO9001")["batch"]
        self.assertIsNone(b["sprint_actual_tokens"])
        self.assertIsNone(b["sprint_tokens_per_point"])
        self.assertEqual(b["delivered_points"], 8)                 # points known even without tokens

    def test_non_delivered_units_are_not_counted(self) -> None:
        # a batch unit that slipped (still In Progress) must NOT inflate the delivered points -
        # the over-claim a sprint about honest measurement must not make.
        (self.root / "sdlc-studio" / "bugs" / "BG0003-c.md").write_text(
            "# BG0003: slipped\n\n> **Status:** In Progress\n> **Severity:** Low\n"
            "> **Points:** 8\n", encoding="utf-8")
        (self.root / "sdlc-studio" / "retros" / "RETRO9001-t.md").write_text(
            BATCH_RETRO.replace("BG0001, CR0001, CR0002", "BG0001, BG0002, BG0003")
                       .replace("RETRO-9000", "RETRO-9001"), encoding="utf-8")
        b = retro.accuracy(str(self.root), "RETRO9001", sprint_tokens=800_000)["batch"]
        self.assertEqual(b["delivered_points"], 8)         # 3 + 5, NOT + 8 (BG0003 not delivered)
        self.assertEqual(b["sprint_tokens_per_point"], 100_000)

    def test_tokens_supplied_but_no_pointed_units_notes_it(self) -> None:
        import argparse
        # a batch of an epic (no Points) with tokens supplied - no denominator, must say so
        (self.root / "sdlc-studio" / "epics").mkdir(exist_ok=True)
        (self.root / "sdlc-studio" / "epics" / "EP0001-e.md").write_text(
            "# EP0001: e\n\n> **Status:** Done\n> **Size:** M\n", encoding="utf-8")
        (self.root / "sdlc-studio" / "retros" / "RETRO9001-t.md").write_text(
            BATCH_RETRO.replace("BG0001, CR0001, CR0002", "EP0001")
                       .replace("RETRO-9000", "RETRO-9001"), encoding="utf-8")
        args = argparse.Namespace(root=str(self.root), id="RETRO9001", tokens=900_000,
                                  write=False, format="text")
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            retro.cmd_accuracy(args)
        self.assertIn("no rate", buf.getvalue())

    def test_printed_report_shows_the_sprint_rate(self) -> None:
        import argparse
        args = argparse.Namespace(root=str(self.root), id="RETRO9001", tokens=800_000,
                                  write=False, format="text")
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            retro.cmd_accuracy(args)
        out = buf.getvalue()
        self.assertIn("Sprint tokens/point: 100,000", out)
        self.assertIn("not UNMEASURED", out)


class TheBatchIsMeasuredAgainstThePlan(AccuracyBase):
    def test_the_batch_field_names_the_units(self) -> None:
        self.assertEqual(retro.batch_ids(BATCH_RETRO), ["BG0001", "CR0001", "CR0002"])

    def test_an_unfilled_batch_placeholder_names_nothing(self) -> None:
        self.assertEqual(retro.batch_ids("> **Batch:** {{batch}}\n"), [])

    def test_parenthetical_provenance_is_not_read_as_units(self) -> None:
        # BG0181: the batch line names delivery units, then a `(EPxxxx-EPyyyy, from CR.../RFC...)`
        # provenance parenthetical. Only the ids BEFORE the parenthetical are delivery units;
        # the epic/CR/RFC mentions inside it are provenance noise that padded UNFORECAST.
        line = ("> **Batch:** US0193, US0194 (EP0063-EP0070, from "
                "CR0314/0323; RFC0043 all three slices + RFC0044 build)\n")
        self.assertEqual(retro.batch_ids(line), ["US0193", "US0194"])

    def test_delivery_units_after_a_mid_line_parenthetical_are_kept(self) -> None:
        # BG0181 regression guard: a Batch line carries INLINE provenance parentheticals with
        # delivery units after them - `BG0045, BG0046, CR0132 (absorbing CR0139), CR0133, ...`.
        # Truncating at the first `(` silently dropped every unit after it (a worse failure than
        # the over-reporting BG0181 fixed). Each `(...)` must be stripped in place, not the line
        # truncated: the provenance ids inside are dropped, the delivery units around them kept.
        line = ("> **Batch:** BG0045, BG0046, CR0132 (absorbing CR0139), CR0133, "
                "CR0135, CR0136, CR0138, CR0134 (RFC-first)\n")
        self.assertEqual(retro.batch_ids(line),
                         ["BG0045", "BG0046", "CR0132", "CR0133", "CR0135",
                          "CR0136", "CR0138", "CR0134"])

    def test_escalated_unit_marks_the_batch_mixed_and_is_not_pooled(self) -> None:
        # BG0165: a per-attempt record whose attempts span more than one model (a haiku->opus
        # escalation) is ITSELF a mixed-model unit. accuracy summed its tokens across the models
        # but labelled it with only the LAST model, so the mixed-model guard saw a single-model
        # 'opus' batch: mixed stayed False, the pooled ratio the guard exists to refuse WAS
        # computed, and by_model booked the haiku tokens into opus's calibration row.
        self.forecast("BG0001", tokens=100_000, points={"BG0001": 2})
        self.telemetry({"id": "BG0001", "type": "bug",
                        "attempts": [{"model": "haiku", "tokens": 40_000},
                                     {"model": "opus", "tokens": 60_000}]})
        res = self.accuracy()
        self.assertTrue(res["mixed_models"], "an escalated unit makes the batch mixed")
        self.assertIsNone(res["batch"]["ratio"], "the pooled ratio must be refused")
        self.assertTrue(res["batch"]["refused"])
        self.assertEqual(sorted(res["models"]), ["haiku", "opus"])
        # the haiku tokens are NOT booked into an opus per-model row
        self.assertNotIn("opus", res["by_model"])
        self.assertEqual(self.unit(res, "BG0001")["actual_tokens"], 100_000)  # cost still summed

    def test_per_unit_ratio_is_estimate_over_actual(self) -> None:
        """The estimate is the forecast the PLAN recorded, read back verbatim."""
        self.forecast("BG0001", "CR0001", "CR0002")
        self.telemetry(
            {"id": "BG0001", "type": "bug", "tokens": 50_000, "wall_time_s": 100},
            {"id": "CR0001", "type": "cr", "tokens": 25_000, "wall_time_s": 50},
            {"id": "CR0002", "type": "cr", "tokens": 100_000, "wall_time_s": 250},
        )
        res = self.accuracy()
        est = self.EST
        self.assertEqual(self.unit(res, "BG0001")["estimate"], est)
        self.assertEqual(self.unit(res, "BG0001")["ratio"], round(est / 50_000, 2))
        self.assertEqual(self.unit(res, "CR0001")["ratio"], round(est / 25_000, 2))
        self.assertEqual(self.unit(res, "CR0002")["ratio"], round(est / 100_000, 2))
        self.assertEqual(self.unit(res, "BG0001")["wall_time_s"], 100)

    def test_batch_ratio_is_the_summed_estimate_over_the_summed_actual(self) -> None:
        self.forecast("BG0001", "CR0001", "CR0002")
        self.telemetry(
            {"id": "BG0001", "type": "bug", "tokens": 50_000, "wall_time_s": 100},
            {"id": "CR0001", "type": "cr", "tokens": 25_000, "wall_time_s": 50},
            {"id": "CR0002", "type": "cr", "tokens": 100_000, "wall_time_s": 250},
        )
        res = self.accuracy()
        self.assertEqual(res["batch"]["estimate"], 3 * self.EST)
        self.assertEqual(res["batch"]["actual_tokens"], 175_000)
        self.assertEqual(res["batch"]["ratio"], round(3 * self.EST / 175_000, 2))
        self.assertEqual(res["batch"]["wall_time_s"], 400)
        self.assertEqual((res["n_measured"], res["n_unmeasured"]), (3, 0))
        self.assertEqual(res["n_forecast"], 3)

    def test_a_later_bare_close_record_does_not_erase_the_measurement(self) -> None:
        """The loop appends a bare `{id, type}` record on close. Reading the LAST record
        wholesale would throw away the tokens the run actually reported."""
        self.forecast("BG0001")
        self.telemetry(
            {"id": "BG0001", "type": "bug", "tokens": 50_000, "wall_time_s": 100},
            {"id": "BG0001", "type": "bug"},
        )
        self.assertEqual(self.unit(self.accuracy(), "BG0001")["actual_tokens"], 50_000)


class SilenceIsNotAMeasurement(AccuracyBase):
    """The load-bearing case. A unit with no telemetry must be reported UNMEASURED - never
    dropped from the list, never folded into the ratio. A silent skip lets a batch of three
    units with one measurement report as a fully measured, accurate sprint."""

    def setUp(self) -> None:
        super().setUp()
        # Every unit WAS forecast at plan time. What varies here is whether it was measured.
        self.forecast("BG0001", "CR0001", "CR0002")

    def test_a_unit_with_no_telemetry_is_reported_unmeasured(self) -> None:
        self.telemetry({"id": "BG0001", "type": "bug", "tokens": 50_000})
        res = self.accuracy()
        self.assertEqual(res["n_units"], 3, "an unmeasured unit must not vanish from the batch")
        self.assertEqual(res["n_measured"], 1)
        self.assertEqual(res["n_unmeasured"], 2)
        self.assertEqual(res["unmeasured"], ["CR0001", "CR0002"])
        for uid in ("CR0001", "CR0002"):
            u = self.unit(res, uid)
            self.assertEqual(u["state"], "unmeasured")
            self.assertIsNone(u["ratio"])
            self.assertIsNone(u["actual_tokens"])
            self.assertTrue(u["reason"])

    def test_an_unmeasured_unit_is_excluded_from_the_batch_ratio(self) -> None:
        """Not counted as accurate, and not counted as a miss either: its estimate must not
        land in the numerator with nothing under it."""
        self.telemetry({"id": "BG0001", "type": "bug", "tokens": 50_000})
        res = self.accuracy()
        self.assertEqual(res["batch"]["estimate"], self.EST,
                         "the unmeasured units' estimates must stay out of the ratio")
        self.assertEqual(res["batch"]["actual_tokens"], 50_000)

    def test_a_record_with_no_token_value_is_not_a_measurement(self) -> None:
        """330 telemetry records exist with wall-clock and no tokens. A record is not a token
        measurement just because it exists."""
        self.telemetry({"id": "BG0001", "type": "bug", "wall_time_s": 100})
        u = self.unit(self.accuracy(), "BG0001")
        self.assertEqual(u["state"], "unmeasured")

    def test_a_wholly_unmeasured_batch_reports_no_ratio(self) -> None:
        self.telemetry()
        res = self.accuracy()
        self.assertEqual(res["n_measured"], 0)
        self.assertIsNone(res["batch"]["ratio"], "zero measurements must not report an accuracy")

    def test_the_written_block_says_unmeasured_out_loud(self) -> None:
        self.telemetry({"id": "BG0001", "type": "bug", "tokens": 50_000})
        block = retro.accuracy_block(self.accuracy())
        self.assertIn("UNMEASURED", block)
        self.assertIn("1 of 3 unit(s) measured", block)


class TheRetroCarriesTheReport(AccuracyBase):
    def setUp(self) -> None:
        super().setUp()
        self.forecast("BG0001", "CR0001", "CR0002")

    def test_write_inserts_the_section_and_is_idempotent(self) -> None:
        self.telemetry({"id": "BG0001", "type": "bug", "tokens": 50_000})
        res = self.accuracy()
        path = retro.write_accuracy(str(self.root), res)
        first = path.read_text(encoding="utf-8")
        self.assertIn("## Estimate vs actual", first)
        self.assertIn("| BG0001 |", first)
        self.assertIn("## Actions raised", first, "the rest of the retro must survive")
        retro.write_accuracy(str(self.root), retro.accuracy(str(self.root), "RETRO9000"))
        second = path.read_text(encoding="utf-8")
        self.assertEqual(first.count(retro.ACCURACY_BEGIN), 1)
        self.assertEqual(second.count(retro.ACCURACY_BEGIN), 1, "a refresh must not duplicate")

    def test_a_refresh_keeps_the_authors_prose(self) -> None:
        """The section holds the human's reading of the numbers. A tool that ate the analysis
        on every refresh would teach people not to run it."""
        self.telemetry({"id": "BG0001", "type": "bug", "tokens": 50_000})
        retro.write_accuracy(str(self.root), self.accuracy())
        path = self.root / "sdlc-studio" / "retros" / "RETRO9000-t.md"
        path.write_text(path.read_text(encoding="utf-8").replace(
            retro.ACCURACY_END, retro.ACCURACY_END + "\n\n- the estimator is too generous\n"),
            encoding="utf-8")
        retro.write_accuracy(str(self.root), retro.accuracy(str(self.root), "RETRO9000"))
        self.assertIn("- the estimator is too generous", path.read_text(encoding="utf-8"))

    def test_validate_still_passes_a_retro_carrying_the_new_section(self) -> None:
        """The new section is not a required one: adding it must not fail every retro that
        predates it, and carrying it must not fail the gate."""
        self.telemetry({"id": "BG0001", "type": "bug", "tokens": 50_000})
        retro.write_accuracy(str(self.root), self.accuracy())
        self.assertTrue(retro.validate(str(self.root), "RETRO9000")["ok"])


class TheVelocityHistoryAccumulates(AccuracyBase):
    """The history the next plan reads. One row per sprint, keyed by retro id."""

    def setUp(self) -> None:
        super().setUp()
        self.forecast("BG0001", "CR0001", "CR0002")

    def test_a_row_is_appended_and_read_back(self) -> None:
        self.telemetry({"id": "BG0001", "type": "bug", "tokens": 50_000, "wall_time_s": 100})
        retro.record_velocity(str(self.root), self.accuracy())
        hist = retro.velocity_history(str(self.root))
        self.assertEqual(len(hist), 1)
        row = hist[0]
        self.assertEqual(row["id"], "RETRO9000")
        self.assertEqual(row["date"], "2026-07-14")
        self.assertEqual((row["units"], row["measured"]), (3, 1))
        # BG0249: the WHOLE plan's forecast - all three units were forecast at plan time, and
        # the column is a record of the prediction, not of the part that was later measured.
        # The ratio below still judges only the one rated unit.
        self.assertEqual(row["estimate"], 3 * self.EST)
        self.assertEqual(row["actual_tokens"], 50_000)
        self.assertEqual(row["ratio"], 1.0)

    def test_the_row_records_the_constants_that_produced_the_forecast(self) -> None:
        """Without them the row cannot say WHICH estimator its ratio judges, and a reader is
        left to assume it was the one in force - which is how training error gets quoted as
        validation."""
        self.telemetry({"id": "BG0001", "type": "bug", "tokens": 50_000})
        retro.record_velocity(str(self.root), self.accuracy())
        row = retro.velocity_history(str(self.root))[0]
        self.assertEqual(row["constants"], self.CONSTANTS)
        self.assertEqual(row["forecast"], 3, "the coverage of the ESTIMATE side is recorded too")

    def test_re_running_a_sprint_corrects_its_row_rather_than_duplicating_it(self) -> None:
        self.telemetry({"id": "BG0001", "type": "bug", "tokens": 50_000})
        retro.record_velocity(str(self.root), self.accuracy())
        self.telemetry(
            {"id": "BG0001", "type": "bug", "tokens": 50_000},
            {"id": "CR0001", "type": "cr", "tokens": 50_000},
        )
        retro.record_velocity(str(self.root), self.accuracy())
        hist = retro.velocity_history(str(self.root))
        self.assertEqual(len(hist), 1, "a sprint must not be counted twice")
        self.assertEqual(hist[0]["measured"], 2)

    def test_two_sprints_accumulate(self) -> None:
        self.telemetry({"id": "BG0001", "type": "bug", "tokens": 50_000})
        retro.record_velocity(str(self.root), self.accuracy())
        other = BATCH_RETRO.replace("RETRO-9000", "RETRO-9001")
        (self.root / "sdlc-studio" / "retros" / "RETRO9001-t.md").write_text(
            other, encoding="utf-8")
        retro.record_velocity(str(self.root), retro.accuracy(str(self.root), "RETRO9001"))
        self.assertEqual([r["id"] for r in retro.velocity_history(str(self.root))],
                         ["RETRO9000", "RETRO9001"])

    def test_no_history_yet_is_an_empty_list_not_a_crash(self) -> None:
        self.assertEqual(retro.velocity_history(str(self.root)), [])


# ---------------------------------------------------------------------------
# VELOCITY IS MEASURED IN POINTS, and the rate is DERIVED from that history.
# ---------------------------------------------------------------------------
# The load-bearing pair. A rate that is written down as a constant decays into an article of
# faith the moment the project changes; this one is a QUOTIENT of two things the history
# records, so it is re-measured every sprint and cannot drift away from the evidence.

class TheVelocityRowRecordsDeliveredPoints(unittest.TestCase):
    """BG0218: points-per-sprint is the PRIMARY series the velocity record exists to hold.
    A unit built before its run was opened has no plan-time forecast, but its artefact
    carries Points - the points series must not inherit the ratio columns' forecast gate."""

    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        for d in ("retros", "bugs", ".local"):
            (self.root / "sdlc-studio" / d).mkdir(parents=True, exist_ok=True)
        (self.root / "sdlc-studio" / "retros" / "RETRO9002-t.md").write_text(
            BATCH_RETRO.replace("BG0001, CR0001, CR0002", "BG0001, BG0002")
                       .replace("RETRO-9000", "RETRO-9002"), encoding="utf-8")
        for num, pts in (("0001", 3), ("0002", 5)):   # 8 delivered points, NO forecast
            (self.root / "sdlc-studio" / "bugs" / f"BG{num}-a.md").write_text(
                f"# BG{num}: a bug\n\n> **Status:** Fixed\n> **Severity:** Low\n"
                f"> **Points:** {pts}\n", encoding="utf-8")
        self.addCleanup(self.tmp.cleanup)

    def test_unforecast_but_sized_sprint_records_its_point_total(self) -> None:
        res = retro.accuracy(str(self.root), "RETRO9002")
        retro.record_velocity(str(self.root), res)
        row = retro.velocity_history(str(self.root))[0]
        self.assertEqual(row["points"], 8, "delivered points, read from the artefacts")
        self.assertIsNone(row["ratio"], "the ratio columns keep their forecast gate")
        self.assertFalse(row["estimate"], "no plan-time estimate is invented")

    def test_an_unforecast_sprint_contributes_points_but_never_a_rate(self) -> None:
        retro.record_velocity(str(self.root), retro.accuracy(str(self.root), "RETRO9002"))
        rate = retro.measured_rate(str(self.root))
        self.assertIsNone(rate["tokens_per_point"], "no measured tokens, no rate")
        self.assertEqual(rate["by_model"], {})


class InteractiveSprintFixture(unittest.TestCase):
    """One interactive-sprint workspace (RETRO9002, 8 delivered points, no per-unit telemetry)
    and a CLI runner over it. Carries no tests of its own; the classes below share it."""

    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        for d in ("retros", "bugs", ".local"):
            (self.root / "sdlc-studio" / d).mkdir(parents=True, exist_ok=True)
        (self.root / "sdlc-studio" / "retros" / "RETRO9002-t.md").write_text(
            BATCH_RETRO.replace("BG0001, CR0001, CR0002", "BG0001, BG0002")
                       .replace("RETRO-9000", "RETRO-9002"), encoding="utf-8")
        for num, pts in (("0001", 3), ("0002", 5)):   # 8 delivered points, interactive sprint
            (self.root / "sdlc-studio" / "bugs" / f"BG{num}-a.md").write_text(
                f"# BG{num}: a bug\n\n> **Status:** Fixed\n> **Severity:** Low\n"
                f"> **Points:** {pts}\n", encoding="utf-8")
        self.transcripts = self.root / "transcripts"
        self.transcripts.mkdir()
        # The harness transcript location, for the whole test: `run_state.open_run` reads the
        # session meter to stamp its baseline, so a direct call needs it too, not only `_capture`.
        env = mock.patch.dict(os.environ, {"SDLC_STUDIO_TRANSCRIPTS": str(self.transcripts)})
        env.start()
        self.addCleanup(env.stop)
        self.addCleanup(self.tmp.cleanup)

    def _session(self, name: str, *usages: dict) -> Path:
        p = self.transcripts / name
        lines = ['{"type": "meta", "no_usage": true}']
        lines += [json.dumps({"message": {"usage": u}}) for u in usages]
        p.write_text("".join(ln + "\n" for ln in lines), encoding="utf-8")
        return p

    def _append(self, name: str, *usages: dict) -> Path:
        """More spend on an EXISTING session file - the harness meter running on within one
        session, which is the shape BG0236 mis-attributed."""
        p = self.transcripts / name
        with p.open("a", encoding="utf-8") as fh:
            for u in usages:
                fh.write(json.dumps({"message": {"usage": u}}) + "\n")
        return p

    def _open_run(self, *batch: str) -> dict:
        """Open a run the way `sprint plan --write` does, so it carries a token baseline."""
        return run_state.open_run(str(self.root), batch=list(batch) or ["BG0001", "BG0002"],
                                  goal="a goal")

    def _capture(self, *argv: str) -> str:
        import contextlib
        import io
        buf = io.StringIO()
        with mock.patch.dict(os.environ,
                             {"SDLC_STUDIO_TRANSCRIPTS": str(self.transcripts)}), \
                mock.patch.object(sys, "argv",
                                  ["retro.py", "--root", str(self.root), *argv]), \
                contextlib.redirect_stdout(buf):
            rc = retro.main()
        self.assertEqual(rc, 0, buf.getvalue())
        return buf.getvalue()


class HarnessTokenCapture(InteractiveSprintFixture):
    """US0279 (CR0350): the close captures the harness-tracked token total itself, or states
    plainly why it could not. Five consecutive retros carried 'not-yet-captured' because the
    number was measurable and nothing supplied it."""

    def test_harness_tokens_sums_usage_excluding_cache_reads(self) -> None:
        self._session("s1.jsonl",
                      {"input_tokens": 1_000, "output_tokens": 2_000,
                       "cache_creation_input_tokens": 3_000,
                       "cache_read_input_tokens": 900_000},
                      {"input_tokens": 500, "output_tokens": 1_500})
        cap = retro.harness_tokens(str(self.root), transcripts_dir=self.transcripts)
        self.assertEqual(cap["tokens"], 8_000)   # cache reads never counted
        self.assertIn("cache reads excluded", cap["basis"])
        self.assertTrue(cap["source"].endswith("s1.jsonl"))

    def test_harness_tokens_states_why_when_no_transcript(self) -> None:
        # both empty-handed branches: no directory at all, and a directory with no session
        # file - each must return the structured no-tokens shape with its own reason, never
        # a bare None a caller would crash on (a mutation survivor pinned this)
        cap = retro.harness_tokens(str(self.root), transcripts_dir=self.root / "nope")
        self.assertIsNone(cap["tokens"])
        self.assertTrue(cap["reason"])
        cap = retro.harness_tokens(str(self.root), transcripts_dir=self.transcripts)
        self.assertIsNone(cap["tokens"])          # dir exists, holds no *.jsonl
        self.assertIn("jsonl", cap["reason"])

    def test_velocity_row_records_interactive_token_actual(self) -> None:
        self._session("s1.jsonl", {"input_tokens": 60_000})   # the meter before the run opens
        self._open_run()
        self._append("s1.jsonl", {"input_tokens": 300_000, "output_tokens": 100_000,
                                  "cache_creation_input_tokens": 400_000,
                                  "cache_read_input_tokens": 9_000_000})
        out = self._capture("accuracy", "--id", "RETRO9002", "--write",
                            "--tokens-from-harness")
        self.assertIn("token actual captured", out)
        row = retro.velocity_history(str(self.root))[0]
        self.assertEqual(row["actual_tokens"], 800_000)   # the sprint-level actual, recorded
        self.assertEqual(row["points"], 8)
        # D0256: with no single-model row at all, the unrecorded-model row is measured
        rate = retro.measured_rate(str(self.root))
        self.assertEqual(rate["tokens_per_point"], 100_000)   # est-vs-actual can now close
        self.assertEqual((rate["sprints"], rate["skipped"]), ([row["id"]], []))

    def test_recorded_actual_survives_a_plain_rerun_without_flags(self) -> None:
        # round-1 MAJOR: the guard lived only inside --tokens-from-harness, so the plain
        # `accuracy --write` re-read - the exact workflow the flag's help directs users to -
        # re-upserted the row with the per-unit sum (0 interactive) over the recorded actual
        self._session("s1.jsonl", {"input_tokens": 60_000})
        self._open_run()
        self._append("s1.jsonl", {"input_tokens": 800_000})
        self._capture("accuracy", "--id", "RETRO9002", "--write", "--tokens-from-harness")
        self._capture("accuracy", "--id", "RETRO9002", "--write")   # no flags at all
        self.assertEqual(retro.velocity_history(str(self.root))[0]["actual_tokens"], 800_000,
                         "a rewrite must never replace a recorded number with its absence")

    def test_recorded_actual_survives_a_later_session(self) -> None:
        # a re-run in ANOTHER session must not re-stamp the sprint with that session's total
        self._session("s1.jsonl", {"input_tokens": 60_000})
        self._open_run()
        self._append("s1.jsonl", {"input_tokens": 800_000})
        self._capture("accuracy", "--id", "RETRO9002", "--write", "--tokens-from-harness")
        later = self._session("s2.jsonl", {"input_tokens": 50_000})
        os.utime(later, (later.stat().st_mtime + 60, later.stat().st_mtime + 60))
        out = self._capture("accuracy", "--id", "RETRO9002", "--write",
                            "--tokens-from-harness")
        self.assertIn("already recorded", out)
        self.assertEqual(retro.velocity_history(str(self.root))[0]["actual_tokens"], 800_000)
        # an EXPLICIT --tokens stays the operator override and wins outright
        self._capture("accuracy", "--id", "RETRO9002", "--write", "--tokens", "900000")
        self.assertEqual(retro.velocity_history(str(self.root))[0]["actual_tokens"], 900_000)

    def test_explicit_tokens_zero_clears_a_recorded_actual(self) -> None:
        # BG0224: zero is falsy, so the preservation guard read the operator's documented
        # override as absence and kept the wrong number. Supplied-ness is the sentinel, not
        # truthiness: an explicit 0 says "there is no actual for this sprint", and the cell
        # must end up empty rather than still quoting the figure being retracted.
        self._capture("accuracy", "--id", "RETRO9002", "--write", "--tokens", "800000")
        self.assertEqual(retro.velocity_history(str(self.root))[0]["actual_tokens"], 800_000)
        self._capture("accuracy", "--id", "RETRO9002", "--write", "--tokens", "0")
        self.assertIsNone(retro.velocity_history(str(self.root))[0]["actual_tokens"],
                          "an explicit --tokens 0 must clear the recorded actual")

    def test_absent_tokens_preserves_the_recorded_actual(self) -> None:
        # BG0224's other half, and the property the guard exists for (L-0156): with no
        # --tokens at all, the upsert REUSES the recorded value. Both halves are pinned, so
        # a fix that clears on every re-run fails here rather than shipping.
        self._capture("accuracy", "--id", "RETRO9002", "--write", "--tokens", "800000")
        self._capture("accuracy", "--id", "RETRO9002", "--write")
        self.assertEqual(retro.velocity_history(str(self.root))[0]["actual_tokens"], 800_000,
                         "an absent --tokens is not an instruction to forget the actual")


class AccuracyReusedActualTests(InteractiveSprintFixture):
    """BG1826: a rewrite that reuses the recorded actual keeps the priced cost the retro states."""

    def _priced_section(self) -> str:
        text = (self.root / "sdlc-studio" / "retros" / "RETRO9002-t.md").read_text("utf-8")
        start = text.index("**Priced cost:")
        return text[start:text.index("\n\n", text.index("\n- ", start))]

    def test_rewrite_keeps_the_stated_priced_lines(self) -> None:
        self._session("s1.jsonl", {"input_tokens": 60_000})
        self._open_run()
        self._append("s1.jsonl", {"input_tokens": 300_000, "output_tokens": 100_000})
        self._capture("accuracy", "--id", "RETRO9002", "--write", "--tokens-from-harness")
        stated = self._priced_section()
        self.assertNotIn("Priced cost: not stated", stated)
        self.assertIn("\n- ", stated)
        self._capture("accuracy", "--id", "RETRO9002", "--write", "--tokens-from-harness")
        self.assertEqual(self._priced_section(), stated)
        retro_text = (self.root / "sdlc-studio" / "retros" / "RETRO9002-t.md").read_text("utf-8")
        self.assertNotIn("Priced cost: not stated", retro_text)

    def test_a_retro_stating_no_priced_cost_still_says_not_stated(self) -> None:
        block = "**Priced cost: not stated.** reused"
        self.assertEqual(retro._keep_stated_priced("no priced block here", block), block)


class HarnessCaptureReportsModel(InteractiveSprintFixture):
    """US0376: the harness capture reports which model(s) the transcript names, mixed as mixed,
    and the interactive close writes it to the velocity row's Model cell - so `measured_rate`
    books the sprint in the (project, model) cell instead of the unrecorded-model bucket."""

    def _session_models(self, name: str, *records: tuple[dict, str | None]) -> Path:
        """A transcript whose usage records also carry a model. Each record is (usage, model)."""
        p = self.transcripts / name
        lines = ['{"type": "meta", "no_usage": true}']
        for usage, model in records:
            msg = {"usage": usage}
            if model is not None:
                msg["model"] = model
            lines.append(json.dumps({"message": msg}))
        p.write_text("".join(ln + "\n" for ln in lines), encoding="utf-8")
        return p

    def test_single_model_returned(self) -> None:
        # AC1: all usage records name one model - the capture carries that id with the total.
        self._session_models("s1.jsonl",
                             ({"input_tokens": 100_000}, "claude-opus-4-8"),
                             ({"output_tokens": 50_000}, "claude-opus-4-8"))
        cap = retro.harness_tokens(str(self.root), transcripts_dir=self.transcripts)
        self.assertEqual(cap["tokens"], 150_000)
        self.assertEqual(cap["model"], "claude-opus-4-8")

    def test_two_models_report_mixed(self) -> None:
        # AC2: two different models in the usage records - reported as `mixed`, not one picked.
        self._session_models("s1.jsonl",
                             ({"input_tokens": 100_000}, "claude-opus-4-8"),
                             ({"output_tokens": 50_000}, "claude-sonnet-4-5"))
        cap = retro.harness_tokens(str(self.root), transcripts_dir=self.transcripts)
        self.assertEqual(cap["model"], retro.MODEL_MIXED)
        self.assertEqual(cap["model"], run_state.SESSION_MODEL_MIXED)

    def test_close_writes_model_to_velocity_row(self) -> None:
        # AC3: an interactive close on model M writes M to the Model cell, so measured_rate
        # books it in the (project, M) cell rather than the unrecorded-model one.
        self._session_models("s1.jsonl",
                             ({"input_tokens": 60_000}, "claude-opus-4-8"))   # baseline meter
        self._open_run()
        with (self.transcripts / "s1.jsonl").open("a", encoding="utf-8") as fh:
            fh.write(json.dumps({"message": {"usage": {"input_tokens": 800_000},
                                             "model": "claude-opus-4-8"}}) + "\n")
        self._capture("accuracy", "--id", "RETRO9002", "--write", "--tokens-from-harness")
        row = retro.velocity_history(str(self.root))[0]
        self.assertEqual(row["model"], "claude-opus-4-8",
                         "the interactive close must write the transcript model to the row")
        rate = retro.measured_rate(str(self.root))
        # the rate is booked under the captured model, not the unrecorded-model cell
        self.assertEqual(rate["model"], "claude-opus-4-8")


class TokenCaptureIsAttributedToTheRun(InteractiveSprintFixture):
    """BG0236: the harness meter is cumulative per SESSION, so a close that recorded the raw
    total booked every earlier sprint in that session to itself. Three consecutive closes
    published a figure that read as a measurement - 341,450 then 472,691 tokens/point against
    a measured ~25,000/pt rate - and two were blanked by hand afterwards.

    The capture is now the DELTA from the baseline `open_run` stamps. Where there is no
    baseline to subtract, the answer is no number at all.
    """

    def test_a_second_run_in_one_session_captures_only_its_own_delta(self) -> None:
        # The reproduction, end to end: two sprints, one session, one growing transcript.
        # Both runs cover RETRO9002's units, so the only thing under test here is the meter
        # arithmetic; whether the OPEN run is this retro's run at all is BG0243's rule, pinned
        # in TokenCaptureIsTiedToTheRetroItRecords below.
        self._session("s1.jsonl", {"input_tokens": 200_000})     # conversation before sprint 1
        self._open_run()
        self._append("s1.jsonl", {"input_tokens": 1_000_000})    # sprint 1's own spend
        first = retro.run_attributed_tokens(str(self.root), "RETRO9002",
                                          transcripts_dir=self.transcripts)
        self.assertEqual(first["tokens"], 1_000_000, "sprint 1 excludes the run-up to it")

        run_state.close_run(str(self.root), run_state.GOAL_REACHED)
        self._open_run()                                         # sprint 2, same session
        self._append("s1.jsonl", {"input_tokens": 300_000})      # sprint 2's own spend
        second = retro.run_attributed_tokens(str(self.root), "RETRO9002",
                                          transcripts_dir=self.transcripts)
        self.assertEqual(second["tokens"], 300_000,
                         "sprint 2 records its own delta, not the session total")
        self.assertNotEqual(second["tokens"], 1_500_000,
                            "the session-wide total is exactly what BG0236 published")

    def test_a_run_opened_before_the_baseline_existed_reports_not_attributable(self) -> None:
        # The live case at this fix's own sprint (RUN-01KY2K5R was opened before the baseline
        # existed). A run state with no baseline key at all - not merely a null one.
        self._session("s1.jsonl", {"input_tokens": 5_000_000})
        state = run_state.read(str(self.root)) or {}
        state.update({"schema": 1, "run_id": "RUN-OLDSTYLE", "started_at": "2026-07-21T09:00:00Z",
                      "outcome": run_state.RUNNING, "batch": ["BG0001"]})
        state.pop(run_state.TOKEN_BASELINE, None)
        run_state.write(str(self.root), state)
        self.assertNotIn(run_state.TOKEN_BASELINE, run_state.read(str(self.root)))

        cap = retro.run_attributed_tokens(str(self.root), "RETRO9002",
                                          transcripts_dir=self.transcripts)
        self.assertIsNone(cap["tokens"], "no baseline, no number")
        self.assertIn("not attributable", cap["reason"].lower())
        self.assertNotIn("5,000,000", cap["reason"])
        self.assertNotIn("5000000", cap["reason"])

    def test_a_baseline_less_run_writes_no_token_figure_to_the_velocity_row(self) -> None:
        # The property that matters is what reaches VELOCITY.md: an absent figure, not a
        # plausible one. A fallback to the session total would put 5,000,000 over 8 points
        # into the series and read as measured.
        self._session("s1.jsonl", {"input_tokens": 5_000_000})
        run_state.update(str(self.root), run_id="RUN-OLDSTYLE", batch=["BG0001"])
        out = self._capture("accuracy", "--id", "RETRO9002", "--write", "--tokens-from-harness")
        self.assertIn("NOT ATTRIBUTABLE", out)
        row = retro.velocity_history(str(self.root))[0]
        self.assertFalse(row["actual_tokens"], "no token actual is recorded for the sprint")
        self.assertIsNone(retro.measured_rate(str(self.root))["tokens_per_point"])
        written = retro.velocity_path(str(self.root)).read_text(encoding="utf-8")
        self.assertNotIn("5,000,000", written, "the session total never reaches the history")
        self.assertNotIn("625,000", written,
                         "nor the tokens-per-point it would imply over 8 points")
        self.assertNotIn("Sprint tokens/point", out, "and the report quotes no rate")

    def test_no_run_at_all_reports_not_attributable(self) -> None:
        # An interactive sprint nobody opened a run for has no baseline either, and the same
        # rule holds: the session total is not this sprint's cost.
        self._session("s1.jsonl", {"input_tokens": 900_000})
        cap = retro.run_attributed_tokens(str(self.root), "RETRO9002",
                                          transcripts_dir=self.transcripts)
        self.assertIsNone(cap["tokens"])
        self.assertIn("not attributable", cap["reason"].lower())

    def test_a_close_running_in_a_different_session_is_not_attributable(self) -> None:
        # The baseline is a reading of ONE meter. A close in a later session is subtracting
        # from a different meter, which can yield a positive - and meaningless - difference.
        self._session("s1.jsonl", {"input_tokens": 100_000})
        self._open_run()
        later = self._session("s2.jsonl", {"input_tokens": 400_000})
        os.utime(later, (later.stat().st_mtime + 60, later.stat().st_mtime + 60))
        cap = retro.run_attributed_tokens(str(self.root), "RETRO9002",
                                          transcripts_dir=self.transcripts)
        self.assertIsNone(cap["tokens"], "a cross-session difference is not a spend")
        self.assertIn("different meters", cap["reason"])

    def test_a_meter_at_or_below_the_baseline_reports_not_attributable(self) -> None:
        # Same session, no measurable spend since the run opened: zero is not a measurement
        # of this sprint, and a negative delta certainly is not.
        self._session("s1.jsonl", {"input_tokens": 500_000})
        self._open_run()
        cap = retro.run_attributed_tokens(str(self.root), "RETRO9002",
                                          transcripts_dir=self.transcripts)
        self.assertIsNone(cap["tokens"])
        self.assertIn("not attributable", cap["reason"].lower())

    def test_the_session_reader_still_reports_the_whole_session_total(self) -> None:
        # `harness_tokens` is unchanged - it is the raw meter, and the delta is derived from
        # it. Pinning both keeps "the meter grew" and "the run spent" distinguishable.
        self._session("s1.jsonl", {"input_tokens": 200_000})
        self._open_run()
        self._append("s1.jsonl", {"input_tokens": 50_000})
        self.assertEqual(
            retro.harness_tokens(str(self.root), transcripts_dir=self.transcripts)["tokens"],
            250_000)
        self.assertEqual(
            retro.run_attributed_tokens(str(self.root), "RETRO9002",
                                        transcripts_dir=self.transcripts)["tokens"], 50_000)


sys.path.insert(0, str(Path(__file__).resolve().parent))  # tests/, for the meter fixtures
import test_meter_reads_true as _meter  # noqa: E402 - the harness store and workspace
import test_report_usd as _usd_case  # noqa: E402 - the typed price table and money format
import test_report_pricing_snapshot as _snapshot  # noqa: E402 - the delegated-agents run


class Run10FollowUpTests(_meter._Case):
    """Over a meter that leaves delegated agents' spend out, the retro's dollar line prices the
    totals read from an agent's transcript as the sprint report's Dollar cost row does, so the
    retro and the report state one dollar figure for one run, and it names the supplied total
    it cannot price with its token count. Over a meter that reads every subagent transcript
    nothing is added, so nothing is priced twice. Every expected figure is formed here from
    the fixture's typed prices and usage records.

    MUTANTS this must fail on: the delegated totals left out of the retro's dollars; folded
    over a meter that already holds the subagents; the reach clause dropped from the line."""

    def setUp(self) -> None:
        import datetime as dt  # noqa: PLC0415
        super().setUp()
        self.sr = _meter._live("sprint_report")
        self.prices = _meter._live("lib.prices")
        path = self.tmp / "prices.json"
        path.write_text(json.dumps({"models": [
            {"model": m, **p, "effective": dt.date.today().isoformat(),
             "source": "typed in the test"} for m, p in _usd_case.PRICES.items()]}),
            encoding="utf-8")
        patch = mock.patch.object(self.prices, "TABLE_PATH", path)
        patch.start()
        self.addCleanup(patch.stop)
        #: The rates the dollars are formed at: the typed table with the configured opus entry.
        self.rates = {**_usd_case.PRICES, _snapshot.OPUS: _snapshot.CONFIGURED}

    configure = _snapshot.PricingSnapshotTests.configure
    _delegated_run = _snapshot.PricingSnapshotTests._delegated_run
    _metered_run = _snapshot.PricingSnapshotTests._metered_run
    _deliver = staticmethod(_snapshot.PricingSnapshotTests._deliver)

    def _retro_line(self, ws) -> str:
        live = _meter._live("retro")
        self.rs.update(ws.root, goal="done")
        cap = live.run_attributed_tokens(ws.root, _meter.RETRO)
        res = live.accuracy(ws.root, _meter.RETRO, sprint_tokens=cap["tokens"], priced=cap)
        return next(p for p in live._points_lines(res) if p.startswith("**Priced cost"))

    def test_the_retro_prices_the_delegated_totals_the_report_prices(self) -> None:
        import shutil  # noqa: PLC0415
        ws = self._delegated_run()
        # The agent's transcript was read by `lane return --agent`; it ran in a session of its
        # own, so the session reading the retro takes holds none of it.
        shutil.rmtree(ws.tx.subagents)
        self.assertFalse(self.rs.run_token_total(ws.state())["includes_subagents"],
                         "premise: the meter leaves agents out")
        main = _snapshot._at(_snapshot.OPUS, _meter._parts(_usd_case.MAIN_OPUS), self.rates)
        read = _snapshot._at(_snapshot.OPUS, _meter._sum(_snapshot.AGENT_1, _snapshot.AGENT_2),
                             self.rates)
        dollars = _usd_case._money(main + read)
        page = self.sr.build_report(ws.root, _meter.RETRO)
        self.assertEqual(dollars, ws.row(page, "Dollar cost")["est_actual"]["value"],
                         "premise: the report adds the read total")
        line = self._retro_line(ws)
        self.assertIn("from the main thread only", line, "premise: the retro's reading leaves "
                      "agents out")
        self.assertIn(f"Estimated US dollars: {dollars},", line)
        self.assertIn("adds the totals of 1 delegated agent(s) read from their own transcripts",
                      line)
        self.assertIn(f"the dollars leave {_snapshot.SUPPLIED:,} tokens unpriced", line)

    def test_a_reading_that_holds_the_agent_prices_it_once(self) -> None:
        # The run's stamps leave the agent out, so the report adds its read total; the retro's
        # own reading, taken later, holds its transcript, so the retro adds nothing to it.
        ws = self._delegated_run()
        main = _snapshot._at(_snapshot.OPUS, _meter._parts(_usd_case.MAIN_OPUS), self.rates)
        read = _snapshot._at(_snapshot.OPUS, _meter._sum(_snapshot.AGENT_1, _snapshot.AGENT_2),
                             self.rates)
        dollars = _usd_case._money(main + read)
        self.assertEqual(dollars, ws.row(self.sr.build_report(ws.root, _meter.RETRO),
                                         "Dollar cost")["est_actual"]["value"])
        line = self._retro_line(ws)
        self.assertIn("from the main thread and every subagent transcript", line,
                      "premise: the retro's reading holds the agent")
        self.assertIn(f"Estimated US dollars: {dollars},", line)
        self.assertNotIn("delegated agent(s) read from their own transcripts", line)

    def test_over_a_meter_that_reads_the_subagents_nothing_is_added(self) -> None:
        ws = self._metered_run()
        rc, out = ws.lane("return", "--units", "US0102", "--tokens", str(_snapshot.SUPPLIED))
        self.assertEqual(0, rc, out)
        self.assertIsNotNone(self.rs.stamp_tokens(ws.root, "close"))
        self.assertTrue(self.rs.run_token_total(ws.state())["includes_subagents"],
                        "premise: the meter reads every subagent transcript")
        spent = (_snapshot._at(_snapshot.OPUS, _meter._parts(_usd_case.MAIN_OPUS), self.rates)
                 + _snapshot._at(_snapshot.HAIKU, _meter._sum(
                     _usd_case.MAIN_HAIKU, _usd_case.BUILD_1, _usd_case.BUILD_2), self.rates))
        dollars = _usd_case._money(spent)
        self.assertEqual(dollars, ws.row(ws.page(), "Dollar cost")["est_actual"]["value"])
        line = self._retro_line(ws)
        self.assertIn(f"Estimated US dollars: {dollars},", line)
        self.assertNotIn("delegated agent(s) read from their own transcripts", line)
        self.assertNotIn("unpriced", line)


class TokenCaptureIsTiedToTheRetroItRecords(InteractiveSprintFixture):
    """BG0243: the capture read whatever run was open and `cmd_accuracy` never told it which
    retro it was recording against, so `accuracy --id <an older retro> --tokens-from-harness`
    run after a later `sprint plan --write` stamped the NEW run's delta onto the OLD retro's
    row. The elapsed-hours path already required the run's batch to cover the retro's units;
    the token path is now held to that same rule, by the same helper.
    """

    def _state(self, batch, *, tokens: int, source: Path,
               started: str = "2026-07-16T00:00:00Z",
               ended: str = "2026-07-16T02:00:00Z") -> None:
        """A CLOSED run with a sound baseline, taken on the meter's current counting basis, so
        only COVERAGE can refuse either path."""
        run_state.write(str(self.root), {
            "schema": 1, "run_id": "RUN-EARLIER", "started_at": started, "ended_at": ended,
            "outcome": run_state.GOAL_REACHED, "goal": None, "batch": list(batch),
            run_state.TOKEN_BASELINE: {"tokens": tokens, "source": str(source),
                                       run_state.METER: run_state.METER_BASIS}})

    def test_a_later_unrelated_run_is_not_this_retro_s_spend(self) -> None:
        # the reproduction: sprint A closes, `sprint plan --write` opens sprint B, and A's
        # retro is then asked for its tokens
        self._session("s1.jsonl", {"input_tokens": 100_000})
        self._open_run()                                    # sprint A: BG0001, BG0002
        self._append("s1.jsonl", {"input_tokens": 500_000})
        run_state.close_run(str(self.root), run_state.GOAL_REACHED)
        later = self._open_run("BG0003")                    # sprint B: a different batch
        self._append("s1.jsonl", {"input_tokens": 700_000})
        cap = retro.run_attributed_tokens(str(self.root), "RETRO9002",
                                          transcripts_dir=self.transcripts)
        self.assertIsNone(cap["tokens"], "the open run's spend belongs to the open run")
        self.assertIn("RETRO9002", cap["reason"], "the reason must name the retro")
        self.assertIn(later["run_id"], cap["reason"], "and the run it declined to read")
        self.assertNotIn("700,000", cap["reason"])

    def test_the_close_path_writes_no_figure_for_a_mismatched_run(self) -> None:
        # end to end, through the command the close runs: no number reaches the row, and the
        # row says why rather than carrying a spend that was never this sprint's
        self._session("s1.jsonl", {"input_tokens": 100_000})
        self._open_run()
        run_state.close_run(str(self.root), run_state.GOAL_REACHED)
        self._open_run("BG0003")
        self._append("s1.jsonl", {"input_tokens": 700_000})
        out = self._capture("accuracy", "--id", "RETRO9002", "--write",
                            "--tokens-from-harness")
        self.assertIn("NOT ATTRIBUTABLE", out)
        self.assertIsNone(retro.velocity_history(str(self.root))[0]["actual_tokens"])
        written = retro.velocity_path(str(self.root)).read_text(encoding="utf-8")
        self.assertNotIn("700,000", written, "the other run's delta never reaches the history")
        self.assertIn("RETRO9002", written)

    def test_a_single_shared_unit_covers_neither_the_elapsed_nor_the_tokens(self) -> None:
        # run-state batches are cumulative, so an older run can share ONE carried-over unit
        # with this sprint. That is not this sprint's run on either measure.
        meter = self._session("s1.jsonl", {"input_tokens": 900_000})
        self._state(["OLD1", "OLD2", "BG0001"], tokens=100_000, source=meter)
        self.assertEqual(retro._elapsed_hours(str(self.root), ["BG0001", "BG0002"]),
                         (None, None, 0), "one carried-over unit is not this sprint's run")
        cap = retro.run_attributed_tokens(str(self.root), "RETRO9002",
                                          transcripts_dir=self.transcripts)
        self.assertIsNone(cap["tokens"], "and it is not this sprint's spend either")
        self.assertNotIn("800,000", cap["reason"])

    def test_a_covering_run_still_yields_both_numbers(self) -> None:
        """The positive control, on both paths at once: the shared rule must not refuse the
        ordinary case, or every close would report not-attributable and unmeasured."""
        meter = self._session("s1.jsonl", {"input_tokens": 900_000})
        self._state(["OLDER", "BG0001", "BG0002"], tokens=100_000, source=meter)
        self.assertEqual(retro._elapsed_hours(str(self.root), ["BG0001", "BG0002"]),
                         (2.0, "run-state", 0),
                         "and the gap COUNT travels with the figure: zero gaps recorded is what "
                         "makes this a calendar span rather than measured working time")
        cap = retro.run_attributed_tokens(str(self.root), "RETRO9002",
                                          transcripts_dir=self.transcripts)
        self.assertEqual(cap["tokens"], 800_000)

    def test_a_recorded_idle_gap_is_deducted_from_the_retro_s_elapsed(self) -> None:
        """D0052: the idle rule is implemented ONCE and shared, so a run's elapsed reads the
        same through `sprint` and through the retro. Before this, `telemetry` deducted the gap
        and `retro` did not, so one sprint had two durations and the slower one set the
        published points-per-hour."""
        meter = self._session("s1.jsonl", {"input_tokens": 900_000})
        self._state(["OLDER", "BG0001", "BG0002"], tokens=100_000, source=meter)
        state = run_state.read(str(self.root))
        state[telemetry.IDLE_GAPS] = [{"from": "2026-07-16T00:30:00Z",
                                       "to": "2026-07-16T01:30:00Z", "reason": "operator away"}]
        run_state.write(str(self.root), state)
        self.assertEqual(
            retro._elapsed_hours(str(self.root), ["BG0001", "BG0002"]), (1.0, "run-state", 1),
            "a 2h run holding a recorded 1h idle gap worked for 1h, over 1 recorded gap")
        self.assertEqual(
            telemetry.elapsed_excluding_idle("2026-07-16T00:00:00Z", "2026-07-16T02:00:00Z",
                                             state)["hours"], 1.0,
            "and the two readers agree, because there is only one rule")

    def test_an_unrecorded_idle_gap_leaves_the_elapsed_whole(self) -> None:
        """The negative control. A gap is only ever written, so no gaps is a MEASURED absence
        of waiting, not an unmeasured one - the deduction must not fire on silence."""
        meter = self._session("s1.jsonl", {"input_tokens": 900_000})
        self._state(["OLDER", "BG0001", "BG0002"], tokens=100_000, source=meter)
        self.assertEqual(retro._elapsed_hours(str(self.root), ["BG0001", "BG0002"]),
                         (2.0, "run-state", 0))

    def test_an_open_run_reports_no_elapsed_AND_no_source(self) -> None:
        """Found by a surviving mutant. An open run has no measured elapsed, and the SOURCE must
        go with it: returning `(None, 'run-state')` names a provenance for a figure that does not
        exist, which is this project's recurring defect - a label claiming more than the value
        behind it. The covering check passes here, so this reaches the guard rather than the
        early return."""
        meter = self._session("s1.jsonl", {"input_tokens": 900_000})
        self._state(["OLDER", "BG0001", "BG0002"], tokens=100_000, source=meter)
        state = run_state.read(str(self.root))
        del state["ended_at"]
        run_state.write(str(self.root), state)
        self.assertEqual(retro._elapsed_hours(str(self.root), ["BG0001", "BG0002"]),
                         (None, None, 0), "no hours means no source either")

    def test_the_coverage_rule_is_a_strict_majority(self) -> None:
        covers = retro._run_covers
        self.assertFalse(covers({"batch": ["BG0001"]}, ["BG0001", "BG0002"]),
                         "half the units is not a majority of them")
        self.assertTrue(covers({"batch": ["BG0001", "BG0002"]}, ["BG0001", "BG0002"]))
        self.assertTrue(covers({"batch": ["OLDER", "BG0001", "BG0002"]},
                               ["BG0001", "BG0002"]), "a cumulative superset still covers")
        self.assertFalse(covers({"batch": ["BG0001", "BG0002"]}, []),
                         "a retro naming no units has nothing for a run to cover")

    def test_the_command_asks_about_the_retro_it_was_given(self) -> None:
        # the wiring itself: `--id` must reach the capture. A second retro, over a unit the
        # open run does not carry, refuses - where the fixture's own retro would have been
        # captured, so a capture here means the command asked about the wrong sprint.
        (self.root / "sdlc-studio" / "retros" / "RETRO9004-other.md").write_text(
            "# RETRO-9004: another sprint\n\n> **Date:** 2026-07-21\n> **Batch:** BG0003\n",
            encoding="utf-8")
        self._session("s1.jsonl", {"input_tokens": 100_000})
        self._open_run()                                    # covers RETRO9002, not RETRO9004
        self._append("s1.jsonl", {"input_tokens": 500_000})
        out = self._capture("accuracy", "--id", "RETRO9004", "--write",
                            "--tokens-from-harness")
        self.assertIn("NOT ATTRIBUTABLE", out)
        self.assertIn("RETRO9004", out)
        self.assertNotIn("token actual captured", out)

    def test_a_retro_that_names_no_units_gets_no_figure(self) -> None:
        # `accuracy` on a retro with no Batch line has nothing to attribute a spend to, and
        # the run that is open is not evidence that it should be attributed anyway
        (self.root / "sdlc-studio" / "retros" / "RETRO9003-empty.md").write_text(
            "# RETRO-9003: no batch\n\n> **Date:** 2026-07-21\n", encoding="utf-8")
        self._session("s1.jsonl", {"input_tokens": 100_000})
        self._open_run()
        self._append("s1.jsonl", {"input_tokens": 500_000})
        cap = retro.run_attributed_tokens(str(self.root), "RETRO9003",
                                          transcripts_dir=self.transcripts)
        self.assertIsNone(cap["tokens"])
        self.assertIn("RETRO9003", cap["reason"])


class TheVelocityRowIdIsNormalised(InteractiveSprintFixture):
    """BG0226: an id reaches the writer in whichever form the caller held (`sprint close`
    scaffolds it dashed), and a dashed row is one the history's strict id pattern never
    parses. The row is on disk, every consumer is blind to it, and the reuse guard therefore
    re-captures the token actual on every close re-run."""

    def test_a_dashed_id_writes_a_row_the_history_can_read(self) -> None:
        self._capture("accuracy", "--id", "RETRO-9002", "--write", "--tokens", "800000")
        hist = retro.velocity_history(str(self.root))
        self.assertEqual([r["id"] for r in hist], ["RETRO9002"],
                         "a dashed id must write the same row an undashed one does")
        self.assertEqual(hist[0]["actual_tokens"], 800_000)
        # and the id ON DISK is the canonical form. VELOCITY.md is a committed artefact read
        # by people as well as by this parser; one sprint must not appear under two spellings.
        written = retro.velocity_path(str(self.root)).read_text(encoding="utf-8")
        self.assertIn("| RETRO9002 |", written)
        self.assertNotIn("RETRO-9002", written)

    def test_a_dashed_and_an_undashed_write_are_the_same_row(self) -> None:
        # the upsert is keyed on the id it writes, so a verbatim dashed id does not merely
        # hide the row - it stops matching the one already there, and the sprint lands in the
        # history TWICE, counted twice by every rate derived from it
        self._capture("accuracy", "--id", "RETRO-9002", "--write", "--tokens", "800000")
        self._capture("accuracy", "--id", "RETRO9002", "--write", "--tokens", "900000")
        hist = retro.velocity_history(str(self.root))
        self.assertEqual([r["id"] for r in hist], ["RETRO9002"],
                         "one sprint, one row, whichever form the id arrived in")
        self.assertEqual(hist[0]["actual_tokens"], 900_000)

    def test_a_dashed_close_leaves_an_actual_the_reuse_guard_finds(self) -> None:
        # the live symptom at the RUN-01KXZQF0 close: the second tail re-read the transcript
        # because the row it had just written was invisible to the lookup
        self._session("s1.jsonl", {"input_tokens": 60_000})
        self._open_run()
        self._append("s1.jsonl", {"input_tokens": 800_000})
        self._capture("accuracy", "--id", "RETRO-9002", "--write", "--tokens-from-harness")
        out = self._capture("accuracy", "--id", "RETRO-9002", "--write",
                            "--tokens-from-harness")
        self.assertIn("already recorded", out)
        self.assertEqual(retro.velocity_history(str(self.root))[0]["actual_tokens"], 800_000)

    def test_the_reader_parses_a_dashed_row_already_on_disk(self) -> None:
        # rows written before the normalisation must not stay invisible: the reader accepts
        # either form and reports the canonical one, so the next upsert rewrites them clean
        path = retro.velocity_path(str(self.root))
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(retro.VELOCITY_HEADER + _legacy_row(
            id="RETRO-9002", date="2026-07-20", units=2, measured=0, forecast=0,
            points=8, estimate=0, actual_tokens="800,000"), encoding="utf-8")
        hist = retro.velocity_history(str(self.root))
        self.assertEqual([r["id"] for r in hist], ["RETRO9002"])
        self.assertEqual(hist[0]["actual_tokens"], 800_000)


class AnUnratedSprintRecordsNoTokenActual(InteractiveSprintFixture):
    """BG0244: `batch.actual_tokens` is the SUM over the RATED units, and an interactive sprint
    rates none, so the sum is 0 - and 0 was written into a column named Actual (tokens). The
    Tokens/pt cell in the same row already refuses, so one row made two contradictory
    statements. Three rows were corrected by hand, and the third correction was then
    overwritten by the close that rewrote the row from the same code path.
    """

    def _cells(self, rid: str = "RETRO9002") -> dict:
        """The written row, keyed by COLUMN NAME - read the way the history reader reads it,
        so the assertions are about the published cell rather than a substring of the file."""
        idx, cells = None, None
        text = retro.velocity_path(str(self.root)).read_text(encoding="utf-8")
        for line in text.splitlines():
            if idx is None:
                idx = retro._velocity_index(line)
            elif line.startswith(f"| {rid} "):
                cells = retro.sdlc_md.table_cells(line)
        self.assertIsNotNone(cells, f"no {rid} row in:\n{text}")
        return {key: (cells[pos].strip() if pos < len(cells) else "")
                for key, pos in (idx or {}).items()}

    def test_a_sprint_with_no_rated_unit_publishes_a_dash_not_a_zero(self) -> None:
        # no telemetry, no --tokens: nothing was measured, and an unmeasured sprint must not
        # be published as one that cost nothing
        self._capture("accuracy", "--id", "RETRO9002", "--write")
        self.assertEqual(self._cells()["actual_tokens"], "-",
                         "a sum over zero rated units is an absence, not a measurement of 0")
        self.assertIsNone(retro.velocity_history(str(self.root))[0]["actual_tokens"])

    def test_the_blank_actual_cell_carries_the_reason_it_is_blank(self) -> None:
        self._capture("accuracy", "--id", "RETRO9002", "--write")
        note = self._cells().get("note", "")
        self.assertIn("not attributable", note.lower(),
                      "a blank cell with no reason is indistinguishable from an oversight")
        self.assertIn("telemetry", note)

    def test_the_close_s_own_not_attributable_reason_reaches_the_row(self) -> None:
        # the live shape: `--tokens-from-harness` against a run with no baseline. The reason
        # the capture gave is the reason the row should carry, rather than a generic one.
        self._session("s1.jsonl", {"input_tokens": 5_000_000})
        run_state.update(str(self.root), run_id="RUN-OLDSTYLE", batch=["BG0001", "BG0002"])
        self._capture("accuracy", "--id", "RETRO9002", "--write", "--tokens-from-harness")
        cells = self._cells()
        self.assertEqual(cells["actual_tokens"], "-")
        self.assertIn("baseline", cells.get("note", ""))
        self.assertNotIn("5,000,000", cells.get("note", ""),
                         "the reason must not smuggle in the session total it refused")

    def test_a_recorded_actual_still_lands_and_carries_no_note(self) -> None:
        """The positive control: the blanking must not be a blanket one, or every row would
        lose its measurement and the whole series would go dark."""
        self._capture("accuracy", "--id", "RETRO9002", "--write", "--tokens", "800000")
        cells = self._cells()
        self.assertEqual(cells["actual_tokens"], "800,000")
        self.assertEqual(cells.get("note", ""), "-", "a measured row explains nothing")

    def _legacy(self, model_cell: str = "-", actual: str = "0") -> None:
        """A row already on disk, written by the code that published the false zero."""
        path = retro.velocity_path(str(self.root))
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(retro.VELOCITY_HEADER + _legacy_row(
            id="RETRO9001", date="2026-07-20", units=9, measured=0, forecast=9, points=30,
            estimate=0, actual_tokens=actual, oversized=0,
            constants="TOKENS_PER_POINT=25000", sample="out-of-sample",
            model=model_cell), encoding="utf-8")

    def test_a_historical_zero_is_not_read_back_as_a_measurement(self) -> None:
        # the reader-side guard: three such rows exist only because a human caught them, and
        # nothing downstream may take one as a data point about what a sprint cost
        self._legacy()
        self.assertIsNone(retro.velocity_history(str(self.root))[0]["actual_tokens"],
                          "a recorded 0 is the old writer's absence, not a measured spend")

    def test_a_historical_zero_is_not_republished_by_the_next_write(self) -> None:
        # the rewrite is whole-file, so the next sprint's row is also the moment the older
        # rows are re-published - and they must not be re-published as measurements
        self._legacy()
        self._capture("accuracy", "--id", "RETRO9002", "--write", "--tokens", "800000")
        self.assertEqual(self._cells("RETRO9001")["actual_tokens"], "-")
        self.assertEqual(self._cells("RETRO9002")["actual_tokens"], "800,000")

    def test_a_reason_written_where_the_model_column_was_reads_as_a_note(self) -> None:
        # the three hand corrections had nowhere to put their reason but the last cell, which
        # is the Model column. A sentence is not a model: it must not reach the per-model
        # segmentation, and the rewrite must move it to the column that now exists for it.
        self._legacy(model_cell="not-attributable: no per-unit telemetry (hand-corrected)")
        row = retro.velocity_history(str(self.root))[0]
        self.assertIsNone(row["model"], "prose in the Model cell is not a model")
        self.assertIn("not-attributable", row.get("note") or "")
        self._capture("accuracy", "--id", "RETRO9002", "--write", "--tokens", "800000")
        cells = self._cells("RETRO9001")
        self.assertEqual(cells["model"], "-")
        self.assertIn("not-attributable", cells.get("note", ""))

    def test_the_velocity_report_quotes_no_rate_for_an_unmeasured_row(self) -> None:
        # the second consumer of the false zero: `retro.py velocity` divided the Actual cell by
        # the points and printed `0/pt` for a sprint whose cost was never measured
        self._legacy()
        out = self._capture("velocity")
        line = next(ln for ln in out.splitlines() if "RETRO9001" in ln)
        self.assertIn("-/pt", line, f"a rate was derived from an unmeasured sprint: {line}")
        self.assertNotIn("0/pt", line)

    def test_a_reason_is_flattened_into_one_cell(self) -> None:
        # the reason is prose from elsewhere, and a pipe or a newline in it would break the
        # row into columns that do not exist - taking the whole history's parse with it
        self.assertEqual(retro._note_cell("spent 3 | 4 tokens\nin two sessions"),
                         "spent 3 / 4 tokens in two sessions")
        self.assertEqual(retro._note_cell(None), "-")

    def test_a_real_model_cell_is_still_a_model(self) -> None:
        """The other positive control: the salvage keys on prose, so an ordinary model id must
        survive it untouched."""
        self._legacy(model_cell="claude-opus-4-8")
        self.assertEqual(retro.velocity_history(str(self.root))[0]["model"], "claude-opus-4-8")


class TheEstimateColumnIsTheForecastThatWasRecorded(InteractiveSprintFixture):
    """BG0249: BG0244's defect in the column BESIDE the one BG0244 fixed.

    `Estimate (tokens, plan-time)` was written from `sum(u["estimate"] for u in rated)`, and a
    RATED unit needs a measurement as well as a forecast. An interactive sprint measures none,
    so the sum ran over an empty set and the row published `0` in a column whose name says it
    holds a plan-time prediction - 12 of 17 live rows carried one. It is worse than the Actual
    zero it sits next to: that one is contradicted by the Tokens/pt cell on the same row, while
    a `0` estimate sits beside a forecast that really was recorded and simply was not read.

    The forecast log is first-record-wins precisely so the number survives, so the column reads
    every unit that HAS a recorded forecast. Where none was recorded the cell is blank, never 0,
    and a blank one already on disk is read as the absence it is.
    """

    _cells = AnUnratedSprintRecordsNoTokenActual._cells

    def _forecast(self, *unit_ids: str, tokens: int = 200_000) -> None:
        """The plan-time forecast, as `sprint plan --write` records it. No `points`, and no
        telemetry actual anywhere: this is the interactive sprint that rates nothing."""
        import telemetry as tel
        tel.record_forecasts(str(self.root), [
            {"id": uid, "tokens": tokens, "points": None, "seed": 0, "seed_source": "none",
             "constants": {"TOKENS_PER_POINT": 25_000},
             "planned_at": "2026-07-20T09:00:00+00:00"} for uid in unit_ids])

    def _legacy_zero(self) -> None:
        """A row written by the code that published the false zero."""
        path = retro.velocity_path(str(self.root))
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(retro.VELOCITY_HEADER + _legacy_row(
            id="RETRO9001", date="2026-07-20", units=9, measured=0, forecast=9, points=30,
            estimate=0, oversized=0, constants="TOKENS_PER_POINT=25000",
            sample="out-of-sample"), encoding="utf-8")

    def test_a_forecast_sprint_that_rates_nothing_records_its_forecast(self) -> None:
        # the bug's own shape: two units forecast at plan time, neither measured
        self._forecast("BG0001", "BG0002")
        self._capture("accuracy", "--id", "RETRO9002", "--write")
        self.assertEqual(self._cells()["estimate"], "400,000",
                         "the forecast was on disk and the column did not read it")
        self.assertEqual(retro.velocity_history(str(self.root))[0]["estimate"], 400_000)

    def test_a_partly_forecast_sprint_records_every_forecast_that_was_made(self) -> None:
        # the column is about the PLAN, so a unit nobody forecast contributes nothing and the
        # one that was forecast is not dropped with it
        self._forecast("BG0001")
        self._capture("accuracy", "--id", "RETRO9002", "--write")
        self.assertEqual(self._cells()["estimate"], "200,000")

    def test_a_sprint_that_recorded_no_forecast_publishes_a_dash_not_a_zero(self) -> None:
        self._capture("accuracy", "--id", "RETRO9002", "--write")
        self.assertEqual(self._cells()["estimate"], "-",
                         "no forecast was recorded, and 0 is a prediction nobody made")
        self.assertIsNone(retro.velocity_history(str(self.root))[0]["estimate"])

    def test_a_historical_zero_is_not_read_back_as_a_forecast(self) -> None:
        self._legacy_zero()
        self.assertIsNone(retro.velocity_history(str(self.root))[0]["estimate"],
                          "a recorded 0 is the old writer's absence, not a prediction")

    def test_a_historical_zero_is_not_republished_by_the_next_write(self) -> None:
        self._legacy_zero()
        self._capture("accuracy", "--id", "RETRO9002", "--write")
        self.assertEqual(self._cells("RETRO9001")["estimate"], "-")

    def test_a_recorded_estimate_survives_a_rerun_that_can_no_longer_see_it(self) -> None:
        """The forecast log lives in `.local/`, which is not committed, so a re-record on
        another clone reads no forecast at all. That must not blank a figure the history
        already holds - the same rule the Actual column obeys (L-0156)."""
        self._forecast("BG0001", "BG0002")
        self._capture("accuracy", "--id", "RETRO9002", "--write")
        for p in self.root.rglob("forecasts*.jsonl"):
            p.unlink()
        self.assertEqual(retro.accuracy(str(self.root), "RETRO9002")["batch"]["plan_estimate"],
                         None, "the fixture must really have lost sight of the forecast")
        self._capture("accuracy", "--id", "RETRO9002", "--write")
        self.assertEqual(self._cells()["estimate"], "400,000",
                         "a rewrite must never replace a recorded forecast with its absence")

    def test_the_ratio_still_judges_only_the_rated_units(self) -> None:
        """The positive control, and the reason the two sums stay separate: the ratio is
        estimate over actual and both sides must describe the SAME units, so widening the
        published estimate must not widen the ratio's numerator."""
        import telemetry as tel
        self._forecast("BG0001", "BG0002")
        tel.record(str(self.root), {"id": "BG0001", "type": "bug", "tokens": 100_000,
                                    "model": "m"})
        res = retro.accuracy(str(self.root), "RETRO9002")
        self.assertEqual(res["batch"]["estimate"], 200_000, "the ratio's numerator is rated-only")
        self.assertEqual(res["batch"]["plan_estimate"], 400_000)
        self.assertEqual(res["batch"]["ratio"], 2.0)

    def test_the_published_estimate_never_falls_back_to_the_rated_unit_sum(self) -> None:
        """MINOR, RUN-01KY3MFX review: the writer read `plan_estimate or estimate or None`, and
        the middle limb was DEAD code reading as a live fallback to the exact rated-unit sum
        this class exists to have removed. It is dead because of an INVARIANT, so the invariant
        is what is pinned here: the rated units are a subset of the forecast ones and no
        estimate is negative, so the plan estimate is never the smaller of the two, and it is
        absent only when nothing was forecast at all - which makes the rated sum 0 as well. Let
        that invariant break and the removed limb would publish a 0-as-a-prediction again."""
        import telemetry as tel
        self._forecast("BG0001", "BG0002")
        tel.record(str(self.root), {"id": "BG0001", "type": "bug", "tokens": 100_000,
                                    "model": "m"})
        b = retro.accuracy(str(self.root), "RETRO9002")["batch"]
        self.assertGreater(b["plan_estimate"], b["estimate"],
                           "the rated sum is the SMALLER one, so it can never stand in")
        self._capture("accuracy", "--id", "RETRO9002", "--write")
        self.assertEqual(self._cells()["estimate"], "400,000")

        self.setUp()                       # ...and with nothing forecast, both are absent
        tel.record(str(self.root), {"id": "BG0001", "type": "bug", "tokens": 100_000,
                                    "model": "m"})
        b = retro.accuracy(str(self.root), "RETRO9002")["batch"]
        self.assertIsNone(b["plan_estimate"])
        self.assertFalse(b["estimate"], "so the fallback had nothing but a 0 to offer")
        self._capture("accuracy", "--id", "RETRO9002", "--write")
        self.assertEqual(self._cells()["estimate"], "-")


class TheCaptureMeasuresTheMainThreadAndSaysSo(InteractiveSprintFixture):
    """BG0252: the capture is a MAIN-THREAD figure wearing a whole-run label.

    `session_tokens` sums the session transcript's usage records, and subagent work is not in
    them: measured on one live transcript, 6,624,813 tokens of usage carried ZERO sidechain
    records. A fan-out sprint published 439,982 as "RUN-xxxx's own spend" while its four cluster
    agents had reported 787,834 between them and the review agent was still running - so the
    published figure understated the known cost by 64 per cent, and read as 24,443 tokens per
    point against a 25,000 seed, which invites the conclusion that the seed is validated.

    It is more dangerous than a plain absence because it looks like a successful measurement. So
    the label is most of the fix: the main thread is published as MEASURED, delegated totals are
    accepted as SUPPLIED, and their sum is published as a LOWER BOUND - never as the run's cost.
    """

    _cells = AnUnratedSprintRecordsNoTokenActual._cells

    def _spent(self) -> dict:
        """An open run with 400,000 measured on the main thread since it opened."""
        self._session("s1.jsonl", {"input_tokens": 60_000})
        self._open_run()
        self._append("s1.jsonl", {"input_tokens": 400_000})
        return retro.run_attributed_tokens(str(self.root), "RETRO9002",
                                           transcripts_dir=self.transcripts)

    def test_a_capture_with_no_delegated_total_is_labelled_main_thread_and_bounded(self) -> None:
        cap = self._spent()
        self.assertEqual(cap["tokens"], 400_000)
        self.assertEqual(cap["measured_tokens"], 400_000)
        self.assertEqual(cap["delegated_tokens"], 0)
        self.assertTrue(cap["lower_bound"], "a main-thread reading bounds the run from below")
        self.assertIn("main-thread", cap["basis"].lower())
        self.assertIn("lower bound", cap["basis"].lower())

    def test_the_basis_never_claims_the_figure_is_the_run_s_own_spend(self) -> None:
        """The defect in one sentence. The old basis read `RUN-xxxx's own spend: ...`, which is
        a claim about the run and was true only of its main thread."""
        cap = self._spent()
        self.assertNotIn("own spend", cap["basis"])

    def test_the_prose_around_the_capture_does_not_claim_it_either(self) -> None:
        """BG0252's Resolution said the old sentence was gone and a test asserted it never
        comes back; the test only ever read the RUNTIME basis, so the same false claim sat
        untouched in the source - `run_attributed_tokens` opened with "The tokens the open run
        spent" and the comment above it said the reader "turns it into this run's own spend".
        Prose an agent reads before touching the code is where the wrong model gets learned,
        so it is pinned in the same terms as the string."""
        import inspect
        doc = inspect.getdoc(retro.run_attributed_tokens) or ""
        self.assertNotIn("own spend", doc)
        self.assertIn("AT LEAST", doc)
        # ...and the comment above `harness_tokens`, which is what a reader meets first
        self.assertNotIn("own spend", inspect.getsource(retro),
                         "the phrase is the claim; it may not survive anywhere in the module")

    def test_a_supplied_delegated_total_is_added_and_named_as_supplied(self) -> None:
        self._session("s1.jsonl", {"input_tokens": 60_000})
        self._open_run()
        self._append("s1.jsonl", {"input_tokens": 400_000})
        run_state.record_delegated_tokens(str(self.root), 500_000, agent="cluster-1")
        run_state.record_delegated_tokens(str(self.root), 300_000, agent="cluster-2")
        cap = retro.run_attributed_tokens(str(self.root), "RETRO9002",
                                          transcripts_dir=self.transcripts)
        self.assertEqual(cap["tokens"], 1_200_000, "the delegated halves are not dropped")
        self.assertEqual(cap["measured_tokens"], 400_000)
        self.assertEqual(cap["delegated_tokens"], 800_000)
        self.assertEqual(cap["delegated_records"], 2)
        self.assertIn("supplied", cap["basis"].lower())
        self.assertIn("400,000", cap["basis"])
        self.assertIn("800,000", cap["basis"])

    def test_the_published_figure_is_never_an_equality(self) -> None:
        """Whether or not anything was delegated, the transcript cannot see a subagent, so the
        figure bounds the run from below. A capture that ever published `=` would be back to
        claiming a measurement of a quantity it cannot observe."""
        for delegated in (None, 500_000):
            with self.subTest(delegated=delegated):
                self.setUp()
                self._session("s1.jsonl", {"input_tokens": 60_000})
                self._open_run()
                self._append("s1.jsonl", {"input_tokens": 400_000})
                if delegated:
                    run_state.record_delegated_tokens(str(self.root), delegated)
                cap = retro.run_attributed_tokens(str(self.root), "RETRO9002",
                                                  transcripts_dir=self.transcripts)
                self.assertTrue(cap["lower_bound"])
                self.assertIn("at least", cap["basis"].lower())

    def test_the_close_records_the_supplied_half_in_the_row_s_source(self) -> None:
        # what reaches VELOCITY.md: a figure that is part meter-read and part operator claim
        # must not be published under the same provenance as a clean machine read
        self._session("s1.jsonl", {"input_tokens": 60_000})
        self._open_run()
        self._append("s1.jsonl", {"input_tokens": 400_000})
        out = self._capture("accuracy", "--id", "RETRO9002", "--write",
                            "--delegated-tokens", "800000", "--delegated-agent", "cluster",
                            "--tokens-from-harness")
        self.assertIn("1,200,000", out)
        cells = self._cells()
        self.assertEqual(cells["actual_tokens"], "1,200,000")
        # The meter read this session's main thread alone, once per message, and the Source
        # names that basis after its kind.
        supplied = f"{retro.SOURCE_HARNESS_SUPPLIED} ({retro.SOURCE_BASIS_MAIN_THREAD})"
        self.assertEqual(cells["source"], supplied)
        self.assertEqual(retro.velocity_history(str(self.root))[0]["source"], supplied)

    def test_a_wholly_main_thread_capture_keeps_the_plain_harness_source(self) -> None:
        """The positive control: a run that delegated nothing must not be marked as carrying a
        supplied figure, or the provenance column would stop distinguishing them."""
        self._session("s1.jsonl", {"input_tokens": 60_000})
        self._open_run()
        self._append("s1.jsonl", {"input_tokens": 400_000})
        self._capture("accuracy", "--id", "RETRO9002", "--write", "--tokens-from-harness")
        self.assertEqual(self._cells()["source"],
                         f"{retro.SOURCE_HARNESS} ({retro.SOURCE_BASIS_MAIN_THREAD})")

    def test_the_meter_reader_says_it_sees_only_the_main_thread(self) -> None:
        """At the source. `session_tokens` is where the sidechain records are absent, so its own
        basis is where a reader must be told - not only the close that wraps it."""
        self._session("s1.jsonl", {"input_tokens": 200_000})
        cap = retro.harness_tokens(str(self.root), transcripts_dir=self.transcripts)
        self.assertEqual(cap["tokens"], 200_000)
        self.assertIn("main thread", cap["basis"].lower())
        self.assertIn("cache reads excluded", cap["basis"])


class HarnessBasisTests(InteractiveSprintFixture):
    """US0991: the close states each reading's own basis, and adds a supplied delegated total
    only when the run's readings leave delegated agents' spend out.

    The other harness is an opencode reader stubbed in `sys.modules`, chosen by
    `SDLC_STUDIO_HARNESS`; the run is opened and stamped through `open_run` and
    `stamp_tokens`, so the stamps carry what the shipped path writes, not what a test says."""

    BASIS = "opencode session usage: input + output + cache write"
    SUPPLIED = 300_000   # 250,000 for a builder and 50,000 for a reviewer

    def _opencode(self, includes: bool, basis: str = BASIS, supplied: bool = True) -> dict:
        """An opencode run that read 100,000 at its open and 600,000 at its report stamp."""
        import types
        reading = {"tokens": 100_000, "cache_read": 0, "source": "opencode session ses-1",
                   "basis": basis, "includes_subagents": includes, "model": "m"}
        mod = types.ModuleType("stub_meter")
        mod.read = lambda root, env: dict(reading)
        for patch in (mock.patch.dict(sys.modules, {"lib.meter_opencode": mod}),
                      mock.patch.dict(os.environ, {"SDLC_STUDIO_HARNESS": "opencode"})):
            patch.start()
            self.addCleanup(patch.stop)
        self._open_run()
        reading["tokens"] = 600_000
        run_state.stamp_tokens(str(self.root), "report")
        if supplied:
            run_state.record_delegated_tokens(str(self.root), 250_000, agent="builder")
            run_state.record_delegated_tokens(str(self.root), 50_000, agent="reviewer")
        return retro.run_attributed_tokens(str(self.root), "RETRO9002")

    def test_delegated_not_added_when_the_reading_includes_subagents(self) -> None:
        """AC1. MUTANTS: add the supplied totals unconditionally (800,000, each agent twice);
        stamp another harness's reading without its subagents flag, so the run's stamps cannot
        say the reading held them (the same 800,000); a basis that drops the reason."""
        cap = self._opencode(includes=True)
        state = run_state.read(str(self.root))
        self.assertEqual([s.get("subagents") for s in state[run_state.TOKEN_STAMPS]],
                         [True, True], "the stamps carry the reader's own flag")
        self.assertEqual(cap["tokens"], 500_000, "a supplied total was added to a reading that "
                                                  "already holds delegated agents' spend")
        self.assertEqual((cap["measured_tokens"], cap["delegated_tokens"]), (500_000, 0))
        self.assertEqual(cap["delegated_records"], 2)
        self.assertFalse(cap["lower_bound"])
        basis = cap["basis"]
        self.assertIn("opencode reading already holds delegated agents' spend", basis)
        self.assertIn("the 2 delegated total(s) supplied are not added", basis)
        self.assertIn("count that spend twice", basis)
        self.assertIn(self.BASIS, basis, "the reader's own basis is not quoted")
        self.assertNotIn("main thread", basis.lower().replace("-", " "))

    def test_delegated_still_added_for_a_main_thread_reading(self) -> None:
        """AC2. MUTANTS: drop the delegated path for every harness (500,000 or 400,000 with
        nothing supplied added); decide "already in it" by the harness not being Claude rather
        than by the reading's flag. A Claude reading of the main thread alone and an opencode
        reading that leaves delegated spend out both add the totals and stay lower bounds."""
        with mock.patch.dict(os.environ, {"SDLC_STUDIO_HARNESS": "claude"}):
            self._session("s1.jsonl", {"input_tokens": 60_000})
            self._open_run()
            self._append("s1.jsonl", {"input_tokens": 400_000})
            run_state.stamp_tokens(str(self.root), "report", self.transcripts)
            run_state.record_delegated_tokens(str(self.root), 250_000, agent="builder")
            run_state.record_delegated_tokens(str(self.root), 50_000, agent="reviewer")
            cap = retro.run_attributed_tokens(str(self.root), "RETRO9002",
                                              transcripts_dir=self.transcripts)
        self.assertEqual(cap["tokens"], 700_000)
        self.assertEqual((cap["measured_tokens"], cap["delegated_tokens"]), (400_000, 300_000))
        self.assertTrue(cap["lower_bound"])
        # The Claude sentence as it read before US0991, word for word.
        rid = run_state.read(str(self.root))["run_id"]
        self.assertEqual(cap["basis"], (
            f"{rid} cost AT LEAST 700,000: 400,000 MEASURED on the main thread (the "
            f"current-session total 460,000 less the 60,000 on the meter when the run opened "
            f"(input + output + cache creation; cache reads excluded)), plus 300,000 SUPPLIED "
            f"by 2 delegated agent(s), which is a figure they reported rather than one measured "
            f"here. a LOWER BOUND, not the run's cost: the meter read the main thread's "
            f"transcript and no subagent's, so any delegated work no one supplied a total for "
            f"is missing from it"))
        self.setUp()
        other = self._opencode(includes=False)
        self.assertEqual(other["tokens"], 500_000 + self.SUPPLIED)
        self.assertEqual(other["delegated_tokens"], self.SUPPLIED)
        self.assertTrue(other["lower_bound"])
        self.assertIn("MEASURED by the opencode reader", other["basis"])
        self.assertIn("the opencode reading leaves delegated agents' spend out", other["basis"])

    def _claude_open_then_opencode_stamped(self, includes: bool) -> None:
        """A run opened in a Claude session (its open stamp the only one that session holds) and
        then stamped twice by an opencode session whose reader says `includes`."""
        import types
        reading = {"tokens": 100_000, "cache_read": 0, "source": "opencode session ses-1",
                   "basis": self.BASIS, "includes_subagents": includes, "model": "m"}
        mod = types.ModuleType("stub_meter")
        mod.read = lambda root, env: dict(reading)
        patch = mock.patch.dict(sys.modules, {"lib.meter_opencode": mod})
        patch.start()
        self.addCleanup(patch.stop)
        with mock.patch.dict(os.environ, {"SDLC_STUDIO_HARNESS": "claude"}):
            self._session("s1.jsonl", {"input_tokens": 60_000})
            self._open_run()
        with mock.patch.dict(os.environ, {"SDLC_STUDIO_HARNESS": "opencode"}):
            run_state.stamp_tokens(str(self.root), "report")
            reading["tokens"] = 600_000
            run_state.stamp_tokens(str(self.root), "report")

    def _claude_close(self, *, subagents: bool) -> dict:
        """The Claude close over the s1 session, with an untagged 300 supplied. `subagents` makes
        that session's reader say it holds its subagents."""
        self._append("s1.jsonl", {"input_tokens": 400_000})
        run_state.record_delegated_tokens(str(self.root), 300, agent="builder")
        real = retro.harness_tokens
        with mock.patch.dict(os.environ, {"SDLC_STUDIO_HARNESS": "claude"}), \
                mock.patch.object(retro, "harness_tokens", lambda *a, **k: {
                    **real(*a, **k), "includes_subagents": subagents}):
            return retro.run_attributed_tokens(str(self.root), "RETRO9002",
                                               transcripts_dir=self.transcripts)

    def test_an_untagged_total_is_added_when_the_closing_session_has_no_closing_stamp(
            self) -> None:
        """AC1. MUTANTS: judge the run whole from the stamps alone, as before (the 300 is left
        out and the basis says the subagents are already in the reading); add every supplied
        total whatever the closing capture holds (see the AC2 test)."""
        self._claude_open_then_opencode_stamped(includes=True)
        cap = self._claude_close(subagents=False)
        self.assertEqual(cap["delegated_tokens"], 300, "the untagged total was dropped as "
                                                      "already counted")
        self.assertEqual(cap["tokens"], cap["measured_tokens"] + 300)
        self.assertNotIn("already in the reading", cap["basis"])
        self.assertNotIn("are not added", cap["basis"])
        self.assertTrue(cap["lower_bound"])

    def test_an_untagged_total_is_left_out_when_the_closing_capture_holds_its_subagents(
            self) -> None:
        """AC2. MUTANT: add the supplied total whatever the closing capture holds. The same
        run shape with a Claude closing capture that holds its subagents, beside an opencode
        session that does too: the untagged 300 is not added and the basis says so."""
        self._claude_open_then_opencode_stamped(includes=True)
        cap = self._claude_close(subagents=True)
        self.assertEqual(cap["delegated_tokens"], 0)
        self.assertEqual(cap["tokens"], cap["measured_tokens"])
        self.assertIn("The subagents are already in the reading", cap["basis"])
        self.assertIn("the 1 delegated total(s) supplied are not added", cap["basis"])

    def test_the_basis_says_main_thread_only_where_the_reader_does(self) -> None:
        """AC3, at the close. MUTANT: keep the Claude transcript's "MAIN-THREAD spend" and "the
        meter read the main thread's transcript" for every harness. The control: a reader whose
        own basis says main thread is quoted saying it."""
        cap = self._opencode(includes=False, supplied=False)
        self.assertIn("as the opencode reader measured it", cap["basis"])
        self.assertIn(self.BASIS, cap["basis"])
        self.assertNotIn("main thread", cap["basis"].lower().replace("-", " "))
        self.setUp()
        said = "opencode usage, main thread only"
        cap = self._opencode(includes=False, basis=said, supplied=False)
        self.assertIn(said, cap["basis"], "the reader's basis is not quoted as it was given")


class TheVelocityRecordReportsItsOwnGaps(InteractiveSprintFixture):
    """US0289 (CR0284): 65 retros on disk, 18 rows in the record, and nothing detected the
    difference. `velocity_history` reads the rows that exist and `cmd_velocity` prints them, so a
    retro that never reached the file is invisible to both - the record can rot without any
    command saying so, and a skipped accuracy write is indistinguishable from a sprint that never
    happened. The backfill is worth nothing without this: the same hole reopens the next time a
    close skips the write.
    """

    _cells = AnUnratedSprintRecordsNoTokenActual._cells

    def _retro(self, rid: str, date: str = "2026-07-20") -> None:
        (self.root / "sdlc-studio" / "retros" / f"{rid}-t.md").write_text(
            f"# {rid}: a sprint\n\n> **Date:** {date}\n> **Batch:** BG0001\n\n"
            f"## Delivered\n- shipped\n", encoding="utf-8")

    def _run(self, *argv: str) -> tuple[int, str]:
        """`retro.py` with its real exit code, which `_capture` asserts away."""
        import contextlib
        import io
        buf = io.StringIO()
        with mock.patch.object(sys, "argv", ["retro.py", "--root", str(self.root), *argv]), \
                contextlib.redirect_stdout(buf):
            rc = retro.main()
        return rc, buf.getvalue()

    def test_velocity_gaps_names_every_retro_with_no_row(self) -> None:
        self._retro("RETRO9003")
        self._retro("RETRO9004")
        self._capture("accuracy", "--id", "RETRO9002", "--write")     # one row written
        gaps = retro.velocity_gaps(str(self.root))
        self.assertEqual([g["id"] for g in gaps["gaps"]], ["RETRO9003", "RETRO9004"])
        rc, out = self._run("velocity", "--gaps")
        self.assertEqual(rc, 1, "a rotting record must not report success")
        self.assertIn("RETRO9003", out)
        self.assertIn("RETRO9004", out)
        self.assertNotIn("RETRO9002", out, "the retro that has a row is not a gap")
        # the machine-readable half exits the same way: a gate reading JSON must not be told
        # the record is clean while the report it just printed lists two holes
        rc, out = self._run("velocity", "--gaps", "--format", "json")
        self.assertEqual(rc, 1)
        self.assertEqual([g["id"] for g in json.loads(out)["gaps"]],
                         ["RETRO9003", "RETRO9004"])

    def test_a_record_with_no_gap_reports_none_and_exits_zero(self) -> None:
        self._capture("accuracy", "--id", "RETRO9002", "--write")
        rc, out = self._run("velocity", "--gaps")
        self.assertEqual(rc, 0)
        self.assertIn("no gap", out.lower())

    def test_the_window_is_bounded_so_older_retros_are_not_demanded(self) -> None:
        # the same doctrine the close-owed baseline obeys: a bound exists so adopting the
        # report does not hand the project a tail nothing can ever clear
        self._retro("RETRO9001")
        self._retro("RETRO9003")
        self._capture("accuracy", "--id", "RETRO9002", "--write")
        gaps = retro.velocity_gaps(str(self.root), since="RETRO9003")
        self.assertEqual([g["id"] for g in gaps["gaps"]], ["RETRO9003"])
        rc, out = self._run("velocity", "--gaps", "--since", "RETRO9003")
        self.assertEqual(rc, 1)
        self.assertNotIn("RETRO9001", out)

    def test_a_row_with_no_recorded_date_renders_a_dash_not_an_empty_cell(self) -> None:
        """Two retros in this repo record no Date, and an empty table cell is both ambiguous
        and a markdown-lint failure (MD060) that CI blocks on."""
        (self.root / "sdlc-studio" / "retros" / "RETRO9003-t.md").write_text(
            "# RETRO9003: a sprint\n\n> **Batch:** BG0001\n\n## Delivered\n- shipped\n",
            encoding="utf-8")
        self._capture("accuracy", "--id", "RETRO9003", "--write")
        self.assertEqual(self._cells("RETRO9003")["date"], "-")
        self.assertNotIn("|  |", retro.velocity_path(str(self.root)).read_text(encoding="utf-8"))

    def test_an_unrecoverable_total_is_a_blank_actual_with_a_reason(self) -> None:
        """AC3: a sprint whose cost cannot be recovered records a BLANK Actual and says why. A
        `0` there is a sum over an empty set of measured units published as a measurement, and
        no row in the record may carry one."""
        self._retro("RETRO9003")
        self._capture("accuracy", "--id", "RETRO9002", "--write")
        self._capture("accuracy", "--id", "RETRO9003", "--write")
        for rid in ("RETRO9002", "RETRO9003"):
            cells = self._cells(rid)
            self.assertEqual(cells["actual_tokens"], "-", f"{rid} published a figure")
            self.assertIn("not attributable", cells["note"].lower())
        text = retro.velocity_path(str(self.root)).read_text(encoding="utf-8")
        rows = [ln for ln in text.splitlines() if ln.startswith("| RETRO")]
        idx = retro._velocity_index(next(ln for ln in text.splitlines()
                                         if retro._velocity_index(ln)))
        for ln in rows:
            cells = retro.sdlc_md.table_cells(ln)
            self.assertNotEqual(cells[idx["actual_tokens"]].strip(), "0",
                                f"a zero Actual survived in: {ln}")

    def test_a_backfilled_row_records_no_forecast_it_never_made(self) -> None:
        """AC4: the row of a sprint that recorded no plan-time forecast leaves the Estimate
        empty and says UNFORECAST. Re-deriving one from the constants in force today would make
        the row read as a prediction nobody made, and a history of those cannot falsify the
        estimator that wrote it."""
        self._capture("accuracy", "--id", "RETRO9002", "--write")
        cells = self._cells()
        self.assertEqual(cells["estimate"], "-")
        self.assertEqual(cells["sample"], "unforecast")
        self.assertEqual(cells["constants"], "-", "no estimator produced a forecast here")


class AReasonSurvivesTheRowItExplains(InteractiveSprintFixture):
    """The Note column was created so a hand-written reason would stop being lost. It rescued
    the FIGURE across a re-record and left the REASON regenerated unconditionally, so a
    recorded reason was destroyed by the next write of its OWN row - the exact behaviour the
    column exists to end, reproduced inside it. Every earlier test wrote the note on one row
    and then recorded a DIFFERENT one, so the same-row case was never exercised.
    """

    _cells = AnUnratedSprintRecordsNoTokenActual._cells

    #: A live row's reason, carrying a figure recorded nowhere else in the project.
    ON_DISK = ("not-attributable: third sprint in one session, harness capture is "
               "session-cumulative; raw capture 5,672,289")

    def _row(self, note: str, actual: str = "-") -> None:
        path = retro.velocity_path(str(self.root))
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(retro.VELOCITY_HEADER + _legacy_row(
            id="RETRO9002", date="2026-07-20", units=2, measured=0, forecast=2, points=8,
            estimate=0, actual_tokens=actual, oversized=0,
            constants="TOKENS_PER_POINT=25000", sample="out-of-sample",
            note=note), encoding="utf-8")

    def test_a_recorded_reason_survives_a_rewrite_of_its_own_row(self) -> None:
        self._row(self.ON_DISK)
        self._capture("accuracy", "--id", "RETRO9002", "--write")
        self.assertIn("5,672,289", self._cells()["note"],
                      "the row's own re-record destroyed the reason recorded against it")

    def test_the_generic_reason_is_still_written_where_none_was_recorded(self) -> None:
        """The positive control: preservation must not become a refusal to write a reason at
        all, or a blank cell would go back to being indistinguishable from an oversight."""
        self._capture("accuracy", "--id", "RETRO9002", "--write")
        self.assertIn("not attributable", self._cells()["note"].lower())

    def test_filling_the_cell_drops_the_reason_it_was_blank(self) -> None:
        """The other side: a reason explains a BLANK cell. Carried onto a cell that now holds a
        figure it would contradict the number beside it."""
        self._row(self.ON_DISK)
        self._capture("accuracy", "--id", "RETRO9002", "--write", "--tokens", "800000")
        cells = self._cells()
        self.assertEqual(cells["actual_tokens"], "800,000")
        self.assertEqual(cells["note"], "-")


class ARetractionSaysItWasOne(InteractiveSprintFixture):
    """`--tokens 0` is the documented retraction: an operator withdrawing a figure they know to
    be wrong. `record_velocity` reasons about it by name, `_actual_note` did not, so the row
    published `no sprint total was supplied` about the one case where one deliberately was -
    and it reads to a human as nobody having looked yet."""

    _cells = AnUnratedSprintRecordsNoTokenActual._cells

    def test_a_retraction_is_not_published_as_an_absent_total(self) -> None:
        self._capture("accuracy", "--id", "RETRO9002", "--write", "--tokens", "800000")
        self.assertEqual(self._cells()["actual_tokens"], "800,000")
        self._capture("accuracy", "--id", "RETRO9002", "--write", "--tokens", "0")
        cells = self._cells()
        self.assertEqual(cells["actual_tokens"], "-", "the retraction must clear the cell")
        self.assertNotIn("no sprint total was supplied", cells["note"],
                         "a total was supplied, as 0, on purpose")
        self.assertIn("retract", cells["note"].lower())

    def test_a_retraction_replaces_the_reason_the_row_was_carrying(self) -> None:
        """The interaction with the preservation above: preserving a reason must not outrank
        this run's own statement, or a retraction would be recorded under the old reason."""
        AReasonSurvivesTheRowItExplains._row(self, AReasonSurvivesTheRowItExplains.ON_DISK,
                                             actual="800,000")
        self._capture("accuracy", "--id", "RETRO9002", "--write", "--tokens", "0")
        cells = self._cells()
        self.assertEqual(cells["actual_tokens"], "-")
        self.assertIn("retract", cells["note"].lower())
        self.assertNotIn("5,672,289", cells["note"])


class TheActualCellSaysWhereItsFigureCameFrom(InteractiveSprintFixture):
    """A sprint-level total is either read off the harness meter or typed in by an operator,
    and the history recorded no difference between them, so a typed number reached the plan's
    cost picture reading exactly like a measured one. The Source column is the same
    claim-versus-measurement mark the mutation ledger carries."""

    _cells = AnUnratedSprintRecordsNoTokenActual._cells
    #: A capture of this session's main thread, which has no subagent transcript.
    HARNESS = f"{retro.SOURCE_HARNESS} ({retro.SOURCE_BASIS_MAIN_THREAD})"

    def test_a_typed_total_is_recorded_as_supplied(self) -> None:
        self._capture("accuracy", "--id", "RETRO9002", "--write", "--tokens", "800000")
        self.assertEqual(self._cells()["source"], retro.SOURCE_SUPPLIED)

    def test_a_harness_capture_is_recorded_as_a_capture(self) -> None:
        self._session("s1.jsonl", {"input_tokens": 60_000})
        self._open_run()
        self._append("s1.jsonl", {"input_tokens": 800_000})
        self._capture("accuracy", "--id", "RETRO9002", "--write", "--tokens-from-harness")
        cells = self._cells()
        self.assertEqual(cells["actual_tokens"], "800,000")
        self.assertEqual(cells["source"], self.HARNESS)

    def test_a_reused_capture_keeps_the_source_it_was_recorded_under(self) -> None:
        """The close re-runs against a row it already filled. Reusing the figure while
        restamping its source `supplied` would convert a measurement into a claim."""
        self._session("s1.jsonl", {"input_tokens": 60_000})
        self._open_run()
        self._append("s1.jsonl", {"input_tokens": 800_000})
        self._capture("accuracy", "--id", "RETRO9002", "--write", "--tokens-from-harness")
        self._capture("accuracy", "--id", "RETRO9002", "--write", "--tokens-from-harness")
        self.assertEqual(self._cells()["source"], self.HARNESS)

    def test_a_row_written_before_the_column_existed_records_no_source(self) -> None:
        """Unrecorded is its own answer. Back-filling one would invent provenance for every
        historical row at once, which is the failure being fixed."""
        path = retro.velocity_path(str(self.root))
        path.parent.mkdir(parents=True, exist_ok=True)
        # the table exactly as it stood before the column was added, header included
        path.write_text(
            "| Retro | Date | Units | Measured | Forecast | Points | Estimate (tokens, "
            "plan-time) | Actual (tokens) | Ratio (est/actual) | Tokens/pt | Oversized | "
            "Wall (s) | Constants | Sample | Model | Note |\n"
            + "| --- " * 16 + "|\n"
            "| RETRO9002 | 2026-07-20 | 2 | 0 | 2 | 8 | 0 | 800,000 | - | 100,000 | 0 | - | "
            "- | - | - | - |\n", encoding="utf-8")
        row = retro.velocity_history(str(self.root))[0]
        self.assertEqual(row["actual_tokens"], 800_000)
        self.assertIsNone(row["source"])

    def test_a_per_unit_sum_is_recorded_as_telemetry(self) -> None:
        """The strongest of the three, and the one that must not be confused with a typed
        sprint total: every unit carried its own record."""
        import telemetry as tel
        tel.record_forecasts(str(self.root), [
            {"id": uid, "tokens": 400_000, "points": 4, "seed": 0, "seed_source": "none",
             "constants": {"TOKENS_PER_POINT": 25_000},
             "planned_at": "2026-07-20T09:00:00+00:00"} for uid in ("BG0001", "BG0002")])
        path = self.root / "sdlc-studio" / ".local" / "telemetry.jsonl"
        with path.open("a", encoding="utf-8") as fh:
            for uid, spend in (("BG0001", 300_000), ("BG0002", 500_000)):
                fh.write(json.dumps({"id": uid, "type": "bug", "tokens": spend,
                                     "model": "m1"}) + "\n")
        self._capture("accuracy", "--id", "RETRO9002", "--write")
        cells = self._cells()
        self.assertEqual(cells["actual_tokens"], "800,000")
        self.assertEqual(cells["source"], retro.SOURCE_PER_UNIT)


class PartialMeasurementIsExcludedFromTheRate(AccuracyBase):
    """BG0218's guard rail: once the Points column is the DELIVERED series, a sprint whose
    token sum covers only SOME units must not divide that partial sum by the full points."""

    def test_partially_measured_sprint_carries_points_but_no_rate(self) -> None:
        self.forecast("BG0001", points={"BG0001": 2})
        self.telemetry({"id": "BG0001", "type": "bug", "tokens": 50_000, "model": "m1"})
        retro.record_velocity(str(self.root), self.accuracy())
        row = retro.velocity_history(str(self.root))[0]
        self.assertEqual(row["points"], 2)          # the series still records what was sized
        self.assertEqual((row["units"], row["measured"]), (3, 1))
        rate = retro.measured_rate(str(self.root))
        self.assertIsNone(rate["tokens_per_point"],
                          "1 of 3 measured: the tokens describe a subset of the points")
        self.assertEqual(rate["by_model"], {})


class VelocityRowTests(unittest.TestCase):
    """BG0495: the velocity row understated twice, and in the same direction both times.

    RETRO0089 published 4.96 points/elapsed-hour for a run planned at 152 points over about 15
    hours. The numerator counted only ACCEPTED points - 76 of 148, with 72 points of committed,
    working code sitting at `Ready` because the review had rejected it - so a rejected sprint
    read as a slow one. The denominator was a 15.3h span reporting `0.0h idle INSIDE it, from 0
    recorded gap(s)` for an interactive session containing six nine-minute suite runs and long
    periods with nobody at the keyboard: zero gaps is no measurement of idle, not an absence of
    it. Together they pushed the ratio far below the operator's own felt heuristic, which is
    what made it visible.
    """

    RETRO = """# RETRO-9600: a rejected sprint

> **Date:** 2026-08-05
> **Batch:** BG0601, BG0602
> **Goal:** measure it honestly

## Delivered
- BG0601 - accepted
## What went well
- it shipped
## What was hard / what stalled
- one unit was rejected
## Lessons
- report both numerators
## Actions raised
| Finding | Disposition |
| --- | --- |
| nothing | declined: clean |
"""

    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.addCleanup(self.tmp.cleanup)
        for d in ("retros", "bugs", "reviews", ".local"):
            (self.root / "sdlc-studio" / d).mkdir(parents=True, exist_ok=True)
        (self.root / "sdlc-studio" / "retros" / "RETRO9600-t.md").write_text(
            self.RETRO, encoding="utf-8")

    def _bug(self, uid: str, status: str, points: int) -> None:
        (self.root / "sdlc-studio" / "bugs" / f"{uid}-a.md").write_text(
            f"# {uid}: a unit\n\n> **Status:** {status}\n> **Severity:** Medium\n"
            f"> **Points:** {points}\n\n## Summary\nA unit.\n", encoding="utf-8")

    def _verdict(self, uid: str) -> None:
        """A recorded delivery verdict - the evidence that this unit's diff EXISTS. Status
        cannot say so: a rejected story returns to `Ready`, where it is indistinguishable from
        one nobody has started."""
        import critic
        critic.record_verdict(str(self.root), uid, "REJECT", reviewer="seat-a",
                              author="seat-b", issues="it did not discriminate")

    def _run(self, *, ended: str | None = "2026-08-05T02:00:00Z", gaps=None) -> None:
        state = {"schema": 1, "run_id": "RUN-9600", "started_at": "2026-08-05T00:00:00Z",
                 "ended_at": ended, "outcome": "closed", "goal": "done",
                 "batch": ["BG0601", "BG0602"]}
        if gaps:
            import telemetry
            state[telemetry.IDLE_GAPS] = gaps
        p = self.root / "sdlc-studio" / ".local" / "run-state.json"
        p.write_text(json.dumps(state), encoding="utf-8")

    def _acc(self) -> dict:
        return retro.accuracy(str(self.root), "RETRO9600")

    def test_delivered_and_accepted_points_are_reported_separately(self) -> None:
        """AC1. Mutant: report the terminal sum alone under the bare label `points` - a sprint
        that wrote 8 and had 5 rejected reads as one that delivered 3."""
        self._bug("BG0601", "Fixed", 3)
        self._bug("BG0602", "Open", 5)
        self._verdict("BG0602")
        self._run()
        b = self._acc()["batch"]
        self.assertEqual(b["accepted_points"], 3)
        self.assertEqual(b["written_points"], 8)
        self.assertEqual(b["unaccepted_points"], 5)
        self.assertEqual(b["unaccepted_ids"], ["BG0602"])
        # and the row an operator reads names both, with the rejected unit
        text = "\n".join(retro._points_lines(self._acc()))
        self.assertIn("ACCEPTED", text)
        self.assertIn("WROTE 8", text)
        self.assertIn("BG0602", text)

    def test_a_unit_nobody_reviewed_is_not_counted_as_written(self) -> None:
        """The negative control, without which `written` is just `planned` renamed. A unit that
        was never reviewed has no diff to show for itself, whatever its status says. Mutant:
        count every non-terminal unit - an unstarted story inflates the output figure, and the
        row over-claims in exactly the direction this bug exists to stop."""
        self._bug("BG0601", "Fixed", 3)
        self._bug("BG0602", "Open", 5)          # no verdict recorded
        self._run()
        b = self._acc()["batch"]
        self.assertEqual((b["accepted_points"], b["written_points"]), (3, 3))
        self.assertEqual(b["unaccepted_ids"], [])

    def test_a_zero_idle_span_is_labelled_a_calendar_span(self) -> None:
        """AC2. Mutant: keep the unqualified label - a 2h calendar span with no idle deducted
        is published as though it measured working time."""
        self._bug("BG0601", "Fixed", 3)
        self._bug("BG0602", "Fixed", 5)
        self._run()
        b = self._acc()["batch"]
        self.assertEqual(b["sprint_elapsed_idle_gaps"], 0)
        self.assertIn("CALENDAR SPAN", "\n".join(retro._points_lines(self._acc())))

    def test_a_recorded_gap_is_not_labelled_a_calendar_span(self) -> None:
        """The positive control for AC2: a run that DID measure its idle must not be told its
        figure is unqualified. Mutant: print the qualifier unconditionally - it becomes noise
        and stops distinguishing anything."""
        self._bug("BG0601", "Fixed", 3)
        self._bug("BG0602", "Fixed", 5)
        self._run(gaps=[{"from": "2026-08-05T00:30:00Z", "to": "2026-08-05T01:00:00Z",
                         "reason": "operator away"}])
        b = self._acc()["batch"]
        self.assertEqual(b["sprint_elapsed_idle_gaps"], 1)
        self.assertNotIn("CALENDAR SPAN", "\n".join(retro._points_lines(self._acc())))

    def test_a_row_without_wall_clock_reports_unmeasured(self) -> None:
        """AC3. This behaviour PREDATES the bug and is pinned rather than built: no VELOCITY.md
        row since RETRO0027 carries a wall-clock, so absence is the common case and must stay
        visible. Mutant: divide by a defaulted elapsed - every unmeasured run acquires a
        velocity nobody measured."""
        self._bug("BG0601", "Fixed", 3)
        self._bug("BG0602", "Fixed", 5)
        self._run(ended=None)                    # an OPEN run has no measured elapsed
        b = self._acc()["batch"]
        self.assertIsNone(b["points_per_elapsed_hour"])
        self.assertIn("UNMEASURED", "\n".join(retro._points_lines(self._acc())))

    def test_historical_rows_are_preserved_and_marked(self) -> None:
        """AC5. The Written column is ADDED, never back-filled: a row written before it exists
        records no written figure, and that is an absence rather than a claim that nothing was
        rejected. Mutant: recompute the file on write - the before-and-after baseline this
        sprint is judged on disappears, and LL0028 says a migration is attacked, not re-read."""
        legacy = (
            "# Velocity history\n\n"
            "| Retro | Date | Units | Measured | Forecast | Points | "
            "Estimate (tokens, plan-time) | Actual (tokens) | Ratio (est/actual) | Wall (s) | "
            "Constants | Sample | Model |\n"
            "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |\n"
            "| RETRO0024 | 2026-07-14 | 6 | 6 | 6 | 12 | 1,285,000 | 384,278 | 3.34x | 1,848 | "
            "base=50000 tpc=5000 | in-sample | claude-opus-4-8 |\n")
        retro.velocity_path(str(self.root)).write_text(legacy, encoding="utf-8")
        self._bug("BG0601", "Fixed", 3)
        self._bug("BG0602", "Open", 5)
        self._verdict("BG0602")
        self._run()
        retro.record_velocity(str(self.root), self._acc())
        rows = {r["id"]: r for r in retro.velocity_history(str(self.root))}
        old = rows["RETRO0024"]
        self.assertEqual((old["units"], old["points"], old["estimate"], old["actual_tokens"]),
                         (6, 12, 1_285_000, 384_278),
                         "the legacy row's numbers shifted when the column was added")
        self.assertIsNone(old.get("written_points"), "a written figure was invented for a row "
                                                     "that recorded none")
        self.assertEqual(rows["RETRO9600"]["written_points"], 8)

    def test_the_header_and_the_row_writer_enumerate_the_same_columns(self) -> None:
        """LL0013, found the hard way while adding this column: the header row and the writer's
        f-string are two enumerations of one schema, and nothing made them agree. Adding
        `Written` to the header alone silently shifted every cell after it in every historical
        row - the estimate column read back the actual, and the actual read back the ratio.
        Mutant: drop one cell from the writer - the counts differ and this reddens.
        """
        header = [c for c in retro.VELOCITY_HEADER.splitlines() if c.startswith("| Retro |")][0]
        self._bug("BG0601", "Fixed", 3)
        self._bug("BG0602", "Fixed", 5)
        self._run()
        retro.record_velocity(str(self.root), self._acc())
        written = retro.velocity_path(str(self.root)).read_text(encoding="utf-8")
        row = [ln for ln in written.splitlines() if ln.startswith("| RETRO9600 |")][0]
        self.assertEqual(len(sdlc_md.table_cells(header)), len(sdlc_md.table_cells(row)),
                         "the header and the row writer disagree about how many columns "
                         "VELOCITY.md has")


class VelocityIsMeasuredInPoints(AccuracyBase):
    """Points delivered per sprint - the number an agile team actually plans with - and the
    tokens-per-point rate read back OUT of that history, never a constant."""

    def test_points_delivered_are_recorded_and_the_rate_is_derived_from_them(self) -> None:
        self.forecast("BG0001", "CR0001", "CR0002", points={"BG0001": 2, "CR0001": 3,
                                                            "CR0002": 5})
        self.telemetry(
            {"id": "BG0001", "type": "bug", "tokens": 50_000, "model": "m1"},
            {"id": "CR0001", "type": "cr", "tokens": 75_000, "model": "m1"},
            {"id": "CR0002", "type": "cr", "tokens": 125_000, "model": "m1"},
        )
        res = self.accuracy()
        self.assertEqual(res["batch"]["points"], 10)
        retro.record_velocity(str(self.root), res)

        row = retro.velocity_history(str(self.root))[0]
        self.assertEqual(row["points"], 10, "the sprint's velocity, in points")
        self.assertEqual(row["actual_tokens"], 250_000)

        # The rate is a quotient of the history, and it matches the measured actuals exactly.
        rate = retro.measured_rate(str(self.root))
        self.assertEqual(rate["by_model"]["m1"]["tokens_per_point"], 25_000)
        self.assertEqual(rate["by_model"]["m1"]["points"], 10)
        self.assertEqual(rate["tokens_per_point"], 25_000)
        self.assertEqual(res["batch"]["oversized"], [],
                         "every unit was at or below the threshold - nothing to flag")

    def test_a_history_with_no_points_yields_no_rate_and_invents_nothing(self) -> None:
        """The whole guard against a hardcoded constant: with nothing measured there is no
        rate, and the report says so rather than quoting a number from somewhere else."""
        self.forecast("BG0001")
        self.telemetry({"id": "BG0001", "type": "bug", "tokens": 50_000, "model": "m1"})
        retro.record_velocity(str(self.root), self.accuracy())
        rate = retro.measured_rate(str(self.root))
        self.assertIsNone(rate["tokens_per_point"])
        self.assertEqual(rate["by_model"], {})

    def test_the_rate_is_never_pooled_across_models(self) -> None:
        # fully measured (BG0218: a partial sprint is excluded before pooling is even asked)
        self.forecast("BG0001", "CR0001", "CR0002",
                      points={"BG0001": 2, "CR0001": 2, "CR0002": 2})
        self.telemetry(
            {"id": "BG0001", "type": "bug", "tokens": 40_000, "model": "small"},
            {"id": "CR0001", "type": "cr", "tokens": 40_000, "model": "large"},
            {"id": "CR0002", "type": "cr", "tokens": 40_000, "model": "large"},
        )
        retro.record_velocity(str(self.root), self.accuracy())
        rate = retro.measured_rate(str(self.root))
        self.assertIsNone(rate["tokens_per_point"],
                          "a rate pooled across two models describes neither of them")
        # US0869: the mixed-model row is skipped and named, not a refusal of the record
        self.assertEqual(rate["skipped"], [retro.velocity_history(str(self.root))[0]["id"]])

    def test_the_rate_is_tagged_with_the_project_its_cell_belongs_to(self) -> None:
        """CR0270: the rate is a per-(project, model) quantity. A single VELOCITY.md is one
        project, resolved from the repo and stamped on the result and every cell, so a figure
        lifted out of here is never mistaken for a different project's."""
        import telemetry as tel
        # fully measured (BG0218: a partially measured sprint no longer reaches the rate)
        self.forecast("BG0001", "CR0001", "CR0002",
                      points={"BG0001": 2, "CR0001": 3, "CR0002": 5})
        self.telemetry(
            {"id": "BG0001", "type": "bug", "tokens": 50_000, "model": "m1"},
            {"id": "CR0001", "type": "cr", "tokens": 75_000, "model": "m1"},
            {"id": "CR0002", "type": "cr", "tokens": 125_000, "model": "m1"},
        )
        retro.record_velocity(str(self.root), self.accuracy())
        rate = retro.measured_rate(str(self.root))
        project = tel.project_name(str(self.root))
        self.assertEqual(rate["project"], project)
        self.assertEqual(rate["by_model"]["m1"]["project"], project)

    def test_an_old_row_survives_the_points_columns(self) -> None:
        """LL0028: the migration is ATTACKED, not re-read. A VELOCITY.md written before points
        existed must keep every number it recorded when a new row is appended beside it."""
        legacy = (
            "# Velocity history\n\n"
            "| Retro | Date | Units | Measured | Forecast | Estimate (tokens, plan-time) | "
            "Actual (tokens) | Ratio (est/actual) | Wall (s) | Constants | Sample | Model |\n"
            "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |\n"
            "| RETRO0024 | 2026-07-14 | 6 | 6 | 6 | 1,285,000 | 384,278 | 3.34x | 1,848 | "
            "base=50000 tpc=5000 | in-sample | claude-opus-4-8 |\n")
        retro.velocity_path(str(self.root)).write_text(legacy, encoding="utf-8")

        self.forecast("BG0001", points={"BG0001": 2})
        self.telemetry({"id": "BG0001", "type": "bug", "tokens": 50_000, "model": "m1"})
        retro.record_velocity(str(self.root), self.accuracy())

        rows = {r["id"]: r for r in retro.velocity_history(str(self.root))}
        old = rows["RETRO0024"]
        self.assertEqual((old["units"], old["measured"], old["forecast"]), (6, 6, 6))
        self.assertEqual((old["estimate"], old["actual_tokens"]), (1_285_000, 384_278))
        self.assertEqual(old["ratio"], 3.34)
        self.assertEqual(old["wall_time_s"], 1848)
        self.assertEqual(old["constants"],
                         {"BASE_TOKEN_BUDGET": 50_000, "TOKENS_PER_COGNITIVE": 5_000})
        self.assertEqual(old["model"], "claude-opus-4-8")
        self.assertIsNone(old["points"], "a sprint that recorded no points reports none")
        self.assertEqual(rows["RETRO9000"]["points"], 2)


class AUnitAboveTheSplitThresholdIsFlagged(AccuracyBase):
    """A 13 is a legal estimate and a TRIAGE failure. The retro says so, with the evidence:
    its tokens-per-point against the rest of the batch. That is what makes the decomposition
    rule answerable each sprint instead of an article of faith."""

    def setUp(self) -> None:
        super().setUp()
        self.forecast("BG0001", "CR0001", "CR0002",
                      points={"BG0001": 3, "CR0001": 5, "CR0002": 13})
        self.telemetry(
            {"id": "BG0001", "type": "bug", "tokens": 75_000, "model": "m1"},
            {"id": "CR0001", "type": "cr", "tokens": 125_000, "model": "m1"},
            {"id": "CR0002", "type": "cr", "tokens": 130_000, "model": "m1"},
        )

    def test_the_oversized_unit_is_named_with_its_rate(self) -> None:
        b = self.accuracy()["batch"]
        over = b["oversized"]
        self.assertEqual([u["id"] for u in over], ["CR0002"])
        self.assertEqual(over[0]["points"], 13)
        self.assertEqual(over[0]["tokens_per_point"], 10_000)
        # And the rate of everything else, to price the miss against.
        self.assertEqual(b["tokens_per_point_within"], 25_000)

    def test_the_written_retro_says_it_should_have_been_split(self) -> None:
        block = retro.accuracy_block(self.accuracy())
        self.assertIn("CR0002", block)
        self.assertIn("should have been split", block.lower())
        self.assertIn("10,000", block, "its tokens-per-point is stated, not merely asserted")
        self.assertIn("25,000", block, "against the rate of the units at or below the threshold")

    def test_the_oversized_unit_still_counts_toward_the_velocity(self) -> None:
        """It is flagged, not disqualified. The team delivered 21 points; the sprint's rate is
        dragged by the 13, and the row says which units dragged it."""
        res = self.accuracy()
        self.assertEqual(res["batch"]["points"], 21)
        retro.record_velocity(str(self.root), res)
        self.assertEqual(retro.velocity_history(str(self.root))[0]["oversized"], 1)


# ---------------------------------------------------------------------------
# BG0133: the estimate is what was PREDICTED, never what is now computed.
# ---------------------------------------------------------------------------

PLANNED_RETRO = """# RETRO-9100: a planned sprint

> **Date:** 2026-07-15
> **Batch:** BG0101, BG0102

## Delivered
- BG0101 - shipped
## What went well
- it was planned and measured
## What was hard / what stalled
- nothing
## Lessons
- record the forecast when it is made
## Actions raised
| Finding | Disposition |
| --- | --- |
| nothing to raise | declined: clean sprint |
"""

# A source file the groomed CR points its Affects at, so the batch has something to touch.
COMPLEX_SRC = """def f(a, b, c):
    for i in range(a):
        if i > b:
            while c:
                if i % 2:
                    c -= 1
                else:
                    break
        elif i < c:
            try:
                b += i
            except ValueError:
                b = 0
    return b
"""

GROOMED_BUG = """# BG{num}: a unit

> **Status:** Open
> **Severity:** Medium
> **Affects:** src/{name}.py
> **Points:** 3

## Summary
A unit of work.

## Acceptance Criteria

### AC1: it behaves as recorded

- **Given** the recorded state
- **Verify:** shell true
"""


class TheEstimateIsTheOneThatWasPredicted(unittest.TestCase):
    """BG0133, the load-bearing case.

    Plan a batch through the PUBLIC path, then CHANGE the forecast constants, then run
    `accuracy`. The reported estimate must be UNMOVED. If moving the constants moves a past
    sprint's estimate, the loop is re-deriving the forecast at judgement time from the very
    constants it is meant to be judging, and it can never falsify its own estimator - which is
    exactly how a recorded 5.2x miss was erased by the recalibration it caused.
    """

    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.addCleanup(self.tmp.cleanup)
        (self.root / "sdlc-studio" / "retros").mkdir(parents=True)
        (self.root / "sdlc-studio" / ".local").mkdir(parents=True)
        bugs = self.root / "sdlc-studio" / "bugs"
        bugs.mkdir(parents=True)
        src = self.root / "src"
        src.mkdir()
        for num, name in (("0101", "a"), ("0102", "b")):
            (src / f"{name}.py").write_text(COMPLEX_SRC, encoding="utf-8")
            (bugs / f"BG{num}-x.md").write_text(
                GROOMED_BUG.format(num=num, name=name), encoding="utf-8")
        (self.root / "sdlc-studio" / "retros" / "RETRO9100-t.md").write_text(
            PLANNED_RETRO, encoding="utf-8")

    def plan(self, write: bool = True) -> int:
        """The public path: `sprint plan`, exactly as an operator runs it. Written by default:
        only the plan that opens the run records its forecast (BG0860), a preview none."""
        import sprint
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            rc = sprint.main(["plan", "--bugs", "Open", "--root", str(self.root),
                              "--order", "wsjf", "--no-fetch", "--skip-personas",
                              *(["--write"] if write else [])])
        self.assertEqual(rc, 0, err.getvalue())
        return rc

    def measure(self) -> None:
        path = self.root / "sdlc-studio" / ".local" / "telemetry.jsonl"
        path.write_text(
            json.dumps({"id": "BG0101", "type": "bug", "tokens": 90_000, "wall_time_s": 300})
            + "\n"
            + json.dumps({"id": "BG0102", "type": "bug", "tokens": 60_000, "wall_time_s": 200})
            + "\n", encoding="utf-8")

    def accuracy(self) -> dict:
        return retro.accuracy(str(self.root), "RETRO9100")

    def test_changing_the_constants_does_not_move_a_recorded_forecast(self) -> None:
        import sprint
        self.plan()          # the forecast is RECORDED here, by the plan that made it
        self.measure()
        before = self.accuracy()
        self.assertEqual(before["n_measured"], 2)
        self.assertGreater(before["batch"]["estimate"], 0)

        # Now RECALIBRATE - move the tokens-per-point rate the estimator forecasts with. Every
        # past sprint's estimate must be unmoved: it is a record of what was predicted, not a
        # function of today's rate.
        with mock.patch.object(sprint, "POINTS_RATE_SEED", 60_000):
            after = self.accuracy()

        self.assertEqual(after["batch"]["estimate"], before["batch"]["estimate"],
                         "the recorded plan-time forecast moved when the constants changed - "
                         "the report is re-deriving the estimate, so it can never falsify it")
        self.assertEqual(after["batch"]["ratio"], before["batch"]["ratio"])
        for uid in ("BG0101", "BG0102"):
            a = next(u for u in after["units"] if u["id"] == uid)
            b = next(u for u in before["units"] if u["id"] == uid)
            self.assertEqual(a["estimate"], b["estimate"])
            self.assertEqual(a["ratio"], b["ratio"])

    def test_the_recorded_forecast_is_the_one_the_plan_actually_quoted(self) -> None:
        """Not merely stable - CORRECT. The estimate the retro reports must equal the number
        the planner forecast for that unit at plan time."""
        import sprint
        out = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(io.StringIO()):
            sprint.main(["plan", "--bugs", "Open", "--root", str(self.root),
                         "--order", "wsjf", "--no-fetch", "--skip-personas",
                         "--format", "json", "--write"])
        # The written plan's own record of what it quoted (its stdout carries the run lines too).
        planned = json.loads((self.root / "sdlc-studio" / ".local" / "sprint-plan.json")
                             .read_text(encoding="utf-8"))["token_forecast"]["per_unit"]
        self.measure()
        res = self.accuracy()
        for u in res["units"]:
            self.assertEqual(u["estimate"], planned[u["id"]])
        self.assertEqual(res["batch"]["estimate"], sum(planned.values()))

    def test_the_written_plan_records_the_forecast_and_a_preview_does_not(self) -> None:
        """The plan that opens the run records the forecast the retro judges; a preview
        records nothing (BG0860), because the log keeps a unit's FIRST record and a preview's
        row would win over the plan's own.

        And it is recorded where git can see it. A forecast written only to the gitignored
        `.local/` state dir does not exist for anyone but the machine that planned the sprint."""
        import telemetry as tel
        self.plan(write=False)
        recorded = tel.forecasts_path(self.root)
        self.assertFalse(recorded.exists(), "a preview recorded a forecast")
        self.assertFalse((self.root / "sdlc-studio" / ".local" / "sprint-plan.json").exists(),
                         "a preview wrote the plan artefact")
        self.plan()
        self.assertTrue(recorded.exists(), "the written plan recorded no forecast")
        self.assertNotIn(".local", recorded.parts)
        self.assertEqual(set(tel.forecasts(self.root)), {"BG0101", "BG0102"})

    def test_a_replan_after_the_fact_cannot_rewrite_what_was_predicted(self) -> None:
        """First wins. Re-planning a batch once the work is done must not let the estimator
        re-forecast it with hindsight (or with new constants)."""
        import sprint
        self.plan()
        self.measure()
        first = self.accuracy()["batch"]["estimate"]
        self.assertGreater(first, 0)
        # A second written plan, in a run of its own, with a different rate, after the work is
        # done. The first run's state is cleared so `--write` may open the second.
        (self.root / "sdlc-studio" / ".local" / "run-state.json").unlink()
        with mock.patch.object(sprint, "POINTS_RATE_SEED", 60_000):
            self.plan()
        self.assertEqual(self.accuracy()["batch"]["estimate"], first,
                         "a later plan overwrote what was predicted before the work started")


class SilenceOnTheEstimateSideIsNotEvidenceEither(unittest.TestCase):
    """The mirror of SilenceIsNotAMeasurement. A unit whose plan-time forecast was never
    recorded is UNFORECAST: named, excluded from BOTH sides of the ratio, and counted in the
    coverage line. It is never quietly re-derived, and never counted as accurate."""

    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.addCleanup(self.tmp.cleanup)
        for d in ("retros", "bugs", "change-requests", ".local"):
            (self.root / "sdlc-studio" / d).mkdir(parents=True, exist_ok=True)
        (self.root / "sdlc-studio" / "retros" / "RETRO9000-t.md").write_text(
            BATCH_RETRO, encoding="utf-8")
        (self.root / "sdlc-studio" / "bugs" / "BG0001-a.md").write_text(
            UNIT.format(prefix="BG", num="0001"), encoding="utf-8")
        for n in ("0001", "0002"):
            (self.root / "sdlc-studio" / "change-requests" / f"CR{n}-a.md").write_text(
                UNIT.format(prefix="CR", num=n), encoding="utf-8")
        self.telemetry(
            {"id": "BG0001", "type": "bug", "tokens": 50_000, "wall_time_s": 100},
            {"id": "CR0001", "type": "cr", "tokens": 40_000, "wall_time_s": 80},
            {"id": "CR0002", "type": "cr", "tokens": 30_000, "wall_time_s": 60},
        )

    def telemetry(self, *records: dict) -> None:
        (self.root / "sdlc-studio" / ".local" / "telemetry.jsonl").write_text(
            "".join(json.dumps(r) + "\n" for r in records), encoding="utf-8")

    def forecast(self, *records: dict) -> None:
        import telemetry as tel
        tel.record_forecasts(str(self.root), list(records))

    def accuracy(self) -> dict:
        return retro.accuracy(str(self.root), "RETRO9000")

    def unit(self, res: dict, uid: str) -> dict:
        return next(u for u in res["units"] if u["id"] == uid)

    def test_a_unit_with_no_recorded_forecast_is_reported_unforecast(self) -> None:
        self.forecast({"id": "BG0001", "tokens": 50_000, "seed": 0,
                       "constants": {"BASE_TOKEN_BUDGET": 50_000,
                                     "TOKENS_PER_COGNITIVE": 600}})
        res = self.accuracy()
        self.assertEqual(res["n_units"], 3, "an unforecast unit must not vanish from the batch")
        self.assertEqual(res["n_forecast"], 1)
        self.assertEqual(res["unforecast"], ["CR0001", "CR0002"])
        for uid in ("CR0001", "CR0002"):
            u = self.unit(res, uid)
            self.assertEqual(u["state"], "unforecast")
            self.assertIsNone(u["estimate"], "an unforecast unit must not be handed an estimate")
            self.assertIsNone(u["ratio"])
            self.assertTrue(u["reason"])

    def test_an_unforecast_unit_is_excluded_from_both_sides_of_the_ratio(self) -> None:
        self.forecast({"id": "BG0001", "tokens": 50_000, "seed": 0,
                       "constants": {"BASE_TOKEN_BUDGET": 50_000,
                                     "TOKENS_PER_COGNITIVE": 600}})
        b = self.accuracy()["batch"]
        self.assertEqual(b["estimate"], 50_000)
        self.assertEqual(b["actual_tokens"], 50_000,
                         "a measured-but-unforecast unit's ACTUAL must stay out too - it has "
                         "no prediction to judge")
        self.assertEqual(b["ratio"], 1.0)

    def test_a_wholly_unforecast_batch_reports_no_ratio(self) -> None:
        res = self.accuracy()
        self.assertEqual(res["n_forecast"], 0)
        self.assertIsNone(res["batch"]["ratio"],
                          "zero recorded forecasts must not report an accuracy")

    def test_the_written_block_says_unforecast_out_loud(self) -> None:
        block = retro.accuracy_block(self.accuracy())
        self.assertIn("UNFORECAST", block)
        self.assertIn("0 of 3", block)


class TrainingErrorIsNotEvidence(unittest.TestCase):
    """A sprint whose actuals the constants in force were FITTED to cannot validate them. Its
    ratio lands near 1.0x by construction. It must be labelled IN-SAMPLE and kept out of every
    accuracy figure quoted to the operator as evidence."""

    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.addCleanup(self.tmp.cleanup)
        (self.root / "sdlc-studio" / "retros").mkdir(parents=True)

    def velocity(self, *rows: str) -> None:
        import sprint
        # Rendered through the PUBLIC cell writer, not a hand-built string: the estimator's
        # shape has changed twice, and a test that spells its keys out re-breaks every time.
        c = sprint.forecast_constants(self.root)
        head = ("| Retro | Date | Units | Measured | Forecast | Estimate (tokens, plan-time) | "
                "Actual (tokens) | Ratio (est/actual) | Wall (s) | Constants | Sample |\n"
                "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |\n")
        body = "".join(r.format(cur=retro.constants_cell(c)) for r in rows)
        (self.root / "sdlc-studio" / "retros" / "VELOCITY.md").write_text(
            head + body, encoding="utf-8")

    def test_an_in_sample_row_is_excluded_from_the_reported_accuracy(self) -> None:
        import sprint
        fitted = sprint.CALIBRATION_FIT_RETROS[0]
        self.velocity(
            "| " + fitted + " | 2026-07-14 | 6 | 6 | 6 | 418,800 | 384,278 | 1.09x | 1,848 | "
            "{cur} | in-sample |\n")
        cal = sprint.calibration(self.root)
        self.assertEqual(cal["sprints"], 0, "a training-error row is not an out-of-sample sprint")
        self.assertEqual(cal["ratios"], [])
        self.assertEqual(cal["in_sample"], 1)
        self.assertEqual((cal["low"], cal["high"]),
                         (round(1 - sprint.FORECAST_BAND, 2), round(1 + sprint.FORECAST_BAND, 2)),
                         "an in-sample ratio must not even widen the band")

    def test_the_planner_quotes_the_out_of_sample_figure_not_the_training_fit(self) -> None:
        import sprint
        fitted = sprint.CALIBRATION_FIT_RETROS[0]
        self.velocity(
            "| " + fitted + " | 2026-07-14 | 6 | 6 | 6 | 1,285,000 | 384,278 | 3.34x | 1,848 | "
            "base=50000 tpc=5000 | in-sample |\n",
            "| RETRO9001 | 2026-07-15 | 5 | 5 | 5 | 352,600 | 642,358 | 0.55x | 3,157 | "
            "{cur} | out-of-sample |\n")
        cal = sprint.calibration(self.root)
        self.assertEqual(cal["ratios"], [0.55],
                         "only the sprint forecast BEFORE the fit, by the constants in force, "
                         "is evidence about the estimator")
        out = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(io.StringIO()):
            sprint.main(["plan", "--crs", "Proposed", "--root", str(self.root),
                         "--no-fetch", "--skip-personas"])
        line = next(ln for ln in out.getvalue().splitlines() if "Calibration:" in ln)
        self.assertIn("0.55x", line)
        self.assertNotIn("1.09x", line)
        self.assertIn("out-of-sample", line)

    def test_with_no_out_of_sample_row_the_planner_says_so_rather_than_quoting_the_fit(self) -> None:
        import sprint
        fitted = sprint.CALIBRATION_FIT_RETROS[0]
        self.velocity(
            "| " + fitted + " | 2026-07-14 | 6 | 6 | 6 | 418,800 | 384,278 | 1.09x | 1,848 | "
            "{cur} | in-sample |\n")
        out = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(io.StringIO()):
            sprint.main(["plan", "--crs", "Proposed", "--root", str(self.root),
                         "--no-fetch", "--skip-personas"])
        line = next(ln for ln in out.getvalue().splitlines() if "Calibration:" in ln)
        self.assertIn("no out-of-sample evidence", line)
        self.assertNotIn("1.09x", line)

    def test_a_legacy_row_with_no_recorded_constants_is_not_evidence(self) -> None:
        """The old VELOCITY.md carried a re-derived estimate and no record of what produced it.
        It cannot be read as a forecast, so it cannot be read as evidence."""
        import sprint
        (self.root / "sdlc-studio" / "retros" / "VELOCITY.md").write_text(
            "| Retro | Date | Units | Measured | Estimate | Actual | Ratio | Wall |\n"
            "| --- | --- | --- | --- | --- | --- | --- | --- |\n"
            "| RETRO9002 | 2026-07-14 | 6 | 6 | 418,800 | 384,278 | 1.09x | 1,848 |\n",
            encoding="utf-8")
        cal = sprint.calibration(self.root)
        self.assertEqual(cal["sprints"], 0)
        self.assertEqual(cal["unforecast"], 1)


class CollateRateAcrossProjects(unittest.TestCase):
    """CR0270: the multi-project tuning read. Evidence is pooled from several project dirs and the
    tokens-per-point rate is computed WITHIN each (project, model) cell, never summed across two.
    The cell is read off the RECORD's own project - the whole reason it is stamped on the row."""

    def _seed(self, root, actuals, forecasts):
        import telemetry as tel
        ap = tel.actuals_path(str(root), "0000-migrated")
        ap.parent.mkdir(parents=True, exist_ok=True)
        ap.write_text("".join(json.dumps(r) + "\n" for r in actuals), encoding="utf-8")
        fp = tel.forecasts_path(str(root), "0000-migrated")
        fp.write_text("".join(json.dumps(r) + "\n" for r in forecasts), encoding="utf-8")

    def test_one_project_one_model_is_one_cell_with_the_right_rate(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            self._seed(
                Path(d),
                [{"id": "US0001", "type": "story", "tokens": 50_000, "model": "m1",
                  "project": "alpha"},
                 {"id": "US0002", "type": "story", "tokens": 100_000, "model": "m1",
                  "project": "alpha"}],
                [{"id": "US0001", "tokens": 40_000, "points": 2, "project": "alpha",
                  "constants": {}},
                 {"id": "US0002", "tokens": 80_000, "points": 3, "project": "alpha",
                  "constants": {}}])
            rep = retro.collate_rate([d])
            self.assertEqual(len(rep["cells"]), 1)
            c = rep["cells"][0]
            self.assertEqual((c["project"], c["model"]), ("alpha", "m1"))
            self.assertEqual(c["points"], 5)
            self.assertEqual(c["actual_tokens"], 150_000)
            self.assertEqual(c["tokens_per_point"], 30_000)
            self.assertIsNone(rep["refused"])

    def test_a_rate_across_two_projects_is_segmented_and_refused_never_averaged(self) -> None:
        """THE LOAD-BEARING TEST. Two projects, same model, wildly different cost per point. A
        pooled average (72,500/pt) describes neither - so no cell ever holds it, each project's
        rate stands alone, and the pooled figure is refused."""
        with tempfile.TemporaryDirectory() as d1, tempfile.TemporaryDirectory() as d2:
            self._seed(
                Path(d1),
                [{"id": "US0001", "type": "story", "tokens": 50_000, "model": "m1",
                  "project": "alpha"}],
                [{"id": "US0001", "tokens": 40_000, "points": 2, "project": "alpha",
                  "constants": {}}])
            self._seed(
                Path(d2),
                [{"id": "US0001", "type": "story", "tokens": 300_000, "model": "m1",
                  "project": "beta"}],
                [{"id": "US0001", "tokens": 250_000, "points": 2, "project": "beta",
                  "constants": {}}])
            rep = retro.collate_rate([d1, d2])
            self.assertEqual(rep["projects"], ["alpha", "beta"])
            self.assertEqual(len(rep["cells"]), 2)
            self.assertTrue(rep["refused"], "a rate spanning two projects must be refused")
            rates = {c["project"]: c["tokens_per_point"] for c in rep["cells"]}
            self.assertEqual(rates["alpha"], 25_000)
            self.assertEqual(rates["beta"], 150_000)
            self.assertNotIn(72_500, [c["tokens_per_point"] for c in rep["cells"]],
                             "the naive pooled average must appear nowhere")

    def test_two_models_in_one_project_are_two_cells_and_refused(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            self._seed(
                Path(d),
                [{"id": "US0001", "type": "story", "tokens": 40_000, "model": "small",
                  "project": "alpha"},
                 {"id": "US0002", "type": "story", "tokens": 200_000, "model": "large",
                  "project": "alpha"}],
                [{"id": "US0001", "tokens": 40_000, "points": 2, "project": "alpha",
                  "constants": {}},
                 {"id": "US0002", "tokens": 200_000, "points": 2, "project": "alpha",
                  "constants": {}}])
            rep = retro.collate_rate([d])
            self.assertEqual(len(rep["cells"]), 2)
            self.assertEqual(rep["models"], ["large", "small"])
            self.assertTrue(rep["refused"])

    def test_a_record_with_no_project_reads_as_its_own_unknown_cell(self) -> None:
        """Additive tolerance: an old record predating the project field is not invalidated, and
        it is never folded into a named project - it is its own `unknown` cell."""
        import telemetry as tel
        with tempfile.TemporaryDirectory() as d:
            self._seed(
                Path(d),
                [{"id": "US0001", "type": "story", "tokens": 50_000, "model": "m1"}],  # no project
                [{"id": "US0001", "tokens": 40_000, "points": 2, "constants": {}}])
            rep = retro.collate_rate([d])
            self.assertEqual(rep["cells"][0]["project"], tel.PROJECT_UNKNOWN)
            self.assertEqual(rep["cells"][0]["tokens_per_point"], 25_000)


class RetroIdIsResolvedInEitherForm(RetroBase):
    """BG0195: files are named `RETRO0049-...`, everything else writes `RETRO-0049`."""

    def test_the_dashed_form_resolves_to_the_undashed_file(self):
        self.write(FULL, rid="RETRO0049")
        self.assertIsNotNone(retro.find_retro(str(self.root), "RETRO-0049"))

    def test_the_undashed_form_still_resolves(self):
        self.write(FULL, rid="RETRO0049")
        self.assertIsNotNone(retro.find_retro(str(self.root), "RETRO0049"))

    def test_both_forms_resolve_to_the_same_file(self):
        self.write(FULL, rid="RETRO0049")
        self.assertEqual(retro.find_retro(str(self.root), "RETRO-0049"),
                         retro.find_retro(str(self.root), "RETRO0049"))

    def test_a_dashed_file_is_found_by_the_undashed_id(self):
        self.write(FULL, rid="RETRO-0049")
        self.assertIsNotNone(retro.find_retro(str(self.root), "RETRO0049"))

    def test_validate_accepts_the_dashed_form(self):
        # The whole point: the close tail passes this form, and got "no retro file".
        self.write(FULL, rid="RETRO0049")
        self.assertTrue(retro.validate(str(self.root), "RETRO-0049")["ok"])

    def test_a_genuinely_absent_retro_is_still_absent(self):
        self.write(FULL, rid="RETRO0049")
        self.assertIsNone(retro.find_retro(str(self.root), "RETRO-0050"))

    def test_a_prefix_of_a_longer_id_does_not_match(self):
        # `RETRO0049` must not resolve to a `RETRO00491` file - the old glob would have.
        self.write(FULL, rid="RETRO00491")
        self.assertIsNone(retro.find_retro(str(self.root), "RETRO0049"))

    def test_a_legacy_three_digit_id_resolves(self):
        """BG0199: the allocator and the resolver must read one id space.

        `next_id._meta_nums` matches a meta id of 3 OR 4 digits, so a legacy
        `RETRO001-x.md` HOLDS its number and will never be re-issued - but the
        resolver required 4+, so the file the allocator was protecting could not be
        found. Two readers of the same id space disagreeing is the defect, whichever
        of them is 'right' about the width.
        """
        self.write(FULL, rid="RETRO001")
        self.assertIsNotNone(retro.find_retro(str(self.root), "RETRO001"))
        self.assertIsNotNone(retro.find_retro(str(self.root), "RETRO-001"))

    def test_a_three_digit_id_still_does_not_match_a_longer_one(self):
        """Widening the floor must not widen the match: the boundary still holds."""
        self.write(FULL, rid="RETRO0012")
        self.assertIsNone(retro.find_retro(str(self.root), "RETRO001"))


class AnUnmeasuredSprintIsNotReportedAsUnforecast(AccuracyBase):
    """BG0196: constants were read only from RATED units, so a sprint with forecasts but no
    token telemetry - every interactive sprint - reported that nothing had been forecast."""

    def test_constants_survive_when_nothing_is_measured(self):
        self.forecast("BG0001", "CR0001", "CR0002")
        self.telemetry()  # forecast, but no actuals at all
        res = self.accuracy()
        self.assertEqual(res["constants"], self.CONSTANTS)

    def test_the_sample_class_is_not_unforecast_when_units_were_forecast(self):
        self.forecast("BG0001", "CR0001", "CR0002")
        self.telemetry()
        res = self.accuracy()
        self.assertEqual(res["n_measured"], 0)
        self.assertEqual(res["n_forecast"], res["n_units"])
        self.assertNotEqual(res["sample"], "unforecast")

    def test_the_report_does_not_contradict_its_own_forecast_count(self):
        self.forecast("BG0001", "CR0001", "CR0002")
        self.telemetry()
        res = self.accuracy()
        # "N of N forecast at plan time" and "no plan-time forecast was recorded" cannot
        # both be true of the same sprint.
        self.assertFalse(res["unforecast"],
                         "units reported unforecast despite carrying a plan-time forecast")

    def test_a_genuinely_unforecast_sprint_still_reads_unforecast(self):
        self.telemetry()  # no forecasts recorded at all
        res = self.accuracy()
        self.assertIsNone(res["constants"])
        self.assertEqual(res["sample"], "unforecast")

    def test_mixed_constants_are_still_detected_without_measurement(self):
        import telemetry as tel
        tel.record_forecasts(str(self.root), [
            {"id": "BG0001", "tokens": self.EST, "points": 2, "seed": 0,
             "seed_source": "none", "constants": dict(self.CONSTANTS),
             "planned_at": "2026-07-14T09:00:00+00:00"},
            {"id": "CR0001", "tokens": self.EST, "points": 2, "seed": 0,
             "seed_source": "none", "constants": {"TOKENS_PER_POINT": 999},
             "planned_at": "2026-07-14T09:00:00+00:00"}])
        self.telemetry()
        self.assertEqual(self.accuracy()["constants"], "mixed-constants")


class UnsourcedBaselineTests(unittest.TestCase):
    """A baseline that does not name its session must REFUSE, not wave through.

    Found by the adversarial review of RUN-01KY2K5R. The cross-session guard read
    `base.get("source") and cap.get("source") and base != cap`, so a baseline carrying no source
    disabled the guard entirely - and an unsourced baseline is exactly the one that cannot be
    shown to belong to this meter. Not reachable from the shipped writer, which always records a
    source, but the guard's whole purpose is the case where the record is not what is expected.
    """

    def _state(self, root: Path, baseline: dict) -> None:
        """A run over BG0001, and the retro that records it - the capture reads both, so the
        refusal under test is the baseline's and not a missing retro's."""
        (root / "sdlc-studio" / ".local").mkdir(parents=True, exist_ok=True)
        (root / "sdlc-studio" / ".local" / "run-state.json").write_text(json.dumps({
            "schema": 1, "run_id": "RUN-TEST01", "outcome": "running",
            "batch": ["BG0001"], "goal": None, "session_token_baseline": baseline,
        }), encoding="utf-8")
        retros = root / "sdlc-studio" / "retros"
        retros.mkdir(parents=True, exist_ok=True)
        (retros / "RETRO9001-t.md").write_text(
            "# RETRO-9001: a sprint\n\n> **Date:** 2026-07-21\n> **Batch:** BG0001\n",
            encoding="utf-8")

    def test_a_baseline_with_no_source_yields_no_number(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            tr = root / "tr"; tr.mkdir()
            (tr / "s.jsonl").write_text(
                json.dumps({"message": {"usage": {"input_tokens": 900000}}}) + "\n",
                encoding="utf-8")
            self._state(root, {"tokens": 100000})            # no "source" key
            cap = retro.run_attributed_tokens(str(root), "RETRO9001", transcripts_dir=str(tr))
            self.assertIsNone(cap["tokens"], f"an unsourced baseline produced {cap}")
            self.assertIn("does not name the session", cap["reason"])
            self.assertNotIn("800000", json.dumps(cap))      # ...and not the tempting delta

    def test_a_properly_sourced_baseline_still_produces_its_delta(self) -> None:
        """The positive control: the refusal above must not be a blanket one, or the whole
        capture would be dead and every close would read not-attributable."""
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            tr = root / "tr"; tr.mkdir()
            meter = tr / "s.jsonl"
            meter.write_text(json.dumps({"message": {"usage": {"input_tokens": 900000}}}) + "\n",
                             encoding="utf-8")
            self._state(root, {"tokens": 100000, "source": str(meter),
                               run_state.METER: run_state.METER_BASIS})
            cap = retro.run_attributed_tokens(str(root), "RETRO9001", transcripts_dir=str(tr))
            self.assertEqual(cap["tokens"], 800000)


class TheFixedTermIsMeasuredFromTheRecordTests(unittest.TestCase):
    """US0337 / CR0391: the fixed per-sprint cost is FITTED from this project's own whole-sprint
    actuals, and reads UNMEASURED - with no figure - where fewer than two sprints carry one. A
    per-unit build sum (Measured equals Units) omits the ceremony the fixed term exists to price,
    so it does not count toward the two."""

    _HEADER = (
        "| Retro | Date | Units | Measured | Forecast | Points | Estimate (tokens, plan-time) | "
        "Actual (tokens) | Ratio (est/actual) | Tokens/pt | Oversized | Wall (s) | Constants | "
        "Sample | Model | Note | Source |\n"
        "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | "
        "--- | --- | --- |\n")

    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        (self.root / "sdlc-studio" / "retros").mkdir(parents=True)
        self.addCleanup(self.tmp.cleanup)

    def _velocity(self, rows: list[dict]) -> None:
        """Write VELOCITY.md. Each row: id, units, measured, points, actual."""
        body = ""
        for r in rows:
            body += (f"| {r['id']} | 2026-07-22 | {r['units']} | {r['measured']} | "
                     f"{r['units']} | {r['points']} | - | {r['actual']} | - | - | 0 | - | "
                     f"- | - | claude-opus-4-8 | - | harness |\n")
        (self.root / "sdlc-studio" / "retros" / "VELOCITY.md").write_text(
            self._HEADER + body, encoding="utf-8")

    def test_the_fit_uses_the_whole_sprint_rows_and_names_them(self) -> None:
        # CR0391's own two data points: whole-sprint totals (Measured 0), ceremony included.
        self._velocity([
            {"id": "RETRO9600", "units": 4, "measured": 0, "points": 18, "actual": 4_119_916},
            {"id": "RETRO9601", "units": 33, "measured": 0, "points": 100, "actual": 5_194_538},
        ])
        fit = retro.fixed_sprint_cost(str(self.root))
        self.assertFalse(fit["unmeasured"])
        self.assertEqual(fit["n"], 2)
        self.assertEqual(sorted(fit["sprints"]), ["RETRO9600", "RETRO9601"])
        # marginal ~13,105/pt, fixed ~3.88M/sprint - the fit the CR reported, not a seed.
        self.assertAlmostEqual(fit["marginal"], 13_105, delta=5)
        self.assertAlmostEqual(fit["fixed"], 3_884_026, delta=50)
        self.assertIn("RETRO9600", fit["reason"])
        self.assertIn("RETRO9601", fit["reason"])

    def test_fewer_than_two_qualifying_rows_reads_unmeasured_and_supplies_no_figure(self) -> None:
        self._velocity([
            {"id": "RETRO9602", "units": 4, "measured": 0, "points": 18, "actual": 4_119_916},
        ])
        fit = retro.fixed_sprint_cost(str(self.root))
        self.assertTrue(fit["unmeasured"])
        self.assertIsNone(fit["fixed"])          # no seed, no zero, no default
        self.assertIsNone(fit["marginal"])
        self.assertEqual(fit["n"], 1)            # states how many it found
        self.assertIn("1", fit["reason"])
        self.assertIn("UNMEASURED", fit["reason"])
        # it refuses on the COUNT (too few of the needed), not because a lone fit was degenerate
        self.assertIn("needed to fit", fit["reason"])
        # and with no rows at all it is still UNMEASURED, not a crash
        (self.root / "sdlc-studio" / "retros" / "VELOCITY.md").unlink()
        empty = retro.fixed_sprint_cost(str(self.root))
        self.assertTrue(empty["unmeasured"])
        self.assertEqual(empty["n"], 0)

    def test_a_per_unit_build_sum_row_does_not_count_toward_the_two(self) -> None:
        # One whole-sprint total (Measured 0) and one per-unit build sum (Measured equals Units).
        self._velocity([
            {"id": "RETRO9603", "units": 9, "measured": 0, "points": 30, "actual": 3_000_000},
            {"id": "RETRO9604", "units": 5, "measured": 5, "points": 20, "actual": 500_000},
        ])
        fit = retro.fixed_sprint_cost(str(self.root))
        self.assertTrue(fit["unmeasured"], "only one row qualifies, so the term is UNMEASURED")
        self.assertEqual(fit["n"], 1)
        excluded_ids = [e["id"] for e in fit["excluded"]]
        self.assertIn("RETRO9604", excluded_ids)   # the build sum is named
        reason = next(e["reason"] for e in fit["excluded"] if e["id"] == "RETRO9604")
        self.assertIn("ceremony", reason.lower())  # ...with the reason it is excluded
        self.assertIn("build sum", reason.lower())


class TheBatchIsCrossCheckedAgainstItsDeclaredCount(unittest.TestCase):
    """BG0257: a Batch field written as an id RANGE parses to fewer units than the retro
    declares in its own `Delivered: N / M` header. The parser expands no ranges, so a partial
    points denominator would pair with a whole-sprint token numerator and reach VELOCITY.md -
    the one file the planner re-measures its rate from - wrong by orders of magnitude. The
    mismatch is REFUSED before `record_velocity` writes."""

    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        (self.root / "sdlc-studio" / "retros").mkdir(parents=True)
        (self.root / "sdlc-studio" / ".local").mkdir(parents=True)
        self.addCleanup(self.tmp.cleanup)

    def _retro(self, rid: str, batch: str, delivered: str) -> None:
        (self.root / "sdlc-studio" / "retros" / f"{rid}-t.md").write_text(
            f"# RETRO-{rid[5:]}: a sprint\n\n"
            f"> **Date:** 2026-07-22\n"
            f"> **Batch:** {batch}\n"
            f"> **Delivered:** {delivered}   **Blocked:** 0\n\n"
            f"## Delivered\n- did work\n## Actions raised\n"
            f"| Finding | Disposition |\n| --- | --- |\n| none | declined: clean |\n",
            encoding="utf-8")

    def test_a_range_batch_is_refused_naming_the_parsed_and_declared_counts(self) -> None:
        # Batch as a RANGE: the parser sees only the two endpoints, the header declares ten.
        self._retro("RETRO9500", batch="BG0247-BG0256", delivered="10 / 10")
        res = retro.accuracy(str(self.root), "RETRO9500")
        self.assertFalse(res["batch_check"]["ok"])
        self.assertEqual(res["batch_check"]["parsed"], 2)      # only the endpoints
        self.assertEqual(res["batch_check"]["declared"], 10)
        with self.assertRaises(retro.BatchCountMismatch) as caught:
            retro.record_velocity(str(self.root), res)
        text = str(caught.exception)
        self.assertIn("2", text)                               # the parsed count
        self.assertIn("10", text)                              # the declared count
        self.assertIn("BG0247", text)                          # the ids that did parse
        self.assertIn("individually", text.lower())            # actionable: what to do

    def test_a_refused_batch_writes_no_velocity_row_and_disturbs_no_existing_one(self) -> None:
        # A VELOCITY.md already carrying a good row from an earlier, well-formed sprint.
        self._retro("RETRO9501", batch="BG0300, BG0301", delivered="2 / 2")
        retro.record_velocity(str(self.root), retro.accuracy(str(self.root), "RETRO9501"))
        vpath = retro.velocity_path(str(self.root))
        before = vpath.read_bytes()
        # Now the malformed range retro is refused: nothing added, nothing disturbed.
        self._retro("RETRO9502", batch="BG0400-BG0410", delivered="11 / 11")
        with self.assertRaises(retro.BatchCountMismatch):
            retro.record_velocity(str(self.root), retro.accuracy(str(self.root), "RETRO9502"))
        self.assertEqual(vpath.read_bytes(), before,
                         "a refused batch must add no row and leave every existing one intact")
        self.assertEqual([r["id"] for r in retro.velocity_history(str(self.root))],
                         ["RETRO9501"])

    def test_a_fully_parsed_batch_still_records_its_row(self) -> None:
        # Every unit named individually: the count agrees, so the cross-check is transparent.
        self._retro("RETRO9503", batch="BG0500, BG0501, BG0502", delivered="3 / 3")
        res = retro.accuracy(str(self.root), "RETRO9503")
        self.assertTrue(res["batch_check"]["ok"])
        retro.record_velocity(str(self.root), res)
        self.assertEqual([r["id"] for r in retro.velocity_history(str(self.root))],
                         ["RETRO9503"])

    def test_the_declared_count_is_the_total_not_the_delivered(self) -> None:
        # 8 delivered of 10 total (2 blocked); the Batch names ALL 10 - the units the sprint set
        # out to deliver - so the cross-check compares against M (10), not N (8), and records.
        self._retro("RETRO9504", delivered="8 / 10", batch=", ".join(
            f"BG{600 + i:04d}" for i in range(10)))
        res = retro.accuracy(str(self.root), "RETRO9504")
        self.assertEqual(res["batch_check"]["declared"], 10, "the declared count is M, the total")
        self.assertEqual(res["batch_check"]["parsed"], 10)
        self.assertTrue(res["batch_check"]["ok"])
        retro.record_velocity(str(self.root), res)
        self.assertEqual([r["id"] for r in retro.velocity_history(str(self.root))],
                         ["RETRO9504"])


class OverAppetiteReportTests(RetroBase):
    """US0360 / CR0349: the retro records an accepted over-appetite run, so a later reader asking
    why it overran finds the over-commitment and the decision to accept it."""

    def _run_state(self, appetite: dict) -> None:
        p = self.root / "sdlc-studio" / ".local" / "run-state.json"
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(json.dumps({"schema": 1, "run_id": "RUN-T", "outcome": "running",
                                 "appetite": appetite}), encoding="utf-8")

    def test_the_retro_records_the_overage_and_its_acceptance(self) -> None:
        """AC2. A retro for an over-appetite run gains the over-commitment AND the note that it
        was accepted; the same call on a within-appetite run leaves the retro untouched."""
        self.write("# RETRO9999: t\n\n## Delivered\n\n- x\n\n## Revision History\n\n"
                   "| Date | Author | Change |\n| --- | --- | --- |\n")
        self._run_state({"units": 32, "minutes": 960, "standing_units": 8,
                         "standing_minutes": 240, "over_appetite": True})
        wrote = retro.record_overage_in_retro(str(self.root), "RETRO9999")
        self.assertTrue(wrote)
        body = (self.root / "sdlc-studio" / "retros" / "RETRO9999-t.md").read_text(encoding="utf-8")
        self.assertIn("32 units against a standing appetite of 8", body)   # the over-commitment
        self.assertIn("ACCEPTED", body)                                    # the decision to accept
        self.assertIn("--appetite-units", body)
        # the trace sits in the body, before the audit table
        self.assertLess(body.index("standing appetite of 8"), body.index("## Revision History"))
        # idempotent: a re-run does not double the section
        self.assertFalse(retro.record_overage_in_retro(str(self.root), "RETRO9999"))
        self.assertEqual(body.count(retro.APPETITE_OVERAGE_HEADING),
                         (self.root / "sdlc-studio" / "retros" / "RETRO9999-t.md")
                         .read_text(encoding="utf-8").count(retro.APPETITE_OVERAGE_HEADING))

    def test_a_within_appetite_run_leaves_the_retro_untouched(self) -> None:
        self.write("# RETRO9999: t\n\n## Delivered\n\n- x\n")
        self._run_state({"units": 6, "minutes": 180, "standing_units": 8,
                         "standing_minutes": 240, "over_appetite": False})
        self.assertFalse(retro.record_overage_in_retro(str(self.root), "RETRO9999"))
        self.assertIsNone(retro.appetite_overage_note(str(self.root)))


class VelocityCarriesTheOverheadSplitTests(unittest.TestCase):
    """BG0372. US0523/US0524 compute a delivery-against-overhead ratio and report it at the
    close. Nothing wrote it to `VELOCITY.md`, which is the only file a figure survives in to be
    compared across sprints - so the instrument answered its question once per sprint and
    forgot it. A measurement that exists to show a TREND, whose trend cannot be assembled."""

    def test_the_history_reads_an_overhead_column(self) -> None:
        """The columns are the contract between the writer and the planner that reads back."""
        keys = {key for _prefix, key in retro.VELOCITY_COLUMNS}
        self.assertIn("overhead_ratio", keys)
        self.assertIn("overhead_bound", keys)

    def test_the_column_header_is_matched_by_the_reader(self) -> None:
        """Against the SHIPPED header, not a hand-written one. This test used to build its own
        header string carrying the two columns and assert the reader found them - which proved
        the reader, and said nothing about the file the writer actually emits. `VELOCITY_HEADER`
        did not carry either column, and the row renderer did not write them, so the terms were
        computed into the row dict and dropped at the last step. Both criteria read
        `Verified: yes` over that."""
        header = next(l for l in retro.VELOCITY_HEADER.splitlines()
                      if l.strip().lower().startswith("| retro"))
        idx = retro._velocity_index(header)
        self.assertIsNotNone(idx, "the shipped header row is not recognised at all")
        self.assertIn("overhead_ratio", idx)
        self.assertIn("overhead_bound", idx)
        self.assertNotEqual(idx["overhead_ratio"], idx["overhead_bound"],
                            "one cell was filed under both keys, and `overhead bound` starts "
                            "with `overhead`")

    def test_a_header_carrying_the_bound_and_no_ratio_does_not_file_it_as_the_ratio(self) -> None:
        """The case the shipped assertion could not reach, found by an independent pass.

        `overhead bound` starts with `overhead`, so a reader taking the first UNCLAIMED prefix
        gives one cell to both keys whenever the narrower name has not already been claimed by
        an earlier column - which is exactly a header carrying the bound alone. A comment above
        `VELOCITY_COLUMNS` claimed declaration order was the protection against this. It was
        not: reversing that list changed nothing, because the loop had no `break` and both
        orders resolved identically while both columns were present, and BOTH were broken when
        only one was. The fix is the longest unclaimed prefix, one key per cell.

        Mutant: file every matching unclaimed prefix instead of only the longest.
        """
        idx = retro._velocity_index("| Retro | Date | Overhead bound | Note |")
        self.assertEqual(2, idx.get("overhead_bound"))
        self.assertNotIn("overhead_ratio", idx,
                         "the bound cell was ALSO filed as the ratio, so a floor would be read "
                         "and published as a measured overhead figure")

    def test_the_two_overlapping_columns_resolve_where_the_orders_DIVERGE(self) -> None:
        """The property, asserted where it can actually be observed failing.

        The first attempt at this test was self-satisfying, and an independent pass proved it: it
        swapped the declaration order itself and compared the two results on the SHIPPED header,
        where both orders agree under every implementation tried - including the buggy one it was
        written to catch. A first-unclaimed-wins reader WITH a `break`, which makes declaration
        order genuinely load-bearing, survived it, and its `sanity` line compared a dict against a
        shallow copy of itself.

        That is the same defect as the comment it replaced, one level down: a claim of protection
        that cannot observe its own absence. So this asserts the header where the orders DO
        diverge - the bound BEFORE the ratio - and asserts the resolved positions rather than
        comparing two runs with each other.

        Mutants: first-unclaimed-wins without a break (one cell files both keys); and WITH a break
        (declaration order becomes load-bearing and this header mis-resolves).
        """
        idx = retro._velocity_index("| Retro | Overhead bound | Overhead | Note |")
        self.assertEqual(1, idx.get("overhead_bound"),
                         f"the bound column did not resolve to its own cell: {idx}")
        self.assertEqual(2, idx.get("overhead_ratio"),
                         f"the ratio column did not resolve to its own cell: {idx}")
        self.assertEqual(3, idx.get("note"), f"a later column was displaced: {idx}")

    def test_the_resolution_holds_under_the_REVERSED_declaration_order(self) -> None:
        """The half the previous two tests cannot reach, and the one the round-2 pass caught.

        `_velocity_index` is meant to be insensitive to the order `VELOCITY_COLUMNS` declares the
        two overlapping names in. That is inherently a claim about two orders, so it needs a
        comparison - but a comparison of the two RESULTS with each other is satisfied whenever
        they agree for the wrong reason, which is how the first version of this test passed under
        a reader that made order load-bearing.

        So: reverse the declaration order, and assert the ABSOLUTE positions on the header where
        the orders would diverge. Under a first-unclaimed-wins reader WITH a break, the reversed
        order gives the bound cell to `overhead_ratio` and stops, yielding `{ratio: 1}` with no
        bound at all. Under the longest-prefix rule it is unchanged.

        Mutant: first-unclaimed-wins with a `break`.
        """
        original = retro.VELOCITY_COLUMNS
        swapped = tuple(
            ("overhead", "overhead_ratio") if prefix == "overhead bound"
            else ("overhead bound", "overhead_bound") if prefix == "overhead"
            else (prefix, key)
            for prefix, key in original)
        try:
            retro.VELOCITY_COLUMNS = swapped
            idx = retro._velocity_index("| Retro | Overhead bound | Overhead | Note |")
        finally:
            retro.VELOCITY_COLUMNS = original
        self.assertEqual(
            1, idx.get("overhead_bound"),
            f"under the reversed declaration order the bound cell was not filed as the bound - "
            f"declaration order is load-bearing again: {idx}")
        self.assertEqual(2, idx.get("overhead_ratio"), f"the ratio column moved: {idx}")

    def test_a_written_overhead_term_survives_a_read_back(self) -> None:
        """The round trip is the actual claim: a figure that survives to be compared across
        sprints. Asserting the header and the computation separately let a gap open between
        them that neither test could see."""
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root / "sdlc-studio" / "retros").mkdir(parents=True)
            retro.record_velocity(root, {
                "id": "RETRO0001", "date": "2026-08-01", "n_units": 3, "n_measured": 3,
                "n_forecast": 3,
                "batch": {"delivered_points": 12, "oversized": [], "plan_estimate": 300,
                          "actual_tokens": 600, "ratio": None, "wall_time_s": 90,
                          "overhead_ratio": 0.42, "overhead_bound": "lower"},
            })
            written = retro.velocity_path(root).read_text(encoding="utf-8")
            rows = retro.velocity_history(root)
        self.assertIn("0.42", written, "the ratio never reached the file at all")
        self.assertEqual(1, len(rows))
        self.assertIn("0.42", str(rows[0].get("overhead_ratio")),
                      "the overhead ratio did not survive the write/read round trip")
        self.assertEqual("lower", rows[0].get("overhead_bound"))

    def test_an_unattributable_run_records_absence_not_zero(self) -> None:
        """The direction this must fail in. A 0 in this file reads as a sprint with no overhead
        at all, and the file is read as evidence by the next plan."""
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root / "sdlc-studio").mkdir()
            terms = retro._overhead_terms(root, ["US0001"])
        self.assertNotIn("overhead_ratio", terms,
                         "an unattributable run must record ABSENCE, never a zero")

    def test_a_broken_report_never_fails_the_close(self) -> None:
        """A reporting term is not worth a refused close."""
        with mock.patch.object(retro.sdlc_md, "debug", lambda *a, **k: None):
            self.assertEqual({}, retro._overhead_terms("/nonexistent/path", ["US0001"]))


OVERHEAD_RETRO = """# RETRO-9100: a sprint

> **Batch:** US0001, US0002

## Delivered
- shipped

## What went well
- good

## What was hard / what stalled
- hard

## Lessons
- a real lesson worth keeping for next time

## Actions raised
| Finding | Disposition |
| --- | --- |
| something | BG0500 |
"""


class VelocityOverheadTermAgreesWithTheCloseTests(unittest.TestCase):
    """BG0406, the half BG0372 left. The term written into the velocity record was computed by
    calling the close report's own `_overhead_ratio` with two of its three components passed in
    BLANK - so it summed the review time and dropped the gate and mutation time, and published a
    smaller ratio than the report it was supposed to be copying. Two readings of one question,
    which is the disagreement the shared computation exists to prevent.

    Beside it sat an `unattributed` span defined as `total - overhead - delivery`, where
    delivery is DEFINED as `total - overhead`. It was 0.0 on every row it ever reached and could
    not have been anything else."""

    #: A ten-hour run: 08:00-18:00 is 36,000s of measured wall-clock.
    WINDOW = ("2026-07-28T08:00:00Z", "2026-07-28T18:00:00Z")
    UNITS = ["US0001", "US0002"]

    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        (self.root / "sdlc-studio" / "retros").mkdir(parents=True)
        (self.root / "sdlc-studio" / ".local").mkdir(parents=True)
        (self.root / "sdlc-studio" / "stories").mkdir(parents=True)
        (self.root / "sdlc-studio" / "retros" / "RETRO9100-t.md").write_text(
            OVERHEAD_RETRO, encoding="utf-8")
        for sid, pts in (("US0001", 3), ("US0002", 5)):
            (self.root / "sdlc-studio" / "stories" / f"{sid}-s.md").write_text(
                f"# {sid}: s\n\n> **Status:** Done\n> **Points:** {pts}\n", encoding="utf-8")

    def _run(self) -> None:
        (self.root / "sdlc-studio" / ".local" / "run-state.json").write_text(json.dumps({
            "run_id": "RUN-OVERHEAD", "batch": self.UNITS, "outcome": "running",
            "started_at": self.WINDOW[0], "ended_at": self.WINDOW[1]}), encoding="utf-8")

    def _ledger(self) -> None:
        """25,200s of test execution inside the window."""
        (self.root / "sdlc-studio" / ".local" / "test-execution.json").write_text(
            json.dumps({"runs": [{"at": "2026-07-28T10:00:00Z", "mode": "full",
                                  "seconds": 25200, "verdict": "pass", "moment": "commit"}]}),
            encoding="utf-8")

    def _mutation(self, elapsed: float = 1800.0) -> None:
        """1,800s of mutation, appended through the module that owns the series."""
        import importlib.util
        spec = importlib.util.spec_from_file_location(
            "mutation", Path(__file__).resolve().parents[1] / "mutation.py")
        mod = importlib.util.module_from_spec(spec)
        swap = mock.patch.dict(sys.modules)
        swap.start()
        self.addCleanup(swap.stop)
        sys.modules["mutation"] = mod
        spec.loader.exec_module(mod)
        mod.append_series(self.root, {
            "run_id": mod._new_run_id(), "generated_at": "2026-07-28T09:00:00Z",
            "git_rev": "abc1234", "test_cmd": "t", "targets": ["src/thing.py"],
            "refused": False, "unchecked": [],
            "summary": {"applied": 10, "killed": 7, "survived": 3,
                        "errors": 0, "unviable": 0, "truncated": 0}}, elapsed)

    def _measured_sprint(self) -> None:
        """25,200 + 1,800 = 27,000s of overhead in a 36,000s run: 9,000s of delivery, a ratio
        of 3.0. With the gate and mutation components blanked there is no ratio at all."""
        self._run()
        self._ledger()
        self._mutation()

    def _terms(self) -> dict:
        with contextlib.redirect_stderr(io.StringIO()):
            return retro._overhead_terms(self.root, self.UNITS)

    def _report(self) -> dict:
        import sprint_report
        with contextlib.redirect_stderr(io.StringIO()):
            return sprint_report.report(self.root, "RETRO9100")

    def test_the_velocity_term_is_the_number_the_close_reports(self) -> None:
        """The claim the docstring made and the code did not keep. Asserted against a fixture
        where the blanked call gives a DIFFERENT answer - on a sprint whose gate and mutation
        time were never recorded the two agree by accident, and a test that cannot tell them
        apart is the one this bug already had."""
        import sprint_report
        self._measured_sprint()
        rep = self._report()
        self.assertEqual(3.0, rep["overhead"]["ratio"], "the fixture is not the one described")
        with contextlib.redirect_stderr(io.StringIO()):
            blanked = sprint_report._overhead_ratio(self.root, self.UNITS, {}, {})
        self.assertNotEqual(rep["overhead"]["ratio"], blanked["ratio"],
                            "the fixture cannot tell a blanked component from a supplied one, "
                            "so it proves nothing about which was passed")
        self.assertEqual(rep["overhead"]["ratio"], self._terms()["overhead_ratio"],
                         "the velocity record and the close report disagree about the same run")

    def test_the_row_records_whether_the_ratio_is_exact_or_a_floor(self) -> None:
        """A floor measured from one component of three is not the same quantity as an exact
        figure, and this file exists to be compared row against row."""
        import sprint_report
        self._measured_sprint()
        timed = {"seconds": 0.0, "measured": True, "bound": "exact", "source": "a stub",
                 "why": ""}
        every = tuple((name, (lambda ctx: timed) if name == "review and repair" else fn)
                      for name, fn in sprint_report._OVERHEAD_COMPONENTS)
        with mock.patch.object(sprint_report, "_OVERHEAD_COMPONENTS", every):
            self.assertEqual("exact", self._terms()["overhead_bound"],
                             "every component was measured, so the ratio is not a floor")
        self.assertEqual("lower", self._terms()["overhead_bound"],
                         "review time is not captured, so the real ratio is a floor")
        (self.root / "sdlc-studio" / ".local" / "mutation-series.jsonl").write_text(
            "", encoding="utf-8")
        with mock.patch.object(sprint_report, "_OVERHEAD_COMPONENTS", every):
            self.assertEqual("lower", self._terms()["overhead_bound"],
                         "a component nothing recorded makes the ratio a floor, and the row has "
                         "to say so or the next sprint compares it with an exact one")

    def test_no_term_is_a_residue_that_can_only_be_zero(self) -> None:
        """`unattributed = total - overhead - delivery` where `delivery = total - overhead`. The
        identity is asserted here on the report itself, so the reason the column is gone is
        recorded as a measurement rather than as an opinion."""
        self._measured_sprint()
        ov = self._report()["overhead"]
        self.assertEqual(0.0, round(ov["total_s"] - ov["overhead_s"] - ov["delivery_s"], 6),
                         "delivery is derived by subtraction, so a residue of the three is zero "
                         "by construction - if this ever fails, an unattributed span became a "
                         "real measurement and belongs back in the row")
        self.assertEqual({"overhead_ratio", "overhead_bound"}, set(self._terms()),
                         "the velocity row carries the measured figures and nothing derived "
                         "from them by an identity")
        self.assertNotIn("unattributed", retro.VELOCITY_HEADER.lower(),
                         "the header still advertises a column whose every value was 0.0")


class ScaffoldPassesItsValidatorTests(unittest.TestCase):
    """US0558. The shipped template omitted `## Carried lessons` entirely and left every
    other checked section as a `{{placeholder}}`, so a freshly scaffolded retro failed its own
    validator three ways. RUN-01KYMJEM learned the carried-set shape and the `fixed-in:` /
    `declined:` vocabulary from three separate rejections, each after a full gate run.

    The template now DEMONSTRATES each shape. That trades one failure for another - a retro
    nobody filled in would pass - so every worked example carries a marker and an unreplaced
    one is reported.

    US0877 replaced the shipped scaffold with Keep/Stop/Try, which has no worked examples and
    is covered by `test_lean_retro`. Retros written in the older shape are history and are
    still validated in it, so these tests pin that validation against the older template,
    kept as a fixture."""

    TEMPLATE = Path(__file__).resolve().parent / "fixtures" / "retro-template-legacy.md"

    def _scaffold(self) -> Path:
        """The template as `artifact.py new` lands it: front matter filled, body verbatim."""
        d = Path(tempfile.mkdtemp(prefix="retro_scaffold_"))
        self.addCleanup(__import__("shutil").rmtree, d, ignore_errors=True)
        (d / "sdlc-studio" / "retros").mkdir(parents=True)
        body = self.TEMPLATE.read_text(encoding="utf-8")
        body = body.replace("{{retro_id}}", "9998").replace("{{sprint_title}}", "a sprint")
        (d / "sdlc-studio" / "retros" / "RETRO9998-a-sprint.md").write_text(body,
                                                                           encoding="utf-8")
        return d

    def test_the_scaffolded_retro_passes_its_own_validator(self) -> None:
        root = self._scaffold()
        # The carried-set demand only applies where the project has more lessons than the set
        # can hold, so it is forced on: a fixture with no lessons store would skip the very
        # check this story exists to satisfy, and the test would pass having proved nothing.
        with mock.patch.object(retro, "curation_applies", lambda _root: (True, 257)):
            res = retro.validate(root, "RETRO9998")
        self.assertTrue(res["ok"], f"the scaffold still fails its own validator: {res['errors']}")

    def test_the_carried_lessons_section_demonstrates_the_accepted_shape(self) -> None:
        root = self._scaffold()
        text = (root / "sdlc-studio" / "retros" / "RETRO9998-a-sprint.md").read_text("utf-8")
        carried = retro.carried_in(text)
        self.assertTrue(carried, "the section the validator demands is missing from the template")
        self.assertEqual(retro.carried_max(root), len(carried),
                         "the demonstration shows exactly the number the limit allows")
        body = retro.sections(text).get(retro.CARRIED_SECTION, [])
        self.assertTrue(any(line.lstrip().startswith("-") for line in body),
                        "bullets are the accepted shape; the numbered list was rejected")

    def test_the_actions_table_demonstrates_the_disposition_vocabulary(self) -> None:
        root = self._scaffold()
        text = (root / "sdlc-studio" / "retros" / "RETRO9998-a-sprint.md").read_text("utf-8")
        states = {r["state"] for r in retro.dispositions_in(text)}
        self.assertEqual({"filed", "fixed", "declined"}, states,
                         "all three accepted dispositions are shown filled in, so none is "
                         "first met in a refusal")

    def test_unreplaced_demonstration_content_is_reported(self) -> None:
        root = self._scaffold()
        text = (root / "sdlc-studio" / "retros" / "RETRO9998-a-sprint.md").read_text("utf-8")
        left = retro.demonstration_leftovers(text)
        # EVERY line the template presents as a worked example, counted exactly. A `>= 6` floor
        # tolerates a marker going missing, and one had: the three `## Actions raised` rows
        # carried none, so a retro with every MARKED line replaced and that table untouched
        # validated as three dispositioned findings - a fabricated sprint record, complete with
        # a bug id nobody filed and a commit hash, passing as a clean close. A floor cannot
        # catch that, because the defect is a line the detector never sees.
        marked = [ln for ln in text.splitlines() if retro.DEMO_MARKER in ln]
        self.assertEqual(len(marked), len(left),
                         "a marked line the detector did not report")
        self.assertEqual(10, len(left),
                         "the shipped template's worked-example count changed - if a demo row "
                         "was added or removed, update this number; if a MARKER was dropped, "
                         "the row is invisible to the close and that is the defect")
        demo_rows = [ln for ln in text.splitlines()
                     if ln.startswith("| EXAMPLE - replace this.")]
        self.assertEqual(3, len(demo_rows), "the three demonstrated dispositions")
        for row in demo_rows:
            self.assertIn(retro.DEMO_MARKER, row,
                          "an Actions-raised demonstration row with no marker is invisible to "
                          "the close, so the whole disposition table reads as filled in")
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            rc = retro.main(["--root", str(root), "validate", "--id", "RETRO9998"])
        self.assertEqual(0, rc, "structurally valid - the report is not a refusal")
        self.assertIn("EXAMPLES", out.getvalue(),
                      "a retro that is only the template must not read as a filled-in one")

    def test_a_filled_in_retro_reports_no_leftovers(self) -> None:
        """The discriminating half: the marker must find the template's examples and nothing
        else, or the warning fires for ever and gets ignored."""
        self.assertEqual([], retro.demonstration_leftovers(FULL))


class CarriedIssueStatusTests(unittest.TestCase):
    """BG0730. `carried_issues` parsed the retro table and never opened the artefact it named, so
    a ruling could not be joined to the thing it ruled on - and a stop-ship ruling on a finding
    that had since been Fixed blocked every later close, permanently, with hand-editing a retro
    the only escape."""

    def _root(self, *bugs: tuple[str, str]) -> Path:
        d = Path(tempfile.mkdtemp(prefix="carried_"))
        self.addCleanup(__import__("shutil").rmtree, d, ignore_errors=True)
        bd = d / "sdlc-studio" / "bugs"
        bd.mkdir(parents=True)
        for bid, status in bugs:
            (bd / f"{bid}-x.md").write_text(
                f"# {bid}: x\n\n> **Status:** {status}\n", encoding="utf-8")
        return d

    TABLE = ("## Known issues carried\n\n"
             "| Issue | Ruling | By | Date |\n| --- | --- | --- | --- |\n"
             "| BG9101 | stop-ship | Someone | 2026-09-01 |\n"
             "| BG9102 | stop-ship | Someone | 2026-09-01 |\n")

    def test_a_carried_row_carries_its_artefact_s_current_status(self) -> None:
        """AC2. The parse never opened the artefact, so the join had nothing to join on."""
        root = self._root(("BG9101", "Fixed"), ("BG9102", "Open"))
        rows = {r["id"]: r for r in retro.carried_issues(self.TABLE, root=root)}
        self.assertEqual("Fixed", rows["BG9101"].get("status"))
        self.assertEqual("Open", rows["BG9102"].get("status"))
        self.assertTrue(rows["BG9101"].get("terminal"))
        self.assertFalse(rows["BG9102"].get("terminal"))

    def test_without_a_root_the_rows_parse_exactly_as_before(self) -> None:
        """The discriminating half. Two callers pass no root, and a change that made the status
        mandatory would break them - an absent root means unknown, not terminal."""
        rows = {r["id"]: r for r in retro.carried_issues(self.TABLE)}
        self.assertEqual(2, len(rows))
        self.assertIsNone(rows["BG9101"].get("status"))
        self.assertFalse(rows["BG9101"].get("terminal"))

    def test_an_artefact_that_cannot_be_read_is_marked_unreadable(self) -> None:
        """AC3's other half. An id with no file is a typo or a deletion; either way nobody has
        discharged the ruling, so it must not be silently treated as terminal."""
        root = self._root(("BG9102", "Open"))
        rows = {r["id"]: r for r in retro.carried_issues(self.TABLE, root=root)}
        self.assertIsNone(rows["BG9101"].get("status"))
        self.assertFalse(rows["BG9101"].get("terminal"))
        self.assertTrue(rows["BG9101"].get("unreadable"))




class KnownIssuesWriteTests(unittest.TestCase):
    """BG1332. retro.py read the 'Known issues carried' table and no verb wrote it, so the
    orchestrator wrote each row by hand; in run nine two rows were appended after the accuracy
    section, where the close's reader does not look, and the report read them as unruled.
    `retro.py known-issues --write --retro <id>` writes one row per open finding the run raised,
    inside the table, keeping every ruling already recorded."""

    RUN = "RUN-01KNOWNRUN1"
    RID = "RETRO9999"

    def setUp(self) -> None:
        self.root = Path(tempfile.mkdtemp(prefix="known_issues_"))
        self.addCleanup(__import__("shutil").rmtree, self.root, ignore_errors=True)
        (self.root / "sdlc-studio" / "retros").mkdir(parents=True)
        (self.root / "sdlc-studio" / "bugs").mkdir(parents=True)
        run_state.write(self.root, {"run_id": self.RUN, "outcome": run_state.RUNNING,
                                    "started_at": "2026-11-22T09:00:00Z", "batch": ["US0001"]})

    def _bug(self, bid: str, status: str = "Open",
             stamp: str = "none open - raised outside a delivery batch, 2026-11-22T10:00:00Z"):
        (self.root / "sdlc-studio" / "bugs" / f"{bid}-defect.md").write_text(
            f"# {bid}: a defect\n\n> **Status:** {status}\n> **Severity:** Medium\n"
            f"> **Raised-in-batch:** {stamp}\n> **Created:** 2026-11-22\n\n## Summary\n\nx\n",
            encoding="utf-8")

    def _retro(self, rows: str = "") -> Path:
        path = self.root / "sdlc-studio" / "retros" / f"{self.RID}-a-run.md"
        path.write_text(
            f"# RETRO-9999: a run\n\n> **Date:** 2026-11-22\n> **Run:** {self.RUN}\n"
            "> **Batch:** US0001\n\n## Keep\n\n- the gate\n\n## Stop\n\n- the wait\n\n"
            "## Try\n\n- the preflight\n\n## Known issues carried\n\n"
            f"{retro.known_issues_table()}\n{rows}\n"
            "## Estimate vs actual\n\n" + retro.ACCURACY_BEGIN + "\n| a | b |\n| --- | --- |\n"
            "| 1 | 2 |\n" + retro.ACCURACY_END + "\n", encoding="utf-8")
        return path

    def _run(self, *extra: str) -> tuple[int, str, str]:
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            rc = retro.main(["--root", str(self.root), "known-issues", "--retro", self.RID,
                             *extra])
        return rc, out.getvalue(), err.getvalue()

    def _section(self, text: str) -> str:
        return text.split("## Known issues carried", 1)[1].split("\n## ", 1)[0]

    def test_one_row_per_open_bug_of_the_run_is_written_inside_the_table(self) -> None:
        """AC1. MUTANT: append the rows at the end of the file - they land in the accuracy
        section, the close's reader returns none of them, and the report reads both unruled.
        MUTANT: treat a section holding a table as one with none - a second header lands above
        the first."""
        self._bug("BG0001")
        self._bug("BG0002")
        path = self._retro()
        rc, out, err = self._run("--write")
        self.assertEqual(0, rc, out + err)
        text = path.read_text(encoding="utf-8")
        section = self._section(text)
        for bid in ("BG0001", "BG0002"):
            self.assertEqual(1, section.count(f"| {bid} |"), section)
            self.assertNotIn(bid, text.split("## Estimate vs actual", 1)[1],
                             "a row after a later section is a row the close never reads")
        ids = sorted(r["id"] for r in retro.carried_issues(text, root=self.root))
        self.assertEqual(["BG0001", "BG0002"], ids)
        self.assertIn(retro.known_issues_table() + "\n| BG0001 |  |  |  |\n| BG0002 |  |  |  |\n",
                      text, "the rows extend the one table, straight after its last row")
        self.assertEqual(1, section.count(retro.known_issues_table()), "one table, one header")
        import sprint_report  # noqa: PLC0415 - the close's own reader of the table
        self.assertEqual(["BG0001", "BG0002"],
                         sorted(r["id"] for r in sprint_report._carried_issues(self.root,
                                                                               self.RID)))
        self.assertIn("BG0001, BG0002", out)

    def test_without_write_the_rows_are_reported_and_nothing_is_written(self) -> None:
        """The verb is read-only unless told to write. MUTANT: write whatever the flag says."""
        self._bug("BG0001")
        path = self._retro()
        before = path.read_bytes()
        rc, out, err = self._run()
        self.assertEqual(0, rc, out + err)
        self.assertEqual(before, path.read_bytes())
        self.assertIn("would write 1 row(s)", out)
        self.assertIn("BG0001", out)

    def test_a_recorded_ruling_is_kept_and_a_second_run_adds_nothing(self) -> None:
        """AC2. MUTANT: rewrite every row the run raised - Maya's ruling is lost. MUTANT: skip the
        present-row check - BG0001 is doubled and a second run doubles BG0002 too."""
        self._bug("BG0001")
        self._bug("BG0002")
        ruled = "| BG0001 | not-stop-ship | Maya Patel | 2026-11-22 |"
        path = self._retro(ruled + "\n")
        rc, out, err = self._run("--write")
        self.assertEqual(0, rc, out + err)
        once = path.read_text(encoding="utf-8")
        section = self._section(once)
        self.assertIn(ruled, section, "the ruling is kept word for word")
        self.assertIn(ruled + "\n| BG0002 |  |  |  |\n", section, "the new row follows it")
        self.assertIn("wrote 1 row(s)", out)
        self.assertIn("BG0002; 1 already in the table", out)
        self.assertEqual(1, section.count("| BG0001 |"))
        self.assertEqual(1, section.count("| BG0002 |"))
        rows = {r["id"]: r for r in retro.carried_issues(once, root=self.root)}
        self.assertTrue(rows["BG0001"]["ok"])
        self.assertFalse(rows["BG0002"]["ok"], "the new row is left for the operator to rule")
        self.assertEqual("", rows["BG0002"]["ruling"])
        rc, out, err = self._run("--write")
        self.assertEqual(0, rc, out + err)
        self.assertEqual(once, path.read_text(encoding="utf-8"), "a second run adds nothing")
        self.assertIn("already", out)

    def test_a_closed_bug_and_another_runs_bug_get_no_row(self) -> None:
        """AC3. BG0004 is Fixed; BG0005 is open and stamped in this run's window, but its stamp
        names another run's close; BG0006 was raised the day before the run opened. MUTANT: drop
        the terminal-status filter - BG0004 gets a row. MUTANT: place by moment alone - BG0005
        gets a row. BG0003 is the control."""
        self._bug("BG0003")
        self._bug("BG0004", status="Fixed")
        self._bug("BG0005", stamp="RUN-01OTHERRUN1 close, 2026-11-22T10:30:00Z")
        self._bug("BG0006", stamp="none open - raised outside a delivery batch, "
                                  "2026-11-21T10:00:00Z")
        path = self._retro()
        rc, out, err = self._run("--write")
        self.assertEqual(0, rc, out + err)
        section = self._section(path.read_text(encoding="utf-8"))
        self.assertIn("| BG0003 |", section)
        for bid in ("BG0004", "BG0005", "BG0006"):
            self.assertNotIn(bid, section)

    def test_a_run_that_raised_no_open_finding_owes_no_row(self) -> None:
        """A run with nothing open says so and leaves the retro as it was."""
        self._bug("BG0004", status="Fixed")
        path = self._retro()
        before = path.read_bytes()
        rc, out, err = self._run("--write")
        self.assertEqual(0, rc, out + err)
        self.assertIn(f"run {self.RUN} raised no open finding", out)
        self.assertEqual(before, path.read_bytes())

    def test_a_stamp_naming_this_run_among_others_keeps_its_row(self) -> None:
        """A stamp that names this run is this run's, whatever else it names. MUTANT: refuse any
        stamp naming a run - this run's own close finding loses its row."""
        self._bug("BG0007", stamp=f"{self.RUN} close, 2026-11-22T11:00:00Z")
        path = self._retro()
        rc, out, err = self._run("--write")
        self.assertEqual(0, rc, out + err)
        self.assertIn("| BG0007 |", self._section(path.read_text(encoding="utf-8")))

    def test_a_section_with_no_table_and_a_retro_with_no_section_get_one(self) -> None:
        """A section holding no table gets the header and the rows under its heading; a retro
        with no section gets one at its end. Either way the reader returns the row."""
        self._bug("BG0001")
        path = self._retro()
        bare = path.read_text(encoding="utf-8").replace(retro.known_issues_table() + "\n", "")
        for text in (bare, bare.split("## Known issues carried", 1)[0]):
            with self.subTest(section="## Known issues carried" in text):
                path.write_text(text, encoding="utf-8")
                rc, out, err = self._run("--write")
                self.assertEqual(0, rc, out + err)
                done = path.read_text(encoding="utf-8")
                self.assertEqual(["BG0001"], [r["id"] for r in retro.carried_issues(done)])
                self.assertIn(retro.known_issues_table(), done)
                self.assertIn("| BG0001 |", done.split("## Estimate vs actual", 1)[0])

    def test_a_retro_the_writer_cannot_place_is_refused_and_untouched(self) -> None:
        """No retro, a retro naming no run, a run neither open nor archived, a run with no start
        and an unreadable run state each refuse, naming why, and write nothing."""
        self._bug("BG0001")
        rc, _out, err = self._run("--write")
        self.assertEqual((1, True), (rc, "not found" in err))
        path = self._retro()
        good = path.read_text(encoding="utf-8")
        cases = (
            ("names no run", good.replace(f"> **Run:** {self.RUN}", "> **Run:** -"), None),
            ("neither open nor archived", good.replace(self.RUN, "RUN-01ELSEWHERE1"), None),
            ("no start time", good, {"run_id": self.RUN, "outcome": run_state.RUNNING}),
            ("cannot be read", good, "{not json"),
        )
        for why, text, state in cases:
            with self.subTest(why=why):
                path.write_text(text, encoding="utf-8")
                if isinstance(state, dict):
                    run_state.write(self.root, state)
                elif isinstance(state, str):
                    run_state.path(self.root).write_text(state, encoding="utf-8")
                rc, out, err = self._run("--write")
                self.assertEqual(1, rc, out + err)
                self.assertIn(why, err)
                self.assertEqual(text, path.read_text(encoding="utf-8"))
        path.write_bytes(b"\xff\xfe# not utf-8\n")
        rc, out, err = self._run("--write")
        self.assertEqual((1, b"\xff\xfe# not utf-8\n"), (rc, path.read_bytes()), out + err)
        self.assertIn("refused", err)

    def test_a_retro_holding_the_section_twice_is_written_where_the_close_reads(self) -> None:
        """A hand edit left the scaffold's empty section and added a second one, ruling BG0001,
        below the accuracy section. The close's reader keeps the last section of a repeated
        heading, so the row goes there: BG0002 is read with BG0001, the first section is left as
        it was, and a second run adds nothing. MUTANT: take the first section - BG0002 lands
        where the close never reads it, and each further run writes it again."""
        self._bug("BG0001")
        self._bug("BG0002")
        ruled = "| BG0001 | not-stop-ship | Maya Patel | 2026-11-22 |"
        path = self._retro()
        first = path.read_text(encoding="utf-8")
        path.write_text(first + f"\n## Known issues carried\n\n{retro.known_issues_table()}\n"
                        f"{ruled}\n", encoding="utf-8")
        rc, out, err = self._run("--write")
        self.assertEqual(0, rc, out + err)
        once = path.read_text(encoding="utf-8")
        self.assertTrue(once.startswith(first), "the first section is left as it was")
        self.assertTrue(once.endswith(ruled + "\n| BG0002 |  |  |  |\n"), once)
        self.assertEqual(["BG0001", "BG0002"],
                         sorted(r["id"] for r in retro.carried_issues(once, root=self.root)))
        import sprint_report  # noqa: PLC0415 - the close's own reader of the table
        self.assertEqual(["BG0001", "BG0002"],
                         sorted(r["id"] for r in sprint_report._carried_issues(self.root,
                                                                               self.RID)))
        rc, out, err = self._run("--write")
        self.assertEqual(0, rc, out + err)
        self.assertEqual(once, path.read_text(encoding="utf-8"), "a second run adds nothing")

    def test_a_retro_that_cannot_be_read_raises_value_error_naming_it(self) -> None:
        """`known_issues` says it raises ValueError naming why when the retro is unreadable: a
        retro the process cannot open and one that is not UTF-8 each raise it, naming the retro,
        and the CLI refuses with exit 1. MUTANT: catch only the decode error - the unopenable
        retro raises PermissionError. MUTANT: catch only OSError - the undecodable retro raises
        a bare UnicodeDecodeError that names no retro."""
        self._bug("BG0001")
        path = self._retro()
        path.write_bytes(b"\xff\xfe# not utf-8\n")
        with self.assertRaises(ValueError) as ctx:
            retro.known_issues(self.root, self.RID, write=True)
        self.assertIn(f"{path} cannot be read", str(ctx.exception))
        if os.name == "posix" and os.geteuid() != 0:
            self._retro()
            path.chmod(0)
            self.addCleanup(path.chmod, 0o644)
            with self.assertRaises(ValueError) as ctx:
                retro.known_issues(self.root, self.RID, write=True)
            self.assertIn(f"{path} cannot be read", str(ctx.exception))
            rc, out, err = self._run("--write")
            self.assertEqual(1, rc, out + err)
            self.assertIn(f"refused: {path} cannot be read", err)

    def test_an_archived_run_is_read_once_it_has_closed(self) -> None:
        """After the close the run is in the archive and a later run may be open."""
        self._bug("BG0001")
        run_state.archive(self.root, {"run_id": self.RUN, "started_at": "2026-11-22T09:00:00Z",
                                      "ended_at": "2026-11-22T18:00:00Z", "batch": []})
        run_state.write(self.root, {"run_id": "RUN-01LATERRUN1", "outcome": run_state.RUNNING,
                                    "started_at": "2026-11-23T09:00:00Z", "batch": []})
        path = self._retro()
        rc, out, err = self._run("--write", "--format", "json")
        self.assertEqual(0, rc, out + err)
        self.assertEqual(["BG0001"], json.loads(out)["added"])
        self.assertIn("| BG0001 |", self._section(path.read_text(encoding="utf-8")))

    def test_a_graduation_cr_ruled_by_its_class_code_gets_no_second_row(self) -> None:
        """A retro rules a graduation CR by its lesson class's code, as the close's reader
        resolves it. MUTANT: read the present rows without the store's link - CR0001, the CR
        LC-001's graduation filed in the run, is written again under its own id."""
        (self.root / "sdlc-studio" / "change-requests").mkdir(parents=True)
        (self.root / "sdlc-studio" / "change-requests" / "CR0001-fix-the-path.md").write_text(
            "# CR0001: fix the path\n\n> **Status:** Proposed\n> **Raised-in-batch:** "
            f"{self.RUN} close, 2026-11-22T11:00:00Z\n> **Created:** 2026-11-22\n",
            encoding="utf-8")
        (self.root / "sdlc-studio" / "lessons.jsonl").write_text(json.dumps(
            {"id": "LC-001", "class": "a trap", "rule": "r", "behaviour": "b",
             "inject": ["build"], "hits": [], "state": "graduating", "cr": "CR0001",
             "recorded_run": self.RUN}) + "\n", encoding="utf-8")
        self._bug("BG0001")
        path = self._retro("| LC-001 | deferred | Maya Patel | 2026-11-22 |\n")
        rc, out, err = self._run("--write", "--format", "json")
        self.assertEqual(0, rc, out + err)
        res = json.loads(out)
        self.assertEqual((["BG0001"], ["CR0001"]), (res["added"], res["present"]))
        self.assertNotIn("| CR0001 |", path.read_text(encoding="utf-8"))

    def test_a_finding_that_cannot_be_reread_keeps_its_row(self) -> None:
        """A finding the report placed in the run but whose file no longer resolves has no stamp
        to read another run's id from, so it keeps its row rather than vanishing from the table.
        MUTANT: drop the guard - the writer dies on the unresolved id."""
        self._bug("BG0001")
        path = self._retro()
        with mock.patch.object(retro.sdlc_md, "find_by_id", return_value=None):
            rc, out, err = self._run("--write")
        self.assertEqual(0, rc, out + err)
        self.assertIn("| BG0001 |", self._section(path.read_text(encoding="utf-8")))


class StaleOpenStampTests(InteractiveSprintFixture):
    """A run opened before any sub-agent transcript existed carries an open stamp that does not
    hold sub-agents, while the reading taken at the close does. The capture decides whether a
    supplied delegated total is already inside the figure from its own reading as the close, as
    the report does once it stamps one, so the two state one total for one run.

    MUTANTS this must fail on: the capture's reading left out of the decision (the stamps alone
    decide); the supplied total added whatever the reading holds; the total left out of a
    reading that holds no sub-agents."""

    def _agent(self, tokens: int = 300_000) -> None:
        sub = self.transcripts / "s1" / "subagents"
        sub.mkdir(parents=True)
        (sub / "agent-a1.jsonl").write_text(
            json.dumps({"isSidechain": True, "message": {"usage": {"input_tokens": tokens}}})
            + "\n", encoding="utf-8")

    def _opened(self) -> None:
        self._session("s1.jsonl", {"input_tokens": 60_000})
        self._open_run()
        stamp = run_state.read(str(self.root))[run_state.TOKEN_STAMPS][0]
        self.assertFalse(stamp.get("subagents"), "premise: the open stamp predates the agents")

    def _cap(self) -> dict:
        return retro.run_attributed_tokens(str(self.root), "RETRO9002",
                                           transcripts_dir=self.transcripts)

    def test_a_claude_reading_holding_subagents_is_not_topped_up_by_a_supplied_total(self) -> None:
        self._opened()
        self._agent()
        self._append("s1.jsonl", {"input_tokens": 400_000})
        run_state.record_delegated_tokens(str(self.root), 300_000, agent="a1")
        cap = self._cap()
        self.assertTrue(cap["reads_subagents"], "premise: the reading holds the agent")
        self.assertEqual((cap["tokens"], cap["measured_tokens"], cap["delegated_tokens"]),
                         (700_000, 700_000, 0))
        self.assertFalse(cap["lower_bound"])
        self.assertIn("not added", cap["basis"])
        self.assertNotIn("counted in both", cap["basis"])

    def test_a_reading_without_subagent_transcripts_still_adds_the_supplied_total(self) -> None:
        self._opened()
        self._append("s1.jsonl", {"input_tokens": 400_000})
        run_state.record_delegated_tokens(str(self.root), 300_000, agent="a1")
        cap = self._cap()
        self.assertFalse(cap["reads_subagents"], "premise: the reading holds no agent")
        self.assertEqual((cap["tokens"], cap["measured_tokens"], cap["delegated_tokens"]),
                         (700_000, 400_000, 300_000))
        self.assertTrue(cap["lower_bound"])
        self.assertIn("LOWER BOUND", cap["basis"])


class LaneRunDelegatedTotalTests(InteractiveSprintFixture):
    """A run whose every reading holds its subagents still misses a `claude -p` lane run, a
    session of its own that no reading holds: its delegated record (untagged, provenance
    `lanes.HARNESS_OUTPUT`) is added, and an in-session subagent's untagged record, already in
    the reading, is not.

    MUTANTS this must fail on: the lane run's record left out whenever the stamps hold the
    subagents; every untagged record added over such stamps; the lane run recognised by its
    agent name instead of its provenance."""

    LANE = 250_000
    AGENT = 300_000

    def _whole_run(self) -> None:
        """A run opened and read with the subagent transcripts present, so every stamp, and
        the closing reading, say they hold the subagents."""
        sub = self.transcripts / "s1" / "subagents"
        sub.mkdir(parents=True)
        (sub / "agent-a1.jsonl").write_text(
            json.dumps({"isSidechain": True,
                        "message": {"usage": {"input_tokens": self.AGENT}}}) + "\n",
            encoding="utf-8")
        self._session("s1.jsonl", {"input_tokens": 60_000})
        self._open_run()
        stamps = run_state.read(str(self.root))[run_state.TOKEN_STAMPS]
        self.assertTrue(all(s.get("subagents") for s in stamps),
                        "premise: every stamp holds the subagents")
        self._append("s1.jsonl", {"input_tokens": 400_000})

    def _cap(self) -> dict:
        return retro.run_attributed_tokens(str(self.root), "RETRO9002",
                                           transcripts_dir=self.transcripts)

    def test_lane_run_total_added_when_every_reading_holds_subagents(self) -> None:
        """AC1."""
        from lib import lanes
        self._whole_run()
        run_state.record_delegated_tokens(str(self.root), self.LANE, agent="lane-run-claude",
                                          provenance=lanes.HARNESS_OUTPUT)
        cap = self._cap()
        self.assertTrue(cap["reads_subagents"], "premise: the reading holds the subagents")
        self.assertEqual(cap["measured_tokens"], 400_000)
        self.assertEqual((cap["tokens"], cap["delegated_tokens"]),
                         (400_000 + self.LANE, self.LANE))
        self.assertIn(f"{self.LANE:,}", cap["basis"])
        self.assertIn("lane run", cap["basis"])
        self.assertNotIn("tagged to another harness", cap["basis"])

    def test_in_session_subagent_record_still_excluded(self) -> None:
        """AC3, with a lane run beside it: only the lane run is added."""
        from lib import lanes
        self._whole_run()
        run_state.record_delegated_tokens(str(self.root), self.AGENT, agent="a1")
        alone = self._cap()
        self.assertEqual((alone["tokens"], alone["delegated_tokens"]), (400_000, 0))
        self.assertIn("not added", alone["basis"])
        self.assertNotIn("lane run", alone["basis"])
        run_state.record_delegated_tokens(str(self.root), self.LANE, agent="a1",
                                          provenance=lanes.HARNESS_OUTPUT)
        both = self._cap()
        self.assertEqual((both["tokens"], both["delegated_tokens"]),
                         (400_000 + self.LANE, self.LANE))

    def test_a_supplied_record_named_like_a_lane_run_is_not_one(self) -> None:
        """The provenance decides, not the agent's name."""
        self._whole_run()
        run_state.record_delegated_tokens(str(self.root), self.LANE, agent="lane-run-claude")
        cap = self._cap()
        self.assertEqual((cap["tokens"], cap["delegated_tokens"]), (400_000, 0))


if __name__ == "__main__":
    unittest.main()
