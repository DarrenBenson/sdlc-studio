# BG2151: Five shipped pages say gate.py --release runs every story, but it is changed-only by default

> **Status:** Fixed
> **Severity:** Medium
> **Points:** 2
> **Affects:** .claude/skills/sdlc-studio/help/gate.md, .claude/skills/sdlc-studio/help/arguments.md, .claude/skills/sdlc-studio/reference-doctrine.md, .claude/skills/sdlc-studio/reference-scripts-verify.md, .claude/skills/sdlc-studio/reference-config.md, .claude/skills/sdlc-studio/templates/workflows/release-gate.md, sdlc-studio/trd.md, sdlc-studio/tsd.md, .claude/skills/sdlc-studio/SKILL.md, .claude/skills/sdlc-studio/reference-scripts.md, tools/tests/test_lean_docs_v65.py, tools/tests/test_lean_gate_docs.py, .claude/skills/sdlc-studio/scripts/tests/test_gate_changed_only_release.py, changelog.d/BG2151.md
> **Origin:** gap (US1468)
> **Evidence:** five-leg review before v6.8.0, TRD-1 and PRD-2
> **Created:** 2026-12-22
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01MAESWE - raised during the run, 2026-12-22T13:04:30Z

## Summary

`help/gate.md`, the doctrine, the script reference, the arguments page and the release checklist call `gate.py --release` the one command before a tag and say it executes every story's `Verify:` line and writes nothing. Since the changed-only verify shipped it leaves out stories the change does not reach, and it writes its base and flake records under `.local/`. A reader who tags on its exit code, as the help page says, and skips `tag-check` can tag over red criteria.

## Reach

- .claude/skills/sdlc-studio/help/gate.md
- .claude/skills/sdlc-studio/reference-doctrine.md
- .claude/skills/sdlc-studio/reference-scripts-verify.md
- .claude/skills/sdlc-studio/help/arguments.md
- .claude/skills/sdlc-studio/templates/workflows/release-gate.md

## Steps to Reproduce

1. Record a green full release verify, then break two criteria through a shared `conftest.py`.
2. `gate.py --release` passes with 0 criteria run; `gate.py --release --full` fails with 2 red.
3. `help/gate.md` tells the reader to tag on the first.

## Proposed Fix

Name `gate.py --release --full` as the pre-tag form everywhere, say what the default leaves out, what is written, and that `tag-check` refuses a changed-only green. Mention the solo retry and CI reuse where the page lists what the lane does. Correct the same lines in the TRD and TSD.

## Acceptance Criteria

- [ ] **AC1 (invariant)** No shipped page tells a reader to tag on a command that may have left criteria out: each page that names the pre-tag release gate gives `--release --full`
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_gate_changed_only_release.py::PreTagPagesTests::test_every_page_gives_the_full_form_before_a_tag
  - **Verified:** yes (2026-12-22)
- [ ] **AC2** `help/gate.md` says what the default leaves out, what it writes and that `tag-check` refuses a changed-only green
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_gate_changed_only_release.py::PreTagPagesTests::test_the_gate_page_states_the_default
  - **Verified:** yes (2026-12-22)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-22 | sdlc-studio | Filed |
| 2026-12-22 | Claude (v6.8 run 5) | Groomed for run 5: each criterion names its test |
