# BG1991: `review_prep` counts a persona unused when its display name wraps across a line or holds doubled spaces

> **Status:** Fixed
> **Severity:** Low
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/scripts/review_prep.py, .claude/skills/sdlc-studio/scripts/tests/test_review_prep_persona_usage.py, changelog.d/BG1991.md, .claude/skills/sdlc-studio/scripts/tests/test_review_prep.py
> **Evidence:** RV0031 PERSONA-2
> **Created:** 2026-12-14
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** none open - raised outside a delivery batch, 2026-12-14T22:25:01Z

## Summary

`_persona_needle` in `.claude/skills/sdlc-studio/scripts/review_prep.py` (about line 198) matches the display name with `re.escape(display)`, so `Ana Lee` does not match `Ana\nLee` or `Ana  Lee`. Hard-wrapped prose is house style, so `persona_usage` can call a cited persona unused. Recorded as `[new]` in BG0966's APPROVE (critic-verdicts.md:2838); BG1883 filed only the role-word item.

## Steps to Reproduce

1. `python3 -c "import re; print(re.search(re.escape('Ana Lee'), 'by Ana\nLee'))"` prints None.
2. Run `review_prep.py prep` on a project whose PRD names a persona only across a line break: it is reported unused.

## Proposed Fix

Build the display-name alternative from its words joined by `\s+`.

## Acceptance Criteria

- [ ] **AC1** Given a PRD that names a persona with its display name wrapped across a line break or with doubled spaces, when `persona_usage` reads it, then the persona counts as referenced
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_review_prep_persona_usage.py::PersonaUsageTests::test_a_wrapped_display_name_counts
  - **Verified:** yes (2026-12-16)

## Impact

A review brief tells the author a persona is unused when the PRD cites it.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-14 | sdlc-studio | Filed |
