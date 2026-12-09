# BG1849: sprint sign refuses a person's name that starts RUN, RPT or RETRO and holds a digit, such as Runa2

> **Status:** Fixed
> **Severity:** Low
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/scripts/sprint.py, .claude/skills/sdlc-studio/scripts/tests/test_sprint.py, changelog.d/BG1849.md
> **Created:** 2026-12-09
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01M9BZ3M - raised during the run, 2026-12-09T02:07:46Z

## Summary

US1436's `_ARTEFACT_ID_NAME` (sprint.py:13017) matches any positional name that starts RPT, RUN or RETRO, case ignored, and holds a digit, so `sprint.py sign "Runa2"` exits 2 with "'Runa2' is an artefact id, not a person", and a handle such as rptaylor1 is refused the same way. Its comment and changelog fragment say it matches artefact ids only. US1436's QA review recorded it as [new] on its APPROVE; it was not filed.

## Steps to Reproduce

1. With a run awaiting its signature, run `sprint.py sign "Runa2"`.
2. It exits 2 naming Runa2 an artefact id.

## Proposed Fix

Anchor the pattern's suffix to an id shape (digits, or a hyphen then an id body), and pin a lower-case id, a padded id and a name starting Run as a positive control.

## Acceptance Criteria

- [ ] **AC1** sprint.py sign takes a person's name that starts RUN, RPT or RETRO but is not an artefact id, and still refuses RPT0001, rpt-0001 and a padded run id
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint.py::SignNameNotArtefactIdTests::test_a_name_starting_with_an_id_prefix_signs_and_ids_still_refuse
  - **Verified:** yes (2026-12-09)

## Impact

A signer whose name or handle starts with one of the three prefixes and holds a digit must use --principal instead; nothing is signed wrongly.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-09 | sdlc-studio | Filed |
