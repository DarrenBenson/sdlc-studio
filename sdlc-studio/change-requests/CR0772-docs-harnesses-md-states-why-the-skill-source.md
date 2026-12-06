# CR-0772: docs/harnesses.md states why the skill source lives under .claude/skills/ and how every other harness installs it

> **Status:** In Progress
> **Decomposed-into:** EP0402
> **Parent:** RFC0068
> **Priority:** Low
> **Type:** Improvement
> **Size:** S
> **Affects:** docs/harnesses.md
> **Evidence:** RFC0068 Open Decision D1, resolved 2026-12-06 under D0694
> **Date:** 2026-12-06
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** none open - raised outside a delivery batch, 2026-12-06T11:01:26Z

## Summary

RFC0068 D1 chose option 1 (D0694): the canonical skill source stays under `.claude/skills/sdlc-studio/`. Some reviewers read that path, and CLAUDE.md at the repository root, as a dependency on Claude Code. The harness page lists each harness's install path but never says why the source sits where it does or that the path is only this repository's own dogfooding copy, so a team on another harness, such as Copilot on a non-Claude model, has no answer when its procurement asks.

## Impact

Teams evaluating the skill for a harness other than Claude Code (Abena's procurement and change board): the path reads as a vendor dependency the skill does not have.

## Acceptance Criteria

- [ ] docs/harnesses.md has a section that says the source lives under .claude/skills/sdlc-studio/ because this repository dogfoods it in Claude Code, that the installers copy it to each harness's own folder, and that nothing in the skill requires Claude Code or a Claude model

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-06 | sdlc-studio | Raised |
