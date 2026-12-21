# CR-0795: init writes the sdlc-builder and sdlc-reviewer agents in each harness's native format from one source

> **Status:** In Progress
> **Decomposed-into:** EP0419
> **Created:** 2026-12-18
> **Created-by:** sdlc-studio new
> **Raised-by:** claude; human; v1
> **Affects:** .claude/skills/sdlc-studio/scripts/init.py, .claude/skills/sdlc-studio/templates/agents/sdlc-builder.md, .claude/skills/sdlc-studio/templates/agents/sdlc-reviewer.md, .claude/skills/sdlc-studio/reference-config.md, docs/harnesses.md
> **Priority:** Medium
> **Type:** Feature
> **Size:** M

## Summary

init writes the sdlc-builder and sdlc-reviewer subagent definitions to .claude/agents only (`AGENT_DEFINITIONS` in init.py). Other harnesses read their own formats and folders: Codex reads .codex/agents as TOML (name, description, `developer_instructions`), Gemini CLI reads .gemini/agents, GitHub Copilot CLI reads .github/agents, and opencode reads its agent folder. Grok Build (formerly Cursor) already reads .claude/agents. Render each harness's file from the one markdown source per agent, so the instructions never fork, and write the files for the harnesses a project selects (or detects). The model is never a vendor model id: each rendered agent inherits the session model or takes the project's tier map (D0694's single-model-harness rule). A re-run of init refreshes a rendered file it wrote and leaves a user-edited one alone, as it does for .claude/agents today.

## Impact

Projects on Codex, Gemini CLI, Copilot CLI and opencode get the builder and reviewer seats the sprint lanes and reviews assume, without hand-porting. A rendering that drops or reorders the instructions would weaken review independence in those harnesses, so each format needs a round-trip test against the source.

## Acceptance Criteria

_None yet: add them here, or on the stories `refine` decomposes this into._

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-18 | claude | Created via `new` (deterministic) |
