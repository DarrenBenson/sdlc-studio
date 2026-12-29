# BG2278: The weekly corpus job lacks markdown-it-py so two criteria of US1005 fail there

> **Status:** Open
> **Severity:** Low
> **Points:** 1
> **Affects:** .github/workflows/lint.yml, tools/tests/test_prereq_list_is_ci_list.py
> **Origin:** pre-existing (before 2026-12-28)
> **Evidence:** GitHub Actions run 52301064704, 2026-12-28
> **Distinct-from:** BG2235
> **Created:** 2026-12-29
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01MAYEFF - raised during the run, 2026-12-29T13:46:35Z

## Summary

The `corpus-verify` job in `.github/workflows/lint.yml` installs its own short list of packages, without `markdown-it-py`. The push-prerequisite check now needs that package, so US1005 AC3 and AC4 fail in the job and pass everywhere else. The scheduled run of 2026-12-28 went red for this alone. BG2235 set a switch the job lacked, and does not change its packages.

## Reach

- .github/workflows/lint.yml

## Steps to Reproduce

Read the `corpus-verify` job of GitHub Actions run 52301064704: both criteria stop at `REFUSES: markdown-it-py is missing`.

## Proposed Fix

Add `markdown-it-py` to the job's list, which `tools/tests/test_prereq_list_is_ci_list.py` pins as a subset of `requirements-dev.txt`.

## Acceptance Criteria

- [ ] **AC1 (invariant)** On every path listed under Reach, the defect this bug reports no longer occurs: The `corpus-verify` job in `.github/workflows/lint.yml` installs its own short list of packages, without `markdown-it-py`.
- [ ] **AC2** The behaviour described is corrected: The `corpus-verify` job in `.github/workflows/lint.yml` installs its own short list of packages, without `markdown-it-py`.
- [ ] **AC3** Following the recorded steps no longer reproduces the defect: Read the `corpus-verify` job of GitHub Actions run 52301064704: both criteria stop at `REFUSES: markdown-it-py is missing`.
- [ ] **AC4** The proposed fix lands, pinned by a test: Add `markdown-it-py` to the job's list, which `tools/tests/test_prereq_list_is_ci_list.py` pins as a subset of `requirements-dev.txt`.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-29 | sdlc-studio | Filed |
