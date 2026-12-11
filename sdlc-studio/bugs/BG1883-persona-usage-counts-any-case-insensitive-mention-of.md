# BG1883: `persona_usage` counts any case-insensitive mention of a role word as a reference, so a single-word persona is never reported unused

> **Status:** Fixed
> **Created:** 2026-12-10
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Affects:** .claude/skills/sdlc-studio/scripts/review_prep.py, .claude/skills/sdlc-studio/scripts/tests/test_review_prep_persona_usage.py, changelog.d/
> **Severity:** Low
> **Points:** 1
> **Evidence:** BG0966 review (RUN-01M9G9F2), new, non-blocking
> **Distinct-from:** BG0966

## Summary

`review_prep.py` `_persona_needle` (~198) builds one `re.IGNORECASE` pattern from the persona's display name and file stem. A persona named with a common word or role (`Operator`, `Maintainer`, a stem such as `reviewer`) matches every lower-case use of that word in the PRD, stories, CRs and bugs, so `persona_usage` gives it a high reference count and never lists it in `unused`.

## Steps to Reproduce

1. Define `personas/operator.md` with H1 `Operator` and reference it nowhere.
2. Leave the word `operator` in any story's prose.
3. `persona_usage` reports it referenced, not unused.

## Proposed Fix

Match the display name case-sensitively as written (and the stem only in a link or path form such as `personas/<stem>.md`), so prose that uses the role word is not a reference; pin both directions with tests.

## Acceptance Criteria

- [ ] **AC1** Given a persona whose name is a common word referenced nowhere by name, when `persona_usage` runs over prose that uses the word in lower case, then the persona is listed unused
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_review_prep_persona_usage.py::RoleWordPersonaTests::test_a_role_word_in_prose_is_not_a_reference
  - **Verified:** yes (2026-12-11)
- [ ] **AC2** Given the same persona named as written or linked by its stem path, then it is counted as referenced
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_review_prep_persona_usage.py::RoleWordPersonaTests::test_the_name_as_written_or_a_stem_link_is_a_reference
  - **Verified:** yes (2026-12-11)

## Impact

The unused-persona finding is silent for exactly the generic personas most likely to be decorative.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-10 | sdlc-studio | Created via `new` (deterministic) |
