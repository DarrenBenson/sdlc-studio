# BG1801: Two drive-wave tests time their fake builds with sleeps, so they fail on a loaded machine and refuse every commit that selects them

> **Status:** Fixed
> **Severity:** Medium
> **Points:** 2
> **Affects:** .claude/skills/sdlc-studio/scripts/tests/test_sprint_drive.py, .claude/skills/sdlc-studio/scripts/tests/test_sprint_drive_wave.py, changelog.d/BG1801.md
> **Created:** 2026-12-02
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01M8SNP2 - raised during the run, 2026-12-02T06:52:48Z

## Summary

`test_sprint_drive_wave.py` proves that two disjoint builds overlap by giving each fake builder a 2 s sleep, and proves the landing order of a conflicting pair by giving the second builder a 1 s sleep. On a machine at load 20 a fake's start is delayed past those margins, so `test_disjoint_units_build_together_and_a_shared_file_waits` reports 'A's build ended before B's began' and `test_a_rebase_conflict_stops_the_wave_and_keeps_the_first_landing` sees US0101, not US0102, stopped at land. Run thirty's US1369 and US1370 commits were each refused on these after 41-42 minutes of suites, while both tests pass alone on main and in each lane's worktree.

## Steps to Reproduce

Load the machine (load average about 20), then commit a change that selects test_sprint_drive_wave.py. Seen in run thirty: the US1369 and US1370 commits failed with 1930-2665 other tests passing.

## Proposed Fix

Replace the sleeps with a rendezvous the fake builder honours: a spec key naming a unit whose start (or end) marker the fake waits for, with a bound after which it carries on. Disjoint builds each wait for the other's start, so they overlap whenever drive runs them in parallel however late either starts; the conflicting pair's second build waits for the first build's end, so the first always lands first. A drive that serialised the builds still fails the overlap assertion, after the bound, rather than hanging.

## Acceptance Criteria

- [ ] **AC1** Two disjoint builds are shown to overlap when one of them starts three seconds late
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint_drive_wave.py::SprintDriveWaveTests::test_disjoint_builds_overlap_when_one_starts_late
  - **Verified:** yes (2026-12-02)
- [ ] **AC2** The conflicting pair's first build lands first when it starts three seconds late
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint_drive_wave.py::SprintDriveWaveTests::test_the_first_build_lands_first_when_it_starts_late
  - **Verified:** yes (2026-12-02)
- [ ] **AC3** A rendezvous whose partner never starts gives up within its bound
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint_drive_wave.py::SprintDriveWaveTests::test_a_rendezvous_with_no_partner_gives_up_within_its_bound
  - **Verified:** yes (2026-12-02)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-02 | sdlc-studio | Filed |
