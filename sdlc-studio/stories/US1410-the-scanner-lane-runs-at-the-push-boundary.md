# US1410: The scanner lane runs at the push boundary over the pushed range

> **Status:** Done
> **Risk-class:** high
> **Delivers:** CR0766
> **Created:** 2026-12-06
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Affects:** .claude/skills/sdlc-studio/scripts/gate.py, .claude/skills/sdlc-studio/scripts/lib/scanners.py, .claude/skills/sdlc-studio/scripts/tests/test_gate_scanners.py, tools/test-noise-baseline.json, .claude/skills/sdlc-studio/help/gate.md, sdlc-studio/prd.md, changelog.d/
> **Epic:** EP0398
> **Points:** 2
> **Persona:** Abena Osei

## User Story

**As a** Abena Osei
**I want** The scanner lane runs at the push boundary over the pushed range
**So that** CR0766 is delivered by work that can be planned and checked

## Spec Delta

The PRD requirement this touches is **Boundary gates**: a push judges the pushed range and a release the whole workspace. The `security-scan` lane follows the same rule, and like `conformance` and `validate` it reads everything where git cannot say what changed.

## Acceptance Criteria

- [ ] **AC1** At the push boundary `{files}` holds the files the pushed commits change that still exist, and at `--release` every tracked file; a plain run with nothing changed, as in CI, also reads every tracked file
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_gate_scanners.py::ScannerScopeTests::test_each_run_reads_its_own_range
  - **Verified:** yes (2026-12-30)
- [ ] **AC2** Where git cannot answer which files changed, the lane reads every tracked file, and where it cannot list those either the lane fails as not run; it never reports an empty list as a pass
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_gate_scanners.py::ScannerScopeTests::test_an_unanswered_probe_is_never_an_empty_scan
  - **Verified:** yes (2026-12-30)
- [ ] **AC3** A list too long for one command line is split over several runs of the scanner, every file reaches one of them, and a finding in any run fails the lane
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_gate_scanners.py::ScannerScopeTests::test_a_long_list_is_split_and_every_part_counts
  - **Verified:** yes (2026-12-30)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-06 | sdlc-studio | Created via `new` (deterministic) |
| 2026-12-30 | Claude (v6.9 run 4) | Groomed for the run |
