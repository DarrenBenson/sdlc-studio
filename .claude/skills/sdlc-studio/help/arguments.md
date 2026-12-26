<!--
Load: When constructing a command and you need the full flag reference
Dependencies: SKILL.md (always loaded first)
Related: help/help.md (short "Common Options" list), SKILL.md "Arguments" pointer
-->

# /sdlc-studio - Argument Reference

Full command-line argument reference. For the common subset, see `help/help.md`
"Common Options". For per-type flags, see `help/{type}.md`.

| Argument | Description | Default |
| --- | --- | --- |
| `type` | See Type Reference in SKILL.md | Required |
| `action` | create, generate, review, plan, verify, check, list, fix, close, accept, propose, **help** | varies |
| `--output` | Output path (file or directory) | varies by type |
| `--prd` | PRD file path (for epic) | sdlc-studio/prd.md |
| `--epic` | Specific epic ID | all epics |
| `--perspective` | Epic breakdown focus (engineering, product, test) | balanced |
| `--story` | Specific story ID | auto-select |
| `--bug` | Specific bug ID | auto-select |
| `--cr` | Specific change request ID | auto-select |
| `--severity` | Bug severity filter (critical, high, medium, low) | all |
| `--spec` | Specific test spec ID (for test-automation) | all specs |
| `--type` | Test type filter (unit, integration, api, e2e) | all types |
| `--framework` | Override framework detection | auto-detect |
| `--personas` | Personas directory path | sdlc-studio/personas/ |
| `--from-prd` | Generate personas from PRD (persona generate) | - |
| `--from-code` | Generate personas from codebase (persona generate) | - |
| `--with-personas` | Force persona consultation in workflows | false |
| `--skip-personas` | Skip persona consultation in workflows | false |
| `--workshop` | Multi-persona discussion (chat) | - |
| `--amigos` | Three Amigos participants (chat/consult) | false |
| `--context` | Load artefact for context (chat) | - |
| `--force` | Overwrite existing files | false |
| `--no-fix` | Report without auto-fixing (code check, review) | false |
| `--scope` | Reconcile scope: epics, stories, prd, indexes (reconcile) | all |
| `--verbose` | Detailed test output | false |
| `--env` | Test environment (local, docker) | local |
| `--plan` | Specific plan ID (for implement) | auto-select |
| `--tdd` | Force TDD mode (for implement) | plan recommendation |
| `--no-tdd` | Force Test-After mode (for implement) | plan recommendation |
| `--docs` | Update documentation (for implement) | true |
| `--no-docs` | Skip documentation updates (for implement) | false |
| `--from-phase` | Resume workflow from phase N (for story implement) | 1 |
| `--skip` | Skip specific story (for epic implement) | none |
| `--agentic` | Autonomous epic/project execution with concurrent story waves | false |
| `--no-artifacts` | Suppress plan/test-spec/workflow file creation (agentic mode only) | false |
| `--commit-strategy` | Commit granularity: `per-wave`, `per-epic` (default), `per-project` | per-epic |
| `--from` | Generation starting point for project implement: `stories`, `epics` | none |
| `--yes` | Auto-approve generated artifacts (skip pause after `--from`) | false |
| `--dry-run` | Preview changes without applying (refactor; also artifact new/close, file_finding file, pvd sync) | false |
| `--focus` | Review focus area (patterns, security, performance, testing, all) | all |
| `--severity` | Minimum severity to report (for review) | all |
| `--quick` | Use cached status results (for status), skip cascade (for epic review) | varies |
| `--full` | Status: run fresh status analysis. Gate `--release`: verify every story, not only those the changed files reach. Run `--release --full` before a tag | false |
| `--resume` | Resume cascading review from pause point | false |

## Artifact creation (artifact.py)

| Flag | Description |
| --- | --- |
| `new --template minimal\|planning\|full` | Scaffold richness. `minimal` (default) is the bare stub; `planning` is the lean pre-implementation tier for a story/epic (under 60 lines: ACs with `Verify:`, scope, technical notes - and no constraint chain, edge cases, test scenarios or rollback envelope); `full` is the whole `templates/core/` body. `batch` takes the same flag and the same `minimal` default |
| `new --ac "<criterion>"` | Acceptance criterion (repeatable; story/CR/epic) |
| `new --verify "<command>"` | The executable check for the AC in the same position (repeatable; pairs with `--ac`). Written verbatim - it is a command the verifier runs |
| `promote --id <ID> [--to full]` | Add every section the full template carries and this artifact lacks, preserving what is written, and re-stamp the tier `full`. The sections arrive as empty `{{placeholder}}` scaffolds - promotion gives you the headings and the obligation, not the content. Idempotent |

A planning-tier story or epic **cannot reach In Progress, Review or Done while it is missing
the sections the full template carries.** The gate reads the *sections*, not the stamp: an
unrecognised tier fails closed, and a `full` stamp over missing sections is refused as a claim
rather than believed (only `promote` writes that stamp, and only after adding them). It is not
`--force`-bypassable, and `transition annotate` refuses the `Template` field for the same
reason - the sections get added, never waived.

An artifact with **no** `Template:` stamp is not judged by default: a bare unstamped story is
structurally identical to the pre-tier stories that reach Done today, so refusing it would
refuse them. Set `quality.require_full_sections: true` in `sdlc-studio/.config.yaml` to drop
the stamp from the decision entirely and judge every story and epic on its sections.

## Unit close and annotation (transition.py / artifact.py)

| Flag | Description |
| --- | --- |
| `annotate --id --field --value` | (transition.py) set/update one metadata field deterministically |
| `set --verdict --reviewer --author --brief` | (transition.py) one-call close: record the independent critic verdict too (reviewer != author refused up front); `--brief` is the fingerprint `critic.py brief` printed for the separate reviewing context, and a verdict without it is warned, not refused |
| `close --verdict --reviewer --author` | record the critic verdict in the same call (reviewer != author refused up front) |
| `close --reviewer-model <id>` | the reviewer's model, recorded on the verdict; without it the row reads `unknown` and a warning says so (`transition.py set` and `sprint.py lane accept` take it too) |
| `close --issues "<note>"` | the issues noted on the recorded verdict |

One orchestrated `artifact.py close` = verdict + transition; each step is durable and
re-runnable, so a refusal at the transition never loses the recorded verdict.

## Sprint, Gate & Product

| Argument | Description | Default |
| --- | --- | --- |
| `--goal` | Sprint stop condition on the goal ladder `triage -> plan -> design -> done`: `triage` (sort a batch), `plan` (select + estimate), `design` (groom a backlog, no code), or `done` (deliver) | done |
| `/sdlc-studio sprint sign "<name>"` | Sign the closed run, naming only who signs: it runs `sprint.py sign` with the report the run names, and the name is `--principal` by position (a different `--principal` beside it is refused). `/sdlc-studio sprint sign "You" --strike M-NNNN --strike-reason "<why>"` strikes a learning the close listed; `/sdlc-studio sprint sign "You" --delegated --decision Dnnnn` signs on your behalf under an accepted decision. Without the skill command: `sprint.py sign "<name>"` | - |
| `--order` | Sprint batch order: `priority` then WSJF, or `manual` | priority |
| `--bugs` | Sprint batch: bugs by state (e.g. `--bugs open`); repeatable and combinable, `--bugs Open --bugs Blocked` merges both states | - |
| `--crs` | Sprint batch: CRs by state (e.g. `--crs proposed`); repeatable and combinable, `--crs Proposed --crs Deferred` merges both states | - |
| `--stories` | Sprint batch: stories by state (e.g. `--stories ready`); repeatable and combinable | - |
| `--autonomous` | Sprint: run unattended, with the deterministic guardrails on. Not a `sprint.py` parser flag - the goal ladder owns the stop condition (`--goal`), and this is the slash-command form the skill reads. See `reference-sprint.md` | off |
| `--appetite-minutes` | Sprint plan: wall-clock ceiling stamped on the run as the ACCEPTED appetite; `0` is unbounded. The standing capacity it is measured against does not move, so an `appetite resize` is reported as an overage rather than a run that fitted | capacity |
| `--appetite-units` | Sprint plan: unit-count ceiling stamped on the run as the ACCEPTED appetite; `0` is unbounded | capacity |
| `--appetite-spend` | Sprint plan and `loop_guard.py budget`: spend ceiling in priced input-equivalent tokens; `0` is unbounded. The plan refuses a negative one and stamps it on the run beside `standing_spend`; the breaker warns at 75 and 95 per cent and stops at 100, and raising it mid-run (`appetite resize --spend N`) needs `--decision`, so a re-plan that would raise it is refused | capacity |
| `--cycles` | Sprint: run N sprints back to back, regenerating the plan at each `boundary` against the backlog as it stands then - not a queue of plans made up front | 1 |
| `--stop-on` | Sprint `--cycles`: end the sequence early on a named condition (`empty-backlog`) | none |
| `--only` | Gate: run only these checks (comma-separated) | all |
| `--skip` | Gate: skip these checks (comma-separated) | none |
| `--release` | Gate: the standard gate plus an executing pass over the stories' `Verify:` expressions, as one exit code. Alone it runs the stories the files changed since the last green full verify reach, and those whose reach is not known; the pre-tag form is `--release --full`, and `release_cut.py tag-check` refuses a changed-only green. No tracked file is written (no back-annotation, no report rewrite), only its records under `sdlc-studio/.local/`. Deselecting the `verify` lane under it is refused | off |
| `--allow-external` | Gate `--release`: also run shell-backed verifiers on stories stamped `Provenance: external`, or delivering a request so stamped or not on file (otherwise reported BLOCKED and unproven, never green) | off |
| `--root` | Repo root for scripts (gate, reconcile, doc_coverage, ...); a global flag accepted **before** the subcommand on every root-dealing script (`transition --root X set ...`), and **after** the verb wherever the subcommand itself takes a root (`transition set ... --root X`) | . |
| `--format` | Output format where supported: `text` or `json` | text |

Sprint reuses `--epic` (deliver one epic) and `--agentic` / `--commit-strategy` from the
rows above. The gate's checks are conformance, reconcile, validate, constitution, integrity,
duplicate-id, provenance, doc-coverage - plus `verify` under `--release` (see
`reference-sprint.md`, `help/gate.md` and `scripts/gate.py`).
