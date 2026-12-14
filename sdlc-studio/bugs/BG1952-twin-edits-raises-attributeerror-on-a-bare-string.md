# BG1952: `_twin_edits` raises AttributeError on a bare-string `not_measured` marker

> **Status:** Fixed
> **Severity:** Medium
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/scripts/sprint_report.py,.claude/skills/sdlc-studio/scripts/tests/test_sprint_report.py,changelog.d/
> **Created:** 2026-12-13
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01M9N1TC - raised during the run, 2026-12-13T09:21:29Z

## Summary

`sprint_report._twin_edits` (`sprint_report.py` ~7771, called at ~7698 and ~7704) reads a stored report's `not_measured` marker as a mapping, so a bare string marker raises AttributeError instead of being treated as unreadable. Found as a pre-existing defect by the BG1924 review; the BG1924 fix covered the fingerprint path only.

## Steps to Reproduce

1. Build a stored report whose `not_measured` value is a bare string such as `"tokens"` rather than a mapping.
2. Call `sprint_report._twin_edits(stored, have, template)`.
3. It raises `AttributeError` where it should return no edits.

## Proposed Fix

Guard the `not_measured` read in `_twin_edits` with an isinstance check for a mapping and treat any other shape as no marker. Align the fragment and docstring wording with the narrower fingerprint path the BG1924 review also flagged.

## Acceptance Criteria

- [ ] **AC1** A stored report whose `not_measured` marker is a bare string is read without raising.
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint_report.py::TwinEditsBareMarkerTests::test_a_bare_string_not_measured_marker_does_not_raise
  - **Verified:** yes (2026-12-14)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-13 | sdlc-studio | Filed |
