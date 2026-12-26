# BG2226: Six behaviours that v6.8's last reviews read as right have no test that fails without them

> **Status:** Fixed
> **Severity:** Low
> **Points:** 3
> **Affects:** .claude/skills/sdlc-studio/scripts/tests/test_command_output_fence.py, .claude/skills/sdlc-studio/scripts/tests/test_external_text_fence.py, .claude/skills/sdlc-studio/scripts/tests/test_outside_text.py, .claude/skills/sdlc-studio/scripts/tests/test_lane_run.py, .claude/skills/sdlc-studio/scripts/tests/test_github_sync.py, changelog.d/BG2226.md
> **Origin:** gap (BG2142)
> **Evidence:** the last reviews of BG2142, BG2213, BG2220 and BG2222
> **Distinct-from:** BG2142
> **Created:** 2026-12-25
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01MAHA74 - raised during the run, 2026-12-25T16:26:49Z

## Summary

The reviewers removed or undid each of these and the tests they ran stayed green. The code is right in each case.

1. The `guard_streams()` call that writes hidden characters as escapes.
2. The place of the rule, which has to come before a brief's first fence.
3. The fenced check of `recut_prompt` in `lib/drive.py`.
4. `arm.ended()` at the normal end of a bounded command (`lib/lanes.py`, BG2222).
5. The GitHub sync tests match a stdout line by its start alone (BG2213).
6. A read-only `.local` that holds an older kept answer has the history searched on every call (BG2220).

## Reach

- `.claude/skills/sdlc-studio/scripts/lib/sdlc_md.py`
- .claude/skills/sdlc-studio/scripts/critic.py
- .claude/skills/sdlc-studio/scripts/lib/drive.py
- .claude/skills/sdlc-studio/scripts/lib/lanes.py
- `.claude/skills/sdlc-studio/scripts/lib/outside_text.py`

## Steps to Reproduce

1. Remove the `guard_streams()` call from `lib/sdlc_md.py`.
2. Run `pytest` on `test_command_output_fence.py`: 17 pass.

## Proposed Fix

Give each a test that fails when it is undone.

## Acceptance Criteria

- [ ] **AC1 (invariant)** Hidden characters a command prints are written as escapes, and a brief states the rule before its first fence: each has a test that fails when it is undone
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_command_output_fence.py::LastReviewGapTests::test_hidden_characters_are_escaped_and_the_rule_comes_first
  - **Verified:** yes (2026-12-26)
- [ ] **AC2** The fenced check of `recut_prompt` and the search of a read-only store that holds an older answer each have a test that fails when it is undone
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_outside_text.py::LastReviewGapTests::test_a_prompt_is_cut_again_and_an_older_answer_is_searched_past
  - **Verified:** yes (2026-12-26)
- [ ] **AC3** A bounded command that ends normally ends its arm, and a GitHub sync test reads the whole of the line it expects
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_run.py::LastReviewGapTests::test_a_command_that_ends_normally_ends_its_arm
  - **Verified:** yes (2026-12-26)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-25 | sdlc-studio | Filed |
| 2026-12-26 | Claude (v6.9 run 1) | Groomed for the run: criteria given their tests, and the files it touches named |
