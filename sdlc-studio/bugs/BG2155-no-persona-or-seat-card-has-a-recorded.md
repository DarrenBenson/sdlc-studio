# BG2155: No persona or seat card has a recorded review, and nothing records that they were deferred

> **Status:** Fixed
> **Severity:** Low
> **Points:** 1
> **Affects:** sdlc-studio/reviews/persona-reviews.md, sdlc-studio/personas/graham-doyle-change-approver.md, sdlc-studio/personas/maya-okafor-founder-engineer.md, sdlc-studio/personas/trevor-hale-enterprise-pm.md, sdlc-studio/personas/rowan-achterberg-skill-maintainer.md, sdlc-studio/personas/seats/product.md, sdlc-studio/personas/jonah-reyes-team-lead.md, sdlc-studio/stories/US1146-abena-osei-becomes-the-shipped-skill-s-primary.md, tools/tests/test_persona_coherence.py
> **Origin:** pre-existing (2026-12, BG2093)
> **Evidence:** five-leg review before v6.8.0, PERSONA-2
> **Created:** 2026-12-22
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01MAESWE - raised during the run, 2026-12-22T13:04:42Z

## Summary

`persona_review.py owed` lists all nine cards as never reviewed. The review before v6.7.0 reported it, and its fix added card text without recording the reviews or a deferral, so each cut prints the same nine lines.

## Reach

- sdlc-studio/personas/seats

## Steps to Reproduce

1. Run `persona_review.py owed`: nine cards are listed.
2. Read BG2093: no deferral is recorded.

## Proposed Fix

Record a review of each card, or one decision that defers them with a date.

## Acceptance Criteria

- [ ] **AC1 (invariant)** Every persona and seat card has a recorded review
  - **Verify:** shell for f in sdlc-studio/personas/*-*.md sdlc-studio/personas/seats/*.md; do grep -qF "| $f |" sdlc-studio/reviews/persona-reviews.md || exit 1; done
  - **Verified:** yes (2026-12-23)
- [ ] **AC2** `persona_review.py owed` lists no card as never reviewed
  - **Verify:** shell out=$(python3 .claude/skills/sdlc-studio/scripts/persona_review.py owed) && ! echo "$out" | grep -q "never reviewed"
  - **Verified:** yes (2026-12-23)
- [ ] **AC3** No card is held: none breaks a rule that blocks, and no card's latest review is a FAIL. The six cards the first review failed are repaired and passed, the team lead's with the `## Evidence` section D0749 allows
  - **Verify:** pytest tools/tests/test_own_persona_cards_pass_standard.py
  - **Verified:** yes (2026-12-24)
- [ ] **AC4** The team lead's card may differ from its base text by its Primary line and that one section, and by nothing else
  - **Verify:** pytest tools/tests/test_persona_coherence.py::TwoPrimaryCastTests::test_jonahs_cast_lines_name_the_declared_primary_and_nothing_else_changes
  - **Verified:** yes (2026-12-24)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-22 | sdlc-studio | Filed |
| 2026-12-23 | Claude (v6.8 run 5) | Each card was reviewed by a seat other than its own. Six failed on evidence or on a wrong persona claim; five were repaired and passed, so their pages are in Affects, and the team lead's card waits on the operator |
| 2026-12-24 | Claude (v6.8 run 5) | Repaired after the round 1 review: the team lead's card gains its section (D0749) and US1146 AC7 with its test allows it; AC3's check now fails when a card is held; the engineering seat's second-round rows, and its last FAIL of the team lead's card, are added to the review page, with hashes taken from the text each round read; the change approver's boundary says a goal would be listed to check |
