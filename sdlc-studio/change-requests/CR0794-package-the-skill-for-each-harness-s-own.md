# CR-0794: Package the skill for each harness's own plugin system: a Claude Code plugin marketplace entry, an Agent Plugins 1.0 plugin.json and a Gemini CLI extension

> **Status:** In Progress
> **Decomposed-into:** EP0418
> **Created:** 2026-12-18
> **Created-by:** sdlc-studio new
> **Raised-by:** claude; human; v1
> **Affects:** .claude-plugin/marketplace.json, .claude-plugin/plugin.json, plugin.json, gemini-extension.json, install.sh, docs/INSTALL.md, docs/harnesses.md, tools/plugin_manifest_check.py
> **Priority:** Medium
> **Type:** Feature
> **Size:** M

## Summary

Today every harness installs sdlc-studio through install.sh (or install.ps1), which copies the skill into the harness's skills folder. Each major harness now has its own plugin or extension system, and a user expects to install from it: Claude Code reads a plugin marketplace (.claude-plugin/marketplace.json and plugin.json), harnesses following Agent Plugins 1.0 read a plugin.json, and Gemini CLI installs an extension described by gemini-extension.json. Ship one package for each, generated from or checked against one source so the three manifests and install.sh never disagree on the skill's version, name or contents. install.sh stays as the supported path for every harness. No submission to any public marketplace or registry is made without Darren Benson's go-ahead; this CR ships the manifests and the check only. Every story carries D0694's single-model-harness criterion where it reads models.

## Impact

Users of Claude Code, Gemini CLI and Agent Plugins harnesses gain a native install and update path. A manifest that drifts from the skill's version would install a stale or wrong skill, so a CI check (`tools/plugin_manifest_check.py` or an existing guard) must refuse drift. install.sh users are unaffected.

## Acceptance Criteria

_None yet: add them here, or on the stories `refine` decomposes this into._

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-18 | claude | Created via `new` (deterministic) |
