# BG2114: Two gate config keys US1470 reads are missing from reference-config.md

> **Status:** Fixed
> **Severity:** Low
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/reference-config.md, changelog.d/BG2114.md
> **Origin:** regression (US1470)
> **Evidence:** devserver1 push gate red on `test_lean_config_keys_read`; reproduced on agentbox01 21/12.
> **Distinct-from:** BG1497
> **Created:** 2026-12-21
> **Created-by:** sdlc-studio file
> **Raised-by:** Claude (orchestrator); human; v1
> **Raised-in-batch:** none open - raised outside a delivery batch, 2026-12-21T09:11:04Z

## Summary

US1470 added `gate.flake_bug_after` (gate.py) and `gate.solo_retry_timeout_factor` (`verify_ac.py`) without documenting them, so `test_lean_config_keys_read` is red and the push gate refuses main.

## Reach

- .claude/skills/sdlc-studio/reference-config.md
- .claude/skills/sdlc-studio/scripts/gate.py
- `.claude/skills/sdlc-studio/scripts/verify_ac.py`

## Steps to Reproduce

Run `.venv/bin/pytest -q .claude/skills/sdlc-studio/scripts/tests/test_lean_config_keys_read.py`: it lists both keys as not in reference-config.md.

## Proposed Fix

Document both keys, default and meaning, in .claude/skills/sdlc-studio/reference-config.md under the gate keys.

## Acceptance Criteria

- [ ] **AC1 (invariant)** Every config key the scripts read is documented in reference-config.md.
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_lean_config_keys_read.py
  - **Verified:** yes (2026-12-21)
- [ ] **AC2** reference-config.md gives gate.flake_bug_after and gate.solo_retry_timeout_factor each its default and meaning.
  - **Verify:** grep -q "solo_retry_timeout_factor" .claude/skills/sdlc-studio/reference-config.md
  - **Verified:** yes (2026-12-21)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-21 | Claude (orchestrator) | Filed |
