# Test Strategy Document

> **Project:** SDLC Studio
> **Version:** 6.8.0
> **Last Updated:** 2026-12-17
> **Status:** In Progress
>
> Generated in **Generate mode** by reverse-engineering the skill's own test
> setup (`package.json` scripts, `.claude/skills/sdlc-studio/scripts/tests/`,
> `tools/`, `.markdownlint.json`, `scripts/gate.py`, `scripts/mutation.py`). Per
> `reference-philosophy.md`, generated specs are not Done until their tests pass
> against the implementation; the inferred claims here await that validation.
> Confidence markers and status values are defined at the foot of the document.
> Consistent with PRD section 5 (Non-Functional Requirements) and section 10
> (Quality Assessment), and with the TRD component and script inventory.
>
> **Coverage:** v6.8.0 as cut, plus the 6.9 work on `main` since. The
> document version tracks the product version; it is not itself a release artefact.

---

## Overview

SDLC Studio is a coding-agent skill: a body of markdown instruction files plus a
deterministic Python helper layer. It ships no server, UI, or database, so the test
strategy targets two surfaces only - the Python script tier and the markdown corpus.
The script tier is exercised by an executable `unittest` suite; the markdown corpus
is held to its house style and structural invariants by static checkers run under
`npm run lint`. There is no application runtime to drive, so there are no end-to-end
or browser tests, and none are planned. [HIGH]

The binding quality constraint is not latency or throughput but determinism and
context economy: scripts must behave the same way every run, and the always-loaded
footprint must stay within budget.

A third axis arrived with v4 and it is the one this document most needed to learn:
**a passing test is not evidence that a test can fail.** `verify_ac` proves an
acceptance criterion's tests pass; `mutation.py` proves they would fail if the code
broke. The two are complementary and neither substitutes for the other. Every gate
this project ships is now held to the same rule it applies to a consuming project's
tests - assert on content, degrade honestly, and never let an absent report read as
a pass.

## Test Objectives

- Prove every Python helper behaves deterministically across the artifact forms
  it must tolerate (sequential and ULID ids, dashed and undashed, optional
  blockquote metadata, mixed case, decorated status lines).
- Guarantee the read path stays read-only over the workspace, and that every write
  is bounded, tested and atomic for shared files (TRD section 5, contract rule 5).
- Prove the tests can FAIL: `mutation.py run` applies a bounded fault set to a
  surface on demand and reports killed against survived, so a green suite over dead
  code is visible rather than reassuring.
- Hold the markdown corpus to its house style (British English, no em dashes, no
  banned jargon, no private project names) and structural invariants (resolvable
  links, valid frontmatter, line budgets, version consistency) on every commit.
- Keep the release gate honest: `gate.py --release --full` EXECUTES every story's `Verify:`
  expression (without `--full`, only the stories the changed files reach) rather than reading a report that could carry a stale green, and refuses
  to print a release verdict over an unexamined AC layer.
- Make the markdown-behaviour test gap explicit rather than implicit, so a future
  test backlog can close it.

## Scope

### In Scope

- Unit tests for every script under `scripts/` and every module of its shared `lib/`
  (the script tier). Stated as the SET, never as a count: this line is the only
  inventory bounding the unit-test scope, and a pinned number is true on the day it is
  written and wrong after. The census is `tools/test_census.py`; the TRD restated its
  own component counts as growth-tolerant bands for the same reason.
- Static and lint checks over all markdown (house style, links, frontmatter, line
  budgets, version consistency, neutrality, action pins).
- Integration-style tests that run scripts against fixture workspaces in temporary
  directories, including a create-then-validate round trip across every creator,
  artefact type and schema era.
- Mutation checking of the script tier (assertion integrity).
- The eval scenarios (`tools/eval_run.py`): a fixture project built from a
  machine-readable spec, driven through a flow, with a per-behaviour verdict recorded
  and a gate failure on any blocking behaviour left ungraded.
- The gate (`gate.py`), including the release gate, as the quality gate of record.

### Out of Scope

- Executable behaviour tests for the markdown command flows in `reference-*.md`.
  This is the acknowledged gap (PRD section 10 Untested Areas); it is stated
  honestly below rather than papered over.
- End-to-end, browser, UI, or load tests - there is no running application or
  service to drive.
- The consuming project's own test suite. Each project that installs the skill
  supplies the Verify-line tools (`pytest`, `jest`, `go`, `curl`, and so on) its
  acceptance criteria reference; those run under that project's TSD, not this one.
- GitHub network behaviour. `github_sync.py` is tested with `gh` mocked; live
  GitHub calls are not part of the suite.

---

## Test Strategy and Philosophy

The skill splits into two tiers (TRD section 3), and each tier gets the test
approach that fits it.

**Script tier - test-driven, executable.** The deterministic Python helpers are
the part of the system that can be tested as code, so they are. Nearly every script has a
matching `test_<script>.py` under `scripts/tests/`, and the contract (TRD section 5,
rule 8) mandates this; the named exceptions are exercised indirectly and are listed in the
Unit coverage map. New script behaviour is expected to land with its tests; the release gate
refuses to tag until the suite is green.

**Markdown tier - validated by linters, the script suite, the gates, and the eval
scenarios, not by executable behaviour tests.** The markdown command flows describe
what the agent should do; they have no executable harness that asserts the agent did
it in the general case. This is an honest gap [HIGH]. Four things stand in for
behaviour tests today:

1. Static checkers (`tools/`) enforce house style, link integrity, frontmatter
   validity, line budgets, version consistency, neutrality, and pinned CI actions
   across the corpus.
2. The script suite tests the deterministic helpers the flows invoke, so the
   computational spine of each flow is covered even though the prose is not.
3. `reconcile`, `validate` and the `gate` lanes catch structural, status and
   conformance drift in the artifacts a flow produces, and `validate.py instructions`
   enforces instruction-file hygiene.
4. The **eval scenarios** (`tools/eval_run.py`) drive a synthesised fixture project
   through a flow and record a per-behaviour verdict, failing the gate on any blocking
   behaviour that failed or was left ungraded. This is the closest thing to a
   conformance test the markdown tier has; it covers named surfaces (schema-v3
   identity, the independence gate, team generation on an ambiguous-by-design fixture,
   persona arbitration), not the whole corpus.

That is the current oracle for markdown behaviour. It is weaker than executable
conformance tests over every flow, and PRD section 11 and TRD Open Question 12.1 both
flag closing it as the main outstanding test investment.

**Executable verifiers are a STORY-only surface.** Only a story carries a
`- **Verify:**` line, and only a story's Done is gated on one passing. A CR or bug
acceptance criterion is prose - the creators refuse a command-shaped `Verify:` in one
at creation, because nothing executes it: a wrong one is a permanent false RED that
nobody ever sees fail, and a loose one is a false GREEN. This is why the pipeline
pushes a Large or wide-footprint CR to be decomposed into stories: an un-decomposed CR
reaches Done on prose alone, and prose is not an oracle.

**Generate-mode validation requirement.** Per `reference-philosophy.md`, a spec
extracted in Generate mode (this TSD, the TRD, the PRD) is not Done until its tests
pass against the implementation. For the script tier that bar is met: the script
suite passes (run `python3 -m unittest discover` for the live count; do not pin a
number here - it drifts). For the markdown tier it is not met, because no behaviour
tests exist; the generated claims about markdown flow behaviour remain inferred
until that suite is written. This document records that state rather than
overstating coverage.

> **Run the static-checker gate before every commit, not only before a tag.** Every
> guard except markdownlint is npm-independent Python/bash (AGENTS.md "Testing the
> Skill" lists the direct commands). A 2026-07-04 retrospective found a session break
> the gate four ways by not running it locally - the checks catch style, neutrality,
> line-budget, and version breakage that the unit tests never see. That is now
> un-skippable rather than remembered: `tools/enable-hooks.sh` installs a pre-commit
> hook that runs the whole gate and blocks a breaking commit, printing for each
> failure what the guard enforces, the offending line, and how to fix it. The
> assertion-integrity discipline
> (`reference-test-best-practices.md#assertion-integrity`) asks "would this test fail
> if the feature broke?" - and `mutation.py run` (below) answers it on demand, rather
> than leaving it a rule that holds when the author remembers it. Measured, not
> enforced: no gate lane reads a mutation run.

---

## Test Levels

### Coverage Targets

| Level | Target | Rationale |
| --- | --- | --- |
| Unit (scripts) | 80% statement, the blocking CI floor | Core deterministic logic; the part that can and must be tested as code. The floor is the hard gate, enforced by `coverage report --fail-under=80` in CI; the measured figure is the one that step prints on each CI run, not a number written here. [HIGH] |
| Static / lint (markdown) | Every `*.md` passes every checker | House style and structural invariants are binary - any violation fails the gate. [HIGH] |
| Integration (scripts vs fixtures) | Every script with side effects has at least one fixture-workspace test; write-confinement asserted by a snapshot before/after; a create-then-validate round trip covers every creator, artefact type and schema era | Confirms the write boundary, and that content supplied to a creator actually reaches the artefact. [HIGH] |
| Mutation (assertion integrity) | Survived mutants are findings, triaged; an un-mutatable surface is reported un-checked, never passed | A passing suite over dead code is the failure this level exists to expose. Run on demand; no gate lane reads it. [HIGH] |
| Eval scenarios (flow conformance) | Every blocking behaviour in every scenario graded; an ungraded blocking behaviour fails the gate - `report` enumerates the scenarios on disk, so a scenario nobody touched fails rather than vanishing | The nearest thing the markdown tier has to a behaviour test. Covers named surfaces, not the whole corpus. [HIGH] |
| End-to-end | Not applicable | No running application or service to drive. [HIGH] |

> Coverage IS wired into CI as a **blocking** gate at an **80% floor** (`coverage
> report --omit='*/tests/*' --fail-under=80`). This document states the floor and points at
> the CI step for the measured figure, and per-unit added-line coverage is a separate, opt-in
> measure. See Coverage Measurement below. [HIGH]

### Unit Testing

| Attribute | Value |
| --- | --- |
| Coverage Target | 80% statement, the blocking CI floor (`coverage report --fail-under=80`) [HIGH] |
| Framework | Python `unittest` (stdlib) |
| Execution | Both suites run under pytest through the push's plan, `gate.py --boundary push --run-tests`, in CI as at the push: the shipped scripts' tests (under coverage, as six shards of `--shard K/N`, one combine job judging the coverage floor and the noise budget over all of them) and `tools/tests`; `python3 -m unittest discover -s .claude/skills/sdlc-studio/scripts/tests` (through `tools/skill-tests.sh`) is the commit hook's fallback and the weekly `skill-unittest` job's runner; `npm test` runs both suites |
| Suite size | MINUTES rather than seconds for both suites. Run the discover command for the live count and `tools/gate_timing.py estimate` for the live duration rather than trusting a pinned number: both drift every sprint, and the cost is why the hook skips the suites for a commit that cannot reach them |
| Location | `.claude/skills/sdlc-studio/scripts/tests/` for the shipped scripts and `tools/tests/` for the repo-only checkers, each holding per-script and per-unit lean modules (see Test Organisation) |

The suite operates on small temporary fixture trees, which is what keeps a
full run cheap enough to sit in a pre-commit hook.

**A passing suite is silent.** Tests that feed a validator a deliberately-broken
fixture capture and assert on its diagnostics rather than letting them escape to the
console. This is not cosmetic: a green run that prints `ERROR` lines trains every
reader, human and agent, to skim past `ERROR`, which is the exact reflex that lets a
real one through.

The `test-noise` leg **runs in CI**, held in the one run of the skill suite through the push's own plan,
`gate.py --boundary push --run-tests`, in six `--shard K/N` shards whose records the `skill-combine` job judges once
with `tools/test_noise.py --judge-shards`, in
`.github/workflows/lint.yml` (`npm run test:skill` runs `tools/skill-tests.sh`, whose unittest
path the commit hook's fallback and the weekly `skill-unittest` job keep, which runs it with its noise ratchet). The push gate holds it the same way: the pre-push hook runs the boundary gate inside
`tools/run-suite.sh --noise-gate`, which judges what each test printed while the full-suite
lane's pytest captured it with `tools/test_noise.py`'s own detector. Where pytest is installed,
the commit-msg hook runs the selected modules through `gate.py --run-tests`, and pytest captures
a passing test's output; only on a machine without pytest does it fall back to
`tools/skill-tests.sh`, the ratchet included. It was previously described here as
holding the line while being wired into nothing, and its detector matched a single shape
(`ERROR` or `WARN` followed by an absolute path) that this suite never produces - it
caught almost none of the 233 lines actually leaking. Detection now lives in `tools/test_noise.py`
so it is unit-tested against the shapes the suite really emits: lowercase `error:`,
`warning:`, `usage:`, and tool-prefixed messages, judged after unittest's progress dots
are stripped, since an escaped print usually shares a line with them.

Those lines are a recorded baseline, not a clean bill: the gate fails on an increase
and the numbers are held in `tools/test-noise-baseline.json`, one per test module plus `_total`; the guard in `test_test_noise.py` (BG2033) demands an entry for every collected module, and a module with no file has no entry (BG2092 dropped `test_handoff_line`). Demanding zero before the leg could run
at all is precisely why it ran nowhere. Lower it as leaks are captured; never raise it to
turn a red gate green.

#### Unit coverage map

Most scripts and shared-library modules have a dedicated `test_<name>.py`; the script
contract (TRD section 5, rule 8) mandates one, and review holds a new script to it. A handful
are exercised indirectly under a differently-named module rather than a dedicated one. No
commit lane pins this list to the tree: the one that did caught missing list entries, never a
code defect.

```text
triage
lib/tiers
```

`refine` and `lib/run_state` were on this list and are not any more: both now have dedicated
test modules. `autosprint` and `lib/xrepo` now
each have one: `test_autosprint.py` drives the whole primary path through the alias (plan
opens the run, the worked batch closes it), holds the close chain's stop-on-failure so a
failed step cannot seal a run, and proves itself against a mutant applied to that loop
control; `test_xrepo.py` resolves a referent in each of two trees and holds the resolver's
three distinct states - resolved, unsearchable, genuinely missing - including that manifest
order cannot change a verdict. Rather than pin per-module test counts that are stale within
a sprint, the map below records what each tier is responsible for.

| Tier | Representative modules | What the tests hold |
| --- | --- | --- |
| Parsing core | `lib/sdlc_md.py`, `lib/conventions.py` | Id normalisation across both eras (sequential and ULID, dashed and undashed, mixed case), `extract_field`, `canonical_status` longest-prefix reduction, AC heading and bullet parsing, fenced-block awareness (an example `Verify:` line in a code block is never executed), JSON helpers that never raise, `atomic_write`, `allocation_lock`. |
| Creators | `artifact.py`, `file_finding.py` | Collision-free id + index row + epic wiring by construction; refusal of a line break in any field written into a metadata line or table cell (the class that let a `--title` forge a `Status` line and an `--ac` inject a sibling `Verify:` line); refusal of a command-shaped `Verify:` in a CR or bug AC; a refused create writes nothing and burns no id. |
| Verification | `verify_ac.py`, `mutation.py`, `transition.py` | Per-AC pass/fail/manual/unspecified; in-place `Verified:` rewrite; the Done gate; the Fixed gate, which refuses a bug whose recorded `verify_ac` run is red or that nothing speaks for; killed / survived / error / unviable verdicts and the per-run series row `mutation.py yield` reads. |
| Drift and census | `reconcile.py`, `status.py`, `validate.py`, `conformance.py` | Disk-census drift kinds and their remediation hints (a check must expose the kinds it can emit, pinned to the real emission sites, so a new kind without a hint fails the build); the four-pillar census; structure and status-vocabulary validation; seat validation; the bug-shape rule, under which an open bug carrying a `## Reach` heading or an `(invariant)` criterion and not at or before `conformance.adopt_after` reports a missing or unfilled Reach, invariant first criterion or Origin as a `bug-reach`, `bug-invariant` or `bug-origin` error (`test_validate_bug_reach.py`, `test_bug_reach.py`, `test_finding_origin.py`). |
| Gates | `gate.py`, `engagement_floor.py`, `retro.py`, `lessons.py` | Lane verdicts and the bound-lane refusals; the floor's file-count and declaration recognisers (one recogniser, so they cannot disagree); retro content validation and finding disposition; lessons ranking, staleness by recomputed digest rather than a stamp. |
| Planning | `sprint.py`, `loop_guard.py`, `telemetry.py` | WSJF order, dependency waves, shared-file clusters, the breakdown refusal, appetite resolution at plan time and read-back by the breaker, the forecast band. |
| Integrations | `github_sync.py`, `repo_map.py`, `plan.py` | `pull`/`push`/`cascade`/`state` with `gh` mocked; the AST indexer; plan-file archive without delete or overwrite. |
| Repo CI checkers (`tools/tests/`) | `check_links`, `validate_skill`, `check_versions`, `check_budgets`, `check_neutrality` | The static-analysis layer has executable coverage too - a checker that misses a real violation is a High defect. |

### Static / Lint Testing (markdown)

This level is the primary guard on the markdown corpus. `npm run lint` chains the checks
the table below names; any non-zero exit fails the gate. Every one except markdownlint runs
as a plain Python or bash command, so a machine without Node still runs all the others.

| Check | Command | Enforces | Tooling |
| --- | --- | --- | --- |
| Markdown house style | `lint:md` | markdownlint rules, run by `tools/lint-md.sh` over the tracked markdown: the repository's files under `.markdownlint.json` (MD013 off, MD024 siblings-only, MD033 off, MD041 off, MD036 off, fenced code), and the shipped payload under `.claude/skills/sdlc-studio/.markdownlint.json` | markdownlint-cli |
| Prose style | `lint:style` | No em dash (U+2014); no banned corporate jargon outside `tools/style-allowlist.txt`; no Americanised spelling (a bounded auto-checked list); no internal provenance tags in consuming-facing files | `tools/lint-style.sh` (bash + grep) |
| Link integrity | `lint:links` | Every `path.md#anchor` reference inside the skill subtree resolves to an existing file and anchor; the repo-root docs' markdown links resolve to existing files | `tools/check_links.py` |
| Skill frontmatter | `lint:skill` | `name` 1-64 chars matching the directory and `^[a-z0-9]+(-[a-z0-9]+)*$`; `description` 1-1024 chars; `metadata.version` X.Y.Z semver; no unknown frontmatter fields | `tools/validate_skill.py` |
| Version consistency | `lint:versions` | Version agrees across package.json, `templates/version.yaml`, SKILL.md frontmatter, README.md, and (at release) CHANGELOG.md | `tools/check_versions.py` |
| Line budgets | `lint:budgets` | `SKILL.md` < 500 lines; each `reference-*.md` within its declared ceiling (with a recorded allowlist and a tolerance factor) | `tools/check_budgets.py` |
| Neutrality | `lint:neutrality` | No private consuming-project name in a tracked file | `tools/check_neutrality.py` |
| Action pins | `lint:action-pins` | CI actions pinned, not floating | `tools/check_action_pins.sh` |
| Dead flags | `lint:dead-flags` | No flag whose parsed destination no line acts on | `scripts/command_audit.py --dead-flags` |
| Disclosure | `lint:disclosure` | Reference and help files carry a `Load when:` trigger and an index entry (advisory: exits 0 unless run with `--strict`) | `scripts/disclosure.py` |

`lint:fix` (`markdownlint --fix`) is available for auto-fixable markdown issues but
is not part of the gate.

Two further static checks run outside `npm run lint`. The bug-shape rule in `validate.py check`
reports an open bug in the shape the current bug writers produce (a `## Reach` heading or an
`(invariant)` criterion), not exempt at or before `conformance.adopt_after`, that lacks a filled
Reach, a first criterion labelled `(invariant)` or an Origin of `regression`, `gap` or
`pre-existing`, as a `bug-reach`, `bug-invariant` or `bug-origin` error, which the gate's
validate lane counts. The shipped-examples audit, `command_audit.py examples`, runs every fenced
shell example in `SKILL.md`, `help/` and `templates/` that invokes a skill script, each in a
scratch project made by `init.py`, names each that fails with its file and line, and exits 1 when
one fails or a `<!-- example: no-run (<reason>) -->` mark gives no reason;
`test_command_examples.py` runs it over the shipped pages, so the full suite at push fails on a
broken example.

> **Known gap:** `check_links.py` link-checks the skill subtree (anchored references)
> and the repo-root docs (file existence). The `sdlc-studio/` artifact corpus (this
> document, the PRD, TRD, personas, epics, stories, RFCs, bugs) is not anchor-checked,
> so a broken anchor inside an artefact is not caught by CI. markdownlint still runs
> repo-wide.

### Mutation Testing (assertion integrity)

The level that answers "would this test fail if the feature broke?". `verify_ac`
proves an AC's tests pass; `mutation.py` proves they can fail.

| Attribute | Value |
| --- | --- |
| Scope | A declared, bounded fault set - `invert-guard`, `stub-return-null`, `unset-delivered-field`, `no-op-mapper` - applied to a surface selected by `--files`, `--since <rev>` or `--story` |
| Method | Confirm a green baseline (a red baseline cannot judge - every mutation records `error`, never a fake kill), apply one mutation, re-run the suite, restore the bytes, verdict it |
| Verdicts | **killed** (the test pins the behaviour), **survived** (a finding: the suite stayed green over broken code), **error** (the runner broke; never a kill), **unviable** (a mutant that cannot even parse - evidence of nothing, since any suite fails on it) |
| Output | `.local/mutation-report.json` - the latest run, carrying the git rev and a content hash per target - plus one row per run appended to `.local/mutation-series.jsonl`, the cost and yield series `mutation.py yield --run <id>` reads. No per-target ledger is kept |
| Gate | None. No gate lane reads a mutation run: it is an instrument, run when you want the answer, and its exit is non-zero on survivors |
| Honest degrade | A file or construct the language profiles cannot mutate is listed **un-checked**, never passed |

It runs on demand rather than in the gate because a full mutation run costs one suite
execution per mutant - minutes, not seconds - so it cannot sit on the fast path. That
is a deliberate trade: nothing reads an absent run as a pass, because nothing reads a
run as a gate verdict at all.

**The author's chosen mutants.** `mutation.py run --edits <list.json> --scope <id>` runs the
mutants an author chose rather than enumerating its own. Each entry of the list is one
`{file, old, new, test}` edit, its test a pytest selector: the tree is copied once into a scratch
directory, and each edit is applied, and its test run, in that scratch copy of the tree, never the
working tree. Each edit gets one verdict, killed, survived, not-applied or error; only killed and
survived measured a mutant. An edit outside the unit's Affects, or whose old text is not in the
file exactly once, is reported not-applied and never counted killed. The report goes to
`.local/mutation-edits-<unit>.json` unless `--report` names another path, and
`critic.py self-check record --mutants-from` records it. When `review.mutant_replay` is `on`,
`critic.py brief` then replays the recorded list over the tree as it stands, in a section labelled the author's recorded mutants,
with each recorded and replayed verdict and a disagreement marked; the replay never counts as the
reviewer's own mutation pass.

### Integration Testing (scripts against fixture workspaces)

The script tests are not pure unit tests in isolation; many build a temporary
`sdlc-studio/` workspace on disk, run the script as it would run in production, and
assert on the files and JSON it produces. The verify run printed during a suite
execution (creating `.local/verify-report.json` in a temp dir, reporting per-AC
pass/fail) is an example of this fixture-workspace pattern. [HIGH]

| Attribute | Value |
| --- | --- |
| Scope | Scripts run end-to-end against a synthesised artifact tree in `tempfile` dirs |
| Framework | Python `unittest` with `tempfile`/`shutil` fixtures; a shared `gitutil` helper neutralises the host git config so a developer's `commit.gpgsign` cannot make the suite fail or hang |
| Key assertions | Correct JSON output; writes bounded to the named target; non-zero exit on halting failures; tolerance of both id eras and legacy artefact forms; a created artefact both validates AND carries the content the caller supplied |
| Execution | Same command and gate as the unit level |

**The evidence annex holds every committed report.** `reference-evidence-schema.md` is the
contract a consumer parses a report against, so its tests read the page as a consumer would and
hold to it the reports this repository commits: `test_evidence_annex_fingerprint.py` recomputes
the fingerprint of every schema-2 report under `sdlc-studio/reports/` with the annex's own
reference procedure, run in isolation, and `test_evidence_annex_report.py` holds the four
schema-1 reports to the annex's schema-1 tables, beside a report `sprint close` files in a
fixture.

**Reproduce through the public path.** A hazard proven by calling a private helper
directly is a statement about the helper, not about the pipeline - and the pipeline is
the only thing that ships. A High bug was once filed, and had to be withdrawn, on
exactly that mistake: the hazard was real, the exposure was zero, and the guard was
already there at the only call site that mattered. A confident false finding is not
free, because a process that turns findings into work will faithfully manufacture work
from a wrong one. Tests that assert a guard fires must drive it the way a caller does.

### Eval Scenarios (flow conformance)

| Attribute | Value |
| --- | --- |
| Scope | A fixture project built from a machine-readable spec, driven through a named flow |
| Method | `tools/eval_run.py`: build the fixture, run the flow, record a per-behaviour verdict |
| Gate | Fails on any blocking behaviour that failed **or was left ungraded** - a behaviour nobody graded is not a pass. `report` enumerates `evals/scenarios/*.json`, so a scenario with zero recorded verdicts fails on its blocking behaviours rather than being skipped for its absence from the results file |
| Coverage | Named v3/v4 surfaces: schema-v3 identity (ULID allocation, ULID-epic wiring, reconcile coverage), the independence gate (author != reviewer, a terminal status standing on criteria the verifier recorded green), team generation on an ambiguous-by-design fixture, persona arbitration. Not the whole markdown corpus |

### End-to-End Testing

Not applicable. SDLC Studio has no server, UI, or long-running process to drive,
so there is no E2E layer and none is planned (TRD section 13, Won't Have). The
closest analogue - whether the agent executes a markdown flow correctly - is the
untested area described under Test Strategy and Philosophy.

### Performance Testing

Mostly not gated as a runtime metric. The performance budget is context tokens, addressed
structurally by progressive disclosure (always-loaded `SKILL.md` held under 500
lines by `check_budgets.py`), not by a latency assertion. One read path is bounded:
`test_status.py::GatherPerformanceTests` and `test_status.py::HintPerformanceTests` hold
`status` and `status hint` to a wall-clock bound over a corpus-shaped fixture. Both bounded
tests are marked `boundary_only`, so a commit's pytest selection leaves them out and the push
and CI run them.
Other script runtime is observed but not asserted against a threshold. See the quality-gate
table for the NFR mapping.

The gate's cost has a declared budget of 45 s (`GATE_BUDGET_S` in `gate.py`, overridden per
project by `gate.budget_seconds`). It is not a timeout: every run measures its cost against it
and reports an overrun without refusing, and the CLI keeps an unscoped, non-boundary run's cost
in `.local/gate-cost.json` as the baseline the next is compared with. The budget is derived
from a measured standard-lane run recorded beside it as data (`GATE_BUDGET_MEASURED`, with that
run's seconds, date and commit), and `test_gate_budget.py::GateBudgetTests` holds it not below
that measurement. At a push or release boundary only the standard lanes are judged against it;
the boundary lanes, the full suite among them, are named with their seconds outside the budget
(BG1065). A commit's selected suites are timed against the commit-msg hook's advisory 90-second
budget, and a boundary run's measured cost comes from `python3 tools/gate_timing.py estimate`.

The **token forecast is not a test-strategy instrument and must not be read as one.**
`sprint plan` estimates a batch's token cost, `retro accuracy` compares that against
what telemetry measured, and `retros/VELOCITY.md` records the history. The forecast is
a POINTS model: complexity was falsified out-of-sample (0.55x - the predictor, not
the coefficient, was at fault) and Fibonacci points replaced it, clearing a
pre-registered bar at r = +0.682 pooled. PRD section 10 documents that replacement, and
this section previously still called the shipped instrument known-broken - so the two
specs contradicted each other on whether the cost instrument is falsified or validated.
It warns and never gates, nothing auto-recalibrates from
it, and a unit with no telemetry is reported **UNMEASURED** and excluded from both
sides of the ratio, with every report stating how many of the batch it speaks for.
Silence is not a measurement.

### Security Testing

A static security scanner IS wired as a **blocking** CI step. The CI job runs
`bandit -r .claude/skills/sdlc-studio/scripts -ll -x '*/tests/*' -q`: recursive over
the shipped script tier, reporting medium-and-high severity findings only (`-ll`),
excluding the test modules (`-x '*/tests/*'`), quietly (`-q`). A finding fails the
build. Beyond the scanner, the security posture (TRD section 9) is also enforced
structurally: the script contract forbids network calls except the paths the TRD's
Network paths table lists, among them the Cursor usage GET, the skill stores no secret
and sends one, `CURSOR_API_KEY`, only in that request's header, the suite mocks `gh`, and PyYAML, the one required package, is
the only third-party supply-chain surface (TRD section 9). bandit covers the shipped script tier only; the
`tools/` CI checkers and the markdown corpus are out of its scope. See the
quality-gate tables for the NFR mapping and the remaining gaps.

---

## Quality Gates (PRD section 5 NFR mapping)

Every PRD Non-Functional Requirement is mapped to a concrete gate or an explicit
not-gated rationale. Each row quotes three or more words from each PRD section 5 clause it
maps, as the PRD writes them. `tools/tests/test_lean_tsd_refresh.py` splits that section into
clauses at each `.` or `;` that a space or the end follows, outside a code span or a
parenthesis, with each list item a block of its own. It holds each clause to a row, each quote
to a clause, and each test a row's gate cell names in a code span as
`test_<module>.py[::Class[::test]]` to the test trees. A quote of fewer than three words is
reported and maps nothing, and a quote maps a clause only where no letter, digit or underscore
adjoins either end of it.

| NFR (PRD section 5) | Quality gate | Blocking | Confidence |
| --- | --- | --- | --- |
| **Performance** - "each run in under a minute"; "minutes, not seconds" | Observed on most of the read path, with one part bounded: `test_status.py::GatherPerformanceTests` and `test_status.py::HintPerformanceTests` hold `status` and `status hint` to a wall-clock bound over a corpus-shaped fixture, and `reconcile detect` has no such bound. A slowdown also shows in the gate's own cost, measured on every run against its declared 45 s budget (`GATE_BUDGET_S` in `gate.py`, overridden by `gate.budget_seconds`) and reported, never refused; at a push or release boundary only the standard lanes are judged against it. A mutation run is not a gate lane. | Partial (the `status` bounds run at the push and in CI) | [MEDIUM] |
| **Performance** - "write nothing in the workspace"; "keeps its cache in the skill's own"; "write within a tested, bounded surface" | `test_lean_prd_refresh.py::PrdRulesTests` runs each script the PRD names as writing nothing on a fixture workspace and names any file it creates, changes or removes; it also refuses a write primitive in such a script's source, and a script named as writing whose source has none. Where the release check keeps its cache, and that each writer stays within its surface, is not held by this test. | Partial (the read-only set) | [MEDIUM] |
| **Performance** - "Scripts run on Python 3.10+ with PyYAML, their one required package" | `test_install_requires_pyyaml.py::InstallRequiresPyYamlTests` runs `install.sh` with and without an importable PyYAML and reads `install.ps1` for its check before the first copy; `test_gate.py::RequiredPyYamlTests` and `test_gate.py::GatePyYamlEveryRouteTests` hold the gate and every config-reading route to refusing without it; `test_lean_trd_refresh.py::TrdRequiredPyYamlTests` judges each statement naming PyYAML in the PRD, TRD, TSD and README by what it says. It fails a page where none of them says it is required, or where one calls it optional, soft or recommended, says it is not required or need not be there, says it is used when present, or says the scripts fall back or degrade to their defaults; a term a negation just before denies ("never read as defaults") is not counted, and a statement in the past tense tells the history and is not judged. No other package is checked for: `test_lean_gate_toolchain_docs.py::GateToolchainDocsTests::test_the_shipped_scripts_soft_dependencies_are_named` holds the TRD to naming each module the scripts import in a `try` with an `ImportError` or `ModuleNotFoundError` handler, and reads no import outside such a `try`. | Yes (the suite) | [HIGH] |
| **Security** - "outbound, optional paths only"; "the `gh` CLI, from `github_sync.py`" | `test_lean_prd_refresh.py::PrdRulesTests` scans each shipped script's source for a `gh` argv, a `fetch origin` argument pair and an HTTP client, and refuses a PRD list that names a script with none or omits one with one. Each `gh` caller is tested with no real `gh`: `test_github_sync.py` with it mocked, `test_lean_frozen_report_inputs.py::FrozenCiRunsTests` with a stub on `PATH`, and `test_release_cut.py::ForgeCiTests` against a scripted forge. | Yes (the suite) | [HIGH] |
| **Security** - "a direct HTTPS GET to `api.github.com`" | `test_version_check.py::CheckTests`: a disabled check makes no network call, and an offline or raising fetch reads as offline. | Yes (the suite) | [HIGH] |
| **Security** - "an HTTPS GET to the Cursor cloud usage API" | `test_meter_cursor.py::CursorCloudTests`: no request goes out without both a key and an agent id, the key is never recorded, a redirect is refused, and a timeout or failure reads the run as not measured. | Yes (the suite) | [HIGH] |
| **Security** - "`git fetch origin` from `sprint.py`" | `test_sprint_rolling.py::BoundaryOriginFetchTests`: the boundary fetches each cycle, and `--no-fetch` suppresses the fetch and still compares. `test_sprint_rolling.py::UnreachableOriginIsNotCleanTests`: a failed fetch is reported unverified, which `--strict` turns into a refusal at the plan and a stop at the boundary. | Yes (the suite) | [HIGH] |
| **Security** - "the tools a project's Verify lines invoke" | `test_verify_ac.py::RestrictedHttpTests`: with `SDLC_VERIFY_HTTP_HOSTS` set, the `http` verb refuses a host off the list and allows one on it. The list bounds the `http` verb only; `verify_ac.py run --no-shell` blocks the shell-backed verbs outright. | Partial (the `http` verb) | [MEDIUM] |
| **Security** - "Id allocation reads `origin/main` with `git ls-tree` and never fetches" | `test_lean_prd_refresh.py::PrdRulesTests` refuses this sentence when `next_id.py`'s source makes a network call. | Yes (the suite) | [HIGH] |
| **Security** - "The skill stores no secret"; "sent only in the Cursor usage request's header"; "secret handling is the consuming project's concern" | `test_meter_cursor.py::CursorCloudTests`: the key goes out only in the request's header and no reading carries it. No secret scanner runs; the rest is by design (no GitHub token handling; `gh` owns auth) and by code review. | Partial (the Cursor key) | [MEDIUM] |
| **Scalability** - "Progressive disclosure keeps always-loaded context minimal" | `check_budgets.py`: `SKILL.md` must be under 500 lines, and a long `reference-*.md` within the ceiling `check_budgets.py` records for it. Hard gate via `lint:budgets`; new commands add a `help/` file and a guide row, not router bulk. | Yes | [HIGH] |
| **Scalability** - "Agentic waves bound concurrency" | Not gated. `sprint.py` computes the waves as dependency levels (`_topo_waves`, held by `test_sprint.py::WaveTests`), and `_topo_waves` caps no wave's size: the bound on concurrency is the instruction in `reference-agentic-lessons.md`. | No | [MEDIUM] |
| **Scalability** - "the appetite breaker bounds an unattended run" | `test_loop_guard.py::BudgetVerdictTests` trips the breaker on the minutes and units axes, `test_loop_guard.py::BudgetExitCodeTests` gives it an exit code distinct from quarantine's, and `test_loop_guard.py::BudgetCliTests` drives `loop_guard.py budget` from a recorded run state. `test_loop_guard_spend.py::LoopGuardSpendTests` holds the spend axis: `test_spend_at_the_appetite_stops_the_run_and_marks_nothing` stops the run at the appetite, `test_spend_warns_at_75_and_95_per_cent` warns at each share `loop_guard.SPEND_WARNINGS` names, `test_an_unreadable_meter_is_named_and_minutes_still_stop_the_run` and `test_a_meter_with_no_usage_yet_is_unread_with_its_own_reason` leave an unread meter unjudged, and `test_the_spend_appetite_resolves_flag_then_run_then_config_and_ships_unbounded` holds the resolution order. | Yes (the suite) | [HIGH] |
| **Scalability** - "Schema-v3 ULID identity" | `test_sdlc_md.py::UlidIdentityTests`: a new ULID sorts by time and carries randomness, and the id pattern, the cell search and `norm_id` read both eras; `test_lean_next_id_v3.py::NextIdV3Tests`: a schema-v3 project is allocated no sequential id. No test runs uncoordinated writers on separate machines. | Partial (unit) | [MEDIUM] |
| **Availability** - "the core pipeline needs no network"; "Sync FAILS LOUD rather than degrading"; "Callers must handle that non-zero exit"; "Graceful degradation is deliberately NOT implemented" | `test_lean_prd_refresh.py::PrdRulesTests` holds each shipped script whose source makes a `gh`, `fetch origin` or HTTP call to the PRD's Security list, so a call outside the core pipeline's named paths fails the suite. `github_sync.py` does not degrade gracefully: with `gh` absent it aborts with a clear error (exit 127), asserted by `test_github_sync.py`, so callers must handle the non-zero exit (D0071). | Partial (unit) | [MEDIUM] |

Additional gates that back the NFRs but sit outside the four PRD headings:

| Gate | Criteria | Blocking |
| --- | --- | --- |
| Unit suite | The full unittest suite passes (`npm test` exits 0) | Yes |
| Markdown lint | `npm run lint` exits 0 (every check its chain runs) | Yes |
| Link integrity | `check_links.py`: every anchor resolves | Yes |
| Skill frontmatter | `validate_skill.py`: valid against Agent Skills standard | Yes |
| Version consistency | `check_versions.py`: all homes agree (CHANGELOG advisory between releases, required at release) | Yes, on every commit (the pre-commit `versions` lane), and strictly at release |
| Release tag guard | `release_cut.py tag-check --commit <sha>` refuses unless the release gate was recorded green on that commit and the forge reports CI passed on it. It does not ask whether a close is owed: `sprint sign` seals each run, and an owed close is reported by the `status`/`hint` advisory. | Yes (tag) |
| Release version lane | `gate.py --release` binds a blocking `versions` lane that runs `check_versions --strict`, so the pre-tag obligation is ONE command (`gate.py --release --full`) with ONE exit code rather than a gate plus a separate check whose exit code can be dropped. Invoked as a subprocess: `check_versions.py` is a repo-only development tool, so a consuming project reports the lane N/A rather than failing on a tool it never had. A manual pre-tag step (D0375). | Yes (release) |
| Neutrality | `check_neutrality.py`: no private consuming-project name in a tracked file | Yes |
| Coverage floor | `coverage report --omit='*/tests/*' --fail-under=80`: statement coverage of the script tier at or above the 80% floor | Yes |
| Security scan | `bandit -r .claude/skills/sdlc-studio/scripts -ll -x '*/tests/*' -q`: no medium-or-high severity finding in the shipped script tier | Yes |
| Instruction hygiene | `validate.py instructions` passes | Manual (recommended; not yet CI-wired - no npm script or workflow invokes it) |

### The delivery gates

The commands a unit's delivery runs through refuse on their own conditions, whatever a hook
does:

| Command | Refuses |
| --- | --- |
| `sprint plan` | A batch whose units lack `Affects:` or `Points:`, or exceed the split threshold |
| `transition -> Done` | A story whose executable acceptance criteria have not passed |
| `transition -> Fixed` | A bug nothing speaks for (no ticked criterion, no `Verify:` line), or whose recorded `verify_ac` run is red |
| `sprint close` | An uncommitted change to a file a batch unit declares (uncovered units, unanswered items and failing lanes are recorded as known issues on the report, not refused) |
| `sprint sign` | A report that is not the run's, a page that no longer re-derives to what was filed, a tree changed since the close, a principal who is a unit's author or a reviewer recorded on it, or a run the close recorded not ready to sign |

### The artefact gate (`gate.py`)

Distinct from the lint chain: the lint chain guards the *corpus*, `gate.py` guards the
*workspace and the delivery*. One portable, ecosystem-neutral exit code over the
deterministic checks. It writes only untracked state under `sdlc-studio/.local/` (the TRD's
gate tier names each file), so it is hook-safe.

| Lane | Fails on | Blocking |
| --- | --- | --- |
| `conformance` | A unit that has not reached its declared stage | Yes |
| `reconcile` | Any drift item in the census | Yes |
| `index-derived` | An index edited as though it were authoritative | Yes |
| `validate` | A structural or status-vocabulary error | Yes |
| `integrity`, `duplicate-id` | A corrupt or duplicated id | Yes |
| `doc-coverage` | A shipped command with no help or reference file | Yes |
| `engagement-floor` | A shipped multi-file unit with no planning pass (see PRD section 3) | Yes |
| `window` | A process has declared it is rewriting source files in place (`mutation.py window`) | Yes |
| `changelog-fragments` | A malformed CHANGELOG heading, or a hand edit of `[Unreleased]` while `changelog.d/` is live; at the release cut, also a stray fragment | Yes |
| `constitution`, `provenance` | Project-rule and stamping findings | On demand and advisory, unless the project sets them to enforce |
| `doc-surface`, `disclosure`, `doc-freshness`, `hook-enabled`, `batch-size` | A documented verb with no invocable form, progressive-disclosure hygiene, stale facts in `LATEST.md`, the tracked hook not installed, a delivered unit whose diff is an outlier for its size | No (on demand; `doc-freshness` also reports at the sprint close) |
| `full-suite` | Any red test module of either suite, run once at a push or a tag; and the count floor: a run in which no test executed across every phase, because nothing was collected or every test was skipped, is red, and `gate.py --run-tests` holds the same floor on a commit's selection | Yes (push and release boundaries) |
| `release-rehearsal`, `module-alone` | A greenfield init or a v4 upgrade that fails end to end; a skill test module red when run alone | Yes (release boundary) |
| `versions` | Version strings that disagree across their homes, CHANGELOG included | Yes (`--release`) |

Bound lanes attach to a specific obligation and **cannot be skipped or excluded
away** - a deselected bound lane is refused rather than honoured, which closes the
route by which `--skip retro` once silently voided the retro gate:

| Bound lane | Attached to | What it asserts |
| --- | --- | --- |
| `--require-retro RETROxxxx` | Sprint close | The retro's **content** (required sections, at least one real lesson, every finding dispositioned) - not its existence, because a gate that tests for a file is satisfied by `touch`, and this one once was. Implies the lessons half |
| `--require-lessons` | Sprint close | `LESSONS-SUMMARY.md` is the **recomputed** digest of the current lessons log (not a stamp, a count or an mtime - there is nothing to forge), and no open lesson is past its validity horizon |
| `--require-review` | Sprint close | `reviews/LATEST.md` is at least as new as every artefact. Currency, not presence |
| `--release` | The pre-tag gate | Binds the `versions` lane, the release form of `changelog-fragments` (which also refuses a stray fragment, unless the release Definition of Done drops `release.changelog`), and two more. **verify**: with `--release --full`, the pre-tag form, EXECUTES every story's `Verify:` expression for real, rather than reading a report that could carry a stale green; without `--full` it runs only the stories the files changed since the last green full verify reach, and `tag-check` refuses that green. Deselecting the verify lane under `--release` is **refused** - no release verdict is printed over an unexamined AC layer. A story with an *unspecified* AC (no `Verify:` line) fails and is named; a story whose ACs are all declared `manual` passes. A story set with no executable verifier at all fails, because a lane with nothing to prove must not read as proof. A verifier blocked by the external-provenance trust boundary reports as **unproven**, never as a red AC. **review-legs** (the BG0110 fix): every required DOCUMENT leg (PRD/TRD/TSD/Persona) must be present or explicitly waived against a recorded decision id, so a tag over a silently-missing required artefact is refused; the CODE leg is out of scope (D0022) and every verdict states that exclusion |

---

## Coverage Measurement

Statement coverage for the script tier IS collected in CI and gated. In the `skill-suite` job of
`.github/workflows/lint.yml`, each of six shards runs its share of the skill suite once under `coverage run`,
through the push's own pytest plan (`.coveragerc` carries the measurement into its worker
processes), and uploads its data files; the `skill-combine` job combines every shard's files and its
`Coverage gate (runtime scripts, >= 80%)` step reads the combined data once and fails the build
below an **80% floor**:

```bash
coverage report --omit='*/tests/*' --fail-under=80
```

The floor is the **hard gate**. This document does not pin the measured figure, which moves
with every change: it is the `TOTAL` line that step prints, and the latest CI run's is the
current one. [HIGH] To reproduce the report locally with per-line detail:

```bash
skill=.claude/skills/sdlc-studio/scripts
python3 -m coverage run --source="$skill" "$skill/gate.py" --boundary push --run-tests "$skill"/tests/test_*.py
python3 -m coverage combine
python3 -m coverage report -m --omit='*/tests/*'
```

**Per-unit added-line coverage** is a second measure, opt-in per project.
`verify_ac.py run --coverage` measures which of each unit's own added lines its own verifiers
executed, following child interpreters, against the base ref of the run whose approved batch
names the unit (or `--base`), and exits 1 on any uncovered line. `review.line_coverage` decides
what a terminal transition does with that measure: `off` collects nothing, `report` prints each
uncovered added line and proceeds, and `block` refuses, naming each one by file and line.
In this repository `review.line_coverage` is `off`, the shipped default, which
`sdlc-studio/.config.yaml` leaves unset.

Statement coverage is the weaker of the two questions, and it is worth saying which is
which. Coverage asks *was this line executed*; a mutation run asks *would a test
have noticed if the line were wrong*. A tier can sit at high coverage with surviving
mutants, and that combination is the one worth hunting.

Markdown "coverage" is binary rather than percentage-based: the corpus either
passes every check the lint chain runs or it does not. There is no partial-pass state.

> If async or subprocess code ever shows artificially low coverage, see the
> Coverage Troubleshooting notes in `help/tsd.md` (greenlet/thread concurrency and
> hidden conditional assertions).

---

## Test Data Strategy

### Approach

Tests synthesise their own fixtures: a temporary `sdlc-studio/` workspace built in
a `tempfile` directory, populated with the minimal artifacts a given assertion
needs (a story with ACs, an index table, a malformed file for negative tests).
Fixtures are torn down per test, so the suite leaves no state and can run in any
order. No shared mutable fixture database exists.

### Sensitive Data

The skill stores no secret, and the tests touch no real credentials: the Cursor tests send a
fake `CURSOR_API_KEY` to a loopback stub.
`github_sync.py` tests mock the `gh` subprocess, so no live GitHub token is needed
and none is present in the suite.

---

## Automation Strategy

### Automation Candidates

- The entire script tier (already automated as the unittest suite).
- All markdown structural and style invariants (already automated by the lint
  chain).
- The artefact and delivery invariants (already automated as the `gate.py` lanes).
- The release gate composition (suite, full lint, `gate.py --release --full`).

### Manual Testing

- The markdown command flows not covered by an eval scenario. Flow correctness is
  judged by use and by the manual verification steps in `CLAUDE.md` (install the
  skill, run `help`, `status`, `repo map build`, and `reconcile --verify --dry-run`
  against a fixture story).
- Cross-harness install behaviour (`install.sh` / `install.ps1`) beyond the
  Windows pwsh smoke test already in CI.
- Triage of surviving mutants: the tool reports them, a human decides which are real.

### Automation Framework Stack

| Layer | Tool | Language |
| --- | --- | --- |
| Script unit / integration | `unittest` tests: the hooks, the push gate and CI run them under `pytest`, in parallel with `pytest-xdist`; CI splits the skill suite into six CI shards; `python3 -m unittest` still runs it through `tools/skill-tests.sh` in `npm run test:skill` and `npm test`, in the weekly `skill-unittest` job, and in the commit hook when `pytest` is absent or no test selection was handed over | Python 3.10+ |
| Coverage | `coverage` (7.10 or later), measuring each CI shard's run, combined once for the floor | Python 3.10+ |
| Config and workflow parsing | `PyYAML` | Python 3.10+ |
| Markdown code-line reader (soft) | `markdown-it-py` (import `markdown_it`), read by `gate.py`; absent, a fail-closed stdlib reader runs | Python 3.10+ |
| Mutation / assertion integrity | `scripts/mutation.py` | Python 3.10+ |
| Flow conformance | `tools/eval_run.py` | Python 3.10+ |
| Artefact and delivery gate | `scripts/gate.py` | Python 3.10+ |
| Markdown lint | `markdownlint-cli`, the one Node devDependency (`npm ci`) | Node |
| Prose style | `lint-style.sh` (grep) | Bash |
| Structural checkers | `check_links`, `validate_skill`, `check_versions`, `check_budgets`, `check_neutrality` | Python 3.10+ |

Every Python package above comes from `requirements-dev.txt`, the one Python dependency list, and
the Node one from `package.json`.

---

## CI/CD Integration

### Pipeline Stages

1. **Pre-commit (local, enforced):** `tools/enable-hooks.sh` installs the three hooks.
   `.githooks/pre-commit` runs the cheap guards over the staged change and decides whether the
   unit suites are needed, printing for each failure what the guard enforces, the offending
   line, and how to fix it. `.githooks/pre-commit --list` prints its lanes. Emergency bypass:
   `git commit --no-verify`. If Node is absent the hook prints a visible SKIP for markdownlint
   and CI still enforces it - so a markdown-mechanics error can pass a Node-less machine and
   fail on push. `npm install` closes that gap.
2. **Commit message (local, enforced):** `.githooks/commit-msg` checks the message rules first,
   so a message defect is refused in seconds, then runs only the test modules the staged change
   selects (`gate.py --suite-decision --help` names the routes), in parallel, on the gate host
   when one is set (`tools/remote-gate.sh staged`), and on this machine when none is set,
   `SDLC_GATE_LOCAL=1` is set, or the host gives no verdict. The commit's time is
   reported against an advisory 90-second budget, not refused, and a docs or artefact commit runs
   only the modules whose `test-census-subject`, or `test-selection: reaches` header in their
   first 40 lines, names a file it stages, beside the sweeps. The `reaches` header names, one
   path or more per marker and every marker counted, a script a module drives only through
   another script or a helper of its own (a `_run("x.py", ...)`) that is not a loader pattern the
   selector reads, which no import, load or name ties it to. A
   module, or a class of one, marked `# test-selection: sweep` in its first 40 lines joins every
   commit's selection, a docs-only one included, because a sweep reads the whole repository
   rather than one script, and a test holds the marked set to a 30-second budget in the seconds
   each marker records.
   `.githooks/commit-msg --list` prints its lanes.
3. **Push (local, enforced):** `.githooks/pre-push` runs its steps in this order. It checks the
   gate's prerequisites (`tools/gate_prereqs.py check --refusing`). For a tag, it checks that
   `docs/known-issues.md` agrees with the bug corpus at the tagged commit (`tools/known_issues.py
   check --at <sha>`). It reads the latest push-triggered Lint run on main and refuses while it
   is red until that run's id is acknowledged once with `SDLC_PUSH_ACK_RED=<run id>` (D0181).
   It then reads the latest scheduled Lint run on main the same way, each acknowledgement kept
   apart in `sdlc-studio/.local/push-ack.json`; an unreadable answer is named, never refused.
   Then the full suite runs once, at the push boundary, with the core gate lanes, inside the
   green-run noise gate CI's Lint run applies: here and on the gate host alike,
   `tools/run-suite.sh --noise-gate` holds what each passing test printed under pytest's capture
   to `tools/test-noise-baseline.json`: a full run to `_total` only, as CI's full run is, and a
   selected run each module to its entry and the run to the sum over the selection, so a passing
   test that prints refuses the push rather than turning Lint red after it. A branch push
   runs `gate.py --boundary push`. A tag push runs `gate.py --boundary release`, which adds the
   slow release lanes (release rehearsal and module-alone). `python3 tools/gate_timing.py
   estimate --suite boundary-push` gives the current cost of a run on this machine, and
   `--suite boundary-push@<host>` the cost on a gate host, recorded as a series of its own.
   Emergency bypass: `git push --no-verify`. When the gate runs on a host, the hook sends
   exactly the commit being pushed, and the host's own preflight takes the prerequisite
   check's place, running on the host after the known-issues check and the red-main read.
   `sdlc.gateSsh` replaces the default ssh transport, and `sdlc.gateCloneId` keys this clone's
   state on the host. Where the gate runs:

   | `sdlc.gateHost` | `SDLC_GATE_LOCAL` in the push's environment | The push gate |
   | --- | --- | --- |
   | unset or empty | any value | runs on this machine |
   | set | `1` | runs on this machine |
   | set | unset, or any value but `1` | runs on that host, through `tools/remote-gate.sh` |
   | set, and the connection to it fails | unset, or any value but `1` | does not run on this machine in its place: the push is refused |

4. **CI (push and pull request):** the full lint chain, both unittest suites, the portable
   `gate.py` run, the coverage floor (`coverage report --fail-under=80`, blocking) and the bandit
   security scan (blocking); a Windows pwsh smoke test for `install.ps1`.
5. **Sprint close:** `gate.py --require-retro RETROxxxx --require-review`. Reconcile
   blocks on drift, the retro is checked on its content, and the review anchor must be
   current - a stale `LATEST.md` once sat claiming "ready to tag" long after that
   stopped being true, which is why currency and not presence is the test.
6. **Before a release tag (manual, D0375):** No hook or workflow runs these steps, and a tag
   push does not. `release_cut.py changelog-cut --version <v>` composes the changelog section.
   `gate.py --release --full` runs the standard gate plus an executing pass over every story's
   `Verify:` DSL, as ONE exit code. `release_cut.py record-green --commit <sha>` stamps the
   commit the gate passed on, and `release_cut.py tag-check --commit <sha>` refuses a tag the
   gate never covered. The weekly corpus-verify job is the automated run of every `Verify:`
   line. Its conclusion is read by the pre-push red-main read of stage 3: a push is refused
   while the latest scheduled Lint run on main is red until its run id is acknowledged.
   This exists because the previous
   arrangement (two exit codes an operator had to remember to read) let a rotted verify
   layer reach a release candidate: 43 acceptance criteria pointing at renamed test
   files, refactored test names and retired scripts, accumulated silently across months
   of refactors. `check_versions.py` must also agree across every version home including
   CHANGELOG. Running `validate.py instructions` remains a recommended manual check; it
   is not wired into any npm script or workflow.

There is no merge-to-main E2E stage and no nightly performance stage, because no
running application exists to exercise.

### CI jobs

Each job, read from `.github/workflows/`, with what it runs and the triggers it runs on:

| Job | Workflow | Runs on | What it runs |
| --- | --- | --- | --- |
| `skill-suite` | `lint.yml` | a push to main, a pull request to main, the weekly schedule and a manual dispatch | The skill suite as a matrix of six shards (`gate.py --shard K/N`, whole modules placed by the seconds `tools/test-durations.json` records), each under coverage on Python 3.12, uploading its coverage data, its noise record and its per-test seconds; runs beside `tools-tests` and `lint`, and no suite job waits on another |
| `skill-combine` | `lint.yml` | a push to main, a pull request to main, the weekly schedule and a manual dispatch | Waits on `skill-suite` and runs after a red shard: fails unless every shard succeeded, combines their coverage data and judges the 80% floor once, judges the green-run noise budget once over every shard's record (refusing a missing one), then the bandit scan |
| `tools-tests` | `lint.yml` | a push to main, a pull request to main, the weekly schedule and a manual dispatch | `tools/tests` once through the push's plan, on Python 3.12, with `tools/tests/test_lean_python_floor.py` also run under 3.10, the declared floor |
| `lint` | `lint.yml` | a push to main, a pull request to main, the weekly schedule and a manual dispatch | The lint chain (markdown, style, links) and the portable artefact gate |
| `windows-smoke` | `lint.yml` | a push to main, a pull request to main, the weekly schedule and a manual dispatch | `install.ps1`: the target listing and dry run, a real local install with its stale-copy sweep, `-NoSweep`, and the verified install path |
| `corpus` | `lint.yml` | the weekly schedule and a manual dispatch | `npm run lint:corpus`: every tracked markdown file under the strict rules, attributed against the latest tag |
| `corpus-verify` | `lint.yml` | the weekly schedule and a manual dispatch | Every `Verify:` line in the corpus, executed |
| `skill-unittest` | `lint.yml` | the weekly schedule and a manual dispatch | The whole skill suite under `unittest discover` through `tools/skill-tests.sh` with `SDLC_STUDIO_BOUNDARY_SUITE=1`, so a module pair that only that runner splits (BG0770's class) goes red here though the push's pytest plan passes it |
| `publish` | `release.yml` | a tag push (`v*`) and a manual dispatch naming an existing tag | Builds the release assets from the tag, verifies their sidecars, and publishes the release |

`corpus-verify` compares two counts against `tools/verify-corpus-baseline.txt`: stamped criteria
whose selector now selects nothing, and criteria that fail when run. It goes red in both
directions: a count above the baseline is a new defect, and one below is a baseline to lower in
the same commit.

### Quality Gates

| Gate | Criteria | Blocking |
| --- | --- | --- |
| Unit suite | full suite passes (`npm test` exits 0) | Yes |
| Markdown lint (`lint:md`) | 0 violations | Yes |
| Prose style (`lint:style`) | No em dash, no un-allowlisted jargon, no Americanised spelling | Yes |
| Link integrity (`lint:links`) | All anchors resolve | Yes |
| Skill frontmatter (`lint:skill`) | Valid | Yes |
| Version consistency (`lint:versions`) | All homes agree | Yes, on every commit (the pre-commit `versions` lane), and strictly at release |
| Line budgets (`lint:budgets`) | Within budget | Yes |
| Neutrality (`lint:neutrality`) | No private project name in a tracked file | Yes |
| Dead flags (`lint:dead-flags`) | No flag whose parsed destination no line acts on | Yes |
| Action pins (`lint:action-pins`) | Every GitHub Action pinned to a full commit SHA | Yes |
| Disclosure (`lint:disclosure`) | Reference and help files carry a `Load when:` trigger and an index entry | No (advisory: it exits 0 unless run with `--strict`) |
| Coverage floor | `coverage report --fail-under=80`: script-tier statement coverage at or above the 80% floor | Yes |
| Security scan (bandit) | `bandit -r .claude/skills/sdlc-studio/scripts -ll -x '*/tests/*' -q`: no medium-or-high severity finding | Yes |
| Artefact gate (`gate.py`) | Every blocking lane PASSes | Yes |
| Release gate (`gate.py --release --full`) | Every story `Verify:` expression executes green; no unspecified AC; no unexamined AC layer | Yes, as a manual pre-tag step (D0375): no hook or workflow runs it |
| Weekly `corpus-verify` (the scheduled Lint run) | Every `Verify:` line in the corpus executes, within `tools/verify-corpus-baseline.txt` | Yes, at the next push: the `.githooks/pre-push` red-main read refuses while the latest scheduled Lint run on main is red, until its run id is acknowledged once with `SDLC_PUSH_ACK_RED=<run id>` |

---

## Defect Management

Defects are tracked as SDLC Studio `bug` artifacts (`sdlc-studio/bugs/`, prefix
`BG`, statuses Open through Closed). The bug lifecycle is the skill's own dogfooded
workflow, so this project files its own defects through the pipeline it ships.

### Severity Definitions

| Severity | Definition | SLA |
| --- | --- | --- |
| Critical | Release gate broken: a script test fails, `npm run lint` cannot pass, or a blocking `gate.py` lane fails; a script writes outside its tested boundary; a gate reports a success it did not achieve | Block the release; fix before tag |
| High | A helper returns wrong JSON or drift verdict; a checker misses a real violation; a guard is applied inconsistently across its call sites | Next run; an open one blocks the release |
| Medium | Style or doc drift a checker does not yet catch; a flagged markdown-behaviour gap; a surviving mutant on a live surface | Next run; an open one blocks the release |
| Low | Cosmetic, wording, or non-blocking allowlist tidy-up | Backlog, for the next planned sweep; does not block the release |

### A fix stands on its criteria

A bug does not reach Fixed on an assertion. `transition.py` refuses Fixed for a bug
nothing speaks for (no ticked criterion and no `Verify:` line), and for one whose
recorded `verify_ac` run is red, so the move stands on criteria the verifier ran. This
is the general rule this document keeps naming: a rule nothing executes is a rule that
holds only when someone remembers it.

### A red CI run

A red CI run on `main` is answered by `gate.py --red-run <run> --failed <tests> --token
can-rerun|cannot-rerun`, never by hand. It answers `rerun` only while every failing test is
named by an open bug whose title says flaky and the run's reds, counted across the open bugs'
`## CI Red Runs` sections, are fewer than `ci.rerun_limit`; it records the red on that bug and
tells the agent to rerun the failed jobs once. It answers `stop` past the limit, or with a token that cannot
rerun, and the operator is asked. Otherwise it answers `regression` and files a bug through
`file_finding`, naming the run and each failing test no flake names, and nothing is pushed until
`main` is green; a regression none of whose failing tests names a file in the tree is refused,
with the instruction to file it by hand. No answer skips or deselects a test, and the command exits 0 only on `rerun`.

### Change failure rate

`escape.py failure-rate` derives change failure rate from the release records
`release_cut.py changelog-cut` writes: the releases with a linked incident over the releases
counted, in a 90-day window. A release inside the 14-day settling period is named as pending
and counted neither way. With no release record in the window, every release pending or no
incident recorded, the rate reads not measured, never zero. It differs from the change failure
figure `deploy.py metrics` counts from the deploy ledger, its failed and rolled-back rows over
all its rows, and from the sprint report's DORA row, which counts push-triggered CI runs.

---

## Differential and push-stage mechanisms

`test_gate.py` holds differential tests that judge `_fenced_lines` against markdown-it (CommonMark preset) as an oracle. The oracle is `markdown-it-py` where it is installed, as `requirements-dev.txt` installs it, and `node` with `node_modules/markdown-it` where it is not; they `skipTest` only when neither is present. `verify_ac.py` bounds each criterion command by `SDLC_VERIFY_TIMEOUT` (120 seconds by default; the gate's release verify lane defaults it to 900, BG1998, BG2055). `sprint.py lane land` asks the gate host for its own lock before it commits (BG2006). The census head of `test_command_examples.py` (17 subject lines and 16 `reaches` lines) sits at the 40-line head BG1972 pinned, so the next help page with an example needs the head widened first.

What 6.8 adds, each with the module that holds it:

| Mechanism | What is tested | Module |
| --- | --- | --- |
| Release verify modes | The release verify runs only the stories the changed files reach and names its mode; `--full` or `gate.full_verify_every` runs them all, and `tag-check` refuses a changed-only green | `test_gate_changed_only_release.py` |
| Lone retry and flake count | A criterion red in the parallel pass runs again alone; one that passes is flaky under load, counted in `verify-flakes.json` and listed as a bug candidate at `gate.flake_bug_after` | `test_gate_solo_retry.py` |
| CI reuse | A story is taken by reference only from a CI run green on exactly this clean tree, with a job that covers every test file it names, and never under `--full` | `test_gate_ci_reuse.py` |
| Small-change close gate | The transition refuses a change that outgrew the path, was not approved as it stands, or has no recorded green run over its code | `test_small_change_terminal.py` |
| Outside-text fence | A brief prints external text only inside a fence that the text cannot close | `test_external_text_fence.py` |

## Tools and Infrastructure

| Purpose | Tool |
| --- | --- |
| Script test runner | `pytest` with `pytest-xdist`, over stdlib `unittest` tests |
| Mutation / assertion integrity | `.claude/skills/sdlc-studio/scripts/mutation.py` |
| Artefact and release gate | `.claude/skills/sdlc-studio/scripts/gate.py` |
| Flow conformance (eval scenarios) | `tools/eval_run.py` |
| Coverage gate (blocking, 80% floor) | `coverage.py` (`coverage report --omit='*/tests/*' --fail-under=80` in CI) |
| Security scan (blocking) | `bandit` (`bandit -r .claude/skills/sdlc-studio/scripts -ll -x '*/tests/*' -q` in CI) |
| Differential oracle | `markdown-it-py`, else `node` with `node_modules/markdown-it` (`npm ci`) |
| Markdown lint | markdownlint-cli (devDependency; `npm install` provides it locally) |
| Prose style guard | `tools/lint-style.sh` |
| Link checker | `tools/check_links.py` |
| Frontmatter validator | `tools/validate_skill.py` |
| Version checker | `tools/check_versions.py` |
| Budget checker | `tools/check_budgets.py` |
| Neutrality checker | `tools/check_neutrality.py` |
| Plugin manifest checker | `tools/plugin_manifest_check.py`, run by `test_plugin_manifest_check.py` |
| PRD Changelog row checker | `tools/prd_changelog_row.py`, run by the commit-msg hook |
| Pre-commit hook installer | `tools/enable-hooks.sh` |
| Task runner | `npm` (lint and test scripts in `package.json`); every check except markdownlint also runs without it |

---

## Test Organisation

```text
.claude/skills/sdlc-studio/scripts/
  <script>.py               # the shipped helpers (census: tools/test_census.py)
  lib/                      # the shared modules; sdlc_md.py is the parsing core
  tests/
    test_<script>.py        # per-script: named after the script or lib/ module it tests
    test_lean_<topic>.py    # per-unit lean: named for what a delivered unit's criteria hold
    loader.py               # the one authority for importing a script under test
    gitutil.py              # hermetic git, with a fixed identity, for the tests that run git
    quiet.py                # captures the diagnostics a tool writes in a test not about them
    brief_text.py           # a brief less its fence lines, for a test about what a brief says
    workspace.py            # whether a test runs inside this artefact-bearing dev repo
    boundary.py             # boundary_only for unittest, keyed on SDLC_STUDIO_BOUNDARY_SUITE
    retired_surface.py      # the retired v5 surface the shipped-doc tests scan for
    fixtures/               # static inputs the tests read
tools/
  check_links.py            # repo-only CI checkers, themselves unit-tested
  validate_skill.py
  check_versions.py
  check_budgets.py
  check_neutrality.py
  check_action_pins.sh
  lint-style.sh
  style-allowlist.txt
  eval_run.py               # eval-scenario runner
  enable-hooks.sh           # installs the tracked hooks
  tests/                    # the checkers' own suite (not shipped in the skill)
    test_<script>.py        # per-script
    test_lean_<topic>.py    # per-unit lean
    conftest.py             # puts this directory on sys.path under pytest
    hookutil.py             # the one reader of what the commit hooks invoke
.githooks/
  pre-commit                # the cheap guards; decides whether the suites are needed
  commit-msg                # the message rules, then the test modules the change selects
  pre-push                  # gate.py --boundary push: both suites in full
conftest.py                 # confines a pytest session's temporary files to one directory
pytest.ini                  # importlib mode and the serial_only and boundary_only markers
.markdownlint.json          # markdownlint config
package.json                # lint and test entry points
```

Both test trees hold modules of three conventions. A **per-script** module, `test_<script>.py`,
is named after the script or `lib/` module it tests, as the script contract asks. A **per-unit
lean** module, `test_lean_<topic>.py`, is named for what a delivered unit's criteria hold,
which can span several scripts or a document. A **per-behaviour** module is named for the
behaviour or fix it pins (`test_gate_close_owned_git_config.py`,
`test_sprint_report_md_dunder.py`), not for a script, and most modules in both trees follow
this one. `tools/test_census.py` attributes a module in a fixed order: a
`# test-census-subject: <path>` line in the file's first 40 lines wins, then the module the
file name matches (even where a unit's Affects names the file beside another script), then a
unit whose Affects names the file beside exactly one script, then the sibling module the
text mentions most. A per-behaviour module that does not import its subject should carry the
marker, since its name matches nothing and a count of mentions is the
weakest of the four routes. A `test-selection: reaches` header plays no part in this
attribution: only `gate.py`'s test selection reads it.

The two markers in `pytest.ini` shape a pytest run: a `serial_only` test runs in a serial
phase after the parallel one, and a `boundary_only` test is left out of a commit's selected run
and runs at the push and in CI. `boundary.py` gives the unittest runner the same deferral. The
hooks run the suites: `commit-msg` runs the modules a commit's change selects through
`gate.py --run-tests`, and `pre-push` runs `gate.py --boundary push`, each on the gate host when
one is set (see Pipeline Stages), whose `full-suite` lane runs both suites once, inside
`tools/run-suite.sh --noise-gate`.

---

## Related Specifications

- [Product Requirements Document](./prd.md)
- [Technical Requirements Document](./trd.md)
- [User Personas](./personas/index.md)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-06-20 | Generate mode (brownfield extraction) | Initial TSD reverse-engineered from the skill's actual test setup |
| 2026-07-14 | Generate mode (v4 refresh) | Added the mutation gate (assertion integrity), the eval scenarios (flow conformance), the artefact and release gates with their bound lanes, the story-only rule for executable verifiers, verification depth on a terminal bug status, and the enforced pre-commit hook. Corrected the lint chain (six checks was stale; it is eight), the suite size (181 was stale; it is 2151), the script count (10 was stale; it is 58), and the link-check scope |
| 2026-07-17 | Spec-truth alignment | Recorded the blocking 80% CI coverage gate (`coverage report --fail-under=80`) and reconciled it with the ~90% aspiration - correcting the stale "coverage is not wired into CI" claim in Coverage Targets and Coverage Measurement. Recorded the blocking bandit security scan (`bandit -r ... -ll -x '*/tests/*' -q`) in Security Testing, the NFR mapping, the tools table, and both quality-gate tables - correcting the stale "no dedicated security scanner is wired" claim |
| 2026-07-24 | Spec-truth reconcile (mutation) | Reconciled the mutation entries against `mutation.py` and `gate.py`: the Output row now names the per-target ledger beside the report, the Gate row and the gate-lane table carry the per-file covered / STALE / uncovered verdict in place of the superseded whole-blob rev-or-edit rule, and the test-tier map names the ledger's bound and provenance. Corrected the pre-commit blockquote's "executably enforced" over an advisory lane. The findings table, including the claims checked and left unchanged, is recorded in US0385 |
| 2026-07-29 | 5.0.0 | Scope §1 pinned the script tier at 58 scripts and a six-module `lib/` against a tree carrying 70 and 5 - about a fifth short, in the only inventory bounding the unit-test scope. Restated as the SET, with the census named. `tools/tests/test_spec_counts_are_not_pinned.py` now holds both specs to it, comparing against the census rather than against a second number written in the guard. |
| 2026-09-25 | Restatements cut (US0933, D0266) | In `## Test Levels`, the Unit Testing suite-size row and the paragraph under its table state no test or module count, and the row drops its two `measured:` markers, whose only reader US0879 deleted. The level headings and backticked paths the runner reads are unchanged. |
| 2026-10-03 | Spec truth for 6.1 (US0984) | The TSD described machinery v6 retired. The mutation gate, its lane and its `.local/mutation-runs.json` ledger are gone, so the Mutation Testing level describes `mutation.py run` as the on-demand instrument it is (its report and per-run series, read by no gate lane); the artefact-gate lane table names the lanes `gate.py` registers, adding `window`, `changelog-fragments`, the on-demand lanes and the push and release boundary lanes; the verification-depth gate gives way to the Fixed gate on a green recorded run; `carry_forward`, deleted in 6.1, leaves the coverage map. |
| 2026-10-19 | US1084 | The pipeline stages follow the three hooks in git's order, naming each hook's `--list`, the push stage's prerequisite check and red-main acknowledgement (D0181), and the commit's advisory 90-second budget. The release steps are named manual pre-tag steps (D0375), and the performance NFR states the gate's declared budget. The push stage follows the hook's own steps, the artefact gate's write claim is corrected, the noise ratchet's place is stated, the delivery gates are tabulated, and version consistency blocks on every commit |
| 2026-10-19 | US1085 | The framework rows name every declared package. A CI jobs table names each job with its triggers and what it runs, and the corpus baseline with what it compares. Every lint check in the chain is named, and no count of them is stated |
| 2026-10-19 | US1086 | The push stage says where the gate runs with a host configured, with none, and with `SDLC_GATE_LOCAL=1`, that an unreachable host refuses the push, when the host's preflight runs, and how a host's cost is estimated |
| 2026-10-22 | BG1095 | The push stage gives where the gate runs as a table, for each `sdlc.gateHost` and `SDLC_GATE_LOCAL` setting and a failed connection to the host, in place of the sentences |
| 2026-11-01 | US1102 | Coverage is stated by the CI step that gates it, with the measured figure left to that step's output, and the ~90% aspiration is gone; per-unit added-line coverage (`verify_ac.py run --coverage`, `review.line_coverage`) is described with this repository's setting. Test Organisation names the per-script and per-unit lean conventions, the shared helpers, the pytest markers and the hooks. The NFR table quotes each PRD section 5 clause it maps, adding rows for the network paths, the appetite breaker and ULID identity, and states the `status` wall-clock bounds. The gate budget is described as BG1065 left it. The header names the 6.2 baseline and a defined status, and this history runs in date order |
| 2026-11-02 | US1111 | The release cut: the header's Coverage baseline moves to v6.2.0, and the work on `main` beside it to 6.3 |
| 2026-11-08 | US1138 | The security posture, the Security NFR row and Sensitive Data say the skill stores no secret and sends one, `CURSOR_API_KEY`, only in the Cursor usage request's header, the row now gated by `test_meter_cursor.py::CursorCloudTests` |
| 2026-11-08 | US1139 | The release cut: the header's Coverage baseline moves to v6.3.0, and the work on `main` beside it to 6.4 |
| 2026-11-16 | US1172 | The 6.4 work on `main`: the commit stage says a module or class marked `# test-selection: sweep` joins every commit's selection, held to a 30-second budget; the push stage, the test-noise paragraph and the hooks note say the push gate runs inside `tools/run-suite.sh --noise-gate`, CI's green-run noise budget; and the integration level says the evidence annex's tests hold every committed report to `reference-evidence-schema.md` |
| 2026-11-16 | US1173 | The release cut: the header's Coverage baseline moves to v6.4.0, and the work on `main` beside it to 6.5 |
| 2026-11-18 | BG1518 | The weekly `corpus-verify` run has a reader: the push stage and Pipeline Stages item 6 say the pre-push red-main read also reads the latest scheduled Lint run on main, and a quality-gate row names it |
| 2026-11-27 | US1343 | The Scalability row names the spend axis and the `test_loop_guard_spend.py` tests that hold it, and Defect Management gains the change failure rate passage |
| 2026-11-28 | US1330 | The release cut: the header's Version moves to 6.5.0, its Coverage baseline to v6.5.0, and the work on `main` beside it to 6.6 |
| 2026-12-01 | US1360 | The release cut: the header's Version moves to 6.5.1 and its Coverage baseline to v6.5.1, with the 6.6 work on `main` beside it |
| 2026-12-03 | US1375 | The release cut: the header's Version moves to 6.6.0 and its Coverage baseline to v6.6.0, with the 6.7 work on `main` beside it |
| 2026-12-09 | BG1848 | The runner rows say CI runs the skill suite under `pytest` in six CI shards, each measured for coverage and combined once, with `python3 -m unittest` still run by `npm run test:skill`, the weekly job and the commit hook's no-pytest or no-selection path, and the sign refusal row names the not-ready refusal; this row also records the earlier unrecorded changes by US1263, US1423, US1424 and US1425 |
| 2026-12-09 | US1437 | The release cut: the header's Version moves to 6.6.1 and its Coverage baseline to v6.6.1, with the 6.7 work on `main` beside it |
| 2026-12-14 | US1439 | The release cut: the header's Version moves to 6.6.2 and its Coverage baseline to v6.6.2, with the 6.7 work on `main` beside it |
| 2026-12-15 | BG2021 | The unit tier map and the static checks name the bug-shape validate rule (`bug-reach`, `bug-invariant`, `bug-origin`) and the `command_audit.py examples` audit; the Severity Definitions follow the stop rule: High and Medium go to the next run and block the release, Low waits in the backlog for the next planned sweep |
| 2026-12-15 | US1447 | The release cut: the header's Version moves to 6.6.3 and its Coverage baseline to v6.6.3, with the 6.7 work on `main` beside it |
| 2026-12-16 | BG1988 | Records the 6.6.2 changes no row named: BG1874 named the per-behaviour module convention in Test Organisation and the census's attribution order, the file-name match before a unit's Affects; BG1878 said the file-name match wins even where a unit's Affects names the file beside another script; BG1955 added the `test-selection: reaches` header to the commit-message stage's test selection and said the census's attribution does not read it; BG1961 reworded what the `reaches` header names: a script a module drives through a helper of its own that is not a loader pattern the selector reads, in place of a subprocess named in a variable |
| 2026-12-17 | BG2092 | Records the markdown-it differential tests and their node dependency, `SDLC_VERIFY_TIMEOUT`, the gate-host lock, the noise guard's every-module rule and the census head's limit; the orphan `test_handoff_line` noise entry is dropped (RV0033 TSD-1, TSD-4, TSD-5) |
| 2026-12-17 | US1465 | The release cut: the header's Version moves to 6.7.0 and its Coverage baseline to v6.7.0, with the 6.8 work on `main` beside it |
| 2026-12-22 | BG2151 | The release gate is named as `gate.py --release --full` wherever it is the manual pre-tag step, and the `--release` row says what the default leaves out |
| 2026-12-22 | BG2156 | The differential tests' oracle is `markdown-it-py` first and `node` second. The section gains the release verify modes, the lone retry, CI reuse, the small-change close gate and the outside-text fence, and the tools table the plugin manifest and PRD Changelog row checkers (TSD-1) |
| 2026-12-22 | BG2162 | The CI reuse row says it never applies under `--full` |
| 2026-12-23 | US1485 | The release cut: the header's Version moves to 6.8.0 and its Coverage baseline to v6.8.0, with the 6.9 work on `main` beside it |
| 2026-12-28 | US1488, US1491 | Test Organisation names the shared helper `brief_text.py` |

---

> **Confidence Markers:** [HIGH] clear from the test setup | [MEDIUM] inferred from
> patterns | [LOW] speculative
>
> **Status Values:** Draft | Ready | In Progress | Complete | Superseded
