# BG1885: critic's carried-finding filter reads a CRC32, an id named in passing or a Fixed bug as a filing, so an unfiled pre-existing item loses its criterion

> **Status:** Fixed
> **Created:** 2026-12-10
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Affects:** .claude/skills/sdlc-studio/scripts/critic.py, .claude/skills/sdlc-studio/scripts/tests/test_critic_carry.py, changelog.d/
> **Severity:** Low
> **Points:** 2
> **Evidence:** BG1079 review round 2 (RUN-01M9G9F2), new and gap
> **Distinct-from:** BG1079, BG1046

## Summary

`critic.py` `_FILED_ID = re.compile(r"\b(?:BG|CR)-?[0-9A-Z]*\d[0-9A-Z]*\b")` (~2523) decides in `carried_split` (~2546) whether a `[pre-existing]` item is already filed. It matches `CRC32`, any bug or CR id the reviewer mentions in passing (`same class as BG1079`), and a bug that is already Fixed, so such an item is set apart as filed and the carried bug gets no criterion for a defect nothing holds. The comment above it and the changelog wording on `[pre-existing] info:` items claim more than the pattern checks.

## Steps to Reproduce

1. Record a capping REJECT whose Issues carry `[pre-existing] the CRC32 check skips empty files`.
2. `carried_split` returns it in `pre_existing`, so `carried_criteria` writes no criterion for it.

## Proposed Fix

Count an item as filed only when it cites an id that resolves to an open bug or CR on disk (the citing form agreed, for example `filed as BG1234` or `(BG1234)`), and correct the comment; pin a CRC32, an in-passing id and a Fixed bug.

## Acceptance Criteria

- [ ] **AC1** Given a pre-existing item whose text contains CRC32 and no bug id, when `carried_split` runs, then the item is a finding
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_critic_carry.py::FiledIdTests::test_a_crc32_is_not_a_filing
  - **Verified:** yes (2026-12-13)
- [ ] **AC2** Given a pre-existing item that names an id in passing or cites a Fixed bug, then the item is a finding
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_critic_carry.py::FiledIdTests::test_an_in_passing_or_fixed_id_is_not_a_filing
  - **Verified:** yes (2026-12-13)
- [ ] **AC3** Given a pre-existing item citing an open bug, then it is still set apart as filed
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_critic_carry.py::FiledIdTests::test_an_open_bug_citation_is_a_filing
  - **Verified:** yes (2026-12-13)

## Impact

A pre-existing defect the reviewer raised at the cap can vanish from the record: no carried criterion and no bug.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-10 | sdlc-studio | Created via `new` (deterministic) |
