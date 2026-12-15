# BG1983: Four CHANGELOG 6.6.2 entries name no unit id, so two of them cannot be traced to a bug

> **Status:** Open
> **Severity:** Low
> **Points:** 1
> **Affects:** CHANGELOG.md
> **Evidence:** RV0031 PRD-2
> **Created:** 2026-12-14
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** none open - raised outside a delivery batch, 2026-12-14T22:24:36Z

## Summary

Every [6.6.2] line in CHANGELOG.md names its unit id except four: the Codex rollout-gone reading (BG1283, CHANGELOG.md:143), the Verify restamp (BG0984, :150), `status.py --brief` (BG0977, :151) and the reports index stamp (BG0946, :154). The release notes cite BG0977 and BG0946 inline but nowhere cite BG0984 or BG1283.

## Steps to Reproduce

1. Read CHANGELOG.md lines 143, 150, 151 and 154: none ends with a unit id.
2. `grep -n "BG0984\|BG1283" docs/release-notes-v6.6.2.md CHANGELOG.md` finds neither id.

## Proposed Fix

Append (BG1283), (BG0984), (BG0977) and (BG0946) to the four lines in the [6.6.2] section.

## Acceptance Criteria

- [ ] **AC1** Given CHANGELOG.md's [6.6.2] section, when each line is read, then every line names its unit id, the four named here included
  - **Verify:** manual read the [6.6.2] section of CHANGELOG.md: the Codex rollout-gone, Verify restamp, status --brief and reports index lines carry BG1283, BG0984, BG0977 and BG0946

## Impact

A reader cannot trace two shipped changes to the bug that records them.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-14 | sdlc-studio | Filed |
