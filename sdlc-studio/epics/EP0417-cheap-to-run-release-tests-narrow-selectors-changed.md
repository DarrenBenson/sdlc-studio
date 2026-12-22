# EP0417: Cheap-to-run release tests: narrow selectors, changed-only verify, solo retry, CI reuse, load-tolerant tests

> **Status:** In Progress
> **Derived Point Total:** 29
> **Parent:** CR0793
> **Created:** 2026-12-20
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Size:** XL

## Summary

Decomposed from CR0793. Delivers the work CR0793 requested.

## Story Breakdown

- [x] [US1466: `verify_ac` lint warns on a new whole-suite Verify line, names the narrower form, and refuses it when armed unless an escape names why](../stories/US1466-verify-ac-lint-warns-on-a-new-whole.md)
- [x] [US1467: The story template and the testing reference steer each executable criterion to a named test or tag](../stories/US1467-the-story-template-and-the-testing-reference-steer.md)
- [x] [US1468: gate.py --release verifies only the criteria reached by files changed since the last green full verify, always running a criterion whose test file changed](../stories/US1468-gate-py-release-verifies-only-the-criteria-reached.md)
- [x] [US1469: The release report names the verify mode, its base commit and the count not run, and --full or the configured schedule runs the whole corpus](../stories/US1469-the-release-report-names-the-verify-mode-its.md)
- [x] [US1470: A criterion red in the parallel release pass is retried alone with a scaled timeout and reported as flaky under load, with the load read, instead of failing the lane](../stories/US1470-a-criterion-red-in-the-parallel-release-pass.md)
- [x] [US1471: With CI reuse configured, a criterion covered by a green CI run on the same tree is recorded as verified by reference to that run, never as executed](../stories/US1471-with-ci-reuse-configured-a-criterion-covered-by.md)
- [x] [US1472: The testing reference and the builder and reviewer checklists state load tolerance and no live identifiers, and an armed lint refuses a test naming a forbidden identifier](../stories/US1472-the-testing-reference-and-the-builder-and-reviewer.md)
- [x] [US1473: The release verify lane is measured before and after CR0793 and the figures are recorded beside the CR's evidence](../stories/US1473-the-release-verify-lane-is-measured-before-and.md)
- [ ] [US1484: The release verify lane's after figures are taken from the v6.8 cut's release gate](../stories/US1484-the-release-verify-lane-s-after-figures-are.md)

## Acceptance Criteria (Epic Level)

- [ ] A Verify line written after this ships that runs a whole suite is warned by `verify_ac lint`, naming the narrower form, and refused when the config key arms it; a recorded escape lets a genuine whole-suite criterion through
- [ ] `gate.py --release` in changed-only mode runs only the criteria reached by the change since the last full green, the report names the mode, base and count not run, and `--full` and the schedule run everything; a criterion whose selected test file changed is always run
- [ ] A criterion red in the parallel pass and green when retried alone is reported as flaky under load with the load read, and does not fail the lane; a criterion red alone still fails it
- [ ] With CI reuse configured and a green CI run on the same tree, a covered criterion is recorded as verified by reference to the run id and never as executed; on a different tree nothing is reused
- [ ] The testing reference and the builder and reviewer checklists state the load-tolerance and no-live-identifier rules, and the config-armed lint refuses a test file matching a forbidden-identifier pattern
- [ ] The release gate is measured on a consuming project before and after, and the figures are recorded beside the evidence above rather than claimed

> Carried from the request. Author each story's own ACs against its
> slice while grooming - these are the epic's completion bar, not any
> single story's.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-20 | sdlc-studio | Created via `new` (deterministic) |
