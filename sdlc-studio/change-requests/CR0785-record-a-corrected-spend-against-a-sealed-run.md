# CR-0785: Record a corrected spend against a sealed run without touching its signed report

> **Status:** Superseded
> **Closed reason:** Delivered: `sprint.py spend-correction` shipped with US1438. Closed under the backlog ruling of 27/12/2026; the reason is its row in sdlc-studio/retros/evidence/v6.9-backlog-keep-or-close.md
> **Superseded by:** US1438
> **Created:** 2026-12-11
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Priority:** Medium
> **Type:** Feature

## Summary

BG1904 found that five runs' meter stamps read a frozen transcript, so their recorded spend is zero. Four of them are closed and signed. The tooling has no way to put a recomputed spend on the record for a sealed run, and editing a signed report would break its seal. Add a correction record that sits beside the sealed report, names the run, the recomputed figure, how it was computed and why, and is shown wherever the run's spend is read, while the signed report and its signature stay byte-for-byte unchanged. Operator decision 2026-12-11: add this feature, then record the four closed runs' recomputed spend with it.

## Acceptance Criteria

_None yet: add them here, or on the stories `refine` decomposes this into._

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-11 | sdlc-studio | Created via `new` (deterministic) |
