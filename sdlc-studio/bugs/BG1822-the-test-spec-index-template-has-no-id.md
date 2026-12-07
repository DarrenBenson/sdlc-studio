# BG1822: The test-spec index template has no ID column, so artifact new and reconcile apply cannot index a test spec

> **Status:** Fixed
> **Severity:** Medium
> **Points:** 2
> **Affects:** .claude/skills/sdlc-studio/templates/indexes/test-spec.md, .claude/skills/sdlc-studio/scripts/tests/test_artifact.py, changelog.d/BG1822.md
> **Created:** 2026-12-07
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01M96Y8T - raised during the run, 2026-12-07T11:36:33Z

## Summary

templates/indexes/test-spec.md's table header is `| Spec | Epic | Cases | Automated | Status |`, with no `ID` column. `sdlc_md.find_data_header` (`lib/sdlc_md.py`:1129-1138) and reconcile's `_master_data_header` look for an `id` column, so `artifact.py new --type test-spec` creates the file with `indexed=False` (artifact.py:1345-1354, `file_finding.append_index_row` :2411-2413) and `reconcile.py apply` refuses the row: 'no UNIQUELY pinnable data table'. Schema v3 and v2 alike: every project's test-spec index stays empty. Reported by a consumer (GitHub Copilot, a fresh `init.py run` project, `/sdlc-studio test-spec`), reproduced 2026-12-07 at main b4b339a2d in a throwaway project through the shipped CLIs, with a schema-v2 control.

## Steps to Reproduce

```text
python3 .claude/skills/sdlc-studio/scripts/init.py run
python3 .claude/skills/sdlc-studio/scripts/artifact.py new --type test-spec --title 'TS one'   # prints indexed=False
python3 .claude/skills/sdlc-studio/scripts/reconcile.py apply   # WARNING: could not add missing test-spec row ... no UNIQUELY pinnable data table
```

## Proposed Fix

Give the template an ID column (preferred), and add a template lint test that every shipped index template's data table has an id-column header.

## Acceptance Criteria

- [ ] **AC1** Given a fresh init.py run project on schema v3 and on schema v2, when artifact.py new --type test-spec --title x runs, then it reports indexed=True, the test-specs `_index.md` holds a row linking the new file, and reconcile.py detect reports no missing-row drift
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_artifact.py::TestSpecIndexIndexingTests::test_new_test_spec_is_indexed_on_v3_and_v2
  - **Verified:** yes (2026-12-07)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-07 | sdlc-studio | Filed |
