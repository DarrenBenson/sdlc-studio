# US1457: `repo_map` writes a blast-radius note per unit naming its callers, entry points, shipped docs and pinning tests as path:line

> **Status:** Done
> **Risk-class:** elevated
> **Delivers:** CR0790
> **Created:** 2026-12-16
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Affects:** .claude/skills/sdlc-studio/scripts/repo_map.py, .claude/skills/sdlc-studio/reference-repo-map.md, .claude/skills/sdlc-studio/scripts/tests/test_repo_map.py, .claude/skills/sdlc-studio/scripts/tests/test_blast_radius_note.py, changelog.d/US1457.md, .claude/skills/sdlc-studio/reference-scripts-surface.md, sdlc-studio/reviews/command-audit.md
> **Epic:** EP0414
> **Points:** 3
> **Persona:** Abena Osei

## User Story

**As a** head of engineering in an audited organisation
**I want** repo_map writes a blast-radius note per unit naming its callers, entry points, shipped docs and pinning tests as path:line
**So that** Abena Osei's End goal 3 is served: Know what each team's delivery costs per point and hold it to a monthly budget, whichever harness a team uses (CR0790 delivers it)

## Acceptance Criteria

- **AC1:** The note names callers, entry points, shipped docs and pinning tests as path:line. Given a fixture project with a built repo map and a unit whose Affects is `src/core.py`, where `src/cli.py` imports `core` and carries an `if __name__ == "__main__":` guard, a tracked markdown file outside `sdlc-studio/` names `core.py`, and a test file imports `core` or names `src/core.py` in its `test-census-subject` line, when `repo_map.py blast --unit <id>` runs, then it exits 0 and prints a note headed `Blast radius for <id>` with four labelled groups, Callers, Entry points, Shipped docs and Pinning tests, each entry a `path:line` whose line is the import, the guard, the doc line or the test line it stands for, and no file in the unit's Affects listed as a caller of itself. Fails on: a group missing, an entry with no line number or pointing at the wrong line, or an Affects file listed as its own caller
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_blast_radius_note.py::BlastRadiusNoteTests::test_the_note_names_each_kind_as_path_line
  - **Verified:** yes (2026-12-16)
- **AC2:** The note holds to 300 tokens and counts what it drops. Given a unit whose reach lists more entries than fit, and a unit with no reach, when `repo_map.py blast --unit <id>` runs on each, then the first note is at most 300 tokens by `lib/resume_brief.estimate_tokens` (1,200 characters), each group keeping its first entries in path order and ending `and N more` with the exact count it left out, and the second prints `none found` under each of the four groups. Fails on: a note over 300 tokens, a dropped entry not counted or miscounted, or an empty group left out
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_blast_radius_note.py::BlastRadiusNoteTests::test_the_note_is_capped_at_300_tokens_and_counts_what_it_drops
  - **Verified:** yes (2026-12-16)
- **AC3:** A missing map, an unknown unit or one with no Affects is refused. Given no `sdlc-studio/.local/repo-map.json`, or a unit id the project holds no artefact for, or a unit that declares no Affects, when `repo_map.py blast --unit <id>` runs, then it exits 2 naming the fault and its fix (`repo_map.py build`, the id it could not find, or declaring Affects) and prints no note. Fails on: exit 0, a traceback, or any part of a note printed
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_blast_radius_note.py::BlastRadiusNoteTests::test_a_missing_map_unknown_unit_or_no_affects_is_refused
  - **Verified:** yes (2026-12-16)

## Summary

From CR0790 item 2. Probed 2026-12-16: `repo_map.py` has `build`, `query` and `stats`, and a `dependents_index` (one hop, path -> importers) that no shipped command calls yet; the map stores each file's imports but not their line numbers, so the caller's line is found by reading the caller for the import of the module's stem. This story adds the `blast` verb and its section in reference-repo-map.md. Callers come from `dependents_index`; entry points are the Affects files and their callers that carry a `__main__` guard; shipped docs are tracked markdown files outside the `sdlc-studio/` artefact tree that name the file's basename; pinning tests are test files that import it, load it through `loader.load_script`, or name it in `test-census-subject`. The CR's 150 to 300 tokens is an estimate: 300 is the cap, and a unit with a small reach gets a short note. Grooming reads the same note by running the command; US1458 puts it in the briefs. Kept at 3 points.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-16 | sdlc-studio | Created via `new` (deterministic) |
| 2026-12-16 | sdlc-studio (grooming) | Groomed: three criteria; the note is a `repo_map.py blast` verb capped at 300 tokens by resume_brief.estimate_tokens |
| 2026-12-16 | Claude Opus 5.5 (run 2 of D0732) | Affects widened to reference-scripts-surface.md and command-audit.md, the registry pages the new `blast` verb and `--unit` flag regenerate (plan advisory) |
