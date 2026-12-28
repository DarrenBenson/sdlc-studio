# BG2224: A linked worktree misses a stamp seen from the main checkout when .local cannot be written

> **Status:** Superseded
> **Superseded-by:** US1491
> **Severity:** Low
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/scripts/lib/outside_text.py, .claude/skills/sdlc-studio/scripts/tests/test_outside_text.py, changelog.d/BG2224.md
> **Origin:** pre-existing (before 2026-12-25)
> **Evidence:** BG2142's last QA review, 7041fc474ded-20b90f41
> **Distinct-from:** BG2142
> **Created:** 2026-12-25
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01MAHA74 - raised during the run, 2026-12-25T16:26:42Z

## Summary

Where `sdlc-studio/.local` cannot be written, a stamp seen from the main checkout and cleared before any commit is remembered in the process for that checkout alone. A linked worktree asked in the same process answers that the project holds no outside text. The warning printed tells the operator to make the folder writable. With a writable folder the two share the answer.

## Reach

- `.claude/skills/sdlc-studio/scripts/lib/outside_text.py`

## Steps to Reproduce

1. Make `sdlc-studio/.local` read-only and stamp an artefact without committing it.
2. In one process ask `outside_text.held` for the main checkout, clear the stamp, then ask for the main checkout and for a linked worktree.
3. The first still answers yes, the second no.

## Proposed Fix

Look for the worktree's sibling checkouts in what the process remembers, as the reader of the kept file does.

## Acceptance Criteria

- [ ] **AC1 (invariant)** Where the kept answer cannot be written, every checkout of one clone asked in one process gives the same answer once one of them has seen a stamp
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_outside_text.py::SiblingCheckoutTests::test_a_worktree_shares_a_stamp_the_process_remembers

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-25 | sdlc-studio | Filed |
| 2026-12-26 | Claude (v6.9 run 1) | Groomed for the run: criteria given their tests, and the files it touches named |
| 2026-12-26 | Claude (v6.9 run 1) | Taken out of run 1. D0763 has every brief mark all project text in every project, which should make this unnecessary, since the code it mends serves only a mark that is conditional. To be confirmed and closed in v6.9 run 3 |
| 2026-12-28 | Claude (v6.9 run 3) | Superseded by US1491 (D0763): its own steps no longer reproduce it. The named test was not written, as the code it would test is gone |
