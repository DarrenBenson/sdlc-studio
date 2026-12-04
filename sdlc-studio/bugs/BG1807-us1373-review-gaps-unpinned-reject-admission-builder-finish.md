# BG1807: US1373 review gaps: unpinned reject admission, builder finish writers and cache boundary, a double-counted repair brief, and a repair cache default shorter than the builder card's

> **Status:** Fixed
> **Severity:** Low
> **Points:** 2
> **Affects:** .claude/skills/sdlc-studio/scripts/critic.py, .claude/skills/sdlc-studio/scripts/lib/lanes.py, .claude/skills/sdlc-studio/scripts/sprint.py, .claude/skills/sdlc-studio/templates/config-defaults.yaml, .claude/skills/sdlc-studio/scripts/tests/test_resume_cache_warm.py, .claude/skills/sdlc-studio/scripts/tests/test_critic.py, .claude/skills/sdlc-studio/scripts/tests/test_sprint.py
> **Created:** 2026-12-03
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01M8SNP2 - raised during the run, 2026-12-03T01:09:01Z

## Summary

US1373's round-1 review (sdlc-studio/reviews/verdicts/US1373/430e47cbc143-874d7ae6.txt) owed five [gap]s that its repair left open. The admission branch of `critic.answered_reject` is not pinned by any test, so reverting its seat match to identity only survives the suite. Removing both builder finish writers (the `record_agent` call after sprint.py lane return and the one in `drive._after_builder`) leaves `test_resume_cache_warm` green. The minutes <= limit boundary in `lanes.cache_decision` is unpinned. Each sprint.py lane brief --repair run logs a resume or fresh event, so a brief printed twice counts twice in the report's Agent starts line. The shipped `routing.cache_minutes.repair` default of 5 sits against the shipped sdlc-builder card's 1h cache lifetime, so a warm builder is briefed fresh.

## Steps to Reproduce

Revert answered_reject's seat match to identity only, or delete both record_agent finish writers, or change minutes <= limit to minutes < limit in lanes.cache_decision, and run test_resume_cache_warm.py: each mutant survives. Run sprint.py lane brief --units <unit> --repair twice for one unit and read sprint.py report: Agent starts counts 2. Compare templates/config-defaults.yaml routing.cache_minutes.repair with templates/agents/sdlc-builder.md cacheTtl.

## Proposed Fix

Pin the admission branch, both finish writers and the cache boundary with tests that fail on each mutant; log one start per lane rather than per brief print; align the repair default with the builder card's cache lifetime or say why it differs.

## Acceptance Criteria

- [ ] **AC1** Each of the three mutants (identity-only admission, both finish writers removed, the cache boundary moved) fails `test_resume_cache_warm.py`
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_resume_cache_warm.py
  - **Verified:** yes (2026-12-04)
- [ ] **AC2** Two lane brief --repair prints for one unit count one start in sprint report's Agent starts line
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_resume_cache_warm.py
  - **Verified:** yes (2026-12-04)
- [ ] **AC3** The shipped repair cache default matches the builder card's cache lifetime, or reference-config.md says why it differs
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_resume_cache_warm.py
  - **Verified:** yes (2026-12-04)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-03 | sdlc-studio | Filed |
