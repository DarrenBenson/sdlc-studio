# BG1994: An eval fixture still teaches the bug command without summary, steps or fix, and the doc test that pins them scans only top-level docs

> **Status:** Fixed
> **Severity:** Low
> **Points:** 1
> **Affects:** evals/scenarios/09-lean-sprint.json, .claude/skills/sdlc-studio/scripts/tests/test_artifact.py
> **Evidence:** v6.6.2 run, BG1969 review
> **Created:** 2026-12-14
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** none open - raised outside a delivery batch, 2026-12-14T22:25:11Z

## Summary

evals/scenarios/09-lean-sprint.json embeds an old agent-instructions snapshot (near its line 66) that teaches `artifact.py new --type bug --title "..." --affects "a.py, b.py" --points 3` with no `--summary`, `--steps` or `--fix`, a form refused since BG1954. `test_every_shipped_bug_example_passes_summary_steps_and_fix` (`.claude/skills/sdlc-studio/scripts/tests/test_artifact.py`, about line 4366) scans SKILL.md, help/*.md, top-level templates/*.md and reference-*.md only, so a bug example under a nested templates folder, in evals or elsewhere in the skill passes unchecked. A repo-wide sweep found no such example in shipped docs today.

## Steps to Reproduce

1. `grep -n "type bug" evals/scenarios/09-lean-sprint.json`: the example has no --summary, --steps or --fix.
2. Read the glob list in `test_every_shipped_bug_example_passes_summary_steps_and_fix`.

## Proposed Fix

Refresh the snapshot in 09-lean-sprint.json from the current agent template, and widen the doc test to every Markdown file under the skill (recursive) plus evals/scenarios/*.json.

## Acceptance Criteria

- [ ] **AC1** Given evals/scenarios/09-lean-sprint.json, when its bug command examples are read, then each passes --summary, --steps and --fix
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_artifact.py::BugBodyFieldsTests::test_every_shipped_bug_example_passes_summary_steps_and_fix
  - **Verified:** yes (2026-12-16)
- [ ] **AC2** Given a bug example without --summary under a nested skill folder or an eval scenario, when the doc test runs, then it fails naming the file
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_artifact.py::BugBodyFieldsTests::test_the_scan_reaches_nested_docs_and_eval_scenarios
  - **Verified:** yes (2026-12-16)

## Impact

An eval run models the agent on a command form the skill now refuses, and a future example can regress unseen.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-14 | sdlc-studio | Filed |
