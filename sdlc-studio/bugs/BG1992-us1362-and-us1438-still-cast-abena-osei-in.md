# BG1992: US1362 and US1438 still cast Abena Osei in roles her card does not give her, and BG1977 item 1 is already met

> **Status:** Fixed
> **Severity:** Low
> **Points:** 1
> **Affects:** sdlc-studio/stories/US1362-*.md, sdlc-studio/stories/US1438-*.md, sdlc-studio/bugs/BG1977-paperwork-left-stale-by-the-sweep-prd-annex.md
> **Evidence:** RV0031 PERSONA-3, PERSONA-4, PERSONA-5
> **Created:** 2026-12-14
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** none open - raised outside a delivery batch, 2026-12-14T22:25:04Z

## Summary

BG1876 fixed the "runs the skill's sprints" As-lines but left US1362's I-want and So-that lines (US1362:19-20), which cast Abena Osei as the operator a running sprint waits on ("wait for me ... while I am away"); her card gives that role to the team's engineer. US1438:14 names Persona Abena Osei but its As-line reads "a maintainer who signs sprint reports"; the maintainer is Rowan, and Abena is a head of engineering who signs. BG1977 item (1) says no PRD Revision History row records annex 1.5, but the row existed when the bug was filed (`git show 5083d3333:sdlc-studio/prd.md`, line 900, added in 0a06f8399); items (2) to (4) are still live.

## Steps to Reproduce

1. Read sdlc-studio/stories/US1362*.md lines 19-20 against Abena Osei's persona card.
2. Read sdlc-studio/stories/US1438*.md line 14.
3. `git show 5083d3333:sdlc-studio/prd.md | grep -n "annex at version 1.5"`.

## Proposed Fix

Reword US1362's I-want and So-that lines so the engineer is the one waited on and Abena reads the record; reword US1438's As-line to Abena's role; strike BG1977 item (1) and its AC1, with a Revision History row on each file.

## Acceptance Criteria

- [ ] **AC1** Given US1362, when its user story is read, then Abena is not the operator a running sprint waits on
  - **Verify:** manual read the user story of US1362: the waiting operator is the team's engineer
- [ ] **AC2** Given US1438, when its As-line is read, then it names Abena's role as head of engineering who signs
  - **Verify:** manual read the As-line of US1438: it names a head of engineering who signs
- [ ] **AC3** Given BG1977, when read, then item (1) and its criterion are struck as already met
  - **Verify:** manual read BG1977: item (1) is struck with a note that the annex 1.5 row predates the bug

## Impact

Persona-driven review reads the wrong user into two stories, and BG1977 asks for work already done.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-14 | sdlc-studio | Filed |
