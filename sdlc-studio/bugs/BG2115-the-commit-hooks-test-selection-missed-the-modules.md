# BG2115: The commit hooks' test selection missed the modules three regressions broke

> **Status:** Fixed
> **Severity:** Low
> **Points:** 3
> **Affects:** .claude/skills/sdlc-studio/scripts/gate.py,.claude/skills/sdlc-studio/scripts/tests/test_gate_selection_reaches_loaders.py, .claude/skills/sdlc-studio/scripts/tests/test_gate.py, changelog.d/BG2115.md
> **Origin:** gap (seen since v6.8 run 1 (20/12/2026))
> **Evidence:** Three regressions in v6.8 run 2 passed the commit hooks and failed the devserver1 push gate (21/12); two in run 1 the same way.
> **Distinct-from:** BG1000
> **Created:** 2026-12-21
> **Created-by:** sdlc-studio file
> **Raised-by:** Claude (orchestrator); human; v1
> **Raised-in-batch:** none open - raised outside a delivery batch, 2026-12-21T09:11:12Z

## Summary

US1472, US1470 and BG2102 each committed through the hooks green, yet each broke a test module the push gate then ran red: `test_agent_definitions.py` (agent cards), `test_lean_config_keys_read.py` (a new config read) and `test_repo_hygiene.py` (a test module's shape). Run 1's two regressions slipped past the same way. The selection maps changed files to modules and misses these repo-wide invariant tests, so a regression is found 28 minutes later on the gate host instead of at the commit.

## Reach

- .claude/skills/sdlc-studio/scripts/gate.py
- .githooks/pre-commit

## Steps to Reproduce

Stage a change to .claude/agents/sdlc-builder.md alone, or a new `cfg.get("gate.x")` read in gate.py, or a class appended below a test module's `__main__` guard, and print the hook's selection (`gate.py` suite decision as .githooks/pre-commit calls it): none of the three named modules is selected.

## Proposed Fix

Teach the selection that these invariant modules watch whole classes of file: agent cards and templates select `test_agent_definitions.py`, any script change selects `test_lean_config_keys_read.py`, any test module change selects `test_repo_hygiene.py`; derive the watch list from a declared map, with a test per class.

## Acceptance Criteria

- [ ] **AC1 (invariant)** A staged change selects every test module whose invariant the change can break, including the repo-wide invariant modules.
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_gate_selection_reaches_loaders.py
  - **Verified:** yes (2026-12-21)
- [ ] **AC2** A staged agent card or agent template selects test_agent_definitions.py; a staged script that adds a config read selects test_lean_config_keys_read.py; a staged test module selects test_repo_hygiene.py, each pinned by a test through the selection the pre-commit hook calls.
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_gate_selection_reaches_loaders.py
  - **Verified:** yes (2026-12-21)
- [ ] **AC3** The watch list is one declared map the selection reads, so adding an invariant module is one entry, not a code change.
  - **Verify:** manual read the selection code and confirm the three modules come from one declared map

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-21 | Claude (orchestrator) | Filed |
