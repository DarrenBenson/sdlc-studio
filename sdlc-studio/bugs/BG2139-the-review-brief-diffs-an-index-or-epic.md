# BG2139: The review brief diffs an index or epic that quotes an external unit's title outside the fence

> **Status:** Fixed
> **Created:** 2026-12-22
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Affects:** .claude/skills/sdlc-studio/scripts/critic.py, .claude/skills/sdlc-studio/scripts/sprint.py, .claude/skills/sdlc-studio/scripts/reconcile.py, .claude/skills/sdlc-studio/scripts/persona_memory.py, .claude/skills/sdlc-studio/scripts/persona_review.py, .claude/skills/sdlc-studio/scripts/lib/outside_text.py, .claude/skills/sdlc-studio/scripts/lib/resume_brief.py, .claude/skills/sdlc-studio/scripts/lib/sdlc_md.py, .claude/skills/sdlc-studio/reference-story.md, docs/release-notes-v6.8.0.md, docs/existing-users.md, CHANGELOG.md, sdlc-studio/trd.md, .claude/skills/sdlc-studio/scripts/tests/test_external_text_fence.py, .claude/skills/sdlc-studio/scripts/tests/test_critic_brief_several_units.py, .claude/skills/sdlc-studio/scripts/lib/lanes.py, .claude/skills/sdlc-studio/scripts/persona_resolve.py, .claude/skills/sdlc-studio/scripts/tests/test_outside_text.py, tools/test-noise-baseline.json
> **Origin:** pre-existing (2026-12, before US1391)
> **Severity:** Low
> **Points:** 3

## Summary

`critic.py brief` leaves an external unit's own artefact and its requests' out of the UNIT DIFF, but not a declared file that only copies its title. A `_index.md` row or an epic breakdown line quoting the title, committed after the base, prints outside the fence. The diff printed it before US1391 too.

The same happens in the brief of the project's own unit: when its Affects names `stories/_index.md`, its diff prints an external unit's index row unfenced. The qa goal seat reproduced this at the close of RUN-01MAE0K0.

## Reach

- .claude/skills/sdlc-studio/scripts/critic.py

## Steps to Reproduce

1. Stamp US0001 `Provenance: external` and give it Affects `src/widget.py, sdlc-studio/stories/_index.md`.
2. Commit an index row quoting its title after the run's base.
3. Run `critic.py brief --unit US0001 --seat qa --tier light`: the row prints in the UNIT DIFF, outside the fence.

## Proposed Fix

Decide by source, never by comparing words. A project holds outside text once an artefact in it, or in its git history, is stamped `Provenance: external`. From then on every brief prints the text it reads from the project only inside a fence marked as data, whichever unit the brief is of. Outside a fence stay the tool's own words, the seat card, the shipped practices, ids, commit hashes and numbers. The copy matcher, its limits and its tests go. A project that never held such a stamp keeps its briefs.

## Acceptance Criteria

- [ ] **AC1 (invariant)** No text copied from an external unit or its request prints outside the fence in a review brief's UNIT DIFF: an index row or an epic breakdown line that quotes the title is fenced, or left out by name, in the external unit's own brief and in an ordinary unit's
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_external_text_fence.py::UnitDiffWorkspaceTests::test_an_index_row_quoting_an_external_title_is_never_unfenced
  - **Verified:** yes (2026-12-23)
- [ ] **AC2** In a project that holds no outside text, in its files or its git history, the UNIT DIFF is byte-identical to the one printed before the change
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_external_text_fence.py::UnitDiffWorkspaceTests::test_a_workspace_with_no_external_unit_has_the_same_diff
  - **Verified:** yes (2026-12-22)
- [ ] **AC3** Once the project holds outside text, the whole UNIT DIFF, its commit subjects and the names of the files cut are inside one fence, in every unit's brief, however the text is worded
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_external_text_fence.py::SourceRuleTests::test_changing_the_projects_words_changes_nothing_outside_a_fence
  - **Verified:** yes (2026-12-23)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-22 | sdlc-studio | Created via `new` (deterministic) |
| 2026-12-22 | Claude (orchestrator) | Widened: an ordinary unit's brief shows the same leak |
| 2026-12-22 | Claude (v6.8 run 5) | Groomed for run 5: each criterion names its test |
| 2026-12-22 | Claude (v6.8 run 5) | AC1 states the rule that decides a copy, after the round 1 REJECT |
| 2026-12-22 | Claude (v6.8 run 5) | Closed on AC1 as reworded. The wording is provisional: Darren has been asked and has not ruled, and can hold this bug open before the tag |
| 2026-12-23 | Claude (v6.8 run 5) | Reopened by Darren Benson's ruling (D0746): AC1 is again the promise as it stood before the limit. Its test holds only the limited rule, so its Verified stamp is removed. Turned down, kept here as it read: "A copy is a run of 6 consecutive words of an external artefact's body or of a finding recorded against it, compared without case, markdown, punctuation or line breaks, or a title or finding of three to five words whole; a run mostly of paths, ids or numbers, or one the tools write into every artefact, is not one, and a paraphrase cannot be detected" |
| 2026-12-23 | Claude (v6.8 run 5) | AC2 is about the project, its git history included, and AC3 added: the diff is fenced whole once the project holds outside text (see BG2142). 3 points |
| 2026-12-23 | Claude (v6.8 run 5) | Round 1 REJECT answered: the UNIT DIFF, its commit subjects among it, leaves by the one exit every brief now has (BG2142 AC8), which splits project text on every line break |
