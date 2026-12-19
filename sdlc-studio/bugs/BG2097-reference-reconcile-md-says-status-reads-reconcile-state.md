# BG2097: reference-reconcile.md says status reads reconcile-state.json and prints a reconcile line, but no script reads that file

> **Status:** Fixed
> **Severity:** Low
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/reference-reconcile.md, changelog.d/BG2097.md
> **Origin:** pre-existing (BG2091 QA review (RUN-01MA245S))
> **Evidence:** sdlc-studio/reviews/verdicts/BG2091/57d1f311cc21-0eda1097.txt
> **Created:** 2026-12-17
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01MA245S - raised during the run, 2026-12-17T14:15:57Z

## Summary

reference-reconcile.md (the reconcile triggers section) says `/sdlc-studio status` reads `.local/reconcile-state.json` to detect a fired trigger and emits a 'Reconcile recommended because...' line, and documents the file's schema. No script under .claude/skills/sdlc-studio/scripts reads or writes reconcile-state.json, so the page describes a mechanism the skill does not have and contradicts help/status.md as corrected by BG2091. Found by the BG2091 QA review as pre-existing.

## Reach

- .claude/skills/sdlc-studio/reference-reconcile.md
- .claude/skills/sdlc-studio/help/status.md

## Steps to Reproduce

grep -rn reconcile-state.json .claude/skills/sdlc-studio/scripts finds nothing; read reference-reconcile.md beside help/status.md.

## Proposed Fix

Either remove the reconcile-state.json paragraph and schema from reference-reconcile.md and state the triggers as operator guidance, or build the state file and the status line it describes, with a test.

## Acceptance Criteria

- [ ] **AC1 (invariant)** A reference page describes only mechanisms a shipped script implements: no skill page names reconcile-state.json unless a shipped script (outside tests) reads it.
  - **Verify:** shell test -z "$(grep -rl --include=*.md 'reconcile-state' .claude/skills/sdlc-studio)" || grep -rlq --include=*.py --exclude-dir=tests 'reconcile-state' .claude/skills/sdlc-studio/scripts
  - **Verified:** yes (2026-12-19)
- [ ] **AC2** The behaviour described is corrected: reference-reconcile.md's reconcile triggers section no longer says `/sdlc-studio status` reads `.local/reconcile-state.json` or emits a 'Reconcile recommended because...' line, and no longer documents that file's schema; the triggers stand as operator guidance.
  - **Verify:** shell ! grep -qE 'reconcile-state|Reconcile recommended because' .claude/skills/sdlc-studio/reference-reconcile.md
  - **Verified:** yes (2026-12-19)
- [ ] **AC3** Following the recorded steps no longer reproduces the defect: reference-reconcile.md and help/status.md agree that status prints no reconcile recommendation and that the cadence triggers are advice for the operator.
  - **Verify:** shell grep -q 'prints no reconcile recommendation' .claude/skills/sdlc-studio/help/status.md && grep -qi 'operator' .claude/skills/sdlc-studio/reference-reconcile.md && ! grep -q 'reconcile-state' .claude/skills/sdlc-studio/reference-reconcile.md
  - **Verified:** yes (2026-12-19)
- [ ] **AC4** The proposed fix lands: the cadence triggers table (epic close, ship, CR action, more than 7 days) is kept in reference-reconcile.md as guidance.
  - **Verify:** shell grep -q 'More than 7 days since last reconcile' .claude/skills/sdlc-studio/reference-reconcile.md
  - **Verified:** yes (2026-12-19)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-17 | sdlc-studio | Filed |
| 2026-12-18 | Claude (grooming) | Groomed: a Verify line under each criterion; criteria tightened from the bug body |
