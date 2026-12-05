# BG1814: A release's evidence pack omits every unit added to its run mid-run, the release's own cut among them

> **Status:** Fixed
> **Severity:** Medium
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/scripts/evidence_pack.py, .claude/skills/sdlc-studio/scripts/tests/test_evidence_pack_build.py, CHANGELOG.md
> **Created:** 2026-12-05
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** none open - raised outside a delivery batch, 2026-12-05T17:31:51Z

## Summary

`evidence_pack._delivered` (`.claude/skills/sdlc-studio/scripts/evidence_pack.py`:317-321) keeps a report's delivered row only when its outcome matches `^delivered\b`. A unit added to a run after the plan is recorded with the outcome `added - <reason>; delivered`, so the pack drops every added unit, though the report counts it delivered and its signature covers it. Run over the last three signed reports, the filter drops BG1812 and BG1813 from RPT0050, BG1801-BG1804 and US1375 (the v6.6.0 cut) from RPT0049, and seven of RPT0048's eighteen units, BG1800 (the v6.5.1 cut) among them. The published sdlc-studio/reports/evidence-pack-6.5.1.md lists 11 units for a run that delivered 18, and evidence-pack-6.6.0.md would list 15 of 22. The pack is the release's accountability record, and it is silently incomplete. The filter dates from US1155/US1156 (654f65324). Found while regenerating the 6.6.0 release pages after RUN-01M8XZ1C was signed.

## Steps to Reproduce

1. `python3 .claude/skills/sdlc-studio/scripts/release_cut.py evidence-pack --version 6.6.0 --reports RPT0049,RPT0050`.
2. `grep -c '^### ' sdlc-studio/reports/evidence-pack-6.6.0.md` prints 15, where RPT0049 and RPT0050 record 22 delivered units (16 and 6). BG1812, BG1813, BG1801-BG1804 and US1375 are missing.
3. In each report's delivered section, every missing unit's outcome reads `added - <reason>; delivered`.

## Proposed Fix

Keep a delivered row whose outcome records the unit delivered, whether planned or added (`delivered`, or `added - ...; delivered`), and none whose outcome is planned-only, dropped or carried. Pin it with a test over a committed report holding an added-and-delivered unit, an added-and-dropped unit and a planned-and-delivered unit. Then regenerate the 6.6.0 pack and, as its own step, the published 6.5.1 pack.

## Acceptance Criteria

- [ ] **AC1** `release_cut.py evidence-pack` lists every unit a named signed report records as delivered, planned or added mid-run, and no unit recorded as dropped or carried, and a test runs it over a committed fixture report holding a planned-and-delivered, an added-and-delivered and an added-and-dropped unit
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_evidence_pack_build.py
  - **Verified:** yes (2026-12-05)
- [ ] **AC2** Run over RPT0049 and RPT0050, the pack lists all 22 delivered units, US1375 and BG1813 among them
  - **Verify:** shell python3 .claude/skills/sdlc-studio/scripts/release_cut.py evidence-pack --version 6.6.0 --reports RPT0049,RPT0050 && test "$(grep -c '^### ' sdlc-studio/reports/evidence-pack-6.6.0.md)" = 22
  - **Verified:** yes (2026-12-05)
- [ ] **AC3** The CHANGELOG [6.6.0] entry's Fixed section names BG1814's fix in one line, since the evidence pack shipped in 6.5.1 and its users meet the change
  - **Verify:** shell awk '/^## \[6.6.0\]/{f=1} /^## \[6.5.1\]/{f=0} f' CHANGELOG.md | grep -q 'BG1814'
  - **Verified:** yes (2026-12-05)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-05 | sdlc-studio | Filed |
| 2026-12-05 | orchestrator | Scope widened: the evidence pack shipped in 6.5.1, so its fix is a change users meet and the [6.6.0] changelog's Fixed section names it; CHANGELOG.md added to Affects with AC3 |
