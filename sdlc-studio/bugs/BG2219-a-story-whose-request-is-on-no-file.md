# BG2219: A story whose request is on no file runs its shell checks

> **Status:** Fixed
> **Severity:** Low
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/scripts/verify_ac.py,.claude/skills/sdlc-studio/scripts/gate.py,.claude/skills/sdlc-studio/scripts/tests/test_verify_ac.py,.claude/skills/sdlc-studio/reference-verify.md,.claude/skills/sdlc-studio/reference-scripts-verify.md,.claude/skills/sdlc-studio/help/arguments.md,.claude/skills/sdlc-studio/help/gate.md,.claude/skills/sdlc-studio/scripts/tests/test_gate.py,.claude/skills/sdlc-studio/scripts/refine.py,.claude/skills/sdlc-studio/scripts/tests/test_trust_fields.py
> **Origin:** pre-existing (before 2026-12)
> **Evidence:** the third qa review of BG2202, sdlc-studio/reviews/verdicts/BG2202/922488423b59-0614b5e7.txt
> **Distinct-from:** BG2202
> **Created:** 2026-12-24
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01MAHA74 - raised during the run, 2026-12-24T15:53:36Z

## Summary

`verify_ac.py run` refuses the shell checks of a story that is stamped as outside text, or that delivers a stamped request. Where the request its `Delivers` names is carried by no file, nothing can say whether it came from outside, and the checks run. The answer was the same before BG2202.

## Reach

- `.claude/skills/sdlc-studio/scripts/verify_ac.py`

## Steps to Reproduce

1. Write a story by hand whose `Delivers` names a request that no file carries.
2. Give it a `shell` criterion and run `verify_ac.py run --id <story>`: the check runs.

## Proposed Fix

Count a request that no file carries as an outside one, and say so in the refusal.

## Acceptance Criteria

- [ ] **AC1 (invariant)** A Verify line of a story whose `Delivers` names a request that no file carries, in the story's own project or the one the command is run from, is held as one of a stamped story is, and the refusal says so
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_verify_ac.py::ProvenanceStampTests::test_a_story_whose_request_is_not_here_is_read_as_outside_text
  - **Verified:** yes (2026-12-24)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-24 | sdlc-studio | Filed |
| 2026-12-24 | Claude (v6.8 run 5) | Criteria given their test. No artefact of this repository names a missing request |
| 2026-12-24 | Claude (v6.8 run 5) | First review rejected it: `refine.py apply --root` run from another folder looked for a request's own requests in that folder, and stamped the project's stories. It now looks in the project it was given; a missing request stamps nothing there |
