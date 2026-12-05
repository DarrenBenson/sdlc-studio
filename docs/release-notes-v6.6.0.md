# SDLC Studio v6.6.0

**SDLC Studio 6.6.0 is the current release: a sprint costs less per point in any harness, because
a land is refused at most once per cause, the spend is shown by role and model, a lane stops
resuming agents whose cache has gone cold, and the orchestrator hands over to a fresh context
instead of carrying a long one.**

Every entry is in [the CHANGELOG's 6.6.0 section](../CHANGELOG.md#660---2026-12-03). From 6.5.1,
the "Upgrading from 6.5.1" section below is the whole path; from an earlier release, start with
[the existing-users page](existing-users.md).

## Why this release

Run twenty-nine cost $5.70 a point (RPT0048) against the operator's $3 target (D0666). Its report
showed where the money went: builders and repairs were 61.9% of the priced spend, all on the top
model; five-minute cache writes cost $80.82, mostly from agents resumed after their cache had
expired; and the orchestrator took 26.5% of the spend over 923 calls averaging 242k tokens of
context. The operator ruled the cuts (D0676, D0677), and two change requests carry them:
CR0760 answers each refusal a land or brief meets once, and CR0761 cuts the spend itself. Both
work in any harness, including one whose model the skill does not know: they name roles and
tiers, never a vendor's model id, and where one cannot apply it behaves as before and says so.

## What changed for your project's cost per point

- **A land is refused at most once per cause (CR0760).** Run twenty-nine spent builder resumes
  and orchestrator turns on lands refused for a cause the builder could have checked before
  hand-back. `sprint lane brief` now states the self-check's claim-surface rules and prints the
  `gate.py --root . --suite-decision --staged` command the commit hook runs (US1366), and
  `sprint lane land` names the self-check records it wrote for the paperwork commit rather than
  leaving a tracked file deleted at the root (US1367). `file_finding.py` and `artifact.py new`
  refuse a flag-passed `--title`, `--summary`, `--steps`, `--fix`, `--impact` or
  `--recommendation` that shows a completed shell substitution, and point at `--fields-file`;
  list flags such as `--ac` and `--option` are not checked (US1368).
- **A land waits for a push gate holding the gate host (US1369).** Where `sdlc.gateHost` is set
  and the gate host's busy marker names a live push gate, `sprint lane land` says so, waits up to
  1500 s for it to clear and then stops with a message naming the wait, instead of running
  commit hooks the 1800 s commit timeout kills. A marker whose process is gone, or older than six
  hours, is stale and does not hold the land; a project with no gate host makes no check.
- **A light re-review is counted against the REJECT its own commit records (US1370).** `sprint
  drive step` writes the REJECT row and the APPROVE that answers it in one paperwork commit, and
  the conformance lane used to refuse that commit because the REJECT was not yet in the tree.
  Inside a commit hook it now counts the REJECT row the commit records. A light APPROVE that
  answers no recorded REJECT is still refused.
- **The spend is shown by role and model (US1371).** `sprint cost --anatomy` counts an agent as a
  reviewer when its own transcript records a review, and shows each role's tokens and dollars on
  each model. A model the price table does not list is named unpriced with its tokens, and the
  priced total says it excludes them, so a total is never read as complete when it is not. The
  sprint report carries the same in its cost by role and a "Spend by role and model" paragraph.
- **Each role can run on its own tier (US1372).** `routing.roles` maps the `builder`, `repair`
  and `reviewer` roles to a tier, which `routing.models` maps to your own model. A role with no
  tier, or a tier `routing.models` does not map, inherits the session's model, and `sprint lane
  brief` says so without naming a model you did not declare. `sprint plan` refuses an unknown
  role or tier, and a reviewer tier below the builder's unless
  `routing.roles.reviewer_below_builder` names a decision recorded in `decisions.md`.
- **A lane resumes an agent only while its cache is warm (US1373).** The lane logs each agent's
  finish time in `sdlc-studio/.local/agents.jsonl`; `sprint lane brief --repair` and `sprint
  drive step` read it against `routing.cache_minutes` for the role: five minutes by default for
  a builder and a reviewer, an hour for a repair, which resumes the builder; a project whose builder
  card keeps five minutes sets `routing.cache_minutes: {repair: 5}`. Within it they say
  to resume, as before; past it they say to start a fresh agent from the quoted refusal or
  REJECT. `sprint report` counts resumes and fresh starts apart.
- **The orchestrator hands over past its context budget (US1374).** Past
  `sprint.orchestrator_context_budget` (150000 tokens by default), `sprint drive step` at the end
  of a wave that is not the last writes the resume brief and says to continue in a fresh context
  with `sprint.py resume`. A context the meter cannot read, or an orchestrator that cannot
  restart (`--cannot-restart WHY`), skips the handover without stopping the run, and the skip is
  recorded in the run's `handover_skips`.

What this release does not change: the shipped `routing.effort` default for docs units stays
`inherit`. CR0761 sets it only from a measurement of a run that lowered it, which is not in this
release, so a project that wants a lower docs effort sets it in its own configuration.

## What else changed

- **Several tests no longer fail on a loaded machine (BG1801, BG1802, BG1803).** Their time
  limits became marker order, an import-graph build count or generous hang guards, so a loaded
  gate host stops turning a push gate red for a change that did not cause it.
- **Two pages stop claiming more than the release ships (BG1804).** The notes and
  `reference-scripts-create.md` name the fields the completed-substitution refusal checks and say
  list flags are not checked, and `help/gate.md` describes the gate host's busy marker as a
  contract.

## Upgrading from 6.5.1

Reinstall, then carry each project across:

```bash
curl -fsSL https://raw.githubusercontent.com/DarrenBenson/sdlc-studio/main/install.sh | bash
python3 "$CLAUDE_SKILL_DIR/scripts/migrate.py"            # dry run: lists what it would change, writes nothing
python3 "$CLAUDE_SKILL_DIR/scripts/migrate.py" --apply    # restamps sdlc-studio/.version
```

**The refusals answered once need no setting.** The brief's claim-surface rules, the land's
paperwork line, the completed-substitution refusal, the gate-host wait and the light re-review
count all apply on upgrade. The refusal of a flag-passed field is the one that can stop a script:
a caller that passes mangled text to `file_finding.py` or `artifact.py new` now gets a refusal
where it got a warning, and passes the same text through `--fields-file` to file it verbatim.

**Builders on a cheaper tier are yours to take up.** `routing.roles` ships empty, so every role
inherits the session's model until you map a tier to your own model in `sdlc-studio/.config.yaml`:

```yaml
routing:
  models: {medium: <your model id or alias>}
  roles: {builder: medium, repair: medium}
```

The reviewer keeps the session's model unless you give it a tier, and a reviewer tier below the
builder's is refused without a recorded decision. Where `routing.models` maps no tier to a model,
the brief's `Model tier:` line says the builder and reviewer inherit the session's model and
names no model, so a harness that cannot choose a model per agent runs as before.

**Match the builder's cache lifetime to its card's.** `routing.cache_minutes` ships at 5 for the
builder, 60 for the repair and 5 for the reviewer. No lane reads the builder's lifetime today.
The repair, which resumes the builder, ships at an hour to match the builder card 6.5.1 gave
`experimental: {cacheTtl: 1h}` (in `.claude/agents/sdlc-builder.md`), and the reviewer's five
minutes match its shipped cache. A project whose builder card keeps the five-minute cache, one
that did not take 6.5.1's `experimental: {cacheTtl: 1h}`, sets `routing.cache_minutes: {repair: 5}`;
otherwise a repair resumes a builder whose cache is cold.

**The handover is on by default.** An autonomous run now ends a wave past 150000 tokens of
orchestrator context with an order to continue in a fresh context. Raise
`sprint.orchestrator_context_budget` to hand over later. `off`, or a value that is not a positive
whole number, reads as the 150000 default and does not turn the handover off; an orchestrator
that cannot restart passes `--cannot-restart WHY` to `sprint drive step` to skip it and carry on.

**Figures across the upgrade are not like for like.** A cost-by-role reading taken before the
split reads not available for spend by model, and a report filed before 6.6.0 shows no such
paragraph. The agent-start counts come from a log each clone keeps for itself, so they sit
outside the signed digest.

## Known issues

Every open finding this release ships is listed by id on [the disclosure page](known-issues.md),
which `tools/known_issues.py write` generates from the bug corpus at the cut, together with the
count below, so the two cannot disagree.

**v6.6.0 discloses 49 open defects: 0 Medium, 49 Low.**

## For contributors to this repository

The cuts above are run in this repository's own config: builders and repairs run on the `medium`
tier mapped to the `sonnet` alias (D0676), and run thirty's docs units ran at low builder effort
and medium reviewer effort to measure what that saves (D0677). The TRD records both as ADR-018
and ADR-019. The other decisions of the run (D0678 to D0682) are not recorded as ADRs because
none changes the skill's design: D0678 restates D0511, D0679 amends one criterion, D0680 and
D0681 rule one push and one extra review round, and D0682 is run thirty's own handover and brief
rule.

## Sources

Unit ids behind each passage, in this repository.

| Passage | Ids |
| --- | --- |
| Why this release | CR0760, CR0761, D0666, D0676, D0677 (`sdlc-studio/decisions.md`), RPT0048 |
| A land is refused at most once per cause | CR0760, US1366, US1367, US1368 |
| A land waits for a push gate | US1369 |
| A light re-review is counted | US1370 |
| The spend by role and model | CR0761, US1371 |
| Each role on its own tier | D0676, US1372 |
| A lane resumes an agent only while warm | D0677, US1373 |
| The orchestrator hands over | US1374 |
| Loaded-machine tests and pages | BG1801, BG1802, BG1803, BG1804 |
