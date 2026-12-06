# CR-0767: A lane brief carries only the lessons that apply to its unit, a repair that keeps failing review moves up a model tier, and a repair brief carries the reviewer's reproduction

> **Status:** In Progress
> **Decomposed-into:** EP0395
> **Priority:** Medium
> **Type:** Improvement
> **Size:** L
> **Affects:** .claude/skills/sdlc-studio/scripts/lessons.py, .claude/skills/sdlc-studio/scripts/lib/lanes.py, .claude/skills/sdlc-studio/scripts/sprint.py, .claude/skills/sdlc-studio/scripts/critic.py, .claude/skills/sdlc-studio/scripts/route.py, .claude/skills/sdlc-studio/scripts/lib/drive.py, .claude/skills/sdlc-studio/templates/config-defaults.yaml, .claude/skills/sdlc-studio/reference-config.md, .claude/skills/sdlc-studio/reference-sprint.md, .claude/skills/sdlc-studio/scripts/tests/test_lessons.py, .claude/skills/sdlc-studio/scripts/tests/test_sprint.py, .claude/skills/sdlc-studio/scripts/tests/test_critic.py, .claude/skills/sdlc-studio/scripts/tests/test_route.py
> **Evidence:** Glean white paper 'The Token Economy' (PDF the operator shared 2026-12-04): section 3.2 (route by evidence gathered during execution), section 3.3 (keep execution traces so repeated work gets cheaper), section 3.4 (progressive disclosure, scoped context per agent). RUN-01M8XZ1C: BG1808 took four review rounds, every repair on the medium tier, and its qa reviewer rebuilt the S3a, S3b, S7 and S8 fixtures through the CLIs each round. `lessons.py` `phase_digest` caps plan and review lessons, never build. `routing.escalation.max_same_tier` appears in config-defaults.yaml, reference-config.md, reference-sprint.md and a test fixture, and no script reads it.
> **Date:** 2026-12-04
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01M8XZ1C - raised during the run, 2026-12-04T12:17:56Z

## Summary

Three places where a run spends tokens it does not need to, each seen in RUN-01M8XZ1C. First, every builder brief carries every active build lesson (28 in this run) whatever the unit touches: `phase_digest` caps plan and review, never build, so a builder fixing `critic.py` reads lessons about pricing a handed-over run. Second, a repair stays on its role's tier however many times review rejects it: BG1808's three repairs all ran on the medium tier while the Opus reviewer found the defect and confirmed the fix by execution each round, and in round three handed over the exact line. `routing.escalation.max_same_tier` is documented as escalating after failed attempts, but no script reads it, and as documented it counts failed green attempts, not REJECTs. Third, a reviewer's reproduction is thrown away: the verdict carries prose findings, `lane brief --repair` quotes only its ISSUES and BLOCKING, so each repair builder rebuilds the fixture the reviewer already ran before it can write the pin test.

## Impact

Every sprint: builder briefs grow with every lesson lifted, whether or not it applies to the unit; units that do not converge in review spend a full repair and re-review per round at a tier that has already failed; and each repair round pays twice for the same reproduction. Cost per point (D0666's $3 target) carries all three.

## Acceptance Criteria

- [ ] `sprint.py lane brief` prints a build lesson only when its scope (paths or unit kind) matches the unit's Affects or kind, or the lesson carries no scope, and names how many active lessons it held back; a fixture lesson scoped to another path does not reach the brief
- [ ] A repair answering a unit's second or later REJECT is routed one declared tier above its role's tier when `routing.models` maps a higher tier, and the lane brief says why; with no higher tier mapped, the brief says the repair stays on its tier
- [ ] `routing.escalation.max_same_tier` is read by the code that routes a repair or a retry, or is removed from config-defaults.yaml and the reference pages
- [ ] A reviewer can name its reproduction script in the verdict; `critic.py record` keeps it with the review evidence, and `sprint.py lane brief --repair` prints its path and its text, fenced as data, beside the quoted REJECT

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-04 | sdlc-studio | Raised |
| 2026-12-06 | audit ruling | Refined under D0694: AC1 is delivered by US1255 (CR0706), AC2 and AC3 by US1401, AC4 by US1402, with US1400 filling the lesson scopes US1255 reads. |
