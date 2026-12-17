# BG1971: The carve-out's code reader still over-reads indented heading and break lines, its lazy-continuation guard is unpinned, and the BG1927 fragment over-claims

> **Status:** Open
> **Severity:** Low
> **Points:** 2
> **Affects:** .claude/skills/sdlc-studio/scripts/gate.py, .claude/skills/sdlc-studio/scripts/tests/test_gate.py, changelog.d/BG1927.md, changelog.d/BG1971.md
> **Created:** 2026-12-14
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01M9RZ6R - raised during the run, 2026-12-14T06:58:10Z

## Summary

Residual defects in `gate._fenced_lines` (.claude/skills/sdlc-studio/scripts/gate.py ~1414) from BG1959's round-two reviews. Over-read (fails closed): a line indented four or more columns that reads as `# h` or `---` after a paragraph is a paragraph continuation in CommonMark, not a heading or break, but the reader tests `_ATX_HEADING` and `_BREAK_LINE` on the de-indented content and lets code open on the next line (`_fenced_lines("text\n    # h\n    key: x\n")` returns `{3}` on current main). Unpinned: the `in_paragraph` guard in the lazy-continuation test (~line 1503); a mutant dropping it excuses code after a quoted heading, break or code line and survives. Wording: `changelog.d/BG1927.md` says list and blockquote nesting are taken into account, which over-claims for `- # h` with a six-space key and for a tab quote with a tab key.

## Steps to Reproduce

1. `cd .claude/skills/sdlc-studio/scripts && python3 -c "import gate; print(sorted(gate._fenced_lines('text\n    # h\n    key: x\n')))"` prints `[3]`; CommonMark reads all three lines as one paragraph.
2. Remove `and in_paragraph` from the lazy-continuation condition in `_fenced_lines`; run .claude/skills/sdlc-studio/scripts/tests/test_gate.py: it passes.
3. Read changelog.d/BG1927.md.

## Proposed Fix

Test `_ATX_HEADING` and `_BREAK_LINE` only on a line indented less than four columns past its base, so an indented look-alike neither ends a paragraph nor lets code open. Add a table case that kills the `in_paragraph` mutant (code after a quoted heading, break and code line). Narrow the BG1927 fragment to the shapes the reader handles.

## Acceptance Criteria

- [ ] **AC1** Given a paragraph followed by a line indented four columns reading `# h` or `---` and then an indented key line, when `_fenced_lines` reads it, then no line is code
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_gate.py::FencedLinesContainerTests::test_an_indented_heading_or_break_look_alike_lets_no_code_open
- [ ] **AC2** Given a quoted heading, break or code line followed by a shallower lazy-looking line, when `_fenced_lines` reads it, then the result matches CommonMark, and removing `in_paragraph` from the lazy-continuation test fails a test
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_gate.py::FencedLinesContainerTests::test_the_lazy_guard_reads_only_a_paragraph_line
- [ ] **AC3** Given the BG1927 changelog fragment, when read against the code, then it states only the nesting the reader handles
  - **Verify:** manual read changelog.d/BG1927.md against `_fenced_lines`: it claims no nesting shape the reader mishandles

## Impact

Over-reads refuse a legitimate key line; the unpinned guard can regress silently; the fragment tells users more than the code does. Low.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-14 | sdlc-studio | Filed |
