# BG2144: A verdict file written from a script records its reviewer model as unknown

> **Status:** Open
> **Created:** 2026-12-22
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Affects:** .claude/skills/sdlc-studio/scripts/lib/verdict_provenance.py, .claude/skills/sdlc-studio/scripts/critic.py, .claude/skills/sdlc-studio/scripts/tests/test_verdict_reviewer_model.py
> **Origin:** gap (US1242)
> **Severity:** Low
> **Points:** 1

## Summary

The transcript reader credits a verdict file only to a Write or Edit call, or to a shell command that holds the body verbatim. A reviewer who writes the file from a script is recorded as `reviewer-model:unknown`, and nothing says so when the verdict is recorded. In RUN-01MAE0K0, 46 of 52 delivery rows read unknown, so the report's table of reviews by model family says little.

## Reach

- `.claude/skills/sdlc-studio/scripts/lib/verdict_provenance.py`
- .claude/skills/sdlc-studio/scripts/critic.py

## Steps to Reproduce

1. Have a reviewer write its verdict file from a Python script run in the shell, by relative path.
2. Record it with `critic.py record --from-verdict`.
3. The row reads `reviewer-model:unknown`, though the reviewer's transcript names its model.

## Proposed Fix

Print a warning naming `--reviewer-model` when a recorded verdict's model is unknown, carry that flag in the record command the brief prints, and credit a script that names the verdict file.

## Acceptance Criteria

- [ ] **AC1 (invariant)** An unknown reviewer model is never recorded without a warning
- [ ] **AC2** Recording a verdict whose model cannot be read prints a warning that names `--reviewer-model`
- [ ] **AC3** The record command a brief prints carries `--reviewer-model`

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-22 | sdlc-studio | Created via `new` (deterministic) |
