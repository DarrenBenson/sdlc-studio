# CR-0789: Spike: a shared test-workspace builder, judged by replaying five fixed bugs before and after

> **Status:** Rejected
> **Closed reason:** Closed under the backlog ruling of 27/12/2026; the reason is its row in sdlc-studio/retros/evidence/v6.9-backlog-keep-or-close.md
> **Priority:** Medium
> **Type:** Improvement
> **Affects:** sdlc-studio/change-requests/
> **Date:** 2026-12-14
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** none open - raised outside a delivery batch, 2026-12-14T22:20:47Z

## Summary

Builders spend a large share of each unit writing scaffolding rather than the test that matters: each test module builds its own fake repository (an sdlc-studio/ tree, a git init, config files) and many still import the script under test with their own `spec_from_file_location` block instead of tests/loader.py, the loader CR0317 made the one authority. At d2121bf09, 179 test files call `spec_from_file_location` without importing loader, and a rough grep finds hand-built sdlc-studio trees in several hundred test files (the operator's own survey counted 187 fake-repo builders and 131 hand-rolled loaders: the counting differs, the pattern does not). This spike builds one test-workspace builder (a declarative fixture that makes a temporary project with named artefacts, config and optional git history, and loads scripts through loader.py) and measures whether it pays before anything is migrated. The brief's lessons digest is trimmed in the same spike to the lessons no gate enforces, since a lesson a gate already refuses costs tokens in every brief and changes nothing.

Method. Baseline: replay BG1967, BG1932, BG1941, BG1953 and BG1954 from their parent commits with today's brief and builder, recording per replay: tokens and cost, lines added by type (test scaffolding, test assertions, production code, docs), gate and hook refusals, review rounds, mutants killed and wall-clock minutes. Then build the workspace builder and the trimmed digest, and replay the same five again. Keep the builder if test lines fall by about 20% or more with no rise in refusals or review rounds; otherwise record the result and drop it. No existing test is migrated in this spike.

Interacting requirements, each to be resolved in the spike's stories: CR0317/US0190 (tests/loader.py is the one import authority: the builder loads through it, never beside it); gate.py's `_LOADER_NAME` selection (a module that loads a script must stay selectable when that script changes, so the builder's load path must be one `_LOADER_NAME` reads or the selection must learn it); `tools/test_census.py` attribute (each new module needs a census subject, TSD-2 in RV0031); tools/test-noise-baseline.json (the builder must not add diagnostic lines); the TSD's test conventions section (it names the builder once kept); `check_budgets` (the brief's size budget, which the digest trim moves); lessons.py `phase_digest` and critic.py brief (the digest's source and its one consumer).

## Impact

If the threshold is met, every later unit writes less scaffolding and its review reads less, cutting builder and reviewer tokens per point; if not, the measurement still prices the scaffolding cost for future planning.

## Acceptance Criteria

- [ ] the five baseline replays are recorded with tokens, cost, lines added by type, refusals, review rounds, mutants killed and minutes, each from its bug's parent commit
  - **Verify:** manual read the spike's results table for all five baseline rows and every field
- [ ] the workspace builder loads scripts only through tests/loader.py and stays selectable by gate.py's `_LOADER_NAME`, with a census subject and no new noise-baseline lines
  - **Verify:** manual run gate selection for a change to a script the builder loads and see the builder's tests selected, and check test_census and the noise baseline
- [ ] the five post-builder replays are recorded in the same fields, and the keep or drop decision states the test-line change and the refusal and round counts against the 20% threshold
  - **Verify:** manual read the post-builder rows and the decision line against the threshold
- [ ] the brief's lessons digest drops each lesson a named gate already enforces, and the brief stays within its `check_budgets` ceiling
  - **Verify:** manual compare the digest before and after against the gates named for each dropped lesson

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-14 | sdlc-studio | Raised |
