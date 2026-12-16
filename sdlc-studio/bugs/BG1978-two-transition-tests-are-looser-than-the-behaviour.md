# BG1978: Two transition tests are looser than the behaviour they guard: the sealed-run reopen check and the Ready-to-Done downgraded-miss claim

> **Status:** Fixed
> **Severity:** Low
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/scripts/tests/test_sprint.py, .claude/skills/sdlc-studio/scripts/tests/test_transition.py, .claude/skills/sdlc-studio/scripts/tests/test_gitutil_fixture_template.py
> **Created:** 2026-12-14
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01M9RZ6R - raised during the run, 2026-12-14T06:58:39Z

## Summary

BG1967 narrowed `test_sprint.py`'s `TheSealIsATransactionTests` reopen assertion (~line 19036) to "no requirement names the run id or SEALED", so a seal refusal reworded without either token would pass; it no longer checks that the Done refusal is the only requirement left. BG1966 rewrote `transition.py`'s `_unready_items` docstring to say the move from Ready to Done reports a downgraded miss only beside an enforced miss, but no test holds that: the mutant reporting a downgraded miss on its own survives (BG1966 review). BG1966's new `test_judgement_mode_warns_on_ready_to_done` also rewrites `verify-report.json` with its own contents, a no-op that suggests a freshness step the test does not need.

## Steps to Reproduce

1. Read .claude/skills/sdlc-studio/scripts/tests/test_sprint.py ~19036-19042: the assertion filters requirements on `run_id` or `SEALED`.
2. In .claude/skills/sdlc-studio/scripts/transition.py make the Ready-to-Done path report a downgraded item when no enforced item is missing; run .claude/skills/sdlc-studio/scripts/tests/test_transition.py: it passes.
3. Read `test_judgement_mode_warns_on_ready_to_done`: `rp.write_text(rp.read_text(...))` changes nothing.

## Proposed Fix

Assert in `test_sprint.py` that after `sprint.py reopen` the requirements for US0101 to In Progress are exactly the one Done-reopen refusal (or move a non-Done story so the list is empty). Add a Ready-to-Done case with a downgraded miss and no enforced miss that asserts nothing is reported. Drop the no-op rewrite or replace it with the step it was meant to be.

## Acceptance Criteria

- [ ] **AC1** Given a sealed run reopened with `sprint.py reopen`, when the requirements for a batch story's next move are read, then the test asserts the exact remaining set, so a seal refusal reworded without the run id or SEALED still fails it
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint.py::TheSealIsATransactionTests::test_reopen_is_recorded_and_keeps_the_signature_it_breaks
  - **Verified:** yes (2026-12-16)
- [ ] **AC2** Given a Ready story missing only a downgraded Definition of Ready item, when it moves to Done, then nothing is reported, and a mutant that reports the downgraded miss alone fails the test
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_transition.py::UngatedReadyTests::test_a_downgraded_miss_alone_is_not_reported_at_done
  - **Verified:** yes (2026-12-16)
- [ ] **AC3** Given the judgement-mode test, when it is read, then it performs no no-op file rewrite
  - **Verify:** manual read .claude/skills/sdlc-studio/scripts/tests/test_transition.py::UngatedReadyTests::test_judgement_mode_warns_on_ready_to_done: no step rewrites a file with its own contents

## Impact

Both claims can regress without a red test. Low.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-14 | sdlc-studio | Filed |
| 2026-12-16 | Claude | Affects widened at repair: the builder found the fix needs a file the grooming missed |
