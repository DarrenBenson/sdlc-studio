# US1451: Every status JSON form names the template that renders it and the command that renders it

> **Status:** Done
> **Risk-class:** elevated
> **Delivers:** CR0781
> **Created:** 2026-12-16
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Affects:** .claude/skills/sdlc-studio/scripts/status.py, .claude/skills/sdlc-studio/help/status.md, .claude/skills/sdlc-studio/scripts/tests/test_status.py, .claude/skills/sdlc-studio/help/hint.md, changelog.d/US1451.md
> **Epic:** EP0412
> **Points:** 1
> **Depends on:** US1449
> **Persona:** Abena Osei

## User Story

**As a** head of engineering in an audited organisation
**I want** Every status JSON form names the template that renders it and the command that renders it
**So that** Abena Osei's End goal 2 is served: Every specification and every change names an accountable person, not 'the agent' (CR0781 delivers it)

## Acceptance Criteria

- **AC1:** Given a fixture tree, when `status.py pillars --format json` and `status.py hint --format json` print, then each object's last key is `rendered_by`, holding `template: "help/status.md#visual-dashboard"`, `command: "/sdlc-studio status"` and `script: "status.py dashboard"`, and the anchor resolves to the Visual Dashboard heading in help/status.md. Fails on: no pointer, a pointer that is not the last key, or an anchor that resolves to no heading
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_status.py::JsonRenderPointerTests::test_pillars_and_hint_json_end_with_the_template_pointer
  - **Verified:** yes (2026-12-16)
- **AC2:** Given the same tree, when those two forms print, then every key they printed before (pillars: `generated_at` to `backlogs`; hint: `next_command`, `reason`, `discovery`) is present with the value it had, and the `points`, `backlog`, `tranche` and `triage-metrics` JSON forms, which no template renders, carry no `rendered_by` key. Fails on: a removed or renamed key, a changed value, or a pointer on a form no template renders
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_status.py::JsonRenderPointerTests::test_pointer_is_additive_and_only_on_rendered_forms
  - **Verified:** yes (2026-12-16)
- **AC3:** Given help/status.md and help/hint.md, when their deterministic-helper notes are read, then each names the `rendered_by` key and `status.py dashboard` as the form an agent relays. Fails on: either page still describing the JSON as the thing to render
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_status.py::JsonRenderPointerTests::test_help_pages_name_the_pointer_and_the_rendered_form
  - **Verified:** yes (2026-12-16)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-16 | sdlc-studio | Created via `new` (deterministic) |
