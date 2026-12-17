# BG2058: The carve-out reader opens a non-1 ordered list under paragraph text that does not start with a letter or digit

> **Status:** Fixed
> **Severity:** Low
> **Points:** 2
> **Affects:** .claude/skills/sdlc-studio/scripts/gate.py, .claude/skills/sdlc-studio/scripts/tests/test_gate.py, changelog.d/BG2058.md
> **Origin:** pre-existing (2026-12)
> **Evidence:** RUN-01M9Y2N9, BG2000 round-2 QA verdict 6c62f0ebacf2
> **Created:** 2026-12-16
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01M9Y2N9 - raised during the run, 2026-12-16T13:15:05Z

## Summary

CommonMark lets only a list starting at 1 interrupt a paragraph, but gate.py's carve-out reader opens a non-1 ordered item straight under paragraph text whose first character is not a letter or digit (emphasis, a code span, a quoted word, a `-->` line). `*e*`, `2) a`, a blank, then a key indented five spaces is excused at 603578563^ and after BG2000 alike, while markdown-it reads the key as indented code. It is the root that BG2000's round-two regression (carried as BG2057) builds on. Found by BG2000's round-two QA differential.

## Reach

- .claude/skills/sdlc-studio/scripts/gate.py

## Steps to Reproduce

Run gate's carve-out over the four-line example and compare with markdown-it.

## Proposed Fix

Decide paragraph continuation for a non-1 item by whether a paragraph is open, not by the first character of the line above, and pin the emphasis, code-span, quote and comment-close openings.

## Acceptance Criteria

- [ ] **AC1 (invariant)** The carve-out reader excuses no key line that CommonMark reads as code.
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_gate.py::FencedLinesContainerTests::test_a_non_1_item_under_non_alphanumeric_paragraph_text_does_not_open_a_list
  - **Verified:** yes (2026-12-17)
- [ ] **AC2** The behaviour described is corrected: CommonMark lets only a list starting at 1 interrupt a paragraph, but gate.py's carve-out reader opens a non-1 ordered item straight under paragraph text whose...
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_gate.py::FencedLinesContainerTests::test_a_non_1_item_under_non_alphanumeric_paragraph_text_does_not_open_a_list
  - **Verified:** yes (2026-12-17)
- [ ] **AC3** Following the recorded steps no longer reproduces the defect: Run gate's carve-out over the four-line example and compare with markdown-it.
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_gate.py::FencedLinesContainerTests::test_a_non_1_item_under_non_alphanumeric_paragraph_text_does_not_open_a_list
  - **Verified:** yes (2026-12-17)
- [ ] **AC4** The proposed fix lands, pinned by a test: Decide paragraph continuation for a non-1 item by whether a paragraph is open, not by the first character of the line above, and pin the emphasis, code-span...
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_gate.py::FencedLinesContainerTests::test_a_non_1_item_under_non_alphanumeric_paragraph_text_does_not_open_a_list
  - **Verified:** yes (2026-12-17)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-16 | sdlc-studio | Filed |
