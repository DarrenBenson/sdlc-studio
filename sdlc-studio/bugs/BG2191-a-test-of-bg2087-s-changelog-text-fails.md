# BG2191: A test of BG2087's changelog text fails once a release cut moves the fragments

> **Status:** Fixed
> **Small-change:** 656b6532cf7cd486bac5849a5a8a3914733bd206
> **Severity:** Low
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/scripts/tests/test_gate.py, CHANGELOG.md
> **Origin:** regression (BG2087)
> **Evidence:** devserver1's push gate on 656b6532c, 2026-12-23
> **Created:** 2026-12-23
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** none open - raised outside a delivery batch, 2026-12-23T08:46:27Z

## Summary

`test_the_fragment_answers_the_product_seat_reject` opens `changelog.d/BG2087.md`. Cutting a release moves every fragment into `CHANGELOG.md` and removes the file, so the test ends in `FileNotFoundError` from the cut on. It is red since the v6.8.0 cut (3c9518202) and would have failed at whichever cut came next. devserver1's push gate refused 656b6532c for it alone: 12,714 passed, 1 failed. The entry's text is whole in `CHANGELOG.md`.

## Reach

- `.claude/skills/sdlc-studio/scripts/tests/test_gate.py`

## Steps to Reproduce

1. On a tree whose release cut has moved the fragments (656b6532c), run `pytest .claude/skills/sdlc-studio/scripts/tests/test_gate.py::TestSelectionTests::test_the_fragment_answers_the_product_seat_reject`: `FileNotFoundError`.

## Proposed Fix

Read the fragment where it is present and otherwise the one BG2087 entry in CHANGELOG.md, with every check kept as strict.

## Acceptance Criteria

- [ ] **AC1 (invariant)** The test judges BG2087's changelog text before and after a release cut
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_gate.py::TestSelectionTests::test_the_fragment_answers_the_product_seat_reject
  - **Verified:** yes (2026-12-23)
- [ ] **AC2** The proposed fix lands, pinned by a test: Read the fragment where it is present and otherwise the one BG2087 entry in CHANGELOG.md, with every check kept as strict.
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_gate.py::TestSelectionTests::test_the_changelog_text_is_read_before_and_after_a_cut
  - **Verified:** yes (2026-12-23)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-23 | sdlc-studio | Filed |
