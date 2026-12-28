# EP0390: A lane's state after a refusal, a cap or a stale brief is answered by a shipped command, not a hand fix

> **Status:** In Progress
> **Derived Point Total:** 37
> **Parent:** CR0762
> **Created:** 2026-12-06
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Size:** XL

## Summary

Decomposed from CR0762. Delivers the work CR0762 requested.

## Story Breakdown

- [x] [US1376: drive step and lane brief never offer a unit whose Depends on are open, a unit added by batch add included](../stories/US1376-drive-step-and-lane-brief-never-offer-a.md)
- [x] [US1377: A shipped command clears an in-flight lane marker whose agent never spawned or whose unit is terminal, and resume names it stale](../stories/US1377-a-shipped-command-clears-an-in-flight-lane.md)
- [x] [US1378: drive step takes a verifier timeout, and a lane accept whose verdict is recorded but whose transition did not run resumes](../stories/US1378-drive-step-takes-a-verifier-timeout-and-a.md)
- [ ] [US1379: After lane accept records a REJECT, drive step prints the repair brief rather than refusing the unit as recorded](../stories/US1379-after-lane-accept-records-a-reject-drive-step.md)
- [x] [US1380: A unit carried at the review cap keeps its round count when batch add re-adds it, so a further round needs a ruling](../stories/US1380-a-unit-carried-at-the-review-cap-keeps.md)
- [x] [US1381: lane land's commit timeout is a setting that scales with the modules the commit selects](../stories/US1381-lane-land-s-commit-timeout-is-a-setting.md)
- [x] [US1382: A commit that files a bug, story, CR or RFC selects the shell-hazard corpus scan](../stories/US1382-a-commit-that-files-a-bug-story-cr.md)
- [x] [US1383: Drive's paperwork commit carries the derived close of the story's epic and request, and reconcile settle settles a request-derivable close](../stories/US1383-drive-s-paperwork-commit-carries-the-derived-close.md)
- [ ] [US1384: An all-manual unit reaches Done through drive step, its Verified markers written from the recorded verdict](../stories/US1384-an-all-manual-unit-reaches-done-through-drive.md)
- [x] [US1385: A repair agent spawned fresh into a recreated worktree is priced under its own agent id](../stories/US1385-a-repair-agent-spawned-fresh-into-a-recreated.md)
- [ ] [US1386: lane return judges a staged-only lane inside its worktree, so the lane's new tests are present](../stories/US1386-lane-return-judges-a-staged-only-lane-inside.md)
- [x] [US1387: drive step lists no unit of an earlier closed run as awaiting a verdict](../stories/US1387-drive-step-lists-no-unit-of-an-earlier.md)
- [x] [US1388: The review brief's verdict contract shows a BLOCKING item with its tag first, by example](../stories/US1388-the-review-brief-s-verdict-contract-shows-a.md)
- [x] [US1389: `file_finding.py`'s shell-hazard check reads the acs and options fields](../stories/US1389-file-finding-py-s-shell-hazard-check-reads.md)
- [ ] [US1390: sprint cost --anatomy and the sprint report price every session of a run handed over under D0682](../stories/US1390-sprint-cost-anatomy-and-the-sprint-report-price.md)

## Acceptance Criteria (Epic Level)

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

> Carried from the request. Author each story's own ACs against its
> slice while grooming - these are the epic's completion bar, not any
> single story's.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-06 | sdlc-studio | Created via `new` (deterministic) |
