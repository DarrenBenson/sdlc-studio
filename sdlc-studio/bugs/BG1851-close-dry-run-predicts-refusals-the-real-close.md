# BG1851: close --dry-run predicts refusals the real close does not make: a whole-workspace validate and reconcile drift

> **Status:** Fixed
> **Severity:** Low
> **Points:** 3
> **Affects:** .claude/skills/sdlc-studio/scripts/sprint.py, .claude/skills/sdlc-studio/scripts/gate.py, .claude/skills/sdlc-studio/scripts/tests/test_close_dry_run_nonblocking.py, changelog.d/BG1851.md, .claude/skills/sdlc-studio/scripts/tests/test_close_dry_run_uncut.py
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

- [ ] **AC1** When `_close_reconcile` reports drift, `close --dry-run` shows the reconcile step as carried to the report (the `note` icon, not `STOP`) and does not count it among its refusals, as `close` carries it as a known issue
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_close_dry_run_nonblocking.py::DryRunAgreesWithCloseOnReconcileAndValidateTests::test_reconcile_drift_is_previewed_as_carried_not_refused
  - **Verified:** yes (2026-12-11)
- [ ] **AC2** On a clean tree whose only validation errors lie in artefacts the real close's gate does not judge, `close --dry-run` prints no `STOP gate: validate` refusal and reaches the same validate verdict as the close's gate step
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_close_dry_run_nonblocking.py::DryRunAgreesWithCloseOnReconcileAndValidateTests::test_validate_preview_is_scoped_as_the_real_gate_scopes_it
  - **Verified:** yes (2026-12-11)

## Impact

An operator is sent to clear things the close never asks for.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-09 | sdlc-studio | Filed |
| 2026-12-10 | orchestrator | Groomed: criteria with Verify lines |
