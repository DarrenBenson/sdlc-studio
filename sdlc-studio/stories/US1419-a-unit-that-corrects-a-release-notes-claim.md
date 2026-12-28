# US1419: A unit that corrects a release-notes claim is briefed with every shipped page that states the same claim

> **Status:** Done
> **Risk-class:** elevated
> **Delivers:** CR0762
> **Created:** 2026-12-06
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Affects:** .claude/skills/sdlc-studio/scripts/sprint.py, .claude/skills/sdlc-studio/scripts/critic.py, .claude/skills/sdlc-studio/scripts/lib/lanes.py, .claude/skills/sdlc-studio/scripts/tests/test_lane_builder_brief.py, .claude/skills/sdlc-studio/help/bug.md, changelog.d/US1419.md
> **Epic:** EP0401
> **Points:** 3
> **Persona:** Abena Osei

## User Story

**As a** Abena Osei
**I want** A unit that corrects a release-notes claim is briefed with every shipped page that states the same claim
**So that** CR0770 is delivered by work that can be planned and checked

## Acceptance Criteria

### AC1: A corrected claim is found on every page

- **Given** a unit with a `Corrects-claim:` field holding the wrong sentence, stated on three shipped pages, one of them wrapped over two lines
- **When** `lane brief` and `critic.py brief` are run for it
- **Then** each lists the three pages and lines, and marks the ones its Affects leaves out. A unit with no such field is briefed as today. Fails on: the wrapped one missed
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_builder_brief.py::CorrectedClaimTests::test_every_page_that_states_the_claim_is_listed
- **Verified:** yes (2026-12-28)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-06 | sdlc-studio | Created via `new` (deterministic) |
| 2026-12-27 | Claude (v6.9 run 2) | Groomed for v6.9 run 2 |
