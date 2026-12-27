# CR-0798: Prevent or retire lesson LC-069 (a supported state change is tested through every consumer)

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

The failure class LC-069 (a supported state change is tested through every consumer) recurred 2 time(s) after it was recorded in RUN-01M9WXY2, while its rule was injected into the work. A rule that is read and repeated anyway needs the path it fails on fixed, not another reading and not one more check. This CR carries the class and its evidence, not a design.

Rule: When a command such as `sprint.py reopen` changes a record another tool verifies, the change ships with a test in that verifying tool for each commit order the command allows.

Behaviour asked of the agent: BG2035 shipped without one and its first fix failed the most common order.

Hits:

- RUN-01M9Y2N9 on BG2023 (critic:RUN-01M9Y2N9): the release evidence pack now leaves out a unit added mid-run that the run moved on a REJECT. `sprint_report._delivered_section` appends the note after the added row's `; delivered` (`sprint_report.py`:4970-4973), which gives `added - <why>; delivered; moved on a REJECT from the qa seat, its findings all [pre-existing]`. `evidence_pack._was_delivered` (`evidence_pack.py`:429-430) judges an added row by the text after its last semicolon-space separator and needs exactly `delivered`, so it returns False and `_delivered`/`build_pack` (`evidence_pack.py`:434-438, 584) drop the unit. `evidence_pack.py` is unchanged since the base (git log ccaee9136..HEAD is empty). Probe: `fixture_run`, US0101 marked `{"action": "add"}` with one qa REJECT whose findings are all [pre-existing]. With `reject_rule`=False (the base text) the unit is in the evidence pack and the pack has 23 units. With `reject_rule`=True it is missing and the pack has 22. Carry bugs are added mid-run and can pass on an all-pre-existing REJECT, so the pack drops exactly the unit the note exists to flag. No test covers it: `test_sprint_report` plus `test_evidence_pack_build`, `test_evidence_pack_accountable` and `test_evidence_annex_report` give 369 passed [LC-069]
- RUN-01MAESWE on BG2172 (critic:RUN-01MAESWE): No test takes the gate host's stamp on to `tag-check`, so the case above passes the suite: `test_remote_gate_release.py` and `test_gate_ci_reuse.py` both pin the stamp as the commit alone, which is the faulty shape [LC-069]

## Impact

Every lane and review the class reaches: each repeat of LC-069 has cost a review round, 2 so far.

## Acceptance Criteria

- [ ] The code path each recorded hit names (its finding is under Hits above) is fixed, so the failure LC-069 describes cannot recur there: RUN-01M9Y2N9 on BG2023; RUN-01MAESWE on BG2172.
- [ ] Any check this CR proposes names the lane, refusal, baseline or pin it retires, and ships only in exchange for it; a check that retires nothing is not added.
- [ ] Once the path is fixed and this CR closes Complete, LC-069 reads `graduated` in sdlc-studio/lessons.jsonl; a class that no longer describes a live failure is Rejected here instead, and the close then retires it until it recurs.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-23 | sdlc-studio | Raised |
