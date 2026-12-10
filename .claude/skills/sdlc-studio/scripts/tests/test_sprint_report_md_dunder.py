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

    def test_a_dunder_inside_an_autolinked_address_is_left_as_it_is(self) -> None:
        self.assertEqual(sprint_report._md_dunders("see <https://ex.com/__init__.py> now"),
                         "see <https://ex.com/__init__.py> now")
        rows = sprint_report._md_links(
            {"prices": [{"price_source": "https://ex.com/__init__.py (read 2026-12-09)"}]})
        self.assertEqual(rows["prices"][0]["price_source"],
                         "<https://ex.com/__init__.py> (read 2026-12-09)")

    def test_a_dunder_joined_to_a_word_is_not_a_name(self) -> None:
        self.assertEqual(sprint_report._md_dunders("ids BG__x__ and a__b__c stay"),
                         "ids BG__x__ and a__b__c stay")

    def test_a_double_backtick_span_is_left_as_it_is(self) -> None:
        self.assertEqual(sprint_report._md_dunders("the ``x = __main__`` line"),
                         "the ``x = __main__`` line")
        self.assertEqual(sprint_report._md_dunders("``a`` then __main__ then ``b``"),
                         "``a`` then `__main__` then ``b``")

    def test_every_row_cell_is_wrapped_not_only_the_outcome(self) -> None:
        rows = sprint_report._md_links({"known": [{"issue_detail": "the __main__ guard"}]})
        self.assertEqual(rows["known"][0]["issue_detail"], "the `__main__` guard")

    def test_the_html_page_is_unchanged(self) -> None:
        page = sprint_report.render_html(_with_outcome("after the __main__ guard"))
        self.assertIn("after the __main__ guard", page)


class AnyAutolinkSchemeTests(unittest.TestCase):
    """BG1872: the wrap skipped only an http(s) autolink, so a typed autolink of another URI
    scheme gained backticks inside its angle brackets and lost its target."""

    def test_a_dunder_inside_any_autolink_is_left_as_it_is(self) -> None:
        for link in ("<ftp://host/__init__.py>", "<mailto:__main__@x.example>",
                     "<sftp://h/__main__.py>", "<http://ex.com/__init__.py>"):
            with self.subTest(link):
                self.assertEqual(sprint_report._md_dunders(f"see {link} now"),
                                 f"see {link} now")

    def test_angle_brackets_that_are_not_an_autolink_still_wrap(self) -> None:
        self.assertEqual(sprint_report._md_dunders("a <b __main__ c> d"),
                         "a <b `__main__` c> d")

    def test_a_scheme_shaped_head_with_a_space_is_not_an_autolink(self) -> None:
        self.assertEqual(sprint_report._md_dunders("a <ab:c __main__> d"),
                         "a <ab:c `__main__`> d")


if __name__ == "__main__":
    unittest.main()
