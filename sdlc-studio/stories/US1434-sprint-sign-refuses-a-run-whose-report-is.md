# US1434: sprint sign refuses a run whose report is not ready to sign, naming each item, until each is answered or waived and the run re-closed

> **Status:** Done
> **Depends on:** US1433
> **Risk-class:** elevated
> **Delivers:** CR0774
> **Created:** 2026-12-07
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Affects:** .claude/skills/sdlc-studio/scripts/sprint.py, .claude/skills/sdlc-studio/help/sprint.md, .claude/skills/sdlc-studio/reference-sprint.md, .claude/skills/sdlc-studio/scripts/tests/test_sprint_sign_readiness.py, changelog.d/US1434.md, .claude/skills/sdlc-studio/scripts/tests/test_lean_signed_run_end_to_end.py, .claude/skills/sdlc-studio/scripts/tests/test_lean_report_replaces_handoff.py, .claude/skills/sdlc-studio/scripts/tests/test_lean_fresh_project_loop.py
> **Epic:** EP0404
> **Points:** 3
> **Persona:** Abena Osei

## User Story

**As a** Abena Osei
**I want** `sprint sign` to refuse a run whose report is not ready to sign, naming each item and how to answer or waive it
**So that** an incomplete report cannot be sealed without a recorded reason per item (CR0774, D0703); a STOP-SHIP ruling stays the signer's call (D0257)

## Acceptance Criteria

### AC1: Sign refuses a run that is not ready, and seals nothing

- **Given** a closed, unsigned run whose checklist holds a NOT RUN compulsory item and an EXPIRED item, neither waived
- **When** `sprint.py sign --report <RPT> --principal <p>` runs
- **Then** it exits 2, names each item with `decisions.py waive --subject rule:sprint-checklist:<item>` and 're-close, then sign' as the remedy, reads its verdict through `sprint_report.readiness` (US1433), and leaves the run state, the report and the signature record exactly as they were. Fails on: a seal over an EXPIRED item; a refusal that names only the first item.
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint_sign_readiness.py::SignReadinessTests::test_refuses_each_unwaived_item_and_seals_nothing
- **Verified:** yes (2026-12-08)

### AC2: A waived, re-closed run signs, and STOP-SHIP still does not refuse

- **Given** the same run after a checklist waiver is recorded for each item and the run is closed again, and a second ready run carrying a known issue ruled STOP-SHIP
- **When** sign runs over each
- **Then** both seal; the first report lists each waiver on its checklist; the second prints its STOP-SHIP notice before sealing, as D0257 rules. Fails on: a waiver the sign does not honour; STOP-SHIP turned into a refusal.
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint_sign_readiness.py::SignReadinessTests::test_waived_and_reclosed_run_signs_and_stop_ship_still_seals
- **Verified:** yes (2026-12-08)

### AC3: The docs say the close carries an item and the sign holds it

- **Given** `help/sprint.md` (the close paragraph) and `reference-sprint.md` (the checklist paragraph), which say an unanswered item is a known issue and not a refusal
- **When** they are read after the change
- **Then** both say the close carries an unanswered or expired item on the report and `sprint sign` refuses until each is answered or waived, and neither still says it is not a refusal
- **Verify:** shell ! grep -n 'known issue on the report, not a refusal' .claude/skills/sdlc-studio/reference-sprint.md && ! grep -n 'the close does not refuse over it' .claude/skills/sdlc-studio/help/sprint.md && grep -q 'sign refuses' .claude/skills/sdlc-studio/reference-sprint.md && grep -q 'sign refuses' .claude/skills/sdlc-studio/help/sprint.md
- **Verified:** yes (2026-12-08)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-07 | sdlc-studio | Created via `new` (deterministic) |
| 2026-12-07 | orchestrator | Groomed from CR0774 under D0703 |
