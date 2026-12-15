# BG2018: The TRD has no word on the bug's Reach, invariant and Origin, their validate rules, or the stop rule's report-to-plan handover

> **Status:** Fixed
> **Severity:** Low
> **Points:** 1
> **Affects:** sdlc-studio/trd.md
> **Origin:** gap (CR0787)
> **Evidence:** RV0032 TRD-1, TRD-2 (re-checked at 97b10571f: 67569a9d9 changed only the annex version line)
> **Created:** 2026-12-15
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** none open - raised outside a delivery batch, 2026-12-15T11:25:49Z

## Summary

Since v6.6.2 sdlc-studio/trd.md changed only its annex version. A bug now carries a ## Reach section, a first criterion labelled AC1 (invariant) and an Origin line, written by `file_finding.py`, artifact.py new and batch, triage.py apply and the critic.py record carry; validate.py check reports bug-reach, bug-invariant and bug-origin for an open bug in that shape not exempt by `conformance.adopt_after` (BG2013 replaced the start date with the shape rule). The TRD names none of it. The stop rule is a new data flow between close and the next plan: Known issues rows name where each goes (`handover_split`, `issue_handover`), and sprint plan --worklist RPT plans only the next run's items, refuses an all-Low report and takes Low with --include-low. --worklist itself is absent from the TRD.

## Reach

- sdlc-studio/trd.md section 6 Acceptance criteria and Data Models
- sdlc-studio/trd.md section 6 run lifecycle, plan and close rows

## Steps to Reproduce

1. grep -n -E "Reach|invariant|Origin:|bug-reach|worklist|include-low" sdlc-studio/trd.md: no match.
2. Read trd.md section 6 Acceptance criteria (bug row) and the run lifecycle plan and close rows.

## Proposed Fix

Add a short paragraph under section 6 naming the three bug parts, their writers and the validate rules with the shape rule and `adopt_after` exemption; extend the close row with the handover split and the plan row with --worklist and --include-low, noting the release bar is unchanged; add a revision row.

## Acceptance Criteria

- [ ] **AC1 (invariant)** Every data shape and data flow CR0787 added is described in the TRD as the code implements it
  - **Verify:** shell python3 -c "import re, sys; t=open('sdlc-studio/trd.md').read(); a=t[t.index('**A bug carries its reach'):t.index('#### Two backlogs')]; a=' '.join(a.split()); plan=next(l for l in t.splitlines() if l.startswith('| plan |') and 'sprint.py plan --write' in l); close=next(l for l in t.splitlines() if l.startswith('| close |') and 'sprint.py close' in l and 'file-and-close' not in l); sys.exit(not (all(p in a for p in ['## Reach', 'AC1 (invariant)', 'Origin:', 'bug-reach', 'bug-invariant', 'bug-origin', 'written_under_reach_rule', 'conformance.adopt_after', 'findings_by_origin']) and '--worklist' in plan and '--include-low' in plan and 'handover_split' in close and 'issue_handover' in close))"
  - **Verified:** yes (2026-12-15)
- [ ] **AC2** The TRD names the bug's Reach section, invariant criterion and Origin line, their writers, and the three validate rules with the shape rule and `adopt_after` exemption
  - **Verify:** manual read sdlc-studio/trd.md section 6 for the bug paragraph
- [ ] **AC3** The TRD's close and plan rows describe the handover split, --worklist and --include-low
  - **Verify:** manual read the run lifecycle close and plan rows in sdlc-studio/trd.md

## Impact

Someone rebuilding from the TRD would produce bugs without reach, invariant or origin and a plan that replans every handed-over item. Nothing the TRD states is false.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-15 | sdlc-studio | Filed |
