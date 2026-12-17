# BG2066: The committed evidence-pack-6.6.3.md predates the risk-class grouping and the `evidence_schema` stamp (stale since 583f3f92b)

> **Status:** Fixed
> **Severity:** Low
> **Points:** 1
> **Affects:** sdlc-studio/reports/evidence-pack-6.6.3.md, changelog.d/BG2066.md, .claude/skills/sdlc-studio/scripts/tests/test_evidence_annex_pack.py
> **Origin:** pre-existing (583f3f92b (US1251), 2026-12-16)
> **Evidence:** QA findings of sprint run RUN-01M9ZQN0 (non-blocking), each read against the code before filing
> **Created:** 2026-12-16
> **Created-by:** sdlc-studio file
> **Raised-by:** Claude Opus 5.5; agent; run 2 of D0732
> **Raised-in-batch:** RUN-01M9ZQN0 - raised during the run, 2026-12-16T22:06:11Z

## Summary

sdlc-studio/reports/evidence-pack-6.6.3.md was built by `release_cut.py` evidence-pack from records at 7e59dadd5987. Since 583f3f92b (US1251) the pack groups Changes under high/elevated/standard headings with a second-seat verdict line, and US1252 stamps `evidence_schema`; the committed pack has neither (one flat '## Changes', no stamp). It reads as before by design, so this is a documentation-of-record gap, not a failing check.

## Reach

- sdlc-studio/reports/evidence-pack-6.6.3.md
- `release_cut.py` evidence-pack staleness check

## Steps to Reproduce

1. grep -c 'evidence_schema' sdlc-studio/reports/evidence-pack-6.6.3.md prints 0.
2. The Changes section has no risk-class heading.
3. git log 583f3f92b..HEAD -- the file shows no rebuild.

## Proposed Fix

Rebuild with `release_cut.py evidence-pack` for 6.6.3 at the release commit, or record in the release notes that the 6.6.3 pack is the pre-US1251 layout and is kept as signed.

## Acceptance Criteria

- [ ] **AC1 (invariant)** The committed 6.6.3 evidence pack either matches the layout `evidence_pack.py` writes now or states that it is the earlier layout.
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_evidence_annex_pack.py::PackAnnexTests
  - **Verified:** yes (2026-12-17)
- [ ] **AC2** Given the committed 6.6.3 pack, when `release_cut.py evidence-pack` reports on it, then the pack is current or carries a line naming it as the earlier layout
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_evidence_annex_pack.py::PackAnnexTests::test_the_committed_663_pack_is_current_or_marked
  - **Verified:** yes (2026-12-17)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-16 | Claude Opus 5.5 | Filed |
