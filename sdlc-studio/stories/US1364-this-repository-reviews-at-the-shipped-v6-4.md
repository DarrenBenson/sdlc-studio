# US1364: This repository reviews at the shipped v6.4 level: approach panels off, the author self-check reported, and a second seat only for the gate files

> **Status:** Done
> **Risk-class:** elevated
> **Delivers:** CR0759
> **Created:** 2026-11-30
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Affects:** sdlc-studio/.config.yaml, AGENTS.md, CONTRIBUTING.md, tools/tests/test_repo_risk_map.py, tools/tests/test_author_self_check_repo.py, tools/tests/test_repo_review_level.py, tools/tests/test_lean_docs_v65.py, tools/tests/test_lean_specs_v65.py, sdlc-studio/stories/US1089-critic-py-brief-refuses-a-unit-whose-author.md, sdlc-studio/stories/US1313-this-repository-s-config-declares-the-d0520-component.md, docs/existing-users.md, .claude/skills/sdlc-studio/scripts/tests/test_solution_review_panel_relay.py, sdlc-studio/stories/US1352-sprint-lane-brief-relays-each-seat-s-reply.md, changelog.d/, changelog.d/US1364.md
> **Epic:** EP0387
> **Points:** 2
> **Persona:** Abena Osei

## User Story

**As** Abena Osei, head of engineering in an audited organisation who reads the committed record and signs the runs
**I want** this repository to review its own work at the level the skill ships, with a second seat kept only for the gate files
**So that** the skill costs what it did at v6.4 to develop, and its own runs measure the default a user gets

## Acceptance Criteria

### AC1: no unit here takes an approach panel unless asked

- **Given** this repository's `sdlc-studio/.config.yaml`
- **When** a unit of 3 points or more, or of high risk, is briefed with `sprint.py lane brief` and landed with `sprint.py lane land`
- **Then** it takes no solution review: `review.solution_review` holds the shipped off values, the brief asks for no approach note, and the land needs no GO; the comment above the setting says an operator may still ask for one (D0672)
- **Fails on:** HEAD, whose config names `min_points: 3`, `risk_classes: [high]` and a three-seat panel, so the brief asks for an approach note
- **Verify:** pytest tools/tests/test_repo_review_level.py::RepoReviewLevelTests::test_no_unit_here_takes_a_solution_review
- **Verified:** yes (2026-12-01)
- **Caller:** `sprint.py lane brief` and `sprint.py lane land`, which read `review.solution_review`

### AC2: the author self-check is reported, not a refusal

- **Given** the same config
- **When** `critic.py brief` runs for a unit whose author recorded no self-check of its current diff
- **Then** the brief is written with the shipped `report` note rather than refused, and AGENTS.md and CONTRIBUTING.md say this repository reports the self-check instead of saying it sets `block`; AGENTS.md stays within its 7,000-character budget
- **Fails on:** HEAD's `author_self_check: block`, which refuses the brief, and AGENTS.md's "This repo sets `review.author_self_check: block`"
- **Verify:** pytest tools/tests/test_author_self_check_repo.py::AuthorSelfCheckRepoTests::test_this_repository_reports_and_says_so
- **Verified:** yes (2026-12-01)
- **Caller:** `critic.py brief`, which reads `review.author_self_check`

### AC3: only the gate files are high risk

- **Given** the component map under `risk.components`
- **When** a unit's class is read: a bug's from its Affects, a story's as refine stamps it
- **Then** only `scripts/gate.py` and `.githooks` are high; `critic.py`, `transition.py`, `sprint.py` and `verify_ac.py` are elevated with the rest of the skill's scripts, so a unit touching them takes one review seat, and a bug touching `gate.py` still reads high
- **Fails on:** HEAD's map, which classes those four scripts high
- **Verify:** pytest tools/tests/test_repo_risk_map.py::RepoRiskMapTests::test_only_the_gate_files_are_high
- **Verified:** yes (2026-12-01)
- **Caller:** `critic.py`'s `unit_risk_class`, which the second-seat rule reads, and `refine`, which stamps a story's class

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-11-30 | sdlc-studio | Created via `new` (deterministic) |
