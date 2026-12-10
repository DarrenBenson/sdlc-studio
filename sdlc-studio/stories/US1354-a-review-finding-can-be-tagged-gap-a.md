# US1354: A review finding can be tagged [gap], a test or wording gap on the unit's own diff, and critic.py record refuses one marked blocking

> **Status:** Done
> **Risk-class:** high
> **Delivers:** RFC0070
> **Created:** 2026-11-29
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Affects:** .claude/skills/sdlc-studio/scripts/critic.py, .claude/skills/sdlc-studio/scripts/reconcile.py, .claude/skills/sdlc-studio/scripts/tests/test_critic_record_shapes.py, .claude/skills/sdlc-studio/scripts/tests/test_critic_review_gap_tag.py, .claude/skills/sdlc-studio/help/sprint.md, .claude/skills/sdlc-studio/reference-sprint.md, changelog.d/, changelog.d/US1354.md
> **Epic:** EP0387
> **Points:** 3
> **Persona:** Abena Osei

## User Story

**As** Abena Osei, head of engineering in an audited organisation who reads the committed record and signs the runs
**I want** a reviewer to tag a test-thoroughness or wording gap on the unit's own diff `[gap]`, which the record never lets block
**So that** a surviving mutant or an imprecise sentence is still fixed in the unit, but no longer buys a whole review round

## Acceptance Criteria

### AC1: a [gap] finding is recorded as the unit's own and never blocks

- **Given** a fixture project holding a story US0101 under review, and a verdict file reading
  `VERDICT: APPROVE`, `ISSUES: [gap] the docstring's second sentence has no test (x.py:12)` and
  `BLOCKING: none`
- **When** `critic.py record --unit US0101 --from-verdict <file> --reviewer r1 --author a1 --brief
  <fingerprint>` runs
- **Then** it exits 0; the ledger row keeps the finding with its `[gap]` tag;
  `critic.parse_findings` reads it as the unit's own finding (origin `new`) of kind gap, so the
  coverage gate still counts it against the unit; and `critic.blocking_findings` returns nothing for
  it
- **Fails on:** HEAD, where `[gap]` is no origin tag, so the finding is unclassified and the record
  refuses it
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_critic_review_gap_tag.py::GapTagTests::test_a_gap_finding_is_recorded_and_never_blocks
- **Verified:** yes (2026-11-30)
- **Caller:** `critic.py record`, which `sprint.py lane accept` calls

### AC2: a [gap] marked blocking is refused, and a [new] one is not

- **Given** the same fixture and a verdict file reading `VERDICT: REJECT`, `ISSUES: [gap] the
  docstring's second sentence has no test (x.py:12)` and a BLOCKING item quoting it
- **When** `critic.py record` runs on it, and then on the same file with the tag `[new]`
- **Then** the first exits non-zero, leaves the ledger byte-equal and names the finding, saying a
  `[gap]` never blocks and only `[regression]` and `[new]` can; the second records the REJECT with
  that item blocking
- **Fails on:** HEAD, which refuses the first for an unclassified finding rather than for a blocking
  gap
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_critic_review_gap_tag.py::GapTagTests::test_a_blocking_gap_is_refused_and_a_blocking_new_is_recorded
- **Verified:** yes (2026-11-30)
- **Caller:** `critic.py record`

### AC3: the brief's verdict contract says what blocks and what is a [gap]

- **Given** any unit with a recorded self-check
- **When** `critic.py brief --unit <id> --seat qa` writes its brief
- **Then** the return contract lists `[gap]` beside the three origin tags, says it covers a
  test-thoroughness gap (a surviving mutant, an unpinned sentence or branch) or a wording point in a
  docstring, help page or changelog fragment, and says it never holds the gate; the `[new]` line
  says a behaviour defect; and `critic.neutrality_violations` of the brief is empty
- **Fails on:** HEAD, whose contract lists three origins and lets any `[new]` finding block
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_critic_review_gap_tag.py::GapTagTests::test_the_brief_contract_names_gap_and_what_blocks
- **Verified:** yes (2026-11-30)
- **Caller:** `critic.py brief`, which `sprint.py lane land` calls

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-11-29 | sdlc-studio | Created via `new` (deterministic) |
| 2026-11-29 | sdlc-studio | Groomed: user story and acceptance criteria authored from RFC0070 |
