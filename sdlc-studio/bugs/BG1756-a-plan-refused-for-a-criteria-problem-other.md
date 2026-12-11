# BG1756: A plan refused for a criteria problem other than a missing Verify line names only the Affects and Points template

> **Status:** Fixed
> **Severity:** Low
> **Points:** 2
> **Affects:** .claude/skills/sdlc-studio/scripts/sprint.py, .claude/skills/sdlc-studio/scripts/tests/test_sprint.py, changelog.d/BG1756.md
> **Evidence:** an independent reviewer's verdict in run twenty-six (RUN-01M87B5M), recorded as non-blocking and pre-existing at the unit's base (BG0960, engineering seat, verdict c5ecc0cce808-6a36f47a)
> **Distinct-from:** BG0960
> **Created:** 2026-11-25
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01M87B5M - raised during the run, 2026-11-25T08:33:01Z

## Summary

BG0960 made a plan refusal for a missing Verify line name the Verify line as the fix. A unit refused for another criteria problem (for example a criterion without a Fails-on clause) still gets only the Affects and Points templates, so the refusal names no fix for what it lacks.

## Steps to Reproduce

1. A batch unit with Affects and Points whose criterion lacks a Fails-on clause.
2. `sprint plan`.
3. The refusal prints only the Affects and Points templates.

## Proposed Fix

Have `_breakdown_fix` name the repair for each `ac_why` reason the breakdown can report, not only `no-verifier`.

## Acceptance Criteria

- [ ] **AC1** A batch unit with Affects and Points whose criteria are tool-derived (`ac_why` `derived-only`), still the placeholder, or absent: `sprint plan`'s refusal names the criteria repair (authored criteria, each with a `Verify:` line) and does not print the Affects and Points template, which that unit already satisfies. Fails on: the refusal printing only the Affects and Points templates
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint.py::BreakdownGateTests::test_the_refusal_names_the_criteria_fix_for_derived_placeholder_and_missing_criteria
  - **Verified:** yes (2026-12-11)
- [ ] **AC2** A unit refused for an `unparseable-verifier` criterion gets the `Verify:` line repair beside the runner's message, not only the field template. Fails on: no Verify repair printed for a refused verifier
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint.py::BreakdownGateTests::test_the_refusal_names_the_verify_fix_for_an_unparseable_verifier
  - **Verified:** yes (2026-12-11)
- [ ] **AC3** Every reason `sprint.ac_miss_vocabulary()` lists has a repair `_breakdown_fix` prints for it. Fails on: a reason added to the vocabulary with no named repair
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint.py::BreakdownGateTests::test_every_criteria_reason_has_a_named_repair
  - **Verified:** yes (2026-12-11)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-11-25 | sdlc-studio | Filed |
| 2026-12-10 | orchestrator | Groomed: criteria with Verify lines |
