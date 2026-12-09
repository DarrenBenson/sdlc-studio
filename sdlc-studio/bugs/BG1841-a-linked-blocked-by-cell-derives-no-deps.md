# BG1841: A linked Blocked By cell derives no Deps cell, because `epic_declared_deps` counts the id twice (link text and link target)

> **Status:** Fixed
> **Severity:** Low
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/scripts/lib/sdlc_md.py, .claude/skills/sdlc-studio/scripts/tests/test_sdlc_md.py, changelog.d/BG1841.md
> **Created:** 2026-12-08
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01M96Y8T - raised during the run, 2026-12-08T16:42:31Z

## Summary

`sdlc_md.epic_declared_deps` (`lib/sdlc_md.py` ~827-842) collects ids from a Blocked By cell with `ID_SEARCH_RE.findall(first)` and accepts the row only when exactly one id is found. A linked cell, `[EP-01M9B82D](EP-01M9B82D-base-epic.md)` (or `[EP0001](EP0001-x.md)` on a sequential project), contains the id in the link text and again in the link target, so `findall` returns two ids, the row is treated as unresolvable and the function returns `None` ('nobody has said'). `derive_epic_row_cells` then omits the Deps cell entirely. The code comment promises `bare or linked: EP0001, [EP-0001](...)`, and the shipped epic template can write a linked cell. Reproduced on current main in v3 and v2: a linked row gives `epic_declared_deps -> None` and `{'Stories': '0'}`, the same row written bare gives `['EP01M9B82D']` and `{'Stories': '0', 'Deps': 'EP01M9B82D'}`. The defect dates from the original linked-cell support and is distinct from the BG1821 spelling fix.

## Steps to Reproduce

1. Create two epics; in the second add `## Dependencies` / `### Blocked By` with a row `| [EP-01M9B82D](EP-01M9B82D-base-epic.md) | Epic | Draft | me |` (any id and its file).
2. Call `sdlc_md.derive_epic_row_cells(root, <second id>)`, or run `reconcile.py apply` and read the Deps column.
3. The Deps cell is never derived; replace the row with the bare id and it is.

## Proposed Fix

Read the dependency id from the link text when the cell is a markdown link (or collapse repeated occurrences of the same normalised id before counting), keeping the refusal for a cell that names two different ids or a non-epic. Add a linked-cell case, in both id schemes, beside the existing bare-cell tests.

## Acceptance Criteria

- [ ] **AC1** Given an epic whose Blocked By cell is a markdown link to another epic, in either id scheme, when its row cells are derived, then the Deps cell names that one dependency
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_sdlc_md.py::EpicDeclaredDepsLinkedCellTests::test_a_linked_blocked_by_cell_yields_its_one_dependency
  - **Verified:** yes (2026-12-09)
- [ ] **AC2** Given a Blocked By cell naming two different epics, when its row cells are derived, then no Deps cell is derived, as before
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_sdlc_md.py::EpicDeclaredDepsLinkedCellTests::test_two_different_epics_still_derive_no_deps_cell
  - **Verified:** yes (2026-12-09)

## Impact

An epic whose dependencies are written as links (the form a reader can click) never gets its Deps index cell derived, so the cell stays `--` or hand-maintained and cannot be corroborated. Low: the cell is informational and a bare id works, but it is a silent no-op on a form the code claims to support.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-08 | sdlc-studio | Filed |
