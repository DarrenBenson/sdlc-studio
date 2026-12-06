# CR-0627: goal-review brief is identical for every seat - give each seat its own lens and persona card

> **Status:** Superseded
> **Consulted:** Dani Okafor, Lena Marsh, Sam Eriksson (2026-10-09)
> **Decomposed-into:** EP0284
> **Priority:** Medium
> **Type:** Feature
> **Size:** M
> **Affects:** .claude/skills/sdlc-studio/scripts/sprint.py, .claude/skills/sdlc-studio/scripts/persona_resolve.py, .claude/skills/sdlc-studio/reference-sprint.md, .claude/skills/sdlc-studio/scripts/tests/test_sprint.py, .claude/skills/sdlc-studio/scripts/tests/test_persona_resolve.py
> **Evidence:** a consuming project's RUN-01M4EMNN goal review, 2026-10-08
> **Date:** 2026-10-08
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** none open - raised outside a delivery batch, 2026-10-08T21:01:23Z

## Summary

`sprint goal-review brief --seat product|qa|engineering|sre` produced byte-identical text in that project (2026-10-08). The seat only matters when its verdict is recorded; the brief itself carries no role framing, no persona card, and no seat-specific questions, so the orchestrator has to hand-write each seat's lens (which it did, for five seats including a served-persona lens). Proposal: the brief renders the seat's persona card (`persona_resolve` --render review) and a role-specific question set - product: does the increment serve the named persona's goals; QA: which criteria are manual-only and could be executable; engineering: build order, rollback, shared files; SRE: which failures alarm and how each alarm is proven by induction; served persona (CR0621): the standing criteria that persona needs. Pairs with CR0620 (seats chosen by what a change touches).

## Acceptance Criteria

_None yet: add them here, or on the stories `refine` decomposes this into._

## Triage

- Confirmed at be92626b: `_compose_seat_brief` (sprint.py:11059) takes no seat, so `goal-review brief --seat <any>` composes the same text; the seat matters only when its verdict is recorded.
- Priority Medium stands; Size M (render the seat's review card through `persona_resolve` and a per-role question set). Related: CR-0620 and CR-0622 (which seats review), CR-0621 (a served persona's standing criteria as a lens) and BG1002 (the same brief's stale fields); refine with them.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-10-08 | sdlc-studio | Raised |
| 2026-10-09 | Claude Opus 5.5 (triage) | Triaged: confirmed; Affects made repository paths; Size M; relations recorded |
| 2026-12-06 | audit ruling | Superseded under D0693: overtaken by RFC0070 and D0672 (seat cards; a second seat only for gate.py and .githooks). Its delivered stories stand; its Draft stories close Won't Implement. |

## Amigo Consult

_Consulted 2026-10-09: Dani Okafor (engineering, lead), Lena Marsh (product), Sam Eriksson (qa). Settle before building._

- For the operator: CR0622 reverses US0872 AC3 (and D0341's stated reason) for high-risk units. Does it go ahead? The panel recommends yes, but only together with per-seat lanes, triggered by Points of 8 or more and a configured path list. It recommends against the `Affects production runtime:` field until a tooled writer emits it (if so, the second-seat story's AC2 is struck and it drops to 2 points) and against the route difficulty band, which judges model size rather than review risk. It also recommends amending AGENTS.md and reference-sprint.md to 'one independent reviewer per unit, and a second seat of a different role on a high-risk unit'.
