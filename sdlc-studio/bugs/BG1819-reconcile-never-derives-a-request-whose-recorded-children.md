# BG1819: reconcile never derives a request whose recorded children are all resolved unless the project enforces the two-backlog workflow

> **Status:** Open
> **Severity:** Low
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/scripts/reconcile.py, .claude/skills/sdlc-studio/scripts/tests/test_close_reconcile_blocked.py, .claude/skills/sdlc-studio/scripts/tests/test_reconcile.py
> **Evidence:** reconcile.py `detect_all`, the `two_backlog_enforced` block; read-only run against a consuming project, 2026-12-06: two CRs at inbox with Done children, detect 0, the direct sweep names both
> **Created:** 2026-12-06
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** none open - raised outside a delivery batch, 2026-12-06T11:22:00Z

## Summary

reconcile.py `detect_all` runs `derivable_request_drift` only inside `if sdlc_md.two_backlog_enforced(repo_root)`, beside `undecomposed_drift`. The undecomposed check belongs there, since it is a workflow rule. The derivation is not: it fires only on `Decomposed-into` links a project chose to write, as the always-on link-asymmetry check does. In a project that does not enforce the workflow, a CR whose child epic and stories are all Done stays at its open status, and detect reports no drift.

## Steps to Reproduce

In a consuming project that does not enforce two backlogs, take a CR at `inbox` whose `Decomposed-into` names an epic and stories that are all Done. `reconcile.py detect` reports 0 drift; `reconcile.derivable_request_drift(root)` called directly names the CR.

## Proposed Fix

Run `derivable_request_drift` on every full sweep, outside the two-backlog guard, and leave `undecomposed_drift` inside it.

## Acceptance Criteria

- [ ] **AC1** Given a project that does not enforce two backlogs and a CR whose recorded children are all resolved, when `reconcile.py detect` runs, then it reports the CR as request-derivable
- [ ] **AC2** Given the same project and a CR with no children, when detect runs, then it reports no undecomposed drift

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-06 | sdlc-studio | Filed |
| 2026-12-06 | audit ruling | Scheduled under D0696: fixed in the fast-CI sprint's bug lane and shipped in v6.6.1 at that sprint's close. |
