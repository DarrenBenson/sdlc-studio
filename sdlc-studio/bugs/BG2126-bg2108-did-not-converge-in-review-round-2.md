# BG2126: BG2108 did not converge in review: round 2 REJECT findings

> **Status:** Fixed
> **Severity:** Low
> **Points:** 1
> **Affects:** .githooks/commit-msg, tools/prd_changelog_row.py, tools/tests/test_prd_changelog_row.py, tools/tests/test_lean_prd_refresh.py, .claude/skills/sdlc-studio/scripts/gate.py, changelog.d/BG2126.md, tools/test-noise-baseline.json, .claude/skills/sdlc-studio/scripts/tests/test_gate.py
> **Origin:** regression (BG2108)
> **Created:** 2026-12-22
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01MAE0K0 - raised during the run, 2026-12-22T06:22:33Z

## Summary

BG2108 was rejected at round 2, the review cap, by Claude (qa), so it was carried as a known issue rather than reviewed again. Filed at Low rather than the carry's default Medium: the release bar (`review.blocking_priority`) bars Medium, and Low is the most severe level it allows. The findings still open: BLOCKING: [regression] The traceback refusal survives one call further on. `_git` runs with `text=True` and no encoding (tools/prd\_changelog\_row.py, `_git`), so its input and output still go through a strict codec. Under an 8-bit locale (LC\_ALL=en\_US.ISO-8859-1) `message_subject` cannot encode the U+FFFD that the new `errors="replace"` read puts in, nor a UTF-8 em dash, so a commit whose BG2108 row is there is refused with `UnicodeEncodeError`. In any locale, a staged PRD holding one byte that is not UTF-8 is refused with `UnicodeDecodeError` from `git show`, row or no row. Both were reproduced through the real hook. The hook from before this unit passes the same latin-1 message in that locale, the real pre-commit is green there, and an ASCII message lands there as a control. This contradicts the new comment "a decode error must never refuse a commit", the changelog's "a message that is not UTF-8 is judged, not refused" and the docstring's exit-0 promise. The reach is narrow: a non-UTF-8 locale, or a PRD with a bad byte. Fix, tried in a clone: give `_git` `encoding="utf-8", errors="replace"` in place of `text=True`, after which both cases exit 0; [gap] no test pins the PRD clause in the message-refs "enforces" text that `--list` prints: deleting it survives all 11 tests in tools/tests/test\_prd\_changelog\_row.py

## Reach

- .githooks/commit-msg
- `tools/prd_changelog_row.py`
- `tools/tests/test_prd_changelog_row.py`
- `tools/tests/test_lean_prd_refresh.py`
- .claude/skills/sdlc-studio/scripts/gate.py
- changelog.d/BG2108.md
- tools/test-noise-baseline.json

## Steps to Reproduce

1. Read the round 2 REJECT of BG2108 in the verdict ledger.

## Proposed Fix

Fix each finding above, then deliver BG2108 again in a later run.

## Acceptance Criteria

- [ ] **AC1 (invariant)** Every finding the round 2 REJECT of BG2108 raised is closed on every path listed under Reach, not only where the reviewer saw it; each finding is its own criterion below
  - **Verify:** manual - the independent review of the redelivery re-checks every finding on every Reach path
- [ ] **AC2** The round 2 REJECT finding no longer holds: BLOCKING: [regression] The traceback refusal survives one call further on. `_git` runs with `text=True` and no encoding (tools/prd\_changelog\_row.py, `_git`), so its input and output still go through a strict codec. Under an 8-bit locale (LC\_ALL=en\_US.ISO-8859-1) `message_subject` cannot encode the U+FFFD that the new `errors="replace"` read puts in, nor a UTF-8 em dash, so a commit whose BG2108 row is there is refused with `UnicodeEncodeError`. In any locale, a staged PRD holding one byte that is not UTF-8 is refused with `UnicodeDecodeError` from `git show`, row or no row. Both were reproduced through the real hook. The hook from before this unit passes the same latin-1 message in that locale, the real pre-commit is green there, and an ASCII message lands there as a control. This contradicts the new comment "a decode error must never refuse a commit", the changelog's "a message that is not UTF-8 is judged, not refused" and the docstring's exit-0 promise. The reach is narrow: a non-UTF-8 locale, or a PRD with a bad byte. Fix, tried in a clone: give `_git` `encoding="utf-8", errors="replace"` in place of `text=True`, after which both cases exit 0
  - **Verify:** pytest tools/tests/test_prd_changelog_row.py::PrdChangelogRowHookTests::test_an_8_bit_locale_and_a_non_utf8_prd_never_refuse_with_a_traceback
  - **Verified:** yes (2026-12-22)
- [ ] **AC3** The round 2 REJECT finding no longer holds: [gap] no test pins the PRD clause in the message-refs "enforces" text that `--list` prints: deleting it survives all 11 tests in tools/tests/test\_prd\_changelog\_row.py
  - **Verify:** pytest tools/tests/test_prd_changelog_row.py::PrdChangelogRowHookTests::test_the_listed_message_refs_rule_states_the_prd_clause
  - **Verified:** yes (2026-12-22)
- [ ] **AC4** BG2108 AC1 still passes: A commit that changes `sdlc-studio/prd.md` with no Changelog row naming its unit is refused by the commit-msg hook itself, on this machine, before any suite is sent to the gate host; the same commit with the row lands. Fails on: a refusal that only a suite run gives
  - **Verify:** pytest tools/tests/test_prd_changelog_row.py::PrdChangelogRowHookTests::test_the_hook_refuses_a_prd_change_with_no_row_and_takes_one_with_it
  - **Verified:** yes (2026-12-22)
- [ ] **AC5** BG2108 AC2 still passes: The refusal names the unit id the row must carry, read from the commit message being judged
  - **Verify:** pytest tools/tests/test_prd_changelog_row.py::PrdChangelogRowTests::test_the_refusal_names_the_committing_unit
  - **Verified:** yes (2026-12-22)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-22 | sdlc-studio | Filed |
| 2026-12-22 | Claude (v6.8 run 4) | Resized to 1 point: the carry copied its parent's size, and what is left is a small fix |
