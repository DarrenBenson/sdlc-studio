# CR-0769: Drive checks the machine's load and other projects' test runs before it starts a builder or reviewer, and a verifier timeout under load says so

> **Status:** In Progress
> **Decomposed-into:** EP0396
> **Priority:** Medium
> **Type:** Improvement
> **Size:** M
> **Affects:** .claude/skills/sdlc-studio/scripts/lib/drive.py, .claude/skills/sdlc-studio/scripts/lib/lanes.py, .claude/skills/sdlc-studio/scripts/sprint.py, .claude/skills/sdlc-studio/scripts/verify_ac.py, .claude/skills/sdlc-studio/templates/config-defaults.yaml, .claude/skills/sdlc-studio/reference-config.md, .claude/skills/sdlc-studio/reference-sprint.md, .claude/skills/sdlc-studio/scripts/tests/test_sprint.py, .claude/skills/sdlc-studio/scripts/tests/test_verify_ac.py
> **Evidence:** RUN-01M8XZ1C, 2026-12-04: another project's end-to-end and unit test jobs held this machine at a load average of 15 to 30. BG1808's round-3 builder saw `verify_ac.py run --id BG1808 --dry-run` time out on AC2 and AC3 (`test_resume_cache_warm.py` took 280 s run serially, and up to 521 s for the reviewer), and its `-n 6` run of the 185 modules the commit selects hung for 76 minutes. That project's own sprint lost two review rounds, about $10 to $15, to test timeouts caused by this repo's runs. The load is stated only as prose in the orchestrator's builder and reviewer rules, which LL0027 says is the weak form.
> **Date:** 2026-12-04
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01M8XZ1C - raised during the run, 2026-12-04T16:12:47Z

## Summary

Several projects run sprints on one machine, and nothing in sdlc-studio looks at load from outside its own repository. Drive starts a builder or reviewer whatever the load, the lane brief does not say the machine is busy, and `verify_ac.py` reports a verifier that ran past its timeout under load exactly as it reports one that failed. So a busy machine shows up as review rejections, refused landings and handoffs, each paid for in another agent round, and the only mitigation is a sentence in an orchestrator's private rules file. The operator ruled (D0688) that the tooling should check, as LL0027 asks of any rule that matters.

## Impact

Every project that shares a machine with another project's agents or test jobs: rounds lost to timeouts cost a full repair and re-review each, and the sprint report books them as review findings rather than load.

## Acceptance Criteria

- [ ] Before `drive step` prints the instruction to start a builder or reviewer, it reads the machine's load average and the test runs in progress outside this repository; over a configured threshold it names them and the load, then waits, warns or carries on as a config key says (wait, warn or off)
- [ ] The lane brief states the load and the outside test runs it read when it was printed, and over the threshold tells the agent to run test modules one at a time with generous timeouts
- [ ] `verify_ac.py run` names load as the probable cause when a verifier times out while the load average is over the threshold, with the load it read, and the recorded run keeps a timeout under load apart from a failure
- [ ] The threshold and the mode are in config-defaults.yaml and reference-config.md, and a fixture with a faked load reading pins each branch (under, over with wait, over with warn, off)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-04 | sdlc-studio | Raised |
