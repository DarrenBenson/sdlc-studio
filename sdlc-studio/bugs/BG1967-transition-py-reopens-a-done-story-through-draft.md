# BG1967: transition.py reopens a Done story through Draft, Planned, In Progress or Review without --force

> **Status:** Fixed
> **Severity:** Medium
> **Points:** 2
> **Affects:** .claude/skills/sdlc-studio/scripts/transition.py, .claude/skills/sdlc-studio/scripts/tests/test_transition_reopen.py, changelog.d/, .claude/skills/sdlc-studio/scripts/tests/test_transition.py,.claude/skills/sdlc-studio/scripts/tests/test_sprint.py
> **Created:** 2026-12-14
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01M9RZ6R - raised during the run, 2026-12-14T01:53:22Z

## Summary

D0718 rules that `--force` is the only ask that reopens a Done story. BG1956 refuses Done to Ready without it, but Done to Draft, Planned, In Progress and Review are all accepted unasked (probed exit 0 at b3ce90094 and after BG1956), so Done then Draft then Ready reopens a groomed Done story with no explicit ask. Found by both of BG1956's review seats.

## Steps to Reproduce

1. Take a story at Done. 2. Run transition.py to Draft (or Planned, In Progress, Review) without --force: it is accepted. 3. Move it on to Ready: the story is reopened with no explicit ask.

## Proposed Fix

Refuse every move out of Done without --force (a re-set of Done stays accepted), and record Forced-override when --force reopens it.

## Acceptance Criteria

- [ ] **AC1** Every move from Done to a non-terminal status is refused without --force, and --force reopens it
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_transition_reopen.py::ReopenFromDoneTests::test_every_move_out_of_done_needs_force
  - **Verified:** yes (2026-12-14)

## Impact

A shipped story can be reopened by an ordinary transition, which D0718 rules out.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-14 | sdlc-studio | Filed |
| 2026-12-14 | orchestrator | Affects widened to test_sprint.py, whose run-reopen test asserted that a reopen lifts every refusal; under D0718 it asserts that the seal refusal is lifted |
