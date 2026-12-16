# BG1977: Paperwork left stale by the sweep: PRD annex row, EP0387 link title, BG0646 AC1 wording, BG1930 AC2 stamp, and two unpinned annex and changelog paths

> **Status:** Fixed
> **Severity:** Low
> **Points:** 2
> **Affects:** sdlc-studio/epics/EP0387-v6-5-1-a-review-round-is-paid.md, sdlc-studio/bugs/BG0646-status-py-takes-113-seconds-on-this-corpus.md, sdlc-studio/bugs/BG1930-no-production-caller-passes-built-checklist-to-build.md, .claude/skills/sdlc-studio/reference-evidence-schema.md, .claude/skills/sdlc-studio/scripts/tests/test_sprint_report.py
> **Created:** 2026-12-14
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01M9RZ6R - raised during the run, 2026-12-14T06:58:34Z

## Summary

Items from BG1961's and BG1963's reviews, each confirmed on current main. ~~(1) sdlc-studio/prd.md's Feature Inventory row cites annex version 1.5, but the newest Revision History row (~line 899) still says 1.4; no row records 1.5.~~ Struck (BG1992): already met when filed; the annex 1.5 row predates the bug, added at prd.md line 900 by 0a06f8399, an ancestor of 5083d3333, the commit that filed it. (2) EP0387 links US1358 under its old title ("...second seat is owed at round one only...") while the story's heading now reads "...repair is re-reviewed by every seat, since an approval given before a REJECT no longer counts". (3) BG0646 AC1 still promises the `Run:` headline within 3 s, a time bound BG1963 replaced with an open-count bound. (4) BG1930 AC2 keeps `Verified: yes (2026-12-13)` under a Verify line BG1961 rewrote on 2026-12-14. (5) The `mixed_harness_dollars` row's meaning sentence in reference-evidence-schema.md is not read by any test. (6) `test_the_bg1887_fragment_states_what_the_callers_do` falls back to CHANGELOG.md when the fragment is folded, and that branch is never run.

## Steps to Reproduce

1. ~~Read the last Revision History row of sdlc-studio/prd.md and the Evidence annex row.~~ Struck with item (1).
2. Read the US1358 link in the EP0387 epic file and the US1358 heading.
3. Read BG0646 AC1 and BG1930 AC2.
4. Grep the test suites for `mixed_harness_dollars`: no test reads the meaning sentence.
5. Read the fragment test in test_sprint_report.py: the CHANGELOG branch runs only when changelog.d/BG1887.md is absent.

## Proposed Fix

~~Add a PRD Revision History row for annex 1.5;~~ (struck with item 1, already present) retitle the EP0387 link (reconcile or retitle); reword BG0646 AC1 to the open-count bound with a Revision History row; re-run BG1930 AC2's Verify so the stamp postdates the line; add a test that the annex row states the mark's meaning; add a case that runs the fragment test against a temporary CHANGELOG with the fragment absent.

## Acceptance Criteria

- [x] **AC1** ~~Given the PRD, when its Revision History is read, then a row records the evidence annex at version 1.5~~ Struck (BG1992) as already met: the annex 1.5 row predates the bug (0a06f8399, before 5083d3333 filed it)
  - **Verify:** manual read sdlc-studio/prd.md: a Revision History row records the annex at version 1.5
- [ ] **AC2** Given EP0387, when its story list is read, then the US1358 link carries the story's current title
  - **Verify:** manual read the EP0387 epic file: its US1358 link text matches US1358's current heading
- [ ] **AC3** Given BG0646, when AC1 is read, then it states the open-count bound and no 3 s bound
  - **Verify:** manual read BG0646 AC1: it states the open-count bound BG1963 adopted, not a 3 s bound
- [ ] **AC4** Given BG1930, when AC2 is read, then its Verified stamp is not older than its Verify line
  - **Verify:** manual read BG1930 AC2: its Verified date is on or after the date its Verify line was last changed
- [ ] **AC5** Given reference-evidence-schema.md, when the `mixed_harness_dollars` row's meaning sentence is changed, then a test fails
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint_report.py::MixedHarnessDollarMarkTests::test_the_annex_states_what_mixed_harness_dollars_means
  - **Verified:** yes (2026-12-16)
- [ ] **AC6** Given the BG1887 fragment absent and a CHANGELOG line ending `(BG1887).`, when the fragment test runs, then it reads the CHANGELOG line and passes, and fails if that line no longer states what the callers do
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint_report.py::BuildCallersChecklistFallbackTests::test_the_bg1887_entry_is_read_from_the_changelog_once_folded
  - **Verified:** yes (2026-12-16)

## Impact

Records that contradict the code or each other, and two paths that can break unseen. Low.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-14 | sdlc-studio | Filed |
| 2026-12-16 | Dani Okafor (BG1992) | Item (1) and AC1 struck as already met: the PRD Revision History row recording the annex at 1.5 was added by 0a06f8399, an ancestor of 5083d3333, which filed this bug; sdlc-studio/prd.md leaves Affects, since no remaining item touches it; items (2) to (6) stand |
