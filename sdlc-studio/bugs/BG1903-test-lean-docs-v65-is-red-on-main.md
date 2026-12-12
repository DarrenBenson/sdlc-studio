# BG1903: `test_lean_docs_v65` is red on main: its 6.4 project fixture now carries personas.standard: block, because BG1671 seeds it from the config template

> **Status:** Fixed
> **Created:** 2026-12-11
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Affects:** tools/tests/test_lean_docs_v65.py,changelog.d/BG1903.md
> **Severity:** High
> **Points:** 1

## Summary

BG1671 (835fc3b49) made the config template carry personas: standard: block, so init.py run now writes it. `tools/tests/test_lean_docs_v65.py`::`_fixture_64` builds 'a project as 6.4 left it ... and no personas.standard' by running init.py, so the fixture now has the key: `test_the_help_pages_name_the_refusals_65_adds` no longer sees migrate write standard: report, and `test_existing_users_has_the_64_to_65_upgrade_path` sees a different owed list. Both pass at f9eb48ffe and fail at 9ad57c108. The BG1671 landing's suite selection did not pick this module, so the hooks let it through.

## Steps to Reproduce

1. pytest tools/tests/test_lean_docs_v65.py at main. 2. Two tests fail.

## Proposed Fix

Make `_fixture_64` true to its docstring: strip the personas block from the init-written config so it reads as a 6.4 project did.

## Acceptance Criteria

- [ ] **AC1** The 6.4 fixture holds no personas.standard, so the 6.4 to 6.5 upgrade path and the help pages' refusals test pass
  - **Verify:** pytest tools/tests/test_lean_docs_v65.py::DocsV65Tests
  - **Verified:** yes (2026-12-12)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-11 | sdlc-studio | Created via `new` (deterministic) |
