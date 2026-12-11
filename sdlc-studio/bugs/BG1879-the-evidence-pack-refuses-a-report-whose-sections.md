# BG1879: the evidence pack refuses a report whose sections cannot be read with the raw exception text, naming no section or row

> **Status:** Fixed
> **Severity:** Low
> **Points:** 2
> **Affects:** .claude/skills/sdlc-studio/scripts/evidence_pack.py, .claude/skills/sdlc-studio/scripts/tests/test_evidence_pack_build.py, changelog.d/
> **Evidence:** BG1877 QA review (RUN-01M9FYJY), pre-existing; RV0030 PERSONA-4; BG1572 AC3
> **Distinct-from:** BG1572, BG1877
> **Created:** 2026-12-10
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01M9FYJY - raised during the run, 2026-12-10T12:58:54Z

## Summary

RV0030 PERSONA-4 found that the evidence pack's refusal for a committed report the signature check cannot parse quotes a raw exception and names no field. BG1877 changed the signature-block path, but the refusal PERSONA-4 cites is the sections path in `_verified_signature`: when `sprint_report.fingerprint` cannot read the report's sections it refuses as 'the report's sections cannot be read to re-derive its signed fingerprint (AttributeError: 'str' object has no attribute 'items')', naming neither the section nor the row. Found by the BG1877 QA review.

## Steps to Reproduce

Build an evidence pack over a committed report whose sections hold a string where a row mapping belongs: the refusal quotes the AttributeError and names no section.

## Proposed Fix

Find the first section and row the fingerprint derivation cannot read and name them in the refusal, keeping the exception detail after them, pinned by a test with a malformed section.

## Acceptance Criteria

- [ ] **AC1** A committed report whose sections cannot be read is refused naming the section, and the row where there is one, with the exception detail after it
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_evidence_pack_build.py::MalformedReportRefusalTests
  - **Verified:** yes (2026-12-11)

## Impact

A head of engineering reading the refusal before a change board is not told which part of the report to fix, which BG1572 AC3 promised.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-10 | sdlc-studio | Filed |
