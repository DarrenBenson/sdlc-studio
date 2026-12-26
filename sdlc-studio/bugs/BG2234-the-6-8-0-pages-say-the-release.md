# BG2234: The 6.8.0 pages say the release gate runs only what the changes reach, which is untrue for most projects

> **Status:** Fixed
> **Severity:** Low
> **Points:** 1
> **Affects:** docs/release-notes-v6.8.0.md, docs/existing-users.md, CHANGELOG.md, tools/tests/test_lean_upgrade_page_docs.py, changelog.d/BG2234.md
> **Origin:** regression (US1468)
> **Escaped:** yes
> **Shipped-in:** v6.8.0
> **Escaped-via:** US1468
> **Evidence:** BG2228 and BG2229, run against tag v6.8.0 on 2026-12-25
> **Distinct-from:** BG2228, BG2229, BG2232
> **Created:** 2026-12-26
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** none open - raised outside a delivery batch, 2026-12-26T01:41:05Z

## Summary

The 6.8.0 notes (the opening sentence and the changed-only entry), the upgrade page's 6.7.0 to 6.8.0 list and the changelog's US1468 entry say that `gate.py --release` runs only the criteria the changed files reach. In 6.8.0 that holds only for a story whose every criterion is one bare pytest line and whose test files sit directly in `tools/tests` or the skill's own `scripts/tests`. Any other Python layout, and every vitest, jest or Playwright project, runs everything (BG2228). The same pages say a criterion red only under load is run again alone, which in 6.8.0 holds only for a bare pytest line (BG2229).

## Reach

- docs/release-notes-v6.8.0.md
- docs/existing-users.md
- CHANGELOG.md

## Steps to Reproduce

Read lines 3 to 5 and 50 to 57 of `docs/release-notes-v6.8.0.md`, line 60 of `docs/existing-users.md` and the US1468 and US1470 entries of `CHANGELOG.md`, and compare them with BG2228 and BG2229.

## Proposed Fix

Say in each page what 6.8.0 does: which stories it leaves out, that every other story runs, and that only a bare pytest line is retried or taken from CI. Keep the correction true of 6.8.0 whatever a later release does.

## Root Cause

US1468's saving was measured on this repository and on small fixtures built for it. The release pages then stated it for every project. Nobody ran the gate over a TypeScript project or an ordinary Python layout before the pages were written. One run in each, as BG2228 now has, would have shown the limit.

## Acceptance Criteria

- [ ] **AC1 (invariant)** Each page that describes the 6.8.0 changed-only release gate says which stories 6.8.0 leaves out and that every other story runs, and none says without that limit that the gate runs only what the changes reach
  - **Verify:** pytest tools/tests/test_lean_upgrade_page_docs.py::ChangedOnlyClaimTests::test_each_page_states_what_6_8_0_leaves_out
  - **Verified:** yes (2026-12-26)
- [ ] **AC2** Each page that says a red criterion is run again alone, or taken from CI, says that 6.8.0 does so for bare pytest lines only
  - **Verify:** pytest tools/tests/test_lean_upgrade_page_docs.py::ChangedOnlyClaimTests::test_each_page_limits_the_retry_and_ci_reuse_to_bare_pytest_lines
  - **Verified:** yes (2026-12-26)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-26 | sdlc-studio | Filed |
| 2026-12-26 | Claude (v6.9 run 1) | Groomed for the run: criteria given their tests, and the files it touches named |
