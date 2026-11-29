# BG1791: The release boundary's module-alone lane hands the green-run noise gate's pytest plugin to every module it runs under unittest, so two modules go red and every tag push is refused

> **Status:** Fixed
> **Severity:** High
> **Points:** 2
> **Affects:** .claude/skills/sdlc-studio/scripts/gate.py, .claude/skills/sdlc-studio/scripts/tests/test_gate.py, changelog.d/BG1791.md
> **Evidence:** The v6.5.0 tag push (2026-11-29, 00:45Z) was refused at the release boundary on devserver1: `[FAIL] module-alone [1373.5s]: 2 module(s) red when run alone`, the `test_verify_lane_batch` failure naming `ImportError: Error importing plugin "sdlc_green_noise": No module named 'sdlc_green_noise'` and the `test_lean_test_selection` one `5 != 0 : the sibling never wrote`. Reproduced on the workstation: both modules pass alone under unittest without the wrapper (58 s and 79 s), and fail alone inside `run-suite.sh --noise-gate`. These are the two tests BG1514 recorded as load flakes at the v6.4.0 tag push, which went out past them with `--no-verify` under D0501. The noise gate wrapped the boundary from BG1493 (e82e4cb8c), so the leak was there at that push too.
> **Created:** 2026-11-29
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** none open - raised outside a delivery batch, 2026-11-29T00:59:12Z

## Summary

The pre-push hook and the gate host run `gate.py --boundary release` inside `tools/run-suite.sh --noise-gate` (BG1493), which arms its `sdlc_green_noise` plugin through `PYTEST_PLUGINS`, `SDLC_GREEN_NOISE_LOG` and a temporary directory on `PYTHONPATH`. The plugin disarms itself as a pytest process loads it, but the module-alone lane (`gate.py` `_module_alone`) runs each skill test module under `python3 -m unittest`, which loads no pytest plugin, so the arming reaches every test unchanged. A test that starts a nested pytest with its own `PYTHONPATH` keeps `PYTEST_PLUGINS=sdlc_green_noise` and that pytest exits with `ImportError: Error importing plugin "sdlc_green_noise"`. `test_verify_lane_batch` `ProjectConfigurationTests.test_a_serial_only_mark_from_a_hook_runs_in_the_serial_phase` and `test_lean_test_selection` `SchedulingTests.test_a_sibling_temp_file_cannot_redden_the_leak_check` go red that way, so the lane refuses every release tag push. The lane's own docstring says it runs the modules in exactly the commit hook's environment, which carries no noise arming.

## Steps to Reproduce

1. At 96a50499c, run `git push origin v6.5.0`: the release boundary on devserver1 fails only `module-alone`, naming the two tests above. 2. On a workstation, run either module alone the way the lane does, inside the noise gate: `bash tools/run-suite.sh --noise-gate bash -c 'PYTHONPATH=.claude/skills/sdlc-studio/scripts/tests python3 -B -m unittest test_verify_lane_batch'`. It fails with the ImportError. 3. Run the same command without the noise-gate wrapper: it passes.

## Proposed Fix

In `gate.py` `_module_alone`, remove `PYTEST_PLUGINS` from the environment the unittest children are given, with the reason: a pytest plugin named there never loads under unittest, so it never disarms, and a nested pytest a test starts inherits a plugin it may not be able to import. A pytest a test starts is then given the plugins the test itself names, as it is under the suite's own pytest run, where the noise plugin removes itself as it loads.

## Acceptance Criteria

- [ ] **AC1** A module the module-alone lane runs, whose test starts a nested pytest with a PYTHONPATH of its own, passes when the lane's environment names, in `PYTEST_PLUGINS`, a plugin importable only from the outer PYTHONPATH; the lane's children are given no `PYTEST_PLUGINS`, and a test that sets `PYTEST_PLUGINS` for its own nested pytest still has it.
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_gate.py::ModuleAloneLaneTests
  - **Verified:** yes (2026-11-29)
- [ ] **AC2** The lane still runs every module alone, names the one that fails, and keeps the `serial_only` partition, the relative PYTHONPATH and the per-module timeout it had.
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_gate.py::ModuleAloneLaneTests::test_the_push_boundary_runs_every_module_alone_and_names_the_one_that_fails
  - **Verified:** yes (2026-11-29)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-11-29 | sdlc-studio | Filed |
