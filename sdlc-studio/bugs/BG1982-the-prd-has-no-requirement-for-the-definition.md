# BG1982: The PRD has no requirement for the Definition of Ready at transition, the forced Done reopen or the spend-correction ledger, and its transcripts default is stale

> **Status:** Fixed
> **Severity:** Low
> **Points:** 1
> **Affects:** sdlc-studio/prd.md, .claude/skills/sdlc-studio/reference-decisions.md
> **Evidence:** RV0031 PRD-1, PRD-4
> **Created:** 2026-12-14
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** none open - raised outside a delivery batch, 2026-12-14T22:24:33Z

## Summary

sdlc-studio/prd.md describes the Definition of Ready only as `sprint plan`'s breakdown gate (prd.md:285) and carries no row or criterion for three user-facing 6.6.2 behaviours: `transition.py` asking the Definition of Ready at Ready and at Done (BG1679, BG1912, BG1956), a Done story reopening only on `--force` and recording `Forced-override` (BG1967), and the `sprint.py spend-correction record/show` ledger (US1438, EP0394). Its `SDLC_STUDIO_TRANSCRIPTS` row (prd.md:691) gives the default as the harness's per-project folder, but since BG1904 the meter with the variable unset also searches other folders of the store for a live session working under the repository. reference-decisions.md:362-365 likewise says the story DoR is read only by `sprint plan` grooming.

## Steps to Reproduce

1. `grep -n "spend-correction\|Forced-override\|Definition of Ready" sdlc-studio/prd.md` returns nothing.
2. Read prd.md:691, the `SDLC_STUDIO_TRANSCRIPTS` row, against the transcript search added by BG1904.
3. Read .claude/skills/sdlc-studio/reference-decisions.md:362-365.

## Proposed Fix

Add a Breakdown gate or transition sentence for the DoR asked at Ready and at Done and for the `--force` reopen with its `Forced-override` record; add a Feature Inventory row for the spend-correction ledger; reword the transcripts default to the repository's folder plus any folder of the store whose session works under the repository; scope the reference-decisions.md sentence to name the transition gate too; add a PRD Revision History row.

## Acceptance Criteria

- [ ] **AC1** Given the PRD, when it is read, then it states the Definition of Ready asked at Ready and at Done, the Done reopen needing `--force` with its `Forced-override` record, and a Feature Inventory row for the spend-correction ledger
  - **Verify:** manual read sdlc-studio/prd.md: DoR at Ready and Done, the --force reopen with Forced-override, and a spend-correction Feature Inventory row are present
- [ ] **AC2** Given the PRD's `SDLC_STUDIO_TRANSCRIPTS` row, when it is read, then its default names the repository's folder and any folder of the store whose session works under the repository
  - **Verify:** manual read the SDLC_STUDIO_TRANSCRIPTS row in sdlc-studio/prd.md: the default names the repository folder and other folders whose session works under the repository
- [ ] **AC3** Given reference-decisions.md's DoR passage, when it is read, then it names the transition gate as a reader of the story DoR
  - **Verify:** manual read the Definition of Ready passage in .claude/skills/sdlc-studio/reference-decisions.md: transition is named as a reader of the story DoR

## Impact

A reader of the PRD cannot find the requirement behind the three most visible 6.6.2 behaviours, and the transcripts row understates where the meter looks.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-14 | sdlc-studio | Filed |
