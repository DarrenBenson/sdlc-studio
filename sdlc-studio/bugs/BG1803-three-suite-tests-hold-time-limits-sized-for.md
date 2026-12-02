# BG1803: Three suite tests hold time limits sized for an idle machine, so a loaded gate host turns the push gate red

> **Status:** Fixed
> **Severity:** Medium
> **Points:** 3
> **Affects:** .claude/skills/sdlc-studio/scripts/tests/test_verify_lane_workers.py, .claude/skills/sdlc-studio/scripts/tests/test_cli_grammar.py, tools/tests/test_lean_release_notes.py, changelog.d/BG1803.md
> **Created:** 2026-12-02
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01M8SNP2 - raised during the run, 2026-12-02T16:45:38Z

## Summary

Run thirty's wave-1 push gate went red four times, each on a different time limit while load from another session's jobs sat at 10 to 28, and each red test passed in the other runs and alone. Beside BG1802 (the selection-speed bound) three more tests fail the same way: `test_verify_lane_workers.py`'s `test_a_timeout_on_the_pool_still_reads_red` runs 0.3 s probes under a 2 s ceiling and checks overlap against wall-clock start times; `test_cli_grammar.py`'s boundary pair `test_the_control_is_green_in_either_fragment_state` and `test_the_control_holds_with_no_fragment_directory` run an 83 s control under a 120 s subprocess timeout; and `test_lean_release_notes.py`'s `test_filing_a_finding_reddens_no_test` runs a dozen tools modules under a 600 s subprocess timeout.

## Steps to Reproduce

Run the push boundary gate on a host at load above 10. Seen on 2026-12-02: devserver1 refused d322f761e on the verify-lane pool test, and the local gate refused it on the cli_grammar pair and then on the frozen-notes timeout.

## Proposed Fix

Make each test's limit independent of load while keeping its mutant caught. Give the verify-lane pool test probes that rendezvous on markers, as BG1801 did for the drive-wave fakes, so overlap and the slow probe's overrun are proven by order rather than by seconds. Size the `cli_grammar` pair's and the frozen-notes test's subprocess timeouts as hang guards (a generous bound, or one scaled from a measured idle baseline) rather than as speed checks, and say so in each test's docstring.

## Acceptance Criteria

- [ ] **AC1** The verify-lane pool test proves the others ran while the slow probe did, and that the slow probe's overrun still reads red, by marker order rather than by wall-clock seconds, and still fails with its named mutants
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_verify_lane_workers.py::VerifyLaneWorkersTests::test_a_timeout_on_the_pool_still_reads_red
  - **Verified:** yes (2026-12-02)
- [ ] **AC2** The `cli_grammar` boundary pair's subprocess limit is a hang guard that holds with the machine under heavy load
  - **Verify:** shell SDLC_STUDIO_BOUNDARY_SUITE=1 python3 -m pytest -q .claude/skills/sdlc-studio/scripts/tests/test_cli_grammar.py::RealTreeMarkerTests::test_the_control_is_green_in_either_fragment_state .claude/skills/sdlc-studio/scripts/tests/test_cli_grammar.py::RealTreeMarkerTests::test_the_control_holds_with_no_fragment_directory
  - **Verified:** yes (2026-12-02)
- [ ] **AC3** The frozen-notes test's inner run has a hang guard that holds with the machine under heavy load, and still fails when filing a finding reddens a tools test
  - **Verify:** pytest tools/tests/test_lean_release_notes.py::FrozenNotesTests::test_filing_a_finding_reddens_no_test
  - **Verified:** yes (2026-12-02)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-02 | sdlc-studio | Filed |
