# BG1954: artifact.py new leaves {{steps}} and {{fix}} placeholders in a bug body when they are omitted

> **Status:** Fixed
> **Severity:** Medium
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/scripts/artifact.py,.claude/skills/sdlc-studio/scripts/tests/test_artifact.py,changelog.d/,.claude/skills/sdlc-studio/scripts/tests/test_bug_escape_fields.py,.claude/skills/sdlc-studio/scripts/tests/test_confinement.py,.claude/skills/sdlc-studio/scripts/tests/test_lean_no_depth_gate.py,.claude/skills/sdlc-studio/scripts/tests/test_lean_retro_v3_ids.py,.claude/skills/sdlc-studio/scripts/tests/test_lean_verdict_finding_escape.py,.claude/skills/sdlc-studio/help/bug.md,.claude/skills/sdlc-studio/SKILL.md
> **Created:** 2026-12-13
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01M9N1TC - raised during the run, 2026-12-13T09:21:41Z

## Summary

`artifact.py new --type bug` builds the body with `_text(f, "steps", "{{steps}}")` and `_text(f, "fix", "{{fix}}")` (artifact.py ~640), so a fields file or flag set that omits steps or fix writes the literal placeholders and the next commit's validate refuses the artefact. `file_finding.py file` already refuses the omission up front (confirmed on a dry run: 'missing required field(s): steps, fix'); `artifact.py new --dry-run` accepts the same input and reports a would-create. Raised by the BG1951 paperwork.

## Steps to Reproduce

1. Run `python3 .claude/skills/sdlc-studio/scripts/artifact.py new --type bug --title T --affects scripts/artifact.py --points 1 --severity Low --summary s --ac a --verify "manual x" --dry-run`.
2. It reports a would-create with no complaint about steps or fix.
3. Without `--dry-run` the file carries `{{steps}}` and `{{fix}}`, and validate refuses it at the next commit.

## Proposed Fix

Make `artifact.py new --type bug` refuse a missing steps or fix, naming the fields, as `file_finding.py` does, on both the dry run and the real run.

## Acceptance Criteria

- [ ] **AC1** artifact.py new --type bug without steps or fix is refused, naming both fields, and writes nothing.
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_artifact.py::BugOmittedStepsFixTests::test_new_bug_without_steps_or_fix_is_refused
  - **Verified:** yes (2026-12-14)
- [ ] **AC2** The same omission is refused on --dry-run.
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_artifact.py::BugOmittedStepsFixTests::test_dry_run_refuses_the_same_omission
  - **Verified:** yes (2026-12-14)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-13 | sdlc-studio | Filed |
| 2026-12-14 | orchestrator | Affects widened to the five test modules whose fixtures file a bug without steps or fix, and the two doc recipes that show it |
