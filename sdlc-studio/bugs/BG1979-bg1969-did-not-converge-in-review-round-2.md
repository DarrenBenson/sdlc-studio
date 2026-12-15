# BG1979: BG1969 did not converge in review: round 2 REJECT findings

> **Status:** Fixed
> **Severity:** Low
> **Points:** 2
> **Affects:** .claude/skills/sdlc-studio/scripts/artifact.py, .claude/skills/sdlc-studio/scripts/triage.py, .claude/skills/sdlc-studio/templates/agent-instructions.md, .claude/skills/sdlc-studio/scripts/tests/test_artifact.py, .claude/skills/sdlc-studio/scripts/tests/test_issue_triage.py, changelog.d/, .claude/skills/sdlc-studio/scripts/tests/test_lean_verdict_finding_escape.py, .claude/skills/sdlc-studio/scripts/tests/test_confinement.py, .claude/skills/sdlc-studio/scripts/tests/test_lean_retro_v3_ids.py, .claude/skills/sdlc-studio/scripts/tests/test_lean_no_depth_gate.py, .claude/skills/sdlc-studio/scripts/tests/test_sdlc_md.py
> **Created:** 2026-12-14
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01M9SYPR - raised during the run, 2026-12-14T10:40:00Z

## Summary

BG1969 was rejected at round 2, the review cap, by qa-seat-BG1969 (qa), so it was carried as a known issue rather than reviewed again. Filed at Low rather than the carry's default Medium: the release bar (`review.blocking_priority`) bars Medium, and Low is the most severe level it allows. The findings still open: BLOCKING: [regression] Making `summary` a required bug field at the command (artifact.py:1697, `BUG_BODY_FIELDS = ("summary", "steps", "fix")`) leaves two shipped docs teaching a bug command the tool now refuses, the defect class AC3 closes for the agent template: SKILL.md:73 shows `scripts/artifact.py new --type bug --title "..." --steps "..." --fix "..." --affects "a.py, b.py" --points 3`, and help/bug.md:27-28 shows `artifact.py new --type bug --title "Player falls through floor"` with `--steps` and `--fix` and the comment "steps + fix are required", neither with `--summary`. Executed in detached worktrees with the test fixture project: that SKILL.md command shape exits 0 and creates BG0001 at 39cee5a6a, and at 0d7577554 exits 2 with "refused: a bug needs its summary, its steps to reproduce and its proposed fix". The repair swept the agent template and the test modules but not these two docs, which sit outside the widened Affects

## Steps to Reproduce

1. Read the round 2 REJECT of BG1969 in the verdict ledger.

## Proposed Fix

Fix each finding above, then deliver BG1969 again in a later run.

## Acceptance Criteria

- [ ] **AC1** The round 2 REJECT finding no longer holds: BLOCKING: [regression] Making `summary` a required bug field at the command (artifact.py:1697, `BUG_BODY_FIELDS = ("summary", "steps", "fix")`) leaves two shipped docs teaching a bug command the tool now refuses, the defect class AC3 closes for the agent template: SKILL.md:73 shows `scripts/artifact.py new --type bug --title "..." --steps "..." --fix "..." --affects "a.py, b.py" --points 3`, and help/bug.md:27-28 shows `artifact.py new --type bug --title "Player falls through floor"` with `--steps` and `--fix` and the comment "steps + fix are required", neither with `--summary`. Executed in detached worktrees with the test fixture project: that SKILL.md command shape exits 0 and creates BG0001 at 39cee5a6a, and at 0d7577554 exits 2 with "refused: a bug needs its summary, its steps to reproduce and its proposed fix". The repair swept the agent template and the test modules but not these two docs, which sit outside the widened Affects
  - **Verify:** manual - the independent review of the redelivery re-checks this finding
- [ ] **AC2** BG1969 AC1 still passes: Given a batch spec with a bug item whose steps or fix is absent or whitespace only, when `artifact.py batch --type bug` runs (with or without `--dry-run`), then it refuses, names the item and the missing field, and writes nothing: no bug file, no index row and no id reserved
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_artifact.py::BugBodyFieldsTests::test_batch_refuses_a_bug_item_without_steps_or_fix
- [ ] **AC3** BG1969 AC2 still passes: Given an Issue decomposed by triage into bugs, when the bugs are minted, or previewed by a triage dry run, then no bug body holds a `{{steps}}` or `{{fix}}` placeholder that validate reports
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_issue_triage.py::TriageBugBodyTests::test_a_decomposed_bug_carries_no_steps_or_fix_placeholder
- [ ] **AC4** BG1969 AC3 still passes: Given the shipped templates/agent-instructions.md, when its artifact.py example for a bug is read, then it passes steps and fix (or a fields file) so the command it teaches is one the tool accepts
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_artifact.py::BugBodyFieldsTests::test_the_agent_template_shows_steps_and_fix_for_a_bug
- [ ] **AC5** BG1969 AC4 still passes: Given `artifact.py new` for a story with no steps or fix, when it runs, then it succeeds, and removing the `args.type == "bug"` condition fails this test directly
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_artifact.py::BugBodyFieldsTests::test_a_non_bug_new_without_steps_or_fix_is_accepted

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-14 | sdlc-studio | Filed |
| 2026-12-14 | sdlc-studio | Answered by BG1969's round-3 review (D0723): the QA seat that rejected round 2 approved 763ba1ad2, closing this carry's one finding (SKILL.md and help/bug.md now pass `--summary`, pinned by `BugBodyFieldsTests::test_every_shipped_bug_example_passes_summary_steps_and_fix`). AC2 to AC5 are BG1969's own criteria, which pass. Moved to Fixed with BG1969. |
