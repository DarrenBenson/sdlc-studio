# BG1918: `link_refs` container handling leaves tab-after-marker forms unpinned and does not repoint a definition after a marker, spaces and a tab

> **Status:** Fixed
> **Created:** 2026-12-11
> **Created-by:** sdlc-studio new
> **Raised-by:** Darren Benson; human; v1
> **Affects:** .claude/skills/sdlc-studio/scripts/lib/link_refs.py, .claude/skills/sdlc-studio/scripts/tests/test_retitle_refs.py, changelog.d/
> **Severity:** Low
> **Points:** 1

## Summary

Found by the BG1889 review. In `lib/link_refs.py`, the `_CONTAINER` pattern's tab-after-marker branch has no test (a dash, a tab and two spaces is an indented code block; a dash, a tab and one space is a definition). Separately a definition written `- \t[x]: old.md` (marker, one or two spaces, then a tab) is a CommonMark reference definition, but `_REF_DEF_RE` does not match it, so a retitle leaves it pointing at the old file. The builder also noted that `1.<tab>  [x]` may count as a definition under CommonMark and is left alone.

## Steps to Reproduce

1. Write a note with `- \t[x]: old.md`. 2. Retitle the target. 3. The definition still names `old.md`.

## Proposed Fix

Decide the CommonMark reading of each tab form, make `_CONTAINER` match it, and pin the dash-tab-two-spaces and dash-tab-one-space cases and the marker-spaces-tab case.

## Acceptance Criteria

- [ ] **AC1** A definition after a marker, one or two spaces and a tab is repointed by a retitle, and a dash-tab-two-spaces line is left alone as code
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_retitle_refs.py::TabContainerDefinitionTests::test_marker_spaces_tab_definition_is_repointed
  - **Verified:** yes (2026-12-12)
- [ ] **AC2** A dash-tab-one-space definition is repointed, with a test that fails when the tab is dropped from the `(?=[ \t])` lookahead that ends a list marker in `_CONTAINER`
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_retitle_refs.py::TabContainerDefinitionTests::test_dash_tab_forms_are_pinned
  - **Verified:** yes (2026-12-12)

## Impact

A retitle can leave a live reference definition pointing at a file that no longer has that name.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-11 | Darren Benson | Created via `new` (deterministic) |
