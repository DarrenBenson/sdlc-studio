# CR-0762: A lane's state after a refusal, a cap or a stale brief is answered by a command, not a hand fix: run thirty's drive, accept and land frictions

> **Status:** In Progress
> **Supersedes:** CR0770
> **Decomposed-into:** EP0390, EP0401
> **Priority:** High
> **Type:** Improvement
> **Size:** L
> **Affects:** .claude/skills/sdlc-studio/scripts/sprint.py, .claude/skills/sdlc-studio/scripts/lib/drive.py, .claude/skills/sdlc-studio/scripts/lib/lanes.py, .claude/skills/sdlc-studio/scripts/critic.py, .claude/skills/sdlc-studio/scripts/reconcile.py, .claude/skills/sdlc-studio/scripts/file_finding.py, .claude/skills/sdlc-studio/scripts/gate.py, .claude/skills/sdlc-studio/reference-sprint-toolchain.md, .claude/skills/sdlc-studio/scripts/tests/test_sprint.py, .claude/skills/sdlc-studio/scripts/tests/test_critic.py, .claude/skills/sdlc-studio/scripts/tests/test_reconcile.py, .claude/skills/sdlc-studio/scripts/tests/test_file_finding.py, .claude/skills/sdlc-studio/scripts/tests/test_gate.py
> **Evidence:** sdlc-studio/.local/run-notes-RUN-01M8SNP2.md (frictions, sessions 2 to 4); drive logs under sdlc-studio/.local/drive/ for US1372, US1373, US1375, BG1802, BG1803
> **Date:** 2026-12-03
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01M8SNP2 - raised during the run, 2026-12-03T08:36:21Z

## Summary

Run RUN-01M8SNP2 (v6.6.0) finished several units by hand because a shipped command refused, timed out or reported stale state, and each costs an orchestrator turn and often a builder or reviewer resume, the coordination overhead D0666 names as v6.6's cost lever. Observed: (1) `drive step` offered US1375's build prompt while seven of its Depends on were open, and a unit added by `batch add` joins a wave without its dependencies; (2) no command clears an in-flight lane marker whose agent was never spawned or whose unit is terminal, so `resume` said to await US1375 and `lane brief` called BG1803 (Fixed) in flight; (3) `drive step` takes no verifier timeout, and a `lane accept` whose verdict was recorded but whose transition timed out cannot be resumed (BG1803 finished with `verify_ac` --timeout 5400 and transition.py by hand); (4) after `lane accept` records a REJECT, `drive step` refuses the unit as already recorded and the repair needs `lane brief --repair` by hand (US1372, US1373); (5) drive carries a unit at the review cap before the operator can rule, and `batch add` re-adding it resets its round count, so `review.max_rounds` can be passed without a ruling (BG1802, D0681); (6) lane land's 1800 s commit timeout is hardcoded in lib/lanes.py and stopped US1370 twice under load; (7) a commit that files an artefact does not select the shell-hazard corpus scan, so a filing's double space reached CI (BG1804's filing, CI run 46932825066); (8) drive's paperwork commit closes a story but leaves its epic's or request's derived close to the next commit, which the reconcile lane refuses, and `reconcile settle` does not settle it (CR0721, CR0723); (9) an all-manual docs unit stops at accept with no tool to write its Verified markers from the recorded verdict (US1279); (10) a repair agent spawned fresh into a recreated worktree is priced under the original agent's id only; (11) the toolchain runbook orders `lane return` before `lane land`, but return verifies at the root, so a staged-only lane's new tests are absent and it records a blocked reading (US1375); (12) `drive step` lists a unit from an earlier closed run as awaiting a verdict (US1354), so --unit is needed; (13) two reviewers put BLOCKING tags at the end of an item and `critic.py record` refused the verdict, which the brief's contract does not show by example; (14) `file_finding.py`'s hazard check does not read the acs and options fields (US1368 review, pre-existing).

## Impact

Every project running sprints with `sprint drive` or `sprint lane`: each item is an orchestrator turn, and often an agent resume, paid for no defect caught, and items (5) and (7) let a review cap or a hazard pass unseen.

## Acceptance Criteria

- [ ] `sprint drive step` and `sprint lane brief` never offer or brief a unit whose Depends on are not Done or Fixed, including a unit added by `batch add`
- [ ] A shipped command clears an in-flight lane marker whose agent was never spawned or whose unit is terminal, and `sprint resume` names such a marker stale rather than saying to await it
- [ ] `sprint drive step` takes a verifier timeout, and a `lane accept` whose verdict is recorded but whose transition did not run can be resumed
- [ ] After `lane accept` records a REJECT, `sprint drive step` prints the repair brief instead of refusing the unit as already recorded
- [ ] A unit carried at the review cap keeps its round count when `batch add` re-adds it, so it records a further round only with `--ruling`
- [ ] `sprint lane land`'s commit timeout is a setting, or scales with the commit's selected modules
- [ ] A commit that files a bug, story, CR or RFC selects the shell-hazard corpus scan
- [ ] Drive's paperwork commit carries the derived close of the story's epic and request, and `reconcile settle` settles a request-derivable close
- [ ] An all-manual unit reaches Done through `sprint drive step` with its Verified markers written from the recorded verdict
- [ ] A repair agent spawned fresh into a recreated worktree is priced under its own agent id
- [ ] `lane return` judges a staged-only lane in its worktree, or the toolchain runbook orders it after the land
- [ ] `sprint drive step` lists no unit of an earlier closed run as awaiting a verdict
- [ ] The review brief's verdict contract shows a BLOCKING item with its tag first, by example
- [ ] `file_finding.py`'s shell-hazard check reads the acs and options fields
- [ ] `sprint cost --anatomy` and the sprint report price every session of a run handed over under D0682, not only the newest session's transcripts

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-03 | sdlc-studio | Raised |
| 2026-12-03 | Claude (orchestrator) | Added the meter criterion: at run thirty's close `sprint cost --anatomy` priced only the newest of the run's three sessions ($14.50 of $132.47) |
