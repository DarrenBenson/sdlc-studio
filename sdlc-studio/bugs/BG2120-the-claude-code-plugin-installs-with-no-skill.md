# BG2120: The Claude Code plugin installs with no skill from a checkout that does not keep symlinks

> **Status:** Open
> **Severity:** Medium
> **Points:** 2
> **Affects:** .claude-plugin/marketplace.json,plugin/skills/sdlc-studio,docs/INSTALL.md,tools/plugin_manifest_check.py,tools/tests/test_plugin_manifest_check.py
> **Origin:** regression (US1474 (3400202b5))
> **Evidence:** US1474 full-tier review (verdict 8aa1bcdebafa-74fe5345, 22/12): reproduced with core.symlinks=false through the Claude Code CLI.
> **Created:** 2026-12-22
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01MABYM7 - raised during the run, 2026-12-22T02:02:25Z

## Summary

Since 3400202b5 the plugin root reaches the skill through the plugin/skills/sdlc-studio symlink. A clone with core.symlinks=false (the Git for Windows default) holds a text file there, and the Claude Code CLI reports a successful install that loads zero skills. INSTALL.md does not name the symlink requirement. The Agent Plugins and Gemini routes share the dependency through skills/sdlc-studio.

## Reach

- plugin/skills/sdlc-studio
- skills/sdlc-studio
- .claude-plugin/marketplace.json
- docs/INSTALL.md
- `tools/plugin_manifest_check.py`

## Steps to Reproduce

Clone the repo with `git -c core.symlinks=false clone`, add it as a Claude Code marketplace in a throwaway config and install the plugin: the CLI prints Successfully installed, and no sdlc-studio skill loads.

## Proposed Fix

Drop the symlink from the install path (for example a git-subdir source pointing at .claude/skills/sdlc-studio), or as a minimum state the symlink requirement in docs/INSTALL.md and have `plugin_manifest_check` refuse a plugin root whose skill entry is not a directory.

## Acceptance Criteria

- [ ] **AC1 (invariant)** A plugin install from any supported checkout loads the skill, or refuses.
- [ ] **AC2** The behaviour described is corrected: Since 3400202b5 the plugin root reaches the skill through the plugin/skills/sdlc-studio symlink.
- [ ] **AC3** Following the recorded steps no longer reproduces the defect: Clone the repo with `git -c core.symlinks=false clone`, add it as a Claude Code marketplace in a throwaway config and install the plugin: the CLI prints...
- [ ] **AC4** The proposed fix lands, pinned by a test: Drop the symlink from the install path (for example a git-subdir source pointing at .claude/skills/sdlc-studio), or as a minimum state the symlink requirement...

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-22 | sdlc-studio | Filed |
