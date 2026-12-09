# BG1836: artifact.py new --dry-run on a schema v3 project previews a ULID id that the real run does not create

> **Status:** Fixed
> **Severity:** Low
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/scripts/artifact.py, .claude/skills/sdlc-studio/scripts/tests/test_artifact.py, changelog.d/BG1836.md
> **Distinct-from:** BG1825, BG0214
> **Created:** 2026-12-08
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01M96Y8T - raised during the run, 2026-12-08T16:42:14Z

## Summary

`artifact._alloc_ids` (artifact.py:79-89) mints a fresh ULID through `sdlc_md.mint_v3_id` on every call, and `new()` calls it under `--dry-run` as well as on the real run (artifact.py:1283). A v3 preview therefore prints `would create BG-01M9B893 -> .../BG-01M9B893-probe-thing.md`, and the real run, or a second preview, draws a different id. The same defect was fixed for `artifact.py batch --dry-run` (it now prints a placeholder and a note that ids are minted at write time, `V3_PREVIEW_ID` and `V3_PREVIEW_NOTE`, artifact.py:1372-1373); the single-artefact path never got the treatment. Reproduced on current main in a throwaway v3 project: two consecutive `new --dry-run` runs printed BG-01M9B893 and BG-01M9B8FE for the same title. A sequential-id project previews the exact id, so only v3 is affected.

## Steps to Reproduce

1. In a scratch directory create `sdlc-studio/.config.yaml` holding `schema_version: 3`.
2. Run `artifact.py --root . new --type bug --title "probe thing" --affects x.py --points 1 --dry-run` twice.
3. The two runs print different ids, each presented as `would create <id> -> <path>`, and the real run mints a third.

## Proposed Fix

In `new()`, when the project is schema v3 and `dry_run` is set, build the preview from the same placeholder `batch --dry-run` uses (`V3_PREVIEW_ID`) instead of calling `_alloc_ids`, and print the `V3_PREVIEW_NOTE` sentence beside the result (a `note` key in the JSON result). Keep exact ids for sequential projects. The single-artefact path and the batch path should share one helper so they cannot drift again.

## Acceptance Criteria

- [ ] **AC1** Given a schema v3 project, when artifact.py new --dry-run previews one artefact, then its output presents no ULID as the id the real run will create and says ids are minted at write time, while a sequential-id project still previews the exact id
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_artifact.py::NewDryRunUlidPreviewTests::test_v3_single_dry_run_does_not_promise_an_id_and_v2_still_does
  - **Verified:** yes (2026-12-09)

## Impact

A reader or agent that plans around a previewed id (to cite it in a commit message, a link or a sibling artefact) cites an id that never exists. Low because the preview writes nothing and the real run's output names the true id; found as the sibling of the batch preview defect.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-08 | sdlc-studio | Filed |
