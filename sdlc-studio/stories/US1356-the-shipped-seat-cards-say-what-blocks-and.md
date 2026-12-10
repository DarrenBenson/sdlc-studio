# US1356: The shipped seat cards say what blocks and what is a [gap]

> **Status:** Done
> **Risk-class:** elevated
> **Delivers:** RFC0070
> **Created:** 2026-11-29
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Affects:** .claude/skills/sdlc-studio/templates/personas/amigos/qa.md, .claude/skills/sdlc-studio/templates/personas/amigos/product.md, .claude/skills/sdlc-studio/templates/personas/amigos/engineering.md, .claude/skills/sdlc-studio/scripts/tests/test_lean_seats.py, changelog.d/, changelog.d/US1356.md, sdlc-studio/personas/seats/qa.md, sdlc-studio/personas/seats/product.md, sdlc-studio/personas/seats/engineering.md
> **Epic:** EP0387
> **Points:** 2
> **Depends on:** US1354
> **Persona:** Abena Osei

## User Story

**As** Abena Osei, head of engineering in an audited organisation who reads the committed record and signs the runs
**I want** each review seat card to say that only a `[regression]` or a `[new]` behaviour defect blocks, and that a test or wording gap is a `[gap]`
**So that** the seat framing a reviewer reads agrees with the contract the record enforces

## Acceptance Criteria

### AC1: the shipped seat cards say what blocks

- **Given** the three shipped amigo cards, `templates/personas/amigos/qa.md`, `product.md` and
  `engineering.md`
- **When** `persona_resolve.py resolve --seat <seat> --render review` resolves each in a fixture
  project with no seat cards of its own
- **Then** each review render says, in one sentence, that only a `[regression]` or a `[new]`
  behaviour defect blocks and that a test-thoroughness or wording gap is tagged `[gap]`; and
  `persona_review.py check` passes on each card
- **Fails on:** HEAD, whose review renders say nothing about which findings block
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_lean_seats.py::SeatCardBlockingTests::test_each_shipped_seat_card_says_what_blocks
- **Verified:** yes (2026-11-30)
- **Caller:** `critic.py brief --seat <seat>`, which frames the brief with the review render

### AC2: this repository's seat cards say the same

- **Given** this repository's own cards under `sdlc-studio/personas/seats/`, which override the
  shipped ones
- **When** the same resolve runs in this repository
- **Then** each review render carries the same rule, and `persona_review.py check` passes
- **Fails on:** HEAD's cards, which say nothing about which findings block
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_lean_seats.py::SeatCardBlockingTests::test_the_repository_s_seat_cards_say_what_blocks
- **Verified:** yes (2026-11-30)
- **Caller:** `critic.py brief --seat <seat>` in this repository

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-11-29 | sdlc-studio | Created via `new` (deterministic) |
| 2026-11-29 | sdlc-studio | Groomed: user story and acceptance criteria authored from RFC0070 |
