"""The bug, review and sprint pages describe reach, invariant, origin and the stop rule.

Each test reads THIS repository's shipped skill pages, as the criteria name them. A filing
example is not only quoted: it is split as a shell would split it and handed to the filer's own
parser, so a page that teaches a flag the tool does not accept fails here.
"""
# test-selection: reaches .claude/skills/sdlc-studio/reference-bug.md
# test-selection: reaches .claude/skills/sdlc-studio/help/bug.md
# test-selection: reaches .claude/skills/sdlc-studio/help/sprint.md
# test-selection: reaches .claude/skills/sdlc-studio/reference-review.md
# test-selection: reaches .claude/skills/sdlc-studio/reference-doctrine.md
from __future__ import annotations

import contextlib
import io
import re
import shlex
import sys
import unittest
from unittest import mock
from pathlib import Path

# parents: [0] tests [1] scripts [2] the shipped skill.
SKILL = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(SKILL / "scripts"))
import file_finding  # noqa: E402

_FENCE = re.compile(r"```bash\n(.*?)```", re.S)


def _read(rel: str) -> str:
    return (SKILL / rel).read_text(encoding="utf-8")


def _flat(text: str) -> str:
    """The page's prose with line breaks and indentation folded to single spaces."""
    return " ".join(text.split())


def _filings(text: str) -> list[list[str]]:
    """Every `file_finding.py file` command in the page's bash fences, as the argv after the
    script, its comments dropped and its continuations joined."""
    out = []
    for block in _FENCE.findall(text):
        joined = re.sub(r"\\\n\s*", " ", block)
        for line in joined.splitlines():
            if "file_finding.py file" not in line:
                continue
            argv = shlex.split(line, comments=True)
            script = next(i for i, a in enumerate(argv) if a.endswith("file_finding.py"))
            out.append(argv[script + 1:])
    return out


class Cr0787DocsTests(unittest.TestCase):

    def _accepts(self, argv: list[str]) -> dict:
        """The filer's parser reads `argv` whole: an unknown flag or a missing value fails."""
        err = io.StringIO()
        try:
            with contextlib.redirect_stderr(err):
                return vars(file_finding.build_parser().parse_args(argv))
        except SystemExit:
            self.fail(f"file_finding.py refuses the page's example {argv}: {err.getvalue()}")

    def test_the_bug_pages_teach_reach_invariant_and_origin(self) -> None:
        """AC1. Both pages say what reach, invariant and origin mean, and each shows a filing
        with all three that the filer's parser accepts with every value set."""
        for rel in ("reference-bug.md", "help/bug.md"):
            with self.subTest(page=rel):
                text = _read(rel)
                prose = _flat(text)
                self.assertRegex(prose, r"every code path and entry point the defect reaches")
                self.assertRegex(prose, r"(?i)invariant\b.{0,80}\bImpact\b")
                self.assertRegex(prose, r"over every path in the reach")
                for origin in ("`regression`", "`gap`", "`pre-existing`"):
                    self.assertIn(origin, prose)
                self.assertIn("`--origin-source`", prose)
                self.assertRegex(prose, r"derived.{0,120}unrecorded")
                filings = [self._accepts(argv) for argv in _filings(text)]
                whole = [f for f in filings
                         if f.get("reach") and f.get("invariant")
                         and f.get("origin") in ("regression", "gap", "pre-existing")
                         and f.get("origin_source")]
                self.assertTrue(whole, f"{rel} shows no filing with reach, invariant and origin")

    def test_the_review_and_sprint_pages_state_the_reach_and_stop_rules(self) -> None:
        """AC2. The review page and the doctrine state the reach rule; the sprint help states
        the stop rule, the worklist's Medium floor with its `--include-low` opt-in, and the
        release bar."""
        for rel in ("reference-review.md", "reference-doctrine.md"):
            with self.subTest(page=rel):
                prose = _flat(_read(rel))
                self.assertRegex(prose, r"(?i)bug unit is judged against its Reach")
                self.assertRegex(prose, r"older defect on a path outside the Reach is filed as "
                                        r"`?\[?pre-existing\]?`?")
                self.assertRegex(prose, r"(?:does not block|neither joins nor blocks)")
        sprint = _flat(_read("help/sprint.md"))
        self.assertRegex(sprint, r"Low item waits in the backlog for the next planned sweep")
        self.assertRegex(sprint, r"`sprint plan --worklist RPT<n>` takes only the Medium and "
                                 r"higher items")
        self.assertRegex(sprint, r"`--include-low` plans them too")
        self.assertRegex(sprint, r"sprint\.py plan --worklist RPT\d+ --include-low")
        self.assertRegex(sprint, r"Only an open Medium or higher bug blocks a release")


class ReadPagesSelectionTests(unittest.TestCase):
    """A change to a page this module reads selects it at commit time (BG1987)."""

    def test_each_page_read_selects_this_module(self):
        scripts = Path(__file__).resolve().parents[1]
        root = scripts.parents[3]
        with mock.patch.object(sys, "path", [str(scripts)] + sys.path):
            import gate
        mine = Path(__file__).resolve().relative_to(root).as_posix()
        for page in (
            "reference-bug.md",
            "help/bug.md",
            "help/sprint.md",
            "reference-review.md",
            "reference-doctrine.md",
        ):
            with self.subTest(page=page):
                r = gate.select_tests(str(root), [".claude/skills/sdlc-studio/" + page])
                self.assertIn(mine, r["selectors"])


if __name__ == "__main__":
    unittest.main()
