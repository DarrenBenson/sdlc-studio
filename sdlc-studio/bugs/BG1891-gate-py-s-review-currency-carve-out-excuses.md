# BG1891: gate.py's review-currency carve-out excuses close-owned keys in code fences, list prose and inline fields, and its comment claims a writer that does not exist

> **Status:** Fixed
> **Created:** 2026-12-10
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Affects:** .claude/skills/sdlc-studio/scripts/gate.py, .claude/skills/sdlc-studio/scripts/tests/test_gate.py, changelog.d/
> **Severity:** Low
> **Points:** 2
> **Evidence:** BG1869 reviews (RUN-01M9G9F2), gap and pre-existing
> **Distinct-from:** BG1867, BG1868, BG1869

## Summary

`gate.py` `_CLOSE_OWNED_KEY` (~1332) excuses a changed line from review currency when it opens with `Status`, `Verified`, `Verification depth`, `Signed-off*` or `Critiqued*` as a key. A key-shaped line inside a code fence, a list item whose prose starts with one of those words and a colon, and a line carrying a middle-dot inline field after a key are still excused, so a content change can ride through as the close's bookkeeping. The comment says only the blockquote and list-item forms match, but bare and non-bold forms do too, and it says the close writes `Signed-off` and `Critiqued`, which no script writes. Unpinned mutants survive on the structural prefix, the Status branch (~1594), the Verify alternation and the Critiqued suffix; the `++`, `xx` and table-row refusals are unpinned, and one test borrows another class's `_repo` with `self=None`.

## Steps to Reproduce

1. Change a fenced code line reading `Status: Done` to `Status: Doner` in a reviewed story.
2. The review-currency check treats the change as close bookkeeping.

## Proposed Fix

Skip fenced lines before matching, require the key to be the whole metadata field (no trailing inline field), state the forms the regex really accepts, drop the claim about a close writer (or narrow the set to the fields a script writes), and pin each mutant; give the borrowed-fixture test its own fixture.

## Acceptance Criteria

- [ ] **AC1** Given a key-shaped line inside a code fence, or list prose opening with a close-owned word, when it changes, then the change counts against review currency
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_gate.py::CloseOwnedKeyTests::test_fenced_or_prose_key_shapes_are_not_excused
  - **Verified:** yes (2026-12-11)
- [ ] **AC2** Given a close-owned key line carrying a middle-dot inline field after it, when the field changes, then the change counts
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_gate.py::CloseOwnedKeyTests::test_an_inline_field_after_a_key_is_not_excused
  - **Verified:** yes (2026-12-11)
- [ ] **AC3** Each accepted shape (structural prefix, Status direction, Verify alternation, Critiqued suffix) and each refused one (++, xx, table row) is pinned so a mutant of it fails
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_gate.py::CloseOwnedKeyTests::test_each_accepted_and_refused_shape_is_pinned
  - **Verified:** yes (2026-12-11)

## Impact

A substantive edit can be excused as close bookkeeping, so a unit whose content changed after review reads as review-current.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-10 | sdlc-studio | Created via `new` (deterministic) |
