# CR-0796: Dated evidence runs in other harnesses: one fixture sprint end to end in Copilot CLI on Grok 4.7 and one in Codex on a GPT model, recorded on docs/harnesses.md

> **Status:** In Progress
> **Decomposed-into:** EP0420
> **Created:** 2026-12-18
> **Created-by:** sdlc-studio new
> **Raised-by:** claude; human; v1
> **Affects:** docs/harnesses.md, docs/evidence.md, evals/
> **Priority:** Medium
> **Type:** Improvement
> **Size:** S

## Summary

docs/harnesses.md marks most cells outside Claude Code as Untested. Run one fixture sprint end to end (plan, lane build, independent review, close and report) in GitHub Copilot CLI on Grok 4.7, and one in Codex on a GPT model, each against the same small fixture project, and record each run on docs/harnesses.md with its date, harness version, model, the commands that worked, what failed and the bugs filed for it. The Cursor row becomes Grok Build, its new name. A cell moves from Untested only on a dated run's evidence, never on reading the harness's documentation.

## Impact

Readers choosing a harness get dated evidence rather than claims. Failures found become bugs against the relevant scripts. No code change is promised by this CR beyond the records; each defect found is filed and sized separately.

## Acceptance Criteria

_None yet: add them here, or on the stories `refine` decomposes this into._

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-18 | claude | Created via `new` (deterministic) |
