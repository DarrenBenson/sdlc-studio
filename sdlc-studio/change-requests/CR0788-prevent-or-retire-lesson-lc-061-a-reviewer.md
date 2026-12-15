# CR-0788: Prevent or retire lesson LC-061 (a reviewer's in-scope pre-existing shape becomes a bug at once)

> **Status:** In Progress
> **Decomposed-into:** EP0411
> **Priority:** Medium
> **Type:** Improvement
> **Size:** M
> **Affects:** sdlc-studio/lessons.jsonl
> **Date:** 2026-12-14
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01M9SYPR close, 2026-12-14T14:09:22Z

## Summary

The failure class LC-061 (a reviewer's in-scope pre-existing shape becomes a bug at once) recurred 2 time(s) after it was recorded in RUN-01M9N1TC, while its rule was injected into the work. A rule that is read and repeated anyway needs the path it fails on fixed, not another reading and not one more check. This CR carries the class and its evidence, not a design.

Rule: A reviewer's [pre-existing] finding that falls inside the unit's own acceptance wording is not left for the close.

Behaviour asked of the agent: The orchestrator files it as a bug before accepting the unit, because BG1941's delegated-lane pricing shape matched AC1's sentence (now BG1953).

Hits:

- RUN-01M9RZ6R (cited:RUN-01M9RZ6R): BG1970
- RUN-01M9SYPR on BG1969 (critic:RUN-01M9SYPR): The fix leaves its own defect class open: a bug minted by triage still fails validate on a template placeholder, `unresolved placeholder in body: {{symptom}}` (rule placeholder, the same warning `{{steps}}` and `{{fix}}` raised). `_bug_fields` (triage.py:101) supplies steps and fix but no summary, so the bug body takes the `{{symptom}}` default (artifact.py:639). Reproduced by execution in a detached worktree at 39cee5a6a: `triage.triage` on an Issue with one bug, then `validate.validate_file` on the minted bug, returns exactly that finding. The placeholder itself predates the diff (the base triage.py:110 passed only points, severity and affects, and artifact.py:639 is unchanged), but the unit's Impact sentence that the bulk paths "write bugs validate then flags" is still true after it, and by the scope ruling for this review a triage-minted bug failing validate on a placeholder belongs in this unit. AC2's test cannot see it because `_assert_clean` checks only the two tokens `{{steps}}` and `{{fix}}` (`test_issue_triage.py`:379), so it passes over a body validate still flags [LC-061]

## Impact

Every lane and review the class reaches: each repeat of LC-061 has cost a review round, 2 so far.

## Acceptance Criteria

- [ ] The code path each recorded hit names (its finding is under Hits above) is fixed, so the failure LC-061 describes cannot recur there: RUN-01M9RZ6R (cited:RUN-01M9RZ6R); RUN-01M9SYPR on BG1969.
- [ ] Any check this CR proposes names the lane, refusal, baseline or pin it retires, and ships only in exchange for it; a check that retires nothing is not added.
- [ ] Once the path is fixed and this CR closes Complete, LC-061 reads `graduated` in sdlc-studio/lessons.jsonl; a class that no longer describes a live failure is Rejected here instead, and the close then retires it until it recurs.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-14 | sdlc-studio | Raised |
