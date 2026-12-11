# BG1892: Adding a companion test rebuilds Affects without its notes, and the carry swap misses a ./changelog.d/<unit>.md entry

> **Status:** Fixed
> **Created:** 2026-12-10
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Affects:** .claude/skills/sdlc-studio/scripts/file_finding.py, .claude/skills/sdlc-studio/scripts/critic.py, .claude/skills/sdlc-studio/scripts/tests/test_file_finding.py, .claude/skills/sdlc-studio/scripts/tests/test_critic_carry.py, changelog.d/
> **Severity:** Low
> **Points:** 1
> **Evidence:** BG1467 reviews (RUN-01M9G9F2), pre-existing and gap
> **Distinct-from:** BG1467

## Summary

`file_finding.py` `complete_affects` (~764) rebuilds the Affects value as `", ".join([*declared_affects(...), *tests])`, so when it folds in a companion test every note the author wrote beside a path (a bracketed reason, backticks) is dropped. `critic.py` `_own_the_fragment` (~2431) swaps the carried unit's fragment for the carry bug's only when the entry reads exactly `changelog.d/<unit>.md`, so `./changelog.d/<unit>.md` is left pointing at a fragment the builder will not write.

## Steps to Reproduce

1. File a finding with Affects `lib/x.py (the parser), changelog.d/` where `tests/test_x.py` exists: the written Affects loses `(the parser)`.
2. Carry a unit whose Affects names `./changelog.d/US0001.md`: the carry bug keeps that path.

## Proposed Fix

Append the companion tests to the declared value as written rather than rebuilding it; normalise a leading `./` when `_own_the_fragment` compares; pin both.

## Acceptance Criteria

- [ ] **AC1** Given an Affects entry with a note beside its path, when a companion test is folded in, then the note is kept and the test appended
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_file_finding.py::CompleteAffectsNotesTests::test_a_companion_test_keeps_the_declared_notes
  - **Verified:** yes (2026-12-11)
- [ ] **AC2** Given a carried unit whose Affects names ./changelog.d/<unit>.md, when the carry bug is filed, then its Affects names changelog.d/<bug>.md
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_critic_carry.py::OwnTheFragmentTests::test_a_dot_slash_fragment_is_swapped
  - **Verified:** yes (2026-12-11)

## Impact

An author's footprint notes vanish silently, and a carry bug's Affects names a fragment nobody writes, which the fragment check then flags.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-10 | sdlc-studio | Created via `new` (deterministic) |
