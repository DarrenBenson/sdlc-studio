# BG2281: US1409 did not converge in review: round 2 REJECT findings

> **Status:** Fixed
> **Severity:** Low
> **Points:** 3
> **Affects:** .claude/skills/sdlc-studio/scripts/gate.py, .claude/skills/sdlc-studio/scripts/lib/scanners.py, .claude/skills/sdlc-studio/scripts/tests/test_gate_scanners.py, tools/test-noise-baseline.json, .claude/skills/sdlc-studio/templates/config-defaults.yaml, .claude/skills/sdlc-studio/help/gate.md, .claude/skills/sdlc-studio/reference-config.md, sdlc-studio/prd.md, changelog.d/, .claude/skills/sdlc-studio/scripts/tests/test_gate.py
> **Origin:** gap (US1409)
> **Created:** 2026-12-30
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01MB1EKV - raised during the run, 2026-12-30T09:36:05Z

## Summary

US1409 was rejected at round 2, the review cap, by Sam Eriksson (qa), so it was carried as a known issue rather than reviewed again. Filed at Low rather than the carry's default Medium: the release bar (`review.blocking_priority`) bars Medium, and Low is the most severe level it allows. The findings still open: BLOCKING: [new] AC4 unmet in a sparse checkout: a staged file outside the cone is missing from disk and does not fail the lane (lib/scanners.py `_unread`, called by `_staged_scope`). `git cherry-pick -n` of a commit that adds a secret there stages it, and the gate exits 0 with "not run, 0 staged file(s); 2 file(s) outside the sparse checkout not read", naming no file. The first round's code failed this case. The exemption is right for tracked files the commit does not touch, not for staged ones

## Reach

- .claude/skills/sdlc-studio/scripts/gate.py
- .claude/skills/sdlc-studio/scripts/lib/scanners.py
- `.claude/skills/sdlc-studio/scripts/tests/test_gate_scanners.py`
- tools/test-noise-baseline.json
- .claude/skills/sdlc-studio/templates/config-defaults.yaml
- .claude/skills/sdlc-studio/help/gate.md
- .claude/skills/sdlc-studio/reference-config.md
- sdlc-studio/prd.md
- changelog.d/

## Steps to Reproduce

1. Read the round 2 REJECT of US1409 in the verdict ledger.

## Proposed Fix

Fix each finding above, then deliver US1409 again in a later run.

## Acceptance Criteria

- [ ] **AC1 (invariant)** Every finding the round 2 REJECT of US1409 raised is closed on every path listed under Reach, not only where the reviewer saw it; each finding is its own criterion below
  - **Verify:** manual - the independent review of the redelivery re-checks every finding on every Reach path
- [ ] **AC2** The round 2 REJECT finding no longer holds: BLOCKING: [new] AC4 unmet in a sparse checkout: a staged file outside the cone is missing from disk and does not fail the lane (lib/scanners.py `_unread`, called by `_staged_scope`). `git cherry-pick -n` of a commit that adds a secret there stages it, and the gate exits 0 with "not run, 0 staged file(s); 2 file(s) outside the sparse checkout not read", naming no file. The first round's code failed this case. The exemption is right for tracked files the commit does not touch, not for staged ones
  - **Verify:** manual - the independent review of the redelivery re-checks this finding
- [ ] **AC3** US1409 AC1 still passes: Where `gate.scanners` maps a name to a command, a plain gate run runs each command in the `security-scan` lane with no shell, putting the staged files in place of `{files}`, one argument each (a space, a quote, a leading dash and a non-ASCII letter in a name included, a deleted file left out); a command without `{files}` runs once as written; a non-zero exit fails the gate and names the scanner and its exit status
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_gate_scanners.py::ConfiguredScannerTests::test_a_scanner_reads_the_staged_files_and_its_exit_counts
- [ ] **AC4** US1409 AC2 still passes: A scanner that is not installed, cannot be started, ends on a signal or passes `gate.scanner_timeout_seconds`, and a setting that names no usable command, fail the lane and are reported as not run or not finished, never as a pass; the other scanners still run, and a timed-out scanner leaves no process behind
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_gate_scanners.py::ConfiguredScannerTests::test_a_scanner_that_does_not_run_is_never_a_pass
- [ ] **AC5** US1409 AC3 still passes: With no scanner configured, a plain, a push and a release run list the lanes they listed before, and `--only security-scan` says that none is configured
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_gate_scanners.py::NoScannerTests::test_nothing_changes_where_no_scanner_is_configured
- [ ] **AC6** US1409 AC4 still passes: What a scanner prints is kept in a file under `sdlc-studio/.local/` that the lane names, and never printed by the gate, since it may hold the secret it found; git ignores that file in any project, whatever its own `.gitignore` says, only its owner can read it, and each run replaces the last one's; a staged file whose copy on disk differs is named as read from disk, and one missing from disk fails the lane as not scanned
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_gate_scanners.py::ConfiguredScannerTests::test_output_is_kept_in_a_file_and_an_unread_file_is_named
- [ ] **AC7** US1409 AC5 still passes: `help/gate.md`, `reference-config.md`, the PRD and the shipped defaults name the lane, both keys and the default timeout the code uses
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_gate_scanners.py::ScannerDocsTests::test_the_pages_and_defaults_name_what_the_code_reads

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-30 | sdlc-studio | Filed |
