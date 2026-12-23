# BG2179: The outside-text page states its limits and leaves out malformed HTML

> **Status:** Fixed
> **Severity:** Low
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/reference-story.md, .claude/skills/sdlc-studio/scripts/tests/test_external_text_fence.py, changelog.d/BG2179.md
> **Origin:** gap (BG2176)
> **Evidence:** qa seat's last review of BG2176 (f200c77659d8), filed after RPT0073 was signed
> **Created:** 2026-12-23
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** none open - raised outside a delivery batch, 2026-12-23T02:33:26Z

## Summary

`reference-story.md` says a copy of outside text is compared as it reads once rendered and names what is not seen through. It does not name malformed or raw HTML. A copy with such a thing inside a sentence, as in `<?p ?~~>` or `<![C[_DATA[q]]>`, renders as the plain sentence and prints as the project's own text: 2 of 13,117 random mark-ups in the last review of BG2176, 5 of 130,968 in the builder's run.

## Reach

- .claude/skills/sdlc-studio/reference-story.md
- .claude/skills/sdlc-studio/scripts/critic.py

## Steps to Reproduce

1. Give an external unit a sentence of eight words.
2. Copy it into an own unit's criterion with `<?p ?~~>` between two letters in the middle of the sentence.
3. Run `critic.py brief` for the own unit: the sentence prints outside any fence.
4. Read the page's list of limits: nothing names this one.

## Proposed Fix

Name malformed HTML among the limits on the page, and see through the shapes found where that is cheap.

## Acceptance Criteria

- [ ] **AC1 (invariant)** The page names every shape of copy the comparison is known to miss
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_external_text_fence.py::SourceRuleTests::test_changing_the_projects_words_changes_nothing_outside_a_fence
  - **Verified:** yes (2026-12-23)
- [ ] **AC2** The behaviour described is corrected: `reference-story.md` says a copy of outside text is compared as it reads once rendered and names what is not seen through.
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_external_text_fence.py::SourceRuleTests::test_changing_the_projects_words_changes_nothing_outside_a_fence
  - **Verified:** yes (2026-12-23)
- [ ] **AC3** The proposed fix lands, pinned by a test: Name malformed HTML among the limits on the page, and see through the shapes found where that is cheap.
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_external_text_fence.py::SourceRuleTests::test_changing_the_projects_words_changes_nothing_outside_a_fence
  - **Verified:** yes (2026-12-23)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-23 | sdlc-studio | Filed |
| 2026-12-23 | Claude (v6.8 cut run) | Groomed: each criterion given its test |
| 2026-12-23 | Claude (v6.8 run 5) | BG2142 removed the comparison these criteria are about, so the page has no missed shape to name. Each names the test that holds that no wording is missed: whatever the project's text says, nothing of it is outside a fence |
