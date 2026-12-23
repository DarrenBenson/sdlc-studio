# BG2194: The review brief asks for the verdict block back and later says not to return it

> **Status:** Open
> **Severity:** Low
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/scripts/critic.py, .claude/skills/sdlc-studio/scripts/tests/test_critic_brief_verdict_path.py, .claude/skills/sdlc-studio/scripts/tests/test_critic.py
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

- [ ] **AC1 (invariant)** A brief gives one instruction on where the verdict block goes
- [ ] **AC2** The behaviour described is corrected: The return contract in a review brief opens with 'Return EXACTLY (raw data, no wrapper)' and the verdict block.
- [ ] **AC3** The proposed fix lands, pinned by a test: Open the return contract with where the block goes when the brief names a verdict file.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-23 | sdlc-studio | Filed |
