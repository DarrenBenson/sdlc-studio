# CR-0771: `backlog_triage`'s duplicate lens honours a Distinct-from line and a dated audit ruling, so a pair judged distinct stops reporting

> **Status:** In Progress
> **Decomposed-into:** EP0393
> **Priority:** Medium
> **Type:** Improvement
> **Size:** S
> **Affects:** .claude/skills/sdlc-studio/scripts/backlog_triage.py, .claude/skills/sdlc-studio/scripts/tests/test_backlog_triage.py, .claude/skills/sdlc-studio/reference-scripts-domain.md
> **Evidence:** `backlog_triage.py` check on 2026-12-06 after D0693: '[note ] duplicate: US1069 and US1070 share reference-sprint.md and are 50% similar' despite an audit ruling row on both; `file_finding.py`:2089 writes Distinct-from; `backlog_triage.py`:217 never reads it
> **Date:** 2026-12-06
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** none open - raised outside a delivery batch, 2026-12-06T10:51:01Z

## Summary

`file_finding.py` records a filer's ruling that a finding is distinct from an existing artefact as a `> **Distinct-from:**` line (`file_finding.py`:2089), and the unruled lens already stops reporting a request that carries a dated `audit ruling` row (`backlog_triage.py`:264). The duplicate lens reads neither: `_duplicate_findings` (`backlog_triage.py`:217) pairs any two open artefacts whose Affects overlap and whose wording is at least 50% similar, with no way to record that the pair was judged distinct. On 2026-12-06 US1069 (the close runs each traced End goal) and US1070 (the report shows the results) were ruled distinct under D0693 and given an audit ruling row each, and `backlog_triage.py check` still reports them as a duplicate on every run. A lens that keeps reporting a judged item is how a lane becomes noise and gets switched off, which the module's own docstring warns against.

## Impact

Every project that plans from `backlog_triage.py check` (Abena's and Jonah's backlog reviews before a sprint plan): a pair already judged distinct reappears on every check, so the report's duplicate count overstates the backlog's problems and the operator re-judges the same pair each time.

## Acceptance Criteria

- [ ] Given two open artefacts that would pair as duplicate or subsumed, when either carries a `Distinct-from:` line naming the other, then `backlog_triage.py check` does not report the pair
- [ ] Given the same pair, when either carries a dated `audit ruling` revision row naming the other as distinct, then the pair is not reported, and a ruling that names neither artefact leaves the pair reported
- [ ] Given a pair where only one direction names the other and a third artefact pairs with the first, when the check runs, then only the named pair is suppressed and the third pair is still reported

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-06 | sdlc-studio | Raised |
