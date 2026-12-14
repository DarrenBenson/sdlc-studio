# BG1966: BG1956's comments, docstrings and changelog claim a gated/ungated Ready distinction the code cannot draw

> **Status:** Fixed
> **Severity:** Low
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/scripts/transition.py, .claude/skills/sdlc-studio/scripts/tests/test_transition.py, .claude/skills/sdlc-studio/scripts/tests/test_gitutil_fixture_template.py, changelog.d/
> **Created:** 2026-12-14
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01M9RZ6R - raised during the run, 2026-12-14T01:52:13Z

## Summary

BG1956's engineering review found its prose overclaims. The comments at transition.py ~239-245, ~481-485 and ~1236-1238 and changelog.d/BG1956.md say the Ready story held at Done was filed, hand-edited or forced in, but the code holds any Ready story missing an enforced item, including one that met the gate and later lost Affects or Points. The `_never_ready_gate` docstring summary still says it applies to every move but Ready and Done. The `_unready_items` docstring says a downgraded miss is always returned for the caller to report, yet Ready to Done with only downgraded misses reports nothing. The judgement-mode warning on a Ready source is unpinned.

## Steps to Reproduce

1. Read the comments and docstrings named in the summary against transition.py's Ready to Done route. 2. Run Ready to Done on a story that met Ready then lost Affects: it is held, though the prose says only an ungated entry is.

## Proposed Fix

Reword the comments, docstrings and fragment to what the code does (any Ready story missing an enforced item is held at Done), and pin the judgement-mode warning for a Ready source.

## Acceptance Criteria

- [ ] **AC1** Ready to Done under sprint.breakdown judgement warns and proceeds
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_transition.py::UngatedReadyTests::test_judgement_mode_warns_on_ready_to_done
  - **Verified:** yes (2026-12-14)
- [ ] **AC2** The comments, docstrings and changelog fragment describe the hold as applying to any Ready story missing an enforced item
  - **Verify:** manual read transition.py's `_never_ready_gate`, `_unready_items` and the reopen-gate comments and changelog.d against the code

## Impact

Shipped prose states a behaviour the code does not have.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-14 | sdlc-studio | Filed |
