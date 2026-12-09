# BG1851: close --dry-run predicts refusals the real close does not make: a whole-workspace validate and reconcile drift

> **Status:** Open
> **Severity:** Low
> **Points:** 2
> **Affects:** .claude/skills/sdlc-studio/scripts/sprint.py, .claude/skills/sdlc-studio/scripts/tests/test_close_dry_run_nonblocking.py, .claude/skills/sdlc-studio/scripts/tests/test_sprint.py
> **Created:** 2026-12-09
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01M9BZ3M - raised during the run, 2026-12-09T02:07:55Z

## Summary

The five-leg review's fresh-consumer smoke test ran `close --dry-run`, which printed STOP gate: validate: 3 validation error(s) (no diff to scope to) and STOP reconcile: epic-status-stale, ending '2 refusal(s)'. The real close exited 0 with '[8/10] gate: ok' and '[9/10] reconcile: 1 known issue(s), carried to the report'. The preview scopes validate to the whole workspace where the real gate scopes to the diff, and reports reconcile drift as a refusal where the real step carries it. BG1827 fixed the same gap for checklist rows only.

## Steps to Reproduce

1. In a fresh project with one delivered unit and a stale epic status, run `sprint.py close --dry-run`, then `sprint.py close`.
2. The preview counts two refusals; the close refuses neither.

## Proposed Fix

Carry reconcile drift in `close_dry_run` as the real step does (status carried), and scope the validate preview as the real gate does.

## Acceptance Criteria

- [ ] **AC1** close --dry-run counts a refusal only where the real close refuses: reconcile drift it carries is shown carried, and validate is scoped as the real gate scopes it

## Impact

An operator is sent to clear things the close never asks for.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-09 | sdlc-studio | Filed |
