# CR-0784: Prevent or retire lesson LC-051 (a spec claim pins its own row)

> **Status:** Superseded
> **Closed reason:** Merged under the backlog ruling of 27/12/2026 (D0775)
> **Superseded by:** CR0801
> **Priority:** Medium
> **Type:** Improvement
> **Size:** M
> **Affects:** sdlc-studio/lessons.jsonl
> **Date:** 2026-12-10
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01M9FYJY close, 2026-12-10T13:52:40Z

## Summary

The failure class LC-051 (a spec claim pins its own row) recurred 2 time(s) after it was recorded in RUN-01M9BZ3M, while its rule was injected into the work. A rule that is read and repeated anyway needs the path it fails on fixed, not another reading and not one more check. This CR carries the class and its evidence, not a design.

Rule: A specification's Verify line matches the row it changes, not a phrase anywhere in the file.

Behaviour asked of the agent: BG1848's first runner sentence overclaimed and passed its own negative grep, and its round-two positive grep reads the whole TRD, so a reworded row in the TSD still passes.

Hits:

- RUN-01M9CSD6 on BG1849 (critic:RUN-01M9CSD6): the narrowed `_ARTEFACT_ID_NAME` (sprint.py:13091) no longer refuses a v3 report or retro id given as the signer. `sdlc_md.META_TYPES` (`lib/sdlc_md.py`:1382-1390) makes RPT and RETRO ids that take the v3 short-ULID form, and tests treat `RETRO-01M13SMS` as a real retro id (`test_lesson_no_run_retire.py`:143, `test_sdlc_md.py`:1606). Executed with `_positional_principal` at base 9bed9e6b and at head 9cf4791ff: `RPT-01JQK3F8`, `RETRO-01M13SMS`, and the dash-stripped `RPT01M3CVPV`, `RETRO01M13SMS` and `RUN01M9BZ3M` are REFUSED at base and accepted at head. `_principal_refusals` (sprint.py:12921) has no id check, so in a v3 project `sprint.py sign RPT-01JQK3F8` seals the run under a report id. This reopens the US1436 finding that a report id seals the run. The id-body alternative covers only `RUN-`, and should cover all three prefixes [LC-051]
- RUN-01M9FYJY on BG1874 (critic:RUN-01M9FYJY): AC1's Verify `grep 'per-behaviour' sdlc-studio/tsd.md` passes at the base ref fe621e834 on three older "per-behaviour verdict" lines (tsd.md:79, :125, :357), so it does not pin the new paragraph and would stay green if the paragraph were reverted. Pin it to the row, for example `grep -F 'A **per-behaviour** module is named for' sdlc-studio/tsd.md` [LC-051]

## Impact

Every lane and review the class reaches: each repeat of LC-051 has cost a review round, 2 so far.

## Acceptance Criteria

- [ ] The code path each recorded hit names (its finding is under Hits above) is fixed, so the failure LC-051 describes cannot recur there: RUN-01M9CSD6 on BG1849; RUN-01M9FYJY on BG1874.
- [ ] Any check this CR proposes names the lane, refusal, baseline or pin it retires, and ships only in exchange for it; a check that retires nothing is not added.
- [ ] Once the path is fixed and this CR closes Complete, LC-051 reads `graduated` in sdlc-studio/lessons.jsonl; a class that no longer describes a live failure is Rejected here instead, and the close then retires it until it recurs.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-10 | sdlc-studio | Raised |
