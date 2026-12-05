# BG1813: BG1807's repair cache default of 60 holds only when `routing.cache_minutes` is unset, and a project with a five-minute builder card is told nothing

> **Status:** Fixed
> **Severity:** Low
> **Points:** 3
> **Affects:** .claude/skills/sdlc-studio/scripts/lib/lanes.py, .claude/skills/sdlc-studio/scripts/tests/test_resume_cache_warm.py, .claude/skills/sdlc-studio/reference-config.md, docs/release-notes-v6.6.0.md, docs/existing-users.md, CHANGELOG.md, tools/tests/test_lean_release_cut_v66.py
> **Created:** 2026-12-05
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01M8XZ1C - raised during the run, 2026-12-05T15:34:19Z

## Summary

BG1807 (7a2f2fb73) raised the shipped `routing.cache_minutes.repair` default from 5 to 60 in templates/config-defaults.yaml, but left three things behind; BG1812's qa review found them (verdict b061b18aa9be-e6eb35ae). (1) `lanes.cache_minutes` (lib/lanes.py:692-701) falls back to one `DEFAULT_CACHE_MINUTES` of 5 for every role, so the repair reads 5, not 60, under `routing: on`, `{repair: 0}`, `{repair: off}` or a scalar `cache_minutes: 60`, and the repair brief says to start a fresh agent for a builder finished 30 minutes ago; reference-config.md:484 gives the repair's default as 60. (2) No shipped code reads `routing.cache_minutes.builder` (`cache_decision` is called only with `repair`, sprint.py:3636, and `reviewer`, lib/drive.py:777), yet reference-config.md:484 lists it among the keys by which `lane brief --repair` and `drive step` resume an agent. (3) An existing project keeps its builder card as it is (docs/existing-users.md:115-116), so one that never took 6.5.1's one-hour builder cache has a five-minute builder card and a repair lifetime of 60: a builder finished 30 minutes ago is told to resume 'within the 60-minute cache lifetime, so its cache is likely warm' although it is cold. The 6.6 notes and upgrade step 5 tell that project nothing.

## Steps to Reproduce

1. In a throwaway project with `routing: on` (or `routing: {cache_minutes: {repair: 0}}`), log a builder finish 30 minutes ago and print `sprint lane brief --units <id> --repair`: it says to start a fresh agent, reading a five-minute repair lifetime.
2. `git grep -n 'cache_decision(\|cache_minutes('` in .claude/skills/sdlc-studio/scripts: no caller passes the builder role; read reference-config.md:484.
3. With no config and a builder card without `cacheTtl: 1h`, log a builder finish 30 minutes ago and print the repair brief: it says the cache is likely warm.

## Proposed Fix

Make `lanes.cache_minutes` fall back to each role's shipped default (builder 5, repair 60, reviewer 5), read from one place, not one constant. Say in reference-config.md that no lane reads the builder lifetime today. Tell an existing project whose builder card keeps the five-minute cache to set `routing.cache_minutes: {repair: 5}`, in the 6.6 notes, the [6.6.0] changelog entry and upgrade step 5, and pin it in `test_lean_release_cut_v66.py`.

## Acceptance Criteria

- [ ] **AC1** `lanes.cache_minutes(root, role)` returns each role's shipped default (builder 5, repair 60, reviewer 5) wherever `routing.cache_minutes.<role>` is unset, not a mapping, or not a positive number, and a test runs the repair brief through `sprint.py lane brief --repair` under `routing: on`, `{repair: 0}` and a scalar `cache_minutes: 60` and finds the 60-minute lifetime in each
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_resume_cache_warm.py
  - **Verified:** yes (2026-12-05)
- [ ] **AC2** reference-config.md's `routing.cache_minutes` row says no lane reads the builder lifetime today, and names the repair and reviewer lifetimes as the ones `lane brief --repair` and `drive step` read
  - **Verify:** pytest tools/tests/test_lean_release_cut_v66.py
  - **Verified:** yes (2026-12-05)
- [ ] **AC3** The 6.6 notes, the CHANGELOG [6.6.0] entry and docs/existing-users.md's 6.6 upgrade step tell a project whose builder card keeps the five-minute cache to set `routing.cache_minutes: {repair: 5}`, and `test_lean_release_cut_v66.py` fails when any of the three drops that advice
  - **Verify:** pytest tools/tests/test_lean_release_cut_v66.py
  - **Verified:** yes (2026-12-05)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-05 | sdlc-studio | Filed |
