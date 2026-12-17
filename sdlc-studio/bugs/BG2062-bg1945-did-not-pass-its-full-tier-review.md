# BG2062: BG1945 did not pass its full-tier review: the close preview says CLEAN and STOP in one pass, and a test still calls a carried step a refusal

> **Status:** Fixed
> **Severity:** Low
> **Points:** 3
> **Affects:** .claude/skills/sdlc-studio/scripts/sprint.py, .claude/skills/sdlc-studio/scripts/tests/test_sprint.py, .claude/skills/sdlc-studio/scripts/tests/test_close_dry_run_nonblocking.py, changelog.d/BG2062.md
> **Origin:** regression (BG1945)
> **Evidence:** RUN-01M9Y2N9, BG1945 full-tier QA verdict b8f83790412a, refused at record by the review cap
> **Created:** 2026-12-16
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01M9Y2N9 - raised during the run, 2026-12-16T14:38:42Z

## Summary

BG1945 reached Fixed on a light-tier round-two APPROVE, but its Affects were widened after that review, so its risk band needs a full-tier review, and the review cap (2) leaves no round for it. The full-tier QA review (brief b8f83790412a, its verdict file is kept untracked on agentbox01, since the cap refused to record it) rejected it on two new defects. (1) `sprint close --dry-run` on an identity or batch-repair stop prints `every prerequisite the close stops on is met` and `dry run CLEAN`, then a STOP line, and exits 1: `cmd_close` adds those stops after `close_dry_run` returns, so `clean` stays true, against D0734 and the `close_dry_run` docstring; CloseFixedPointTests pins the contradiction. (2) AC3 is unmet in `test_sprint.py`: InertVerifierRepairTests::`test_every_action_step_is_evaluated_even_after_one_refuses` still requires an action step to refuse, which D0734 rules out, and its guard passes only on the goal-verdict pre-flight row. Gaps: a present retro's content errors appear twice under retro-validate; the checklist-only known-issues count is unpinned; two renderer tests still build refusing checklist and retro steps. The run also had no route to answer the owed full-tier review at the cap.

## Reach

- .claude/skills/sdlc-studio/scripts/sprint.py

## Steps to Reproduce

Run `sprint.py close --dry-run` on a fixture whose git identity changed since the plan: the output says CLEAN and then STOP, exit 1.

## Proposed Fix

Fold the identity and batch-repair stops into `close_dry_run`'s result so `clean` is false and the prerequisites line does not claim them met; re-rule the InertVerifierRepairTests test and the two renderer fixtures to D0734; pin the gaps.

## Acceptance Criteria

- [ ] **AC1 (invariant)** A close preview that says STOP never also says every prerequisite is met or the dry run is clean.
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_close_dry_run_nonblocking.py::CloseDryRunStopTests::test_a_stop_preview_is_never_also_clean
  - **Verified:** yes (2026-12-17)
- [ ] **AC2** The behaviour described is corrected: BG1945 reached Fixed on a light-tier round-two APPROVE, but its Affects were widened after that review, so its risk band needs a full-tier review, and the...
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_close_dry_run_nonblocking.py::CloseDryRunStopTests::test_a_stop_preview_is_never_also_clean
  - **Verified:** yes (2026-12-17)
- [ ] **AC3** Following the recorded steps no longer reproduces the defect: Run `sprint.py close --dry-run` on a fixture whose git identity changed since the plan: the output says CLEAN and then STOP, exit 1.
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_close_dry_run_nonblocking.py::CloseDryRunStopTests::test_identity_change_stop_is_not_reported_clean
  - **Verified:** yes (2026-12-17)
- [ ] **AC4** The proposed fix lands, pinned by a test: Fold the identity and batch-repair stops into `close_dry_run`'s result so `clean` is false and the prerequisites line does not claim them met; re-rule the...
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint.py::InertVerifierRepairTests::test_no_action_step_refuses_so_every_step_is_evaluated
  - **Verified:** yes (2026-12-17)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-16 | sdlc-studio | Filed |
