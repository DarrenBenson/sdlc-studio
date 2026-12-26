# BG2232: Two statements about upgrading to 6.8.0 are broader than what the tools do

> **Status:** Fixed
> **Severity:** Low
> **Points:** 1
> **Affects:** docs/existing-users.md, .claude/skills/sdlc-studio/reference-scripts-upgrade.md, tools/tests/test_lean_upgrade_page_docs.py, changelog.d/BG2232.md, docs/release-notes-v6.8.0.md, CHANGELOG.md
> **Origin:** regression (BG2203)
> **Escaped:** yes
> **Shipped-in:** v6.8.0
> **Evidence:** the second review of the 6.8.0 cut, 2026-12-25, and a reading of migrate.py and the pages after the release
> **Created:** 2026-12-25
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** none open - raised outside a delivery batch, 2026-12-25T22:13:18Z

## Summary

1. `docs/existing-users.md` says `--no-shell` blocks a test line of your own that names a folder, but for `go`. The notes and the changelog say the same of `pytest`, `jest` and `vitest`. A `jest` or `vitest` line with no `-t` is not blocked: the tool passes the whole tail as a test-name pattern. Nobody's passing job goes red because of the sentence.
2. `reference-scripts-upgrade.md` says that `migrate.py` gives "an edited agent card -> a `diff`". It prints that command for the two `.claude/agents` cards alone. For a Codex, Gemini, Copilot or opencode card it says to move the card aside and run it again. `docs/existing-users.md`, `reference-upgrade.md` and the changelog state the exception already. The notes name the two Claude Code cards and do not mention the others.

## Reach

- docs/existing-users.md
- .claude/skills/sdlc-studio/reference-scripts-upgrade.md

## Steps to Reproduce

1. With an unstamped story, run `verify_ac.py run --no-shell` over `vitest tests`, and over `vitest tests -t "name"`: the first is not blocked and the second is.
2. Edit a rendered `.codex/agents/sdlc-builder.toml` in a project that lists `codex` under `agents.harnesses`, and run `migrate.py`: it names the card with no `diff`.

## Proposed Fix

Correct both sentences in the living pages. Correct the 6.8.0 notes and changelog section only where the house rules let a released text be corrected.

## Root Cause

The release pages were brought up to date for BG2203, which changed what `--no-shell` blocks, and for BG2153, which widened the agent card upgrade. Each sentence was read beside its fix and not run against the tool, and the older upgrade reference was not read again. Running each stated form through `verify_ac.py run --no-shell`, and `migrate.py` over an edited card for each harness, would have caught both.

## Acceptance Criteria

- [ ] **AC1 (invariant)** The upgrade page's account of `--no-shell` names every form the tool blocks and none it runs: a `jest` or `vitest` line that names a folder is blocked only when it has `-t`
  - **Verify:** pytest tools/tests/test_lean_upgrade_page_docs.py::UpgradePageTests::test_the_no_shell_rule_matches_what_the_tool_blocks
  - **Verified:** yes (2026-12-26)
- [ ] **AC2** Each page that says `migrate.py` prints a `diff` for an edited agent card says that it does so for the `.claude/agents` cards alone
  - **Verify:** pytest tools/tests/test_lean_upgrade_page_docs.py::UpgradePageTests::test_the_diff_is_promised_for_the_claude_cards_alone
  - **Verified:** yes (2026-12-26)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-25 | sdlc-studio | Filed |
