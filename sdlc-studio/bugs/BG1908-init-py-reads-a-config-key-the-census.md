# BG1908: init.py reads a config key the census cannot resolve, so main is red on the config-keys-read check

> **Status:** Fixed
> **Created:** 2026-12-11
> **Created-by:** sdlc-studio new
> **Raised-by:** Darren Benson; human; v1
> **Affects:** .claude/skills/sdlc-studio/scripts/init.py, .claude/skills/sdlc-studio/scripts/tests/test_init.py, changelog.d/
> **Severity:** High
> **Points:** 1

## Summary

BG1880 added `_resolve_config_tokens` to init.py, which calls config.get(root, m.group(1)) for whatever config-token token the seeded TSD carries. `test_lean_config_keys_read.py`::ConfigKeysReadTests::`test_a_key_the_code_reads_must_be_in_the_reference_and_the_defaults` requires every config read to resolve to a named key, so a key known to the reference and the defaults, and it fails on main naming init.py:594. The landing gate did not select that census for the change, so it landed red.

## Steps to Reproduce

On main, run `python3 -m pytest .claude/skills/sdlc-studio/scripts/tests/test_lean_config_keys_read.py`: the test fails with ['init.py:594'] as a read out of reach.

## Proposed Fix

Name the config keys the shipped TSD template's tokens may read in a module constant and read only those (a loop over the constant resolves for the census), leaving any other token visibly unfilled; pin that the constant matches the tokens the shipped template carries.

## Acceptance Criteria

- [ ] **AC1** every config read in init.py resolves to a named key and the config-keys-read census passes
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_lean_config_keys_read.py::ConfigKeysReadTests::test_a_key_the_code_reads_must_be_in_the_reference_and_the_defaults
  - **Verified:** yes (2026-12-11)
- [ ] **AC2** the TSD seeded by init still has each config-token token the shipped template carries filled from config, and an unknown token is left unfilled
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_init.py -k config_token
  - **Verified:** yes (2026-12-11)

## Impact

main is red on a census test, so every push-boundary full suite fails and any landing whose selection includes `test_lean_config_keys_read.py` is refused (BG1850 was).

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-11 | Darren Benson | Created via `new` (deterministic) |
