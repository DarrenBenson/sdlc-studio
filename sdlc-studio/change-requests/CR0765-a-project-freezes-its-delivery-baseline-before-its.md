# CR-0765: A project freezes its delivery baseline before its first sprint, and the sprint report and the enterprise page show later runs against it

> **Status:** In Progress
> **Target release:** v6.10 (D0783)
> **Decomposed-into:** EP0399
> **Priority:** Medium
> **Type:** Feature
> **Size:** M
> **Affects:** .claude/skills/sdlc-studio/scripts/init.py, .claude/skills/sdlc-studio/scripts/deploy.py, .claude/skills/sdlc-studio/scripts/escape.py, .claude/skills/sdlc-studio/scripts/sprint_report.py, .claude/skills/sdlc-studio/reference-deploy-readiness.md, docs/enterprise.md, .claude/skills/sdlc-studio/scripts/tests/test_init.py, .claude/skills/sdlc-studio/scripts/tests/test_deploy.py, .claude/skills/sdlc-studio/scripts/tests/test_sprint_report.py
> **Evidence:** N-iX white paper 'AI in SDLC: A systematic approach to cutting development timelines' (PDF the operator shared 2026-12-03), p.12 (Step 1: establish a baseline) and p.14 (before-and-after measurement)
> **Date:** 2026-12-03
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01M8SNP2 - raised during the run, 2026-12-03T10:06:32Z

## Summary

The paper's first step is a baseline measured before AI is added (cycle time, change failure rate, throughput, defect escape rate), because without it nobody can tell whether AI changed anything. sdlc-studio ships the measures (`deploy.py metrics` for the DORA four keys, CR0312; `escape.py failure-rate`; escapes per 100 points, RFC0064), but nothing records them as a before figure when a project adopts the skill, so a later run cannot be compared with how the team delivered before. docs/enterprise.md, the page a head of engineering reads, never mentions these metrics (no match for DORA, change failure or lead time on 2026-12-03).

## Impact

An adopting team can show its leadership what the skill changed in cost per point, but not in delivery terms.

## Acceptance Criteria

- [ ] Adopting the skill on a repository with history records a delivery baseline from records already on disk: the DORA four keys where a deploy ledger or CI history exists, and the escape rate, each naming its window
- [ ] A figure no record backs is recorded as not measurable, never estimated
- [ ] `sprint report` shows each baseline figure beside the current window's
- [ ] `docs/enterprise.md` names the DORA four keys, change failure rate and escape rate, the commands that derive them and the baseline

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-03 | sdlc-studio | Raised |
