# US1239: Each recorded verdict states the reviewer's model and harness, or unknown where the store gives neither

> **Status:** Done
> **Risk-class:** high
> **Delivers:** CR0698
> **Supersedes:** US1300
> **Created:** 2026-11-17
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Affects:** .claude/skills/sdlc-studio/scripts/lib/verdict_provenance.py, .claude/skills/sdlc-studio/scripts/lib/model_family.py, .claude/skills/sdlc-studio/scripts/critic.py, .claude/skills/sdlc-studio/scripts/tests/test_verdict_reviewer_model.py, .claude/skills/sdlc-studio/scripts/tests/test_critic_cross_family.py, .claude/skills/sdlc-studio/scripts/tests/test_critic_verdict_provenance.py, tools/test-noise-baseline.json, .claude/skills/sdlc-studio/templates/config-defaults.yaml, .claude/skills/sdlc-studio/reference-config.md, changelog.d/US1239.md
> **Epic:** EP0341
> **Points:** 5
> **Persona:** Abena Osei

## User Story

**As a** Abena Osei
**I want** Each recorded verdict states the reviewer's model and harness, or unknown where the store gives neither
**So that** CR0698 is delivered by work that can be planned and checked

## Acceptance Criteria

### AC1: A bound row names the reviewing agent's model and harness

- **Given** a Claude Code session store in which the briefed reviewer agent wrote the unit's verdict file, its transcript naming the model that answered, and a main thread that ran on a different model
- **When** `critic.py record --from-verdict` binds the row
- **Then** the row's `Source` cell carries, after the writer tokens, the harness and the model id that agent's own transcript names, and `critic.py show` prints both. Fails on: a row naming the main thread's model, or a model from configuration, in place of the reviewing agent's
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_verdict_reviewer_model.py::ReviewerModelTests::test_a_bound_row_names_the_reviewing_agents_model_and_harness
- **Verified:** yes (2026-12-22)

### AC2: A store that gives neither records unknown, and still records

- **Given** a verdict file recorded under a harness whose session store is not read for provenance, and separately a Claude Code transcript whose records name no model
- **When** `critic.py record --from-verdict` binds each row
- **Then** each row is written, exit 0, and states the reviewer's model as `unknown` (and the harness as `unknown` where none was chosen), with the reason on the line `record` prints. Fails on: a guessed model written where none was read, a blank in place of `unknown`, or `record` refusing the verdict
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_verdict_reviewer_model.py::ReviewerModelTests::test_a_store_giving_no_model_records_unknown
- **Verified:** yes (2026-12-22)

### AC3: A row recorded before the tokens existed reads as unknown and keeps its identity

- **Given** a delivery ledger holding rows recorded before this unit, some with a `Source` of `-` and some with writer tokens only, in each earlier row shape (seven, eight and nine cells)
- **When** the reviewer's model is read back from each row through the one reader `critic.py` exposes for it, and the unit's rounds and independence are computed
- **Then** each reads as model `unknown` without error, `row_identity` of every such row is what it was before the change, and the round count and independence verdicts are unchanged. Fails on: an older row raising or being rewritten, a cell shift that reads an old row's issues or Source as a model, or a row identity a signed run record froze moving
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_verdict_reviewer_model.py::ReviewerModelTests::test_an_older_row_reads_unknown_and_its_identity_holds
- **Verified:** yes (2026-12-22)

### AC4: The author's and reviewer's model ids are recorded, each with its family from one table

- **Given** a unit in a throwaway project with an empty verdict ledger
- **When** `critic.py record --unit <id> --verdict APPROVE --author-model claude-opus-5-5 --reviewer-model gpt-5.4` is run, and `claude-opus-5-5`, `claude-sonnet-5.5` (Copilot's dotted form), an OpenAI id, a Google id and `acme-coder-2` are looked up in `lib/model_family.py`
- **Then** the ledger row carries both ids and the reader returns each with its family (anthropic and openai); the four known ids resolve to anthropic, anthropic, openai and google and `acme-coder-2` resolves to `unknown`; a record with neither flag writes `-` in both cells and is not refused. Fails on: either id dropped, an unmatched id guessed into a family, or the dotted Copilot form missing its family
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_critic_cross_family.py::FamilyTableTests::test_ids_are_recorded_and_the_one_table_resolves_families_with_unknown_for_an_unlisted_id
- **Verified:** yes (2026-12-22)

### AC5: Single-model harness (D0694): a model the table does not list reads unknown

- **Given** a harness with one model and no tier map (Copilot on grok-4.7) whose model id `lib/model_family.py` does not list
- **When** `critic.py record --from-verdict` binds a verdict from that harness
- **Then** the row records the model id as given, its family as `unknown`, exit 0, with no refusal and no fallback to a vendor's model, said plainly in the line `record` prints. Fails on: a guessed family, or a refusal because the id is not a vendor model
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_critic_cross_family.py::FamilyTableTests::test_an_unlisted_single_model_id_records_unknown_without_refusal
- **Verified:** yes (2026-12-22)

## Notes

- Merged per D0736: US1300 (CR0732) is superseded by this story; its ACs 1 to 3 are AC4 and AC3 here. The table lives in `lib/model_family.py` so `sprint_report.py` (US1242), US1240 and US1483 read one answer.
- Append the model cells after Source so every earlier row shape stays a prefix; whether that is two cells or one `author/reviewer` cell is the builder's choice.
- Family patterns are prefixes (`claude-` is anthropic).

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-11-17 | sdlc-studio | Created via `new` (deterministic) |
| 2026-12-21 | Claude Opus 5.5 (product seat, v6.8 run 3) | Groomed for run 3 (D0736): folded US1300 (CR0732) in as AC3 to AC4, added D0694 single-model AC5, Affects widened, 3 to 5 points |
