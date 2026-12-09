# BG1843: reconcile apply writes a garbled heading into the story index's Stories by Epic view when a story's Epic field is a markdown link

> **Status:** Fixed
> **Severity:** Medium
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/scripts/reconcile.py, .claude/skills/sdlc-studio/scripts/tests/test_lean_derived_figures_honest.py, .claude/skills/sdlc-studio/scripts/tests/test_reconcile.py, changelog.d/BG1843.md
> **Created:** 2026-12-08
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01M96Y8T - raised during the run, 2026-12-08T16:42:38Z

## Summary

`reconcile.project_epic_view` (reconcile.py ~3541) groups stories by `sdlc_md.norm_id(str(fv.get("epic") ...))`, passing the whole Epic field. The shipped story template writes the linked form `> **Epic:** [EP0001: Base epic](../epics/EP0001-base-epic.md)`, and `norm_id` of that string is `EP0001BASEEPICEPICSEP0001BASEEPICMD`. `find_by_id` finds no such epic, so the group heading is written as `### EP0001BASEEPICEPICSEP0001BASEEPICMD` with no link and no title, and all of that epic's stories sit under it. Reproduced on current main in a throwaway project: edit US0001's Epic field to the linked form, run `reconcile.py apply`; the view's heading becomes the garbled key, and the next apply is a fixed point, so nothing flags it. BG0426 fixed the same unread linked Epic field for the epic story census; this reader was missed. BG1824 reads the Epic field through `EPIC_ID_SEARCH_RE` for the added-row Epic cell, which is the extraction to reuse.

## Steps to Reproduce

1. In a project with one epic and one story, set the story's header to `> **Epic:** [EP0001: Base epic](../epics/EP0001-base-epic.md)`.
2. Run `reconcile.py --root . apply`.
3. Open sdlc-studio/stories/_index.md: the `## Stories by Epic` heading under it reads `### EP0001BASEEPICEPICSEP0001BASEEPICMD`.

## Proposed Fix

Extract the epic id from the Epic field with `sdlc_md.EPIC_ID_SEARCH_RE` (epic ids only, both schemes) before grouping, falling back to `No epic` when the field names none, exactly as the added-row path does. Add a linked-Epic story to the existing epic-view tests, in v2 and v3.

## Acceptance Criteria

- [ ] **AC1** Given a story whose Epic field is a markdown link to an existing epic, in either id scheme, when reconcile.py apply derives the Stories by Epic view, then the story sits under the epic's linked heading and no heading is built from the whole field text
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_lean_derived_figures_honest.py::EpicViewLinkedEpicFieldTests::test_a_linked_epic_field_groups_under_the_epic_heading
  - **Verified:** yes (2026-12-09)

## Impact

Any project using the shipped story template's linked Epic field gets a corrupted by-epic view on the first apply, and the garbage is permanent and invisible to detect, so the main navigation page of the story index is wrong. Medium because it is the template's default form and the tool itself writes the bad text.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-08 | sdlc-studio | Filed |
