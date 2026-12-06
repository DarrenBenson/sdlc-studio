# EP0397: The evidence pack carries an AI-use register a change board can read

> **Status:** Draft
> **Derived Point Total:** 13
> **Parent:** CR0764
> **Created:** 2026-12-06
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Size:** L

## Summary

Decomposed from CR0764. Delivers the work CR0764 requested.

## Story Breakdown

- [ ] [US1406: `evidence_pack` writes a per-unit AI-use register naming the builder's and each reviewer's seat, model and verdict and the human decisions, with an unrecorded model listed as unknown, never human](../stories/US1406-evidence-pack-writes-a-per-unit-ai-use.md)
- [ ] [US1407: The register maps each oversight and record-keeping obligation in the EU AI Act, ISO/IEC 42001 and NIST AI RMF to the record that answers it, and lists the ones nothing answers](../stories/US1407-the-register-maps-each-oversight-and-record-keeping.md)
- [ ] [US1408: The register is described in the versioned evidence annex and docs/enterprise.md, so it reads without running the tool](../stories/US1408-the-register-is-described-in-the-versioned-evidence.md)

## Acceptance Criteria (Epic Level)

- [ ] `evidence_pack.py` writes, per release, an AI-use register listing for each unit the model tier and seat that built it, each reviewer's seat, model tier and verdict, and the human decisions on it (rulings, waivers, the run's signature)
- [ ] The register names, for each oversight and record-keeping obligation it maps in the three frameworks, the record that answers it, and lists an obligation no record answers rather than omitting it
- [ ] The register reads without running the tool and through the versioned evidence annex
- [ ] A unit built or reviewed with no recorded model tier is listed as unknown, never as human

> Carried from the request. Author each story's own ACs against its
> slice while grooming - these are the epic's completion bar, not any
> single story's.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-06 | sdlc-studio | Created via `new` (deterministic) |
