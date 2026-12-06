# CR-0773: CI runs within D0252's target: the skill suite in parallel under one coverage run, sharded, and the setup-heavy tests cut, with every check kept

> **Status:** In Progress
> **Decomposed-into:** EP0403
> **Priority:** High
> **Type:** Improvement
> **Size:** L
> **Affects:** .github/workflows/lint.yml, tools/skill-tests.sh, conftest.py, tools/test_noise.py, tools/run-suite.sh, .claude/skills/sdlc-studio/scripts/gate.py, sdlc-studio/tsd.md, .claude/skills/sdlc-studio/scripts/tests/test_gate.py
> **Evidence:** gh run view 47644778465 step timings (suite step 11:38:57-13:01:47); its log line 'Ran 9671 tests in 4614.648s'; skill-tests.sh:117,132; gate.py:2801-2830; D0252's target row in reviews/back-to-basics-review.md; the QA, engineering and product seat research of 2026-12-06 behind D0695
> **Date:** 2026-12-06
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** none open - raised outside a delivery batch, 2026-12-06T16:33:18Z

## Summary

CI takes 1h27m to 2h14m per push, and every push waits on it before the next (D0181, AGENTS.md). In run 47644778465, 83 of 87 minutes was one step. Inside it, `tools/skill-tests.sh` ran the skill suite serially as `python3 -m coverage run --source=<skill> -m unittest discover` (skill-tests.sh:117,132; lint.yml:89-103): 'Ran 9671 tests in 4614.648s'. The push gate runs the same tests in one pytest `-n auto --maxschedchunk=1` session plus a `serial_only` phase (gate.py:2801-2830), in 22 minutes on 8 cores. Coverage costs 1.43x, measured on CI before US0881. D0252 (2026-09-23) set the target 'CI: suite once under coverage, ~10 min'. Since then the suite has grown from 213 modules (135k lines) to 774 (301k). A QA-seat audit on 2026-12-06 found few true duplicates: 357 modules name the mutants they kill. About 100-150 tests can go with high confidence. The cost is in serial tracing and in full close, sprint and git setups built to check small things. This request keeps the full suite on every push (D0180) and delivers the target:

- CR0712's US1263 and US1264, the parallel runner and one noise gate;
- the sysmon coverage core;
- the ci job split into parallel jobs;
- a sharded skill suite with a combine job that judges noise and coverage once;
- per-test durations;
- a mutation-guarded prune of duplicate and repeated whole-repo checks;
- this repository's backlog-record tests moved to the weekly lane;
- setup conversions on the slowest modules.

It retires the serial `unittest discover` run on every push, replacing it with a weekly scheduled unittest lane so the BG0770 runner class stays checked. It also retires about 25 repeated whole-repo scans that pre-commit lanes BG1226 and stamps-staged already run.

## Impact

Every sprint in this repository: each run pushes on about three triggers (D0208) and waits on CI after each push, so about two hours of CI per push holds back every later unit. Agents and the operator wait about six hours per sprint. The push gate's 22 minutes also shrinks as the setup-heavy tests are cut.

## Acceptance Criteria

- [ ] Given three consecutive pushes to main after this request lands, when their Lint runs are read with `gh run list --workflow lint.yml`, then each run's wall time is 15 minutes or less, and each ran the whole skill suite and tools/tests
- [ ] Given the sharded CI run, when the combine job reads the coverage data, then one combined report holds lines reached in worker processes, the 80% floor is judged on it, and the total is within one point of the 90% measured on 2026-12-06
- [ ] Given the shard outputs, when the noise gate runs, then it judges them once against tools/test-noise-baseline.json's real total, unchanged, and gives the verdict the push gate gives on the same commit
- [ ] Given the weekly scheduled workflow, when it runs, then it runs the skill suite under unittest discover and this repository's backlog-record tests, and the per-push jobs run neither
- [ ] Given a prune batch, when it lands, then every deleted test's pinned function shows the same mutation kill count under mutation.py run as before, no Verify selector names a deleted test, and the commit states the test counts before and after

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-06 | sdlc-studio | Raised |
