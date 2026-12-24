# BG2207: A test of a new artefact type fails when another test module has loaded `file_finding` again

> **Status:** Fixed
> **Severity:** Low
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/scripts/tests/test_init.py
> **Origin:** pre-existing (before 2026-12)
> **Evidence:** devserver1's push gate over the rehearsal commit cfdfe98d1, 2026-12-24
> **Created:** 2026-12-24
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** none open - raised outside a delivery batch, 2026-12-24T12:13:44Z

## Summary

`test_init.py::IssueTypeTests::test_a_new_type_is_covered_without_editing_init` replaces a function on the `file_finding` it imports itself. `init` holds the one it imported first. When another test module has loaded `file_finding` again in between, they are two modules, `init` calls the one that was not replaced, and the test fails. It passes alone and in most orders; the push gate rehearsal of 2026-12-24 failed on it.

## Reach

- `.claude/skills/sdlc-studio/scripts/tests/test_init.py`

## Steps to Reproduce

1. Import `init`.
2. Load `file_finding.py` again under its own name, as `test_file_finding.py` does.
3. Run `test_init.py`: this one test fails.

## Proposed Fix

Replace the function on the module `init` holds.

## Acceptance Criteria

- [ ] **AC1 (invariant)** The test holds `init` to the shipped table whichever test modules were loaded before it
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_init.py::IssueTypeTests::test_a_new_type_is_covered_without_editing_init
  - **Verified:** yes (2026-12-24)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-24 | sdlc-studio | Filed |
| 2026-12-24 | Claude (v6.8 run 5) | Criteria given their test, one criterion in place of three |
