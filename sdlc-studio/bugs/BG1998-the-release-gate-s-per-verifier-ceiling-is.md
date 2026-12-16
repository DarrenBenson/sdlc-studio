# BG1998: The release gate's per-verifier ceiling is not measured on the gate host, so a slow criterion reads red

> **Status:** Fixed
> **Severity:** Low
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/scripts/gate.py, tools/remote-gate.sh, tools/tests/test_lint_workflow_coverage.py, changelog.d/BG1998.md, .claude/skills/sdlc-studio/scripts/tests/test_gate.py, .claude/skills/sdlc-studio/scripts/tests/test_lean_release_verify_ceiling.py, .claude/skills/sdlc-studio/templates/workflows/release-gate.md, sdlc-studio/prd.md
> **Evidence:** v6.6.2 run, release gate
> **Created:** 2026-12-14
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** none open - raised outside a delivery batch, 2026-12-14T22:25:24Z

## Summary

`gate.py --release` holds each verifier to `VERIFY_TIMEOUT = 300` (.claude/skills/sdlc-studio/scripts/gate.py:2139), whose comment calls it CI's figure, while `verify_ac.py run` defaults to 120 (`DEFAULT_TIMEOUT`, `verify_ac.py`:3020); both yield only to `SDLC_VERIFY_TIMEOUT`, which tools/remote-gate.sh carries only when the caller exports it. CI's corpus lane (.github/workflows/lint.yml:486) sets a measured 450 with its measurement recorded in a comment. US1134 AC4 (17 hook-test modules) takes about 200 s on a developer machine and 502 s on the gate host, so the v6.6.2 release gate read it red at 120 s and at 450 s and passed only at 900 s. A timeout reads the same as a regression.

## Steps to Reproduce

1. Read gate.py:2135-2144 and verify_ac.py:3018-3032.
2. Read lint.yml:474-488.
3. Run `tools/remote-gate.sh push --commit <sha> --release` without exporting SDLC_VERIFY_TIMEOUT: US1134 AC4 reads red on the gate host.

## Proposed Fix

Give the release gate its own measured ceiling by default, set above the slowest verifier measured on the gate host with headroom, and record the measurement beside the constant in the form lint.yml uses (`measured: <criterion> <s> in <run>, headroom <s>`); correct the stale "CI's figure" comment; extend `test_lint_workflow_coverage.py` (or a sibling) to require the measurement line.

## Acceptance Criteria

- [ ] **AC1** Given `gate.py --release` run with `SDLC_VERIFY_TIMEOUT` unset, when the ceiling is read, then it is a measured figure at or above the gate host's slowest verifier with headroom
  - **Verify:** manual run gate.py --release on the gate host without SDLC_VERIFY_TIMEOUT: US1134 AC4 is green
- [ ] **AC2** Given the release gate's ceiling constant, when the coverage test reads it, then a measured line naming criterion, seconds, run and headroom sits beside it
  - **Verify:** pytest tools/tests/test_lint_workflow_coverage.py::ReleaseGateCeilingTests::test_the_release_ceiling_records_its_measurement
  - **Verified:** yes (2026-12-16)

## Impact

Each release cut is held up by false reds and the operator raises the ceiling by hand.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-14 | sdlc-studio | Filed |
| 2026-12-16 | orchestrator | Affects widened at the builder's request: test_lean_release_verify_ceiling.py, release-gate.md |
| 2026-12-16 | orchestrator | Affects widened to sdlc-studio/prd.md for the round-1 REJECT (its environment-variable row names the old 300 s default) |
