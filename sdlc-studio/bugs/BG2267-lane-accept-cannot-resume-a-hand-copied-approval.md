# BG2267: lane accept cannot resume a hand-copied approval whose finding holds a pipe or a bare URL

> **Status:** Fixed
> **Severity:** Low
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/scripts/lib/lanes.py, .claude/skills/sdlc-studio/scripts/tests/test_lane_accept.py
> **Origin:** pre-existing (before 2026-12-26)
> **Evidence:** Found in the build and review of BG2262 and BG2263, 2026-12-28
> **Created:** 2026-12-28
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01MAYEFF - raised during the run, 2026-12-28T14:26:24Z

## Summary

`lanes.recorded_verdict` compares a verdict file's findings as written with the ledger's, which the ledger's writer has changed: a pipe becomes a slash and a bare URL a code span. So an APPROVE copied by hand with such a finding is not recognised and `lane accept` does not go on from it. It stops or records again; nothing passes that should not. BG2263 settled the same comparison for a REJECT.

## Reach

- .claude/skills/sdlc-studio/scripts/lib/lanes.py

## Steps to Reproduce

Copy an APPROVE whose gap finding holds a pipe with `critic.py record --issues`, then run `sprint.py lane accept` with the reviewer's file.

## Proposed Fix

Compare what the ledger's writer would write from the file, as `lanes.recorded_reject` does.

## Acceptance Criteria

- [ ] **AC1 (invariant)** A verdict copied by hand is recognised as the file it was copied from whatever characters its findings hold
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_accept.py::TranscribedApprovalTests::test_a_pipe_or_url_still_matches

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-28 | sdlc-studio | Filed |
