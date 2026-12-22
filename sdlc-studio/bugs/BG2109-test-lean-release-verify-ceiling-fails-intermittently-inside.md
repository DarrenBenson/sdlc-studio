# BG2109: `test_lean_release_verify_ceiling` fails intermittently inside the commit hook's parallel selection and passes alone

> **Status:** Fixed
> **Severity:** Low
> **Points:** 2
> **Affects:** .claude/skills/sdlc-studio/scripts/tests/test_lean_release_verify_ceiling.py, changelog.d/BG2109.md
> **Origin:** pre-existing (unknown; first seen 2026-12-21)
> **Created:** 2026-12-21
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01MAAV49 - raised during the run, 2026-12-21T01:35:24Z

## Summary

Landing US1466 on 2026-12-21, the commit hook's selection failed ReleaseVerifyCeilingTests::`test_the_verify_ceiling_defaults_to_the_gate_host_figure`; the same test passed alone on main, alone with US1466's diff applied to main, and beside US1466's new test module, and the unchanged land passed on retry. US1468's builder saw the same test fail in its selection. The test records the timeout by patching sys.modules['`verify_ac`'].`verify_story`, so a sibling test that replaces or reloads `verify_ac` in the same worker can leave it recording nothing.

## Reach

- `.claude/skills/sdlc-studio/scripts/tests/test_lean_release_verify_ceiling.py`

## Steps to Reproduce

1. Land a unit whose selection includes the ceiling test and many verify_ac tests at -n 2.
2. The ceiling test sometimes fails; rerunning it alone passes.

## Proposed Fix

Find the sibling that replaces `verify_ac` in sys.modules (pytest -p xdist ordering, or --lf with -n 2 and a fixed seed) and make the ceiling test patch the object the lane actually calls, or isolate it.

## Acceptance Criteria

- [ ] **AC1 (invariant)** The verify ceiling test gives the same verdict alone and inside any selection.
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_lean_release_verify_ceiling.py
  - **Verified:** yes (2026-12-22)
- [ ] **AC2** AC2: The ceiling test passes in ten consecutive runs of the selection that failed it, and its patch target is the module object gate.py imports.
  - **Verify:** manual run the US1466 land selection at -n 2 ten times and read the ceiling test's result

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-21 | sdlc-studio | Filed |
