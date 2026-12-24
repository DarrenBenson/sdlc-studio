# BG2203: A title holding a Provenance field takes the external stamp off, so the verify runner executes that story's shell line

> **Status:** Fixed
> **Severity:** High
> **Points:** 5
> **Affects:** .claude/skills/sdlc-studio/reference-story.md, .claude/skills/sdlc-studio/reference-verify.md, .claude/skills/sdlc-studio/scripts/artifact.py, .claude/skills/sdlc-studio/scripts/backlog_triage.py, .claude/skills/sdlc-studio/scripts/critic.py, .claude/skills/sdlc-studio/scripts/file_finding.py, .claude/skills/sdlc-studio/scripts/lib/sdlc_md.py, .claude/skills/sdlc-studio/scripts/migrate.py, .claude/skills/sdlc-studio/scripts/reconcile.py, .claude/skills/sdlc-studio/scripts/refine.py, .claude/skills/sdlc-studio/scripts/small_change.py, .claude/skills/sdlc-studio/scripts/sprint.py, .claude/skills/sdlc-studio/scripts/tests/test_reconcile_risk_class.py, .claude/skills/sdlc-studio/scripts/tests/test_sdlc_md.py, .claude/skills/sdlc-studio/scripts/tests/test_transition_reopen.py, .claude/skills/sdlc-studio/scripts/tests/test_trust_fields.py, .claude/skills/sdlc-studio/scripts/tests/test_verify_ac.py, .claude/skills/sdlc-studio/scripts/transition.py, .claude/skills/sdlc-studio/scripts/triage.py, .claude/skills/sdlc-studio/scripts/triage_noise.py, .claude/skills/sdlc-studio/scripts/verify_ac.py, tools/test-noise-baseline.json, .claude/skills/sdlc-studio/scripts/lib/conventions.py, .claude/skills/sdlc-studio/scripts/tests/test_conventions.py
> **Origin:** pre-existing (before 2026-12)
> **Evidence:** Reproduced 2026-12-24 on 6.7.0, on main at 3d7e910b6 and on the BG2142 repair, each with an ordinary title as control: refused there, run with the crafted title. Found by the author's own hunt before BG2142's next review.
> **Created:** 2026-12-24
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01MAHA74 - raised during the run, 2026-12-24T08:46:20Z

## Summary

The reader of a metadata field takes the first match in the file and accepts a middle dot as a field's start on any line, the title included. The title stands above the metadata, so a title that spells a Provenance field of its own is read before the real one. A story stamped external then reads as the project's own: `verify_ac.py` run executes its shell Verify line, and the briefs print its text outside a fence. The same reading lets a title supply any other field, among them Status, Risk-class and Small-change. Present in 6.7.0.

## Reach

- `sdlc_md.extract_field`, `field_values`, `metadata_fields` and `tranche_ref`
- `transition._set_field` and the Small-change readers
- the Risk-class writer in reconcile
- `verify_ac.is_external`, which refine, the gate and the briefs ask

## Steps to Reproduce

1. Create a story stamped Provenance external, whose title carries, after a middle dot, a Provenance field with another value, and give it a criterion with a shell Verify line that creates a file.
2. Run verify_ac.py run on it. Expected: the line is refused. Actual: it runs.
3. With an ordinary title the same line is refused.

## Proposed Fix

Read the stamp fail-closed: any Provenance field that says external counts, whatever another line says, and so do two in the header that disagree. A single value the tool does not know stays the project's own, which BG2134's second criterion decided. Read a field in a title only where no other line has it. In a stamped artefact, read every field from the header alone: the lines above the first heading that follows a metadata field, less the title. A size (Size, Points, Derived Point Total) is the exception: the templates keep it in a section of the body, so it is read there when the header has none. A project's own pages, however they are laid out, read as they did.

Six hunts on the fix found more ways past the stamp, all older than the change, and they are fixed here: criteria copied into an artefact with no stamp, a field value that spells a second field, a test runner's option that runs a program or writes a file, and a pytest target that is a folder, a document or a path outside the project, where pytest can run words or code that are not the project's tests. One rule now covers the runners: where no shell may run, a `pytest`, `jest`, `vitest` or `go` line runs only in its plain form, the project's own test files and a test name; for pytest that is a file named `test_*.py` or `*_test.py`, since it imports any Python file it is given. One function decides it, and every command that runs or collects a story's check asks it. For the project's own stories a word that starts with a dash or an at sign is never handed to pytest as a file to collect; nothing else changes for them.

A `grep` or `file` line of such a story could read a path outside the project, or have a command that only reads the story walk the whole disk, so it now names paths inside the project alone.

A link in a stamped body (Parent, Epic, RFC, Decomposed-into, a supersession) is read no more than any other field there.

## Acceptance Criteria

- [ ] **AC1 (invariant)** Nothing else in a file takes its external stamp off: `verify_ac.py run` and `revert-check` run no shell line of a stamped story, and the lane and review briefs fence its text, whatever its title, body or a second stamp says
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_trust_fields.py::StampTests
  - **Verified:** yes (2026-12-24)
- [ ] **AC2** In a stamped artefact, no title or body supplies a field, a recorded decision override included, but for a size its header has not; in any artefact a title's field never comes before the real one, and a page with no stamp and no field in its title reads as it did, however it is laid out
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_trust_fields.py::HeaderFieldTests
  - **Verified:** yes (2026-12-24)
- [ ] **AC3** An artefact made from a stamped one keeps the stamp: a batch item, a bug carried at the review cap, a consolidated Low finding, a triaged Issue's bugs, a refined request's epic, new or shared, and its stories; and no field value a command writes into a stamped artefact is read as a second field
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_trust_fields.py::CarriedStampTests
  - **Verified:** yes (2026-12-24)
- [ ] **AC4** Where no shell may run, a pytest, jest, vitest or go line runs only in its plain form, test files of the project and a test name, and any other option or target is blocked; a grep or file line reads paths inside the project alone; no command collects the tests of a blocked line, and for any story a selector that starts with a dash is never handed to pytest as an option
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_trust_fields.py::RunnerOptionTests
  - **Verified:** yes (2026-12-24)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-24 | sdlc-studio | Filed |
| 2026-12-24 | sdlc-studio | Points 3 to 5, and AC4 and Affects widened: the plain form for every test runner, asked by every command that collects |
| 2026-12-24 | sdlc-studio | Round 1 review: a size a template keeps in the body is still read in a stamped page. The sixth hunt: a grep or file line stays inside the project |
| 2026-12-24 | sdlc-studio | Round 2 review: a check whose path climbs out of the project with `..` is refused, after a glob as anywhere else |
| 2026-12-24 | sdlc-studio | The push gate rehearsal: a filed page's stamp is read by `prose_value`, as every free-text field is |
| 2026-12-24 | Claude (v6.8 run 5) | Speed only: the new check ran on every page read and made each walk of the corpus nearly five times slower, so a page that never names the field is passed at once, and a page's title is tried before its status. Every page here gives the same answer as before |
