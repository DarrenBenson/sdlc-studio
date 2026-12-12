# BG1916: `seed_text` is called without the project root by the upgrade seed and the agents stage, and its docstring names the wrong callers

> **Status:** Fixed
> **Created:** 2026-12-11
> **Created-by:** sdlc-studio new
> **Raised-by:** Darren Benson; human; v1
> **Affects:** .claude/skills/sdlc-studio/scripts/init.py, .claude/skills/sdlc-studio/scripts/project_upgrade.py, .claude/skills/sdlc-studio/scripts/tests/test_init.py, changelog.d/
> **Severity:** Low
> **Points:** 1

## Summary

Found by the BG1880 builder and reviews. `init.seed_text(template, fields, root)` resolves double-brace config tokens only when `root` is passed. `project_upgrade.py` (the agent-instructions seed loop) calls it without `root`, as do `init.py`'s agents stage and `AGENT_FILES` loop. Today none of those templates carries a config token (only `templates/core/tsd.md` does, and the TSD is seeded through `_seed_singleton`, which passes `root`), so nothing is unresolved yet. The docstring says the init stages pass `root`, which is false for those loops, and the `_seeded` root argument has no test. The first finding named the TSD as seeded by upgrade; that part does not reproduce.

## Steps to Reproduce

1. Read `init.seed_text`'s docstring. 2. Read `project_upgrade.py` and `init.py` call sites of `seed_text`. 3. Add a config token to an agent-instruction template: it stays unresolved when seeded by upgrade or the agents stage.

## Proposed Fix

Pass `root` at every call site that has one, or state in the docstring exactly which paths pass it, and pin the `_seeded` root argument with a test.

## Acceptance Criteria

- [ ] **AC1** Every `seed_text` call site that has a project root passes it, or the docstring names the paths that do not and why
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_init.py::SeedTextRootTests::test_every_seed_path_resolves_a_config_token
  - **Verified:** yes (2026-12-12)
- [ ] **AC2** A test seeds a template carrying a config token through `_seeded` and through the upgrade seed and fails if the token stays unresolved
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_init.py::SeedTextRootTests::test_the_seeded_root_argument_is_used
  - **Verified:** yes (2026-12-12)

## Impact

A config token added to any template these paths seed would ship unresolved, with a docstring that says it cannot.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-11 | Darren Benson | Created via `new` (deterministic) |
