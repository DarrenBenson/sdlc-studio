# US1409: Scanner commands named in config run as a gate lane at commit over the staged files, an unset key skips with a note, a command that cannot run reads unrunnable, and the help and defaults name the key

> **Status:** Done
> **Risk-class:** high
> **Delivers:** CR0766
> **Created:** 2026-12-06
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Affects:** .claude/skills/sdlc-studio/scripts/gate.py, .claude/skills/sdlc-studio/scripts/lib/scanners.py, .claude/skills/sdlc-studio/scripts/tests/test_gate_scanners.py, tools/test-noise-baseline.json, .claude/skills/sdlc-studio/templates/config-defaults.yaml, .claude/skills/sdlc-studio/help/gate.md, .claude/skills/sdlc-studio/reference-config.md, sdlc-studio/prd.md, changelog.d/
> **Epic:** EP0398
> **Points:** 3
> **Persona:** Abena Osei

## User Story

**As a** Abena Osei
**I want** Scanner commands named in config run as a gate lane at commit over the staged files, an unset key skips with a note, a command that cannot run reads unrunnable, and the help and defaults name the key
**So that** CR0766 is delivered by work that can be planned and checked

## Spec Delta

The PRD requirements this touches, and what each keeps:

- **Quality gate (`gate`)**: one exit code over the standard lanes. The `security-scan` lane joins them only where the project names a scanner; elsewhere the lanes, their order and their output stay as they are (AC3).
- **Boundary gates**: US1410 sets what the lane reads at a push and a release.
- **`gate.*` settings**: two keys are added, `gate.scanners` and `gate.scanner_timeout_seconds`; no other key changes meaning (AC5).
- **The gate runs project code**: a plain gate run starts the commands the project's own config names, as its git hooks do. Nothing is run where none is named (AC3).

## Acceptance Criteria

- [ ] **AC1** Where `gate.scanners` maps a name to a command, a plain gate run runs each command in the `security-scan` lane with no shell, putting the staged files in place of `{files}`, one argument each (a space, a quote, a leading dash and a non-ASCII letter in a name included, a deleted file left out); a command without `{files}` runs once as written; a non-zero exit fails the gate and names the scanner and its exit status
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_gate_scanners.py::ConfiguredScannerTests::test_a_scanner_reads_the_staged_files_and_its_exit_counts
  - **Verified:** yes (2026-12-30)
- [ ] **AC2** A scanner that is not installed, cannot be started, ends on a signal or passes `gate.scanner_timeout_seconds`, and a setting that names no usable command, fail the lane and are reported as not run or not finished, never as a pass; the other scanners still run, and a timed-out scanner leaves no process behind
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_gate_scanners.py::ConfiguredScannerTests::test_a_scanner_that_does_not_run_is_never_a_pass
  - **Verified:** yes (2026-12-30)
- [ ] **AC3** With no scanner configured, a plain, a push and a release run list the lanes they listed before, and `--only security-scan` says that none is configured
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_gate_scanners.py::NoScannerTests::test_nothing_changes_where_no_scanner_is_configured
  - **Verified:** yes (2026-12-30)
- [ ] **AC4** What a scanner prints is kept in a file under `sdlc-studio/.local/` that the lane names, and never printed by the gate, since it may hold the secret it found; git ignores that file in any project, whatever its own `.gitignore` says, only its owner can read it, and each run replaces the last one's; a staged file whose copy on disk differs is named as read from disk, and one missing from disk fails the lane as not scanned
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_gate_scanners.py::ConfiguredScannerTests::test_output_is_kept_in_a_file_and_an_unread_file_is_named
  - **Verified:** yes (2026-12-30)
- [ ] **AC5** `help/gate.md`, `reference-config.md`, the PRD and the shipped defaults name the lane, both keys and the default timeout the code uses
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_gate_scanners.py::ScannerDocsTests::test_the_pages_and_defaults_name_what_the_code_reads
  - **Verified:** yes (2026-12-30)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-06 | sdlc-studio | Created via `new` (deterministic) |
| 2026-12-30 | Claude (v6.9 run 4) | Groomed for the run |
