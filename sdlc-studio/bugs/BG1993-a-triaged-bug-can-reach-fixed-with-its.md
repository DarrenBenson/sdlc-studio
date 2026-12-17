# BG1993: A triaged bug can reach Fixed with its triage scaffold lines unreplaced

> **Status:** Fixed
> **Severity:** Low
> **Points:** 2
> **Affects:** .claude/skills/sdlc-studio/scripts/triage.py, .claude/skills/sdlc-studio/scripts/validate.py, .claude/skills/sdlc-studio/scripts/tests/test_triage_scaffold.py, changelog.d/BG1993.md, .claude/skills/sdlc-studio/scripts/tests/test_validate.py, .claude/skills/sdlc-studio/scripts/transition.py
> **Evidence:** RV0031 CODE-2
> **Created:** 2026-12-14
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** none open - raised outside a delivery batch, 2026-12-14T22:25:08Z

## Summary

`triage._bug_fields` (.claude/skills/sdlc-studio/scripts/triage.py:101-116) mints each bug with scaffold sentences ("Triaged from ...", "Not yet reproduced: ...", "Not yet proposed: write it once the defect ... is reproduced."). `validate` reads them as real content and nothing else checks them, so a triaged bug can reach Fixed with a fix that still says "Not yet proposed". Unlike `artifact.py new` placeholders, the scaffold is never flagged.

## Steps to Reproduce

1. Triage an Issue into one bug with `triage apply` in a scratch project.
2. Run `validate` on the minted bug: no finding.
3. Move it to Fixed without editing summary, steps or fix: nothing refuses or warns.

## Proposed Fix

Have validate warn on the triage scaffold lines (share the strings with triage.py so they cannot drift), and have the Fixed transition refuse or warn while any remains.

## Acceptance Criteria

- [ ] **AC1** Given a bug whose summary, steps or fix still holds a triage scaffold line, when validate reads it, then it reports the line
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_triage_scaffold.py::TriageScaffoldTests::test_validate_reports_an_unreplaced_scaffold_line
- [ ] **AC2** Given such a bug, when it is moved to Fixed, then the transition warns or refuses naming the field
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_triage_scaffold.py::TriageScaffoldTests::test_fixed_transition_names_an_unreplaced_scaffold_field

## Impact

A bug can close with no recorded reproduction or fix.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-14 | sdlc-studio | Filed |
| 2026-12-16 | Claude | Affects widened at repair: the builder found the fix needs a file the grooming missed |
