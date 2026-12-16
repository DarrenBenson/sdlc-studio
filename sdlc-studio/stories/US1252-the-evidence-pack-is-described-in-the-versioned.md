# US1252: The evidence pack is described in the versioned evidence annex, so a consumer reads it without the tool

> **Status:** Done
> **Distinct-from:** US1408
> **Risk-class:** elevated
> **Delivers:** CR0704
> **Created:** 2026-11-17
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Affects:** .claude/skills/sdlc-studio/reference-evidence-schema.md, .claude/skills/sdlc-studio/scripts/evidence_pack.py, .claude/skills/sdlc-studio/scripts/sprint_report.py, .claude/skills/sdlc-studio/scripts/release_cut.py, .claude/skills/sdlc-studio/scripts/tests/test_evidence_annex_pack.py, changelog.d/US1252.md, .claude/skills/sdlc-studio/scripts/tests/test_cost_dollars_lead.py, .claude/skills/sdlc-studio/scripts/tests/test_sprint_report_review_yield.py, tools/tests/test_lean_specs_v65.py, tools/tests/test_lean_specs_v64.py, sdlc-studio/prd.md, sdlc-studio/trd.md
> **Epic:** EP0345
> **Depends on:** US1251
> **Points:** 3
> **Persona:** Abena Osei

## User Story

**As** Abena Osei, head of engineering in an audited organisation who signs the sprint reports
**I want** the evidence pack described in the versioned evidence annex and stamped with the annex version it was written under
**So that** the companion dashboard, or anyone holding the file and the annex, reads the pack without running the tool

## Acceptance Criteria

- **AC1:** Given a pack `release_cut.py evidence-pack` writes in a throwaway repository, and the annex's evidence pack heading, when the pack's headings and entry labels are read against the annex tables, then every heading and every entry label the pack carries is a row of the annex, with what it means and where its value is read from, and every row the annex lists as always written is on the pack. Fails on: a label the pack writes and the annex lacks, or an annex row no pack carries
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_evidence_annex_pack.py::PackAnnexTests::test_a_written_pack_conforms_to_the_annex
  - **Verified:** yes (2026-12-16)
- **AC2:** Given the same pack, when its head is read, then it states `evidence_schema` in major.minor form, equal to the annex's version, and `release_cut.py`'s staleness check still reads the pack's header. Fails on: a pack carrying no version, one that differs from the annex it was written under, or a fresh pack reported stale
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_evidence_annex_pack.py::PackAnnexTests::test_the_pack_states_the_annex_version
  - **Verified:** yes (2026-12-16)
- **AC3:** Given `reference-evidence-schema.md`, when its version line and the evidence pack heading are read, then the annex's minor version is raised by one from what it held when the unit started (1.7 on 2026-12-16), `sprint_report.EVIDENCE_SCHEMA_VERSION` equals it, and the heading says a pack written before the stamp carries none and still reads. Fails on: a new record type added under an unchanged version, or the committed 6.6.3 pack declared invalid
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_evidence_annex_pack.py::PackAnnexTests::test_the_annex_version_is_raised_for_the_pack
  - **Verified:** yes (2026-12-16)

## Summary

From CR0704 AC2. Probed 2026-12-16: the annex is at version 1.7 and has no evidence pack heading; `sprint_report.EVIDENCE_SCHEMA_VERSION` is 1.7 and `test_evidence_schema_stamp` holds it equal to the annex masthead, so raising the annex moves that constant; the only committed pack is `sdlc-studio/reports/evidence-pack-6.6.3.md`, whose header `release_cut.py` reads for staleness. Builds on US1251's grouped layout. US1396 and US1399 also raise the annex minor version in the same run, so each AC says "by one from what it held when the unit started".

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-11-17 | sdlc-studio | Created via `new` (deterministic) |
| 2026-12-06 | audit ruling | Distinct from its pair (D0694): US1252 describes the risk-grouped evidence pack in the annex, US1408 the AI-use register; both edit the annex, so US1408 depends on US1252. |
| 2026-12-16 | Claude Opus 5.5 (grooming, run 2 of D0732) | Groomed: criteria restated in the US1438 form; AC3's stale 1.0 and 6.4.0 premises replaced by today's 1.7 and the 6.6.3 pack; sprint_report.py added to Affects for the version constant; Depends on US1251; Points 3 kept |
| 2026-12-16 | Claude Opus 5.5 (run 2 of D0732) | Affects widened to the four tests and the PRD and TRD rows that pin the annex at 1.8 (LC-063) |
