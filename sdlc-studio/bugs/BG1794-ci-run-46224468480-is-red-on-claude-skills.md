# BG1794: CI run 46224468480 is red on `.claude/skills/sdlc-studio/scripts/tests/test_critic_verdict_provenance.py`::VerdictProvenanceTests::`test_a_same_project_reviewer_resolves_from_its_own_folder`

> **Status:** Fixed
> **Severity:** High
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/scripts/tests/test_critic_verdict_provenance.py
> **Created:** 2026-11-29
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** none open - raised outside a delivery batch, 2026-11-29T05:51:50Z

## Summary

CI run 46224468480 on main went red on `.claude/skills/sdlc-studio/scripts/tests/test_critic_verdict_provenance.py::VerdictProvenanceTests::test_a_same_project_reviewer_resolves_from_its_own_folder`, which no open flaky bug names, so the run is a regression and nothing is pushed until main is green.

## Evidence

The failure is `AssertionError: 'x9' unexpectedly found in "recorded US0001 APPROVE [delivery] round 1 -> /tmp/sdlc-tests.Md9t7fBw4j/tmprcx9nvv8/proj-b/sdlc-studio/reviews/critic-verdicts.md\nnote: US0001's verdict file was written by agent r1 ..."`, at test_critic_verdict_provenance.py:410. The record went to the right folder and named the right agent, r1: the `x9` the assertion found is inside the random `tempfile.TemporaryDirectory()` name, `tmprcx9nvv8`, which the record line prints. The test names its decoy agent `x9` and asserts `assertNotIn("x9", out)` over the whole output, so any run whose temporary directory name happens to contain `x9` reads red, whatever the code does. The push that ran it (96a50499c..9125b599a) changed neither `critic.py` nor this test.

## Steps to Reproduce

Read the failed log of CI run 46224468480 (gh run view 46224468480 --log-failed), then run each failing test locally: `.claude/skills/sdlc-studio/scripts/tests/test_critic_verdict_provenance.py::VerdictProvenanceTests::test_a_same_project_reviewer_resolves_from_its_own_folder`.

## Proposed Fix

In `.claude/skills/sdlc-studio/scripts/tests/test_critic_verdict_provenance.py`, make the decoy's absence a claim about the output's own words rather than a bare two-character substring: give the decoy an agent id no temporary path can contain, or assert on the sentence that would name it (`written by agent <decoy>`), so a random directory name can never match. Check the module's other `assertNotIn` over printed output for the same flaw and fix any found the same way. The mutant the test names (the other projects' folders read ahead of the repository's own, so the row names the decoy) must still turn it red.

## Acceptance Criteria

- [ ] **AC1** `test_a_same_project_reviewer_resolves_from_its_own_folder` passes when the temporary directory's name contains the decoy agent's id, and still fails when the other projects' folders are read ahead of the repository's own.
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_critic_verdict_provenance.py::VerdictProvenanceTests::test_a_same_project_reviewer_resolves_from_its_own_folder
  - **Verified:** yes (2026-11-29)
- [ ] **AC2** No assertion in the module that a short id is absent from printed output can be matched by a temporary path the test prints.
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_critic_verdict_provenance.py
  - **Verified:** yes (2026-11-29)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-11-29 | sdlc-studio | Filed |
