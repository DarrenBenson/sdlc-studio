# BG1819: reconcile never derives a request whose recorded children are all resolved unless the project enforces the two-backlog workflow

> **Status:** Fixed
> **Severity:** Low
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/scripts/reconcile.py, .claude/skills/sdlc-studio/scripts/tests/test_reconcile_request_derivation_unenforced.py, .claude/skills/sdlc-studio/reference-config.md, changelog.d/BG1819.md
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

**Ruled at plan (D0697): keep CR0364's contract and make the finished request visible.** The guard is deliberate: CR0364's criterion leaves an unenforced project closing requests by assertion, three tests in `test_reconcile.py::DerivableRequestDriftTests` pin it, and reference-config.md documents it. Moving the detector alone would also turn the blocking reconcile lane red in every unenforced project, because both `cmd_apply` guards stay. So in a project that does not enforce two backlogs, `reconcile.py detect` prints an advisory naming each request whose recorded children are all resolved, with the command that closes it, and counts no drift; `apply` leaves the request as it is. An enforced project is unchanged. The three CR0364 tests stay green as they are.

## Acceptance Criteria

- [ ] **AC1** Given a project that does not enforce two backlogs and a CR whose recorded children are all resolved, when `reconcile.py detect` runs, then it prints an advisory naming the CR and the command that closes it, reports no drift, and `reconcile.py apply` leaves the CR at its status. Fails on: HEAD, where detect says nothing about the finished CR
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_reconcile_request_derivation_unenforced.py::UnenforcedRequestDerivationTests::test_ac1_unenforced_detect_advises_a_resolved_cr_without_drift
  - **Verified:** yes (2026-12-08)
- [ ] **AC2** Given the same project and a CR with no children, when detect runs, then it reports no undecomposed drift
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_reconcile_request_derivation_unenforced.py::UnenforcedRequestDerivationTests::test_ac2_control_unenforced_detect_reports_no_undecomposed_drift
  - **Verified:** yes (2026-12-08)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-06 | sdlc-studio | Filed |
| 2026-12-06 | audit ruling | Scheduled under D0696: fixed in the fast-CI sprint's bug lane and shipped in v6.6.1 at that sprint's close. |
| 2026-12-06 | design pass | Groomed: Verify lines for AC1-AC2, in a new focused module; AC2 is the control and passes at HEAD. AC1 extended to `apply`, since detect alone leaves the blocking lane red. Flagged for a ruling: the guard is CR0364's stated criterion, pinned by three tests and documented in reference-config.md (see Proposed Fix). Affects: test_close_reconcile_blocked.py dropped (no named test lives there); test_reconcile.py kept, because its three pinned tests must change if the fix goes ahead; reference-config.md and changelog.d/BG1819.md added. Points 1 -> 2: two apply guards, three rewritten tests and a config page beside the detector. Confirmed at HEAD: the first two pinned tests pass, so detect and apply leave a resolved CR alone in an unenforced project. |
| 2026-12-06 | plan ruling | D0697: keep CR0364's contract; AC1 is an advisory in an unenforced project, not drift or a derivation; Points back to 1 and test_reconcile.py dropped from Affects, since CR0364's pinned tests no longer change |
