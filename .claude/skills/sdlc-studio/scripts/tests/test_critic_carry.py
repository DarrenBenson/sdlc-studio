"""A REJECT carried at the review cap: which of its findings become criteria of the carried bug.

Only a `[new]` finding that is not an info ruling is a redelivery's work. A `[pre-existing]`
finding is already filed as its own bug and an info item records a closure; both are named in the
carried bug's summary and given no criterion. Driven through `critic.py record`, the shipped entry
point, in a throwaway workspace; nothing reads this repository's own config, ledgers or state.
"""
# test-census-subject: .claude/skills/sdlc-studio/scripts/critic.py
from __future__ import annotations

import contextlib
import io
import os
import re
import subprocess
import sys
import tempfile
import unittest
import unittest.mock
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(SCRIPTS))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import critic  # noqa: E402
import test_sprint_drive_step as stepped  # noqa: E402
import verify_ac  # noqa: E402
from lib import run_state, sdlc_md  # noqa: E402

UNIT = "US0001"
BLOCKING = "BLOCKING: [new] the parser drops the last row"
LOW = "[new] low: the changelog names a flag no test pins"
INFO = "[new] info, round-1 rulings: every round-1 finding is CLOSED"
PRE = "[pre-existing] BG0777 the gate is slow"
ISSUES = "; ".join((BLOCKING, INFO, PRE, LOW))


def _workspace(d: str) -> Path:
    root = Path(d)
    stories = root / "sdlc-studio" / "stories"
    stories.mkdir(parents=True)
    (stories / f"{UNIT}-a-unit.md").write_text(
        f"# {UNIT}: a unit\n\n> **Status:** Review\n> **Epic:** EP0001\n> **Points:** 3\n"
        "> **Affects:** src/unit.py\n\n## Acceptance Criteria\n\n"
        "- [ ] **AC1** the parser keeps every row\n  - **Verify:** pytest tests/t.py::T::test_a\n",
        encoding="utf-8")
    (root / "src").mkdir()
    (root / "src" / "unit.py").write_text("x = 1\n", encoding="utf-8")
    (root / "sdlc-studio" / ".config.yaml").write_text(
        "review:\n  require_brief_provenance: false\n", encoding="utf-8")
    return root


def _file_bug(root: Path, bug_id: str, status: str | None = "Open") -> None:
    bugs = root / "sdlc-studio" / ("change-requests" if bug_id.startswith("CR") else "bugs")
    bugs.mkdir(parents=True, exist_ok=True)
    line = "" if status is None else f"> **Status:** {status}\n"
    (bugs / f"{bug_id}-a-bug.md").write_text(
        f"# {bug_id}: a bug\n\n{line}> **Severity:** Low\n", encoding="utf-8")


def _reject(root: Path, issues: str) -> tuple[int, str]:
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
        rc = critic.main(["record", "--unit", UNIT, "--verdict", "REJECT", "--reviewer", "rev-a",
                          "--author", "builder", "--issues", issues, "--root", str(root)])
    return rc, buf.getvalue()


class CarriedCriteriaTests(unittest.TestCase):
    def setUp(self) -> None:
        self._env = os.environ.get(run_state.TRANSCRIPTS_ENV)
        os.environ[run_state.TRANSCRIPTS_ENV] = "/nonexistent-transcripts-for-tests"

    def tearDown(self) -> None:
        if self._env is None:
            os.environ.pop(run_state.TRANSCRIPTS_ENV, None)
        else:
            os.environ[run_state.TRANSCRIPTS_ENV] = self._env

    def test_carried_criteria_skip_info_and_pre_existing(self) -> None:
        """AC1. MUTANTS: HEAD's one criterion per item; info kept as a criterion; a
        pre-existing item kept as a criterion; an item dropped from the summary altogether."""
        with tempfile.TemporaryDirectory() as d:
            root = _workspace(d)
            _file_bug(root, "BG0777")
            run_state.open_run(root, batch=[UNIT, "US0002"], goal="g")
            self.assertEqual(0, _reject(root, "[new] the parser drops a row")[0])
            rc, out = _reject(root, ISSUES)
            self.assertEqual(0, rc, out)
            bugs = [b for b in (root / "sdlc-studio" / "bugs").glob("BG*.md")
                    if not b.name.startswith("BG0777")]
            self.assertEqual(1, len(bugs), out)
            text = sdlc_md.read_text_safe(bugs[0])
            titles = [b.title for b in verify_ac.criteria_blocks(text)]
            findings = [t for t in titles if "REJECT finding no longer holds" in t]
            self.assertEqual(2, len(findings), titles)
            self.assertTrue(any("the parser drops the last row" in t for t in findings), titles)
            self.assertTrue(any("the changelog names a flag" in t for t in findings), titles)
            self.assertFalse(any("round-1 rulings" in t or "BG0777" in t for t in titles), titles)
            summary = text.split("## Summary", 1)[1].split("## ", 1)[0]
            self.assertIn("Not carried as criteria, pre-existing items already filed under "
                          "their own id: [pre-existing] BG0777 the gate is slow", summary)
            self.assertIn("Not carried as criteria, info items: "
                          "[new] info, round-1 rulings", summary)
            self.assertNotIn("filed as their own bugs", summary)

    def test_carried_criteria_skip_info_and_pre_existing_unit(self) -> None:
        """AC1. The reader itself: tags other than a non-info `[new]` or `[regression]` give no
        criterion, and an untagged or `[gap]` item still does."""
        row = {"round": 2, "issues": "; ".join((
            "[regression] a regression", "[gap] a missing test", "an untagged item",
            "[New] INFO: closed", "[pre-existing] BG0001 old", "[new] information leak"))}
        with tempfile.TemporaryDirectory() as d:
            _file_bug(Path(d), "BG0001")
            acs, verify = critic.carried_criteria("US0001", "", row, Path(d))
        joined = "\n".join(acs)
        for kept in ("a regression", "a missing test", "an untagged item", "information leak"):
            self.assertIn(kept, joined)
        for gone in ("closed", "BG0001"):
            self.assertNotIn(gone, joined)
        self.assertEqual(4, len(acs), acs)
        self.assertEqual(len(acs), len(verify))

    def test_carried_blocking_and_uncited_items_keep_a_criterion(self) -> None:
        """AC1. A BLOCKING finding is never an info ruling, `info` opens an info ruling only in
        its written forms, an untagged item is never info, and a `[pre-existing]` item is left
        without a criterion only when it cites an id that already files it."""
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        for bug in ("BG0777", "CR0123"):
            # A change request has no `Open` status: its open one is `Proposed`.
            _file_bug(Path(tmp.name), bug, status="Proposed" if bug.startswith("CR") else "Open")

        def split(*items: str) -> tuple[list[str], list[str], list[str]]:
            return critic.carried_split({"round": 2, "issues": "; ".join(items)},
                                        Path(tmp.name))

        leak = "[new] info leak: the access token is written to the run log (x.py:3)"
        findings, pre, info = split(f"BLOCKING: {leak}")
        self.assertEqual([f"BLOCKING: {leak}"], findings)
        self.assertEqual(([], []), (pre, info))
        findings, pre, info = split("BLOCKING: [new] info: the token leaks")
        self.assertEqual(1, len(findings))
        self.assertEqual([], info)
        findings, _, info = split(leak)  # unmarked, an ordinary finding all the same
        self.assertEqual([leak], findings)
        self.assertEqual([], info)
        findings, _, info = split("[new] info-level logging hides the failure")
        self.assertEqual(1, len(findings))
        self.assertEqual([], info)
        for ruling in ("[new] info: closed", "[new] info, round 1: closed",
                       "[new] info sample: closed", "[new] INFO: closed"):
            findings, _, info = split(ruling)
            self.assertEqual(([], [ruling]), (findings, info), ruling)
        findings, _, info = split("info: an untagged ruling")
        self.assertEqual(["info: an untagged ruling"], findings)
        self.assertEqual([], info)
        findings, pre, _ = split("[pre-existing] the gate is slow")
        self.assertEqual(["[pre-existing] the gate is slow"], findings)
        self.assertEqual([], pre)
        findings, pre, _ = split("[pre-existing] BG0777 the gate is slow")
        self.assertEqual(([], ["[pre-existing] BG0777 the gate is slow"]), (findings, pre))
        findings, pre, _ = split("[pre-existing] CR0123 the gate is slow")
        self.assertEqual(1, len(pre))
        findings, pre, _ = split("BLOCKING: [pre-existing] BG0777 the gate is slow")
        self.assertEqual(1, len(findings))
        self.assertEqual([], pre)


class FiledIdTests(unittest.TestCase):
    """A `[pre-existing]` item is set apart as filed only when it cites, in a filing form, a bug
    or change request that is on disk and still open."""

    def setUp(self) -> None:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        _file_bug(self.root, "BG0777")
        _file_bug(self.root, "BG0888", status="Fixed")
        # A project decorates its status line: release context, bold, case, or no line at all.
        _file_bug(self.root, "BG0901", status="Fixed (v2.83.0)")
        _file_bug(self.root, "BG0902", status="fixed")
        _file_bug(self.root, "BG0903", status="**Fixed**")
        _file_bug(self.root, "BG0904", status=None)
        _file_bug(self.root, "BG0905", status="Open (v2.84.0)")
        _file_bug(self.root, "CR0101", status="Complete")
        _file_bug(self.root, "CR0102", status="Rejected")
        _file_bug(self.root, "CR0103", status="Proposed")

    def _split(self, item: str) -> tuple[list[str], list[str]]:
        findings, pre, _ = critic.carried_split({"round": 2, "issues": item}, self.root)
        return findings, pre

    def test_a_crc32_is_not_a_filing(self) -> None:
        for item in ("[pre-existing] the CRC32 check skips empty files",
                     "[pre-existing] (CRC32) the check skips empty files",
                     "[pre-existing] CRC32 the check skips empty files",
                     "[pre-existing] filed as CRC32: the check skips empty files"):
            self.assertEqual(([item], []), self._split(item), item)

    def test_an_in_passing_or_fixed_id_is_not_a_filing(self) -> None:
        for item in ("[pre-existing] same class as BG0777: the gate is slow",
                     "[pre-existing] the gate is slow, see BG0777",
                     "[pre-existing] BG0888 the gate is slow",
                     "[pre-existing] the gate is slow (BG0888)",
                     "[pre-existing] filed as BG0888: the gate is slow",
                     "[pre-existing] BG0999 the gate is slow",
                     "[pre-existing] the gate is slow (BG0901)",
                     "[pre-existing] the gate is slow (BG0902)",
                     "[pre-existing] the gate is slow (BG0903)",
                     "[pre-existing] the gate is slow (BG0904)"):
            self.assertEqual(([item], []), self._split(item), item)
        # With no root to resolve against, no id counts as a filing.
        row = {"round": 2, "issues": "[pre-existing] BG0777 the gate is slow"}
        self.assertEqual(["[pre-existing] BG0777 the gate is slow"],
                         critic.carried_split(row)[0])

    def test_an_open_bug_citation_is_a_filing(self) -> None:
        for item in ("[pre-existing] BG0777 the gate is slow",
                     "[pre-existing] the gate is slow (BG0777)",
                     "[pre-existing] the gate is slow, filed as BG0777",
                     "[pre-existing] the gate is slow, tracked under BG0777"):
            self.assertEqual(([], [item]), self._split(item), item)
        # One filing among several mentions is enough.
        item = "[pre-existing] same class as BG0888, the gate is slow (BG0777)"
        self.assertEqual(([], [item]), self._split(item))
        # A decorated open status still reads as open.
        item = "[pre-existing] the gate is slow (BG0905)"
        self.assertEqual(([], [item]), self._split(item))
        # Under schema v3 a new bug is filed at `inbox`, and a project can declare statuses of
        # its own: both are open, so an item citing such a bug is filed. A Fixed one still is not.
        (self.root / "sdlc-studio" / ".config.yaml").write_text(
            "schema_version: 3\nstatus_vocab:\n  bug:\n    - Gated\n", encoding="utf-8")
        _file_bug(self.root, "BG0911", status="inbox")
        _file_bug(self.root, "BG0912", status="Gated")
        for item in ("[pre-existing] the gate is slow (BG0911)",
                     "[pre-existing] the gate is slow, filed as BG0912"):
            self.assertEqual(([], [item]), self._split(item), item)
        item = "[pre-existing] the gate is slow (BG0888)"
        self.assertEqual(([item], []), self._split(item))

    def test_one_open_filing_among_several_filing_forms_is_enough(self) -> None:
        # Both ids match a filing form: the Fixed one comes first, the open one second, and the
        # item is filed whichever order they are written in.
        for item in ("[pre-existing] (BG0888) the gate is slow (BG0777)",
                     "[pre-existing] (BG0777) the gate is slow (BG0888)",
                     "[pre-existing] (BG0999) the gate is slow, filed as BG0777",
                     "[pre-existing] BG0888 the gate is slow (BG0901) (CR0103)"):
            self.assertEqual(([], [item]), self._split(item), item)
        # Two filing forms, neither open: still a finding.
        item = "[pre-existing] (BG0888) the gate is slow (BG0901)"
        self.assertEqual(([item], []), self._split(item))

    def test_a_change_request_filing_follows_its_own_terminal_set(self) -> None:
        # Complete and Rejected are terminal for a change request, Proposed is open.
        for item in ("[pre-existing] the gate is slow (CR0101)",
                     "[pre-existing] CR0102 the gate is slow",
                     "[pre-existing] the gate is slow, filed as CR0101"):
            self.assertEqual(([item], []), self._split(item), item)
        for item in ("[pre-existing] the gate is slow (CR0103)",
                     "[pre-existing] CR0103 the gate is slow"):
            self.assertEqual(([], [item]), self._split(item), item)

    def test_every_filing_verb_sets_an_open_bug_apart(self) -> None:
        for verb in ("filed", "tracked", "held", "logged"):
            for prep in ("as", "under", "in"):
                item = f"[pre-existing] the gate is slow, {verb} {prep} BG0777"
                self.assertEqual(([], [item]), self._split(item), item)
                closed = f"[pre-existing] the gate is slow, {verb} {prep} BG0888"
                self.assertEqual(([closed], []), self._split(closed), closed)
        # A verb outside the set, or a preposition outside it, is a mention.
        for item in ("[pre-existing] the gate is slow, noted as BG0777",
                     "[pre-existing] the gate is slow, filed by BG0777"):
            self.assertEqual(([item], []), self._split(item), item)


class OwnTheFragmentTests(unittest.TestCase):
    """`_own_the_fragment` swaps the carried unit's fragment for the carry bug's, whether the
    Affects entry writes the path plainly or with a leading `./`."""

    def _swap(self, entry: str, unit: str = "US0001", bug: str = "BG0009") -> str:
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "bug.md"
            f.write_text(f"# {bug}: b\n\n> **Affects:** src/a.py, {entry}, src/b.py\n",
                         encoding="utf-8")
            critic._own_the_fragment(str(f), unit, bug)
            return next(ln for ln in f.read_text(encoding="utf-8").splitlines()
                        if ln.startswith("> **Affects:**"))

    def test_a_dot_slash_fragment_is_swapped(self) -> None:
        for entry, want in (("./changelog.d/US0001.md", "changelog.d/BG0009.md"),
                            ("`./changelog.d/US0001.md`", "`changelog.d/BG0009.md`"),
                            ("./changelog.d/US0001.md (new)", "changelog.d/BG0009.md (new)")):
            self.assertEqual(f"> **Affects:** src/a.py, {want}, src/b.py", self._swap(entry), entry)

    def test_a_dot_slash_path_that_is_not_the_fragment_stays(self) -> None:
        for entry in ("./changelog.d/US00010.md", "./docs/changelog.d/US0001.md",
                      "../changelog.d/US0001.md"):
            self.assertEqual(f"> **Affects:** src/a.py, {entry}, src/b.py", self._swap(entry), entry)


DECISIONS = """# Decisions

| ID | Decision | Rationale | Status | Supersedes | Date |
| --- | --- | --- | --- | --- | --- |
| D0001 | US0001 gets one review round past the cap. | The operator asked for it. | accepted | -- | 2026-12-13 |
| D0002 | US0002 gets one review round past the cap. | Another unit. | accepted | -- | 2026-12-13 |
"""


class RulingRoundCarryTests(unittest.TestCase):
    """A round an operator ruling allows past the cap extends the delivery it follows, even when
    the open run holding the unit first reviews it there, so its REJECT stands at the cap."""

    def setUp(self) -> None:
        self._env = os.environ.get(run_state.TRANSCRIPTS_ENV)
        os.environ[run_state.TRANSCRIPTS_ENV] = "/nonexistent-transcripts-for-tests"

    def tearDown(self) -> None:
        if self._env is None:
            os.environ.pop(run_state.TRANSCRIPTS_ENV, None)
        else:
            os.environ[run_state.TRANSCRIPTS_ENV] = self._env

    def _ruled_reject(self, root: Path, ruling: str | None = "D0001") -> tuple[int, str]:
        argv = ["record", "--unit", UNIT, "--verdict", "REJECT", "--reviewer", "rev-a",
                "--author", "builder", "--issues", BLOCKING, "--root", str(root)]
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
            rc = critic.main(argv + (["--ruling", ruling] if ruling else []))
        return rc, buf.getvalue()

    def _at_cap_then_run(self, d: str, before: int = 2, cap: int | None = None) -> Path:
        """`before` REJECTs recorded before any run (2 is the default cap, with nothing to carry
        to), then a run opened holding the unit, so its own base starts after them. `cap` sets
        `review.max_rounds`."""
        root = _workspace(d)
        (root / "sdlc-studio" / "decisions.md").write_text(DECISIONS, encoding="utf-8")
        if cap is not None:
            (root / "sdlc-studio" / ".config.yaml").write_text(
                f"review:\n  max_rounds: {cap}\n", encoding="utf-8")
        for _ in range(before):
            self.assertEqual(0, _reject(root, "[new] the parser drops a row")[0])
        run_state.open_run(root, batch=[UNIT, "US0002"], goal="g")
        return root

    def test_a_ruled_round_reject_can_be_carried(self) -> None:
        """AC1. MUTANTS: HEAD, which counts the ruled round as round 1 of the run's delivery and
        records no ruling; the ruling recorded but the row still numbered from the run's base."""
        import sprint  # noqa: PLC0415 - the close's own predicate
        with tempfile.TemporaryDirectory() as d:
            root = self._at_cap_then_run(d)
            rc, out = self._ruled_reject(root)
            self.assertEqual(0, rc, out)
            rulings = critic.read_round_rulings(root)
            self.assertEqual([(UNIT, "3", "D0001")],
                             [(r["unit"], r["round"], r["ruling"]) for r in rulings], out)
            rounds = critic.delivery_rounds(root, UNIT)
            self.assertEqual(3, critic.rounds_spent(rounds), rounds)
            state = run_state.read(root)
            self.assertNotIn(UNIT, state["batch"], out)
            drop = [c for c in state["batch_changes"] if c.get("action") == "drop"
                    and sdlc_md.norm_id(str(c.get("id"))) == UNIT]
            self.assertEqual(1, len(drop), state["batch_changes"])
            bug = critic.carried_to(root, UNIT, drop[0]["reason"], state)
            self.assertTrue(bug, drop[0])
            held = [h for h in sprint.unanswered_units(root, state)["unanswered"]
                    if h["unit"] == UNIT]
            self.assertFalse(any(sprint.WHY_REJECT in h["why"] for h in held), held)
            for h in held:
                self.assertEqual([bug], h["filed"], held)

    def test_a_ruling_extends_no_delivery_below_its_cap_or_when_refused(self) -> None:
        """The ruling extends the earlier delivery only past that delivery's cap, and only when
        `ruling_refusal` accepts it. MUTANTS: the earlier cap read with `<`, so one earlier round
        is extended; the refusal check dropped, so a decision about another unit is recorded."""
        for before, ruling in ((1, "D0001"), (2, "D0002")):
            with self.subTest(before=before, ruling=ruling), tempfile.TemporaryDirectory() as d:
                root = self._at_cap_then_run(d, before)
                rc, out = self._ruled_reject(root, ruling)
                self.assertEqual(0, rc, out)
                self.assertEqual([], critic.read_round_rulings(root), out)
                self.assertEqual(1, critic.rounds_spent(critic.delivery_rounds(root, UNIT)))
                self.assertIn(UNIT, run_state.read(root)["batch"])

    def test_a_round_without_a_ruling_still_starts_the_run_at_round_one(self) -> None:
        """A carried unit redelivered in a later run starts again at round 1 when no ruling
        extends its earlier delivery. MUTANT: every in-run round counted against the earlier
        delivery, ruled or not."""
        with tempfile.TemporaryDirectory() as d:
            root = self._at_cap_then_run(d)
            rc, out = self._ruled_reject(root, ruling=None)
            self.assertEqual(0, rc, out)
            self.assertEqual(1, critic.rounds_spent(critic.delivery_rounds(root, UNIT)))
            self.assertEqual([], critic.read_round_rulings(root))
            self.assertIn(UNIT, run_state.read(root)["batch"])

    def test_a_ruling_on_a_round_below_the_run_cap_is_not_spent(self) -> None:
        """Once the open run has reviewed the unit, a ruled round below the cap counts on from the
        run's own rows: no ruling record, no carry. MUTANT: the extension taken whatever the
        run's own delivery holds, which numbers the round from the earlier delivery (5)."""
        with tempfile.TemporaryDirectory() as d:
            root = self._at_cap_then_run(d, before=3, cap=3)
            self.assertEqual(0, self._ruled_reject(root, ruling=None)[0])
            rc, out = self._ruled_reject(root)
            self.assertEqual(0, rc, out)
            self.assertIn("was not needed and is not recorded", out)
            self.assertEqual([], critic.read_round_rulings(root), out)
            self.assertEqual(2, critic.rounds_spent(critic.delivery_rounds(root, UNIT)))
            self.assertIn(UNIT, run_state.read(root)["batch"])

    def test_a_ruled_round_past_the_run_cap_keeps_the_run_numbering(self) -> None:
        """A ruled round past the run's own cap, whose earlier delivery is past the cap too, takes
        the run's next round, not the earlier delivery's. MUTANT: the extension taken whatever
        the run's own delivery holds, which records round 5."""
        with tempfile.TemporaryDirectory() as d:
            root = self._at_cap_then_run(d)
            for _ in range(2):
                self.assertEqual(0, self._ruled_reject(root, ruling=None)[0])
            state = run_state.read(root)
            run_state.write(root, {**state, "batch": [*state["batch"], UNIT]})
            rc, out = self._ruled_reject(root)
            self.assertEqual(0, rc, out)
            self.assertEqual([(UNIT, "3")], [(r["unit"], r["round"])
                                             for r in critic.read_round_rulings(root)], out)

    def test_a_ruling_record_numbers_only_a_run_delivery_and_only_later(self) -> None:
        """`_numbered_rounds` takes a row's ruled round only for an open run's delivery, and only
        when it is later than the row's own count. MUTANTS: the `ruled` guard dropped, so a
        delivery outside a run takes the record's round; `max` dropped, so an earlier record
        pulls the row back."""
        def rows(*ruled_rounds: str) -> list[dict]:
            return [{"unit": UNIT, "verdict": "REJECT", "reviewer": "rev-a", "ruled_round": r}
                    for r in ruled_rounds]
        with tempfile.TemporaryDirectory() as d:
            root = _workspace(d)
            for given, ruled, want in ((rows("4"), False, [1]), (rows("4"), True, [4]),
                                       (rows("", "", "2"), True, [1, 2, 3]),
                                       (rows("4", ""), True, [4, 5])):
                with self.subTest(given=given, ruled=ruled):
                    got = critic._numbered_rounds(root, given, ruled=ruled)
                    self.assertEqual(want, [r["round"] for r in got])


class ReaddedUnitTests(stepped._StepFixture):  # noqa: SLF001
    """US1380: a unit carried at the review cap and put back by `batch add` keeps its rounds."""

    A = stepped.A

    def _ledger(self, verdict: str, reviewer: str, *extra: str) -> subprocess.CompletedProcess:
        return subprocess.run(
            [sys.executable, str(SCRIPTS / "critic.py"), "record", "--unit", self.A, "--verdict",
             verdict, "--reviewer", reviewer, "--author", "builder-b", "--issues",
             "[new] BLOCKING: still red", *extra, "--root", str(self.root)],
            capture_output=True, text=True, timeout=300, env=self.env, check=False)

    def test_a_readded_unit_keeps_its_rounds_and_needs_a_ruling(self) -> None:
        unit, key = self.A, sdlc_md.norm_id(self.A)
        self.repair_landed()
        self.verdict(unit, stepped.REJECT, by="ra")
        rc, out, err = self.step("ra")
        self.assertEqual(1, rc, out + err)
        self.assertNotIn(unit, run_state.read(self.root)["batch"], "not carried, so no subject")
        carrier = f"qa-seat-{unit}-ra (qa)"
        rc, out, err = self.run_sprint("batch", "add", unit, "--reason", "one more repair")
        self.assertEqual(0, rc, out + err)

        rc, out, err = self.run_sprint("lane", "brief", "--repair", "--units", unit)
        self.assertEqual(0, rc, out + err)
        self.assertIn("It took round 2, so the review of this repair is round 3.", out)
        self.assertRegex(out, rf"carried at the review cap as BG\d+ on the REJECT of {re.escape(carrier)}")

        self.builder("a3", unit, "A = 4\n")
        rc, out, err = self.step("a3")
        self.assertEqual(0, rc, out + err)
        self.assertIn("round 3", out)
        prompt = Path(self.last(out))
        self.assertEqual(f"{key}-review-r3.txt", prompt.name)
        self.assertIn(f"on the REJECT of {carrier}", prompt.read_text(encoding="utf-8"))

        before = self.rows(unit)
        for verdict, reviewer in (("APPROVE", "qa-seat-other"), ("REJECT", carrier)):
            with self.subTest(verdict=verdict, reviewer=reviewer):
                done = self._ledger(verdict, reviewer)
                self.assertNotEqual(0, done.returncode, done.stdout)
                self.assertIn("at the cap of 2", done.stderr)
                self.assertEqual(before, self.rows(unit))
        # positive control: the same REJECT under an accepted ruling is taken
        stepped.walk._write(self.root, "sdlc-studio/decisions.md",  # noqa: SLF001
                            DECISIONS.replace("US0001", unit))
        done = self._ledger("REJECT", carrier, "--ruling", "D0001")
        self.assertEqual(0, done.returncode, done.stdout + done.stderr)
        self.assertEqual(3, critic.rounds_spent(critic.delivery_rounds(self.root, unit)))


class CarryFailedCoverageTests(unittest.TestCase):
    """A REJECT at the cap whose carry failed leaves the unit in the open run's batch with the
    REJECT unanswered: `coverage_state` reads it `unreviewed`, below the cap it still covers."""

    def _read(self, cap: int, fail: bool = True) -> tuple[str, bool]:
        with tempfile.TemporaryDirectory() as d, \
                unittest.mock.patch.dict(os.environ, {run_state.TRANSCRIPTS_ENV: d + "/t"}):
            root = _workspace(d)
            (root / "sdlc-studio" / ".config.yaml").write_text(
                f"review:\n  max_rounds: {cap}\n  require_brief_provenance: false\n",
                encoding="utf-8")
            run_state.open_run(root, batch=[UNIT], goal="g")
            boom = unittest.mock.Mock(side_effect=RuntimeError("the filer is down"))
            with unittest.mock.patch.object(critic, "carry_at_cap", boom if fail
                                            else critic.carry_at_cap):
                rc, _ = _reject(root, PRE)
            self.assertEqual(1 if fail and cap == 1 else 0, rc)
            return critic.coverage_state(root, UNIT), critic.carry_owed_unmet(root, UNIT)

    def test_a_failed_carry_at_the_cap_is_not_covered(self) -> None:
        """AC1, AC3. MUTANT: `carry_owed_unmet` always False reads the failed carry approved."""
        self.assertEqual((critic.COVERAGE_UNREVIEWED, True), self._read(1))

    def test_below_the_cap_the_same_reject_covers_the_unit(self) -> None:
        """The control: no carry is owed below the cap."""
        self.assertEqual((critic.COVERAGE_APPROVED, False), self._read(2))


if __name__ == "__main__":
    unittest.main()
