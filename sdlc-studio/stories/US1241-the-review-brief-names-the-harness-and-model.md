# US1241: The review brief names the harness and model to dispatch the reviewer to when the family setting is on

> **Status:** Done
> **Risk-class:** high
> **Delivers:** CR0698
> **Depends on:** US1240
> **Created:** 2026-11-17
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Affects:** .claude/skills/sdlc-studio/scripts/critic.py, .claude/skills/sdlc-studio/scripts/lib/lanes.py, .claude/skills/sdlc-studio/reference-review.md, .claude/skills/sdlc-studio/scripts/tests/test_reviewer_family_dispatch.py, changelog.d/US1241.md, tools/test-noise-baseline.json
> **Epic:** EP0341
> **Points:** 3
> **Persona:** Abena Osei

## User Story

**As a** Abena Osei
**I want** The review brief names the harness and model to dispatch the reviewer to when the family setting is on
**So that** CR0698 is delivered by work that can be planned and checked

## Acceptance Criteria

### AC1: With the setting on, the brief names where to dispatch the reviewer

- **Given** `review.reviewer_family: different` and a unit whose builder's recorded model is known
- **When** `critic.py brief --unit <id> --seat qa` is printed
- **Then** the brief's dispatch line names one harness `lanes.BINARIES` knows and a model of a family other than the builder's, in the form `sprint lane run --harness` takes, and `reference-review.md` describes that line. Fails on: a line naming the builder's own family, or a harness the headless lane cannot run
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_reviewer_family_dispatch.py::ReviewerFamilyDispatchTests::test_the_brief_names_a_harness_and_model_of_another_family
- **Verified:** yes (2026-12-22)

### AC2: With the setting off, the brief carries no dispatch line

- **Given** the same unit with `review.reviewer_family` unset, and again set to `any`
- **When** `critic.py brief` is printed for each
- **Then** neither brief carries a dispatch line, and both have the text and fingerprint they have with the key absent. Fails on: a dispatch line, or a changed fingerprint, in a project that never opted in
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_reviewer_family_dispatch.py::ReviewerFamilyDispatchTests::test_no_dispatch_line_when_the_setting_is_any
- **Verified:** yes (2026-12-22)

### AC3: Where no other family can be named, the brief says so

- **Given** `review.reviewer_family: different` and a unit whose builder's model is `unknown`
- **When** `critic.py brief` is printed
- **Then** the brief says no reviewer of a different family can be named and why, and names no harness or model. Fails on: a harness and model named on a guess, which `record` would then refuse
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_reviewer_family_dispatch.py::ReviewerFamilyDispatchTests::test_an_unknown_builder_family_names_no_dispatch
- **Verified:** yes (2026-12-22)

### AC4: Single-model harness (D0694): no other model to name

- **Given** a harness with one model and no tier map (Copilot on grok-4.7) and `review.reviewer_family: different`
- **When** `critic.py brief --unit <id> --seat qa` is printed
- **Then** the brief says plainly that the project declares no other model, so no reviewer of a different family can be named, names no model and falls back to no vendor's model, and the brief is not refused. Fails on: a vendor model named as a fallback, or a refused brief
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_reviewer_family_dispatch.py::ReviewerFamilyDispatchTests::test_a_single_model_harness_names_no_dispatch_and_falls_back_to_nothing
- **Verified:** yes (2026-12-22)

> **AC4 wording (2026-12-22):** the criterion first read "the brief says plainly that
> this harness offers one model so no reviewer of a different family can be named". It changed
> because the brief can read only the models the project declares (`routing.models`), not what a
> harness offers, so the first wording asked for a claim the tool cannot check. The project's
> coordinator picked the new wording while Darren Benson was away; he ruled it kept on
> 2026-12-22 (D0744).

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-11-17 | sdlc-studio | Created via `new` (deterministic) |
| 2026-12-21 | Claude Opus 5.5 (product seat, v6.8 run 3) | Groomed for run 3 (D0736): added D0694 single-model AC4, 2 to 3 points |
| 2026-12-22 | Claude (orchestrator, v6.8 run 4) | AC4 reworded from "this harness offers one model" to "the project declares no other model", provisionally, on the project coordinator's pick; not Darren Benson's ruling, reversible before the cut |
| 2026-12-22 | Claude (v6.8 run 5) | AC4's rewording is no longer provisional: Darren Benson ruled it kept (D0744) |
