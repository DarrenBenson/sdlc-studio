# BG2223: A settings file the tool cannot read has part of its text quoted outside a fence

> **Status:** Open
> **Severity:** Low
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/scripts/lib/sdlc_md.py, .claude/skills/sdlc-studio/scripts/critic.py, .claude/skills/sdlc-studio/scripts/tests/test_command_output_fence.py, .claude/skills/sdlc-studio/scripts/tests/test_sdlc_md.py, .claude/skills/sdlc-studio/scripts/tests/test_critic.py
> **Origin:** pre-existing (before 2026-12)
> **Evidence:** BG2142's last QA review, 7041fc474ded-20b90f41
> **Distinct-from:** BG2142
> **Created:** 2026-12-25
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01MAHA74 - raised during the run, 2026-12-25T16:26:38Z

## Summary

When `sdlc-studio/.config.yaml` is not valid YAML, or `review.solution_review.panel` in it is not a list, the refusal of `critic.py brief` quotes part of the file's text on stderr, outside any fence. The settings are the operator's own and none of the sources the fence promises to cover, so no criterion of BG2142 fails.

## Reach

- `.claude/skills/sdlc-studio/scripts/lib/sdlc_md.py`
- .claude/skills/sdlc-studio/scripts/critic.py

## Steps to Reproduce

1. In a project that holds a stamped artefact, write `review: [` and a line with a marked phrase to `sdlc-studio/.config.yaml`.
2. Run `critic.py brief --unit <id> --seat qa`: stderr quotes the phrase.

## Proposed Fix

Name the file and the line number alone, as the warning about a damaged verdict row does.

## Acceptance Criteria

- [ ] **AC1 (invariant)** No refusal of a brief command quotes the text of a file it could not read
- [ ] **AC2** The behaviour described is corrected: When `sdlc-studio/.config.yaml` is not valid YAML, or `review.solution_review.panel` in it is not a list, the refusal of `critic.py brief` quotes part of the...
- [ ] **AC3** The proposed fix lands, pinned by a test: Name the file and the line number alone, as the warning about a damaged verdict row does.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-25 | sdlc-studio | Filed |
