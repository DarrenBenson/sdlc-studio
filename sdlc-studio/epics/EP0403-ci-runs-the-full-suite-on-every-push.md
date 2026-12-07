# EP0403: CI runs the full suite on every push in about ten minutes, with every check it makes today still made

> **Status:** In Progress
> **Derived Point Total:** 35
> **Parent:** CR0773
> **Created:** 2026-12-06
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Size:** XL

## Summary

Decomposed from CR0773. Delivers the work CR0773 requested.

## Story Breakdown

- [x] [US1422: The CI coverage run uses coverage's sysmon core on Python 3.12 and later, and the 3.10 floor job prints no coverage warning](../stories/US1422-the-ci-coverage-run-uses-coverage-s-sysmon.md)
- [ ] [US1423: The ci job splits into parallel jobs for the skill suite with coverage and bandit, tools/tests, and lint with the portable gate and the 3.10 floor, each failing on its own status](../stories/US1423-the-ci-job-splits-into-parallel-jobs-for.md)
- [ ] [US1424: The skill suite runs as a sharded matrix in CI, and one combine job judges the noise gate and the coverage floor over every shard](../stories/US1424-the-skill-suite-runs-as-a-sharded-matrix.md)
- [x] [US1425: A weekly scheduled CI job runs the skill suite under unittest discover, so the runner-split class stays checked off the per-push path](../stories/US1425-a-weekly-scheduled-ci-job-runs-the-skill.md)
- [ ] [US1426: The push gate's full-suite lane and CI record per-test durations, so a shard split or a speed cut reads measured cost](../stories/US1426-the-push-gate-s-full-suite-lane-and.md)
- [ ] [US1427: Prune the exact duplicate tests, the double run by import, the deleted-module guards and a stale assertion, each mutation-checked](../stories/US1427-prune-the-exact-duplicate-tests-the-double-run.md)
- [ ] [US1428: The repeated whole-repo scans in the retired-feature test modules run once, beside the pre-commit lanes that already enforce them](../stories/US1428-the-repeated-whole-repo-scans-in-the-retired.md)
- [ ] [US1429: Tests of this repository's own backlog records carry a marker, run in the weekly job and stay out of the per-push plan](../stories/US1429-tests-of-this-repository-s-own-backlog-records.md)
- [ ] [US1430: A check of a pure function calls it directly instead of running a whole close or sprint, in the slowest modules by measured duration](../stories/US1430-a-check-of-a-pure-function-calls-it.md)
- [ ] [US1431: Tests that need a committed git repository copy one shared pre-built fixture instead of running git init and commits each time](../stories/US1431-tests-that-need-a-committed-git-repository-copy.md)
- [x] [US1432: config.get parses each config file once per content, so a close or sprint run reads its settings without re-parsing YAML on every key](../stories/US1432-config-get-parses-each-config-file-once-per.md)

## Acceptance Criteria (Epic Level)

- [ ] Given three consecutive pushes to main after this request lands, when their Lint runs are read with `gh run list --workflow lint.yml`, then each run's wall time is 15 minutes or less, and each ran the whole skill suite and tools/tests
- [ ] Given the sharded CI run, when the combine job reads the coverage data, then one combined report holds lines reached in worker processes, the 80% floor is judged on it, and the total is within one point of the 90% measured on 2026-12-06
- [ ] Given the shard outputs, when the noise gate runs, then it judges them once against tools/test-noise-baseline.json's real total, unchanged, and gives the verdict the push gate gives on the same commit
- [ ] Given the weekly scheduled workflow, when it runs, then it runs the skill suite under unittest discover and this repository's backlog-record tests, and the per-push jobs run neither
- [ ] Given a prune batch, when it lands, then every deleted test's pinned function shows the same mutation kill count under mutation.py run as before, no Verify selector names a deleted test, and the commit states the test counts before and after

> Carried from the request. Author each story's own ACs against its
> slice while grooming - these are the epic's completion bar, not any
> single story's.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-06 | sdlc-studio | Created via `new` (deterministic) |
