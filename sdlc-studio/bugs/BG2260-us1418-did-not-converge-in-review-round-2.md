# BG2260: US1418 did not converge in review: round 2 REJECT findings

> **Status:** Fixed
> **Severity:** Low
> **Points:** 2
> **Affects:** .claude/skills/sdlc-studio/scripts/file_finding.py, .claude/skills/sdlc-studio/scripts/sprint.py, .claude/skills/sdlc-studio/scripts/tests/test_file_finding.py, changelog.d/BG2260.md, .claude/skills/sdlc-studio/help/bug.md, .claude/skills/sdlc-studio/scripts/tests/test_sprint.py
> **Origin:** gap (US1418)
> **Created:** 2026-12-28
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01MAWE1G - raised during the run, 2026-12-28T01:53:05Z

## Summary

US1418 was rejected at round 2, the review cap, by Sam Eriksson (qa), so it was carried as a known issue rather than reviewed again. Filed at Low rather than the carry's default Medium: the release bar (`review.blocking_priority`) bars Medium, and Low is the most severe level it allows. The findings still open: BLOCKING: [new] AC1 is not met where the interpreter is given by path: a High bug with `Verify: shell .venv/bin/python tools/known_issues.py bar`, or the same with `/usr/bin/python3` or `/usr/bin/env python3`, is planned with exit 0, though its exit is the bar's. `_RUNS_THE_REST` matches only a bare `python3` or `env` (file\_finding.py:430). The first round's code refused all three, so the repair lost them; [new] not blocking: other lines whose exit is the bar's are now planned too, and the first round refused them: `bar; exit $?`, `{ ...bar; }`, `uv run python3 ...bar`, `bash -lc '...bar'`, `$PYTHON ...bar`, `grep x y // true; ...bar`, `...bar // { echo no; exit 1; }` (file\_finding.py:433)

## Reach

- `.claude/skills/sdlc-studio/scripts/file_finding.py`
- .claude/skills/sdlc-studio/scripts/sprint.py
- `.claude/skills/sdlc-studio/scripts/tests/test_file_finding.py`
- changelog.d/US1418.md
- .claude/skills/sdlc-studio/help/bug.md

## Steps to Reproduce

1. Read the round 2 REJECT of US1418 in the verdict ledger.

## Proposed Fix

Fix each finding above, then deliver US1418 again in a later run.

## Acceptance Criteria

- [ ] **AC1 (invariant)** Every finding the round 2 REJECT of US1418 raised is closed on every path listed under Reach, not only where the reviewer saw it; each finding is its own criterion below
  - **Verify:** manual - the independent review of the redelivery re-checks every finding on every Reach path
- [ ] **AC2** The round 2 REJECT finding no longer holds: BLOCKING: [new] AC1 is not met where the interpreter is given by path: a High bug with `Verify: shell .venv/bin/python tools/known_issues.py bar`, or the same with `/usr/bin/python3` or `/usr/bin/env python3`, is planned with exit 0, though its exit is the bar's. `_RUNS_THE_REST` matches only a bare `python3` or `env` (file\_finding.py:430). The first round's code refused all three, so the repair lost them
  - **Verify:** manual - the independent review of the redelivery re-checks this finding
- [ ] **AC3** The round 2 REJECT finding no longer holds: [new] not blocking: other lines whose exit is the bar's are now planned too, and the first round refused them: `bar; exit $?`, `{ ...bar; }`, `uv run python3 ...bar`, `bash -lc '...bar'`, `$PYTHON ...bar`, `grep x y // true; ...bar`, `...bar // { echo no; exit 1; }` (file\_finding.py:433)
  - **Verify:** manual - the independent review of the redelivery re-checks this finding
- [ ] **AC4** US1418 AC1 still passes: A criterion cannot wait on its own unit
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_file_finding.py::SelfReferenceTests::test_a_bar_criterion_inside_a_counted_bug_is_refused
  - **Verified:** yes (2026-12-28)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-28 | sdlc-studio | Filed |
