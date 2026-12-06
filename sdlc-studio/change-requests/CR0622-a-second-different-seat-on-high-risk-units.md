# CR-0622: A second, different seat on high-risk units

> **Status:** Superseded
> **Consulted:** Dani Okafor, Lena Marsh, Sam Eriksson (2026-10-09)
> **Decomposed-into:** EP0284
> **Priority:** Medium
> **Type:** Feature
> **Size:** M
> **Affects:** .claude/skills/sdlc-studio/scripts/critic.py, .claude/skills/sdlc-studio/scripts/sprint.py, .claude/skills/sdlc-studio/reference-sprint.md, .claude/skills/sdlc-studio/scripts/tests/test_critic.py, .claude/skills/sdlc-studio/scripts/tests/test_sprint.py
> **Evidence:** a consuming project, 2026-10-07/08 (RUN-01M4B5HP drift-check sprint, RUN-01M4BZZ9 HA sprint), operator-approved after a session retrospective
> **Date:** 2026-10-08
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** none open - raised outside a delivery batch, 2026-10-08T11:06:00Z

## Summary

In that project the same engineering seat reviewed every round of every unit. Round 2 re-checked round 1's findings well, but nothing brought a different lens: US0188's blocking B2 (host cron content pushed verbatim to Kuma) was a security/SRE-shaped defect that the round-1 reviewer found only because it went looking end to end. Proposal: units flagged high-risk (`affects_production_runtime`: true, a secrets/alerting path, or points >= 8) get a second seat from a different role in the same round - or round 2 is reviewed by a different seat than round 1 - recorded on the critic ledger as distinct seats (BG0539's round-vs-seat distinction already exists). Cost is one more review on a minority of units.

## Acceptance Criteria

_None yet: add them here, or on the stories `refine` decomposes this into._

## Triage

- Confirmed: every round of every unit can be briefed for one seat. Corrected on 2026-10-09 by the G10 breakdown (D0355): recording a second seat DOES need a new ledger shape. The ledger numbers every verdict on a unit as one sequence of rounds, so an engineering APPROVE then an SRE REJECT records the REJECT as round 2 and carries the unit at the cap, and the opposite order is refused. D0341 and US0872 chose one reviewer per unit for this reason; this CR reverses them for high-risk units.
- Priority Medium stands; Size M. Related: CR-0620 (choose seats by what a change touches); refine together.
- 2026-11-17 (BG1523): D0523 relates D0341, D0356 and D0460. The second seat shipped in v6.4.0 through CR0696 without this CR's per-seat rounds, so until US1032 and US1033 land it runs on the single-sequence ledger: at the default cap of 2 its REJECT after a first-seat APPROVE is round 2 and the unit is carried, and after a REJECT then an APPROVE its verdict is refused in plain words. Per-seat rounds remain this CR's work.
- 2026-12-01 (CR0721): the delivered design for the trigger is CR0696 and US1152 to US1154: a high-risk unit is one of the top `Risk-class` from `risk.components`, and `sprint plan` names its second seat. The points and paths thresholds proposed here (and US1034, US1035) are not built, ruled in D0678 (restating D0511). EP0284 carries the same pointer.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-10-08 | sdlc-studio | Raised |
| 2026-10-08 | Claude Opus 5.5 (triage) | Triaged: behaviour confirmed; Affects made repository paths; Size M; relations recorded |
| 2026-10-09 | Claude Opus 5.5 (triage) | Triage corrected: a second seat needs per-seat rounds on the ledger (found by the G10 breakdown) |
| 2026-10-21 | sdlc-studio | Retitled: was 'A second, different seat on high-risk units - or a different seat on round 2' |
| 2026-10-21 | Claude Opus 5.5 | Triage, 2026-10-21 (D0387, D0388): kept and groomed - fields, criteria or notes corrected on the triage's evidence; see the Triage section where present |
| 2026-11-17 | Dani Okafor (engineering) | BG1523: cites D0523, which states the second seat's interim behaviour on the single-sequence ledger |
| 2026-12-01 | Dani Okafor (engineering) | US1279: names CR0696, US1152 to US1154 and D0678 as the delivered design |
| 2026-12-06 | audit ruling | Superseded under D0693: overtaken by RFC0070 and D0672 (seat cards; a second seat only for gate.py and .githooks). Its delivered stories stand; its Draft stories close Won't Implement. |

## Amigo Consult

_Consulted 2026-10-09: Dani Okafor (engineering, lead), Lena Marsh (product), Sam Eriksson (qa). Settle before building._

- For the operator: CR0622 reverses US0872 AC3 (and D0341's stated reason) for high-risk units. Does it go ahead? The panel recommends yes, but only together with per-seat lanes, triggered by Points of 8 or more and a configured path list. It recommends against the `Affects production runtime:` field until a tooled writer emits it (if so, the second-seat story's AC2 is struck and it drops to 2 points) and against the route difficulty band, which judges model size rather than review risk. It also recommends amending AGENTS.md and reference-sprint.md to 'one independent reviewer per unit, and a second seat of a different role on a high-risk unit'.
