# BG2011: Reach and invariant filing has six unpinned or overstated edges

> **Status:** Fixed
> **Severity:** Low
> **Points:** 2
> **Affects:** .claude/skills/sdlc-studio/scripts/file_finding.py, .claude/skills/sdlc-studio/scripts/triage.py, .claude/skills/sdlc-studio/scripts/artifact.py, .claude/skills/sdlc-studio/scripts/tests/test_bug_reach.py, .claude/skills/sdlc-studio/scripts/tests/test_file_finding.py, .claude/skills/sdlc-studio/scripts/tests/test_artifact.py
> **Origin:** gap (US1446)
> **Created:** 2026-12-15
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** none open - raised outside a delivery batch, 2026-12-15T04:49:16Z

## Summary

The full-tier review of US1446 found six gaps: Reach prose-safing in `reach_section` is unpinned (a forged metadata line passes the tests)\; triage's invariant-from-Report is unpinned\; an empty-string reach or invariant through `file_finding.py` file is unpinned\; the changelog says artifact.py new refuses an empty invariant but it derives one with a warning\; triage can quote a punctuation-only Report as the rule\; the repair commit's mutant count has no kept report.

## Reach

- `file_finding.reach_section` and `missing_reach`
- `triage.bug_reach`
- artifact.py new --invariant

## Steps to Reproduce

Run the surviving mutants listed in the US1446 full-tier verdict against test_bug_reach.py

## Proposed Fix

Pin each behaviour with a test, align artifact.py new with `file_finding` on an empty invariant, test triage's rule with `real_text`

## Acceptance Criteria

- [ ] **AC1 (invariant)** Every reach and invariant writer refuses or derives consistently, and each behaviour is pinned by a test
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_bug_reach.py::test_reach_and_invariant_writers_are_pinned
  - **Verified:** yes (2026-12-16)
- [ ] **AC2** The behaviour described is corrected: The full-tier review of US1446 found six gaps: Reach prose-safing in `reach_section` is unpinned (a forged metadata line passes the tests)\; triage's...
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_bug_reach.py::test_reach_and_invariant_writers_are_pinned
  - **Verified:** yes (2026-12-16)
- [ ] **AC3** Following the recorded steps no longer reproduces the defect: Run the surviving mutants listed in the US1446 full-tier verdict against `test_bug_reach.py`
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_bug_reach.py::test_reach_and_invariant_writers_are_pinned
  - **Verified:** yes (2026-12-16)
- [ ] **AC4** The proposed fix lands, pinned by a test: Pin each behaviour with a test, align artifact.py new with `file_finding` on an empty invariant, test triage's rule with `real_text`
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_bug_reach.py::test_reach_and_invariant_writers_are_pinned
  - **Verified:** yes (2026-12-16)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-15 | sdlc-studio | Filed |
| 2026-12-15 | Claude | Groomed for D0732's run 1: AC1 carries an executable Verify line naming a module-level test the fix adds |
| 2026-12-16 | Claude | AC2 to AC4 carry AC1's Verify line, the test that pins the fix |
