# BG2020: Tests that read shipped pages are not selected when those pages change

> **Status:** Won't Fix
> **Severity:** Low
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/scripts/tests/test_command_examples.py, .claude/skills/sdlc-studio/scripts/tests/test_cr0787_docs.py, .claude/skills/sdlc-studio/scripts/tests/test_bug_reach.py
> **Origin:** gap (US1444)
> **Evidence:** RV0032 TSD-2, TSD-3, PERSONA-5 (US1444's census-list [gap]); same class as BG1987 (RV0031 TSD-2 to TSD-4), could be folded there
> **Created:** 2026-12-15
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** none open - raised outside a delivery batch, 2026-12-15T11:25:56Z

## Summary

`test_command_examples.py` declares 17 test-census-subject lines, but `gate._CENSUS_SUBJECT` and `tools/test_census.py` read only the first, so a commit to help/bug.md, help/audit.md or help/sprint.md selects only the sweeps and not US1444's AC2 test; the 16 extra headers look like coverage they do not give, and the list names only pages that hold examples today, so a first example on another page or a template is not checked at commit. `test_cr0787_docs.py` reads reference-bug.md, help/bug.md, reference-review.md, reference-doctrine.md and help/sprint.md with no census or reaches header, and `test_census` credits it to sprint.py though it imports only `file_finding`. `test_bug_reach.py` `test_shipped_bug_filing_examples_are_accepted` reads templates/agent-instructions.md, help/bug.md and SKILL.md and is likewise not selected by an edit to them. Only the full suite at push catches a break.

## Reach

- `.claude/skills/sdlc-studio/scripts/tests/test_command_examples.py` header
- `.claude/skills/sdlc-studio/scripts/tests/test_cr0787_docs.py` header
- `.claude/skills/sdlc-studio/scripts/tests/test_bug_reach.py` header
- .claude/skills/sdlc-studio/scripts/gate.py `select_tests`

## Steps to Reproduce

1. In python, gate.select_tests('.', ['.claude/skills/sdlc-studio/help/bug.md']): 8 sweep modules, none of test_command_examples, test_cr0787_docs or test_bug_reach.
2. Repeat for help/audit.md, help/sprint.md and reference-review.md.

## Proposed Fix

Replace the extra census subject lines in `test_command_examples.py` with one test-selection reaches header naming the pages (or SKILL.md, help/ and templates/ as a whole), and add reaches headers to `test_cr0787_docs.py` and `test_bug_reach.py` naming the pages each reads.

## Acceptance Criteria

- [ ] **AC1 (invariant)** Every test module that reads a shipped page is selected by a commit that changes that page
- [ ] **AC2** `gate.select_tests` for help/bug.md, help/audit.md and help/sprint.md includes `test_command_examples`
  - **Verify:** manual run gate.select_tests on each page and read the selected modules
- [ ] **AC3** `gate.select_tests` for reference-review.md, reference-doctrine.md and templates/agent-instructions.md includes `test_cr0787_docs` or `test_bug_reach` as each reads them
  - **Verify:** manual run gate.select_tests on each page and read the selected modules

## Impact

A commit that breaks a shipped example or a CR0787 doc claim passes its commit gate and fails only at push.

## Notes

Closed as a duplicate of BG1987, which is widened to carry these census gaps and stays open (reference-bug.md, Duplicate Handling).

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-15 | sdlc-studio | Filed |
| 2026-12-15 | sdlc-studio | Won't Fix: duplicate of BG1987, which carries it |
