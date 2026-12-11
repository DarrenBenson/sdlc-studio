# BG1901: `sprint_report`: usd['`harness_rule`'] holds the harness-billing mark while the `harness_rule` parameter beside it is the older wording rule, and the BG1319 changelog omits that a mixed-harness run keeps the old pricing

> **Status:** Fixed
> **Created:** 2026-12-11
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Affects:** .claude/skills/sdlc-studio/scripts/sprint_report.py,.claude/skills/sdlc-studio/scripts/tests/test_report_usd.py,.claude/skills/sdlc-studio/reference-sprint.md,changelog.d/BG1901.md
> **Severity:** Low
> **Points:** 1

## Summary

BG1319's round-two review (RUN-01M9G9F2) found two gaps. In `sprint_report.py` the usd dict's `harness_rule` key carries the new `HARNESS_BILLING_RULE` mark while the `harness_rule` parameter of the same functions is the older `HARNESS_RULE` wording mark; the code is correct but the shared name invites a miswire. And changelog.d/BG1319.md does not say that a run's Dollar cost row keeps the per-block pricing when two harnesses read the run or a delegated record is untagged and not a lane run (`_sole` does this by design).

## Steps to Reproduce

1. Read sprint_report.py where usd['harness_rule'] is set and where a harness_rule parameter is read. 2. Read changelog.d/BG1319.md.

## Proposed Fix

Rename the usd key to `harness_billing_rule` (and its readers), and add the mixed-harness caveat to the user-facing reference text that describes the Dollar cost row (the BG1319 fragment is already folded, so state it where the row is documented).

## Acceptance Criteria

- [ ] **AC1** The usd dict names the harness-billing mark by a key distinct from the wording rule's parameter
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_report_usd.py::HarnessBillingKeyNameTests
  - **Verified:** yes (2026-12-11)
- [ ] **AC2** The documentation of the Dollar cost row says a mixed-harness or untagged delegated run keeps the per-block pricing
  - **Verify:** manual read the Dollar cost row's documentation for the mixed-harness caveat

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-11 | sdlc-studio | Created via `new` (deterministic) |
