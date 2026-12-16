# BG2050: The review-currency anchor dates a commit in git's own %cI form, so two tests read red under git 2.43

> **Status:** Fixed
> **Severity:** Low
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/scripts/gate.py,.claude/skills/sdlc-studio/scripts/tests/test_review_current_sign_stamp.py,changelog.d/BG2050.md, .claude/skills/sdlc-studio/scripts/tests/test_gate.py
> **Origin:** gap (BG1817)
> **Evidence:** RUN-01M9Y2N9, BG2030 landing on agentbox01 (git 2.43.0), 2026-12-16
> **Created:** 2026-12-16
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01M9Y2N9 - raised during the run, 2026-12-16T12:09:19Z

## Summary

`gate._anchor_prose_commit` (gate.py:1939) returns the commit date exactly as `git log --format=%H %cI` prints it. Git 2.43 (Ubuntu 24.04, agentbox01) prints a UTC date as `2020-01-01T00:00:00+00:00`; the gate host and StudyPC print `2020-01-01T00:00:00Z`. `test_review_current_sign_stamp.py` pins the `Z` form, so `test_a_single_commit_anchor_still_dates_from_that_commit` and `test_the_commit_date_not_the_author_date_dates_the_anchor` fail on any host whose git prints the offset, and every commit that selects the module is refused there (BG2030's landing was).

## Reach

- .claude/skills/sdlc-studio/scripts/gate.py

## Steps to Reproduce

On a host with git 2.43:

```bash
python3 -m pytest -q .claude/skills/sdlc-studio/scripts/tests/test_review_current_sign_stamp.py
```

2 failed: `'2020-01-01T00:00:00+00:00' != '2020-01-01T00:00:00Z'`.

## Proposed Fix

Normalise the date `_anchor_prose_commit` returns to one form (UTC, `Z`) whatever git prints, so the result does not depend on the git version, and keep the tests pinning the normalised form.

## Acceptance Criteria

- [ ] **AC1 (invariant)** Given a commit whose committer date is in UTC, when `gate._anchor_prose_commit` dates it, then it returns the same `YYYY-MM-DDTHH:MM:SSZ` string whether git prints `%cI` as `+00:00` or as `Z`
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_review_current_sign_stamp.py::ReviewCurrentSignStampTests::test_the_anchor_date_does_not_depend_on_git_s_offset_spelling
  - **Verified:** yes (2026-12-16)
- [ ] **AC2** Given a host with git 2.43, when the review-currency stamp tests run, then they pass
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_review_current_sign_stamp.py
  - **Verified:** yes (2026-12-16)
- [ ] **AC3** Given a commit dated in a non-UTC offset, when the anchor is dated, then it is converted to the same instant in UTC, not merely respelled
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_review_current_sign_stamp.py::ReviewCurrentSignStampTests::test_a_non_utc_commit_date_is_converted_to_utc
  - **Verified:** yes (2026-12-16)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-16 | sdlc-studio | Filed |
