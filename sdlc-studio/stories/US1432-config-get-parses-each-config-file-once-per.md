# US1432: config.get parses each config file once per content, so a close or sprint run reads its settings without re-parsing YAML on every key

> **Status:** Done
> **Risk-class:** elevated
> **Delivers:** CR0773
> **Created:** 2026-12-07
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Affects:** .claude/skills/sdlc-studio/scripts/config.py, .claude/skills/sdlc-studio/scripts/tests/test_config_parse_cache.py, changelog.d/US1432.md
> **Epic:** EP0403
> **Points:** 2
> **Persona:** Abena Osei

## User Story

**As a** Abena Osei
**I want** config.get to parse each config file once per content, so a close or sprint run reads its settings without re-parsing YAML on every key
**So that** CR0773 is delivered by work that can be planned and checked, and every close, sprint and test run stops paying for repeated parses

## Acceptance Criteria

### AC1: Repeated reads of an unchanged config parse each file once

- **Given** a fixture project with a `.config.yaml` override and the skill's `config-defaults.yaml`
- **When** `config.get` is called 50 times for different keys in one process, with `yaml.safe_load` counted
- **Then** each of the two files is parsed once, and every call returns the value the uncached `load_config` gives. Fails on: HEAD, where each `get` parses both files again (104 parses inside one 44.7 s close test, measured on 2026-12-06)
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_config_parse_cache.py::ConfigParseCacheTests::test_ac1_unchanged_config_is_parsed_once_per_file
- **Verified:** yes (2026-12-07)

### AC2: A changed file is read afresh, however quickly it changed

- **Given** the same project, read once through `config.get`
- **When** `.config.yaml` is rewritten with a different value of the same byte length inside the same filesystem timestamp tick, and then removed
- **Then** the next `get` returns the new value, and after removal the skill default; the cache is keyed on each file's content, never on its modification time or size alone. Fails on: a cache keyed on mtime and size, which returns the stale value
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_config_parse_cache.py::ConfigParseCacheTests::test_ac2_a_rewritten_or_removed_override_is_read_afresh
- **Verified:** yes (2026-12-07)

### AC3: A caller cannot change what the next caller reads

- **Given** a `load_config` result
- **When** the caller mutates a nested dict or list in it
- **Then** the next `load_config` and `get` return the file's values, unchanged; and the BG0093 degrade path (an unreadable or malformed override gives the default with one warning) and the US1297 refusal (a present override with no PyYAML) behave as before. Fails on: a shared cached object handed out by reference
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_config_parse_cache.py::ConfigParseCacheTests::test_ac3_a_mutated_result_does_not_leak_and_error_paths_are_unchanged
- **Verified:** yes (2026-12-07)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-07 | sdlc-studio | Created via `new` (deterministic) |
| 2026-12-07 | plan | Added under D0697 from the test-diet design pass: `config.load_config` re-parses both YAML files on every `config.get`, 74% of one 44.7 s close test |
