# BG2215: A page once marked by two origins that disagree is not remembered as outside text after it is cleared

> **Status:** Fixed
> **Severity:** Low
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/scripts/lib/outside_text.py, .claude/skills/sdlc-studio/scripts/tests/test_outside_text.py
> **Origin:** regression (BG2203)
> **Evidence:** the third review of BG2203, sdlc-studio/reviews/verdicts/BG2203/a2efdd06f640-838bd4ff.txt
> **Distinct-from:** BG2203, BG2142
> **Created:** 2026-12-24
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01MAHA74 - raised during the run, 2026-12-24T15:21:24Z

## Summary

Since BG2203 a page whose header gives two origins that disagree is read as outside text, even where neither says so by name. While it stands on disk a command sees it. Once it is cleared, the search of the history looks only for the word itself, so a project where no command ran in between does not remember it. The comment that calls the search a superset of what the reader accepts is untrue for this case. Before BG2203 such a page was never read as outside text.

## Reach

- `.claude/skills/sdlc-studio/scripts/lib/outside_text.py`

## Steps to Reproduce

1. Commit a page whose header holds two different origins, neither of them naming outside text.
2. Clear one of them in the next commit, before any command of the skill is run.
3. Ask for a brief: the project is read as holding no outside text.

## Proposed Fix

Search the history for every origin field and let the reader judge each version, or say in the comment and on the page what is not found.

## Acceptance Criteria

- [ ] **AC1 (invariant)** A page read as outside text because its header gives two origins that disagree is found in the history too, once it was committed, wherever a commit added or took out one of the two
  - **Verify:** manual - retired by US1491: the history search and its kept answers were removed, and every brief of every project fences its text (US1488)
  - **Verified:** manual (2026-12-28) - retired, superseded by US1491

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-24 | sdlc-studio | Filed |
| 2026-12-24 | Claude (v6.8 run 5) | Criteria given their test. Not found, and said in the code: two origins that came to disagree by a change to another line alone, such as a heading taken out from between them |
