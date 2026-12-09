"""BG1870: a row cell naming a Python dunder reached the report's committed Markdown twin bare.

markdownlint reads a bare double-underscore pair as strong emphasis (MD050) and the style lane
refuses one, so the commit carrying a close was blocked, and the twin cannot be corrected by
hand because `sprint_report check` refuses an edited page. The twin now carries such a name in
a code span; one already in a code span, and the HTML page, are left as they were.
"""
from __future__ import annotations

import copy
import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import sprint_report  # noqa: E402

REPO = Path(__file__).resolve().parents[5]
FIXTURE = REPO / "sdlc-studio" / "reports" / "RPT0053.json"


def _with_outcome(outcome: str) -> dict:
    report = copy.deepcopy(json.loads(FIXTURE.read_text(encoding="utf-8")))
    for sec in report["sections"]:
        if sec["key"] == "delivered":
            sec["rows"][0]["unit_outcome"]["value"] = outcome
            return report
    raise AssertionError("the fixture report has no delivered rows")


class MarkdownTwinDunderTests(unittest.TestCase):
    def test_a_bare_dunder_in_a_row_cell_is_put_in_a_code_span(self) -> None:
        page = sprint_report.render_markdown(
            _with_outcome("added - the test class after the __main__ guard; delivered"))
        self.assertIn("after the `__main__` guard", page)
        self.assertNotIn(" __main__ ", page)

    def test_a_dunder_already_in_a_code_span_is_left_as_it_is(self) -> None:
        page = sprint_report.render_markdown(
            _with_outcome("added - the `__init__.py` import and the `__main__` guard"))
        self.assertIn("the `__init__.py` import and the `__main__` guard", page)
        self.assertNotIn("``", page.split("the `__init__.py`")[1].split("\n")[0])

    def test_a_dunder_inside_a_longer_code_span_is_left_as_it_is(self) -> None:
        page = sprint_report.render_markdown(
            _with_outcome("added - the `if __name__ == '__main__':` guard moved"))
        self.assertIn("the `if __name__ == '__main__':` guard moved", page)

    def test_a_dotted_dunder_is_wrapped_whole(self) -> None:
        page = sprint_report.render_markdown(_with_outcome("an __init__.py in a bug title"))
        self.assertIn("an `__init__.py` in a bug title", page)

    def test_the_html_page_is_unchanged(self) -> None:
        page = sprint_report.render_html(_with_outcome("after the __main__ guard"))
        self.assertIn("after the __main__ guard", page)


if __name__ == "__main__":
    unittest.main()
