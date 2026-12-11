# BG1898: reference-config, `repo_writes` and help/status.md name readers and commands their code does not

> **Status:** Fixed
> **Created:** 2026-12-10
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Affects:** .claude/skills/sdlc-studio/reference-config.md, tools/repo_writes.py, .claude/skills/sdlc-studio/help/status.md, .claude/skills/sdlc-studio/scripts/tests/test_status_brief.py, changelog.d/
> **Severity:** Low
> **Points:** 1
> **Evidence:** BG0953, BG1833 and BG0977 reviews (RUN-01M9G9F2), gap

## Summary

Three documentation drifts. `reference-config.md` Story Quality Gates (~131 to ~143) lists reference-story in the Used In cells of `edge_cases.api`, `edge_cases.other` and `test_scenarios.ui`, but reference-story never names those keys, and `edge_cases.api` omits reference-outputs, which uses it (reference-outputs.md 697 and 706). `tools/repo_writes.py` (~77) says `suite-durations.json` is written after the unit-tests lane only, but the full-suite lane writes it too. `help/status.md` (~264) shows a sample brief line ending `next /sdlc-studio epic review --epic EP0001`, a next step the hint ladder cannot produce for the census the line shows.

## Steps to Reproduce

1. `grep -n 'edge_cases\|test_scenarios' .claude/skills/sdlc-studio/reference-story.md`: nothing.
2. `grep -n 'suite-durations' tools/repo_writes.py`.
3. Compare help/status.md's sample with `status.py --brief` on a project of that shape.

## Proposed Fix

Correct each Used In cell to the files that read the key, name both lanes in the `repo_writes` comment, and replace the sample brief line with one `status.py --brief` prints.

## Acceptance Criteria

- [ ] **AC1** reference-config.md names only real readers for each `story_quality` key
  - **Verify:** manual for each Used In cell under Story Quality Gates, grep the named reference for the key and confirm it names it, and that reference-outputs is listed for edge_cases.api
- [ ] **AC2** The `repo_writes` comment for suite-durations.json names both the unit-tests and full-suite lanes
  - **Verify:** manual read tools/repo_writes.py around suite-durations.json
- [ ] **AC3** The sample brief line in help/status.md is one status.py --brief can print
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_status_brief.py::BriefDocSampleTests::test_the_help_sample_is_reachable
  - **Verified:** yes (2026-12-11)

## Impact

A reader following the config reference or the status help is sent to a file or command that does not do what it says.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-10 | sdlc-studio | Created via `new` (deterministic) |
