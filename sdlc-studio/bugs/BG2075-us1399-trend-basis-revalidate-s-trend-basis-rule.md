# BG2075: US1399 trend basis: revalidate's `trend_basis_rule` line, `page_cost_marks`' value check and the annex's `yield_basis` row are unpinned or wrong

> **Status:** Fixed
> **Severity:** Low
> **Points:** 2
> **Affects:** .claude/skills/sdlc-studio/scripts/sprint_report.py, .claude/skills/sdlc-studio/scripts/tests/test_report_trend_basis.py, .claude/skills/sdlc-studio/reference-evidence-schema.md, .claude/skills/sdlc-studio/scripts/tests/test_sprint_report.py, changelog.d/BG2075.md
> **Origin:** gap (US1399)
> **Evidence:** QA findings of sprint run RUN-01M9ZQN0 (non-blocking), each read against the code before filing
> **Created:** 2026-12-16
> **Created-by:** sdlc-studio file
> **Raised-by:** Claude Opus 5.5; agent; run 2 of D0732
> **Raised-in-batch:** RUN-01M9ZQN0 - raised during the run, 2026-12-16T22:06:41Z

## Summary

`sprint_report.revalidate` passes `trend_basis_rule` (`sprint_report.py`:8021) but no test fails without it, though an older signed page fails revalidation. `page_cost_marks` (:5888) compares each mark to its stated value and no test files a mark at another value. The AC1 docstring of `test_report_trend_basis.py`:73 claims an 'ordered tuples' mutant, but `page_cost_marks` always returns `COST_BASIS_MARKS` order and `basis_mark` compares sets, so it cannot change the result. The annex row for `yield_basis` (reference-evidence-schema.md:332) says '-' on the first row, but a markless first row reads `UNRECORDED_BASIS` (a markless page wins), and quotes 'unrecorded basis' where the page writes 'unrecorded basis: filed before any cost rule mark, figure as filed'.

## Reach

- `.claude/skills/sdlc-studio/scripts/sprint_report.py`::revalidate
- `.claude/skills/sdlc-studio/scripts/sprint_report.py`::`page_cost_marks`
- `.claude/skills/sdlc-studio/scripts/sprint_report.py`::`basis_mark`
- .claude/skills/sdlc-studio/reference-evidence-schema.md `yield_basis`

## Steps to Reproduce

1. Remove the trend_basis_rule line at :8021: test_report_trend_basis still passes.
2. File a page with a mark at an unstated value: no test.
3. Read the annex row at :332 against UNRECORDED_BASIS (:6257).

## Proposed Fix

Add a revalidate test over a page signed with and without the mark, a wrong-valued mark test, drop the ordered-tuples mutant from the docstring, and correct the annex row for the first-row rule and the full cell text.

## Acceptance Criteria

- [ ] **AC1 (invariant)** The annex states the `yield_basis` cell exactly as the page writes it, and every mutant the trend-basis tests name is caught.
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_report_trend_basis.py::TrendBasisTests
  - **Verified:** yes (2026-12-17)
- [ ] **AC2** Given a signed page filed with and without the `trend_basis` mark, when revalidate runs, then each revalidates and removing the rule line fails
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_report_trend_basis.py::TrendBasisTests::test_revalidate_reads_the_trend_basis_mark
  - **Verified:** yes (2026-12-17)
- [ ] **AC3** Given a mark at a value other than its stated one, when the trend is built, then it is not counted
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_report_trend_basis.py::TrendBasisTests::test_a_wrong_valued_mark_is_not_counted
  - **Verified:** yes (2026-12-17)
- [ ] **AC4** Given the annex row, when read, then it says an unrecorded basis wins on the first row and gives the full cell text
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_report_trend_basis.py::TrendBasisTests::test_the_annex_states_the_cell_as_written
  - **Verified:** yes (2026-12-17)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-16 | Claude Opus 5.5 | Filed |
