# BG2120: The Claude Code plugin installs with no skill from a checkout that does not keep symlinks

> **Status:** Fixed
> **Severity:** Medium
> **Points:** 2
> **Affects:** .claude-plugin/marketplace.json, .claude-plugin/plugin.json, plugin/skills/sdlc-studio, skills/sdlc-studio, docs/INSTALL.md, docs/harnesses.md, tools/plugin_manifest_check.py, tools/tests/test_plugin_manifest_check.py, changelog.d/BG2120.md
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

- [ ] **AC1 (invariant)** The Claude Code plugin installs the skill from a checkout that keeps no symlinks: in a copy of the tree where every symlink is a text file holding its target, the marketplace entry's plugin root and declared skills path resolve to a real directory holding `SKILL.md`, and nothing of the repository outside the skill folder lies under that root. Fails on: a plugin root reached through a symlink, or one that ships `sdlc-studio/` project records
  - **Verify:** pytest tools/tests/test_plugin_manifest_check.py::SymlinkFreeInstallTests::test_the_claude_plugin_root_holds_the_skill_without_symlinks
  - **Verified:** yes (2026-12-22)
- [ ] **AC2** `tools/plugin_manifest_check.py` exits non-zero, naming the path, when a skill entry any manifest route reads is a plain file rather than a directory holding `SKILL.md`, and passes on this repository's tree. Fails on: the broken checkout reading as installable
  - **Verify:** pytest tools/tests/test_plugin_manifest_check.py::SymlinkFreeInstallTests::test_a_skill_entry_that_is_a_file_is_refused
  - **Verified:** yes (2026-12-22)
- [ ] **AC3** docs/INSTALL.md says the Agent Plugins and Gemini routes need a checkout that keeps symlinks, naming `core.symlinks`, and that `install.sh` needs none. Fails on: the requirement unstated for a route that has it
  - **Verify:** pytest tools/tests/test_plugin_manifest_check.py::SymlinkFreeInstallTests::test_install_page_names_the_symlink_requirement
  - **Verified:** yes (2026-12-22)
- [ ] **AC4** A real install through the Claude Code CLI, in a throwaway configuration directory, from a `git -c core.symlinks=false clone`, loads the sdlc-studio skill
  - **Verify:** manual - run the recorded steps with CLAUDE_CONFIG_DIR set to a throwaway directory and read the installed plugin's skills

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-22 | sdlc-studio | Filed |
| 2026-12-22 | Claude (v6.8 run 4) | Groomed for run 4: criteria made executable, the install moved off the symlink |
