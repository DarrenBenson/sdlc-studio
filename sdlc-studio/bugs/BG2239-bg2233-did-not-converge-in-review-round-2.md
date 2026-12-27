# BG2239: BG2233 did not converge in review: round 2 REJECT findings

> **Status:** Fixed
> **Severity:** Low
> **Points:** 2
> **Affects:** .github/workflows/release.yml, tools/tests/test_release_assets.py, changelog.d/BG2239.md, tools/release_body.py
> **Origin:** gap (BG2233)
> **Created:** 2026-12-26
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01MAR010 - raised during the run, 2026-12-26T03:54:50Z

## Summary

BG2233 was rejected at round 2, the review cap, by Claude (qa), so it was carried as a known issue rather than reviewed again. Filed at Low rather than the carry's default Medium: the release bar (`review.blocking_priority`) bars Medium, and Low is the most severe level it allows. The findings still open: BLOCKING: [new] AC1 still fails silently for three forms, because the final check blanks text as code that GitHub renders as a live relative link (tools/release\_body.py:118-171). Each exits 0 with `missing.md` left as written, and GitHub's markdown API returns a live link for each. (a) HTML opened on a numbered list line, `1. <div>` or `1) <div>`, then an indented fence round `<a href=missing.md>`: the marker class at :134 has no digits, while the same text under a bullet is refused. (b) A fence in a list closed by backticks indented further than :164 allows, so the check reads on to a later fence and hides a definition whose target is on its next line. (c) A definition whose label and title each hold one backtick, which :104 pairs as a code span; [gap] `[a](missing.md:12)` and `[a](https:missing.md)` pass unread, since `_FULL` takes `missing.md:` for a scheme and `https:` without slashes for a full address (tools/release\_body.py:42). GitHub drops the first link and leaves its text, and keeps the second as a relative address

## Reach

- .github/workflows/release.yml
- `tools/tests/test_release_assets.py`
- changelog.d/BG2233.md
- `tools/release_body.py`

## Steps to Reproduce

1. Read the round 2 REJECT of BG2233 in the verdict ledger.

## Proposed Fix

Fix each finding above, then deliver BG2233 again in a later run.

## Acceptance Criteria

- [ ] **AC1 (invariant)** Every finding the round 2 REJECT of BG2233 raised is closed on every path listed under Reach, not only where the reviewer saw it; each finding is its own criterion below
  - **Verify:** manual - the independent review of the redelivery re-checks every finding on every Reach path
- [ ] **AC2** The round 2 REJECT finding no longer holds: BLOCKING: [new] AC1 still fails silently for three forms, because the final check blanks text as code that GitHub renders as a live relative link (tools/release\_body.py:118-171). Each exits 0 with `missing.md` left as written, and GitHub's markdown API returns a live link for each. (a) HTML opened on a numbered list line, `1. <div>` or `1) <div>`, then an indented fence round `<a href=missing.md>`: the marker class at :134 has no digits, while the same text under a bullet is refused. (b) A fence in a list closed by backticks indented further than :164 allows, so the check reads on to a later fence and hides a definition whose target is on its next line. (c) A definition whose label and title each hold one backtick, which :104 pairs as a code span
  - **Verify:** manual - the independent review of the redelivery re-checks this finding
- [ ] **AC3** The round 2 REJECT finding no longer holds: [gap] `[a](missing.md:12)` and `[a](https:missing.md)` pass unread, since `_FULL` takes `missing.md:` for a scheme and `https:` without slashes for a full address (tools/release\_body.py:42). GitHub drops the first link and leaves its text, and keeps the second as a relative address
  - **Verify:** manual - the independent review of the redelivery re-checks this finding
- [ ] **AC4** BG2233 AC1 still passes: Every link in the body the release workflow publishes is a full address pinned to the tag being published, or an address that was full already
  - **Verify:** pytest tools/tests/test_release_assets.py::ReleaseBodyLinkTests::test_every_relative_link_is_pinned_to_the_tag
- [ ] **AC5** BG2233 AC2 still passes: Each pinned link names a file that the tagged tree holds, and a heading the file has where the link names one, or the publish step stops
  - **Verify:** pytest tools/tests/test_release_assets.py::ReleaseBodyLinkTests::test_a_link_to_a_file_or_heading_the_tag_lacks_stops_the_publish

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-26 | sdlc-studio | Filed |
