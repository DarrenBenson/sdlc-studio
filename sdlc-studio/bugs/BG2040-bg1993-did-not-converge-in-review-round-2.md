# BG2040: BG1993 did not converge in review: round 2 REJECT findings

> **Status:** Fixed
> **Severity:** Low
> **Points:** 2
> **Affects:** .claude/skills/sdlc-studio/scripts/triage.py, .claude/skills/sdlc-studio/scripts/validate.py, .claude/skills/sdlc-studio/scripts/tests/test_triage_scaffold.py, changelog.d/BG2040.md, .claude/skills/sdlc-studio/scripts/tests/test_validate.py, .claude/skills/sdlc-studio/scripts/transition.py, .claude/skills/sdlc-studio/scripts/tests/test_transition.py, tools/test-noise-baseline.json
> **Origin:** regression (BG1993)
> **Created:** 2026-12-16
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01M9Y2N9 - raised during the run, 2026-12-16T05:53:23Z

## Summary

BG1993 was rejected at round 2, the review cap, by qa-seat-BG1993-claude (qa), so it was carried as a known issue rather than reviewed again. Filed at Low rather than the carry's default Medium: the release bar (`review.blocking_priority`) bars Medium, and Low is the most severe level it allows. The findings still open: BLOCKING: [regression] The new test module `test_triage_scaffold` still has no entry in tools/test-noise-baseline.json, so `tools/tests/test_test_noise.py::test_every_collected_module_has_a_noise_budget_entry` (tools/tests/test\_test\_noise.py:508) is still red at HEAD 4bca92d28 ("1 collected test module(s) have no entry in tools/test-noise-baseline.json ...: test\_triage\_scaffold"), run in a detached worktree. The baseline's last change is 9a98fa988 (BG2033), origin/main has no fix, and the repair commit does not touch the file. Record the module at 0 in the baseline inside this unit and name tools/test-noise-baseline.json in Affects; [gap] Mutant M7 (transition message hard-coded to "(the bug's fix)") still SURVIVES (2 passed): the AC2 test leaves only the fix standing, so the field name is pinned for one field of three (transition.py:1226). Assert the summary or steps field is named too; [gap] Mutant M11 (`scaffold_lines(text)[:1]` in the transition gate) still SURVIVES (2 passed): no test asserts the refusal lists every standing field (transition.py:1222); [gap] Mutant M10 (id slot `[A-Za-z]+\d+` widened to `\S+`) still SURVIVES across test\_triage\_scaffold and test\_validate (223 passed): the id shape in `_scaffold_re` is unpinned (triage.py:149); [gap] validate's `triage_scaffold_lines` still imports triage unguarded (validate.py:806) while transition swallows ImportError (transition.py:1223-1224) "an unimportable triage must not break the verb"; the two readers of one helper still treat a missing triage differently, with no sentence explaining why

## Reach

- .claude/skills/sdlc-studio/scripts/triage.py
- .claude/skills/sdlc-studio/scripts/validate.py
- `.claude/skills/sdlc-studio/scripts/tests/test_triage_scaffold.py`
- changelog.d/BG1993.md
- `.claude/skills/sdlc-studio/scripts/tests/test_validate.py`
- .claude/skills/sdlc-studio/scripts/transition.py

## Steps to Reproduce

1. Read the round 2 REJECT of BG1993 in the verdict ledger.

## Proposed Fix

Fix each finding above, then deliver BG1993 again in a later run.

## Acceptance Criteria

- [ ] **AC1 (invariant)** Every finding the round 2 REJECT of BG1993 raised is closed on every path listed under Reach, not only where the reviewer saw it; each finding is its own criterion below
  - **Verify:** pytest tools/tests/test_test_noise.py::test_every_collected_module_has_a_noise_budget_entry
  - **Verified:** yes (2026-12-16)
- [ ] **AC2** The round 2 REJECT finding no longer holds: BLOCKING: [regression] The new test module `test_triage_scaffold` still has no entry in tools/test-noise-baseline.json, so `tools/tests/test_test_noise.py::test_every_collected_module_has_a_noise_budget_entry` (tools/tests/test\_test\_noise.py:508) is still red at HEAD 4bca92d28 ("1 collected test module(s) have no entry in tools/test-noise-baseline.json ...: test\_triage\_scaffold"), run in a detached worktree. The baseline's last change is 9a98fa988 (BG2033), origin/main has no fix, and the repair commit does not touch the file. Record the module at 0 in the baseline inside this unit and name tools/test-noise-baseline.json in Affects
  - **Verify:** pytest tools/tests/test_test_noise.py::test_every_collected_module_has_a_noise_budget_entry
  - **Verified:** yes (2026-12-16)
- [ ] **AC3** The round 2 REJECT finding no longer holds: [gap] Mutant M7 (transition message hard-coded to "(the bug's fix)") still SURVIVES (2 passed): the AC2 test leaves only the fix standing, so the field name is pinned for one field of three (transition.py:1226). Assert the summary or steps field is named too
  - **Verify:** manual - the independent review of the redelivery re-checks this finding
- [ ] **AC4** The round 2 REJECT finding no longer holds: [gap] Mutant M11 (`scaffold_lines(text)[:1]` in the transition gate) still SURVIVES (2 passed): no test asserts the refusal lists every standing field (transition.py:1222)
  - **Verify:** manual - the independent review of the redelivery re-checks this finding
- [ ] **AC5** The round 2 REJECT finding no longer holds: [gap] Mutant M10 (id slot `[A-Za-z]+\d+` widened to `\S+`) still SURVIVES across test\_triage\_scaffold and test\_validate (223 passed): the id shape in `_scaffold_re` is unpinned (triage.py:149)
  - **Verify:** manual - the independent review of the redelivery re-checks this finding
- [ ] **AC6** The round 2 REJECT finding no longer holds: [gap] validate's `triage_scaffold_lines` still imports triage unguarded (validate.py:806) while transition swallows ImportError (transition.py:1223-1224) "an unimportable triage must not break the verb"; the two readers of one helper still treat a missing triage differently, with no sentence explaining why
  - **Verify:** manual - the independent review of the redelivery re-checks this finding
- [ ] **AC7** BG1993 AC1 still passes: Given a bug whose summary, steps or fix still holds a triage scaffold line, when validate reads it, then it reports the line
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_triage_scaffold.py::TriageScaffoldTests::test_validate_reports_an_unreplaced_scaffold_line
  - **Verified:** yes (2026-12-16)
- [ ] **AC8** BG1993 AC2 still passes: Given such a bug, when it is moved to Fixed, then the transition warns or refuses naming the field
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_triage_scaffold.py::TriageScaffoldTests::test_fixed_transition_names_an_unreplaced_scaffold_field
  - **Verified:** yes (2026-12-16)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-16 | sdlc-studio | Filed |
| 2026-12-16 | Claude | AC1 and AC2 made executable; Affects names tools/test-noise-baseline.json, where the missing entry goes |
