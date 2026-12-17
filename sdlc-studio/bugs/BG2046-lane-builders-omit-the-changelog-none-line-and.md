# BG2046: lane builders omit the Changelog: none line and the Refs trailers, so their lands are refused on message-refs

> **Status:** Fixed
> **Severity:** Low
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/scripts/sprint.py, .claude/skills/sdlc-studio/scripts/tests/test_lane_land.py, .claude/skills/sdlc-studio/scripts/tests/test_sprint.py, changelog.d/BG2046.md, .claude/skills/sdlc-studio/scripts/tests/test_lane_builder_brief.py
> **Origin:** pre-existing (2026-12-16)
> **Created:** 2026-12-16
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01M9Y2N9 - raised during the run, 2026-12-16T08:10:50Z

## Summary

Builders of units whose Affects name no changelog fragment wrote commit-msg.txt without a 'Changelog: none - <reason>' line (BG1975, BG1994, BG1999, BG2005, BG2033), and BG2043's builder named two ids without Refs trailers. Each land was refused by the message-refs lane and needed the message fixed by hand. The lane brief does not tell the builder either rule.

## Reach

- sprint.py lane brief commit-message guidance
- lane land message check

## Steps to Reproduce

Brief a lane for a unit whose Affects has no changelog.d fragment; the builder's commit-msg.txt has no Changelog line; `lane land` is refused on message-refs.

## Proposed Fix

State both rules in the lane brief's commit-message section, or have lane land append the Refs trailers it already computes and refuse earlier with the exact line

## Acceptance Criteria

- [ ] **AC1 (invariant)** A builder briefed by the lane writes a commit message the message-refs lane accepts
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_builder_brief.py::CommitMessageInvariantTests
  - **Verified:** yes (2026-12-17)
- [ ] **AC2** the lane brief names the Changelog none line and the Refs trailer rule
  - **Verify:** manual sprint lane brief for a unit with no fragment in Affects shows both rules

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-16 | sdlc-studio | Filed |
