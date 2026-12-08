# BG1827: close --dry-run refuses on outstanding checklist items that the real close carries as known issues, and the checklist says the close refuses

> **Status:** Fixed
> **Severity:** Medium
> **Points:** 2
> **Affects:** .claude/skills/sdlc-studio/scripts/sprint.py, .claude/skills/sdlc-studio/scripts/sprint_report.py, .claude/skills/sdlc-studio/help/sprint.md, .claude/skills/sdlc-studio/scripts/tests/test_close_dry_run_nonblocking.py, changelog.d/BG1827.md, .claude/skills/sdlc-studio/scripts/tests/test_sprint.py, .claude/skills/sdlc-studio/scripts/tests/test_sprint_report.py
> **Created:** 2026-12-07
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01M96Y8T - raised during the run, 2026-12-07T12:41:59Z

## Summary

The preview and the close disagree on one fact. `close_dry_run` (sprint.py:9200-9260) notes each held checklist blocker as 'refuse', prints 'STOP checklist: N compulsory checklist item(s) unanswered' and 'N refusal(s)', and exits 1. The real close runs the same chain (sprint.py:12343-12358) and, for a step that is not ok, appends its rows to the known issues ('close gap', `sprint_report.py`:4643/4662) and carries on: it files RPTxxxx and its HTML, exits 0 and prints the sign line, as help/sprint.md:132-134 and reference-sprint.md:229 document. Three texts repeat the preview's claim: `render_checklist` 'The close refuses until each is answered or waived' (`sprint_report.py`:2554-2558), the `_close_checklist` docstring 'Refuses on an unanswered item' (sprint.py:7318) and the step's remedy (:7403). A consumer (GitHub Copilot, v6.6.0) read the checklist, believed the run was held, and showed the operator RPT0001.html for sign-off with closing-review and tick-verification NOT RUN; their later `close --dry-run` exited 1 on the same items. The `cmd_close` region is identical in v6.6.0 and main (triaged 2026-12-07 from code; the real close was not executed).

## Steps to Reproduce

In a project whose open run has a NOT RUN compulsory checklist row (for example a run planned before the repository's first commit, so tick-verification has no base ref), run `python3 .claude/skills/sdlc-studio/scripts/sprint.py close --retro <RETRO> --content-review yes --goal-verdict achieved --dry-run`: it prints 'STOP checklist: ... unanswered' and 'N refusal(s)' and exits 1. Run the same close without --dry-run: it carries the row as a close gap, files the report and its HTML and exits 0; the filed checklist reads 'The close refuses until each is answered or waived'.

## Proposed Fix

Make the preview, the real close and the checklist text agree on what happens to an outstanding item. Coordinate with CR0774 (this run), which moves the hold to sign: then the preview and the text say the item is carried and the run is not ready to sign, and sign is what refuses.

## Acceptance Criteria

- [ ] **AC1** Given a run whose checklist has a NOT RUN compulsory row and no waiver, when close --dry-run and the real close each run over it, then both treat the row the same way (the dry run counts no refusal for an item the real close carries), and neither the close's output nor the filed checklist says the close refuses
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_close_dry_run_nonblocking.py::DryRunAgreesWithCloseOnChecklistTests::test_outstanding_row_is_treated_alike_by_preview_and_close
  - **Verified:** yes (2026-12-08)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-07 | sdlc-studio | Filed |
