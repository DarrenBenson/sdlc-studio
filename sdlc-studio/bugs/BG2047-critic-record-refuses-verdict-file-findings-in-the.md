# BG2047: critic record refuses verdict-file findings in the forms reviewers write: a trailing origin tag, an escaped semicolon, a tag on a new line

> **Status:** Fixed
> **Severity:** Low
> **Points:** 2
> **Affects:** .claude/skills/sdlc-studio/scripts/critic.py, .claude/skills/sdlc-studio/scripts/tests/test_critic.py, changelog.d/BG2047.md, .claude/skills/sdlc-studio/scripts/tests/test_critic_record_shapes.py
> **Origin:** pre-existing (2026-12-16)
> **Distinct-from:** BG1029
> **Created:** 2026-12-16
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01M9Y2N9 - raised during the run, 2026-12-16T08:10:57Z

## Summary

In run 1 of v6.7 `critic.py record` (through `lane accept`) refused about ten APPROVE or REJECT verdicts on format alone: a BLOCKING item whose tag trails ('... [new]') in BG1976, BG2027, BG1987, BG1993, BG1995, BG1999, BG2023 and BG2032, and in BG2041 an ISSUES list where a finding followed ';' on a new line and a '\;' inside a finding was still split, although the refusal text tells the reviewer to write '\;'. Each needed the reviewer resumed or the punctuation reworded before the verdict counted.

## Reach

- critic.py record ISSUES/BLOCKING parser
- lane review brief verdict example

## Steps to Reproduce

Write a verdict file whose ISSUES reads '[gap] a; [gap] b' with the second finding on its own line, or containing 'x\; y'; run `sprint lane accept` with it; it is refused as an untagged finding.

## Proposed Fix

Parse a finding that starts on a new line after ';', honour '\;' in a verdict file as on the command line, and accept a trailing origin tag (or show the leading form in the review brief's example)

## Acceptance Criteria

- [ ] **AC1 (invariant)** A verdict written in the form the refusal message recommends is recorded
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_critic_record_shapes.py::VerdictFormInvariantTests
- [ ] **AC2** an escaped semicolon in a verdict file keeps one finding
  - **Verify:** manual record a verdict file with 'x\; y' and a newline-separated finding and see both accepted
- [ ] **AC3** a finding on a new line after a semicolon keeps its tag
  - **Verify:** manual same file, see the tag counted

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-16 | sdlc-studio | Filed |
