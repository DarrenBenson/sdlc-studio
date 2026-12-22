# US1393: refine carries the external provenance stamp from a CR to every story it decomposes into

> **Status:** Done
> **Risk-class:** elevated
> **Delivers:** CR0763
> **Created:** 2026-12-06
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Affects:** .claude/skills/sdlc-studio/scripts/refine.py, .claude/skills/sdlc-studio/reference-cr.md, .claude/skills/sdlc-studio/scripts/tests/test_refine_external_provenance.py, tools/test-noise-baseline.json, changelog.d/US1393.md
> **Epic:** EP0391
> **Points:** 2
> **Persona:** Abena Osei

## User Story

**As a** Abena Osei
**I want** refine carries the external provenance stamp from a CR to every story it decomposes into
**So that** CR0763 is delivered by work that can be planned and checked

## Acceptance Criteria

### AC1: Refine stamps every story of an external request

- **Given** a CR stamped `Provenance: external` and a breakdown of two stories
- **When** `refine.py apply` decomposes it, and `refine.py add` then appends a third
- **Then** all three stories carry `> **Provenance:** external`, written by the tool. Fails on: only the first story stamped, or `add` missing the stamp `apply` writes
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_refine_external_provenance.py::RefineExternalProvenanceTests::test_apply_and_add_stamp_every_story
- **Verified:** yes (2026-12-22)

### AC2: The stamp holds the shell verifiers, and an ordinary request adds none

- **Given** one story from that breakdown given a `shell` Verify line, and a CR with no stamp refined beside it
- **When** `verify_ac.py run` runs on the first, and the second is refined
- **Then** the shell verifier is refused as external, and the second request's stories carry no Provenance line. Fails on: a stamp verify_ac does not read, or a stamp on every story
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_refine_external_provenance.py::RefineExternalProvenanceTests::test_the_stamp_is_the_one_verify_ac_reads_and_an_ordinary_request_adds_none
- **Verified:** yes (2026-12-22)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-06 | sdlc-studio | Created via `new` (deterministic) |
| 2026-12-22 | Claude (product seat, v6.8 run 4) | Groomed for run 4 (D0736): authored criteria with Verify lines, widened Affects |
