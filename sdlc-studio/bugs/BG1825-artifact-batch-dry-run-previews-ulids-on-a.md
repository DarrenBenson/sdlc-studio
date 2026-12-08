# BG1825: artifact batch --dry-run previews ULIDs on a v3 project that the real run then does not create

> **Status:** Fixed
> **Severity:** Low
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/scripts/artifact.py, .claude/skills/sdlc-studio/scripts/tests/test_artifact.py, changelog.d/BG1825.md, changelog.d/BG1822.md
> **Created:** 2026-12-07
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01M96Y8T - raised during the run, 2026-12-07T12:05:56Z

## Summary

`sdlc_md.mint_v3_id` (`lib/sdlc_md.py`:3419-3438) draws random bits per call, and artifact.py mints again on the real run (:1282, :1445), so a v3 `batch --dry-run` prints ids (here TS-01M984E1, TS-01M984GY, TS-01M984ER) that the real run replaces (TS-01M984X1, TS-01M984Y2, TS-01M98413). The dry run's help promises an id map, so a reader plans against ids that never exist. A v2 project previews the exact ids. Reported by a consumer (GitHub Copilot, a fresh `init.py run` project, `/sdlc-studio test-spec`), reproduced 2026-12-07 at main b4b339a2d in a throwaway project through the shipped CLIs, with a schema-v2 control.

## Steps to Reproduce

In a v3 project, run `artifact.py batch --type test-spec --spec s.json --dry-run`, then the same without --dry-run, and compare the ids.

## Proposed Fix

On a v3 project, preview a placeholder per item and state that ids are minted at write time; keep exact ids for sequential projects.

## Acceptance Criteria

- [ ] **AC1** Given a schema v3 project, when artifact.py batch --dry-run previews N items, then its output presents no ULID as an id the real run will create and says ids are minted at write time, while a sequential-id project still previews the exact ids
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_artifact.py::BatchDryRunUlidPreviewTests::test_v3_dry_run_does_not_promise_ids_and_v2_still_does
  - **Verified:** yes (2026-12-08)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-07 | sdlc-studio | Filed |
