# BG1900: The push gate is red on main: the BG1319 repair's `harness_billing` mark is not in the evidence annex, and BG0984 added a bare report read

> **Status:** Fixed
> **Created:** 2026-12-10
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Affects:** .claude/skills/sdlc-studio/reference-evidence-schema.md,.claude/skills/sdlc-studio/scripts/sprint_report.py,.claude/skills/sdlc-studio/scripts/verify_ac.py,.claude/skills/sdlc-studio/scripts/tests/test_evidence_annex_report.py,.claude/skills/sdlc-studio/scripts/tests/test_sprint_report_review_yield.py,.claude/skills/sdlc-studio/scripts/tests/test_repo_hygiene.py,sdlc-studio/prd.md,sdlc-studio/trd.md,changelog.d/BG1900.md
> **Severity:** High
> **Points:** 1

## Summary

The push-boundary full suite on devserver1 refused bf6589b2a (Run A's sealed tip) with two red tests, both from units landed in RUN-01M9G9F2 whose Affects did not reach the test that pins them. (1) `test_evidence_annex_report.py`::ReportAnnexTests::`test_a_filed_report_conforms_to_the_annex` names `harness_billing` as an envelope key the annex lacks: the BG1319 repair (8ecb20009) writes `HARNESS_BILLING_RULE` = `harness_billing` with value priced-by-reading-harness, and reference-evidence-schema.md has no row for it. (2) `test_repo_hygiene.py`::BareArtefactReadSweepTests::`test_no_bare_artefact_body_reads_in_scanners` names `verify_ac.py`:3981, where BG0984 (2b2f4bad20) reads the live verify report with a bare `read_text` inside a guarded try.

## Steps to Reproduce

1. On main at bf6589b2a run python3 -m pytest .claude/skills/sdlc-studio/scripts/tests/test_evidence_annex_report.py::ReportAnnexTests::test_a_filed_report_conforms_to_the_annex .claude/skills/sdlc-studio/scripts/tests/test_repo_hygiene.py::BareArtefactReadSweepTests. 2. The annex test fails naming harness_billing. 3. The hygiene sweep fails naming verify_ac.py:3981.

## Proposed Fix

Add a `harness_billing` row (rule mark, priced-by-reading-harness) to the Report envelope keys table and raise the annex to 1.4 as BG1844 did (stamp constant, PRD and TRD mentions, version pin, line budget, reading guide); mark the `verify_ac.py` read bare-read-ok with its reason (a guarded JSON report read, not an artefact body), as the module's other report reads are.

## Acceptance Criteria

- [ ] **AC1** A report filed on main conforms to the evidence annex, with a catalogue row for every envelope mark `build_report` writes
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_evidence_annex_report.py::ReportAnnexTests::test_a_filed_report_conforms_to_the_annex
  - **Verified:** yes (2026-12-11)
- [ ] **AC2** No tree-walking scanner reads an artefact body bare
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_repo_hygiene.py::BareArtefactReadSweepTests::test_no_bare_artefact_body_reads_in_scanners
  - **Verified:** yes (2026-12-11)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-10 | sdlc-studio | Created via `new` (deterministic) |
