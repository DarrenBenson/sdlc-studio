# BG1799: The weekly corpus-verify run reads US0031 AC3 and US0284 AC4 red because `test_gate.py`'s GateRealWrapperTests took 554 s in the batch, past the 450 s per-verifier ceiling

> **Status:** Fixed
> **Severity:** Low
> **Points:** 2
> **Affects:** .claude/skills/sdlc-studio/scripts/tests/test_gate.py, changelog.d/
> **Evidence:** Scheduled Lint run 46450377983 (`https://github.com/DarrenBenson/sdlc-studio/actions/runs/46450377983`), corpus-verify job, 2026-11-30T16:10Z; read and acknowledged for the 2026-12-01 push of 5896691ca
> **Distinct-from:** BG1054, BG1578
> **Created:** 2026-12-01
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01M8P5VR - raised during the run, 2026-12-01T05:00:22Z

## Summary

In scheduled Lint run 46450377983 (2026-11-30, commit e4a05ac10), the corpus-verify job reported two new red criteria, US0031::AC3 and US0284::AC4. Both select `.claude/skills/sdlc-studio/scripts/tests/test_gate.py::GateRealWrapperTests`, which the batch recorded at 554.0 s, past the 450 s per-verifier ceiling its own run is held to. On a workstation the class takes 35 s (23 passed), so the criteria are not wrong: the CI runner is slow for this class, and the weekly run stays red until the class or its ceiling changes. The push hook asks for the red run to be acknowledged by id before each push.

## Steps to Reproduce

1. Open scheduled Lint run 46450377983, job corpus-verify.
2. Its red-detail step names US0031::AC3 and US0284::AC4, each with `timeout - the batch recorded 554.0s ... past the 450s per-verifier ceiling`.
3. Locally, `python3 -m pytest -q .claude/skills/sdlc-studio/scripts/tests/test_gate.py::GateRealWrapperTests` passes 23 tests in about 35 s.

## Proposed Fix

Re-diagnosed 2026-12-10 by the round-one QA review. The class's one real gate run judges
conformance over the whole workspace when the working tree is clean: on an empty diff
`conformance.changed_story_ids` returns None by design, so the lane judges every unit. In a
clean worktree the class took about 208s with the boundary switch set and about 267s without
it, about 202s of it in the conformance lane; with one story file dirtied it took about 15s
either way. The first diagnosis, that the boundary switch caused it, compared a dirty tree with
a clean one. Make the class's real run cheap on a clean tree without weakening what the class
asserts and without changing conformance's clean-tree rule. Neither ceiling is raised.

## Acceptance Criteria

- [ ] **AC1** The class's real gate run does not see the runner's boundary switch: with
  `SDLC_STUDIO_BOUNDARY_SUITE=1` and `SDLC_GATE_BOUNDARY` set in the caller, the nested run
  reads both unset, and the caller's values are as they were afterwards
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_gate.py::GateRealWrapperTests::test_the_real_run_does_not_inherit_the_boundary_switch
  - **Verified:** yes (2026-12-10)
- [ ] **AC2** With the boundary switch set, the class runs well inside verify's default
  per-verifier ceiling
  - **Verify:** shell SDLC_STUDIO_BOUNDARY_SUITE=1 timeout 120 python3 -m pytest -q -p no:cacheprovider .claude/skills/sdlc-studio/scripts/tests/test_gate.py::GateRealWrapperTests
  - **Verified:** yes (2026-12-10)
- [ ] **AC3** A release gate on StudyPC reads US0031 AC3 and US0284 AC4 green
  - **Verify:** manual run gate.py --release on StudyPC at the next release and confirm both criteria read yes

## Further evidence

The same class also fails a local `gate.py --release`, under verify_ac's default per-verifier
ceiling of 120s. At the v6.6.1 release (2026-12-10, commit 9af93535b), the release gate on
StudyPC read US0031::AC3 and US0284::AC4 as timeouts on two runs, one on an idle machine.
`GateRealWrapperTests` passed 23 of 23 each time it ran alone there, taking about 186s. The same
commit passed the release gate on the gate host devserver1. So the class outgrows the default
ceiling on a slower workstation, as well as the corpus-verify lane's 450s ceiling in CI, and the
fix should bring both selectors well inside the default 120s.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-01 | sdlc-studio | Filed |
| 2026-12-10 | orchestrator | Further evidence: the local release gate on StudyPC times out the class under the default 120s ceiling |
| 2026-12-10 | orchestrator | Diagnosed (the nested real run inherits the boundary switch); Proposed Fix and criteria rewritten |
| 2026-12-10 | orchestrator | Re-diagnosed after the round-one REJECT: the cost is clean-tree whole-workspace conformance, not the switch |
