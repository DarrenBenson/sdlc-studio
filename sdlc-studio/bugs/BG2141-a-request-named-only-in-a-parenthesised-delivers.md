# BG2141: A request named only in a parenthesised Delivers note is admitted in silence when no file carries it

> **Status:** Fixed
> **Created:** 2026-12-22
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Affects:** .claude/skills/sdlc-studio/scripts/critic.py, .claude/skills/sdlc-studio/scripts/sprint.py, .claude/skills/sdlc-studio/reference-story.md, .claude/skills/sdlc-studio/scripts/tests/test_plan_external_provenance.py, changelog.d/BG2141.md
> **Origin:** gap (BG2129)
> **Severity:** Low
> **Points:** 1

## Summary

Since BG2129 an id inside a parenthesised note on `Delivers` is no missing request, so `Delivers: the login change (CR0099)` with no CR0099 on disk enters a run unnamed. `sprint.py` (near line 14701) still says such a request is never passed in silence, and a reference page says the same.

## Reach

- .claude/skills/sdlc-studio/scripts/critic.py
- .claude/skills/sdlc-studio/scripts/sprint.py

## Steps to Reproduce

1. Give a story `Delivers: the login change (CR0099)`, with no such file.
2. `sprint.py plan --write` exits 0 and opens the run without naming it.

## Proposed Fix

Ignore an unresolved id in a note only when the field also names a request outside one, and make both texts match.

## Acceptance Criteria

- [ ] **AC1 (invariant)** A unit whose only named request cannot be read is never admitted without saying so: `Delivers: the login change (CR0099)` with no CR0099 on disk is named by `sprint plan`
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_plan_external_provenance.py::PlanExternalProvenanceTests::test_a_request_named_only_in_a_note_and_missing_is_named
  - **Verified:** yes (2026-12-22)
- [ ] **AC2** An unresolved id in a note beside a request named outside one is still no missing request
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_plan_external_provenance.py::PlanExternalProvenanceTests::test_an_id_in_a_note_is_no_missing_request_but_an_external_one_still_counts
  - **Verified:** yes (2026-12-22)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-22 | sdlc-studio | Created via `new` (deterministic) |
| 2026-12-22 | Claude (v6.8 run 5) | Groomed for run 5: each criterion names its test |
