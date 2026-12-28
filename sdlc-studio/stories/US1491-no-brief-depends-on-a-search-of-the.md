# US1491: No brief depends on a search of the history for a stamp

> **Status:** Done
> **Supersedes:** BG2224, BG2227
> **Risk-class:** elevated
> **Delivers:** CR0800
> **Created:** 2026-12-28
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Affects:** .claude/skills/sdlc-studio/scripts/lib/outside_text.py, .claude/skills/sdlc-studio/scripts/lib/lanes.py, .claude/skills/sdlc-studio/scripts/lib/drive.py, .claude/skills/sdlc-studio/scripts/lib/resume_brief.py, .claude/skills/sdlc-studio/scripts/sprint.py, .claude/skills/sdlc-studio/reference-story.md, .claude/skills/sdlc-studio/scripts/tests/test_outside_text.py, .claude/skills/sdlc-studio/scripts/tests/test_external_text_fence.py, .claude/skills/sdlc-studio/scripts/tests/test_second_seat.py, changelog.d/US1491.md, sdlc-studio/prd.md, sdlc-studio/trd.md, sdlc-studio/tsd.md, tools/tests/test_lean_docs_v68.py, tools/tests/test_skill_tests_env.py, sdlc-studio/bugs/BG2142-the-file-history-section-prints-another-unit-s.md, sdlc-studio/bugs/BG2154-three-refusals-on-an-unreadable-record-have-no.md, sdlc-studio/bugs/BG2195-the-first-brief-in-a-new-checkout-waits.md, sdlc-studio/bugs/BG2200-bg2142-did-not-converge-in-review-round-2.md, sdlc-studio/bugs/BG2215-a-page-once-marked-by-two-origins-that.md, sdlc-studio/bugs/BG2220-a-seat-card-resolved-in-a-repository-with.md
> **Epic:** EP0423
> **Points:** 3
> **Persona:** Abena Osei

## User Story

**As a** head of engineering in an audited organisation
**I want** No brief depends on a search of the history for a stamp
**So that** Abena Osei's End goal 2 is served: Every specification and every change names an accountable person, not 'the agent' (CR0800 delivers it)

## Acceptance Criteria

### AC1: Nothing is searched for or remembered

- **Given** a project with a git history, one with none, and one whose `.local` cannot be written
- **When** a brief is cut
- **Then** no git history is searched for a stamp, no `outside-text` file is read or written, and a linked worktree is briefed as its main checkout is, so BG2224 cannot occur
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_outside_text.py::NothingKeptTests::test_no_history_is_searched_and_nothing_is_kept
- **Verified:** yes (2026-12-28)

### AC2: A brief saved without fences is not handed out

- **Given** a review brief saved by an earlier version with no fence, its unit id spelled another way in the batch
- **When** `sprint.py lane review`, `handoff`, `resume` or `drive step` would name it
- **Then** it is cut again, or where that fails removed and named, so BG2227 cannot occur
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_outside_text.py::NothingKeptTests::test_an_unfenced_saved_brief_is_never_handed_out
- **Verified:** yes (2026-12-28)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-28 | sdlc-studio | Created via `new` (deterministic) |
| 2026-12-28 | Claude (v6.9 run 3) | Groomed for the run |
