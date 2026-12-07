# BG1815: sprint sign refuses every run closed before 6.6.0: the seal check re-derives the new `roles_models` figure onto a page filed without it

> **Status:** Fixed
> **Severity:** High
> **Points:** 2
> **Affects:** .claude/skills/sdlc-studio/scripts/sprint_report.py, .claude/skills/sdlc-studio/scripts/tests/test_report_roles_models_filed_basis.py, changelog.d/BG1815.md
> **Escaped:** yes
> **Shipped-in:** v6.6.0
> **Escaped-via:** US1371
> **Created:** 2026-12-06
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** none open - raised outside a delivery batch, 2026-12-06T10:51:46Z

## Summary

US1371 (b73995900, shipped in 6.6.0) added the `roles_models` figure to the `cost_roles` section. The renderer knows a page filed before the figure existed carries none (`roles_models_present`, `sprint_report.py`:6499), but the re-derivation `sprint_report.revalidate` runs, and sprint sign checks before it seals (`_page_no_longer_matches`), always emits `roles_models`: 'not available - the closing reading predates the split by model'. Every other figure added after a page was filed is gated on the filed basis (`cache_trend_rule`, `review_yield_rule`, `release_cfr_rule`, `solution_review_rule`); `roles_models` is not. So a run closed under 6.5.x and signed after upgrading to 6.6.0 is refused, and since the run is archived the page cannot be re-filed. Found on 2026-12-06 signing, under 6.6.0, a consuming project's run whose report was filed on 2026-12-01 under 6.5.0.

## Steps to Reproduce

In a project upgraded from 6.5.x to 6.6.0, with a closed, unsigned run whose report was filed under 6.5.x: sprint.py sign --report RPTnnnn --principal <operator>. Output: 'sign REFUSED: RPTnnnn no longer matches what it re-derives to, so it is not sealed - roles_models filed None, now 'not available - the closing reading predates the split by model'. To re-file it, a page re-files only while its run is live, and this run is archived'.

## Proposed Fix

Gate `roles_models` in the re-derivation on the filed basis, as the other late figures are: a page whose `cost_roles` section has no `roles_models` re-derives without it, so the digest matches and the page seals; a page filed with it still compares it figure for figure. Gate on what the filed page carries, never on whether the closing reading has the split: a page filed under 6.6.0 from a reading that predates the split carries the `not available` figure and must still compare it.

## Root Cause

US1371 added `roles_models` as a new figure inside the existing `cost_roles` section. Every earlier late addition to the page was a whole section, and `revalidate` gates each on whether the filed page carries that section (`_section_of(basis, ...)`); there is no per-figure gate, so the new figure went in ungated. The unit knew older pages lack the figure: it added the renderer's `roles_models_present` flag so they still render. Its tests (`test_cost_anatomy_roles_by_model.py`) build fresh pages only and never revalidate or sign a page filed before the figure. The review's evidence that older pages were unaffected was RPT0048 revalidating VALID, but RPT0048 is signed, and a signed page's `cost_roles` is replayed from the signed page (`_page_readings`), never re-derived; only an unsigned page, the one `sprint sign` checks before sealing, re-derives it. A revalidation test of an unsigned page filed without the figure, as `test_report_cache_read_trend.py` has for its own section, would have caught it.

## Acceptance Criteria

- [ ] **AC1** A report filed with no `roles_models` figure revalidates as valid (no change named) and sprint sign seals it
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_report_roles_models_filed_basis.py::RolesModelsFiledBasisTests::test_ac1_a_page_filed_without_roles_models_revalidates_and_seals
  - **Verified:** yes (2026-12-07)
- [ ] **AC2** A report filed with `roles_models` still has that figure compared, so an edited `roles_models` is refused
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_report_roles_models_filed_basis.py::RolesModelsFiledBasisTests::test_ac2_control_a_page_filed_with_roles_models_still_compares_it
  - **Verified:** yes (2026-12-07)

## Impact

No run closed under 6.5.x can be signed after a project upgrades to 6.6.0, and there is no honest workaround: editing the page is caught as an edit, and signing with the 6.5.x scripts leaves a page 6.6.0's check calls invalid. A consuming project's run is held unsigned, and with it that project's push.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-06 | sdlc-studio | Filed |
| 2026-12-06 | audit ruling | Scheduled under D0696: fixed in the fast-CI sprint's bug lane and shipped in v6.6.1 at that sprint's close. |
| 2026-12-06 | design pass | Groomed: Verify lines for AC1-AC2, replacing the manual placeholders; Root Cause written from b73995900 and the US1371 review row; Affects takes a new focused test module in place of the 5,363-line test_sprint_report.py, which the fix does not need, and adds changelog.d/BG1815.md; Points kept at 2. Confirmed at HEAD: a page filed without the figure from a pre-split reading revalidates INVALID, naming cost_roles.roles_models filed None. |
