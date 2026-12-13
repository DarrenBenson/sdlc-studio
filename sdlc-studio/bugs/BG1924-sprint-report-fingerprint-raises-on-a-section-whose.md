# BG1924: `sprint_report.fingerprint` raises on a section whose `not_measured` is a string

> **Status:** Fixed
> **Created:** 2026-12-11
> **Created-by:** sdlc-studio new
> **Raised-by:** Darren Benson; human; v1
> **Affects:** .claude/skills/sdlc-studio/scripts/sprint_report.py, .claude/skills/sdlc-studio/scripts/tests/test_sprint_report.py, changelog.d/
> **Severity:** Low
> **Points:** 1

## Summary

Found by the BG1879 review as a pre-existing gap. `leaf_figures` yields `(key, "not_measured", nm)` for a truthy `not_measured`, and `digest_entries` then calls `f.get("value")` on it. A section whose `not_measured` is a string (rather than a figure mapping) raises `AttributeError`, so the fingerprint cannot be computed and signature checks report the report unreadable.

## Steps to Reproduce

1. Take a report and set one section's `not_measured` to a string. 2. `sprint_report.fingerprint(report)` raises.

## Proposed Fix

Treat a non-mapping `not_measured` as a figure with that value (or refuse it with a named reason at build time), and pin it.

## Acceptance Criteria

- [ ] **AC1** `fingerprint` over a report with a string `not_measured` returns a digest or refuses with a message naming the section, never an AttributeError
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint_report.py::FingerprintShapeTests::test_a_string_not_measured_is_read_or_refused_by_name
  - **Verified:** yes (2026-12-13)
- [ ] **AC2** A report with a mapping `not_measured` fingerprints exactly as before
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint_report.py::FingerprintShapeTests::test_a_mapping_not_measured_is_unchanged
  - **Verified:** yes (2026-12-13)

## Impact

A hand-edited or older report cannot be re-derived or verified.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-11 | Darren Benson | Created via `new` (deterministic) |
