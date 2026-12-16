# CR-0786: Decide how close --dry-run previews what the real close carries to the report

> **Status:** Complete
> **Created:** 2026-12-13
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Affects:** .claude/skills/sdlc-studio/scripts/sprint.py, .claude/skills/sdlc-studio/scripts/tests/test_close_dry_run_nonblocking.py
> **Priority:** Medium
> **Type:** behaviour
> **Decomposed-into:** BG1945
> **Decision:** D0734

## Summary

BG1945 found that `sprint close --dry-run` and `sprint close` disagree. The close carries every failing chain step to the report and exits 0, but the dry run previews each failing step other than reconcile and validate as STOP and exits 1. A failing gate lane and blocking pre-flight rows diverge the same way. That divergence was specified as intended by a shipped story, so changing it is a behaviour decision, not a bug fix (D0715). This CR decides the rule: should the preview mirror the close's carry rule step by step, or should the close stop where the preview does, and how each of the chain steps, the failing gate lane and the blocking pre-flight rows previews. Raised from BG1945, which is carried until this CR is decided.

## Acceptance Criteria

- [ ] The decided rule names how each failing chain step, a failing gate lane and each blocking pre-flight row previews in `close --dry-run`, and the dry run and the close agree on every one
  - **Verify:** manual the CR's decision lists the three kinds and the shipped story's criteria are revised to match
- [ ] BG1945 is closed against the decision, as fixed by it or superseded by it
  - **Verify:** manual BG1945's status and revision row name this CR

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-13 | sdlc-studio | Created via `new` (deterministic) |
| 2026-12-16 | orchestrator | Ruled by Darren Benson on the decision card: dry run mirrors the close, recorded as D0734; BG1945 fixes against it |
| 2026-12-16 | orchestrator | Complete: decided as D0734 (three kinds listed), US0555's criteria revised in fbcf37399, BG1945 Fixed against it on its round-2 APPROVE |
