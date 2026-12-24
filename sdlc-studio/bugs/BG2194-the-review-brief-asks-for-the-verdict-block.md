# BG2194: The review brief asks for the verdict block back and later says not to return it

> **Status:** Fixed
> **Severity:** Low
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/scripts/critic.py, .claude/skills/sdlc-studio/scripts/tests/test_critic_brief_verdict_path.py, .claude/skills/sdlc-studio/scripts/tests/test_critic_review_gap_tag.py, .claude/skills/sdlc-studio/scripts/tests/test_brief_code_span_warning.py, .claude/skills/sdlc-studio/scripts/tests/test_verdict_trailing_prose.py, .claude/skills/sdlc-studio/scripts/tests/test_critic.py
> **Origin:** gap (US1456)
> **Evidence:** found while running BG2142's second repair as a reviewer in a trial project, 2026-12-23; critic.py:247 and critic.py:4074
> **Distinct-from:** BG1076
> **Created:** 2026-12-23
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01MAHA74 - raised during the run, 2026-12-23T16:14:12Z

## Summary

The return contract in a review brief opens with 'Return EXACTLY (raw data, no wrapper)' and the verdict block. The section that names the verdict file, further down, says to write that block to the file and not to return it. A reviewer that follows the first line prints a long block nobody reads, or leaves the file out.

## Reach

- .claude/skills/sdlc-studio/scripts/critic.py

## Steps to Reproduce

1. Print a review brief that names a verdict file: `critic.py brief --unit <id>`.
2. Read the return contract, then the section that names the verdict file.

## Proposed Fix

Open the return contract with where the block goes when the brief names a verdict file.

## Acceptance Criteria

- [ ] **AC1 (invariant)** A brief for one unit, for several or for a re-review gives one instruction on where the verdict block goes: the verdict file it names, and back to the caller only where it names none
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_critic_brief_verdict_path.py::BriefVerdictPathTests::test_a_brief_gives_one_place_for_the_verdict_block
  - **Verified:** yes (2026-12-23)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-23 | sdlc-studio | Filed |
| 2026-12-23 | Claude (v6.8 run 5) | Criteria written against the fix; Affects extended to what it touches |
