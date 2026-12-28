# CR-0793: Write tests that are cheap to run at release: narrow Verify selectors at authoring, a test budget at refine, a changed-only release verify with a periodic full run, solo retry of reds, CI reuse, and load-tolerant tests

> **Status:** In Progress
> **Unrefined:** none
> **Decomposed-into:** EP0417, US1484, BG2228, BG2229, BG2246, EP0422
> **Created:** 2026-12-17
> **Created-by:** sdlc-studio new
> **Raised-by:** claude; human; v1
> **Affects:** .claude/skills/sdlc-studio/scripts/verify_ac.py, .claude/skills/sdlc-studio/scripts/gate.py, .claude/skills/sdlc-studio/scripts/sprint.py, .claude/skills/sdlc-studio/templates/config-defaults.yaml, .claude/skills/sdlc-studio/reference-config.md, .claude/agents/sdlc-builder.md, .claude/agents/sdlc-reviewer.md, .claude/skills/sdlc-studio/reference-test-best-practices.md, .claude/skills/sdlc-studio/reference-test-e2e-guidelines.md, .claude/skills/sdlc-studio/templates/core/story.md
> **Priority:** High
> **Type:** Improvement
> **Evidence:** A consuming TypeScript project (vitest unit and integration, Playwright end-to-end, about 970 executable criteria), releases of 08/12 to 17/12/2026. Figures from its release logs; project name generalised.

## Summary

A consuming project's release gate now costs more than the work it gates. Four problems, all in how tests are written and how the gate runs them:

1. Whole-suite criteria. The verify lane reruns every Done story's criteria: about 1.7 hours on a 16-core workstation and 3 to 5 hours on a 4-core CI host. Many criteria are `shell npm test` or a whole end-to-end spec, so the same suites run dozens of times in one gate.
2. False reds under load. At load averages of 17 to 24, timing-sensitive tests fail. One gate reported 22 red criteria; all 161 criteria of the red stories passed when run one at a time. Each red cost a manual solo rerun, and before that a whole gate rerun. One release slipped by more than a day.
3. CI and the gate duplicate each other. CI on the release commit had already run lint, types, unit, integration, end-to-end and visual suites green. The gate then ran the same suites again through the criteria and took nothing from CI.
4. Tests named live-system identifiers (real device ids from the production system). A rename in the live system broke tests that should only know fixtures, and nothing flags it.

Existing work this builds on and does not repeat:

- CR0638 (vitest batch path, In Progress) cuts spawn cost but still runs every criterion.
- CR0660 (parallel release gate, Complete) shortens the lane, but parallel load is what makes timing-sensitive tests go red.
- CR0769 (load check at drive, In Progress) covers builder and reviewer starts and labels a timeout under load. It does not retry a red in the release gate.
- CR0395 (batch-scoped verify) and CR0340 (skip the suite for irrelevant changes), both Complete, are the scoping primitives a changed-only release can reuse.
- CR0584 was retired (D0265, D0259) because rewriting selectors on closed artefacts is ceremony. This CR is forward-only: it changes how new criteria and tests are written and how the gate runs them. It asks for no rewrite of closed stories.

Proposed changes:

1. Narrow selectors at authoring. The story template, refine and `artifact.py new` steer each executable criterion to a named test or tag (a pytest node, vitest `-t`, Playwright `--grep @tag`). `verify_ac lint` warns on a new Verify line that runs a whole suite (`npm test`, `npx vitest run` with no file or `-t`, `npx playwright test` with no spec or grep, a bare pytest module), and refuses it when a config key arms it, unless an escape names why the subject is the whole suite.
2. A test budget and duplication check at refine. Each story states the tests it expects to add by tier (unit, integration, end-to-end) and its predicted verify cost. Refine and `sprint plan` warn when a criterion would add an end-to-end spec where a unit test proves the claim, and when two open criteria select the same test (extending CR0433's ratchet to creation time, not adding a second lint). The testing reference prefers journey-style end-to-end specs: one spec per user journey with shared setup, tagged per criterion, over one spec per criterion.
3. Changed-only release verify, with a periodic full run. `gate.py --release` by default verifies only the criteria whose selected tests are reached by files changed since the last green full verify, and runs the whole corpus on a schedule (config: weekly, or every N releases) and on demand (`--full`). The report states the mode, the base commit and the count not run, so a changed-only green never reads as a full green.
4. Automatic solo retry of reds. A criterion red in the parallel pass is retried alone, with its timeout scaled by a config factor, before the lane fails. First-pass red and solo green is reported as flaky under load, with the load average read (CR0769's probe), and does not fail the lane. A criterion that flakes on N releases is listed for a bug. Red when run alone fails as today.
5. Reuse CI's green. When the release commit has a green CI run on the same tree, a criterion whose selector is covered by a CI job (a config map from job to suites or tags) is recorded as verified by reference to that run id and commit, never as executed. A different tree turns reuse off. Opt-in.
6. Load-tolerant tests and no live identifiers. The testing reference and the builder and reviewer checklists add: no fixed sleeps or wall-clock assertions (fake timers, or polling with a generous deadline); timeouts scaled by one environment factor; tests name fixture identifiers only, never live-system ones (hostnames, device ids, account ids). A config-armed lint refuses a test file matching a project-supplied list of forbidden live-identifier patterns.

Interacting requirements, each to be resolved in its story: CR0638/EP0319 (tagged selectors from item 1 must batch through its vitest path); CR0660/EP0296 (item 4's retry runs after the parallel pass); CR0769/EP0396 (item 4 reuses its load probe and threshold, not a second one); CR0395 and CR0340 (item 3 reuses their scoping and relevance rules); CR0433 (item 2 extends the duplicate-selector ratchet); CR0584, D0259 and D0265 (forward-only); the verify freshness rule and Done-means-verified doctrine (items 3 and 5 keep "not in scope" and "verified by reference" apart from "ran green", and `reconcile --verify` still fails on no or stale); the consuming-project AGENTS.md template's pre-release gate wording.

## Impact

Every consuming project's release and this repository's own corpus from here on. For the evidence project, a typical release gate drops from hours (about 1.7 hours on a 16-core workstation, from its release logs of 08/12 to 17/12/2026) to a figure not yet measured (changed-only plus CI reuse; see Release verify lane: before and after), a red that is only load costs one automatic retry rather than a manual rerun and a lost day, and new stories stop adding whole-suite criteria.

## Acceptance Criteria

- [ ] A Verify line written after this ships that runs a whole suite is warned by `verify_ac lint`, naming the narrower form, and refused when the config key arms it; a recorded escape lets a genuine whole-suite criterion through
  - **Verify:** manual run the lint over a fixture story with a whole-suite line, a narrowed line and an escaped line, armed and unarmed
- [ ] Refine and `sprint plan` print each story's test budget by tier and predicted verify cost, and warn on an end-to-end-per-criterion pattern and on two open criteria sharing one selector
  - **Verify:** manual run refine and sprint plan on a fixture with each pattern and read the warnings
- [ ] `gate.py --release` in changed-only mode runs only the criteria reached by the change since the last full green, the report names the mode, base and count not run, and `--full` and the schedule run everything; a criterion whose selected test file changed is always run
  - **Verify:** manual run both modes on a fixture repository with one changed test file and compare the reports
- [ ] A criterion red in the parallel pass and green when retried alone is reported as flaky under load with the load read, and does not fail the lane; a criterion red alone still fails it
  - **Verify:** manual run the lane on a fixture with one load-flaky and one truly red criterion
- [ ] With CI reuse configured and a green CI run on the same tree, a covered criterion is recorded as verified by reference to the run id and never as executed; on a different tree nothing is reused
  - **Verify:** manual run the gate against a stubbed CI result for the same and a different tree
- [ ] The testing reference and the builder and reviewer checklists state the load-tolerance and no-live-identifier rules, and the config-armed lint refuses a test file matching a forbidden-identifier pattern
  - **Verify:** manual read the reference and checklists, and run the lint on a fixture test that names a forbidden identifier
- [ ] The release gate is measured on a consuming project before and after, and the figures are recorded beside the evidence above rather than claimed
  - **Verify:** manual read the recorded before and after timings

### Not yet met for the evidence project, 2026-12-25

After v6.8.0 was published, the third, fourth and fifth criteria above were tried against its tag in throwaway projects. They do not yet hold for a project like the one in Evidence, which is TypeScript with vitest and Playwright:

- **Third, changed-only verify:** every story runs again, because only bare pytest lines in this repository's own two test folders are scoped (BG2228).
- **Fourth, lone retry:** a red vitest or shell criterion, or a pytest line with an option, is counted red with no second run (BG2229).
- **Fifth, CI reuse:** a story with any such line is run and never taken by reference. Read from the code, not run (BG2229).

This request stays In Progress until both are fixed.

## Measurement

Recorded by US1473 on 2026-12-22. Every figure names its source. A figure not measured is marked "not measured", never estimated. The release verify lane is measured on the gate host devserver1 (8 cores by `nproc`, 2026-12-22).

### Release verify lane: before and after

| Run | Mode | Wall-clock | Criteria run | Not run | Reused by reference | Host (cores) | Date | Commit |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Before | full | 1930 s | 3756 executable (479 manual) over 1465 stories | 0 | 0 | devserver1 (8) | 2026-12-17 | 5b5e27ce0 |
| After, full | full | 2503 s | 3849 executable (484 manual) over 1485 stories | 0 | 0 | devserver1 (8) | 2026-12-25 | dbf3a216f |
| After, changed-only | changed-only | not measured | not measured | not measured | not measured | devserver1 (8) | - | - |
| After, solo retry | n/a | not measured | not measured | not measured | not measured | devserver1 (8) | - | - |
| After, CI reuse | n/a | not measured | not measured | not measured | not measured | devserver1 (8) | - | - |

Before row: the verify lane of this repository's own v6.7.0 release gate on devserver1, `remote-gate.sh push --commit 5b5e27ce0 --release`, which recorded its green on 2026-12-17 at 17:55 UTC, before US1466 to US1471 landed (from 2026-12-21). The date is that of the green record (`sdlc-studio/.local/release-gate-green.json`) and the core count is devserver1's `nproc`. The timing and counts are the lane's own printed line, kept in `sdlc-studio/retros/evidence/release-gate-v6.7.0-verify-lane.txt`: 1930.2 s, 1465 stories, 3756 executable criteria and 479 manual. The whole gate took 2212.1 s. The lane walks stories only, so bug criteria are not in the count. It walks every story whatever its status, so 690 criteria failing on stories that claim no completion ran as well.

After, full row: the verify lane of the v6.8.0 cut's release gate, `remote-gate.sh push --commit dbf3a216f --release` on devserver1, begun on 2026-12-25 at 17:30 UTC. The timing and counts are the lane's own printed line, kept in `sdlc-studio/retros/evidence/release-gate-v6.8.0-verify-lane.txt`: 2503.4 s, 1485 stories, 3849 executable criteria and 484 manual. The whole gate took 2824.9 s. The lane was 573 s (30%) slower than the Before row on 93 more criteria (2%). The two runs do not say why: the pytest batch alone took 1665 s against 1113 s.

Not measured, and why. The gate before a tag always runs the full form (BG2159), so it leaves no story out and takes none from CI: it can say nothing of the changed-only or CI reuse rows. No criterion was reported flaky under load, so it shows no lone retry either. Nothing here shows a saving on this repository yet.

`~/sdlc-gate/run.holder` read stale on the morning of 2026-12-22; commit gates took `run.lock` normally later that day, so the lock is free for the cut's measurement.

### Figures that exist, and what they are

Not release-lane figures and not compared as such. Host devserver1, 8 cores.

| Figure | Wall-clock | Count | Commit | Source |
| --- | --- | --- | --- | --- |
| `run-suite all`, whole suite | 1340 s | 12047 passed | c863c2c15 (2026-12-16) | `~/sdlc-gate/local/ce73bb15b9fc47ec/suite-verdict.json` |
| push-boundary gate, `full-suite` lane | 1449.0 s | 12378 passed, 12 skipped, 847 modules | not recorded in the log | `~/sdlc-gate/local/ce73bb15b9fc47ec/boundary-last.log`, dated 2026-12-21 14:25 |
| push-boundary gate, whole gate | 1474.0 s | n/a | not recorded in the log | same file, its "gate cost" line |

The consuming project's figures in Evidence (about 1.7 hours on a 16-core workstation, 3 to 5 hours on a 4-core CI host) come from that project's release logs and are not re-measured here.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-17 | claude | Created via `new` (deterministic) |
| 2026-12-17 | Claude (v6.7 release) | Renumbered from CR-0792 on merge: CR-0792 was already minted on agentbox01's unpushed main for the story-review gap route (EP0415) |
| 2026-12-22 | claude (US1473) | Recorded the Measurement section: release-lane before and after not measured, pending on devserver1, with the figures that exist and their sources |
| 2026-12-22 | Claude (orchestrator) | US1473 repair: Before row filled from this repository's v6.7.0 release gate on devserver1, with its sources; After rows pending under the reworded AC3; Impact's rounded estimate replaced by its source |
| 2026-12-22 | Claude (orchestrator) | Before row's criteria count corrected after US1473's round-two qa REJECT (6381/1065/2770 counted Closed bugs and a loose regex); the counting method is now named. Unreviewed: US1473 is at the review cap, BG2122 carries it |
| 2026-12-22 | Claude (v6.8 run 4) | BG2122: the Before row now holds the release gate's own printed verify-lane figures; the earlier 2561 s and 6273 criteria came from a different gate and a different corpus |
| 2026-12-23 | Claude (orchestrator) | US1473 correction: the cut's gate runs the full form (BG2159), so the changed-only and CI reuse rows cannot come from it |
| 2026-12-25 | Claude (orchestrator) | The third to fifth criteria do not yet hold for a project like the one in Evidence: BG2228 and BG2229 filed as children |
| 2026-12-26 | Claude (v6.9 run 1) | US1484: the full after row filled from the v6.8.0 cut's release gate, and the other three marked not measured with the reason |
