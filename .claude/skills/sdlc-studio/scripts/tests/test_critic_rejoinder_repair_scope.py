"""US1357: a re-review brief judges the repair.

After a REJECT, `critic.py brief --unit <id> --seat <seat>` for the seat whose REJECT stands, as
`sprint.py lane land` runs it after a repair, writes that REJECT's re-review: its UNIT DIFF taken
from the commit the REJECT's brief was cut at, each of the REJECT's findings listed with the
probes it names, a sentence saying the delivery up to that commit was judged and is judged again
only where the repair touches it, at the light tier unless a finding of that REJECT is a
`[regression]` or its tier is absent, unknown or shallower than the band. `--rejoinder` gives the
same re-review. A first review is unchanged, and a repair with no bounded scope keeps the brief
HEAD writes.

Each brief is driven through `critic.py`'s entry point in a throwaway repository; the scope's
fallbacks are read through `critic.repair_scope` in-process, where a case needs a patched reader.
"""
# test-census-subject: .claude/skills/sdlc-studio/scripts/critic.py
from __future__ import annotations

import json
import re
import shlex
import subprocess
import sys
import tempfile
import unittest
import unittest.mock
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gitutil  # noqa: E402
import loader  # noqa: E402

SCRIPTS = Path(__file__).resolve().parent.parent
CRITIC = SCRIPTS / "critic.py"
critic = loader.load_script("critic")
UNIT = "US0101"
REVIEWER = "qa-seat"
CARD = ("<!-- role: {role} -->\n# {name} - {title} amigo\n\ncharter\n\n## Lens\n\nx\n\n"
        "## Pushes Back When\n\nx\n\n## Shadow\n\nx\n")
#: Large enough, with 13 points, that the unit bands full.
BODY = "def f():\n" + "    if True:\n        pass\n" * 40
REPAIR_LINE = "REPAIRED = 3"
VERDICT = ("VERDICT: REJECT\n"
           "ISSUES: {tag} the widget returns 2 at src/widget.py:2, see "
           "tests/test_widget.py::WidgetTests::test_three;\n"
           "        [pre-existing] the extra module is slow at src/extra.py:1;\n"
           "        [gap] the fragment wording is loose\n"
           "BLOCKING: {tag} the widget returns 2\n")
RE_REVIEW = "--- RE-REVIEW (rejoinder) ---"
FINGERPRINT = re.compile(r"^brief fingerprint: (\S+)$", re.M)


def _write(root: Path, rel: str, body: str) -> None:
    path = root / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(body, encoding="utf-8")


def _git(root: Path, *args: str) -> str:
    done = gitutil.git(list(args), cwd=root)
    return done.stdout.decode("utf-8", "replace").strip()


def _commit(root: Path, message: str) -> str:
    _git(root, "add", "-A")
    _git(root, "commit", "-qm", message)
    return _git(root, "rev-parse", "HEAD")


def _cli(root: Path, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, "-B", str(CRITIC), *args, "--root", str(root)],
                          capture_output=True, text=True, timeout=300, env=gitutil.git_env(),
                          cwd=str(root), check=False)


def _brief(root: Path, *extra: str, seat: str = "qa") -> subprocess.CompletedProcess:
    return _cli(root, "brief", "--unit", UNIT, "--seat", seat, *extra)


def _tier_line(stderr: str) -> str:
    found = re.findall(r"^review tier: .*$", stderr, re.M)
    assert len(found) == 1, stderr
    return found[0]


def _unit_diff(stdout: str) -> str:
    """The brief's UNIT DIFF section, up to the next `--- NAME ---` heading."""
    at = stdout.index("--- UNIT DIFF")
    rest = stdout[at:]
    end = re.search(r"\n--- [A-Z][A-Z]", rest[1:])
    return rest[:end.start() + 1] if end else rest


def _project(root: Path) -> str:
    """A repository holding US0101, which bands full, a run opened on it, and its delivery c1
    changing both Affects files; returns c1."""
    _write(root, ".gitignore", "sdlc-studio/.local/\n")
    # the plain brief's replay of the author's mutants is opt-in (US1365)
    _write(root, "sdlc-studio/.config.yaml", "review:\n  mutant_replay: on\n")
    for rel in ("src/widget.py", "src/extra.py"):
        _write(root, rel, BODY)
    _write(root, "sdlc-studio/personas/seats/qa.md",
           CARD.format(role="qa", name="Sam", title="QA"))
    _write(root, "sdlc-studio/personas/seats/engineering.md",
           CARD.format(role="engineering", name="Dani", title="Engineering"))
    _write(root, f"sdlc-studio/stories/{UNIT}-widget.md",
           f"# {UNIT}: widget\n\n> **Status:** Review\n> **Points:** 13\n> **Epic:** EP0001\n"
           "> **Affects:** src/widget.py, src/extra.py\n\n## Acceptance Criteria\n\n"
           "### AC1: works\n- **Verify:** shell true\n")
    _git(root, "init", "-q")
    _commit(root, "chore: base")
    critic.run_state.open_run(root, batch=[UNIT], goal="deliver the widget")
    for rel in ("src/widget.py", "src/extra.py"):
        _write(root, rel, BODY + "DELIVERED = 2\n")
    return _commit(root, f"feat({UNIT}): the widget is delivered")


def _rejected(root: Path, tag: str = "[new]", tier: tuple[str, ...] | None = None) -> str:
    """Brief the qa seat at HEAD and record its REJECT through the footer's own command, the
    verdict naming three findings; `tier` replaces the footer's `--tier <t>` (an empty tuple
    drops it). Returns the round-one brief's fingerprint."""
    r = _brief(root)
    assert r.returncode == 0, r.stderr
    tail = r.stdout[r.stdout.rindex(critic._RETURN_CONTRACT):]
    path = next(Path(ln.strip()) for ln in tail.splitlines() if ln.strip().endswith(".txt"))
    m = re.search(r"record the verdict with:\s+critic\.py (record .*)$", r.stderr, re.M)
    assert m, r.stderr
    argv = shlex.split(m.group(1))
    for flag in ("--reviewer", "--author", "--tier"):
        if flag in argv:
            at = argv.index(flag)
            del argv[at:at + 2]
    if "--tier-explicit" in argv:
        argv.remove("--tier-explicit")
    argv += list(("--tier", "full") if tier is None else tier)
    path.write_text(f"UNIT: {UNIT}\nBRIEF: {path.stem}\n" + VERDICT.format(tag=tag),
                    encoding="utf-8")
    rec = _cli(root, *argv, "--reviewer", REVIEWER, "--author", "builder")
    assert rec.returncode == 0, rec.stderr
    return FINGERPRINT.search(r.stderr).group(1)


def _repaired(root: Path, paperwork: bool = True) -> str:
    """The REJECT's paperwork, committed as this repository does, then the repair c2 changing
    src/widget.py alone; returns c2."""
    if paperwork:
        _commit(root, f"docs({UNIT}): record the REJECT")
    _write(root, "src/widget.py", BODY + "DELIVERED = 2\n" + REPAIR_LINE + "\n")
    return _commit(root, f"fix({UNIT}): the widget is repaired")


class RepairScopeTests(unittest.TestCase):

    def setUp(self) -> None:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.c1 = _project(self.root)
        self.assertEqual("full", critic.tier_for(self.root, UNIT), "premise: a full band")

    def test_a_re_review_brief_judges_the_repair_at_the_light_tier(self) -> None:
        """AC1. Mutants: the diff taken from the run's base; the tier as HEAD's
        `rejoinder_tier`; the findings block dropped, or holding only blocking findings, only the
        first finding or only findings with a probe; the scope sentence dropped; the plain-brief
        switch removed; an explicit tier overridden; `saved_brief_fingerprint` hashing a saved
        re-review whole; an explicit `--rejoinder FILE` swapped for the ledger's REJECT; the
        later-round wording fixed at round 1."""
        _rejected(self.root)
        _repaired(self.root)
        r = _brief(self.root)
        self.assertEqual(0, r.returncode, r.stderr)
        self.assertIn(RE_REVIEW, r.stdout, "the plain brief is not the re-review")
        diff = _unit_diff(r.stdout)
        self.assertIn(f"+{REPAIR_LINE}", diff)
        self.assertNotIn("diff --git a/src/extra.py", diff, "the delivery's whole diff is shown")
        self.assertIn(f"git diff {self.c1[:12]}", diff)
        self.assertIn(f"up to commit {self.c1[:12]} was judged in round 1", r.stdout)
        self.assertIn("judged again only where the repair touches it", r.stdout)
        self.assertIn("Lighter independent pass over the repair", r.stdout)
        found = r.stdout[r.stdout.index("--- PRIOR FINDINGS TO RE-CHECK ---"):]
        items = re.findall(r"^- (.*)\n(.*)$", found, re.M)
        self.assertEqual(3, len(items), found)
        (first, probes), (second, extra), (third, none) = items
        self.assertIn("[new] the widget returns 2", first)
        self.assertIn("src/widget.py:2", probes)
        self.assertIn("tests/test_widget.py::WidgetTests::test_three", probes)
        self.assertIn("[pre-existing] the extra module is slow", second)
        self.assertIn("src/extra.py:1", extra)
        self.assertIn("[gap] the fragment wording is loose", third)
        self.assertIn("no probe named", none)
        line = _tier_line(r.stderr)
        self.assertTrue(line.startswith("review tier: light (a re-review of the repair"), line)
        self.assertRegex(r.stderr, r"critic\.py record .*--tier light")
        self.assertNotIn("CLAIM INVENTORY", r.stdout)
        self.assertNotIn("brief its re-review with", r.stderr, "the plain brief names --rejoinder")
        fp = FINGERPRINT.search(r.stderr).group(1)
        saved = f"{critic.REVIEWER_LINE}{REVIEWER} - resume them\n\n{r.stdout}"
        self.assertEqual(fp, critic.saved_brief_fingerprint(saved),
                         "lane accept would hash the saved re-review to no noted fingerprint")
        again = _brief(self.root, "--rejoinder")
        self.assertEqual(0, again.returncode, again.stderr)
        self.assertEqual(line, _tier_line(again.stderr))
        self.assertEqual(fp, FINGERPRINT.search(again.stderr).group(1))
        self.assertIn(critic.AUTHOR_MUTANTS_HEADING, r.stdout, "the plain brief's replay is kept")
        self.assertNotIn(critic.AUTHOR_MUTANTS_HEADING, again.stdout)
        chosen = _brief(self.root, "--rejoinder", "--tier", "full")
        self.assertEqual("review tier: full (chosen)", _tier_line(chosen.stderr))
        # an explicit FILE is quoted over the scoped diff, not the ledger's REJECT
        own = self.root / "sdlc-studio/.local/own-rejoinder.txt"
        own.write_text(VERDICT.format(tag="[new]").replace("the widget returns 2",
                                                           "the gizmo hums"), encoding="utf-8")
        filed = _brief(self.root, "--rejoinder", str(own))
        self.assertEqual(0, filed.returncode, filed.stderr)
        self.assertIn("the gizmo hums", filed.stdout)
        # a later round names every round before it
        later = critic.checked_brief(self.root, UNIT, "qa", "light",
                                     since={"since": self.c1, "round": 3})[0]
        self.assertIn(f"up to commit {self.c1[:12]} was judged in rounds 1 to 3", later)

    def test_a_prior_regression_keeps_the_full_tier(self) -> None:
        """AC2, and a REJECT recorded shallower than the band or with no tier. Mutants: the
        regression test removed; the REJECT-depth test removed; an absent tier read as no
        shallower than the band; the scope applied only at light."""
        cases = (("[regression]", None, True),
                 ("[new]", ("--tier", "light", "--tier-explicit"), False),
                 ("[new]", (), False))
        for n, (tag, tier, regression) in enumerate(cases):
            root = self.root if n == 0 else Path(self.enterContext(tempfile.TemporaryDirectory()))
            if n:
                _project(root)
            _rejected(root, tag, tier)
            _repaired(root)
            r = _brief(root)
            self.assertEqual(0, r.returncode, r.stderr)
            line = _tier_line(r.stderr)
            self.assertTrue(line.startswith("review tier: full ("), f"{tag} {tier}: {line}")
            diff = _unit_diff(r.stdout)
            self.assertIn(f"+{REPAIR_LINE}", diff, f"{tag} {tier}")
            self.assertNotIn("diff --git a/src/extra.py", diff, f"{tag} {tier}: not scoped")
            if regression:
                self.assertIn("CLAIM INVENTORY", r.stdout)

    def test_a_first_review_brief_is_unchanged(self) -> None:
        """AC3. Mutants: the switch keyed on any noted brief rather than a standing REJECT;
        `repair_scope` reading another seat's REJECT, which here answers the brief noted at c1,
        so only the seat keeps it from scoping the qa brief; a first light brief given the
        repair's depth line."""
        first = _brief(self.root)
        self.assertEqual(0, first.returncode, first.stderr)
        noted = FINGERPRINT.search(first.stderr).group(1)
        _repaired(self.root, paperwork=False)
        for why in ("no verdict recorded", "only the engineering seat's REJECT stands"):
            r = _brief(self.root)
            self.assertEqual(0, r.returncode, f"{why}: {r.stderr}")
            self.assertNotIn(RE_REVIEW, r.stdout, why)
            self.assertIn("diff --git a/src/extra.py", _unit_diff(r.stdout), why)
            self.assertEqual("review tier: full (derived from the unit's risk band)",
                             _tier_line(r.stderr), why)
            note = critic._noted_row(self.root, UNIT, FINGERPRINT.search(r.stderr).group(1))
            self.assertFalse(note.get("rejoinder"), why)
            self.assertNotIn("since", note, why)
            want = (critic.brief(self.root, UNIT, "qa", "full") + "\n\n"
                    + critic.author_mutants_section(self.root, UNIT, "full"))
            self.assertEqual(critic.strip_verdict_file(want).rstrip(),
                             critic.strip_verdict_file(r.stdout).rstrip(), why)
            rec = _cli(self.root, "record", "--unit", UNIT, "--verdict", "reject", "--reviewer",
                       "engineering-seat", "--author", "builder", "--tier", "full",
                       "--brief", noted,
                       "--issues", "[new] the widget returns 2 (src/widget.py:2)")
            self.assertEqual(0, rec.returncode, rec.stderr)
        # a first brief at light is the mechanical pass, not a repair's
        light = critic.brief(self.root, UNIT, "qa", "light")
        self.assertIn("Lighter independent pass (mechanical/doc-tier unit)", light)

    def test_a_repair_with_no_bounded_scope_keeps_the_brief_head_writes(self) -> None:
        """No commit since the REJECT's brief, only the ledger-only paperwork commit, a carried
        unit and a noted commit HEAD does not descend from each give no scope, and the plain
        brief is HEAD's; a scoped note's re-brief warning claims no fingerprint. Mutants: rule 5
        removed (the no-commit case), rule 5's Affects filter removed (the paperwork-only case),
        rule 5's names-the-unit filter removed (another unit's commit to a shared file),
        rule 2 removed (the carried case), rule 4 removed (the side-branch case); `rebrief_notice`
        re-rendering a scoped note."""
        _rejected(self.root)
        self.assertIsNone(critic.repair_scope(self.root, UNIT, "qa"), "no commit since c1")
        paper = _commit(self.root, f"docs({UNIT}): record the REJECT")
        self.assertIsNone(critic.repair_scope(self.root, UNIT, "qa"), "only the paperwork")
        plain = _brief(self.root)
        self.assertNotIn(RE_REVIEW, plain.stdout)
        self.assertIn("brief its re-review with", plain.stderr)
        _write(self.root, "src/extra.py", BODY + "DELIVERED = 2\nOTHER = 1\n")
        _commit(self.root, "feat(US0102): another unit changes the shared module")
        self.assertIsNone(critic.repair_scope(self.root, UNIT, "qa"), "another unit's commit")
        _write(self.root, "src/widget.py", BODY + "DELIVERED = 2\n" + REPAIR_LINE + "\n")
        _commit(self.root, f"fix({UNIT}): the widget is repaired")
        scope = critic.repair_scope(self.root, UNIT, "qa")
        self.assertIsNotNone(scope, "control: the repair is bounded")
        # the latest note of the REJECT's fingerprint: the plain brief just cut at the paperwork
        # commit, whose content is round one's, so its diff from there is the same repair
        self.assertTrue(paper.startswith(scope["since"]), scope["since"])
        self.assertEqual(1, scope["round"])
        with unittest.mock.patch.object(critic, "carried_by", return_value="BG0001"):
            self.assertIsNone(critic.repair_scope(self.root, UNIT, "qa"), "a carried unit")
        side = _git(self.root, "commit-tree", "HEAD^{tree}", "-m", "off the history")
        notes = self.root / critic.BRIEF_NOTES_REL
        kept = notes.read_text(encoding="utf-8")
        notes.write_text(kept.replace(f'"{scope["since"]}"', f'"{side[:12]}"'),
                         encoding="utf-8")
        self.assertIsNone(critic.repair_scope(self.root, UNIT, "qa"), "a commit off HEAD")
        off = _brief(self.root)
        self.assertNotIn(RE_REVIEW, off.stdout)
        notes.write_text(kept, encoding="utf-8")
        r = _brief(self.root)
        self.assertIn(RE_REVIEW, r.stdout, "control: the note restored")
        fp = FINGERPRINT.search(r.stderr).group(1)
        self.assertEqual(scope["since"], critic._noted_row(self.root, UNIT, fp).get("since"))
        story = next((self.root / "sdlc-studio/stories").glob(f"{UNIT}-*.md"))
        story.write_text(story.read_text(encoding="utf-8")
                         + "\n### AC2: more\n- **Verify:** shell true\n", encoding="utf-8")
        warned = critic.rebrief_notice(self.root, UNIT, fp)
        self.assertIn("Re-brief the seat", warned or "")
        self.assertNotIn("its brief is now", warned or "")


if __name__ == "__main__":
    unittest.main()
