# BG2016: Twelve of the thirteen changelog.d fragments name no unit id

> **Status:** Won't Fix
> **Severity:** Low
> **Points:** 1
> **Affects:** changelog.d/BG2002.md, changelog.d/BG2003.md, changelog.d/BG2010.md, changelog.d/BG2012.md, changelog.d/BG2013.md, changelog.d/BG2014.md, changelog.d/US1440.md, changelog.d/US1441.md, changelog.d/US1443.md, changelog.d/US1444.md, changelog.d/US1445.md, changelog.d/US1446.md
> **Origin:** gap (CR0787)
> **Evidence:** RV0032 PRD-3 (re-checked at 97b10571f: nine of ten became twelve of thirteen with BG2012 to BG2014); same class as BG1983, could be folded there
> **Created:** 2026-12-15
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** none open - raised outside a delivery batch, 2026-12-15T11:25:42Z

## Summary

Of the thirteen fragments in changelog.d at 97b10571f, only US1442.md ends with its unit id. BG2002, BG2003, BG2010, BG2012, BG2013, BG2014, US1440, US1441, US1443, US1444, US1445 and US1446 name none, and changelog.py compose adds none, so twelve [Unreleased] lines cannot be traced to their unit once composed. This is the same class as BG1983 (RV0031 PRD-2), a new instance in this delta's fragments; the three fragments 67569a9d9 added repeat it.

## Reach

- changelog.d/*.md fragments of the 6.6.3 delta
- .claude/skills/sdlc-studio/scripts/changelog.py compose

## Steps to Reproduce

1. for f in changelog.d/*.md; do tail -1 $f; done: only US1442.md ends with (US1442).
2. Compose a scratch copy with changelog.py compose --apply: no line gains an id.

## Proposed Fix

Append the unit id to each of the twelve fragments before the cut. Optionally stop the class: have changelog.py compose append the fragment's own stem id when its text names none, pinned by a test in `test_changelog.py`.

## Acceptance Criteria

- [ ] **AC1 (invariant)** Every changelog line composed for a release names the unit id that delivered it
- [ ] **AC2** Each fragment in changelog.d names its unit id
  - **Verify:** manual run tail -1 over changelog.d/*.md: every fragment ends with its own unit id in brackets
- [ ] **AC3** A compose of a scratch copy yields [Unreleased] lines that each carry an id
  - **Verify:** manual run changelog.py compose --apply on a scratch copy and read the [Unreleased] section

## Impact

A reader of the 6.6.3 changelog cannot trace twelve shipped changes to the unit that records them.

## Notes

Closed as a duplicate of BG1983, which is widened to carry these twelve fragments and stays open (reference-bug.md, Duplicate Handling).

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-15 | sdlc-studio | Filed |
| 2026-12-15 | sdlc-studio | Won't Fix: duplicate of BG1983, which carries it |
