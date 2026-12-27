# US1438: Record and show a corrected spend for a sealed run without touching its signed report

> **Status:** Done
> **Supersedes:** CR0785
> **Created:** 2026-12-11
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Affects:** .claude/skills/sdlc-studio/scripts/sprint.py, .claude/skills/sdlc-studio/scripts/lib/spend_corrections.py, .claude/skills/sdlc-studio/scripts/tests/test_spend_correction.py, .claude/skills/sdlc-studio/reference-sprint.md, .claude/skills/sdlc-studio/scripts/sprint_report.py, .claude/skills/sdlc-studio/help/sprint.md, .claude/skills/sdlc-studio/reference-scripts-surface.md, sdlc-studio/reviews/command-audit.md, changelog.d/
> **Epic:** EP0394
> **Points:** 3
> **Persona:** Abena Osei

## User Story

**As** Abena Osei, head of engineering in an audited organisation who signs the sprint reports
**I want** to record a corrected spend against a sealed run, and see it beside the original figure
**So that** a cost the meter missed is put right on the record without altering a signed report

## Acceptance Criteria

- **AC1:** Given a closed, signed run, when `sprint.py spend-correction record --run <id> --usd <dollars> --priced <tokens> --basis <text> --reason <text>` runs, then one correction row naming the run, both figures, the basis, the reason, the author and the UTC time is appended to the tracked ledger, and the run's report markdown, report JSON, run archive and signature are byte-for-byte unchanged and the signature still verifies. Fails on: any byte of a sealed file changing, or no ledger row
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_spend_correction.py::SpendCorrectionTests::test_record_appends_and_leaves_sealed_files_unchanged
  - **Verified:** yes (2026-12-11)
- **AC2:** Given an open run, an unknown run id, a negative or non-numeric figure, or an empty basis or reason, when record runs, then it exits 2 naming the fault and writes nothing. Fails on: a row written, or exit 0
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_spend_correction.py::SpendCorrectionTests::test_record_refuses_bad_input_and_writes_nothing
  - **Verified:** yes (2026-12-11)
- **AC3:** Given a run with two recorded corrections, when `sprint.py spend-correction show --run <id>` runs (text and --format json), then it prints the run's original recorded spend, the later correction as current with its basis, reason and date, and the earlier one as superseded, and both rows stay in the ledger. Fails on: a lost row, or the earlier figure shown as current
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_spend_correction.py::SpendCorrectionTests::test_show_prints_current_and_superseded_corrections
  - **Verified:** yes (2026-12-11)

## Summary

From CR0785. A run whose meter read wrong (BG1904) is closed and signed with a zero spend. Add `sprint.py spend-correction record` and `sprint.py spend-correction show`: record appends a correction (run id, recomputed dollars, priced tokens, the basis it was computed from, the reason, who and when) to a tracked ledger beside the reports, and show prints a run's original reading with its current correction. The sealed report, its JSON, the run archive and the signature are never written.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-11 | sdlc-studio | Created via `new` (deterministic) |
| 2026-12-16 | Dani Okafor (BG1992) | As-line reworded to the story's Persona: Abena Osei, a head of engineering who signs, not the skill's maintainer |
