# BG2097: reference-reconcile.md says status reads reconcile-state.json and prints a reconcile line, but no script reads that file

> **Status:** Open
> **Severity:** Low
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/reference-reconcile.md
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

- [ ] **AC1 (invariant)** A reference page describes only mechanisms a shipped script implements.
- [ ] **AC2** The behaviour described is corrected: reference-reconcile.md (the reconcile triggers section) says `/sdlc-studio status` reads `.local/reconcile-state.json` to detect a fired trigger and emits a...
- [ ] **AC3** Following the recorded steps no longer reproduces the defect: grep -rn reconcile-state.json .claude/skills/sdlc-studio/scripts finds nothing; read reference-reconcile.md beside help/status.md.
- [ ] **AC4** The proposed fix lands, pinned by a test: Either remove the reconcile-state.json paragraph and schema from reference-reconcile.md and state the triggers as operator guidance, or build the state file...

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-17 | sdlc-studio | Filed |
