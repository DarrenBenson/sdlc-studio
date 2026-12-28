# BG2220: A seat card resolved in a repository with no workspace searches the whole history each time

> **Status:** Fixed
> **Created:** 2026-12-24
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Affects:** .claude/skills/sdlc-studio/scripts/lib/outside_text.py, .claude/skills/sdlc-studio/scripts/tests/test_outside_text.py
> **Origin:** regression (BG2142)
> **Severity:** Low
> **Points:** 2

## Summary

Whether a project's history holds outside text is searched for once and kept under `sdlc-studio/.local/`. A repository with no `sdlc-studio/` directory has nowhere to keep the answer, and one seat card asks three times, so the whole history is searched three times for every card, on every call. On a copy of this repository without its workspace, `persona_resolve.py resolve --seat engineering --render review` took 43 seconds, twice running. The answer is right; it is only slow, and the time grows with the history. The five tests of US0143's criterion ask with such a root, take 10 minutes on agentbox01, and are red in the release gate rehearsed on 2026-12-24, most likely at its 900 second limit. The release before this one has no such search.

## Reach

- `.claude/skills/sdlc-studio/scripts/lib/outside_text.py`

## Steps to Reproduce

1. Clone this repository, and remove `sdlc-studio/` from the clone and its index.
2. Time `persona_resolve.py --root <clone> resolve --seat engineering --render review`, twice.
3. Run `tests.test_amigo_consult.ResolverTests`, whose root is `.claude`, and read the time of each test.

## Proposed Fix

Where the answer cannot be written under `.local/`, hold it in the process, by project and commit, so one command searches at most once.

## Acceptance Criteria

- [ ] **AC1 (invariant)** One process searches the history of a project once, whether or not its answer can be kept under `.local/`: a directory with no workspace, and a workspace whose `.local/` cannot be made. The answer is held for that project alone, covers only the commits it searched, and is gone with the process
  - **Verify:** manual - retired by US1491: the history search and its kept answers were removed, and every brief of every project fences its text (US1488)
  - **Verified:** manual (2026-12-28) - retired, superseded by US1491

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-24 | sdlc-studio | Created via `new` (deterministic) |
| 2026-12-24 | Claude (v6.8 run 5) | Reach, fix and criterion written out. The answer is held in the process where it cannot be written. The test named in the steps keeps its root: with one search in place of dozens it needs no other. A new command in such a repository still searches once |
