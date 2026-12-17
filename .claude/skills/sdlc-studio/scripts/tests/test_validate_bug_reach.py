"""US1440: validate reports an open bug whose reach or invariant criterion is missing or a
placeholder (CR0787).

Run from the repo root:
    python3 -m pytest .claude/skills/sdlc-studio/scripts/tests/test_validate_bug_reach.py
"""
from __future__ import annotations

import contextlib
import io
import atexit
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
import unittest.mock
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # tests/ dir, for the sibling helper
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))  # scripts/, for lib + siblings
import loader  # noqa: E402 - the canonical way to import a script under test
import gitutil  # noqa: E402 - git confined to the fixture

validate = loader.load_script("validate")
gate = loader.load_script("gate")

REPO_ROOT = Path(__file__).resolve().parents[5]
RULE_RULES = {"bug-reach", "bug-invariant"}
AFTER = "2026-12-20"
BEFORE = "2026-12-01"

REACH = "## Reach\n\n- scripts/a.py:load\n- scripts/b.py:main (the `b` CLI)\n"
INVARIANT = ("- [ ] **AC1 (invariant)** Given any input on a path in the reach, when it is "
             "loaded, then no row is dropped\n"
             "  - **Verify:** pytest tests/test_a.py::T::test_rows\n")
SECOND = "- [ ] **AC2** Given the reported file, when it loads, then row 3 is kept\n"


def bug(bid: str, *, status: str = "Open", created: str = AFTER, reach: str | None = REACH,
        criteria: str = INVARIANT + SECOND) -> tuple[str, str]:
    """A bug file (name, text) that is otherwise clean, with the reach and criteria given."""
    text = (f"# {bid}: Rows are dropped on load\n\n"
            f"> **Status:** {status}\n> **Severity:** Medium\n> **Created:** {created}\n"
            "> **Origin:** regression (US0001)\n\n"
            "## Summary\n\nRows are dropped on load, see scripts/a.py:12.\n\n"
            + (reach + "\n" if reach is not None else "")
            + "## Acceptance Criteria\n\n" + criteria)
    return f"{bid}-rows-dropped.md", text


def project(files: list[tuple[str, str]]) -> Path:
    root = Path(tempfile.mkdtemp(prefix="us1440-"))
    atexit.register(shutil.rmtree, root, True)
    bugs = root / "sdlc-studio" / "bugs"
    bugs.mkdir(parents=True)
    for name, text in files:
        (bugs / name).write_text(text, encoding="utf-8")
    return root


def check(root: Path) -> dict:
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        validate.main(["check", "--root", str(root), "--type", "bug", "--format", "json"])
    return json.loads(out.getvalue())


def rule_hits(report: dict) -> dict[str, list[dict]]:
    hits: dict[str, list[dict]] = {}
    for v in report["violations"]:
        if v["rule"] in RULE_RULES:
            hits.setdefault(Path(v["file"]).name.split("-")[0], []).append(v)
    return hits


class BugReachValidateTests(unittest.TestCase):

    def test_each_incomplete_open_bug_is_reported_and_the_complete_one_is_not(self):
        files = [
            bug("BG0001", reach=None),
            bug("BG0002", status="In Progress", reach="## Reach\n\n<!-- one per line -->\n"),
            bug("BG0003", reach="## Reach\n\n- {{code path or entry point}}\n"),
            bug("BG0004", criteria=SECOND),
            # Open, since an In Progress slot also draws the generic placeholder error.
            bug("BG0005",
                criteria="- [ ] **AC1 (invariant)** {{the rule the Impact states}}\n" + SECOND),
            bug("BG0006"),
        ]
        self.assertTrue(validate._under_reach_rule(files[5][1]))  # the complete one is judged
        root = project(files)
        hits = rule_hits(check(root))
        self.assertEqual(sorted(hits), ["BG0001", "BG0002", "BG0003", "BG0004", "BG0005"])
        expected = {"BG0001": ("bug-reach", "no `## Reach` section"),
                    "BG0002": ("bug-reach", "is empty"),
                    "BG0003": ("bug-reach", "placeholder"),
                    "BG0004": ("bug-invariant", "not labelled `(invariant)`"),
                    "BG0005": ("bug-invariant", "placeholder")}
        for bid, (rule, phrase) in expected.items():
            self.assertEqual(len(hits[bid]), 1, hits[bid])
            v = hits[bid][0]
            self.assertEqual((v["rule"], v["severity"]), (rule, "error"), v)
            self.assertIn(phrase, v["message"])
        # The complete bug draws no error of any rule, so the gate count below is the rule's.
        clean = [v for v in check(root)["violations"]
                 if v["file"].endswith(files[5][0]) and v["severity"] == "error"]
        self.assertEqual(clean, [])
        # The same check runs through gate.py's validate lane.
        self.assertIn("5 validation error(s)", gate._validate(str(root))["detail"])
        self.assertIn("0 validation error(s)", gate._validate(str(project([files[5]])))["detail"])

    def test_an_invariant_heading_and_an_empty_bullet_are_judged(self):
        heading = ("### AC1 (invariant)\n\n- **Given** any input on a reached path\n"
                   "- **When** it loads\n- **Then** no row is dropped\n")
        # A Verify line under the label is not the statement, so this one states nothing.
        empty = "- [ ] **AC1 (invariant)**\n  - **Verify:** pytest tests/test_a.py\n" + SECOND
        partial = "- [ ] **AC1 (invariant)** Given {{a path}}, then no row is dropped\n" + SECOND
        # The label is the bold run, so the word in the criterion's prose does not count.
        unlabelled = "- [ ] **AC1** Given the (invariant) rule holds, then no row is dropped\n"
        hits = rule_hits(check(project([bug("BG0007", criteria=heading),
                                        bug("BG0008", criteria=empty),
                                        bug("BG0009", criteria=partial),
                                        bug("BG0015", criteria=unlabelled)])))
        self.assertEqual(sorted(hits), ["BG0008", "BG0009", "BG0015"])
        self.assertTrue(all(v["rule"] == "bug-invariant" for vs in hits.values() for v in vs))

    def test_legacy_and_terminal_bugs_are_not_flagged(self):
        # A bug with neither a Reach heading nor an invariant label is the earlier writer's
        # shape, outside the rule whatever its Created date.
        root = project([bug("BG0010", created=BEFORE, reach=None, criteria=SECOND),
                        bug("BG0011", status="Fixed", reach=None, criteria=SECOND),
                        bug("BG0012", status="Closed", reach=None, criteria=SECOND),
                        bug("BG0013", created=AFTER, reach=None, criteria=SECOND)])
        self.assertEqual(rule_hits(check(root)), {})
        # Positive control: the same legacy bug with an empty Reach heading is in the new
        # writer's shape, so it is judged, even dated before the rule shipped.
        root = project([bug("BG0014", created=BEFORE, reach="## Reach\n\n- \n",
                            criteria=SECOND)])
        self.assertEqual(sorted(v["rule"] for v in rule_hits(check(root))["BG0014"]),
                         ["bug-invariant", "bug-reach"])

    def test_this_repo_validates_clean_under_the_rule(self):
        self.assertTrue((REPO_ROOT / "sdlc-studio" / "bugs").is_dir(), REPO_ROOT)
        self.assertEqual(rule_hits(check(REPO_ROOT)), {})


class BugReachShapeTests(unittest.TestCase):
    """The shapes the round-1 review probed: each pins one reading of the section or the label."""

    def gaps(self, **kw) -> list[tuple[str, str]]:
        return validate.bug_reach_gaps(bug("BG0020", **kw)[1])

    def test_a_reach_of_empty_bullets_is_empty(self):
        for reach in ("## Reach\n\n- \n- \n", "## Reach\n\n-\n*\n", "## Reach\n\n1. \n2.\n",
                      "## Reach\n\n### Paths\n\n- \n"):
            with self.subTest(reach=reach):
                self.assertEqual(self.gaps(reach=reach), [("bug-reach", unittest.mock.ANY)])
                self.assertIn("is empty", self.gaps(reach=reach)[0][1])

    def test_a_sub_heading_inside_reach_keeps_its_paths(self):
        reach = "## Reach\n\n### Paths\n\n- scripts/a.py:load\n\n### Entry points\n\n- `a` CLI\n"
        self.assertEqual(self.gaps(reach=reach), [])
        # A level-2 heading still ends the section, so the paths after it do not count.
        ended = "## Reach\n\n## Notes\n\n- scripts/a.py:load\n"
        self.assertEqual([g[0] for g in self.gaps(reach=ended)], ["bug-reach"])

    def test_a_heading_invariant_with_only_a_verify_line_is_empty(self):
        heading = "### AC1 (invariant)\n\n- **Verify:** pytest tests/test_a.py\n" + SECOND
        found = self.gaps(criteria=heading)
        self.assertEqual([g[0] for g in found], ["bug-invariant"])
        self.assertIn("empty or still holds", found[0][1])
        # A heading the strict reader misses, with only a dash after its tag, states nothing:
        # its `### AC1` id is not statement text.
        dash = "### AC1 (invariant) -\n\n- **Verify:** pytest tests/test_a.py\n" + SECOND
        self.assertIn("empty or still holds", self.gaps(criteria=dash)[0][1])

    def test_the_label_is_case_insensitive(self):
        upper = INVARIANT.replace("(invariant)", "(Invariant)") + SECOND
        self.assertEqual(self.gaps(criteria=upper), [])

    def test_a_missing_criteria_section_is_named(self):
        text = bug("BG0020")[1].split("## Acceptance Criteria")[0]
        found = validate.bug_reach_gaps(text)
        self.assertEqual([g[0] for g in found], ["bug-invariant"])
        self.assertIn("no `## Acceptance Criteria` section", found[0][1])

    def test_a_labelled_placeholder_heading_is_called_a_placeholder(self):
        found = self.gaps(criteria="### AC1 (invariant) {{the rule}}\n\n" + SECOND)
        self.assertEqual([g[0] for g in found], ["bug-invariant"])
        self.assertIn("placeholder", found[0][1])
        self.assertNotIn("not labelled", found[0][1])
        # Positive control: the same loose heading with real text passes.
        self.assertEqual(self.gaps(criteria="### AC1 (invariant) rows are kept\n\n" + SECOND), [])


#: Fences a heading can hide in: backtick and tilde, one with an info string, and a longer
#: opener whose inner shorter run is content rather than a closer.
FENCES = [("```\n", "```\n"), ("~~~markdown\n", "~~~\n"), ("````md\n```text\n", "```\n````\n")]


def test_a_reach_heading_inside_a_code_fence_is_not_a_section():
    """BG2008: a heading inside a code fence never opens or closes a bug section."""
    for opener, closer in FENCES:
        quoted = f"{opener}## Reach\n\n- scripts/a.py:load\n{closer}\n"
        # The recorded steps: a fenced `## Reach` and a bullet, no real Reach, run validate.
        name, text = bug("BG0030", reach=quoted)
        assert validate._reach_body(text) is None, opener
        gaps = validate.bug_reach_gaps(text)
        assert [g[0] for g in gaps] == ["bug-reach"], (opener, gaps)
        assert "no `## Reach` section" in gaps[0][1]
        hits = rule_hits(check(project([(name, text)])))
        assert [v["rule"] for v in hits["BG0030"]] == ["bug-reach"], (opener, hits)
        # Positive control: the same bullet under a real heading is a reach.
        assert validate.bug_reach_gaps(bug("BG0031")[1]) == []

        # A fenced level-2 heading inside a real Reach does not end it, so the paths after
        # the fence still count; the fenced text is part of the body.
        inside = f"## Reach\n\n{opener}## Notes\n{closer}\n- scripts/a.py:load\n"
        text = bug("BG0032", reach=inside)[1]
        assert validate.bug_reach_gaps(text) == [], opener
        assert "scripts/a.py:load" in validate._reach_body(text)
        assert "## Notes" in validate._reach_body(text)
        # Positive control: the same heading unfenced ends the section before the path.
        bare = bug("BG0032", reach="## Reach\n\n## Notes\n\n- scripts/a.py:load\n")[1]
        assert [g[0] for g in validate.bug_reach_gaps(bare)] == ["bug-reach"]

        # A fenced `## Reach` alone does not put a legacy bug under the rule.
        legacy = bug("BG0033", reach=quoted, criteria=SECOND)[1]
        assert not validate.written_under_reach_rule(legacy), opener
        assert validate.written_under_reach_rule(bug("BG0033", criteria=SECOND)[1])
        # Nor does an invariant quoted under a fenced criteria heading.
        quoted_ac = f"{opener}## Acceptance Criteria\n\n{INVARIANT}{closer}\n"
        assert not validate.written_under_reach_rule(
            bug("BG0033", reach=quoted_ac, criteria=SECOND)[1]), opener

        # The criteria section the same way: a fenced heading neither opens nor ends it.
        text = bug("BG0034")[1].replace("## Acceptance Criteria\n", f"{opener}## Acceptance "
                                        f"Criteria\n{closer}")
        found = validate.bug_reach_gaps(text)
        assert [g[0] for g in found] == ["bug-invariant"], (opener, found)
        assert "no `## Acceptance Criteria` section" in found[0][1]
        text = bug("BG0035", criteria=f"{opener}## Example\n{closer}\n" + INVARIANT + SECOND)[1]
        assert validate.bug_reach_gaps(text) == [], opener
        # Positive control: the same heading unfenced ends the section before the invariant.
        text = bug("BG0035", criteria="## Example\n\n" + INVARIANT + SECOND)[1]
        assert [g[0] for g in validate.bug_reach_gaps(text)] == ["bug-invariant"]


ALL_RULES = RULE_RULES | {"bug-origin"}


def _git(root: Path, *args: str) -> None:
    subprocess.run(["git", *args], cwd=str(root), env=gitutil.git_env(), check=True,
                   capture_output=True)


def _judged(root: Path) -> dict[str, list[str]]:
    """Each bug's reach, invariant and origin rules, from `validate.py check` run with git
    confined to the fixture, so a hook's GIT_DIR cannot point the history read elsewhere."""
    with unittest.mock.patch.dict("os.environ", gitutil.git_env(), clear=True):
        report = check(root)
    out: dict[str, list[str]] = {}
    for v in report["violations"]:
        if v["rule"] in ALL_RULES:
            out.setdefault(Path(v["file"]).name.split("-")[0], []).append(v["rule"])
    return {k: sorted(v) for k, v in out.items()}


def _strip(text: str) -> str:
    """The bug with its Reach section, its invariant label and its Origin line removed."""
    out = text.replace(REACH + "\n", "").replace("**AC1 (invariant)**", "**AC1**")
    return out.replace("> **Origin:** regression (US0001)\n", "")


def test_a_stripped_current_writer_bug_is_still_judged():
    """BG2032 AC1, AC2. A bug committed in the current writer's shape, then edited to drop its
    Reach heading, invariant label and Origin line, is still judged by all three rules, since
    the shape is read from the commit that added it. An earlier writer's bug committed beside
    it is not, and `conformance.adopt_after` still exempts the stripped one.
    MUTANT: read only the working text; MUTANT: read the latest commit, not the adding one."""
    name, text = bug("BG0001")
    legacy_name, legacy = bug("BG0002", reach=None, criteria=SECOND)
    legacy = legacy.replace("> **Origin:** regression (US0001)\n", "")
    root = project([(name, text), (legacy_name, legacy)])
    _git(root, "init", "-q")
    _git(root, "add", "-A")
    _git(root, "commit", "-q", "-m", "file")
    stripped = _strip(text)
    assert stripped != text and not validate.written_under_reach_rule(stripped)
    path = root / "sdlc-studio" / "bugs" / name
    path.write_text(stripped, encoding="utf-8")
    # Committing the stripped body does not move the record: the adding commit decides.
    _git(root, "commit", "-q", "-am", "strip")
    expected = {"BG0001": ["bug-invariant", "bug-origin", "bug-reach"]}
    assert _judged(root) == expected
    with unittest.mock.patch.dict("os.environ", gitutil.git_env(), clear=True):
        assert "3 validation error(s)" in gate._validate(str(root))["detail"]
    # Positive control for the cutoff: adopt_after at the stripped bug's id exempts it.
    (root / "sdlc-studio" / ".config.yaml").write_text(
        "conformance:\n  adopt_after: 1\n", encoding="utf-8")
    assert _judged(root) == {}


def test_a_retitled_and_stripped_bug_is_still_judged():
    """BG2032 AC1. A retitle and a strip committed together, the body rewritten so far that git
    pairs no rename, is judged by the text filed under its id, before and after the commit. A
    near-copy an earlier writer filed under another id borrows nothing from it.
    MUTANT: read only this file name's history; MUTANT: read the newest add, not the oldest;
    MUTANT: follow renames by similarity."""
    name, text = bug("BG0001")
    root = project([(name, text)])
    bugs = root / "sdlc-studio" / "bugs"
    _git(root, "init", "-q")
    _git(root, "add", "-A")
    _git(root, "commit", "-q", "-m", "file")
    legacy_name, legacy = bug("BG0002", reach=None, criteria=SECOND)
    (bugs / legacy_name).write_text(
        _strip(text).replace("BG0001", "BG0002").replace(
            "> **Origin:** regression (US0001)\n", ""), encoding="utf-8")
    _git(root, "add", "-A")
    _git(root, "commit", "-q", "-m", "near copy")
    rewritten = ("# BG0001: Another title\n\n> **Status:** Open\n> **Severity:** Medium\n\n"
                 "## Summary\n\nWholly new words, see scripts/z.py:1.\n\n"
                 "## Acceptance Criteria\n\n- [ ] **AC1** it works\n")
    _git(root, "mv", f"sdlc-studio/bugs/{name}", "sdlc-studio/bugs/BG0001-another-title.md")
    (bugs / "BG0001-another-title.md").write_text(rewritten, encoding="utf-8")
    expected = {"BG0001": ["bug-invariant", "bug-origin", "bug-reach"]}
    assert _judged(root) == expected  # the rename not yet committed
    _git(root, "commit", "-q", "-am", "retitle and strip")
    assert _judged(root) == expected


UPGRADE_REF = REPO_ROOT / ".claude" / "skills" / "sdlc-studio" / "reference-upgrade.md"


class StrippedBugInvariantTests(unittest.TestCase):
    """BG2044 AC1: each finding of BG2032's round 2 REJECT, closed on every Reach path."""

    def test_the_strip_case_is_judged(self) -> None:
        """AC4: the strip case, run by the class's own Verify line."""
        test_a_stripped_current_writer_bug_is_still_judged()

    def test_the_retitle_case_is_judged(self) -> None:
        """AC4: the retitle case, which no Verify line named before this class."""
        test_a_retitled_and_stripped_bug_is_still_judged()

    def test_the_upgrade_page_says_a_stripped_bug_stays_judged(self) -> None:
        """AC2: the bug reach rule paragraph states the rule the repair made true.
        MUTANT: drop the first-committed clause from the paragraph."""
        text = " ".join(UPGRADE_REF.read_text(encoding="utf-8").split())
        self.assertIn("now or in the text first committed under its id, so stripping both "
                      "later does not lift it out", text)

    def test_one_history_read_serves_every_bug(self) -> None:
        """AC3: three stripped bugs cost one `git log`, and a new commit is read afresh.
        MUTANT: key the index by folder alone, or read the log per call."""
        files = [bug(f"BG000{n}") for n in (1, 2, 3)]
        root = project(files)
        _git(root, "init", "-q")
        _git(root, "add", "-A")
        _git(root, "commit", "-q", "-m", "file")
        bugs = root / "sdlc-studio" / "bugs"
        real = validate._git_out
        calls: list[tuple[str, ...]] = []

        def spy(folder, *args):
            calls.append(args)
            return real(folder, *args)

        with unittest.mock.patch.dict("os.environ", gitutil.git_env(), clear=True), \
                unittest.mock.patch.object(validate, "_git_out", spy):
            texts = [validate.first_committed_text(bugs / n) for n, _ in files]
            assert texts == [t for _, t in files]
            assert sum(a[0] == "log" for a in calls) == 1
            # A bug added by a later commit is found: the cache follows HEAD.
            late_name, late = bug("BG0004")
            (bugs / late_name).write_text(late, encoding="utf-8")
            _git(root, "add", "-A")
            _git(root, "commit", "-q", "-m", "later")
            assert validate.first_committed_text(bugs / late_name) == late
            assert sum(a[0] == "log" for a in calls) == 2


if __name__ == "__main__":
    unittest.main()
