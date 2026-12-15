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
import sys
import tempfile
import unittest
import unittest.mock
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # tests/ dir, for the sibling helper
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))  # scripts/, for lib + siblings
import loader  # noqa: E402 - the canonical way to import a script under test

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


if __name__ == "__main__":
    unittest.main()
