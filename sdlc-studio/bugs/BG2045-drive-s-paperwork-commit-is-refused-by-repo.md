# BG2045: drive's paperwork commit is refused by repo-writes while its own parallel builders write under the lane worktrees

> **Status:** Fixed
> **Severity:** Low
> **Points:** 2
> **Affects:** .claude/skills/sdlc-studio/scripts/gate.py, .claude/skills/sdlc-studio/scripts/sprint.py, .claude/skills/sdlc-studio/scripts/tests/test_gate.py, .claude/skills/sdlc-studio/scripts/tests/test_sprint.py, tools/repo_writes.py, tools/tests/test_repo_writes.py, changelog.d/BG2045.md
> **Origin:** pre-existing (2026-12-16)
> **Created:** 2026-12-16
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01M9Y2N9 - raised during the run, 2026-12-16T08:10:47Z

## Summary

During run RUN-01M9Y2N9, `sprint drive` committed the paperwork for BG1976, BG1977, BG1978, BG2004 and BG2022 while other builders it had spawned were still writing under sdlc-studio/.local/worktrees. The repo-writes lane saw writes during the suite run and refused the commit, so the drive stopped on a refusal its own concurrency caused and the commit had to be retried by hand once the builders finished.

## Reach

- sprint.py drive paperwork commit
- gate.py repo-writes lane

## Steps to Reproduce

Run `sprint drive` on a wave with several builders; a unit's accept finishes while another builder is still running; the paperwork commit is refused by repo-writes.

## Proposed Fix

Have repo-writes ignore writes under sdlc-studio/.local/worktrees (ignored lane trees), or have drive serialise its paperwork commit after the wave's builders return

## Acceptance Criteria

- [ ] **AC1 (invariant)** A drive's own builders never cause its paperwork commit to be refused
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_gate.py::RepoWritesInvariantTests
  - **Verified:** yes (2026-12-17)
- [ ] **AC2** a write under an ignored lane worktree during the suite run does not fail repo-writes
  - **Verify:** manual repo-writes passes when only sdlc-studio/.local/worktrees changed during the suite run

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-16 | sdlc-studio | Filed |
