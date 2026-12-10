# BG1840: reconcile reports a held Deps cell on every apply when an epic depends on a ULID epic that has no file, because the derived spelling drops the dash

> **Status:** Fixed
> **Severity:** Low
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/scripts/reconcile.py, .claude/skills/sdlc-studio/scripts/tests/test_epic_index_derivation.py, .claude/skills/sdlc-studio/scripts/tests/test_reconcile.py, changelog.d/BG1840.md
> **Distinct-from:** BG1821
> **Created:** 2026-12-08
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01M96Y8T - raised during the run, 2026-12-08T16:42:28Z

## Summary

`reconcile._spell_epic_deps` (reconcile.py ~1573-1588) respells each dependency key through `sdlc_md.display_id`, which returns the key unchanged when no artefact file carries the id (`An id no file carries is returned as given`). For a ULID dependency the key is the dashless `norm_id` form (`EP01ZZZZZZ`), so an epic that names an archived, deleted or not-yet-synced dependency as `EP-01ZZZZZZ` derives `EP01ZZZZZZ`. A placeholder Deps cell is then FILLED with the dashless spelling (apply wrote `EP01ZZZZZZ`), and a cell that already holds the correct `EP-01ZZZZZZ` is judged non-derivable and held: every `apply` prints ``warning: EP-01M9B8WG Deps row says EP-01ZZZZZZ, the tree derives EP01ZZZZZZ - left alone ...`` and `detect` carries an `epic-index-uncorroborated` advisory. Reproduced on current main in a throwaway v3 project. A dependency whose file exists is spelled correctly (the BG1821 fix), and a sequential id's key equals its spelling, so only a ULID dependency with no file is affected.

## Steps to Reproduce

1. In a schema v3 project create an epic and give it a `## Dependencies` / `### Blocked By` table whose first row is the plain id `EP-01ZZZZZZ` (no epic file for it).
2. Set its index row's Deps cell to `EP-01ZZZZZZ`.
3. Run `reconcile.py apply` twice: both runs warn that the tree derives `EP01ZZZZZZ` and change nothing. With a `--` Deps cell instead, apply writes `EP01ZZZZZZ`.

## Proposed Fix

When a dependency key has no file, respell a ULID-shaped key with its dash (`EP-` plus the rest, the form `sdlc_md.is_v3_id` accepts) instead of returning the bare key, so the derived cell and the hand-written one agree and the fill writes the project's spelling. Cover a two-dependency cell with one file and one fileless ULID.

## Acceptance Criteria

- [ ] **AC1** Given a v3 epic whose Blocked By names a ULID epic with no file, when reconcile.py apply derives its Deps cell, then the cell is written and read as the dashed id and no held-cell warning is printed on a repeat apply
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_epic_index_derivation.py::UlidDepWithoutFileTests::test_a_fileless_ulid_dependency_is_spelled_with_its_dash_and_does_not_warn
  - **Verified:** yes (2026-12-10)

## Impact

A v3 project that keeps a dependency on an archived or removed epic gets a permanent apply warning and an advisory it cannot clear short of rewriting a correct cell, and a filled cell is written in the wrong spelling. Low: nothing is lost and detect stays at 0 drift, but the noise trains readers to ignore real warnings.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-08 | sdlc-studio | Filed |
