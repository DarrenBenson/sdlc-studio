# BG1812: The 6.6.0 notes and changelog say the repair cache ships at five minutes, but it has shipped at 60 since BG1807

> **Status:** Fixed
> **Severity:** Low
> **Points:** 1
> **Affects:** docs/release-notes-v6.6.0.md, CHANGELOG.md, docs/existing-users.md, tools/tests/test_lean_release_cut_v66.py
> **Created:** 2026-12-05
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01M8XZ1C - raised during the run, 2026-12-05T15:01:04Z

## Summary

BG1807 (7a2f2fb73) raised the shipped `routing.cache_minutes` default for the repair role from 5 to 60, so a repair resumes the builder whose card keeps a one-hour cache. The v6.6.0 notes still say the setting is five minutes by default (docs/release-notes-v6.6.0.md:57), that it ships at 5 for every role, and that without `{builder: 60, repair: 60}` a lane starts a fresh agent for a repair after five minutes (lines 111-115). The CHANGELOG [6.6.0] cache entry (CHANGELOG.md:15) says five minutes by default. The tag run's goal is that the notes say only what the code does. BG1809's qa review found it (verdict 00d750d9c06a-4060157c) and no open bug or CR recorded it.

## Steps to Reproduce

1. On a project with no `routing` config, read the defaults through the shipped code: `lanes.cache_minutes` returns builder 5, repair 60, reviewer 5 (templates/config-defaults.yaml: `repair: 60`).
2. Read docs/release-notes-v6.6.0.md lines 57 and 111-115, and the CHANGELOG.md [6.6.0] cache entry: each says five minutes for the repair role.

## Proposed Fix

State each role's shipped default (builder 5, repair 60, reviewer 5) in the notes and the [6.6.0] changelog entry, and reduce the upgrade advice to the builder change a one-hour builder cache still needs. Pin the values with a test that reads them through the shipped code. While in that test, pin BG1809's model-line sentence whole, which BG1809's review left as a [gap].

## Acceptance Criteria

- [ ] **AC1** The v6.6.0 notes and the CHANGELOG [6.6.0] entry state each role's shipped `routing.cache_minutes` default as the shipped code returns it for a project with no routing config (builder 5, repair 60, reviewer 5), and the upgrade advice asks only for the builder setting a one-hour builder cache needs
  - **Verify:** pytest tools/tests/test_lean_release_cut_v66.py
  - **Verified:** yes (2026-12-05)
- [ ] **AC2** A test in `tools/tests/test_lean_release_cut_v66.py` reads those defaults through the shipped code and fails when a notes or changelog sentence states another value for any role
  - **Verify:** pytest tools/tests/test_lean_release_cut_v66.py
  - **Verified:** yes (2026-12-05)
- [ ] **AC3** The notes sentence about a harness that cannot choose a model per agent is pinned whole, so a rewrite that adds a promise the brief does not print fails the test
  - **Verify:** pytest tools/tests/test_lean_release_cut_v66.py
  - **Verified:** yes (2026-12-05)
- [ ] **AC4** docs/existing-users.md's 6.6 upgrade step states the same shipped defaults and the same builder-only advice as the notes, and the test that pins its upgrade phrases (`UPGRADE_SAYS`) fails when it states another value for any role
  - **Verify:** pytest tools/tests/test_lean_release_cut_v66.py
  - **Verified:** yes (2026-12-05)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-05 | sdlc-studio | Filed |
| 2026-12-05 | orchestrator | Scope widened: the builder found docs/existing-users.md:85-87 carries the same stale sentence ("ships at 5 for every role", `{builder: 60, repair: 60}`), pinned by `UPGRADE_SAYS`; added to Affects with AC4 |
