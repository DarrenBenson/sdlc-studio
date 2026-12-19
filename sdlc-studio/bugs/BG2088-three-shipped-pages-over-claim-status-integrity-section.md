# BG2088: Three shipped pages over-claim: status INTEGRITY section, upgrade exceptions, report dollars

> **Status:** Fixed
> **Severity:** Low
> **Points:** 2
> **Affects:** .claude/skills/sdlc-studio/help/status.md,.claude/skills/sdlc-studio/reference-upgrade.md,.claude/skills/sdlc-studio/templates/core/sprint-report.md,.claude/skills/sdlc-studio/scripts/tests/test_status_dashboard.py, changelog.d/BG2088.md
> **Origin:** pre-existing (v1.4.0 to run 3)
> **Evidence:** BG2064 rejoinder, BG2044 and BG2071 verdicts
> **Created:** 2026-12-17
> **Created-by:** sdlc-studio file
> **Raised-by:** Claude (run 3 close); agent; v1
> **Raised-in-batch:** RUN-01MA0PHX - raised during the run, 2026-12-17T11:53:28Z

## Summary

help/status.md:285-292 says the dashboard gains an INTEGRITY section status.py has never printed (since v1.4.0) and contradicts its own line 268; reference-upgrade.md:57-58 says a legacy id 'does not lift it out' but omits the two exceptions changelog.d/BG2032.md names; the BG2071 fragment says the sprint-report template states dollars, but the template says priced tokens and has no dollars column.

## Reach

- .claude/skills/sdlc-studio/help/status.md
- .claude/skills/sdlc-studio/reference-upgrade.md
- .claude/skills/sdlc-studio/templates/core/sprint-report.md

## Steps to Reproduce

Read each page beside the code it describes.

## Proposed Fix

Correct each page and pin the corrected sentence with a test.

## Acceptance Criteria

- [ ] **AC1 (invariant)** Every sentence these pages state about a command's output is true of the command.
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_status_dashboard.py::HelpPageTests::test_the_page_names_no_dashboard_section_status_py_does_not_print
  - **Verified:** yes (2026-12-19)
- [ ] **AC2** The behaviour described is corrected: help/status.md no longer says the dashboard gains an INTEGRITY section (status.py has printed none since v1.4.0), so it no longer contradicts its own statement that index reconciliation is not part of `status.py dashboard`.
  - **Verify:** shell ! grep -q 'INTEGRITY' .claude/skills/sdlc-studio/help/status.md
  - **Verified:** yes (2026-12-19)
- [ ] **AC3** Following the recorded steps no longer reproduces the defect: reference-upgrade.md's bug reach rule, where it says stripping both later 'does not lift it out', names the exceptions changelog.d/BG2032.md shipped: a stripped bug no commit has added yet, and a bug at or before `conformance.adopt_after`.
  - **Verify:** shell grep -qiE 'no commit has (yet )?added|not yet (been )?committed' .claude/skills/sdlc-studio/reference-upgrade.md
  - **Verified:** yes (2026-12-19)
- [ ] **AC4** The proposed fix lands, pinned by a test: the sprint-report template and the shipped BG2071 changelog entry agree: the template states a Dollars column, as the entry claims.
  - **Verify:** shell grep -q '| Unit | Dollars |' .claude/skills/sdlc-studio/templates/core/sprint-report.md
  - **Verified:** yes (2026-12-19)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-17 | Claude (run 3 close) | Filed |
| 2026-12-18 | Claude (grooming) | Groomed: a Verify line under each criterion; criteria tightened from the bug body |
