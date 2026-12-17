# BG2092: The TRD and TSD lag the v6.7 delta: a shipped dollar ceiling is listed as not built

> **Status:** Fixed
> **Severity:** Low
> **Points:** 3
> **Affects:** sdlc-studio/trd.md,sdlc-studio/tsd.md,tools/test-noise-baseline.json, tools/tests/test_lean_specs_v65.py, changelog.d/BG2092.md
> **Origin:** gap (v6.7 runs 1-3)
> **Evidence:** sdlc-studio/reviews/RV0033 TRD and TSD legs
> **Created:** 2026-12-17
> **Created-by:** sdlc-studio file
> **Raised-by:** Claude (RV0033 five-leg review); agent; v1
> **Raised-in-batch:** RUN-01MA0PHX - raised during the run, 2026-12-17T12:59:37Z

## Summary

RV0033 TRD-1 to TRD-8 and TSD-1, TSD-4, TSD-5: trd.md section 13 and ADR-015 say a dollar spend ceiling is not built and the appetite is counted in tokens, but US1396-US1398 shipped it; run-state fields (`appetite.spend_usd`, `blocked_units`), the lane QUESTION hold, validate's first-commit shape rule, `repo_map` blast, the dashboard and start, and the report's new marks and rows have no TRD home; version and Last Updated are stale. tsd.md records none of the markdown-it differential tests or their node dependency; the noise baseline holds an orphan `test_handoff_line` entry; the census head sits at line 40 of the 40-line head BG1972 pinned.

## Reach

- sdlc-studio/trd.md
- sdlc-studio/tsd.md
- tools/test-noise-baseline.json

## Steps to Reproduce

Read trd.md and tsd.md beside the delta (RV0033 TRD and TSD legs).

## Proposed Fix

Rewrite ADR-015's consequence and section 13 for the dollar axis, add the missing rows, bump version and revision history; add the differential tests and their dependency to tsd.md; drop the orphan noise entry; widen or restructure the census head before it overflows.

## Acceptance Criteria

- [ ] **AC1 (invariant)** The TRD and TSD describe every tracked record, gate lane and test mechanism the release ships, and claim none it does not.
  - **Verify:** manual - read trd.md and tsd.md beside the v6.7 delta (RV0033 TRD and TSD legs)
- [ ] **AC2** The behaviour described is corrected: RV0033 TRD-1 to TRD-8 and TSD-1, TSD-4, TSD-5: trd.md section 13 and ADR-015 say a dollar spend ceiling is not built and the appetite is counted in tokens, but...
  - **Verify:** manual - the independent review reads trd.md and tsd.md beside the v6.7 delta and checks each added row
- [ ] **AC3** Following the recorded steps no longer reproduces the defect: Read trd.md and tsd.md beside the delta (RV0033 TRD and TSD legs).
  - **Verify:** manual - the independent review reads trd.md and tsd.md beside the v6.7 delta and checks each added row
- [ ] **AC4** The proposed fix lands, pinned by a test: Rewrite ADR-015's consequence and section 13 for the dollar axis, add the missing rows, bump version and revision history; add the differential tests and their...
  - **Verify:** manual - the independent review reads trd.md and tsd.md beside the v6.7 delta and checks each added row

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-17 | Claude (RV0033 five-leg review) | Filed |
