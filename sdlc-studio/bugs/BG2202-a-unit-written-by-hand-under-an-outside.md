# BG2202: A unit written by hand under an outside request runs its shell checks

> **Status:** Fixed
> **Severity:** Low
> **Points:** 2
> **Affects:** .claude/skills/sdlc-studio/scripts/verify_ac.py, .claude/skills/sdlc-studio/scripts/critic.py, .claude/skills/sdlc-studio/scripts/sprint.py, .claude/skills/sdlc-studio/scripts/gate.py, .claude/skills/sdlc-studio/scripts/tests/test_verify_ac.py, .claude/skills/sdlc-studio/scripts/tests/test_trust_fields.py, .claude/skills/sdlc-studio/reference-verify.md, .claude/skills/sdlc-studio/reference-scripts-verify.md, .claude/skills/sdlc-studio/help/gate.md, .claude/skills/sdlc-studio/help/arguments.md
> **Origin:** pre-existing (before 2026-12)
> **Evidence:** engineering's third review of BG2142, sdlc-studio/reviews/verdicts/BG2142/9cd7b57228ef-47f14c5d.txt; `verify_ac.py`:3399
> **Created:** 2026-12-24
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01MAHA74 - raised during the run, 2026-12-24T08:20:02Z

## Summary

`verify_ac.py run` refuses the `shell` criteria of a unit stamped `Provenance: external`, and reads the unit's own stamp only. A unit written by hand that delivers a stamped request, and has no stamp itself, is fenced as outside text in a brief, yet its `shell` lines run. Refining a request hands its stamp down, so this takes a unit written by hand. The answer was the same before BG2142.

The review found the same gap for a story whose `Delivers` names a request that no file carries: nothing can say whether that request came from outside, and the story's checks run. It was so before, and this repair does not change it.

## Reach

- `.claude/skills/sdlc-studio/scripts/verify_ac.py`

## Steps to Reproduce

1. Stamp CR0001 `Provenance: external`.
2. Write US0003 by hand with `Delivers: CR0001`, no stamp and a `shell` Verify line.
3. Run `verify_ac.py run --id US0003 --dry-run`: the shell line runs.

## Proposed Fix

Let `shell_allowed_for` ask the same question the brief's fence asks: is the unit, or a request it delivers, stamped external.

## Acceptance Criteria

- [ ] **AC1 (invariant)** A Verify line of a unit that delivers a stamped request is held as one of a stamped unit is: it runs, and its tests are collected, only as BG2203 allows, or with `--allow-external`
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_verify_ac.py::ProvenanceStampTests::test_a_story_that_delivers_a_stamped_request_is_read_as_outside_text
  - **Verified:** yes (2026-12-24)
- [ ] **AC2** The same holds for a story named by its path, judged by the revert check, or measured for line coverage, from a folder outside its project
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_trust_fields.py::StampTests::test_a_command_run_from_elsewhere_holds_a_story_of_an_outside_request
  - **Verified:** yes (2026-12-24)
- [ ] **AC3** A unit whose requests carry no stamp runs its checks as before
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_verify_ac.py::ProvenanceStampTests::test_a_story_that_delivers_a_stamped_request_is_read_as_outside_text
  - **Verified:** yes (2026-12-24)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-24 | sdlc-studio | Filed |
| 2026-12-24 | Claude (v6.8 run 5) | Criteria given their test, and Affects widened: `critic.py` reads what a unit delivers, for the briefs and the runner alike |
| 2026-12-24 | Claude (v6.8 run 5) | Round 1 review: the request is looked for in the story's own project as well as the one the command is run from, and the help pages say so |
| 2026-12-24 | Claude (v6.8 run 5) | Round 2 review: the coverage run looks in the story's own project too, and tests hold the stamp sweeps and the lint; a request that no file carries is recorded above, to be filed on its own once this closes |
