# BG2013: The bug reach rule starts on a calendar date and ignores `adopt_after`

> **Status:** Fixed
> **Severity:** Medium
> **Points:** 3
> **Affects:** .claude/skills/sdlc-studio/scripts/validate.py, .claude/skills/sdlc-studio/scripts/lib/sdlc_md.py, .claude/skills/sdlc-studio/scripts/file_finding.py, .claude/skills/sdlc-studio/scripts/artifact.py, .claude/skills/sdlc-studio/scripts/tests/test_bug_reach.py, .claude/skills/sdlc-studio/reference-upgrade.md, changelog.d/BG2013.md, .claude/skills/sdlc-studio/scripts/tests/test_validate.py, .claude/skills/sdlc-studio/scripts/tests/test_sdlc_md.py, .claude/skills/sdlc-studio/scripts/tests/test_file_finding.py, .claude/skills/sdlc-studio/scripts/tests/test_artifact.py, .claude/skills/sdlc-studio/scripts/tests/test_validate_bug_reach.py, .claude/skills/sdlc-studio/scripts/tests/test_finding_origin.py, changelog.d/US1440.md, changelog.d/US1441.md
> **Origin:** regression (US1440)
> **Created:** 2026-12-15
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01M9W4HV - raised during the run, 2026-12-15T06:17:16Z

## Summary

validate.py fixes `BUG_REACH_RULE_START` at 2026-12-15 and `_under_reach_rule` applies the reach, invariant and origin rules to every open bug created on or after it, ignoring `conformance.adopt_after`. A project upgrading after release has its existing complete bugs fail validate and the gate, and setting `adopt_after` changes nothing, so there is no remedy. Found by the release review of the v6.6.3 delta.

## Reach

- `validate._under_reach_rule` and `BUG_REACH_RULE_START`
- every bug writer that would mark a bug as written under the rule
- the upgrade notes

## Steps to Reproduce

Upgrade a project with a complete bug filed today under 6.6.2, run validate.py check: 3 errors, and setting conformance.adopt_after to the bug's id changes nothing

## Proposed Fix

Honour `adopt_after` through `cutoff_exempts`, judge a bug by a marker the new writers stamp rather than its Created date, document the rule and its remedy in the upgrade notes

## Acceptance Criteria

- [ ] **AC1 (invariant)** A bug is judged by the reach rule only when the rule's writer produced it or it is after the project's `adopt_after` cutoff, never by calendar date alone
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_bug_reach.py
  - **Verified:** yes (2026-12-15)
- [ ] **AC2** The behaviour described is corrected: validate.py fixes `BUG_REACH_RULE_START` at 2026-12-15 and `_under_reach_rule` applies the reach, invariant and origin rules to every open bug created on or...
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_bug_reach.py
  - **Verified:** yes (2026-12-15)
- [ ] **AC3** Following the recorded steps no longer reproduces the defect: Upgrade a project with a complete bug filed today under 6.6.2, run validate.py check: 3 errors, and setting `conformance.adopt_after` to the bug's id changes...
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_bug_reach.py
  - **Verified:** yes (2026-12-15)
- [ ] **AC4** The proposed fix lands, pinned by a test: Honour `adopt_after` through `cutoff_exempts`, judge a bug by a marker the new writers stamp rather than its Created date, document the rule and its remedy in...
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_bug_reach.py
  - **Verified:** yes (2026-12-15)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-15 | sdlc-studio | Filed |
