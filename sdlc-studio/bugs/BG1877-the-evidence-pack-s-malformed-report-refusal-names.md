# BG1877: the evidence pack's malformed-report refusal names the report and the raw exception text, not the field by name

> **Status:** Fixed
> **Severity:** Low
> **Points:** 2
> **Affects:** .claude/skills/sdlc-studio/scripts/evidence_pack.py, .claude/skills/sdlc-studio/scripts/tests/test_evidence_pack_build.py, changelog.d/BG1877.md
> **Evidence:** RV0030 (v6.6.1 release review) PERSONA-4; BG1572 AC3
> **Distinct-from:** BG1572
> **Created:** 2026-12-10
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** none open - raised outside a delivery batch, 2026-12-10T12:06:06Z

## Summary

BG1572 AC3 asks the refusal for a report the signature check cannot parse to name the report and the field. The shipped refusal names the report and quotes the raw exception text, which carries the field only incidentally, so a head of engineering reading it before a change board is not told which field to fix. RV0030 PERSONA-4.

## Steps to Reproduce

Build an evidence pack over a committed report whose signature block holds a malformed field (see BG1572's MalformedReportRefusalTests); the refusal reads as the report id and an exception message, with no field named as a field.

## Proposed Fix

Catch the parse failure per field and name the field in the refusal ('RPTxxxx: field `signed_at` could not be read: ...'), keeping the exception text after it.

## Acceptance Criteria

- [ ] **AC1** A malformed field in a committed report's signature block is refused naming the report and the field by its name
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_evidence_pack_build.py::MalformedReportRefusalTests
  - **Verified:** yes (2026-12-10)

## Impact

The refusal is harder to act on than BG1572 promised.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-10 | sdlc-studio | Filed |
