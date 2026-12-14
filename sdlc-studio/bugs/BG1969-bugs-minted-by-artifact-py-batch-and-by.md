# BG1969: Bugs minted by artifact.py batch and by triage still carry the {{steps}} and {{fix}} placeholders, and the shipped agent template teaches the refused form

> **Status:** Fixed
> **Severity:** Medium
> **Points:** 2
> **Affects:** .claude/skills/sdlc-studio/scripts/artifact.py, .claude/skills/sdlc-studio/scripts/triage.py, .claude/skills/sdlc-studio/templates/agent-instructions.md, .claude/skills/sdlc-studio/scripts/tests/test_artifact.py, .claude/skills/sdlc-studio/scripts/tests/test_issue_triage.py, changelog.d/, .claude/skills/sdlc-studio/scripts/tests/test_lean_verdict_finding_escape.py, .claude/skills/sdlc-studio/scripts/tests/test_confinement.py, .claude/skills/sdlc-studio/scripts/tests/test_lean_retro_v3_ids.py, .claude/skills/sdlc-studio/scripts/tests/test_lean_no_depth_gate.py, .claude/skills/sdlc-studio/scripts/tests/test_sdlc_md.py, .claude/skills/sdlc-studio/SKILL.md, .claude/skills/sdlc-studio/help/bug.md
> **Created:** 2026-12-14
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01M9RZ6R - raised during the run, 2026-12-14T06:57:59Z

## Summary

(pre-existing) BG1954 made `artifact.py new --type bug` refuse a bug without steps or fix, but only at `cmd_new` (.claude/skills/sdlc-studio/scripts/artifact.py ~1747). `artifact.py batch --type bug` with an item naming no steps or fix writes a bug whose body holds `{{steps}}` and `{{fix}}` (reproduced on current main in a throwaway project), and `triage.py`'s decomposition mints bugs through `artifact.new` with only points, severity and affects (triage.py ~117), so those carry the same placeholders that validate reports as unresolved. Separately, `templates/agent-instructions.md` line 60, which seeds a project's agent file, still shows `artifact.py new --type bug --title "..." --affects ... --points 3` with no `--steps`/`--fix`, a command the shipped tool refuses. BG1954's review also found the `args.type == "bug"` guard is pinned only incidentally (by unrelated tests that happen to mint non-bug types without steps).

## Steps to Reproduce

1. In a throwaway project write spec.json as `[{"title":"A thing breaks","affects":"a.py","points":1,"summary":"It breaks."}]`.
2. Run `python3 .claude/skills/sdlc-studio/scripts/artifact.py batch --type bug --spec spec.json --root .`: it succeeds.
3. `grep -n '{{' sdlc-studio/bugs/BG0001-*.md` shows `{{steps}}` and `{{fix}}`.
4. Read .claude/skills/sdlc-studio/templates/agent-instructions.md line 60.

## Proposed Fix

Apply the same steps-and-fix check to every bug item in `batch` before any id is reserved, refusing the whole batch and naming the item and field. For triage, either require steps and fix for each decomposed bug or write a neutral, validate-clean scaffold line instead of a placeholder, and say which in the triage help. Update the template line to show `--steps` and `--fix` (or `--fields-file`). Add a direct test that a non-bug `new` without steps or fix is accepted, so the type guard is pinned on purpose.

## Acceptance Criteria

- [ ] **AC1** Given a batch spec with a bug item whose steps or fix is absent or whitespace only, when `artifact.py batch --type bug` runs (with or without `--dry-run`), then it refuses, names the item and the missing field, and writes nothing: no bug file, no index row and no id reserved
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_artifact.py::BugBodyFieldsTests::test_batch_refuses_a_bug_item_without_steps_or_fix
  - **Verified:** yes (2026-12-14)
- [ ] **AC2** Given an Issue decomposed by triage into bugs, when the bugs are minted, or previewed by a triage dry run, then no bug body holds a `{{steps}}` or `{{fix}}` placeholder that validate reports
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_issue_triage.py::TriageBugBodyTests::test_a_decomposed_bug_carries_no_steps_or_fix_placeholder
  - **Verified:** yes (2026-12-14)
- [ ] **AC3** Given the shipped templates/agent-instructions.md, when its artifact.py example for a bug is read, then it passes steps and fix (or a fields file) so the command it teaches is one the tool accepts
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_artifact.py::BugBodyFieldsTests::test_the_agent_template_shows_steps_and_fix_for_a_bug
  - **Verified:** yes (2026-12-14)
- [ ] **AC4** Given `artifact.py new` for a story with no steps or fix, when it runs, then it succeeds, and removing the `args.type == "bug"` condition fails this test directly
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_artifact.py::BugBodyFieldsTests::test_a_non_bug_new_without_steps_or_fix_is_accepted
  - **Verified:** yes (2026-12-14)

## Impact

The two bulk paths write bugs validate then flags, and every new project's agent file tells its agent to run a command the tool refuses. Medium: the template is the default onboarding text and the placeholder bugs are written by the tool itself.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-14 | sdlc-studio | Filed |
| 2026-12-14 | Claude (orchestrator) | Acceptance criteria tightened at plan from the opening goal panel: each fix covers every path the defect reaches (BG1969 dry runs and whitespace; BG1970 the converse container close, ordered items, comment openers and same-container controls; BG1973 a deterministic timer and the join bound) |
