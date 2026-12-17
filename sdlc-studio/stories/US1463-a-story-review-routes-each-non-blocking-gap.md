# US1463: A story review routes each non-blocking gap: repaired in-round, recorded once, or filed only as a user-facing defect

> **Status:** Done
> **Risk-class:** elevated
> **Delivers:** CR0792
> **Created:** 2026-12-17
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Affects:** .claude/skills/sdlc-studio/scripts/critic.py, .claude/skills/sdlc-studio/scripts/lib/lanes.py, .claude/skills/sdlc-studio/help/sprint.md, .claude/skills/sdlc-studio/scripts/tests/test_story_gap_route.py, .claude/skills/sdlc-studio/scripts/tests/test_review_brief_diff.py, .claude/skills/sdlc-studio/scripts/tests/test_lane_accept_gaps_owed.py, changelog.d/US1463.md
> **Epic:** EP0415
> **Points:** 2
> **Persona:** Abena Osei

## User Story

**As a** head of engineering in an audited organisation
**I want** A story review routes each non-blocking gap: repaired in-round, recorded once, or filed only as a user-facing defect
**So that** Abena Osei's End goal 1 is served: Every release passes the change board on the evidence the run produced, with no separate write-up (CR0792 delivers it)

## Acceptance Criteria

### AC1: Every story review seat's brief carries the gap route

- **Given** a story unit, and a bug unit with a `## Reach` section
- **When** `critic.py brief --unit <id> --seat engineering`, `--seat product` and `--seat qa` are printed for each
- **Then** each story brief carries a `--- GAP ROUTE ---` section stating four rules: a `[gap]` inside the unit's own criteria is repaired in-round; any other non-blocking `[gap]` stays recorded once, on the verdict row, and is not filed as a bug; only a real defect a user would hit (a regression, a wrong output, an over-claim in shipped docs) is filed, with its reach and an invariant criterion; and a gap an open bug already records is `[pre-existing]` citing that bug's id and is not raised again. The bug briefs carry the `--- REACH ---` section as before and no gap route. Fails on: a story brief missing any of the four rules, or a bug brief carrying the route
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_story_gap_route.py::StoryBriefGapRouteTests::test_every_story_seat_brief_carries_the_four_rules_and_a_bug_brief_does_not
- **Verified:** yes (2026-12-17)

### AC2: Invariant: `lane accept` never lists a story's owed gaps without their route

- **Given** a story unit whose APPROVE records two `[gap]` findings and green criteria, accepted once with `review.gap_hold: off` and once with it `on`; and a bug unit with the same APPROVE
- **When** `sprint.py lane accept --unit <id> --verdict APPROVE` runs for each
- **Then** under both settings the story's output lists each gap and, after them, the route: repair it in-round when it is inside the unit's criteria, otherwise leave it recorded on the APPROVE and do not file it, and file a bug (`file_finding.py` with `--reach` and `--invariant`) only for a defect a user would hit; the bug unit's output is unchanged. Fails on: either setting listing a story's gaps with no route
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_story_gap_route.py::LaneAcceptGapRouteTests::test_a_story_s_owed_gaps_print_the_route_under_either_hold_setting
- **Verified:** yes (2026-12-17)

### AC3: help/sprint.md teaches the same route

- **Given** `help/sprint.md`'s paragraph on the `[gap]` tag
- **When** it is read beside the brief's `--- GAP ROUTE ---` section
- **Then** it states the same four rules for a story review, and that a bug unit's gaps follow its reach as before; no sentence there says a story's gap is filed as a bug by default
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_story_gap_route.py::HelpGapRouteTests::test_help_sprint_states_the_four_rules
- **Verified:** yes (2026-12-17)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-17 | sdlc-studio | Created via `new` (deterministic) |
| 2026-12-17 | Claude (orchestrator) | Groomed: acceptance criteria and Verify lines (CR0792) |
