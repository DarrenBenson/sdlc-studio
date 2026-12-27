# CR-0791: Prevent or retire lesson LC-033 (a bug groomed for a lane names its fragment)

> **Status:** Superseded
> **Closed reason:** Merged under the backlog ruling of 27/12/2026 (D0775)
> **Superseded by:** CR0801
> **Priority:** Medium
> **Type:** Improvement
> **Size:** M
> **Affects:** sdlc-studio/lessons.jsonl
> **Date:** 2026-12-16
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01M9Y2N9 close, 2026-12-16T13:57:17Z

## Summary

The failure class LC-033 (a bug groomed for a lane names its fragment) recurred 2 time(s) after it was recorded in RUN-01M89MN1, while its rule was injected into the work. A rule that is read and repeated anyway needs the path it fails on fixed, not another reading and not one more check. This CR carries the class and its evidence, not a design.

Rule: When a bug joins a batch, its Affects names `changelog.d/<id>.md` and the fragment's claim takes that path as its surface.

Behaviour asked of the agent: The land then records the self-check on the first attempt instead of refusing it after a three-minute commit.

Hits:

- RUN-01M9FYJY (cited:RUN-01M9FYJY): RETRO0169 Stop
- RUN-01M9Y2N9 on BG1987 (critic:RUN-01M9Y2N9): the unit ships no `changelog.d/BG1987.md` fragment and its Affects does not name one (LC-033). It is a test-only change, so this matters only if the repo's fragment rule covers test-only units [LC-033]

## Impact

Every lane and review the class reaches: each repeat of LC-033 has cost a review round, 2 so far.

## Acceptance Criteria

- [ ] The code path each recorded hit names (its finding is under Hits above) is fixed, so the failure LC-033 describes cannot recur there: RUN-01M9FYJY (cited:RUN-01M9FYJY); RUN-01M9Y2N9 on BG1987.
- [ ] Any check this CR proposes names the lane, refusal, baseline or pin it retires, and ships only in exchange for it; a check that retires nothing is not added.
- [ ] Once the path is fixed and this CR closes Complete, LC-033 reads `graduated` in sdlc-studio/lessons.jsonl; a class that no longer describes a live failure is Rejected here instead, and the close then retires it until it recurs.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-16 | sdlc-studio | Raised |
