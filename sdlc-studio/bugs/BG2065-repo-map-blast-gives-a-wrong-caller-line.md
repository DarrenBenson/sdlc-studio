# BG2065: `repo_map` blast gives a wrong caller line for unparseable Python and for a file holding a form feed

> **Status:** Fixed
> **Severity:** Low
> **Points:** 2
> **Affects:** .claude/skills/sdlc-studio/scripts/repo_map.py, .claude/skills/sdlc-studio/scripts/tests/test_repo_map_blast.py, .claude/skills/sdlc-studio/scripts/tests/test_repo_map.py, changelog.d/BG2065.md
> **Origin:** gap (US1457)
> **Evidence:** QA findings of sprint run RUN-01M9ZQN0 (non-blocking), each read against the code before filing
> **Created:** 2026-12-16
> **Created-by:** sdlc-studio file
> **Raised-by:** Claude Opus 5.5; agent; run 2 of D0732
> **Raised-in-batch:** RUN-01M9ZQN0 - raised during the run, 2026-12-16T22:06:08Z

## Summary

`_import_line` reads a Python caller through ast over '\n'.join(`_read_lines(...)`), and `_read_lines` uses str.splitlines(), which also splits on form feed, vertical tab and other separators ast does not count as newlines. After a form feed the ast line number runs high, so the blast note's caller line points past the import. A file ast cannot parse falls to the regex scan, which takes the first word hit (a comment or docstring) or line 1.

## Reach

- `.claude/skills/sdlc-studio/scripts/repo_map.py`::`_read_lines`
- `.claude/skills/sdlc-studio/scripts/repo_map.py`::`_python_import_line`
- `.claude/skills/sdlc-studio/scripts/repo_map.py`::`blast_entries`
- `.claude/skills/sdlc-studio/scripts/repo_map.py` blast
- .claude/skills/sdlc-studio/scripts/lib/lanes.py lane brief blast note

## Steps to Reproduce

1. Write a .py file with a form feed (\x0c) before `import target`, and map it as an importer of target.
2. Run `repo_map.py blast --unit <id>`: the Callers line number is one too high per form feed.
3. Write a .py importer with a syntax error and a comment naming the module above the import: the line is the comment's, or 1.

## Proposed Fix

Read the lines with split('\n') (or pass the text itself to ast.parse) so ast and the note count the same lines; for an unparseable file, scan with tokenize or the import-word regex over code lines only, and say so when it cannot tell.

## Acceptance Criteria

- [ ] **AC1 (invariant)** A blast-radius caller entry names the 1-based line of the import, counted in newlines only, for every Python file the map holds, parseable or not.
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_repo_map_blast.py::BlastLineTests
  - **Verified:** yes (2026-12-17)
- [ ] **AC2** Given a Python caller with a form feed above its import, when blast prints, then the Callers line is the import's own line
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_repo_map_blast.py::BlastLineTests::test_a_form_feed_does_not_shift_the_caller_line
  - **Verified:** yes (2026-12-17)
- [ ] **AC3** Given a Python caller that does not parse, with a comment naming the module above the import, when blast prints, then the line is the import's, not the comment's
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_repo_map_blast.py::BlastLineTests::test_an_unparseable_caller_names_its_import_line
  - **Verified:** yes (2026-12-17)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-16 | Claude Opus 5.5 | Filed |
