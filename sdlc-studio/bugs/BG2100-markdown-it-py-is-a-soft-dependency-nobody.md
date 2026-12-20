# BG2100: markdown-it-py is a soft dependency nobody lists, so the commonmark reader never runs in CI or on the gate host

> **Status:** Fixed
> **Severity:** Low
> **Points:** 1
> **Affects:** requirements-dev.txt, CONTRIBUTING.md, AGENTS.md, sdlc-studio/trd.md, sdlc-studio/tsd.md, changelog.d/BG2100.md
> **Origin:** gap (BG2082)
> **Created:** 2026-12-20
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01MA5K5R - raised during the run, 2026-12-20T18:16:05Z

## Summary

gate.py's code-line reader uses markdown-it-py when it is importable and otherwise uses a stdlib reader that fails closed. No requirements file, help page or soft-dependency table names markdown-it-py, and .venv, CI and the gate host lack it, so the commonmark path is never exercised at the boundary.

## Reach

- requirements-dev.txt
- .claude/skills/sdlc-studio/scripts/gate.py

## Steps to Reproduce

1. grep -n markdown requirements-dev.txt prints nothing.
2. The Soft dependencies tables in AGENTS.md and CONTRIBUTING.md do not name markdown-it-py.
3. .venv/bin/python -c 'import markdown_it' fails.

## Proposed Fix

Add markdown-it-py to requirements-dev.txt so CI and the gate host run the commonmark path, and name it in both soft-dependency tables with what happens when it is absent.

## Acceptance Criteria

- [ ] **AC1 (invariant)** Every optional import a gate uses is named in the soft-dependency tables and installed where the boundary suite runs.
  - **Verify:** shell python3 -c 'import markdown_it'
  - **Verified:** yes (2026-12-20)
- [ ] **AC2** The soft-dependency tables name markdown-it-py and the behaviour when it is absent, and requirements-dev.txt lists it.
  - **Verify:** shell grep -q markdown-it-py requirements-dev.txt && grep -q markdown-it-py CONTRIBUTING.md && grep -q markdown-it-py AGENTS.md
  - **Verified:** yes (2026-12-20)
- [ ] **AC3** The TRD's technology stack names markdown_it as a soft dependency of the shipped scripts, so the toolchain-docs guard passes.
  - **Verify:** pytest tools/tests/test_lean_gate_toolchain_docs.py
  - **Verified:** yes (2026-12-20)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-20 | sdlc-studio | Filed |
