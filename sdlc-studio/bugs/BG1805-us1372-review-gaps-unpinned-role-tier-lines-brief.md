# BG1805: US1372 review gaps: unpinned role-tier lines, brief wording, reference pages and plan crash on non-mapping routing

> **Status:** Open
> **Severity:** Low
> **Points:** 2
> **Affects:** .claude/skills/sdlc-studio/scripts/sprint.py, .claude/skills/sdlc-studio/reference-sprint.md, .claude/skills/sdlc-studio/help/sprint.md, .claude/skills/sdlc-studio/reference-config.md, .claude/skills/sdlc-studio/scripts/tests/test_sprint.py
> **Evidence:** sdlc-studio/reviews/verdicts/US1372/ed3bb4eb714c-9fa0ff7f.txt
> **Created:** 2026-12-02
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01M8SNP2 - raised during the run, 2026-12-02T21:33:06Z

## Summary

Review of US1372 round 1 left non-blocking items: (1) sprint plan `_enrich_routing` calls routing.get on a truthy non-mapping routing and exits 1 (pre-existing); (2) no test for the invalid routing.roles brief line or the tier case fold in `role_tiers`, and the routing.roles not set brief branch is unreachable via the CLI; (3) a role whose tier routing.models does not map is briefed 'spawn the builder is mapped to...', not a sentence; (4) reference-sprint.md places the Model tier sentence before the headless-lane 'it'; lane run reads only --model; help/sprint.md says plan stamps `role_tiers` unconditionally; reference-config.md gives the routing.roles default as {} where config-defaults ships empty strings.

## Steps to Reproduce

Run sprint.py plan on a fixture whose config holds routing: on; read the brief for a role mapped to a tier with no model.

## Proposed Fix

Guard `_enrich_routing` like `role_tiers`; pin the three branches; reword the sentence; correct the three pages.

## Acceptance Criteria

- [ ] **AC1** The behaviour described is corrected: Review of US1372 round 1 left non-blocking items: (1) sprint plan `_enrich_routing` calls routing.get on a truthy non-mapping routing and exits 1...
- [ ] **AC2** Following the recorded steps no longer reproduces the defect: Run sprint.py plan on a fixture whose config holds routing: on; read the brief for a role mapped to a tier with no model.
- [ ] **AC3** The proposed fix lands, pinned by a test: Guard `_enrich_routing` like `role_tiers`; pin the three branches; reword the sentence; correct the three pages.

## Impact

Low: wording and a plan crash on a malformed config.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-02 | sdlc-studio | Filed |
