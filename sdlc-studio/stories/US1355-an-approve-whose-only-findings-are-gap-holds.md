# US1355: An APPROVE whose only findings are [gap] holds the unit until a commit naming it lands and its criteria pass, with no further review round

> **Status:** Done
> **Gap hold:** closed by 53d135f889b788f89e4cad17c72e0b265b9e54f9
> **Risk-class:** high
> **Delivers:** RFC0070
> **Created:** 2026-11-29
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Affects:** .claude/skills/sdlc-studio/scripts/lib/lanes.py, .claude/skills/sdlc-studio/scripts/lib/drive.py, .claude/skills/sdlc-studio/scripts/sprint.py, .claude/skills/sdlc-studio/scripts/tests/test_lane_accept.py, .claude/skills/sdlc-studio/scripts/tests/test_lane_accept_gaps_owed.py, .claude/skills/sdlc-studio/help/sprint.md, changelog.d/, changelog.d/US1355.md
> **Epic:** EP0387
> **Points:** 8
> **Depends on:** US1354
> **Persona:** Abena Osei

## User Story

**As** Abena Osei, head of engineering in an audited organisation who reads the committed record and signs the runs
**I want** an APPROVE whose only findings are `[gap]`s to hold the unit until a commit naming it lands and its criteria pass, with no further review
**So that** the gaps a reviewer finds are fixed inside the unit, as D0561 asks, without paying another review round to check them

## Acceptance Criteria

### AC1: an APPROVE with only [gap] findings holds the unit

- **Given** a fixture run holding a landed story US0101 whose criteria pass, and an APPROVE verdict
  carrying two `[gap]` findings and nothing blocking
- **When** `sprint.py lane accept --unit US0101 --verdict <file> --reviewer r1` runs
- **Then** the APPROVE is recorded; the story is not moved to Done; the output lists both gaps and
  names the one command that moves the unit once they are fixed; and it exits non-zero, as a held
  accept does
- **Fails on:** HEAD, where the APPROVE moves the story to Done with both gaps unfixed
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_accept_gaps_owed.py::GapsOwedTests::test_an_approve_with_only_gaps_holds_the_unit
- **Verified:** yes (2026-12-01)
- **Caller:** `sprint.py lane accept`; `sprint close`, which reads a held unit as not Done

### AC2: the gaps close on a commit naming the unit, with no review round

- **Given** the held unit of AC1
- **When** the command AC1 names runs before any later commit, then after a commit whose `Refs:`
  trailer names US0101 lands, then once more on a fixture whose criterion fails after that commit
- **Then** the first run refuses, naming the gaps still owed and that no commit names the unit since
  the verdict; the second moves the story to Done once `verify_ac.py run` passes, writes no review
  brief and records the closing commit on the unit; the third refuses, naming the failing criterion
- **Fails on:** HEAD, where no command moves a unit on a later commit without a new verdict
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_accept_gaps_owed.py::GapsOwedTests::test_the_gaps_close_on_a_naming_commit_without_a_review_round
- **Verified:** yes (2026-12-01)
- **Caller:** the command `sprint.py lane accept` names

### AC3: an APPROVE with no gap moves the unit as before

- **Given** the same fixture and an APPROVE with no findings, and another with only `[pre-existing]`
  findings
- **When** `sprint.py lane accept` runs on each
- **Then** each moves the story to Done as at HEAD
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_accept_gaps_owed.py::GapsOwedTests::test_an_approve_without_gaps_moves_as_before
- **Verified:** yes (2026-12-01)
- **Caller:** `sprint.py lane accept`

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-11-29 | sdlc-studio | Created via `new` (deterministic) |
| 2026-11-29 | sdlc-studio | Groomed: user story and acceptance criteria authored from RFC0070 |
