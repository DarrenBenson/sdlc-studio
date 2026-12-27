# CR-0624: Run revert-check at the terminal gate, so a test that passes with the change removed is caught by the tool, not by a reviewer breaking the code by hand

> **Status:** Rejected
> **Closed reason:** Closed under the backlog ruling of 27/12/2026; the reason is its row in sdlc-studio/retros/evidence/v6.9-backlog-keep-or-close.md
> **Consulted:** Dani Okafor, Lena Marsh, Sam Eriksson (2026-10-09)
> **Decomposed-into:** EP0281
> **Priority:** Medium
> **Type:** Improvement
> **Size:** M
> **Affects:** .claude/skills/sdlc-studio/scripts/transition.py, .claude/skills/sdlc-studio/scripts/verify_ac.py, .claude/skills/sdlc-studio/scripts/tests/test_transition.py, .claude/skills/sdlc-studio/scripts/tests/test_verify_ac.py, .claude/skills/sdlc-studio/help/verify.md, .claude/skills/sdlc-studio/reference-sprint-toolchain.md
> **Evidence:** Operator-relayed assessments of three consuming projects' runs, 2026-10-08. The agent-fleet project: 'Lanes repeatedly wrote tests that passed with the behaviour removed, and the reviewers found them by deliberately breaking the code' (11 of 18 units rejected at least once). verify_ac.py's own revert_check docstring cites RUN-01M0CT8P, where deleting BG0593's whole production change left all four criteria and 916 tests green.
> **Date:** 2026-10-08
> **Created-by:** sdlc-studio file
> **Raised-by:** Claude Opus 5.5; agent; v1
> **Raised-in-batch:** none open - raised outside a delivery batch, 2026-10-08T11:37:27Z

## Summary

`verify_ac.py revert-check --unit <id>` already answers the question: it reverts a unit's production files to the base ref and re-runs the unit's own verifiers, and green after the revert is the refusal. Nothing runs it. It is not a lane of `transition -> Done/Fixed`, the close or the review brief, so whether a unit's tests can fail is learned only when an independent reviewer mutates the code by hand, a round later. LL0027: a rule that matters is gated in the command people actually run.

## Impact

Every unit whose tests cannot fail costs a review round to discover it, and a unit whose reviewer does not mutate ships with tests that pin nothing.

## Acceptance Criteria

- [ ] `transition -> Done` (story) and `-> Fixed` (bug) run revert-check over the unit's declared Affects and refuse a unit whose criteria stay green with the production change reverted, naming each criterion, unless `Revert-check-exempt` names it with a reason
- [ ] A unit whose production change cannot be isolated from its tests (no production path in Affects) is reported as not judged, never passed

## Triage (2026-10-21)

Kept (D0387). To plan it:

- CR0630's yield count and a rule-21 ruling before planning

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-10-08 | Claude Opus 5.5 | Raised |
| 2026-10-21 | Claude Opus 5.5 | Triage, 2026-10-21 (D0387, D0388): kept and groomed - fields, criteria or notes corrected on the triage's evidence; see the Triage section where present |
| 2026-11-24 | orchestrator (delegate under D0545) | Triaged by the product seat during run twenty-six planning: Deferred (D0621) |
| 2026-12-06 | audit ruling | Stays Deferred under D0694, gated on CR0630's revert-check yield count; closes at the v6.7 tag if CR0630 has not run. |

## Amigo Consult

_Consulted 2026-10-09: Dani Okafor (engineering, lead), Lena Marsh (product), Sam Eriksson (qa). Settle before building._

- Rule 21: should the operator reverse it for the revert, while mutation stays on demand? The panel says not on today's evidence: the yield is unaudited or relayed, and zero on this repository's sample. It recommends ruling after the yield count above. The drafter agrees.
- What should `review.revert_check` default to, if the gate is ruled in? Product and engineering recommend shipping `report`, with this repository's own config at `block`. That serves Jonah's End goals 2 and 4, and line coverage already ships `off`. QA prefers `block` everywhere. This draft carries `report`, with `block` here.
- Dry runs: the panel's reading is that 'not previewed' predicts no pass, so it keeps the ladder's rule that a preflight never predicts a write the real run refuses. It departs from the ladder's literal practice of running every gate on a dry run. Does the operator agree?
- Should the review brief print the revert verdict, and drop the reviewer's hand revert (the step behind BG0604), as a follow-up after G6 and G10? Until then the gate retires nothing. The cheap 6.2 step is G12 Q6: the brief prints the revert-check command for every unit with a base.
