# EP0396: Drive and the verifier read the machine's load before they start or judge work

> **Status:** In Progress
> **Derived Point Total:** 10
> **Parent:** CR0769
> **Created:** 2026-12-06
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Size:** L

## Summary

Decomposed from CR0769. Delivers the work CR0769 requested.

## Story Breakdown

- [x] [US1403: drive step reads the load average and outside test runs before it starts an agent, with a threshold and mode in config and a faked-load fixture for each branch](../stories/US1403-drive-step-reads-the-load-average-and-outside.md)
- [ ] [US1404: The lane brief states the load it read and, over the threshold, tells the agent to run test modules one at a time](../stories/US1404-the-lane-brief-states-the-load-it-read.md)
- [ ] [US1405: `verify_ac` names load as the probable cause of a timeout under load and records it apart from a failure](../stories/US1405-verify-ac-names-load-as-the-probable-cause.md)

## Acceptance Criteria (Epic Level)

- [ ] Before `drive step` prints the instruction to start a builder or reviewer, it reads the machine's load average and the test runs in progress outside this repository; over a configured threshold it names them and the load, then waits, warns or carries on as a config key says (wait, warn or off)
- [ ] The lane brief states the load and the outside test runs it read when it was printed, and over the threshold tells the agent to run test modules one at a time with generous timeouts
- [ ] `verify_ac.py run` names load as the probable cause when a verifier times out while the load average is over the threshold, with the load it read, and the recorded run keeps a timeout under load apart from a failure
- [ ] The threshold and the mode are in config-defaults.yaml and reference-config.md, and a fixture with a faked load reading pins each branch (under, over with wait, over with warn, off)

> Carried from the request. Author each story's own ACs against its
> slice while grooming - these are the epic's completion bar, not any
> single story's.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-06 | sdlc-studio | Created via `new` (deterministic) |
