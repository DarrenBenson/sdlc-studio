# BG1855: BG1849 did not converge in review: round 2 REJECT findings

> **Status:** Fixed
> **Severity:** Low
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/scripts/sprint.py, .claude/skills/sdlc-studio/scripts/tests/test_sprint.py
> **Created:** 2026-12-09
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01M9CSD6 - raised during the run, 2026-12-09T08:36:57Z

## Summary

BG1849 was rejected at round 2, the review cap, by qa-seat-BG1849 (qa), so it was carried as a known issue rather than reviewed again. Filed at Low rather than the carry's default Medium: the release bar (`review.blocking_priority`) bars Medium, and Low is the most severe level it allows. The findings still open: BLOCKING: [regression] a report or retro file-name stem given as the signer now seals the run, where the base refused it. `sdlc-studio/reports` is full of stems such as `RPT0002-sprint-report-run-01m2spns`, the name an operator sees in `ls` and the one a slip pastes. Executed with `_positional_principal` at base 9bed9e6b and at head 1bdeee671: `RPT0002-sprint-report-run-01m2spns`, `RETRO0085-slug` and `RUN-01M9BZ3M-x` are REFUSED at base and accepted at head. Every `_ARTEFACT_ID_NAME` branch (sprint.py:13093-13094) ends at `$` after one hyphen-free body, and `_principal_refusals` (sprint.py:12921) has no id check of its own. `sdlc_md.stem_record_id` already reads these stems as `RPT0002` and `RETRO0085` and returns None for `Runa2`, `Run-Alex`, `Retro2go`, `RUNNER9` and `Rpt-Jo`, so the guard could refuse by that reader, or allow a trailing `-slug`, and still pass every case in the author's test; [gap] the seven-character floor on the dash-stripped v3 body is not pinned. The mutant `{7,}` to `{6,}` (sprint.py:13093) SURVIVES the author's test: no case sits on that boundary, either a seven-character dash-stripped probe that must sign or one that must be refused. The mutant `{7,}` to `{8,}` is KILLED; RULINGS: Round-1 findings. The v3 report and retro ids are CLOSED: `RPT-01JQK3F8`, `RETRO-01M13SMS`, `rpt-01jqk3f8`, `RPT01M3CVPV`, `RETRO01M13SMS`, `RUN01M9BZ3M` and `run01m9bz3m` are all refused at head, and the test pins them. The hyphenated name is CLOSED: `Run-Alex`, `Run-Ola` and `Rpt-Jo` sign at head, and the test pins `Run-Alex` and `Rpt-Jo`. The changelog and comment claims are CLOSED for the id schemes they name. The fragment's claim that `sprint sign` "still refuses an id of either scheme ... with or without its hyphen" is TRUE as executed. The comment at sprint.py:13089-13092 is TRUE for bare ids. Neither surface mentions file-name stems. The test gap is CLOSED: a mutant that drops the v3 branch is KILLED, where the equivalent round-1 mutant survived. Every head refusal is also a base refusal (all three branches need a digit drawn from the base character class), so no name that signed at base is refused at head. Probes for `Retro-Bob2` and `Run2Bakerstreet` refuse at base and at head alike. `RUNLEAN0001` and `RUN-AUD-1` are accepted at head, but the first is a dash-stripped test fixture and the second an `audit_cost` run label, neither a sprint artefact id, so they are not findings. `verify_ac run --id BG1849 --dry-run` gives 1/1 pass. 71 sign and principal tests in test\_sprint.py pass at head. Mutants: dropping the v3 branch, dropping the digit lookahead, dropping IGNORECASE and `{7,}` to `{8,}` were all KILLED. `-?\d+` to `\d+` SURVIVES, but in isolation it is equivalent, because the hyphen-body branch covers `rpt-0001`, so it is not a finding. Each mutant was applied exactly once with `__pycache__` purged, then restored from a byte snapshot in a detached worktree, which has since been removed.

## Steps to Reproduce

1. Read the round 2 REJECT of BG1849 in the verdict ledger.

## Proposed Fix

Fix each finding above, then deliver BG1849 again in a later run.

## Acceptance Criteria

- [ ] **AC1** The round 2 REJECT finding no longer holds: BLOCKING: [regression] a report or retro file-name stem given as the signer now seals the run, where the base refused it. `sdlc-studio/reports` is full of stems such as `RPT0002-sprint-report-run-01m2spns`, the name an operator sees in `ls` and the one a slip pastes. Executed with `_positional_principal` at base 9bed9e6b and at head 1bdeee671: `RPT0002-sprint-report-run-01m2spns`, `RETRO0085-slug` and `RUN-01M9BZ3M-x` are REFUSED at base and accepted at head. Every `_ARTEFACT_ID_NAME` branch (sprint.py:13093-13094) ends at `$` after one hyphen-free body, and `_principal_refusals` (sprint.py:12921) has no id check of its own. `sdlc_md.stem_record_id` already reads these stems as `RPT0002` and `RETRO0085` and returns None for `Runa2`, `Run-Alex`, `Retro2go`, `RUNNER9` and `Rpt-Jo`, so the guard could refuse by that reader, or allow a trailing `-slug`, and still pass every case in the author's test
  - **Verify:** manual - the independent review of the redelivery re-checks this finding
- [ ] **AC2** The round 2 REJECT finding no longer holds: [gap] the seven-character floor on the dash-stripped v3 body is not pinned. The mutant `{7,}` to `{6,}` (sprint.py:13093) SURVIVES the author's test: no case sits on that boundary, either a seven-character dash-stripped probe that must sign or one that must be refused. The mutant `{7,}` to `{8,}` is KILLED
  - **Verify:** manual - the independent review of the redelivery re-checks this finding
- [ ] **AC3** BG1849 AC1 still passes: sprint.py sign takes a person's name that starts RUN, RPT or RETRO but is not an artefact id, and still refuses RPT0001, rpt-0001 and a padded run id
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint.py::SignNameNotArtefactIdTests::test_a_name_starting_with_an_id_prefix_signs_and_ids_still_refuse
  - **Verified:** yes (2026-12-09)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-09 | sdlc-studio | Filed |
