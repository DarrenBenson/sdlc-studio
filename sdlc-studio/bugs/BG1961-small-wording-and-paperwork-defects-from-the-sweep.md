# BG1961: Small wording and paperwork defects from the sweep

> **Status:** Fixed
> **Severity:** Low
> **Points:** 2
> **Affects:** .claude/skills/sdlc-studio/scripts/gate.py,.claude/skills/sdlc-studio/scripts/critic.py,.claude/skills/sdlc-studio/scripts/tests/test_gate.py,.claude/skills/sdlc-studio/reference-evidence-schema.md,sdlc-studio/bugs/BG1930-no-production-caller-passes-built-checklist-to-build.md,changelog.d/, .claude/skills/sdlc-studio/scripts/tests/test_critic.py,.claude/skills/sdlc-studio/scripts/tests/test_lean_no_depth_gate.py,.claude/skills/sdlc-studio/help/gate.md,sdlc-studio/tsd.md,.claude/skills/sdlc-studio/scripts/sprint_report.py,sdlc-studio/trd.md,.claude/skills/sdlc-studio/scripts/tests/test_sprint_report.py,sdlc-studio/stories/US1358-a-high-risk-unit-s-second-seat-is.md,tools/check_budgets.py,sdlc-studio/prd.md,.claude/skills/sdlc-studio/scripts/tests/test_sprint_report_review_yield.py
> **Created:** 2026-12-13
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01M9N1TC - raised during the run, 2026-12-13T09:22:12Z

## Summary

Five small items. (1) `gate.py` ~157 says 'over N changed artefact(s)' for a named validate scope on a clean tree (BG1944 build). (2) US1358's title contradicts decision D0711 (BG1753 qa review). (3) BG1930 AC2's Verify runs a test that never reads the BG1887 fragment, so it should be `manual` (BG1930 build). (4) BG1941 added the envelope mark `mixed_harness_dollars` without bumping the evidence annex version, still 1.4 in reference-evidence-schema.md; decide whether a bump is owed, since prd.md ties the version to catalogue marks (BG1941 r2 build). (5) ruff E741 ambiguous variable `l` at critic.py ~1377 (pre-existing, BG1885 r3 review).

## Steps to Reproduce

1. Run validate with a named scope on a clean tree: the detail says 'over 0 changed artefact(s)'.
2. Read US1358's title against D0711.
3. Read BG1930 AC2's Verify.
4. Compare the annex version with the mark catalogue.
5. Run `ruff check` on critic.py.

## Proposed Fix

Reword the validate detail for a named scope, retitle US1358, re-rule BG1930 AC2 as manual, decide and record the annex bump, and rename the ambiguous variable.

## Acceptance Criteria

- [ ] **AC1** Validate over a named scope on a clean tree does not claim changed artefacts.
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_gate.py::ValidateScopeLabelTests::test_named_scope_on_a_clean_tree_does_not_say_changed
  - **Verified:** yes (2026-12-14)
- [ ] **AC2** critic.py passes ruff E741.
  - **Verify:** manual run ruff check --select E741 on critic.py and confirm it is clean
- [ ] **AC3** The evidence annex version is 1.5 for the `mixed_harness_dollars` mark (D0721).
  - **Verify:** grep -q 'Annex version 1.5.' .claude/skills/sdlc-studio/reference-evidence-schema.md
  - **Verified:** yes (2026-12-14)
- [ ] **AC4** BG1930 AC2's Verify runs a test that reads the BG1887 changelog fragment (D0719).
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint_report.py::BuildCallersChecklistTests::test_the_bg1887_fragment_states_what_the_callers_do
  - **Verified:** yes (2026-12-14)
- [ ] **AC5** US1358's title agrees with D0711.
  - **Verify:** manual read US1358's title against D0711 and confirm they agree

- [ ] **AC6** The `reaches` header's stated reason is true: test_lean_no_depth_gate.py, gate.py's `_REACHES` comment, help/gate.md and tsd.md say the module was missed because `_run(` is not a loader pattern the selector reads, not that the script name is held in a variable (BG1955 engineering review).
  - **Verify:** manual read the four passages against gate.py's `_LOADER_NAME` patterns and test_lean_no_depth_gate.py's `_run` call sites

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-13 | sdlc-studio | Filed |
| 2026-12-14 | orchestrator | AC3 and AC4 reworded to D0721 and D0719; US1358 title split out as AC5 |
| 2026-12-14 | orchestrator | AC6 added from BG1955's engineering review; Affects widened to the four passages |
