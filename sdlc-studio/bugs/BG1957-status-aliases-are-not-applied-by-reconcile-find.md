# BG1957: Status aliases are not applied by `reconcile.find_data_header` or by `row_from_header` callers

> **Status:** Fixed
> **Severity:** Medium
> **Points:** 2
> **Affects:** .claude/skills/sdlc-studio/scripts/reconcile.py,.claude/skills/sdlc-studio/scripts/artifact.py,.claude/skills/sdlc-studio/scripts/file_finding.py,.claude/skills/sdlc-studio/scripts/triage_noise.py,.claude/skills/sdlc-studio/scripts/lib/sdlc_md.py,.claude/skills/sdlc-studio/scripts/tests/test_reconcile.py,.claude/skills/sdlc-studio/scripts/tests/test_sdlc_md.py,changelog.d/, .claude/skills/sdlc-studio/scripts/tests/test_artifact.py, .claude/skills/sdlc-studio/scripts/tests/test_file_finding.py, .claude/skills/sdlc-studio/scripts/tests/test_triage_noise.py
> **Created:** 2026-12-13
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01M9N1TC - raised during the run, 2026-12-13T09:21:57Z

## Summary

BG1913 and BG1914 taught the index code about status aliases, but `reconcile.py` ~921 calls `sdlc_md.find_data_header(lines)` without `conventions.status_aliases(root)`, and the callers of `sdlc_md.row_from_header` (artifact.py ~1158, ~1359, ~1528; reconcile.py ~933, ~3334, ~3622; `file_finding.py` ~2790; `triage_noise.py` ~321) do not pass `status_aliases`, so an aliased State column still gets a bare dash. Pre-existing per the BG1913 review.

## Steps to Reproduce

1. Configure a status alias and give an index a column headed by the alias.
2. Run `reconcile` so it adds a missing row, or file an artefact with `artifact.py new`.
3. The aliased column gets `-` instead of the status.

## Proposed Fix

Pass `conventions.status_aliases(root)` to every `find_data_header` and `row_from_header` call, as artifact.py ~1156 and `file_finding.py` ~2437 already do.

## Acceptance Criteria

- [ ] **AC1** reconcile adds a missing row with the aliased status column filled.
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_reconcile.py::StatusAliasRowTests::test_reconcile_fills_an_aliased_status_column
  - **Verified:** yes (2026-12-14)
- [ ] **AC2** artifact.py, `file_finding.py` and `triage_noise.py` fill an aliased status column.
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_sdlc_md.py::StatusAliasRowTests::test_every_row_from_header_caller_passes_aliases
  - **Verified:** yes (2026-12-14)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-13 | sdlc-studio | Filed |
