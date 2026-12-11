# BG1880: init.py seeds the TSD from its template with five {{config.coverage.*}} tokens left unrendered

> **Status:** Fixed
> **Created:** 2026-12-10
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Affects:** .claude/skills/sdlc-studio/scripts/init.py, .claude/skills/sdlc-studio/templates/core/tsd.md, .claude/skills/sdlc-studio/scripts/tests/test_init.py, changelog.d/
> **Severity:** Low
> **Points:** 1
> **Evidence:** BG0953 review (RUN-01M9G9F2), pre-existing
> **Distinct-from:** BG0953

## Summary

`init.py` `_seed_singleton` (init.py ~597, reached by `init --scaffold` and the guided `tsd` stage) writes `templates/core/tsd.md` through `seed_text`, which fills only `project_name`, `date` and `last_updated`. The template carries five `{{config.coverage.unit}}`, `{{config.coverage.integration}}` and `{{config.coverage.e2e}}` tokens (tsd.md lines 41, 42, 43, 51 and 160), so every seeded `tsd.md` ships them verbatim. BG0953 fixed the same class for the full story template only; no bug tracks the TSD seed.

## Steps to Reproduce

1. Run `init.py` with the scaffold on a scratch project.
2. `grep -c 'config.coverage' sdlc-studio/tsd.md` prints 5.

## Proposed Fix

Resolve `{{config.<dotted.key>}}` tokens from the merged project config when seeding a singleton (leaving an unknown key visible), or drop the tokens from the template in favour of the configured figure; pin it with a test on the seeded TSD.

## Acceptance Criteria

- [ ] **AC1** Given a scratch project, when init seeds `sdlc-studio/tsd.md`, then the file carries no `{{config.` token and states the configured coverage figures
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_init.py::SingletonSeedConfigTokenTests::test_a_seeded_tsd_carries_no_config_token
  - **Verified:** yes (2026-12-11)

## Impact

A new project's first TSD states its coverage targets as template syntax, which a reader or the TSD review reads as unfilled.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-10 | sdlc-studio | Created via `new` (deterministic) |
