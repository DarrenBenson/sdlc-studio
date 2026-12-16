# US1458: Builder and reviewer briefs open with the sprint goal and carry the unit's blast-radius note within the brief budget

> **Status:** Done
> **Risk-class:** elevated
> **Delivers:** CR0790
> **Created:** 2026-12-16
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Affects:** .claude/skills/sdlc-studio/scripts/sprint.py, .claude/skills/sdlc-studio/scripts/critic.py, .claude/skills/sdlc-studio/scripts/tests/test_lane_builder_brief.py, .claude/skills/sdlc-studio/scripts/tests/test_critic.py, .claude/skills/sdlc-studio/scripts/tests/test_brief_reach.py, changelog.d/US1458.md, .claude/skills/sdlc-studio/scripts/tests/test_lane_land.py, .claude/skills/sdlc-studio/scripts/tests/test_one_identity_brief.py
> **Epic:** EP0414
> **Depends on:** US1457
> **Points:** 3
> **Persona:** Abena Osei

## User Story

**As a** head of engineering in an audited organisation
**I want** Builder and reviewer briefs open with the sprint goal and carry the unit's blast-radius note within the brief budget
**So that** Abena Osei's End goal 3 is served: Know what each team's delivery costs per point and hold it to a monthly budget, whichever harness a team uses (CR0790 delivers it)

## Acceptance Criteria

- **AC1:** Both briefs open with the sprint goal on one line. Given an open run whose run state holds a `sprint_goal`, including one of several lines and one over 200 characters, when `sprint.py lane brief --units <id>` and `critic.py brief --unit <id> --seat qa` run, then the first line of each is `Sprint goal: <the goal>`, its whitespace collapsed to one line and cut at 200 characters ending `...`, and with no goal set the first line is `Sprint goal: none set for this run`. Fails on: the goal on any line but the first, a goal spread over several lines, a goal line over 200 characters, or a brief with no goal line
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_builder_brief.py::BuilderBriefTests::test_both_briefs_open_with_the_sprint_goal
  - **Verified:** yes (2026-12-16)
- **AC2:** Both briefs carry the unit's blast-radius note, or name the build. Given a project with a built repo map, when the lane brief and the review brief are printed for a unit, then each carries the unit's note under a `Blast radius` heading, the same text `repo_map.py blast --unit <id>` prints, after the Affects list in the lane brief and after the diff scope in the review brief; with no repo map each carries one line naming `repo_map.py build` in its place and still exits 0. Fails on: a brief without the note, a note differing from the one `blast` prints, or a brief refused for want of a map
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_brief_reach.py::BlastRadiusBriefTests::test_both_briefs_carry_the_note_or_name_the_build
  - **Verified:** yes (2026-12-16)
- **AC3:** The goal line and the note fit the brief's byte ceiling. Given a lane brief for a fixture unit with a 200-character goal and a 300-token note, when its UTF-8 size is measured against the same brief with no goal set and no map, then it is at most 1,600 bytes larger and under `lib/lanes.BRIEF_MAX_BYTES` (120,000), the ceiling `lane run` and `drive step` refuse a brief past. Fails on: growth over 1,600 bytes, or a brief at or over `BRIEF_MAX_BYTES`
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_builder_brief.py::BuilderBriefTests::test_the_goal_and_note_fit_the_brief_byte_ceiling
  - **Verified:** yes (2026-12-16)

## Summary

From CR0790 item 3 and the brief half of item 2. Settled while grooming:

- **Which budget.** There is no single brief-ceiling constant. `tools/check_budgets.py` gates reference-page line counts and SKILL.md's tokens, never a brief. The briefs' hard bounds are `lib/lanes.BRIEF_MAX_BYTES` (120,000 bytes, the argv limit `lane run` and `drive step` refuse a longer builder brief at), `critic.BRIEF_DIFF_LINES` (the review diff only) and the lane's tool-call budget. The goal line and note are budgeted against `BRIEF_MAX_BYTES`, with their own caps (200 characters; 300 tokens, US1457) bounding the growth; a lane brief measured on 2026-12-16 was 31,824 bytes, so the room is ample. No ceiling is moved, so `tools/check_budgets.py` and its test leave Affects.
- **Goal source.** The run state's `sprint_goal`, not its `goal` field, which is the `--goal` ladder rung (`done`, `design`).
- **Neutrality.** The review brief's `neutrality_violations` reads everything but the return contract, so a goal carrying a verdict word could trip it; the builder exercises that through `critic.py brief` and, if it does, exempts the goal line as the contract is exempted, saying so in the fragment.
- **CR0789.** CR0789 (Proposed, unrefined) trims the brief's lessons digest and says the brief must stay within "its check_budgets ceiling", which does not exist. Sequence: this story lands first, in v6.7 run 2, so the brief is measured once with the goal and note in it; CR0789's refine measures its digest saving against the brief as this story leaves it, and reads its ceiling as `BRIEF_MAX_BYTES` unless it rules a new one.

Kept at 3 points.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-16 | sdlc-studio | Created via `new` (deterministic) |
| 2026-12-16 | sdlc-studio (grooming) | Groomed: three criteria; budget named as lib/lanes.BRIEF_MAX_BYTES (no brief ceiling exists in check_budgets, so tools/check_budgets.py and its test leave Affects); sequenced before CR0789; Depends on US1457 |
| 2026-12-16 | Claude Opus 5.5 (run 2 of D0732) | Affects widened to test_lane_land.py and test_one_identity_brief.py, which pin the review brief's first line AC1 moves below the goal line |
