# US1373: A lane resumes an agent only while its prompt cache is likely warm, and past that starts a fresh agent from a short handover, counting resumes and fresh starts in the report

> **Status:** Done
> **Depends on:** US1372, US1367
> **Risk-class:** elevated
> **Delivers:** CR0761
> **Created:** 2026-12-01
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Affects:** .claude/skills/sdlc-studio/scripts/lib/lanes.py, .claude/skills/sdlc-studio/scripts/lib/drive.py, .claude/skills/sdlc-studio/scripts/critic.py, .claude/skills/sdlc-studio/scripts/sprint.py, .claude/skills/sdlc-studio/scripts/sprint_report.py, .claude/skills/sdlc-studio/templates/config-defaults.yaml, .claude/skills/sdlc-studio/scripts/tests/test_lane_accept.py, .claude/skills/sdlc-studio/scripts/tests/test_sprint_drive_step.py, .claude/skills/sdlc-studio/scripts/tests/test_critic_rejoinder_tier.py, .claude/skills/sdlc-studio/scripts/tests/test_critic_rejoinder_from_ledger.py, .claude/skills/sdlc-studio/scripts/tests/test_sprint_report.py, .claude/skills/sdlc-studio/reference-sprint.md, .claude/skills/sdlc-studio/reference-config.md, .claude/skills/sdlc-studio/help/sprint.md, tools/tests/test_lean_release_cut_v651.py, changelog.d/, .claude/skills/sdlc-studio/scripts/tests/test_resume_cache_warm.py, changelog.d/US1373.md, .claude/skills/sdlc-studio/reference-evidence-schema.md
> **Epic:** EP0389
> **Points:** 5
> **Persona:** Maya Okafor

## User Story

**As** Maya Okafor, a solo founder-engineer who pays for every token her sprints spend
**I want** a lane to resume an agent only while its prompt cache is likely warm, and otherwise start a fresh agent from a short handover
**So that** I stop paying to rewrite a whole cold context each time a builder or reviewer is resumed hours later

## Acceptance Criteria

### AC1: past the cache lifetime the lane briefs a fresh agent with a short handover

- **Given** a unit whose last builder or reviewer agent finished longer ago than the configured cache lifetime for its role
- **When** `sprint.py lane brief --units <id> --repair` runs, or `sprint.py drive step` reaches the unit's re-review
- **Then** the output tells the orchestrator to start a fresh agent, and the brief it prints carries the handover: the unit's brief plus the last verdict or refusal, quoted
- **Fails on:** HEAD, which always says to resume the old agent
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_resume_cache_warm.py::ResumeCacheWarmTests::test_past_the_cache_lifetime_a_fresh_agent_is_briefed_with_a_short_handover
- **Verified:** yes (2026-12-03)
- **Caller:** `sprint.py lane brief --repair` and `sprint.py drive step`

### AC2: within the lifetime the lane resumes

- **Given** the same unit, with its last agent finished within the lifetime
- **When** the same commands run
- **Then** they say to resume that agent, as today
- **Fails on:** a change that never resumes, losing the warm cache it was meant to keep
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_resume_cache_warm.py::ResumeCacheWarmTests::test_within_the_cache_lifetime_the_lane_resumes_the_agent
- **Verified:** yes (2026-12-03)
- **Caller:** `sprint.py lane brief --repair` and `sprint.py drive step`

### AC3: a fresh reviewer of the same seat answers its seat's REJECT

- **Given** a REJECT, and a fresh reviewer briefed past the lifetime for the same seat
- **When** its round-two verdict is recorded with `critic.py record`
- **Then** it is accepted as answering that REJECT
- **Fails on:** a record that accepts round two only from the agent that wrote round one
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_resume_cache_warm.py::ResumeCacheWarmTests::test_a_fresh_reviewer_of_the_same_seat_answers_its_seats_reject
- **Verified:** yes (2026-12-03)
- **Caller:** `critic.py record`, through `sprint.py lane accept` and `sprint.py drive step`

### AC4: the report counts resumes and fresh starts

- **Given** a run with both
- **When** `sprint.py report` runs
- **Then** it shows resumes and fresh starts as separate counts
- **Fails on:** HEAD, which counts neither
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_resume_cache_warm.py::ResumeCacheWarmTests::test_the_report_counts_resumes_and_fresh_starts_separately
- **Verified:** yes (2026-12-03)
- **Caller:** `sprint.py report`

### AC5: an unknown finish time resumes as today and says why

- **Given** a unit whose last agent's finish time was not recorded
- **When** the lane brief runs
- **Then** it says to resume, as today, and says the cache's warmth is unknown
- **Fails on:** a guess that starts fresh agents for every unit in a harness that records no times
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_resume_cache_warm.py::ResumeCacheWarmTests::test_with_no_finish_time_the_lane_resumes_and_says_why
- **Verified:** yes (2026-12-03)
- **Caller:** `sprint.py lane brief --repair`

## Summary

Five-minute cache writes cost $80.82 in run twenty-nine, mostly from agents resumed after their cache had expired (CR0761). A cold resume rewrites the agent's whole context; a fresh agent with a short handover writes far less. The lifetime is configured per role, defaulting to five minutes, or an hour where the harness keeps it (the builder card asks for an hour, US1361). The reviewer keeps the five-minute cache (D0677).

## Scope notes

- Where the lane learns an agent's finish time (`lane return`, the lane record) is the builder's choice; say it in the changelog fragment.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-01 | sdlc-studio | Created via `new` (deterministic) |
| 2026-12-01 | orchestrator | Groomed for run thirty: criteria authored from CR0761 and the run-twenty-nine evidence |
