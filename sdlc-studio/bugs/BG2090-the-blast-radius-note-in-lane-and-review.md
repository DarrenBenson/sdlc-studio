# BG2090: The blast radius note in lane and review briefs reads a repo map nothing refreshes and never states its age

> **Status:** Fixed
> **Severity:** Medium
> **Points:** 3
> **Affects:** .claude/skills/sdlc-studio/scripts/repo_map.py,.claude/skills/sdlc-studio/scripts/tests/test_repo_map_blast.py, .claude/skills/sdlc-studio/scripts/tests/test_repo_map.py, changelog.d/BG2090.md
> **Origin:** regression (US1457, US1458)
> **Evidence:** sdlc-studio/reviews/RV0033 CODE-1
> **Created:** 2026-12-17
> **Created-by:** sdlc-studio file
> **Raised-by:** Claude (RV0033 five-leg review); agent; v1
> **Raised-in-batch:** RUN-01MA0PHX - raised during the run, 2026-12-17T12:59:32Z

## Summary

The Blast radius section of the lane brief and of every review brief is built from sdlc-studio/.local/repo-map.json, which only a hand-run `repo_map.py build` writes. The note prints neither the map's `generated_at` nor its commit, so after a new importer of the unit's file is committed, `repo_map.py blast` lists the old callers only and prints `none found` for groups it cannot see: a builder or reviewer is told an out-of-date caller set as fact. The docstring's 'never raises' is wider than the code, which catches only BlastRefused (RV0033 CODE-1).

## Reach

- `.claude/skills/sdlc-studio/scripts/repo_map.py`
- .claude/skills/sdlc-studio/scripts/critic.py
- .claude/skills/sdlc-studio/scripts/sprint.py
- .claude/skills/sdlc-studio/scripts/lib/lanes.py

## Steps to Reproduce

Build the map in a scratch project, commit a new module importing a unit's Affects file, then run `repo_map.py blast --unit <id>`: the new caller is missing and the groups read `none found`.

## Proposed Fix

Stamp the note with the map's `generated_at` and commit, and when the map predates the newest commit touching the unit's Affects or their importers, say the map is older than HEAD and must be rebuilt (or rebuild it); catch OSError and ValueError as well.

## Acceptance Criteria

- [ ] **AC1 (invariant)** A blast radius note never presents a caller set read from a map older than the tree it describes without saying so.
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_repo_map_blast.py
  - **Verified:** yes (2026-12-17)
- [ ] **AC2** The behaviour described is corrected: The Blast radius section of the lane brief and of every review brief is built from sdlc-studio/.local/repo-map.json, which only a hand-run `repo_map.py build`...
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_repo_map_blast.py::StaleMapTests
  - **Verified:** yes (2026-12-17)
- [ ] **AC3** Following the recorded steps no longer reproduces the defect: Build the map in a scratch project, commit a new module importing a unit's Affects file, then run `repo_map.py blast --unit <id>`: the new caller is missing...
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_repo_map_blast.py::StaleMapTests
  - **Verified:** yes (2026-12-17)
- [ ] **AC4** The proposed fix lands, pinned by a test: Stamp the note with the map's `generated_at` and commit, and when the map predates the newest commit touching the unit's Affects or their importers, say the...
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_repo_map_blast.py::StaleMapTests
  - **Verified:** yes (2026-12-17)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-17 | Claude (RV0033 five-leg review) | Filed |
