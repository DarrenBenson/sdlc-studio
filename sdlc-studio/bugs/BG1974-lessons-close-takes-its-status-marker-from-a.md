# BG1974: lessons close takes its Status marker from a line inside a raw HTML block, and skips a four-space-indented <!-- as a comment

> **Status:** Fixed
> **Severity:** Low
> **Points:** 2
> **Affects:** .claude/skills/sdlc-studio/scripts/lessons.py, .claude/skills/sdlc-studio/scripts/tests/test_lessons_close_ordered_item.py, changelog.d/BG1974.md, .claude/skills/sdlc-studio/scripts/tests/test_lessons.py
> **Created:** 2026-12-14
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01M9RZ6R - raised during the run, 2026-12-14T06:58:22Z

## Summary

`lessons._unfenced_lines` (.claude/skills/sdlc-studio/scripts/lessons.py ~1831), which `close_entry` uses to pick the Status bullet's marker, knows fences and HTML comments but no other raw HTML block, and it opens a comment on `line.lstrip(" ").startswith("<!--")` at any indent. On current main: (1) `* a\n\n<details>\n- b\n</details>` closes with `- **Status:** Closed`; markdownlint reads `- b` as HTML, so the star list gains a dash item (MD004). The same holds for `<pre>` and `<div>`. (2) `* a\n\n    <!--\n- b` treats the indented code line as a comment opener, skips the real `- b` item and appends `* **Status:**` tight under it, mixing markers (MD004). Also from BG1959's engineering review: `FencedBodyMarkerTests`' docstring says a fenced line never keeps the bullet tight, which is false for an unclosed fence (`* a\n\n```\n- b` closes tight inside the fence), and some AC tests' mutants are killed only by sibling tests, not by the AC's own test.

## Steps to Reproduce

1. `cd .claude/skills/sdlc-studio/scripts && python3 -c "import lessons; e={'body':'* a\n\n<details>\n- b\n</details>','fields':{}}; lessons.close_entry(e,None); print(e['body'])"`: the Status bullet is `- **Status:**` under a star list.
2. Repeat with body `* a\n\n    <!--\n- b`: the bullet is `* **Status:**` straight under `- b`.

## Proposed Fix

Skip raw HTML blocks (CommonMark types 1 to 7, at minimum `<pre>`, `<div>`, `<details>` up to the blank line or closing tag) in `_unfenced_lines`, and open a comment only on `<!--` indented at most three spaces. Correct the `FencedBodyMarkerTests` docstring (or make an unclosed fence close before the bullet), and give each AC's own test a case that kills its mutants.

## Acceptance Criteria

- [ ] **AC1** Given a star-list entry whose body holds `<details>`, `<pre>` or `<div>` with a dash line inside, when `lessons revalidate --close` closes it, then the Status bullet takes the star marker and the log passes markdownlint
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_lessons_close_ordered_item.py::RawHtmlBodyMarkerTests::test_a_line_in_a_raw_html_block_does_not_set_the_marker
  - **Verified:** yes (2026-12-16)
- [ ] **AC2** Given an entry with a four-space-indented `<!--` line followed by a real list item, when it is closed, then the indented line is not read as a comment and the bullet matches and follows that item as markdownlint requires
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_lessons_close_ordered_item.py::FencedBodyMarkerTests::test_an_indented_comment_opener_is_code_not_a_comment
  - **Verified:** yes (2026-12-16)
- [ ] **AC3** Given FencedBodyMarkerTests and the AC tests for `close_entry`, when read and mutated, then the docstring is true for an unclosed fence and each AC's own test kills its mutants
  - **Verify:** manual read the FencedBodyMarkerTests docstring against an unclosed fence, and run mutation.py over `close_entry` and `_unfenced_lines` with only each AC's own test selected: each AC's mutants are killed by that test

## Impact

Closing a lesson writes a log markdownlint then fails, in shapes an author can reasonably write. Low.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-14 | sdlc-studio | Filed |
