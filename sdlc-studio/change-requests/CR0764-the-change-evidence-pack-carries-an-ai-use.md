# CR-0764: The change evidence pack carries an AI-use register: the model tier that built and reviewed each unit and every point a human decided, mapped to the EU AI Act, ISO/IEC 42001 and the NIST AI RMF

> **Status:** In Progress
> **Target release:** v6.10 (D0783)
> **Decomposed-into:** EP0397
> **Priority:** Medium
> **Type:** Feature
> **Size:** M
> **Affects:** .claude/skills/sdlc-studio/scripts/evidence_pack.py, .claude/skills/sdlc-studio/reference-evidence-schema.md, .claude/skills/sdlc-studio/reference-deploy-readiness.md, docs/enterprise.md
> **Evidence:** N-iX white paper 'AI in SDLC: A systematic approach to cutting development timelines' (PDF the operator shared 2026-12-03), p.15 (EU AI Act alignment) and p.19 (compliance: EU AI Act, NIST AI RMF, ISO 42001)
> **Date:** 2026-12-03
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01M8SNP2 - raised during the run, 2026-12-03T10:06:31Z

## Summary

The paper lists EU AI Act alignment, documenting how AI is used in development and where human oversight applies, as a decision to make before AI use scales. sdlc-studio already keeps every record that documentation needs: the builder's seat and model tier (routing.roles, lane return), the independent reviewer and verdict (critic-verdicts.md), the operator's rulings (decisions.md) and the run's signature (`sprint sign`). Nothing assembles them for an auditor or names the frameworks: a grep of the shipped pages finds no mention of the EU AI Act, ISO/IEC 42001 or the NIST AI RMF. The change evidence pack (CR0692, CR0704) is where a change board already reads a release.

## Impact

Audited organisations, the head-of-engineering persona, hand-assemble AI-use documentation from records the tool already keeps.

## Acceptance Criteria

- [ ] `evidence_pack.py` writes, per release, an AI-use register listing for each unit the model tier and seat that built it, each reviewer's seat, model tier and verdict, and the human decisions on it (rulings, waivers, the run's signature)
- [ ] The register names, for each oversight and record-keeping obligation it maps in the three frameworks, the record that answers it, and lists an obligation no record answers rather than omitting it
- [ ] The register reads without running the tool and through the versioned evidence annex
- [ ] A unit built or reviewed with no recorded model tier is listed as unknown, never as human

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-03 | sdlc-studio | Raised |
