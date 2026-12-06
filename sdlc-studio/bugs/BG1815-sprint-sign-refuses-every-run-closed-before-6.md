# BG1815: sprint sign refuses every run closed before 6.6.0: the seal check re-derives the new `roles_models` figure onto a page filed without it

> **Status:** Open
> **Severity:** High
> **Points:** 2
> **Affects:** .claude/skills/sdlc-studio/scripts/sprint_report.py, .claude/skills/sdlc-studio/scripts/tests/test_sprint_report.py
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

Gate `roles_models` in the re-derivation on the filed basis, as the other late figures are: a page whose `cost_roles` section has no `roles_models` re-derives without it, so the digest matches and the page seals; a page filed with it still compares it figure for figure.

## Root Cause

_Not yet written: why this defect got through the review of the unit that shipped it, and what would have caught it._

## Acceptance Criteria

- [ ] **AC1** A report filed with no `roles_models` figure revalidates as valid (no change named) and sprint sign seals it
  - **Verify:** manual: in a consuming project upgraded from 6.5.x, sprint.py sign on a closed, unsigned run whose report was filed under 6.5.x seals that report instead of refusing on roles_models (replace with the regression test the fix adds)
- [ ] **AC2** A report filed with `roles_models` still has that figure compared, so an edited `roles_models` is refused
  - **Verify:** manual: a signed page filed with roles_models whose figure is edited by hand is still refused by sprint_report check (replace with the regression test the fix adds)

## Impact

No run closed under 6.5.x can be signed after a project upgrades to 6.6.0, and there is no honest workaround: editing the page is caught as an edit, and signing with the 6.5.x scripts leaves a page 6.6.0's check calls invalid. A consuming project's run is held unsigned, and with it that project's push.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-06 | sdlc-studio | Filed |
| 2026-12-06 | audit ruling | Scheduled under D0696: fixed in the fast-CI sprint's bug lane and shipped in v6.6.1 at that sprint's close. |
