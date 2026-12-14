# BG1960: lessons: add --global refusal names no placeholder, fence info string is exempt, unclosed-fence scan is quadratic

> **Status:** Fixed
> **Severity:** Low
> **Points:** 2
> **Affects:** .claude/skills/sdlc-studio/scripts/lessons.py,.claude/skills/sdlc-studio/scripts/tests/test_lessons_placeholders.py,changelog.d/, .claude/skills/sdlc-studio/scripts/tests/test_lessons.py
> **Created:** 2026-12-13
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01M9N1TC - raised during the run, 2026-12-13T09:22:08Z

## Summary

Three lessons.py defects from BG1950 and BG1905. (1) The `lessons add --global` refusal does not name the unfilled placeholder in its message; AC1 of BG1950 was met only through the `unfilled_placeholders` list (BG1950 build). (2) A placeholder in a fence info string is exempt (the fence regex at lessons.py ~254 reads any run of characters other than a backtick or a newline as the info string). (3) The unclosed-fence scan is quadratic: 3000 openers took 0.32s (BG1905 build). Distinct from BG1884, which is about quoted template syntax being refused.

## Steps to Reproduce

1. Run `lessons.py add --global` with a body carrying an unfilled template placeholder: the refusal text names no placeholder.
2. Put a placeholder in a fence info string: it is exempt.
3. Feed 3000 unclosed fence openers: the scan takes 0.32s and grows quadratically.

## Proposed Fix

Name each placeholder in the refusal, stop exempting the info string, and scan unclosed fences in one pass.

## Acceptance Criteria

- [ ] **AC1** The add --global refusal names each unfilled placeholder in its message.
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_lessons_placeholders.py::RefusalNamesPlaceholderTests::test_refusal_message_names_the_placeholder
  - **Verified:** yes (2026-12-14)
- [ ] **AC2** A placeholder in a fence info string is refused.
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_lessons_placeholders.py::RefusalNamesPlaceholderTests::test_placeholder_in_fence_info_string_is_refused
  - **Verified:** yes (2026-12-14)
- [ ] **AC3** Three thousand unclosed fence openers scan in linear time.
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_lessons_placeholders.py::RefusalNamesPlaceholderTests::test_unclosed_fence_scan_is_linear
  - **Verified:** yes (2026-12-14)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-13 | sdlc-studio | Filed |
