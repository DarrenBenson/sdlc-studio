# US1365: A review brief replays the author's recorded mutants only when `review.mutant_replay` is on; by default it carries none, as at v6.4

> **Status:** Done
> **Risk-class:** elevated
> **Delivers:** CR0759
> **Created:** 2026-12-01
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Affects:** .claude/skills/sdlc-studio/scripts/critic.py, .claude/skills/sdlc-studio/templates/config-defaults.yaml, .claude/skills/sdlc-studio/reference-config.md, .claude/skills/sdlc-studio/reference-scripts-review.md, .claude/skills/sdlc-studio/scripts/tests/test_brief_mutant_replay_opt_in.py, .claude/skills/sdlc-studio/scripts/tests/test_critic.py, .claude/skills/sdlc-studio/scripts/tests/test_critic_rejoinder_repair_scope.py, tools/tests/test_lean_docs_v65.py, tools/tests/test_lean_specs_v65.py, .claude/skills/sdlc-studio/help/review.md, .claude/skills/sdlc-studio/reference-review.md, sdlc-studio/tsd.md, .claude/skills/sdlc-studio/scripts/tests/test_critic_self_check_kept_list.py, .claude/skills/sdlc-studio/scripts/tests/test_lane_land_brief_bound_group.py, changelog.d/, changelog.d/US1365.md
> **Epic:** EP0387
> **Points:** 2
> **Persona:** Abena Osei

## User Story

**As** Abena Osei, head of engineering in an audited organisation who reads the committed record and signs the runs
**I want** a review brief to skip replaying the author's recorded mutants unless I turn the replay on
**So that** each brief stops paying for a mutation-runner run (up to 600 s) that v6.4's reviews did without

## Acceptance Criteria

### AC1: by default a brief replays nothing

- **Given** a project whose config sets no `review.mutant_replay`, and a unit whose latest self-check kept a mutant list
- **When** `critic.py brief --unit <id> --seat qa` runs, for a first review and for a re-review
- **Then** neither brief carries the section headed "The author's recorded mutants, replayed now", the mutation runner is not started, and the brief exits 0
- **Fails on:** HEAD, which replays every kept mutant through `mutation.py run` on each brief
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_brief_mutant_replay_opt_in.py::BriefMutantReplayOptInTests::test_by_default_a_brief_replays_nothing
- **Verified:** yes (2026-12-01)
- **Caller:** `critic.py brief`, and `sprint.py lane land` and `sprint.py drive step`, which brief the reviewer through it

### AC2: the replay is an opt-in setting, and a bad value is refused

- **Given** a project whose config sets `review.mutant_replay: on`, and the same unit
- **When** `critic.py brief --unit <id> --seat qa` runs
- **Then** the brief carries the replay section as at HEAD, each kept mutant with its recorded and replayed verdicts; and with `review.mutant_replay: maybe` the brief exits non-zero naming the key and the values it accepts, rather than reading the value as off
- **Fails on:** a change that drops the replay altogether rather than making it a setting, or that reads an unknown value as off
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_brief_mutant_replay_opt_in.py::BriefMutantReplayOptInTests::test_with_mutant_replay_on_the_brief_replays_and_a_bad_value_is_refused
- **Verified:** yes (2026-12-01)
- **Caller:** `critic.py brief`

### AC3: the setting is documented with its default

- **Given** `templates/config-defaults.yaml`, `reference-config.md` and `reference-scripts-review.md`
- **When** a reader looks up what a review brief carries from the author's mutation pass
- **Then** the defaults carry `mutant_replay: off` under `review`, `reference-config.md` names the setting, its default and what `on` does, and `reference-scripts-review.md` says the brief replays the author's mutants only when it is on
- **Fails on:** HEAD's pages, which describe the replay as part of every brief
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_brief_mutant_replay_opt_in.py::BriefMutantReplayOptInTests::test_the_setting_is_documented_with_its_default
- **Verified:** yes (2026-12-01)
- **Caller:** an operator reading the configuration reference before upgrading

## Summary

Every `critic.py brief` replays the author's kept mutant list through the mutation runner, bounded at 600 s, so each review pays for a runner run whatever the unit's risk. Under D0670 the default returns to v6.4's, where a brief carried no mutant work: the replay runs only when `review.mutant_replay: on`. The author's self-check still records its list, so a project can turn the replay on later without re-recording.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-01 | sdlc-studio | Created via `new` (deterministic) |
| 2026-12-01 | orchestrator | Groomed: criteria authored for D0670's v6.4 brief |
