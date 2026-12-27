# BG2233: The links on a GitHub release page lead nowhere

> **Status:** Fixed
> **Severity:** Low
> **Points:** 2
> **Affects:** .github/workflows/release.yml, tools/tests/test_release_assets.py, changelog.d/BG2233.md, tools/release_body.py
> **Origin:** pre-existing (before v6.7.0)
> **Escaped:** yes
> **Shipped-in:** v6.8.0
> **Evidence:** the published v6.7.0 and v6.8.0 release pages, 2026-12-25, after the release
> **Created:** 2026-12-25
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** none open - raised outside a delivery batch, 2026-12-25T22:13:22Z

## Summary

The release workflow publishes `docs/release-notes-<tag>.md` as the release's body as it stands. Its relative links are written from `docs/`, and GitHub reads a relative link in a release body from the repository root. So on the v6.7.0 and v6.8.0 pages `existing-users.md`, `known-issues.md` and `../CHANGELOG.md` lead nowhere, and on v6.8.0's so do `harnesses.md` and the link to `reference-story.md`. The same links work in the file on GitHub.

## Reach

- .github/workflows/release.yml

## Steps to Reproduce

1. Open <https://github.com/DarrenBenson/sdlc-studio/releases/tag/v6.8.0>.
2. Follow the link to the known issues page: it is not found.

## Proposed Fix

In the workflow, write each relative link as a full one pinned to the tag before publishing, and check that each names a file, and a heading where it has one, in the tagged tree. The published pages are not to be edited under this bug: that is the owner's decision.

## Root Cause

The workflow was written to publish the notes file as it stands, and the notes were checked as a file: the link check in this repository resolves each link from `docs/`, where they all work. Nobody rendered the text as GitHub renders a release body, which resolves the same links from the repository root, so neither release's review could see it.

Checking each link from the place the text is published to, before the release is created, would have caught it. `tools/release_body.py` now does that and stops the publish on a link it cannot resolve.

## Acceptance Criteria

- [ ] **AC1 (invariant)** Every link in the body the release workflow publishes is a full address pinned to the tag being published, or an address that was full already
  - **Verify:** pytest tools/tests/test_release_assets.py::ReleaseBodyLinkTests::test_every_relative_link_is_pinned_to_the_tag
- [ ] **AC2** Each pinned link names a file that the tagged tree holds, and a heading the file has where the link names one, or the publish step stops
  - **Verify:** pytest tools/tests/test_release_assets.py::ReleaseBodyLinkTests::test_a_link_to_a_file_or_heading_the_tag_lacks_stops_the_publish

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-25 | sdlc-studio | Filed |
