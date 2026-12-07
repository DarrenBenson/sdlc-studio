# BG1820: archive.py archive moves nothing in a project on ULID ids, while reconcile's advisory recommends it for the same rows

> **Status:** Fixed
> **Severity:** Low
> **Points:** 2
> **Affects:** .claude/skills/sdlc-studio/scripts/reconcile.py, .claude/skills/sdlc-studio/scripts/tests/test_archive.py, changelog.d/BG1820.md
> **Evidence:** reconcile.py `_type_id_in` (pattern at the re.search line); read-only check at HEAD 2026-12-06; reported by a consuming project's session, which left its indexes unarchived rather than hand-edit them
> **Created:** 2026-12-06
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** none open - raised outside a delivery batch, 2026-12-06T16:32:30Z

## Summary

reconcile.py `_type_id_in` matches `\b{prefix}-?\d+\b`, so a ULID cell such as `[BG-01M3JFAX](x.md)` gives None while `[BG0001](x.md)` gives 'BG0001'. `master_terminal_rows`, the archive read side `archive.py` shares, therefore finds no master table, and `archive.py archive --type story|bug --dry-run` prints 'would archive 0 ... (nothing terminal to archive)'. In the same tree `reconcile.py detect` advises archiving the terminal rows it counted with another reader. The advisory recommends a tool that cannot act on the ids it counted.

## Steps to Reproduce

In a consuming project on ULID ids (6.6.0), run `reconcile.py detect`: it advises 45 terminal rows in the story index and 92 in the bug index, beyond `indexes.archive_after`. Run `archive.py archive --type bug --release v6.5.0 --dry-run`: it would archive 0. `reconcile._type_id_in('[BG-01M3JFAX](x.md)', 'BG')` returns None.

## Proposed Fix

Match the cell's id with the shared id pattern in `lib/sdlc_md.py`, which accepts both the sequential and the ULID form, as BG1818's fix does for the epic row. `sdlc_md.cited_id_re((prefix,))` reads both eras, narrowed to the type's prefix. Nothing downstream needs changing: with `_type_id_in` patched that way at HEAD, a real (not dry-run) archive of a ULID bug index moved the two terminal rows, kept the open one live, wrote the release pointer, and `reconcile.detect_all` over the bugs scope then read no drift.

## Acceptance Criteria

- [ ] **AC1** Given a bug index whose terminal rows carry ULID ids, when `archive.py archive --type bug --dry-run` runs, then it names those rows as the ones it would archive
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_archive.py::ArchiveUlidIdsTests::test_ac1_a_dry_run_names_the_terminal_ulid_rows
  - **Verified:** yes (2026-12-07)
- [ ] **AC2** Given the same index with sequential ids, when the dry run runs, then its result is unchanged
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_archive.py::ArchiveUlidIdsTests::test_ac2_control_a_sequential_index_dry_run_is_unchanged
  - **Verified:** yes (2026-12-07)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-06 | sdlc-studio | Filed |
| 2026-12-06 | audit ruling | Scheduled under D0696: fixed in the fast-CI sprint's bug lane and shipped in v6.6.1 at that sprint's close. |
| 2026-12-06 | design pass | Groomed: Verify lines for AC1-AC2, both through `archive.py archive --dry-run`; AC2 is the control and passes at HEAD. Affects: test_reconcile.py dropped, so BG1818, BG1819 and BG1820 no longer share a test module (they still share reconcile.py); changelog.d/BG1820.md added. Points kept at 2. Confirmed at HEAD: `_type_id_in('[BG-01M3JFAX](x.md)', 'BG')` is None and a dry run over two Fixed/Closed ULID rows archives 0, while the sequential twin archives BG0001 and BG0002. |
