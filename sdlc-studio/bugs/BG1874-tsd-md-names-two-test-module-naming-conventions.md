# BG1874: tsd.md names two test-module naming conventions when most modules follow a third

> **Status:** Fixed
> **Severity:** Low
> **Points:** 1
> **Affects:** sdlc-studio/tsd.md
> **Evidence:** RV0030 (v6.6.1 release review) TSD-3
> **Created:** 2026-12-10
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** none open - raised outside a delivery batch, 2026-12-10T12:05:06Z

## Summary

The TSD's test-tree section (tsd.md, the paragraph after the tree listing) says both test trees hold modules of two conventions: per-script `test_`<script>.py and per-unit lean `test_lean_`<topic>.py. Most modules in the trees follow neither: they are named for a behaviour or a fix, such as `test_gate_close_owned_git_config.py` or `test_sprint_report_md_dunder.py`. A reader learning the layout from the TSD is told the wrong rule. RV0030 TSD-3, pre-existing.

## Steps to Reproduce

Read tsd.md's 'Both test trees hold modules of each convention' paragraph, then list .claude/skills/sdlc-studio/scripts/tests/: most module names are neither a script name nor test_lean_*.

## Proposed Fix

Name the third convention, a per-behaviour module `test_`<script>_<behaviour>.py named for the behaviour or fix it pins, and say how the census attributes it, with the share of each convention left out (it drifts).

## Acceptance Criteria

- [ ] **AC1** tsd.md names the per-behaviour module convention beside the per-script and per-unit lean ones
  - **Verify:** grep 'per-behaviour' sdlc-studio/tsd.md
  - **Verified:** yes (2026-12-10)

## Impact

The TSD misdescribes the layout of the test trees.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-10 | sdlc-studio | Filed |
