# BG2068: status.py start: not-run line can print in its own output, and the 12-hour window, future records and line order are unpinned

> **Status:** Fixed
> **Severity:** Low
> **Points:** 2
> **Affects:** .claude/skills/sdlc-studio/scripts/status.py, .claude/skills/sdlc-studio/scripts/tests/test_status_start.py, .claude/skills/sdlc-studio/help/status.md, .claude/skills/sdlc-studio/scripts/tests/test_status.py, changelog.d/BG2068.md
> **Origin:** gap (US1454)
> **Evidence:** QA findings of sprint run RUN-01M9ZQN0 (non-blocking), each read against the code before filing
> **Created:** 2026-12-16
> **Created-by:** sdlc-studio file
> **Raised-by:** Claude Opus 5.5; agent; run 2 of D0732
> **Raised-in-batch:** RUN-01M9ZQN0 - raised during the run, 2026-12-16T22:06:17Z

## Summary

`start_not_run_note` is read by `_start_dashboard` whenever the record is missing. `cmd_start` skips `write_start_record` when the root has no sdlc-studio directory (status.py:775-776) and only reports an OSError on stderr (:997-999), so in both cases start's own digest carries the 'not run this session' line, against AC3's 'never'. Tests pin the 12-hour window only at 11h and 13h (`test_status_start.py`:213-215), not at the boundary; the future-dated bound (timedelta(0) <= age) has no test; the not-run line's position after the ladder step is unasserted. help/status.md:32 also inserts a paragraph that splits the Deterministic helper blockquote from its continuation.

## Reach

- .claude/skills/sdlc-studio/scripts/status.py::`cmd_start`
- .claude/skills/sdlc-studio/scripts/status.py::`write_start_record`
- .claude/skills/sdlc-studio/scripts/status.py::`start_not_run_note`
- .claude/skills/sdlc-studio/scripts/status.py::`_start_dashboard`
- .claude/skills/sdlc-studio/help/status.md

## Steps to Reproduce

1. Run `status.py start --root <dir with no sdlc-studio>`: the Dashboard section ends in '/sdlc-studio start ... - not run this session'.
2. Make sdlc-studio/.local read-only and repeat: same line.
3. Read help/status.md lines 26-38: the blockquote resumes after the new paragraph.

## Proposed Fix

Have `cmd_start` pass a ran-now flag to the dashboard so its own output never names itself as not run; pin the 12h boundary, a future-dated record and the line order; move the paragraph below the blockquote.

## Acceptance Criteria

- [ ] **AC1 (invariant)** `status.py start` never prints the not-run line in its own output, whether or not its record could be written.
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_status_start.py::StartSessionRecordTests
  - **Verified:** yes (2026-12-17)
- [ ] **AC2** Given a root with no sdlc-studio directory, or an unwritable .local, when `status.py start` runs, then its output carries no not-run line
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_status_start.py::StartSessionRecordTests::test_start_output_never_carries_the_not_run_line
  - **Verified:** yes (2026-12-17)
- [ ] **AC3** Given no session id, when a record is 12 hours old, future-dated, or the line order is read, then the window, the future bound and the order after the ladder's step are each asserted
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_status_start.py::StartSessionRecordTests::test_window_boundary_future_record_and_line_order
  - **Verified:** yes (2026-12-17)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-16 | Claude Opus 5.5 | Filed |
