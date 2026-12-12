# BG1939: A reopened status carries a note holding a release tag beside other words or a date

> **Status:** Fixed
> **Created:** 2026-12-11
> **Created-by:** sdlc-studio new
> **Raised-by:** Darren Benson; human; v1
> **Affects:** .claude/skills/sdlc-studio/scripts/transition.py, .claude/skills/sdlc-studio/scripts/tests/test_transition.py, .claude/skills/sdlc-studio/scripts/tests/test_gitutil_fixture_template.py, changelog.d/
> **Severity:** Medium
> **Points:** 1

## Summary

Found by the BG1733 review. `transition._carried_decoration` drops a note only when the whole parenthesised text is a release tag (`_RELEASE_TAG` anchors at the start). A note such as `(released in v2.83.0)` or `(2026-12-10)` is carried onto the reopened status, so a reopened bug reads `Open (released in v2.83.0)`. The release-tag pattern and the parenthesis guard have no tests.

## Steps to Reproduce

1. Set a Fixed bug whose status is `Fixed (released in v2.83.0)` back to Open. 2. The note follows the new status.

## Proposed Fix

Drop a note that contains a release tag or a date anywhere, and pin the tag regex and the parenthesis guard.

## Acceptance Criteria

- [ ] **AC1** A note containing a release tag or a date anywhere is not carried onto a reopened status
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_transition.py::CarriedDecorationTests::test_a_note_with_a_tag_or_date_inside_is_dropped
  - **Verified:** yes (2026-12-12)
- [ ] **AC2** The release-tag pattern and the parenthesis guard each have a test that fails when changed
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_transition.py::CarriedDecorationTests::test_the_tag_pattern_and_parenthesis_guard_are_pinned
  - **Verified:** yes (2026-12-12)

## Impact

A reopened artefact carries a note that is no longer true.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-11 | Darren Benson | Created via `new` (deterministic) |
| 2026-12-12 | orchestrator | Affects widened to test_gitutil_fixture_template.py, whose method-count pin on test_transition.py moves from 220 to 222 with the two Verify tests (found at build) |
