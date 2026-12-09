# BG1866: the review-currency lane excuses a real AC edit as close bookkeeping under color.ui=always or diff.external

> **Status:** Fixed
> **Severity:** Medium
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/scripts/gate.py, .claude/skills/sdlc-studio/scripts/tests/test_gate_close_owned_git_config.py, .claude/skills/sdlc-studio/scripts/tests/test_gate.py
> **Evidence:** RV0030 CODE leg (CODE-1), reproduced in a scratch repo: default False, color.ui=always True, diff.external=true True. Predates the delta (e6e7243c8).
> **Created:** 2026-12-09
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01M9CSD6 - raised during the run, 2026-12-09T10:33:44Z

## Summary

gate.py `_close_owned_change_only` runs git diff --unified=0 without --no-color, --no-ext-diff or --no-textconv. Under color.ui=always the +/- lines carry escape codes, and under diff.external the tool's output replaces the diff, so no line is read as a change, the function returns True, and the review-current lane treats an acceptance-criteria edit as close-owned bookkeeping and passes it. Its docstring says anything it cannot read counts as stale.

## Steps to Reproduce

In a fixture repo with a story changed since the anchor commit (an AC line edited), set git config color.ui always (or diff.external /bin/true) and call gate._close_owned_change_only: it returns True. With default config it returns False.

## Proposed Fix

Pass --no-color --no-ext-diff --no-textconv to that git diff call, as `mutation.changed_lines` now does.

## Acceptance Criteria

- [ ] **AC1** Under color.ui=always, diff.external or a textconv driver, a real AC edit is still reported as not close-owned
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_gate_close_owned_git_config.py
  - **Verified:** yes (2026-12-09)

## Impact

A fail-open gate: on a machine with those git settings the release review-currency lane passes a changed specification as unchanged.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-09 | sdlc-studio | Filed |
