# BG1875: `file_finding.py` says artifact.py imports its v3 preview constants, but artifact.py keeps its own copies

> **Status:** Fixed
> **Severity:** Low
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/scripts/artifact.py, .claude/skills/sdlc-studio/scripts/file_finding.py, .claude/skills/sdlc-studio/scripts/tests/test_artifact.py, .claude/skills/sdlc-studio/scripts/tests/test_file_finding.py
> **Evidence:** RV0030 (v6.6.1 release review) CODE-3
> **Created:** 2026-12-10
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** none open - raised outside a delivery batch, 2026-12-10T12:05:10Z

## Summary

The comment above `V3_PREVIEW_ID` and `V3_PREVIEW_NOTE` in `file_finding.py` says artifact.py shows the same wording because it imports this module, so the constants live here. artifact.py defines its own `V3_PREVIEW_ID`, `V3_PREVIEW_NOTE_ONE` and `V3_PREVIEW_NOTE`, so the two can drift while the comment says they cannot. RV0030 CODE-3.

## Steps to Reproduce

Compare file_finding.py's V3_PREVIEW_ID and V3_PREVIEW_NOTE (around line 2689) with artifact.py's own definitions (around line 1379).

## Proposed Fix

Make artifact.py take `V3_PREVIEW_ID` and the one-id note from `file_finding`, which it already imports, so there is one source, keep artifact's plural note where it is, and pin the identity with a test.

## Acceptance Criteria

- [ ] **AC1** artifact.py's preview id and one-id note are `file_finding`'s own objects, as the comment says
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_artifact.py::V3PreviewConstantsSourceTests
  - **Verified:** yes (2026-12-10)

## Impact

The preview wording of the two tools can drift, contrary to the comment.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-10 | sdlc-studio | Filed |
