# BG2213: The GitHub sync tests print 26 lines of what they are testing on a passing run

> **Status:** Fixed
> **Severity:** Low
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/scripts/tests/test_github_sync.py, tools/test-noise-baseline.json
> **Origin:** pre-existing (before 2026-12)
> **Evidence:** the fourth push-gate rehearsal of v6.8 on devserver1, noise gate 104 of 104
> **Created:** 2026-12-24
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01MAHA74 - raised during the run, 2026-12-24T15:18:14Z

## Summary

`test_github_sync.py` runs `push` and the calls beneath it without taking their output, so a passing suite prints 26 of the 104 diagnostic lines the push gate allows for the whole suite. The fourth push-gate rehearsal of v6.8 measured 104 of 104, so one more line from any change would refuse a push whose tests all pass. Test only: no shipped code is wrong.

## Reach

- `.claude/skills/sdlc-studio/scripts/tests/test_github_sync.py`

## Steps to Reproduce

1. Run `python3 -m unittest tests.test_github_sync` from the scripts folder.
2. Every test passes, and the lines of the pushes they make are printed.

## Proposed Fix

Take the output of each call in the tests, and lower the module's entry in the noise record to what is left.

## Acceptance Criteria

- [ ] **AC1 (invariant)** A passing run of the GitHub sync tests prints no line of its own
  - **Verify:** shell python3 -m unittest discover -s .claude/skills/sdlc-studio/scripts/tests -t .claude/skills/sdlc-studio/scripts -p test_github_sync.py 2>&1 | python3 tools/test_noise.py --budget tools/test-noise-baseline.json --select test_github_sync
  - **Verified:** yes (2026-12-25)
- [ ] **AC2** Every test still judges what it did, and what a push says on stderr is asserted line by line, so a warning nobody expects still fails
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_github_sync.py
  - **Verified:** yes (2026-12-25)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-24 | sdlc-studio | Filed |
| 2026-12-24 | Claude (v6.8 run 5) | Test only. The module's entry in the noise record goes from 26 to 0; the suite's limit of 104 is not changed |
| 2026-12-24 | Claude (v6.8 run 5) | Round 1 review: each push names every line it says on stderr, so taking the output hides no new one |
| 2026-12-24 | Claude (v6.8 run 5) | Round 2 review: the two refused pushes are held to every whole line they say too, and a report line no test knows fails |
