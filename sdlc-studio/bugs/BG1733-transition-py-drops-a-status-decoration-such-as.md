# BG1733: transition.py drops a status decoration such as '(partially superseded)' on every move

> **Status:** Fixed
> **Severity:** Low
> **Points:** 2
> **Affects:** .claude/skills/sdlc-studio/scripts/transition.py, .claude/skills/sdlc-studio/scripts/tests/test_transition.py, .claude/skills/sdlc-studio/scripts/tests/test_gitutil_fixture_template.py, changelog.d/BG1733.md
> **Evidence:** run twenty-four RFC lane hand-back (BG1569/BG1678 migration), transition.py `_set_field` near line 1487
> **Created:** 2026-11-23
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** none open - raised outside a delivery batch, 2026-11-23T22:53:56Z

## Summary

transition.py writes the whole new status with `_set_field(text`, 'Status', `new_status)`, so a decorated status such as 'Accepted (partially superseded)' loses its decoration when the artifact moves, although `sdlc_md.canonical_status` reads decorated statuses as a supported form. Run twenty-four's RFC migration lost RFC0009's note this way, and the builder restored it by hand.

## Steps to Reproduce

1. Give an RFC the status 'Accepted (partially superseded)'. 2. Run transition.py set --id <RFC> --status Delivered. 3. The Status line reads 'Delivered', and the note is gone.

## Proposed Fix

Carry a parenthesised decoration from the old status onto the new one unless the caller passes its own, and say so in transition's output; pin both cases in `test_transition.py.`

## Acceptance Criteria

- [ ] **AC1** Given an RFC whose status is 'Accepted (partially superseded)', when `transition.py set --id <RFC> --status Delivered` runs, then the Status line reads 'Delivered (partially superseded)' and the command's output says the decoration was carried. Fails on: the Status line reading 'Delivered' with the note gone.
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_transition.py::StatusDecorationCarryTests::test_decoration_carried_onto_new_status_and_reported
  - **Verified:** yes (2026-12-11)
- [ ] **AC2** Given the same RFC, when the caller passes a status with its own decoration, such as 'Delivered (superseded in part by RFC0012)', then the Status line reads exactly the caller's value and the old decoration is not appended. Fails on: two decorations, or the caller's replaced by the old one.
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_transition.py::StatusDecorationCarryTests::test_caller_decoration_replaces_old_one
  - **Verified:** yes (2026-12-11)
- [ ] **AC3** Given a story whose status is 'Done (v2.83.0)', a release-tag decoration, when it is moved to 'Open' or any non-terminal status, then the Status line reads 'Open' with no release tag carried. Fails on: 'Open (v2.83.0)'.
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_transition.py::StatusDecorationCarryTests::test_release_tag_is_not_carried_onto_a_reopened_status
  - **Verified:** yes (2026-12-11)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-11-23 | sdlc-studio | Filed |
| 2026-12-10 | orchestrator | Groomed: criteria with Verify lines |
