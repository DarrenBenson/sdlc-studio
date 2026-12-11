# BG1889: The retitle's link-definition rewriter rewrites a tab-indented code line and misses definitions inside blockquotes and lists

> **Status:** Fixed
> **Created:** 2026-12-10
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Affects:** .claude/skills/sdlc-studio/scripts/lib/link_refs.py, .claude/skills/sdlc-studio/scripts/artifact.py, .claude/skills/sdlc-studio/scripts/tests/test_retitle_reference_links.py, changelog.d/
> **Severity:** Low
> **Points:** 2
> **Evidence:** BG1435 review (RUN-01M9G9F2), new, gap and pre-existing
> **Distinct-from:** BG1435

## Summary

`lib/link_refs.py` `_REF_DEF_RE` (~36) opens `^(\s{0,3}\[...` and `\s` accepts a tab, so a tab-indented `[x]: old.md` line, which CommonMark reads as an indented code block, is rewritten by a retitle. A definition inside a blockquote (`> [x]: a.md`) or a list item is not matched at all. The `(?=\s|$)` lookahead (which keeps `old.md.bak` from becoming `new.md.bak`) and the empty-label case are unpinned. The module docstring says the repository's link checker agrees on references, but `tools/check_links.py` checks inline links only and reads no root files. A CRLF file is written back with LF line endings, which now reaches root READMEs.

## Steps to Reproduce

1. Put a line of a tab then `[x]: CR0001-old.md` in a workspace file.
2. Retitle CR0001: the code line is rewritten.
3. Put `> [y]: CR0001-old.md` in another: it is left dangling.

## Proposed Fix

Accept only spaces (up to three) before a definition outside a container, and read definitions after a blockquote or list marker; keep the file's line endings; correct the docstring; pin the tab, container, lookahead, empty-label and CRLF cases.

## Acceptance Criteria

- [ ] **AC1** Given a tab-indented definition line, when a retitle repoints references, then the line is unchanged
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_retitle_reference_links.py::DefinitionShapeTests::test_a_tab_indented_definition_is_code_and_unchanged
  - **Verified:** yes (2026-12-11)
- [ ] **AC2** Given a definition inside a blockquote or a list item, then it is repointed
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_retitle_reference_links.py::DefinitionShapeTests::test_a_definition_in_a_blockquote_or_list_is_repointed
  - **Verified:** yes (2026-12-11)
- [ ] **AC3** Given a target followed by a further suffix such as old.md.bak, or an empty label, then nothing is rewritten
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_retitle_reference_links.py::DefinitionShapeTests::test_suffix_and_empty_label_are_not_definitions
  - **Verified:** yes (2026-12-11)
- [ ] **AC4** Given a CRLF file, when a reference in it is repointed, then its line endings stay CRLF
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_retitle_reference_links.py::DefinitionShapeTests::test_crlf_endings_are_kept
  - **Verified:** yes (2026-12-11)

## Impact

A retitle can alter a code example and leave a real reference dangling, and it rewrites every line ending of a CRLF file it touches.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-10 | sdlc-studio | Created via `new` (deterministic) |
