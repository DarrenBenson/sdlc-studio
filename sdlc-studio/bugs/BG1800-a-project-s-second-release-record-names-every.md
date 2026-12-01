# BG1800: A project's second release record names every report signed before its first release as shipped in the second

> **Status:** Fixed
> **Severity:** Medium
> **Points:** 2
> **Affects:** .claude/skills/sdlc-studio/scripts/release_cut.py, .claude/skills/sdlc-studio/scripts/tests/test_release_record_reports.py, .claude/skills/sdlc-studio/reference-scripts-domain.md, changelog.d/, .claude/skills/sdlc-studio/scripts/tests/test_release_cut.py
> **Evidence:** US1360's builder, 2026-12-01: the 6.5.1 cut's record in its worktree named RPT0002-RPT0034 and RPT0047, against the 6.5.0 record's RPT0035-RPT0046
> **Created:** 2026-12-01
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01M8P5VR - raised during the run, 2026-12-01T05:06:35Z

## Summary

`release_cut.py changelog-cut` writes a release record naming the signed reports the release shipped. For the first record it leaves out the reports already signed at the previous tag's commit, without naming them anywhere; for every later record it leaves out only the reports earlier records name. So the second record names every report the first record excluded by the tag. In this repository the 6.5.0 record names RPT0035 to RPT0046, and the 6.5.1 cut wrote RPT0002 to RPT0034 plus RPT0047, claiming 33 reports from releases up to 6.4 as shipped in 6.5.1. An audited project reading the record, or the evidence page built from it, is told the wrong runs shipped in the release.

## Steps to Reproduce

1. In a worktree of main at 04ab9ffd7, run `python3 .claude/skills/sdlc-studio/scripts/release_cut.py changelog-cut --version 6.5.1`.
2. Read the last line of `sdlc-studio/reports/releases.jsonl`: its reports list runs from RPT0002 to RPT0034 and then RPT0047.
3. The 6.5.0 line, written when no record existed, names RPT0035 to RPT0046 only.

## Proposed Fix

In `_shipped_reports`, once a record exists, also leave out the reports signed at the commit of the tag the first record names as `previous` (when it names one), so a later record names only the reports signed since the previous release: those no record names and that the first record's previous tag did not already hold.

## Acceptance Criteria

### AC1: a later record names only the reports signed since the previous release

- **Given** a fixture repository tagged `v1.0.0` with reports RPT0001 and RPT0002 signed at that commit, a first record (`1.1.0`, previous `v1.0.0`) naming RPT0003, the tag `v1.1.0`, and RPT0004 signed after it
- **When** `release_cut.py changelog-cut --version 1.2.0` writes the next record
- **Then** the `1.2.0` record's reports are exactly `["RPT0004"]`
- **Fails on:** HEAD, whose `1.2.0` record also names RPT0001 and RPT0002
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_release_record_reports.py::ReleaseRecordReportsTests::test_a_later_record_names_only_reports_since_the_previous_release
- **Verified:** yes (2026-12-01)
- **Caller:** `release_cut.py changelog-cut`, which the release cut runs

### AC2: the first record and a project with no tag are unchanged

- **Given** the same fixture before any record exists, and a second fixture with no tag at all
- **When** `release_cut.py changelog-cut` writes the first record in each
- **Then** the first names the reports not signed at the previous tag's commit, and the untagged one names every signed report, as at HEAD
- **Fails on:** a fix that drops the tag rule for the first record or leaves an untagged project's record empty
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_release_record_reports.py::ReleaseRecordReportsTests::test_the_first_record_and_an_untagged_project_are_unchanged
- **Verified:** yes (2026-12-01)
- **Caller:** `release_cut.py changelog-cut`

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-01 | sdlc-studio | Filed |
