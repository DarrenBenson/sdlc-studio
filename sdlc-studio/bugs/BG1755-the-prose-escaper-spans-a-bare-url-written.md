# BG1755: The prose escaper spans a bare URL written straight against an author's code span so the two spans touch

> **Status:** Fixed
> **Severity:** Low
> **Points:** 2
> **Affects:** .claude/skills/sdlc-studio/scripts/file_finding.py, .claude/skills/sdlc-studio/scripts/tests/test_file_finding.py, changelog.d/BG1755.md
> **Evidence:** an independent reviewer's verdict in run twenty-six (RUN-01M87B5M), recorded as non-blocking and pre-existing at the unit's base (BG1304, qa seat, verdict 9a8369b48d4b-53de4086)
> **Created:** 2026-11-25
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01M87B5M - raised during the run, 2026-11-25T08:32:49Z

## Summary

After BG1304, the prose escaper never makes its own code span touch an author's. A bare URL written straight against an author's code span is still spanned whole, and that span touches the author's, which renders as one broken span. Pre-existing at the base; about 8% of a 200,000-input fuzz with author spans and URLs.

## Steps to Reproduce

1. File a finding whose title holds an author's code span followed directly by a bare URL.
2. The filed title holds two touching code spans.

## Proposed Fix

Leave a bare URL bare, or set it apart, where spanning it would touch an author's span, as BG1304 did for paths and identifiers.

## Acceptance Criteria

- [ ] **AC1** Prose holding an author's code span followed directly by a bare http(s) URL (`` `foo`https://example.com/a ``): after `_md_safe` the author's span is unchanged, no span the escaper makes touches it, the URL's text is intact, and the line raises no markdownlint MD034 (bare URL). Fails on: the URL spanned whole straight after the author's closing backtick, so the two spans touch
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_file_finding.py::MdSafeProseTests::test_a_bare_url_after_an_author_span_is_not_spanned_against_it
  - **Verified:** yes (2026-12-11)
- [ ] **AC2** The same holds for a bare URL written directly before an author's code span, the URL ending where the author's opening backtick begins. Fails on: the URL span touching the author's span on its other side
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_file_finding.py::MdSafeProseTests::test_a_bare_url_before_an_author_span_is_not_spanned_against_it
  - **Verified:** yes (2026-12-11)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-11-25 | sdlc-studio | Filed |
| 2026-12-10 | orchestrator | Groomed: criteria with Verify lines |
