# EP0387: v6.5.1: a review round is paid for only when it can catch a defect

> **Status:** In Progress
> **Parent:** CR0759
> **Parent:** CR0758
> **Parent:** RFC0069
> **Derived Point Total:** 43
> **Parent:** RFC0070
> **Created:** 2026-11-29
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Size:** XL

## Summary

Decomposed from RFC0070. Delivers the work RFC0070 requested.

## Story Breakdown

- [x] [US1354: A review finding can be tagged [gap], a test or wording gap on the unit's own diff, and critic.py record refuses one marked blocking](../stories/US1354-a-review-finding-can-be-tagged-gap-a.md)
- [x] [US1355: An APPROVE whose only findings are [gap] holds the unit until a commit naming it lands and its criteria pass, with no further review round](../stories/US1355-an-approve-whose-only-findings-are-gap-holds.md)
- [x] [US1356: The shipped seat cards say what blocks and what is a [gap]](../stories/US1356-the-shipped-seat-cards-say-what-blocks-and.md)
- [x] [US1357: A re-review brief judges the repair: the commits since the REJECT and the prior round's probes, at the light tier unless a prior blocking finding was a regression](../stories/US1357-a-re-review-brief-judges-the-repair-the.md)
- [x] [US1358: A high-risk unit's second seat is owed at round one only, so a repair is re-reviewed by the seat whose REJECT stands](../stories/US1358-a-high-risk-unit-s-second-seat-is.md)
- [x] [US1359: The sprint report shows what the review spend bought: rounds per unit, rejections by kind, regressions caught per 100 units and dollars per point beside the last five signed runs](../stories/US1359-the-sprint-report-shows-what-the-review-spend.md)
- [ ] [US1360: Cut v6.5.1](../stories/US1360-cut-v6-5-1.md)
- [x] [US1361: Builders and repair agents keep their prompt cache for an hour, so a repair after a review round reads its context instead of writing it again](../stories/US1361-builders-and-repair-agents-keep-their-prompt-cache.md)
- [x] [US1362: An irreversible action waits for the operator on its own while every independent lane of an autonomous run keeps going](../stories/US1362-an-irreversible-action-waits-for-the-operator-on.md)
- [x] [US1363: An APPROVE whose only findings are [gap]s moves the unit by default, listing the gaps as owed; the gap hold is an opt-in setting](../stories/US1363-an-approve-whose-only-findings-are-gap-s.md)
- [x] [US1364: This repository reviews at the shipped v6.4 level: approach panels off, the author self-check reported, and a second seat only for the gate files](../stories/US1364-this-repository-reviews-at-the-shipped-v6-4.md)
- [x] [US1365: A review brief replays the author's recorded mutants only when `review.mutant_replay` is on; by default it carries none, as at v6.4](../stories/US1365-a-review-brief-replays-the-author-s-recorded.md)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-11-29 | sdlc-studio | Created via `new` (deterministic) |
