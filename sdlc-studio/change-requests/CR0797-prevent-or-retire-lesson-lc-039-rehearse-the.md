# CR-0797: Prevent or retire lesson LC-039 (rehearse the commit's own selection)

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
> **Raised-in-batch:** RUN-01MAESWE close, 2026-12-23T01:55:25Z

## Summary

The failure class LC-039 (rehearse the commit's own selection) recurred 2 time(s) after it was recorded in RUN-01M8P5VR, while its rule was injected into the work. A rule that is read and repeated anyway needs the path it fails on fixed, not another reading and not one more check. This CR carries the class and its evidence, not a design.

Rule: A builder's rehearsal runs the modules that `gate.py --suite-decision --staged` selects, not the ones the builder names.

Behaviour asked of the agent: The cut's rehearsal missed `test_harness_neutral_docs.py`, which the commit selected, and the land was refused on it.

Hits:

- RUN-01MAE0K0 (retro:RETRO0186)
- RUN-01MAESWE (retro:RETRO0187)

## Impact

Every lane and review the class reaches: each repeat of LC-039 has cost a review round, 2 so far.

## Acceptance Criteria

- [ ] The code path each recorded hit names (its finding is under Hits above) is fixed, so the failure LC-039 describes cannot recur there: RUN-01MAE0K0 (retro:RETRO0186); RUN-01MAESWE (retro:RETRO0187).
- [ ] Any check this CR proposes names the lane, refusal, baseline or pin it retires, and ships only in exchange for it; a check that retires nothing is not added.
- [ ] Once the path is fixed and this CR closes Complete, LC-039 reads `graduated` in sdlc-studio/lessons.jsonl; a class that no longer describes a live failure is Rejected here instead, and the close then retires it until it recurs.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-23 | sdlc-studio | Raised |
