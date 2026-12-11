# BG1679: transition.py moves a story from Draft to Ready without checking its Definition of Ready, so Draft to Ready to Done skips the gate BG0954 adds

> **Status:** Fixed
> **Severity:** Low
> **Points:** 2
> **Affects:** .claude/skills/sdlc-studio/scripts/transition.py, .claude/skills/sdlc-studio/scripts/tests/test_transition.py, changelog.d/BG1679.md, .claude/skills/sdlc-studio/scripts/tests/test_gitutil_fixture_template.py, .claude/skills/sdlc-studio/scripts/tests/test_planning_tier.py
> **Evidence:** Run twenty-one qa review of BG0954 (verdict 6ddbf7d546d3-fe5d33d6), marked pre-existing with no open bug covering it.
> **Created:** 2026-11-21
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** none open - raised outside a delivery batch, 2026-11-21T12:43:45Z

## Summary

BG0954 refuses Draft to Done when the Definition of Ready is unmet, but transition.py set --status Ready runs no readiness check of its own: a Draft story with no Affects and no Points moves to Ready, then to Done, and the Done gate reads it as having been Ready. Outside a sprint (where sprint plan refuses such a unit) nothing checks readiness on that path.

## Steps to Reproduce

In a fresh project, create a Draft story with criteria but no Affects or Points; run transition.py set --id US0001 --status Ready, then --status Done: both succeed.

## Proposed Fix

Run the same Definition of Ready check BG0954 uses on the move to Ready, refusing with the unmet items, and pin Draft to Ready to Done refused at the first step.

## Acceptance Criteria

- [ ] **AC1** Given a Draft story with criteria but no `Affects` and no `Points`, when `transition.py set --id <story> --status Ready` runs, then it exits non-zero, names each unmet Definition of Ready item, and leaves the Status line Draft, so Draft to Ready to Done is refused at the first step. Fails on: the move to Ready succeeding.
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_transition.py::DraftToReadyGateTests::test_draft_to_ready_refused_without_affects_or_points
  - **Verified:** yes (2026-12-11)
- [ ] **AC2** Given a Draft story that meets the Definition of Ready, or misses it but records `> **Decision-Override:** <reason>`, or misses only an item `definition-of-ready.md` downgrades, when it is set to Ready, then the move succeeds, and an override or downgrade is reported in the output as the Draft to Done gate reports it. Fails on: a ready, overridden or downgraded story refused.
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_transition.py::DraftToReadyGateTests::test_ready_overridden_or_downgraded_story_moves_to_ready
  - **Verified:** yes (2026-12-11)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-11-21 | sdlc-studio | Filed |
| 2026-12-10 | orchestrator | Groomed: criteria with Verify lines |
