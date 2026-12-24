# BG2203: A title holding a Provenance field takes the external stamp off, so the verify runner executes that story's shell line

> **Status:** Open
> **Severity:** High
> **Points:** 3
> **Affects:** .claude/skills/sdlc-studio/scripts/lib/sdlc_md.py, .claude/skills/sdlc-studio/scripts/verify_ac.py, .claude/skills/sdlc-studio/scripts/transition.py, .claude/skills/sdlc-studio/scripts/reconcile.py, .claude/skills/sdlc-studio/scripts/tests/test_sdlc_md.py, .claude/skills/sdlc-studio/scripts/tests/test_verify_ac.py, .claude/skills/sdlc-studio/scripts/tests/test_transition_reopen.py, .claude/skills/sdlc-studio/scripts/tests/test_reconcile_risk_class.py, .claude/skills/sdlc-studio/reference-story.md, .claude/skills/sdlc-studio/scripts/tests/test_transition.py, .claude/skills/sdlc-studio/scripts/tests/test_reconcile.py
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

Read no field from a heading, in the readers and in the writer that replaces a value. Read the stamp fail-closed: any Provenance field that says external counts, whatever another line says.

## Acceptance Criteria

- [ ] **AC1 (invariant)** No text outside the metadata can supply a metadata field, and nothing in a file can take its external stamp off
- [ ] **AC2** The behaviour described is corrected: The reader of a metadata field takes the first match in the file and accepts a middle dot as a field's start on any line, the title included.
- [ ] **AC3** The proposed fix lands, pinned by a test: Read no field from a heading, in the readers and in the writer that replaces a value.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-24 | sdlc-studio | Filed |
