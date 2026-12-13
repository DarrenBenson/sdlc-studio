# BG1884: lessons add --global refuses any lesson whose own text contains a literal double brace, and nothing documents it

> **Status:** Fixed
> **Created:** 2026-12-10
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Affects:** .claude/skills/sdlc-studio/scripts/lessons.py, .claude/skills/sdlc-studio/scripts/tests/test_lessons_placeholders.py, .claude/skills/sdlc-studio/help/lessons.md, changelog.d/
> **Severity:** Low
> **Points:** 1
> **Evidence:** BG1011 review (RUN-01M9G9F2), new and gap
> **Distinct-from:** BG1011

## Summary

`lessons.py` `add --global` (~587) refuses the rendered lesson when `PLACEHOLDER_RE` (`\{\{.*?\}\}`, ~247) matches anywhere, so a lesson whose body quotes template syntax (a Jinja expression, a Mustache tag, this skill's own `{{config.*}}` tokens) is refused as an unfilled placeholder. The refusal is not in the help text or the lessons reference. BG1011 also proposed that the lessons registry's lint refuse a placeholder; only a unit test over the shipped files enforces it.

## Steps to Reproduce

1. `lessons.py add --global --title T --body 'Quote {{name}} in the template'`.
2. It exits 2 with the placeholder refusal.

## Proposed Fix

Refuse only the template's own unfilled section placeholders (the ones `_template.md` carries), or accept a placeholder inside a code span, and document the rule in the help text.

## Acceptance Criteria

- [ ] **AC1** Given a lesson body quoting template syntax in a code span, when lessons add --global runs, then the lesson is written
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_lessons_placeholders.py::QuotedTemplateSyntaxTests::test_add_global_accepts_quoted_template_syntax
  - **Verified:** yes (2026-12-13)
- [ ] **AC2** Given a lesson carrying one of the template's own unfilled section placeholders, then it is still refused
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_lessons_placeholders.py::QuotedTemplateSyntaxTests::test_add_global_refuses_a_template_section_placeholder
  - **Verified:** yes (2026-12-13)

## Impact

An author cannot record a lesson about templating without rewording it, and the refusal reads as if they left a section unfilled.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-10 | sdlc-studio | Created via `new` (deterministic) |
| 2026-12-13 | orchestrator | Round-3 REJECT under the operator ruling D0713 (the ledger counts it round 1 of a new delivery, so the ruling was not consumed). Carried as the ruling directs, with no fourth round: its blocking finding, an empty-fence regression from 4149bdbc4, is filed as BG1950 |
| 2026-12-13 | orchestrator | Round three (D0713) REJECTED; carried out of the sweep run at the review cap. Its blocking finding, the empty-fence regression, is filed and fixed as BG1950; no fourth round without the operator |
