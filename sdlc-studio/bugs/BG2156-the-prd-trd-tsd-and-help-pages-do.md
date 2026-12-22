# BG2156: The PRD, TRD, TSD and help pages do not describe what 6.8 ships

> **Status:** Fixed
> **Severity:** Low
> **Points:** 3
> **Affects:** sdlc-studio/prd.md, sdlc-studio/trd.md, sdlc-studio/tsd.md, docs/INSTALL.md, .claude/skills/sdlc-studio/help/init.md, .claude/skills/sdlc-studio/help/sprint.md, .claude/skills/sdlc-studio/help/review.md, .claude/skills/sdlc-studio/help/verify.md, .claude/skills/sdlc-studio/reference-sprint-toolchain.md, .claude/skills/sdlc-studio/reference-scripts-verify.md, tools/tests/test_lean_docs_v68.py, tools/test-noise-baseline.json, changelog.d/BG2156.md, .claude/skills/sdlc-studio/scripts/tests/test_small_change_runbook.py
> **Origin:** gap (v6.8 runs 2 to 4)
> **Evidence:** five-leg review before v6.8.0, PRD-1, PRD-3, PRD-4, PRD-5, TRD-3 and TSD-1
> **Created:** 2026-12-22
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01MAESWE - raised during the run, 2026-12-22T13:04:45Z

## Summary

The specifications name none of the small-change path, the outside-text fence and `--confirm-external`, the reviewer model and family records, joint briefs and `lane review`, the plugin packages, `agents.harnesses`, the release verify modes, the lone retry, CI reuse or the new lints. Four help pages leave out their new flags, the small-change runbook lacks the triage row a schema 3 bug needs, and docs/INSTALL.md calls `gemini skills install` a supported path that nobody ran.

## Reach

- sdlc-studio/prd.md
- sdlc-studio/trd.md
- sdlc-studio/tsd.md
- docs/INSTALL.md

## Steps to Reproduce

1. Read changelog.d/ against sdlc-studio/prd.md, trd.md and tsd.md.
2. Follow the small-change runbook on a schema 3 project: `start` refuses a bug at inbox.
3. Read docs/INSTALL.md on Gemini CLI.

## Proposed Fix

One refresh of the three specifications and the help pages against the fragments, the missing runbook row, and the Gemini route marked untested.

## Acceptance Criteria

- [ ] **AC1 (invariant)** Each capability v6.8 ships is named in the specification that owns it: the PRD, TRD and TSD each name every item of a listed set drawn from the fragments
  - **Verify:** pytest tools/tests/test_lean_docs_v68.py::SpecsNameTheReleaseTests::test_each_spec_names_what_it_owns
  - **Verified:** yes (2026-12-22)
- [ ] **AC2** The small-change runbook carries the triage row, the help pages name their new flags, and no page calls the Gemini CLI or Agent Plugins route tested or supported
  - **Verify:** pytest tools/tests/test_lean_docs_v68.py::SpecsNameTheReleaseTests::test_the_runbook_help_and_install_pages
  - **Verified:** yes (2026-12-22)
- [ ] **AC3** The threat row for outside text and the PRD's release-gate rows state the limits the code has
  - **Verify:** pytest tools/tests/test_lean_docs_v68.py::SpecsNameTheReleaseTests::test_the_specs_state_the_limits_as_they_are
  - **Verified:** yes (2026-12-22)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-22 | sdlc-studio | Filed |
| 2026-12-22 | Claude (v6.8 run 5) | Groomed for run 5: each criterion names its test |
| 2026-12-22 | Claude (v6.8 run 5) | AC3 added for the round 1 REJECT |
