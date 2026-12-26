# BG2229: The lone retry of a red criterion, and CI reuse, cover only criteria written as one bare pytest line

> **Status:** Fixed
> **Parent:** CR0793
> **Severity:** Medium
> **Points:** 3
> **Affects:** .claude/skills/sdlc-studio/scripts/verify_ac.py, .claude/skills/sdlc-studio/scripts/gate.py, .claude/skills/sdlc-studio/help/gate.md, .claude/skills/sdlc-studio/reference-scripts-verify.md, .claude/skills/sdlc-studio/reference-config.md, .claude/skills/sdlc-studio/scripts/tests/test_gate_solo_retry.py, .claude/skills/sdlc-studio/scripts/tests/test_gate_ci_reuse.py, .claude/skills/sdlc-studio/scripts/tests/test_verify_ac.py, .claude/skills/sdlc-studio/scripts/tests/test_gate.py, .claude/skills/sdlc-studio/scripts/tests/test_gate_vitest_batch.py, .claude/skills/sdlc-studio/scripts/tests/test_verify_lane_workers.py, .claude/skills/sdlc-studio/templates/workflows/release-gate.md, changelog.d/BG2229.md, .claude/skills/sdlc-studio/templates/config-defaults.yaml, .claude/skills/sdlc-studio/scripts/tests/test_lane_land_commit_timeout_group.py, tools/tests/test_lean_upgrade_page_docs.py
> **Origin:** gap (US1470)
> **Escaped:** yes
> **Shipped-in:** v6.8.0
> **Escaped-via:** US1470
> **Evidence:** the retry run against tag v6.8.0 in throwaway projects, 2026-12-25, after the release; CI reuse read from the code
> **Created:** 2026-12-25
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** none open - raised outside a delivery batch, 2026-12-25T22:09:44Z

## Summary

Of four criteria that fail once and pass the second time, only `pytest tests/x.py::t` is run again and reported as flaky. `pytest -q tests/x.py::t`, a shell line, and a `vitest <file> -t "<name>"` line red in the vitest batch are counted red with no second run: `verify_ac.run_one` marks a result for the retry only when the pytest batch gave it.

CI reuse has the same limit, read from the code and not run: `gate.ci_reuse_split` asks `story_pytest_files`, which names no file for a story with any other line, so the story runs in full.

CR0793's AC4 and AC5 promise both for "a criterion". `help/gate.md` says "A criterion red in the parallel pass runs again on its own", while its vitest bullet says a red one stays red.

## Reach

- `.claude/skills/sdlc-studio/scripts/verify_ac.py`
- .claude/skills/sdlc-studio/scripts/gate.py

## Steps to Reproduce

1. Write four criteria whose tests fail on the first run and pass on the second: a bare pytest node, the same with `-q`, a shell line, and a `vitest <file> -t "<name>"` line in a project with vitest.
2. Run `gate.py --release --full`.
3. The first is reported `FLAKY UNDER LOAD`. The other three are red and were run once.

## Proposed Fix

Retry any red executable criterion alone, whichever batch or run gave the verdict, and read the files a vitest, jest or flagged pytest line names for CI reuse. Make the pages say the same thing in each place.

## Root Cause

CR0793 promised the retry for "a criterion". US1470 narrowed that to "a criterion red in the parallel pass" and built it for the one batch that pass had, the pytest one. Its five tests use bare pytest nodes only. One review recorded that "the retry runs only for a node red in the parallel pytest pass" as a true claim: it checked the code against the story, and nothing checked the story against the request.

One test that drives each form a Verify line can take through the lane would have caught it, and so would reading the story's words against CR0793's own criteria.

## Acceptance Criteria

- [ ] **AC1 (invariant)** Any executable criterion that is red once and green when run again alone is reported as flaky and does not fail the lane, whatever its form: a bare pytest node, a pytest line with an option, a shell line, and a vitest or jest line from the batch
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_gate_solo_retry.py::EveryVerifierFormTests::test_every_verifier_form_is_retried_alone
- [ ] **AC2** A criterion of each of those forms that is red alone too still fails the lane
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_gate_solo_retry.py::EveryVerifierFormTests::test_every_verifier_form_red_alone_still_fails
- [ ] **AC3** With CI reuse on, a story whose vitest, jest or flagged pytest lines name files a green job covers is taken by reference, and one with a line that names no file is run
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_gate_ci_reuse.py::EveryVerifierFormTests::test_a_story_whose_lines_name_covered_files_is_referred

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-25 | sdlc-studio | Filed |
| 2026-12-26 | Claude (v6.9 run 1) | Groomed for the run: the files it touches named |
