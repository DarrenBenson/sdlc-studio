# CR-0799: Prevent or retire lesson LC-068 (pin the sentence an upgrade note exists to say)

> **Status:** Superseded
> **Closed reason:** Merged under the backlog ruling of 27/12/2026 (D0775)
> **Superseded by:** CR0801
> **Priority:** Medium
> **Type:** Improvement
> **Size:** M
> **Affects:** sdlc-studio/lessons.jsonl
> **Date:** 2026-12-23
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01MAGDKE close, 2026-12-23T07:20:24Z

## Summary

The failure class LC-068 (pin the sentence an upgrade note exists to say) recurred 2 time(s) after it was recorded in RUN-01M9WQJZ, while its rule was injected into the work. A rule that is read and repeated anyway needs the path it fails on fixed, not another reading and not one more check. This CR carries the class and its evidence, not a design.

Rule: When a cut's notes describe a rule, the cut's test pins the rule's own sentence on every page that states it, not a neighbouring phrase.

Behaviour asked of the agent: BG2034's review found the notes' `adopt_after` sentence and the CR0787 count unpinned, since the test matched phrases that also appear elsewhere in the file.

Hits:

- RUN-01MA0PHX on BG2071 (critic:RUN-01MA0PHX): AC4 still fails on a Reach path: reference-retro.md:73 says `retro.py cost-baseline add` records "the window's priced cost from the harness transcripts", a figure in priced tokens (retro.py:3602 "a whole number of priced tokens"), so the page still calls a token figure a priced cost; the fix reworded only line 37 and the AC4 test pins only that one sentence (`test_cost_anatomy_roles_by_model.py`, `test_docs_state_the_cost_in_dollars`) rather than the absence of "priced cost" across the file [LC-068]
- RUN-01MAGDKE (retro:RETRO0188)

## Impact

Every lane and review the class reaches: each repeat of LC-068 has cost a review round, 2 so far.

## Acceptance Criteria

- [ ] The code path each recorded hit names (its finding is under Hits above) is fixed, so the failure LC-068 describes cannot recur there: RUN-01MA0PHX on BG2071; RUN-01MAGDKE (retro:RETRO0188).
- [ ] Any check this CR proposes names the lane, refusal, baseline or pin it retires, and ships only in exchange for it; a check that retires nothing is not added.
- [ ] Once the path is fixed and this CR closes Complete, LC-068 reads `graduated` in sdlc-studio/lessons.jsonl; a class that no longer describes a live failure is Rejected here instead, and the close then retires it until it recurs.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-23 | sdlc-studio | Raised |
