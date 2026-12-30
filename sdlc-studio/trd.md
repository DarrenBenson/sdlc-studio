# Technical Requirements Document

**Project:** SDLC Studio
**Version:** 6.8.0
**Status:** Draft
**Last Updated:** 2026-12-17
**PRD Reference:** [PRD](./prd.md)

> Generated in **Generate mode** by reverse-engineering the skill's own source.
> This is a migration blueprint - detailed enough to rebuild SDLC Studio on a
> different agent harness. Per `reference-philosophy.md`, generated specs are not
> validated until tests run against the implementation; this TRD awaits that
> validation for its inferred claims. Confidence markers and status values are
> defined at the foot of the document. The TRD is consistent with the PRD's
> architecture section and feature inventory.

---

## 1. Executive Summary

### Purpose

Describe the technical design of SDLC Studio so it can be rebuilt on another agent
harness without access to the original author. SDLC Studio is a coding-agent skill
that drives a project from requirements to verified implementation as one governed
pipeline. It is not an application; it is a body of instruction files plus a small
deterministic Python layer that the host agent reads and runs.

### Scope

Covered: the progressive-disclosure router architecture, the split between the
markdown knowledge base and the Python script layer, the 60+ scripts and their
shared library, the data architecture (markdown artifacts plus JSON state, and the
two id eras), the gate architecture, soft runtime dependencies, tool-neutral
portability, and the architectural decisions (ADRs).

Coverage: v6.8.0 as cut, plus the 6.9 work on `main` since. The document version
tracks the product version; it is not itself a release artefact.

Not covered: the per-command process flows (these live in the `reference-*.md`
files and are the artifact behaviours, not the technical design); the content of
the templates and best-practice guides; the consuming project's own stack (that is
each project's TRD).

### Key Decisions

- Progressive-disclosure router: `SKILL.md` is the only always-loaded file; all
  detail loads on demand through a loading guide. (ADR-001)
- Determinism in scripts, judgement in the agent: side-effecting and mechanical
  work is delegated to deterministic Python helpers that emit JSON; the agent
  reasons over JSON, not raw markdown. (ADR-002)
- PyYAML is the one required third-party package: the installers and the gate's
  prerequisite check refuse a machine that cannot import it. (ADR-014)
- Files are the source of truth; indexes and statuses are derived and reconciled
  from a disk census. (ADR-003)
- GitHub integration through the `gh` CLI, the release check's GET the one exception -
  no PyGitHub and no GitHub token handling. (ADR-004)
- `AGENTS.md` is the tool-neutral instruction standard; tool-specific files point
  at it rather than duplicate it. (ADR-005)
- A gate's fire/skip decision is computed from artefact fields and config, never
  from model judgement; escapes are recorded, and an absent config blocks rather
  than disarms. (ADR-006, and its four v4 instances: ADR-007 the engagement floor,
  ADR-010 the learning loop, ADR-011 the breakdown gate)
- Artefact identity is distributed: collision-resistant short-ULID ids let
  uncoordinated writers file concurrently, with the sequential era kept valid
  forever. The entropy tail makes a same-window clash improbable, not impossible;
  a merge-time detector is the cross-machine backstop. (ADR-008)
- The engineering team is generated per project rather than shipped as a fixed
  cast. (ADR-009)

---

## 2. Project Classification

**Project Type:** sdk_library [HIGH]

**Classification Rationale:** SDLC Studio ships as an installable Agent Skill - a
directory of instruction files plus helper scripts - consumed by a host coding
agent. It has no server, no UI, and no long-running process. It is closest to a
library or SDK that the agent harness loads, so `sdk_library` fits better than
`web_application` or `api_backend`.

**Architecture Implications:**

- **Default Pattern:** layered knowledge base with a deterministic helper layer.
- **Pattern Used:** progressive-disclosure router (a lean always-loaded entry file
  plus on-demand detail) over a markdown knowledge base, with a Python script layer for
  computation: a read path that mutates nothing and a bounded, tested set of writers (§5 rule 5).
- **Deviation Rationale:** the router pattern is dictated by the token economics of
  an LLM context window - only `SKILL.md` is paid for on every invocation, so it
  must stay minimal while the rest of the corpus loads on demand. See ADR-001.

---

## 3. Architecture Overview

### System Context

The host agent harness (Claude Code, or any `AGENTS.md`-compatible tool) loads the
skill when a request matches its description. The agent parses
`/sdlc-studio [type] [action] [flags]`, reads the relevant instruction files, and
executes the workflow using its built-in tools (Read, Glob, Grep, Write, Edit,
Bash, Agent - see the `allowed-tools` line in `SKILL.md`). For mechanical or
side-effecting steps the agent shells out to the bundled Python scripts. All
durable state is plain files in the consuming repository under `sdlc-studio/`;
runtime state is JSON under `sdlc-studio/.local/` (gitignored). The external services
are GitHub Issues and GitHub Actions, reached through the `gh` CLI; GitHub Releases,
read by a direct HTTPS GET to `api.github.com` for the release check; and the Cursor
usage API, read by a direct HTTPS GET to `api.cursor.com` only when the Cursor meter is
selected (§5 Network paths, §7 External Services).

### Architecture Pattern

Hybrid: a progressive-disclosure instruction corpus (interpreted by the LLM) plus a
deterministic script tier (executed by the OS). [HIGH]

**Rationale:** the two tiers solve different problems. Judgement (design soundness,
drift adjudication, the five-leg review) belongs to the model; mechanical
computation (census, parsing, counting, ID allocation, drift detection) belongs to
tested code that runs the same way every time and does not cost context tokens. See
ADR-002.

### Component Overview

| Component | Responsibility | Technology | Constraints |
| --- | --- | --- | --- |
| `SKILL.md` router | Always-loaded entry point: philosophy gates, type table, Progressive Loading Guide, the Deterministic Entry Points card, pointers. held under its 500-line ceiling by `tools/check_budgets.py`, the only file paid for every invocation. | Markdown + YAML frontmatter | Stays lean: a router only; detail loads on demand. |
| `help/*.md` | Type-specific command help, prerequisites, output, examples; loaded on demand per `[type]`. | Markdown | - |
| `reference-*.md` | Step-by-step workflow detail per domain; loaded only for multi-step workflows. Each is line-budgeted. | Markdown | - |
| `templates/` | Document and code templates with `{{placeholder}}` syntax; loaded only when creating artifacts. Includes the persona/seat and stakeholder card schemas. | Markdown / text | - |
| `best-practices/` | Quality guidelines consulted before producing artifacts. | Markdown | - |
| `lessons/` | Cross-project lessons registry (`_index.md`, `LL{NNNN}-*.md`), ranked and printed into every sprint plan (ADR-010). | Markdown | - |
| `scripts/` (60+ scripts) | Deterministic Python helpers emitting JSON. The read path is read-only; a bounded, tested set writes artefacts, indexes and gate state (see §5 rule 5). | Python 3.10+, PyYAML | Python 3.10+ with PyYAML, the one required third-party package (ADR-014); no other package is required. Every workspace write is bounded and tested (§5 rule 5), going through `atomic_write` for shared files (any tracked workspace file a script rewrites whole; §5 rule 5 lists the writers left outside). Every script has unit tests. |
| `scripts/lib/` | Shared library. `sdlc_md.py` is the parsing core and the single source of truth for markdown conventions; `conventions.py`, `xrepo.py` and the rest carry per-domain shared logic. | Python 3.10+ | `lib/sdlc_md.py` remains the single source of truth for markdown conventions; a second module re-hardcoding the status vocabulary or the id grammar is a defect, not a convenience. |
| `scripts/tests/` | Unit tests for the script layer; `python3 -m unittest discover` gives the live count. The repo-only `tools/` checkers have their own suite under `tools/tests/`. | `unittest` | - |
| `tools/` | Repo CI guards (style, links, skill frontmatter, versions, budgets, neutrality, action pins) plus the eval runner. Not part of the shipped payload. | Python / Bash | - |
| `install.sh` / `install.ps1` | Cross-harness installers for six targets. | Bash / PowerShell | - |

> **C4 Diagrams:** not generated for this brownfield extraction. Use
> `trd create --with-diagrams` or see `templates/modules/trd/c4-diagrams.md` if formal C4
> views are wanted.

#### Progressive-disclosure loading

`SKILL.md` carries a Progressive Loading Guide: a table that maps a task type to
its primary, secondary, and decision file loads. The agent reads only the rows it
needs. Examples: "Understanding a command" loads `help/{type}.md` only; "Generate
mode workflow" loads `reference-philosophy.md#generate-mode` first, then
`help/{type}.md`, then `reference-{domain}.md`. This keeps the always-loaded
footprint near-constant regardless of how large the corpus grows - the central
scaling property of the design.

#### Markdown / Python split

| Tier | Does | Owned by |
| --- | --- | --- |
| Markdown knowledge base | Judgement: design decisions, drift adjudication, body-level edits, dashboards, the five-leg review verdict. | The agent |
| Python script tier | Determinism: census, parsing, counting, ID allocation, drift detection, AC execution, repo indexing, GitHub sync. | Tested code |

The split rule (`reference-scripts.md`): read-only helpers (`reconcile detect`,
`status`, `validate`, `next_id`, `critic show`) emit JSON and the agent does the judgement; the
authoring and repair helpers (`artifact`, `file_finding`, `transition`, `reconcile apply`,
`verify_ac`, `repo_map`, `github_sync`, `plan`, `lessons`, `retro`, `archive`, `critic record`)
perform bounded, tested mutations. Three helpers that read like read-only ones write state of
their own and are in no read-only list: `critic brief`, `gate` and `review_prep close` (§5 rule 5
names each one's files). `critic` straddles the line: `show` is read-only, but `brief` writes its
verdict folder and brief note, and `record`, `correct` and `supersede` append to the committed
verdict log. Everything else (reading files, walking directories, simple transforms) stays
with the agent's built-in tools.

#### The gate tier

A third architectural element sits over both: `gate.py` composes the deterministic
checks into **lanes**, each returning PASS / warn / FAIL, and the whole into one
exit code. The default sweep runs the lanes registered in `gate.DEFAULT_CHECKS`, and
a gate run prints each lane it runs. The advisory lanes that never refuse a
commit (`gate.ON_DEMAND_CHECKS`) run only when named with `--only`; doc-freshness also runs
at the sprint close, where it reports and never blocks, and constitution and provenance stay
in the default sweep for a project that sets them to block. Bound lanes attach to a
specific obligation and cannot be skipped or excluded away: `--require-retro` (the
retro's content, plus the lessons summary and validity), `--require-review` (review
currency, not presence), and `--release`, which EXECUTES the
stories' `Verify:` expressions, and no bug's, rather than reading a stored report that
could carry a stale green. With `--release --full`, the pre-tag form, that is every story;
without `--full` it is the stories the files changed since the last green full verify
reach, a green `tag-check` refuses. `gate.full_verify_every` forces a full run when it falls
due. The lone retry runs a criterion that is red in the parallel pass again by itself, on a longer
timeout, and reports one that then passes as flaky under load, not red. CI reuse
(`gate.ci_reuse`, off by default) skips the test files a green CI job already ran over this exact,
clean tree and records that run's id, commit and job as the reference. A job can pass with a test
skipped, so `--full` takes nothing by reference and `tag-check` refuses a green that did. Its lanes are the mechanism behind ADR-006 through ADR-011:
a lane is how a rule stops being prose.

The gate writes only untracked state under `sdlc-studio/.local/`, so a run never dirties the
tree it judges:

- `gate-cost.json`: the last run's cost, so the next run can state a direction of travel.
- `gate-suite-verdict.json`: the last suite verdict, reused only for an identical surface.
- `last-green-verify.json`: the commit of the last green full release verify, from which `gate.py --release` runs only the criteria the changed files reach; absent, every criterion runs.
- `last-release-verify.json`: the mode (full or changed-only) and size of the last release verify run, and what was verified by reference to a green CI run, which `release_cut.py record-green` copies onto the green stamp so `tag-check` refuses a changed-only green as a full one.
- `verify-flakes.json`: how many consecutive releases each criterion has been red in the parallel verify pass and green when run alone; a criterion at `gate.flake_bug_after` is listed for follow-up, and one that runs green in a release drops out.
- `boundary-suite-last.log`: a red boundary suite's full output, removed by the next green.
- `suite-durations.json`: each test's measured seconds (setup, call and teardown together) from the full-suite lane and `gate.py --run-tests`; the full-suite lane writes what it measured and any other run refreshes the tests it measured and keeps the rest, and CI uploads it as an artifact.
- `gate-timings.json`, through `tools/gate_timing.py`: each suite's recent durations, which
  `gate_timing.py estimate` reads.

#### The hooks

Three git hooks run the gate, installed by `tools/enable-hooks.sh`, in the order git runs them:

1. `.githooks/pre-commit` runs the cheap guards over the staged change and decides whether the
   unit suites are needed. `.githooks/pre-commit --list` prints its lanes.
2. `.githooks/commit-msg` checks the message rules, then runs only the test modules the staged
   change selects, on the gate host when one is set (see below). `.githooks/commit-msg --list`
   prints its lanes.
3. `.githooks/pre-push` runs the full suite once, at the boundary of what is pushed. A branch
   push runs `gate.py --boundary push`. A tag push runs `gate.py --boundary release`, which adds
   the slow release lanes (release rehearsal and module-alone). Before the gate, the hook checks
   the gate's prerequisites and, for a tag, that `docs/known-issues.md` agrees with the bug
   corpus (`tools/known_issues.py check`).

#### The gate host

A clone can have its push gate, and a commit's selected test modules, judged on another
machine; a commit's modules run on this machine instead when the host gives no verdict
(`tools/remote-gate.sh staged`). `git config sdlc.gateHost <host>` names the host, as ssh
names it, and `.githooks/pre-push` then sends exactly the commit being pushed to a repository
kept there for this clone and runs the gate on that host through `tools/remote-gate.sh`, whose
host side comes from the pushed commit's own copy. Two more keys, both in this clone's git
config, shape it: `sdlc.gateSsh` replaces the default ssh transport, and `sdlc.gateCloneId` keys
this clone's state on the host, written on first use. Where the gate runs:

| `sdlc.gateHost` | `SDLC_GATE_LOCAL` in the push's environment | The push gate |
| --- | --- | --- |
| unset or empty | any value | runs on this machine |
| set | `1` | runs on this machine |
| set | unset, or any value but `1` | runs on that host, through `tools/remote-gate.sh` |
| set, and the connection to it fails | unset, or any value but `1` | does not run on this machine in its place: the push is refused |

`tools/run-suite.sh` runs its suite on the same host, against the working tree, and
`bash tools/remote-gate.sh doctor` says whether a host can judge a push;
`tools/enable-hooks.sh` names the host and runs the doctor. The host needs git on the PATH an
ssh command sees there, because the commit is received before anything else runs, and the
Python and Node the gate runs, which `~/sdlc-gate/gate-env.sh` on the host may put on that PATH.

---

## 4. Technology Stack

### Core Technologies

| Category | Technology | Version | Rationale |
| --- | --- | --- | --- |
| Instruction language | Markdown + YAML frontmatter | n/a | The skill is read by an LLM; markdown is the native format for agent instruction files and templates. |
| Script language | Python | 3.10+ | `str \| None` union syntax and `from **future** import annotations` are used in `lib/sdlc_md.py`. The shipped scripts need one third-party package, `PyYAML`, which is required: it reads `.config.yaml`, both installers refuse a machine that cannot import it, the gate's prerequisite check exits 2 without it, and a command that reads a present config refuses without it (ADR-014). Their soft dependencies, which a feature degrades without, are `lizard`, which scores a non-Python file's complexity (without it the file is left unscored), `markdown_it` (the `markdown-it-py` distribution), which `gate.py` reads a document's code lines with (absent, a stdlib reader that fails closed runs instead), and `coverage`, which serves `verify_ac run --coverage`: without it the run names the module absent and exits 2, whatever `review.line_coverage` says, and the split is the Done gate's in `transition.py`, which refuses under `block` and reports under `report`. |
| Templating | `{{placeholder}}` convention | n/a | Tool-neutral, plain-text substitution the agent fills in. |
| Test framework | `unittest` tests, run by `pytest` with `pytest-xdist` | development only | The tests are stdlib `unittest`. The hooks and the push gate run them under `pytest`, in parallel with `pytest-xdist`. CI runs the skill suite under `pytest` through the push boundary's plan (`gate.py --boundary push --run-tests`), split into six CI shards placed by the committed `tools/test-durations.json`; each shard writes its own `coverage` (7.10 or later) data, and one combine job judges the 80% floor and the noise budget once. `python3 -m unittest` still runs the suite through `tools/skill-tests.sh`: in `npm run test:skill` and `npm test`, in the weekly `skill-unittest` job, and in the commit hook when `pytest` is absent or no test selection was handed over. `requirements-dev.txt` is the one Python dependency list (`PyYAML`, `pytest`, `pytest-xdist`, `coverage`, `markdown-it-py`): CI, the hooks' prerequisite check (`tools/gate_prereqs.py`) and the gate host's doctor all read it. |

### Build & Development

| Tool | Purpose |
| --- | --- |
| `npm run lint` | The lint chain: the `lint:` scripts its `lint` script chains (not `lint:corpus` or `lint:fix`), markdownlint among them from `markdownlint-cli`, the one Node devDependency (`npm ci` installs it). |
| `npm test` (`test:skill`, then `test:tools`), or `tools/run-suite.sh all` | Runs both suites; all must pass before a release is tagged. `run-suite.sh` writes a verdict `--check` can read, and runs on the gate host when one is configured. The Windows installer is gated by a separate `pwsh` smoke job. |
| `install.sh` / `install.ps1` | Install/uninstall the skill into one or more agent targets. |

### Infrastructure Services

| Service | Provider | Purpose |
| --- | --- | --- |
| GitHub Issues and Actions | GitHub | Two-way sync of CR/Story/Epic artifacts, and the CI runs a tag check and a run report read, via the `gh` CLI. |
| GitHub Releases | GitHub | The release check's read of the latest release, a direct HTTPS GET (§5 Network paths). |
| Cursor usage API | Cursor | The Cursor token meter's read of a cloud agent's usage, a direct HTTPS GET (§5 Network paths), made only when that meter is selected and its key and agent id are set. |

No databases, no servers, no container runtime at the skill level. The consuming
project supplies whatever Verify-line tools its acceptance criteria reference.

---

## 5. API Contracts

SDLC Studio exposes no network API. Its two contracts are the agent command surface
and the script CLI surface.

### Command surface

`/sdlc-studio [type] [action] [flags]`. The router parses `type` and `action`,
loads `help/{type}.md`, and follows the matching `reference-{domain}.md` workflow.
The types are the router's own Type Reference table in `SKILL.md`, not restated
here. (`sprint` was named
`autosprint` before v4.0; the old name is retired.) The error-handling contract
(missing prerequisites, existing files, id collision, open questions, unknown
language) is in `SKILL.md`.

### Script CLI contract

Every script in `scripts/` obeys a fixed contract (`reference-scripts.md`):

1. `#!/usr/bin/env python3`, executable bit set.
2. `argparse` subcommands (e.g. `repo_map.py build`).
3. `--help` on every subcommand.
4. Non-zero exit on any failure that should halt the workflow.
5. Bounded, tested write surface. Read-only helpers (`reconcile detect`, `status`,
   `validate`, `next_id`, `critic show`) never mutate the workspace, and
   `scripts/tests/test_confinement.py` asserts each. Three helpers write only their own named
   state: `critic.py brief` makes the verdict folder `sdlc-studio/reviews/verdicts/<UNIT>/`
   (tracked, once a verdict is written in it) and appends a note to
   `sdlc-studio/.local/briefs.jsonl` (untracked); `gate.py` writes only the untracked files
   under `sdlc-studio/.local/` that the gate tier lists; `review_prep.py close` writes
   `sdlc-studio/.local/review-state.json` (untracked), then through `reconcile.apply_meta` adds
   a row to the `_index.md` of each meta folder, `reviews/`, `retros/`, `handoffs/` and
   `reports/`, for every record that index lacks, the review's own among them, creating a
   missing index from its template where its folder holds a record, and, given
   `--latest-body`, writes `reviews/LATEST.md` (all tracked). `review_prep.py prep` writes
   nothing. The deterministic-authoring helpers DO write, each within a tested boundary:
   `artifact.py` creates artefact files and appends index rows; `file_finding.py` files
   findings; `reconcile apply` rewrites `_index.md` rows and counts; `transition.py`
   rewrites an artefact's Status and cascades the epic breakdown; `github_sync.py` writes
   the `GitHub Issue` metadata line; `verify_ac.py` rewrites the `Verified:` line;
   `small_change.py start` moves a unit to In Progress and writes its base commit into its
   `Small-change` field through `transition.annotate`;
   `migrate_v3.py` renames files and rewrites ids/links; `plan.py archive` moves plan
   files; `archive.py` relocates a type's terminal index rows into its `archive/`
   sub-index; `lessons.py add --global` writes a lesson; `decisions.py` appends a D-numbered
   decision to the decision log `sdlc-studio/decisions.md`; `ledger.py record` appends a
   ruling to its tranche's ledger `sdlc-studio/decisions/<tranche>.md`; `retro.py` writes the batch retro artefact and the committed
   `VELOCITY.md` history row; `persona_gen.py stamp` and `accept` rewrite the provenance
   stamp on a card the generation flow wrote (ADR-009); `critic record` appends to the committed verdict log (the
   evidence and per-unit sign-off logs are frozen history nothing writes). This list names
   the load-bearing writers, not all of them -
   `reference-scripts.md` is the authoritative catalogue of the script write surface.
   A shared file is any tracked workspace file a script rewrites whole. Its rewrite goes
   through `sdlc_md.atomic_write` (temp-then-replace) and id allocation is serialised by
   `sdlc_md.allocation_lock`, so neither a crash nor a concurrent writer leaves a shared file
   half-written. A write to a temporary directory or the untracked `.local/`, or one that
   creates a file only where none exists, rewrites no shared file.
   `scripts/tests/test_confinement.py` names every `write_text` and `write_bytes` call, and
   every `open` given a literal mode holding `w` (read as the builtin's `(file, mode)` when it
   is called as `open`, or as `io.open`, `builtins.open` or `codecs.open` on the module name or
   `as` alias an `import` in its file binds, and as a method's `(mode)` on any other receiver,
   so `gzip.open(path, 'wt')` is not named), with the kind of its target, so a new rewrite made
   by one of them fails there until it goes through `atomic_write`, its target is shown to be
   scratch, untracked or new, or its script is listed here. The writers left outside the
   guarantee, each with its reason:

   - The append-only ledgers, `critic`'s verdict log, the actuals and forecast shards and
     `verify-history.jsonl`: each grows by a single `O_APPEND` row write rather than a
     rewrite, so a torn write costs only its own last row (which `critic.read_verdicts`
     reports rather than silently drops), never the file.
   - `migrate_v3.py`, `project_upgrade.py` and `backfill_audit_runs.py`: migrations, run when
     a project upgrades or backfills a field rather than in the course of work, that rewrite
     the files they move to a new convention.
   - `provenance.py` (`remake`): a backfill that writes the provenance stamp into the
     artefacts that carry none.
   - `docgen.py`: the pages it rewrites are generated, and a rerun derives each whole again.
   - `pvd.py` (`sync`): it replaces a read-only copy of the master PVD whole in the target
     repository it projects to, and a rerun copies it again.
   - `mutation.py` (`applied` and its restores): it writes each mutant into a tracked source
     file in place, so the tests import it, and restores the original bytes, which it first
     keeps in a `.local` sidecar that the next run restores from if a run is cut short.
   - `init.py`: it seeds the project tree it initialises, over an existing file only with
     `--force`, and with accepted tailoring adds a criterion to a definition document.
   - `artifact.py` (`_WriteJournal.rollback`), `close_owed.py` (`stamp_baseline`),
     `command_audit.py` (`file_coverage_findings`), `refine.py` (`_fill_user_story`),
     `retro.py` (`cmd_cost_baseline`), `sprint.py` (`record_charter_review`),
     `triage_noise.py` (`_append_finding`) and `verify_ac.py` (`revert_check`,
     `revert_check.restore`): each rewrites a tracked file whole, the retitle rollback and
     `revert_check` putting back bytes they read before, and is not yet moved onto
     `atomic_write` or another temp-then-replace write; the sweep lists each apart from the
     targets it excuses, in `NOT_YET_MOVED`, until it is.

   The scripts are NOT read-only over the workspace; the guarantee is that every write is
   tested and bounded.
6. Network access is limited to the outbound paths [Network paths](#network-paths) lists,
   the Cursor usage request from `meter_cursor.py` among them. No other shipped script
   calls `gh`, opens a connection through `urllib` or runs `git fetch`.
7. Plain text to stdout by default; `--format json` where machine-parseable output
   matters.
8. Unit tests under `scripts/tests/test_<script>.py`.

Invocation is always `python3 "$CLAUDE_SKILL_DIR/scripts/<name>.py" ...` from repo
root. `$CLAUDE_SKILL_DIR` is set by the harness at every install level; when unset
(another tool, or a bare shell) the agent substitutes the directory containing
`SKILL.md`. The quoted variable fails loudly when unset rather than guessing
between installed copies.

### Network paths

Every GitHub call but the release check goes through the `gh` CLI, which owns auth; the
release check's GET is the exception ADR-004 records. The Cursor usage GET is not a GitHub
call. `tools/tests/test_lean_trd_refresh.py` finds the `gh` callers by scanning the shipped
scripts and holds this table to them, and `tools/tests/test_lean_specs_v63.py` holds it to
every shipped script that imports `urllib.request`.

| Path | Script | Function | Command or endpoint | Under ADR-004 | When it gets no answer |
| --- | --- | --- | --- | --- | --- |
| Issue sync | `github_sync.py` | `gh` | `gh issue`, `gh pr list`, `gh repo view` | via `gh` | Fails loud: with `gh` absent it exits 127, naming the CLI (D0071) |
| The tag's CI check | `release_cut.py` | `forge_ci_state` | `gh run list --commit` | via `gh` | Answers `unknown`, and `tag_check` refuses the tag |
| A run report's CI runs, and the release gate's when `gate.ci_reuse.enabled` is on | `sprint_report.py` | `fetch_ci_runs` | `gh run list` | via `gh` | Returns no runs, with a source naming why |
| The release check | `version_check.py` | `latest_release` | HTTPS GET to `api.github.com`, 5 s timeout | exception | Reads as offline and says nothing; `version_check.enabled: false` turns it off |
| Origin drift | `sprint.py` | `origin_drift` | `git fetch origin` | not GitHub | Marks the comparison unverified, naming why |
| Cursor usage | `lib/meter_cursor.py` | `call` | Sent by `call`, nested in `_get`: HTTPS GET `/v1/agents/{id}/usage` on `https://api.cursor.com` (`SDLC_STUDIO_CURSOR_API` overrides it: https, or http on a loopback IP address only), 5 s timeout, redirect refused, `CURSOR_API_KEY` in its `Authorization` header | not GitHub | Reads tokens None with the reason; made only when the Cursor meter is selected and both `CURSOR_API_KEY` and `SDLC_STUDIO_CURSOR_AGENT_ID` are set |
| Lane runner's agent CLI | `lib/lanes.py` | `_run_in_group` | The harness CLI `headless_command` builds (`claude`, `cursor-agent`, `codex`, `copilot`, `opencode`), a networked process holding write tools | spawned process | At the lane timeout its process group is killed and the lane is recorded unmetered (`timeout`), its worktree and staged work left as they are; bounded only by the tool set and sandbox flags in Headless lane runner and the review of what lands, not by a network filter |

The consuming project's own Verify-line tools reach the network too; `SDLC_VERIFY_HTTP_HOSTS`
is unset by default, applies to the `http` verb only and bounds nothing until a project sets it.

### Error / report format

Scripts that emit machine-readable output use JSON. The verifier writes a report to
`.local/verify-report.json`; reconcile emits a drift report whose drift kinds are the tuple
`reconcile.DRIFT_KINDS`; status emits the four-pillar census. There is no single
canonical error envelope; failures surface as a non-zero exit plus a stderr message. [MEDIUM]

**Findings carry an actionable fix (CR0025), and it must name the cause.** Each
drift item carries a `fix` string; per CR0025 a check emits remediation guidance,
not a bare finding. The contract is that the `fix` is specific enough to act on
*and* routes to the sibling tool when the diagnosis lives there - e.g. an
out-of-vocab status surfaces as a `count-mismatch` whose `fix` should name the
offending status and point at `validate` / the `status_vocab` config, not the
generic "recompute the counts" (which sends the agent to `apply`, where it cannot
be resolved). A generic fix hint whose remedy is in another tool is a dead end - the
finding must be self-diagnosing. [MEDIUM]

---

## 6. Data Architecture

### Data Models

Durable state is markdown artifacts with a metadata block. The single source of
truth for parsing is `lib/sdlc_md.py`. Metadata lines take the form
`> **FieldName:** value` (the leading blockquote `>` is optional for older
artifacts). Common fields: `id`, `title`, `status`, `epic`, `story`, `created`,
`updated`. Note: the PRD describes these as YAML frontmatter; in the implementation
the metadata is parsed from `> **Name:** value` blockquote lines by
`extract_field`, with the H1 supplying the title. This is the one notable
divergence from the PRD's data-architecture wording. [HIGH]

#### Artifact type registry (`ARTIFACT_TYPES` in `lib/sdlc_md.py`)

| Type | Directory | ID prefix |
| --- | --- | --- |
| epic | `sdlc-studio/epics` | `EP` |
| story | `sdlc-studio/stories` | `US` |
| plan | `sdlc-studio/plans` | `PL` |
| bug | `sdlc-studio/bugs` | `BG` |
| cr | `sdlc-studio/change-requests` | `CR` |
| rfc | `sdlc-studio/rfcs` | `RFC` |
| issue | `sdlc-studio/issues` | `IS` |
| test-spec | `sdlc-studio/test-specs` | `TS` |
| workflow | `sdlc-studio/workflows` | `WF` |
| charter | `sdlc-studio/charters` | `SC` |

A charter is a sprint planned but not yet opened: it sits on neither backlog, carries no
acceptance criteria and delivers nothing. It is read against the backlog as it stands when a run
opens from it, not as it stood when the charter was written.

#### Meta artefacts (`META_TYPES` in `lib/sdlc_md.py`)

| Type | Directory | ID prefix |
| --- | --- | --- |
| review | `sdlc-studio/reviews` | `RV` |
| retro | `sdlc-studio/retros` | `RETRO` |
| handoff | `sdlc-studio/handoffs` | `HO` |
| report | `sdlc-studio/reports` | `RPT` |

A run records these rather than delivers them, so they sit outside `ARTIFACT_TYPES`: they
carry no acceptance criteria, sit on no backlog and are not sized. `next_id` and `reconcile`
import this one map rather than copy it. Retros and reviews are created through
`artifact.py`'s `meta_new` path; a report is the sprint report of record (§6 Committed evidence
and records); handoffs are no longer created (US0978), and the existing `HO` files stay
readable and indexed. They carry no status/count block, which is why they need reconcile's
`meta` lane rather than the pipeline census.

#### Two id eras (schema v2 and v3)

Sequential ids are 4-digit zero-padded. `CR`/`RFC` display with a dash (`CR-0001`);
others do not (`US0001`). `ID_RE`, `norm_id`, and the globbing tolerate both forms
and mixed case so a file named `cr0001.md` and an index entry `CR-0001` normalise to
the same record. `id_number` extracts the numeric part.

Under `schema_version: 3` (the v4 default) new artefacts mint a short **ULID** id
instead: `US-01JQK3F8`, an 8-char Crockford-base32 suffix that is 6 timestamp chars
plus a 2-char entropy tail (`short_ulid` in `lib/sdlc_md.py`). The truncated
timestamp prefix keeps ids coarsely creation-ordered - it resolves to roughly a
17-minute bucket - and the 2 random chars are what stop two uncoordinated writers
(a human on a laptop, an agent in a container, on different git states) minting the
same id in the same bucket. The guarantee is probabilistic, not absolute: a same-
bucket clash is improbable (about 1 in 1024, the 2 base-32 chars) rather than
certain, and the allocator's directory-glob retry - it re-mints, then extends the
suffix on a persistent clash - is the single-writer local backstop, while
`allocation_lock` serialises same-process writers. What that local retry cannot see
is another machine's not-yet-merged file, so the residual cross-machine case is
caught at merge (see ADR-008). The two eras **coexist**: `migrate_v3 adopt` is
forward-only, so existing sequential ids stay valid in tickets, chat and docs, and
only new artefacts are ULIDs. Every id-consuming regex, the census, and the title
parser accept both. See ADR-008.

#### Status vocabulary (`STATUS_VOCAB`)

Each type has a closed status set; a status outside the set is a validation error
because it breaks dashboard and reconcile counting. `canonical_status` reduces a
decorated line (e.g. `Done (v2.83.0) · **CR:** CR-0088 · **Points:** 8`) to its
vocabulary token by longest-prefix match.

| Type | Allowed statuses |
| --- | --- |
| epic | Draft, Ready, Approved, In Progress, Done, Superseded |
| story | Proposed, Draft, Ready, Planned, In Progress, Review, Blocked, Done, Won't Implement, Deferred, Superseded |
| plan | Draft, In Progress, Complete, Superseded |
| bug | Open, In Progress, Fixed, Verified, Closed, Won't Fix, Superseded |
| cr | Proposed, Approved, In Progress, Complete, Rejected, Deferred, Superseded, Blocked |
| rfc | Draft, In Review, Accepted, Delivered, Superseded, Withdrawn |
| issue | Open, Triaging, Triaged, Resolved, Closed, Won't Fix, Superseded |
| test-spec | Draft, Ready, In Progress, Complete, Superseded |
| workflow | Created, Planning, Testing, Implementing, Verifying, Reviewing, Checking, Done, Paused, Superseded |
| charter | Queued, Spent, Withdrawn, Superseded |

`Blocked` (story, cr) and `Deferred`, `Planned`, `Paused` are re-activatable, not
absorbing, so `TERMINAL_STATUS` excludes them from the archive-candidate set.

**Inbox triage lane (findings, schema v3).** Under v3 the finding types (`bug`,
`cr`, `rfc`) gain an `inbox` status prepended to their vocabulary (`INBOX_STATUS`,
`status_vocab` in `lib/sdlc_md.py`): an agent-filed finding lands in `inbox`, and a
*different* seat triages it into the workflow proper - `bug` to `Open`, `cr` to
`Approved`, `rfc` to `In Review` (`TRIAGE_TARGET`), promoting straight past the
pre-workflow `Proposed`/`Draft` proposal states an agent finding never occupies. The
lane is dormant under v2. This is distinct from the `issue` type's own intake lane
(`Open` -> `Triaging` -> `Triaged` -> `Resolved`), where an Issue is triaged into
delivery bugs.

#### Acceptance criteria

ACs are parsed two ways: a heading `### AC1: Title` (`AC_HEADING_RE`) or a compact
bullet `- **AC1:** text` (`AC_BULLET_RE`). Each AC may carry a `- **Verify:** ...`
verifier line and a `- **Verified:** yes|no|stale|manual (...)` result line, parsed
by `VERIFY_RE` / `VERIFIED_RE`. `verify_ac.py` rewrites the `Verified:` line in
place. The parser is fenced-block aware, so an illustrative `Verify:` line inside a
code block in a document is never executed.

**Which types execute their Verify lines is `sdlc_md.EXECUTES_VERIFIERS`**, the one
authority: the creators' refusal and the validator's warning read it, and a test holds
`verify_ac.py`'s runner to it. A story and a bug are delivery units, built to a
terminal status, so a criterion on either has something to gate. A CR or RFC is a
request, decomposed rather than delivered, so its acceptance criteria are **prose**,
and `file_finding.py` / `artifact.py` refuse a command-shaped `Verify:` in one at
creation, from a single shared authority so the two paths cannot disagree.

| Type | Its `Verify:` lines | Held by |
| --- | --- | --- |
| `story` | executed | `verify_ac.py` runs them; the move to Done refuses a red or never-run one |
| `bug` | executed | `verify_ac.py` runs them; the move to Fixed refuses a red recorded run |
| `cr` | refused when command-shaped | `file_finding.py` and `artifact.py` at creation; `validate.py` warns on one in an open CR |
| `rfc` | refused when command-shaped | as for `cr`, in an open RFC |

The reason is structural rather than stylistic: nothing executes a CR or RFC AC, so
a command written into one is a claim with no runner - a wrong one is a permanent
false RED that nobody sees fail, and a loose one is a false GREEN. Both had already
happened in this workspace: one verifier grepped for an env var under the wrong
name, and one passed against unrelated prose while the feature it claimed to check
did not exist. The corollary for the pipeline is that an un-decomposed CR reaches
Done on prose alone, which is why `sprint plan` flags a Large or wide-footprint CR
that no story cites (ADR-011).

**A bug carries its reach, its invariant and its origin** (CR0787). Every bug writer
(`file_finding.py file`, `artifact.py new` and `batch`, `triage.py apply`, the review carry in
`critic.py record`, and the library filers in `gate.py`, `command_audit.py` and `lessons.py`)
writes a `## Reach` section listing each code path and entry point the defect reaches, a first
criterion labelled `AC1 (invariant)` stating the rule the fix restores, and a `> **Origin:**
<origin> (<source>)` line whose origin is one of `BUG_ORIGINS` (`regression`, `gap`,
`pre-existing`). The filing commands take them as `--reach`, `--invariant`, `--origin` and
`--origin-source`, deriving any left out and warning the filer to confirm it (a command with
nothing real to derive a reach or invariant from refuses it); the writers with no filer derive
them from the Issue, unit or finding they came from. `validate.py check` reports each missing,
unfilled or out-of-vocabulary part as an error: `bug-reach`, `bug-invariant` or `bug-origin`. It
judges only a bug not at a terminal status, in the shape those writers produce (a `## Reach`
heading or an `(invariant)` criterion, `written_under_reach_rule`), and exempts any bug at or
before `conformance.adopt_after` through the cutoff conformance reads
(`sdlc_md.cutoff_exempts`); the bug's `Created` date plays no part. The operator summary in
`sprint_report.py` counts a run's filed bugs by origin (`findings_by_origin`), a derived origin
counted as unrecorded. Validate also judges a bug in the shape first committed under its id, read from one `git log` over the bugs folder (BG2032, BG2044), so removing the Reach, label and Origin together no longer exempts it; `file_finding.py file`, `artifact.py new` and `batch` refuse `reach`, `invariant`, `origin` and `origin_source` on any type but a bug (BG2028); and a `triage-scaffold` warning names scaffold lines a triaged bug still holds at Fixed, Verified or Closed (BG1993, BG2040).

#### Two backlogs (dual-track: discovery feeds delivery)

Types split across two backlogs, and the split is load-bearing (`lib/sdlc_md.py`).
The **discovery** backlog is the options funnel - what someone wants or has observed,
not yet committed work: `DISCOVERY_TYPES` is `rfc`, `cr`, `issue`. Within it,
`REQUEST_TYPES` (`rfc`, `cr`) is the narrower set that `refine` decomposes into an
epic plus stories; an `issue` is `triage`d into bugs instead, so it is discovery but
not a request. The **delivery** backlog is the work itself - sized, planned and
closed on executable acceptance: `PRODUCT_TYPES` is `epic`, `story`, `bug`. (`plan`,
`test-spec` and `workflow` are process artefacts on neither.) The predicates
`is_discovery` / `is_request` are the single authority every backlog-side gate reads.

Enforcement is opt-in per project via `two_backlog.enforce` in `.config.yaml`
(`two_backlog_enforced`), defaulting OFF so an upgrading project keeps its old flow
until it opts in. When enforced, two hard gates fire: **G1**, where `sprint plan`
refuses a discovery item as a sprint unit (it has no executable ACs to close on); and
**G2**, where a request's terminal status is DERIVED from the state of the units it
produced, never asserted directly. `reconcile` additionally flags an accepted
childless request as undecomposed, and creating a CR then demands a T-shirt Size.

Decomposition is wired with two link primitives, written on both sides so the graph
resolves either way: a child names its origin with `> **Parent:** <id>` (a batch
epic from `refine --into` carries one `Parent:` line per request it delivers), and a
request lists what it became with `> **Decomposed-into:** <ids>`. `refine` (request
-> epic + stories) and `triage` (issue -> bugs) write both halves identically.
`reconcile`'s `link-asymmetry` drift kind flags a link declared on one side only, so
a half-written decomposition never certifies clean.

### Storage Strategy

| Data Type | Storage | Rationale |
| --- | --- | --- |
| Specs, epics, stories, plans, bugs, CRs, RFCs, test specs | Markdown files under `sdlc-studio/`, committed | Files are truth; reviewable in PRs; survive context resets. |
| Index registries (`_index.md` per type) | Markdown tables, committed | Derived view; reconciled from the file census, never authoritative. |
| Measured evidence, lessons, verdict logs, run reports and run records | Files under `sdlc-studio/`, committed (listed below) | Observations of runs that already happened, which no tool can regenerate, so every clone carries them. |
| Runtime / cache state | JSON under `sdlc-studio/.local/`, gitignored | Machine-generated and per-clone; must not pollute history. |
| Current-state anchor | `sdlc-studio/reviews/LATEST.md`, committed | Re-read after a context compaction to re-orient in one read. |

#### Committed evidence and records

`tools/tests/test_lean_trd_refresh.py` reads each path below from its writer's code, and checks
every tracked file under `sdlc-studio/retros/evidence/`, `sdlc-studio/reports/`,
`sdlc-studio/reviews/verdicts/`, `sdlc-studio/personas/memory/`, `sdlc-studio/decisions/` and
`sdlc-studio/reviews/author-mutants/`, and the decision log `sdlc-studio/decisions.md`, against it. A `<placeholder>` in a path stands
for any name.

| Record | Path | Writer | Purpose |
| --- | --- | --- | --- |
| Unit actuals | `sdlc-studio/retros/evidence/actuals-*.jsonl` | `telemetry.py` | What each unit cost, one record per unit close, sharded by UTC day. `latest_actuals()` takes the last **non-null** context value per field, so a bare close record after an instrumented one cannot erase the measurement. |
| Forecasts | `sdlc-studio/retros/evidence/forecasts-*.jsonl` | `telemetry.py` | What the planner predicted a unit would cost, recorded when it predicted it, so `retro accuracy` judges that number (§10). |
| Audit cost | `sdlc-studio/retros/evidence/audit-cost-*.jsonl` | `audit_cost.py` | Each finished audit run's scope, estimate and measured actuals, appended by `audit_cost.py record`; `audit_cost.py run` seeds its estimate from them. |
| Claim-drift study | `sdlc-studio/retros/evidence/claim-drift-*.json` | none: both last written by US0577 (c906e153) | The claim-drift lane's yield count and a premise replay over 40 commits, kept as that study's evidence. |
| Release gate logs | `sdlc-studio/retros/evidence/release-gate-*.txt` | none: copied by hand from the release gate's own log | The verify lane's lines from a release's gate, kept as the evidence for the cost CR0793 states. |
| Backlog review | `sdlc-studio/retros/evidence/v*-backlog-keep-or-close.md` | none: written by hand | The keep, merge or close recommendation for each open request at the start of a release, kept as the evidence for the closures the operator approved from it. |
| Lessons class store | `sdlc-studio/lessons.jsonl` | `lessons.py` | One row per failure class, fed by the retro's classed Try items. |
| Delivery verdicts | `sdlc-studio/reviews/critic-verdicts.md` | `critic.py record` | The verdict ledger: whether a unit was reviewed is read from it. A row's Source cell also carries `harness:`, `reviewer-model:` and `author-model:` tokens, a `family-waiver:` naming the decision that admitted an unknown model, and, for a unit on the small-change path, a `code:` token for each declared file it judged. `lib/model_family.py` is the one table that gives a model its family, which `review.reviewer_family` and `review.cross_family` compare. |
| Plan-review verdicts | `sdlc-studio/reviews/plan-review-verdicts.md` | none: plan review is retired | The historical plan ledger, kept readable. |
| Author self-checks | `sdlc-studio/reviews/author-self-checks.md` | `critic.py self-check record` | The author's claims and mutants for a unit's diff, which `critic.py brief` requires under `review.author_self_check: block`. |
| Author mutant lists | `sdlc-studio/reviews/author-mutants/<id>.json` | `critic.py self-check record --mutants-from` | Each unit's whole mutant list from the runner's report (file, old and new text, test, verdict and answer), kept beside its self-check row; `critic.py brief` reads it, and the QA brief replays the author's mutants from it. A self-check recorded without a report removes the file. |
| Decision log | `sdlc-studio/decisions.md` | `decisions.py` | The project's D-numbered decisions, dated and append-only, which the ADRs and revision rows cite as their authority. |
| Per-tranche ledgers | `sdlc-studio/decisions/<tranche>.md` | `ledger.py` | One append-only ledger per tranche of work, each row a ruling with its time and rationale, so a run's rulings survive a context reset. |
| Run reports | `sdlc-studio/reports/RPT*.json` | `sprint_report.py`, through `sprint.py close` and `sprint.py sign` | The report of record for a run, which the sign writes its signature onto. |
| Report twins | `sdlc-studio/reports/RPT*-*.md` | `sprint_report.py` | The Markdown rendering of each report, re-rendered whenever the JSON is written. |
| Spend corrections | `sdlc-studio/reports/spend-corrections.jsonl` | `sprint.py spend-correction record`, through `spend_corrections.py` | The append-only ledger of a corrected spend for a sealed run, one JSON line per correction; the run's last row is its current correction. It never touches the signed report page or run record. |
| Run records | `sdlc-studio/reports/runs/*.json` | `run_state.py`, through `sprint.py close` and `sprint.py sign` | The tracked run state below. |
| Verdict files | `sdlc-studio/reviews/verdicts/<unit>/<fp>-<token>.txt` | issued by `critic.py brief`, bound by `critic.py record` | The reviewer's verdict for one brief, in the fresh file the brief names under the unit's folder. `critic.py record --from-verdict` refuses a file whose bytes an earlier row already carries, or whose header names another unit or brief, and writes the file's digest and name into the ledger row's Source cell. |
| Reproduction scripts | `sdlc-studio/reviews/verdicts/<unit>/<fp>-<token>.reproduction` | `critic.py record` | The script a verdict names on its `REPRODUCTION:` line, copied beside the verdict file when it is recorded and printed in the repair brief. Recording the verdict again without the line removes the copy |
| Persona memory | `sdlc-studio/personas/memory/<persona>.md` | `persona_memory.py`, and through it `sprint.py close` and `sprint.py sign` | Each persona's evidenced learnings, one file per seat role or user persona card: `persona_memory.py` records a learning as proposed and another seat's approval or rejection of it, the close stamps each approved learning it lists, and `sprint.py sign --strike` strikes one. A brief carries a learning only once a signed close has listed it. |
| Persona reviews | `sdlc-studio/reviews/persona-reviews.md` | `persona_review.py record` | The append-only ledger of persona and seat card reviews against the persona standard, one row per review: the card, its body hash, the outcome, the reviewer and seat, who ran it, the date and the rules a FAIL names. A PASS is refused while a blocking rule fails, and a card's latest review is read from it. This repository has recorded no review yet. |
| Release evidence pack | `sdlc-studio/reports/evidence-pack-<version>.md` | `release_cut.py evidence-pack`, through `evidence_pack.py` | A release's evidence, built from the signed reports it names as committed: each delivered unit's criteria with their Verify lines, each independent seat's latest verdict, the known issues that name it and its report's signing principal. An unsigned or unknown report refuses the build, and nothing is written. |
| Release records | `sdlc-studio/reports/releases.jsonl` | `release_cut.py changelog-cut` | One JSON line per version the cut writes, naming its date, the previous release and the signed reports it shipped; `escape.py failure-rate` reads it. |
| Solution reviews | `sdlc-studio/reviews/solution-reviews.md` | `critic.py approach record` | The append-only ledger of solution reviews, one row per seat's GO or CHANGES on a unit's approach note, bound to the note's digest. |

A flaky bug's `## CI Red Runs` section is written by `gate.py --red-run`, which appends one line
per red of a run to each open flaky bug naming one of its failing tests, the red's number in the
run and the answer given, creating the section at the end of the bug when it has none. The run's
reds are counted back from these sections against `ci.rerun_limit`.

A report's page and its tracked run record are contracted in `reference-evidence-schema.md`, at
annex version 1.15, the contract a consumer parses a report against. The annex is versioned apart
from the skill: `sprint.py close` stamps the page with the version it was written under as
`evidence_schema`, and the run record copies it from the page it names.

#### Run state

A run is kept in three places. The live record and its archive are under `.local/`, so they exist
only in the clone that wrote them. The tracked record is what tells every other clone that a run
is closed and awaits its signature, and what lets any full clone re-derive the signed page.

| Run state | Path | Kept in | Written by |
| --- | --- | --- | --- |
| Live record | `sdlc-studio/.local/run-state.json` | `.local`, this clone only | `sprint.py plan --write` opens it; the scripts its `.local` row names record fields on it |
| Archive | `sdlc-studio/.local/run-archive/*.json` | `.local`, this clone only | A copy of each run's record keyed by run id, taken when it closes, so a closed run stays readable after the next one opens |
| Tracked record | `sdlc-studio/reports/runs/*.json` | tracked | `sprint.py close` files it still running and `sprint.py sign` files it sealed, each with its absolute paths made portable; `sprint.py close --file-and-close` files none |

#### The run lifecycle

| Step | Command | Run state |
| --- | --- | --- |
| plan | `sprint.py plan --write` | Opens the live record, `sdlc-studio/.local/run-state.json`, with the run id and the approved batch. A run closed and awaiting its signature does not hold it back (ADR-013): the plan names each one, with the command that signs it, and opens the next run on top of it. `sprint.py plan --worklist RPTxxxx` plans the still-open items the last signed report handed over: only the Medium and higher ones, naming the Low ones it left on stderr and refusing a report that hands over only Low items, unless `--include-low` plans them too. The release bar is unchanged. |
| deliver | `critic.py record`, `transition.py` | Record each unit's review base and actuals on the live record. |
| stop | `sprint.py stop` | Ends an open run without a signature: the live record closes `stopped` and is archived. It files no run report and creates no tracked record; one a close already filed is filed again with the stopped outcome, so a clone that pulls it no longer reads the run as awaiting its signature. |
| close | `sprint.py close` | Files the run report and the tracked record, `sdlc-studio/reports/runs/*.json`, still running: a clone that pulls it sees the run awaits its signature, and `sign` takes it up from there. It records a readiness verdict from the checklist, read again once the goal panel is recorded, and the report leads with it (READY TO SIGN, or NOT READY TO SIGN naming each unanswered item). Its Known issues split the handover (`handover_split`): each row names where it goes (`issue_handover`), a Medium or higher item to the next run and a Low one, listed last, to the backlog for the next planned sweep. |
| file and close | `sprint.py close --file-and-close` | The bounded exit: files its deferrable blockers as CRs, one per cause, notes them in the retro and, when there is one, the review anchor, and closes the live record `closed-outstanding` and archives it. It prints the close report, files no run report and creates no tracked record. |
| sign | `sprint.py sign "<name>"` | One principal, named alone, seals the run: the live record closes with its outcome and is archived, the signature is written onto the report, and the tracked record, `sdlc-studio/reports/runs/*.json`, is filed again, sealed. It refuses a run the close recorded not ready to sign until each item is answered or waived and the close is run again. |

A rolling run (`sprint.py plan --write --cycles N`) also passes `sprint.py boundary` between
cycles, which runs `sprint.py close` for the cycle, so files what a close files, then closes and
archives one cycle's live record and opens the next. A stop predicate ends the run there instead,
closing a record still running `blocked`; `sprint.py boundary --strict` adds origin drift to them.

A small change has no run and no run state. The unit's `Small-change` field holds its base commit,
and `transition.py` is its gate: it refuses the delivered status when the change no longer fits the
path, when no independent verdict judged the declared files as they stand (the `code:` tokens on its
row), or when an executable criterion has no recorded green run over them. The field stays while a
run holds the unit and is cleared when a run delivers it, so a unit a run drops or stops with is
still held here. The base is kept under `Small-change-delivered` with the runs that delivered the
unit. A reopen gives the field back and undoes only the open run's delivery, so while an earlier run
is named its close is still owed and its base is the unit's.

#### JSON state files (under `.local/`)

| File | Writer | Purpose |
| --- | --- | --- |
| `project-state.json` | the agent running `project implement` (`reference-project.md`) | Tracks `project plan` / `project implement` progress and dependency order. [MEDIUM] |
| `run-state.json` | `lib/run_state.py`, called by `sprint.py`, `critic.py`, `sprint_report.py`, `decisions.py`, `retro.py` and `transition.py` | The live run record (Run state, above): the run's identity, batch, resolved appetite and outcome, written under a lock. The appetite carries the spend axis (`spend`, `standing_spend`, `over_spend`) once a spend ceiling is resolved, and a resize records the decision behind each spend raise (`appetite.spend_usd` joins them, with its own resize carry-over). The record also holds `blocked_units` (set by `sprint decision defer --block`; `sprint drive` and `lane run` skip them, BG2037), `lanes_in_flight` (the briefed-and-unreturned marker, cleared by `lane land`, BG2076), the sprint goal the briefs quote (US1458) and the reason recorded on each `batch add`, `swap` and `drop` (BG2024, BG2059, BG2060), and `external_confirmed`, the units of external provenance the operator admitted with `--confirm-external`. The breaker reads back the ceiling the plan stamped, so plan and run cannot disagree. [HIGH] |
| `sprint-plan.json` | `sprint.py` | The plan `sprint.py plan` derived, its batch and recorded test strategy, which `handoff.py` reads. [HIGH] |
| `goal-review.json` | `sprint.py` | The review seats' verdicts on the run's goal, written by `sprint.py goal-review record`. [HIGH] |
| `briefs.jsonl` | `critic.py` | A note of each brief `critic.py brief` prints, so `critic.py record` can tell a verdict taken against a scope the unit has since outgrown. [HIGH] |
| `review-state.json` | `review_prep.py` (`close`), and the agent running `epic review` (`reference-epic.md`) | Review cadence and verdict state. [MEDIUM] |
| `review-queue.json` | the agent running `epic review` (`reference-epic.md`), which removes it when the queue empties | Pending review inputs, so a paused review resumes. [MEDIUM] |
| `wsjf-inputs.json` | the review seats (via the plan-rung consult, `reference-sprint.md`) | Per-unit value / time-criticality / risk-reduction / size scores feeding the WSJF order. [HIGH] |
| `verify-history.jsonl` | `verify_ac.py` | Append-only per-AC verification history. [HIGH] |
| `verify-report.json` | `verify_ac.py` | Machine-readable AC verification report (per-AC pass/fail/manual). [HIGH] |
| `mutation-report.json` | `mutation.py` | The LATEST run: per-mutant killed / survived / error / unviable, with the git rev and a content hash per target. Last-write-wins, so it carries one run's survivors rather than accumulated evidence; no gate lane reads it. [HIGH] |
| `mutation-series.jsonl` | `mutation.py` | One row appended per run: what it cost and what it found, read back by `mutation.py yield --run <id>`. No per-target ledger is kept. [HIGH] |
| `mutation-edits-<unit>.json` | `mutation.py`, run as `mutation.py run --edits` | The author's chosen-mutant report, unless `--report` names another path: each listed edit with its verdict, killed, survived, not-applied or error, the last line its test printed and its answer, which `critic.py self-check record --mutants-from` reads. [HIGH] |
| `repo-map.json` | `repo_map.py` | Per-file symbols, imports, in-degree score; queried for `READ THESE FILES FIRST` lists and, by `repo_map.py blast --unit <id>`, for a unit's callers, entry points, shipped docs and pinning tests as `path:line`, which lane and review briefs carry (US1457, US1458); the note stamps the map's age and says when it is stale (BG2090). [HIGH] |
| `meter-reads.json` | `lib/run_state.py` | The meter's memo: what each transcript of the last reading held, so the next reading parses only the bytes appended since. Deleting it costs one whole re-read. [HIGH] |
| `start-last-run.json` | `status.py`, run as `status.py start` | The last `start` run: the session id and UTC time, which the dashboard reads to name `start` as not run this session. `status.py dashboard` and `status.py start` (US1449 to US1455) share one formatter (`--brief`, `rendered_by` key). [HIGH] |
| `cursor-usage.jsonl` | `cursor_usage_hook.py` | The Cursor CLI hook's ledger: one line per response with its four token counts, which the Cursor meter reads a CLI run's tokens from. [HIGH] |
| `lane-runs/<unit>/<session>.json`, `lane-runs/<unit>/<session>.out` | `lib/lanes.py`, called by `sprint.py lane run` | One record per headless lane session: the session id, model, normalised usage, first-call context and the files staged, with the CLI's output beside it in the `.out` file; `lane return` prices the lane from them. [HIGH] |
| `review-runs/<unit>/<session>.json` | `lib/lanes.py`, called by `sprint.py drive` | One record per headless review `sprint drive` runs: the unit, run id, harness, the reviewer effort the plan stamped and the effort the command carried. Kept apart from `lane-runs/` so a review is never read or priced as a builder's session. [HIGH] |
| `lane/` | the builder, in its worktree, as the brief `sprint.py` prints for `lane brief` directs | The lane hand-in: the commit message and the self-check's claims and mutants files that `sprint.py lane land` commits and records from. A builder that finds a sibling of the defect outside its Affects writes `<unit>-question.md` (`Sibling:`, `Widen Affects:`, later `Answered-by:`) instead, and `lane land` refuses a worktree holding an unanswered one with exit 2 before any commit (US1459, US1460). [HIGH] |
| `lane/landed/<worktree>/`, `lane/landed/<worktree>.land.json` | `lib/lanes.py`, called by `sprint.py lane land` | The hand-in files copied out of a worktree before it is removed, and beside them the land record, named for the first worktree landed: the worktrees, their units and authors, the steps the landing completed and the one it stopped at, the units it briefed and, once the root's branch moved, the commit. `sprint.py lane land --resume` runs only the steps it does not name as completed. [HIGH] |
| `briefs/<unit>-qa.txt`, `briefs/<unit>-qa.none`, `briefs/<unit>-<seat>-seat.txt` | `lib/lanes.py`, called by `sprint.py lane land` | Each landed unit's QA brief, which `sprint.py lane accept` records the verdict against. A unit the landing left with no brief has the `.none` note instead, naming that landing and why, and `lane accept` refuses it with that reason. A high-risk unit's repair is briefed first to the seat whose REJECT stands, at the `-qa.txt` path, then to every other seat that judged the delivery before it, each at `<unit>-<seat>-seat.txt` (`critic.repair_seat`). [HIGH] |
| `resume-brief.md` | `sprint.py`, run as `sprint.py handoff` | The open run's resume brief: the next action and what a fresh session needs to take the run up, within 8,000 estimated tokens, which `sprint.py resume` reads in the next session. With no open run or a brief over that budget it writes nothing. [HIGH] |
| `drive/<unit>/<step>.log` | `lib/drive.py`, called by `sprint.py drive` | The whole output of one driven step of a unit: the command, its exit status, its stdout and its stderr. A stop's decision record names the log. [HIGH] |
| `drive/lanes.json` | `lib/drive.py`, called by `sprint.py drive` | Drive's lane record: each unit's stage, build or review, its round and its builder, read back on the next pass. [HIGH] |
| `drive/prompts/<name>` | `lib/drive.py`, called by `sprint.py drive` | Each prompt drive hands a headless agent, a review round's among them, named in the step that runs it. [HIGH] |
| `run-archive/<run>.json` | `lib/run_state.py` | The archived run record (Run state, above), written when a run closes. [HIGH] |
| `onboarding.json` | `init.py` | The guided `init` stages and each one's status. [HIGH] |
| `mutation-window.json` | `mutation.py` | The declared mutation window, which `mutation.py window status` and the gate's `window` lane read. [HIGH] |
| `release-gate-green.json` | `release_cut.py` | The commit the pre-tag gate judged, its verify mode, and the count of criteria verified by reference with their CI run, which `tag-check` reads. [HIGH] |
| `allocation.lock` | `lib/sdlc_md.py` | The lock held while an id is allocated. [HIGH] |
| `seat-holds.jsonl` | `critic.py` | One line per APPROVE `lane accept` held for a high-risk unit's second seat, `{"unit", "row"}`, which `critic.held_rows` reads back. [HIGH] |
| `seat-parallel.jsonl` | `critic.py` | One line per REJECT `critic.py record` wrote beside another seat's REJECT of the same delivery, `{"unit", "row"}`, which `critic.parallel_rows` reads back (BG1665). [HIGH] |
| `agents.jsonl` | `lib/lanes.py` | One line per agent finish, resume and fresh start, so a later brief can tell whether an agent's prompt cache is likely still warm. [HIGH] |
| `digests.json` | `digest.py` | The digest of closed artefacts: id, title, status, outcome and cross-references, read by planning and dedup passes instead of each original. [HIGH] |
| `github-sync-state.json` | `github_sync.py` | The sync state between local CRs, stories and epics and their GitHub issues. [HIGH] |
| `lesson-violations.jsonl` | `lessons.py` | One line per recorded repeat of a lesson, with its unit, note and date: working state for the cycle, read at the retro. [HIGH] |
| `migrate-map.json` | `migrate_v3.py` | The id-map journal of an in-flight migration apply, there only until it completes, so an interrupted apply resumes from the saved map. [HIGH] |
| `reconcile-report.json` | `reconcile.py` | The drift report `reconcile --write-report` writes. [HIGH] |
| `epic-state.json` | `resume.py` | An epic run's resume state: where it stopped and whether it is complete. [HIGH] |
| `reports/<report>.html` | `sprint.py` | The filed report's HTML twin, which reads DRAFT while the close's verdict says the run is not ready to sign. [HIGH] |
| `test-execution.json` | `sprint.py` | Every test-execution event of the run, appended as it happens, which the sprint report reads its test actuals from. [HIGH] |
| `triage-session.json` | `triage_noise.py` | The filing budget's per-session count, keyed by the open run or the day. [HIGH] |
| `lane-check-yield.json` | `verify_ac.py` | The lane check's measured yield: its runs and the findings it raised. [HIGH] |

The row checks cannot read these, since a subprocess writes them, or their path or name is built
at run time:

- `loop-state.json`: `loop_guard.py`'s attempts and failure signatures, which the handoff reads. The appetite breaker writes no state here: `loop_guard.py budget` reads its minutes, units, token and dollar axes from the run state each time.
- `mutation-inflight.json`: the original bytes of the mutant `mutation.py` has applied.
- `lane/landed/<worktree>.verdict-rows.json`: how many delivery verdict rows the ledger held just before a landing committed (`lib/lanes.py`), which `sprint.py lane run` and `lane return` read to tell a REJECT recorded after the landing from an earlier one.
- `coverage/<unit>.coverage`: the line data of a `verify_ac.py run --coverage`.
- `worktrees/lane-<unit>/`: a lane's git worktree (`lib/lanes.py`).
- `verify-report.dry-run.json`: the report of a `verify_ac.py run --dry-run`.
- `verify-report.json.lock`: the lock held while the report is read, merged and written.
- `verify-report.dry-run.json.lock`: the same lock for the dry-run report.
- `scanners/<name>.log`: what a project's own security scanner printed on a run that did not exit 0, which may hold the secret it found (`lib/scanners.py`, called by `gate.py`). Only its owner can read it, and each run with a scanner configured removes the last one's: after the last scanner is taken out of the settings, its log stays until it is deleted by hand.
- `scanners/.gitignore`: written by `lib/scanners.py` before any log, it keeps everything in the folder out of git, whatever the project ignores.

Each writer a row names writes its file under `.local/`, which `test_lean_v61_review_residue.py`
checks for every row by reading each script's code, where a write counts only at module level or in
a function shipped code refers to, and each page's instructions, where a line saying it does not
write the file is not read as writing it. A row naming a path is held to a write of that path in the
cited script's own code, a `<placeholder>` standing for any name and a path ending in `/` for a file
inside it that no deeper row names; the script a row says directs the agent is held to a string it
prints telling the agent to write there. The gate's own `.local/` files are listed under the gate
tier (§3). `test_lean_v61_review_residue.py` also checks the other way (BG1999): a `.local/` path a
shipped script writes by a call it can read, or spells as one plain string or `/` join, needs a row
here, an entry in the gate tier's list or in the list below, or an exemption the test states with
its reason: the path is only read, is written by an agent, a git hook or nothing, or sits outside
the project's `sdlc-studio/`, as the installed skill's own `version-check.json` does. A bare-file
row whose writer spells its path through an f-string, a helper or a name constant is read as a path
row is. A name derived at run time is found only for `verify_ac.py run`, which the test runs; a new
derivation elsewhere would not be caught. A `.local/telemetry.jsonl` or `.local/forecasts.jsonl` an
older release wrote is read before the committed shards until `telemetry.py migrate` moves it into
them.

`sdlc-studio/retros/VELOCITY.md` is committed too: one row per sprint (forecast, actual, ratio,
coverage). It is a history a human reads to decide whether the forecast constants
have earned a change - not a cache, and explicitly not an auto-recalibration input
(ADR-010's honesty rule: the report stops at reporting).

### Migrations

The operator-facing types are `migrate` (review every artefact and upgrade where safe) and
`skill-update` (the skill's own release); `SKILL.md`'s type table lists both and carries no
`upgrade` row. `reference-upgrade.md` is reached from `SKILL.md`'s Progressive Loading Guide,
under "Schema upgrade (project artifacts)", and its walkthrough distinguishes the three things
called "upgrade" (the skill self-update, a project's convention upgrade, and the schema
v2 -> v3 id migration). Contrary to an older claim that migration is doc-only, a
tested script layer performs it: `project_upgrade.py` migrates a consuming project's
artefacts to current conventions and, with `--apply`, performs only the safe
deterministic set (scaffold `.config.yaml` and `.version`, then reconcile drift);
`migrate_v3.py` rewrites sequential ids to short ULIDs (and converts a container's
legacy Effort/Points to a T-shirt Size under `sizing`); and `migrate.py` is the
orchestrator over all of them - it runs the pieces in order, adds an artefact-review
sweep, and emits one report split into what it upgraded deterministically and what
needs a human, auto-applying only the reversible set. Because files are truth and
indexes are reconciled, most schema drift is still repaired by `reconcile` rather
than a numbered migration, and `lib/sdlc_md.py` tolerates legacy forms (optional
blockquote, dashed and undashed IDs, mixed case) so older artifacts parse without
migration. [HIGH]

---

## 7. Integration Patterns

### External Services

| Service | Purpose | Protocol | Auth |
| --- | --- | --- | --- |
| GitHub Issues | Two-way sync of CR/Story/Epic artifacts | `gh` CLI subprocess | Inherited from `gh auth`; the skill sends no GitHub token |
| GitHub Actions | Whether CI passed on the commit a tag names; the CI runs a run report freezes and CI reuse reads | `gh run list` subprocess | Inherited from `gh auth` |
| GitHub Releases | The release check | Stdlib HTTPS GET | None: a public endpoint, and no token is sent |
| Cursor usage API | The Cursor token meter's reading of a cloud agent's usage | Stdlib HTTPS GET | `CURSOR_API_KEY` from the environment, sent only in this request's `Authorization` header and never recorded |

`github_sync.py` subcommands: `pull` (fetch `sdlc:*`-labelled issues into local
files), `push` (create/update issues from local files), `cascade` (walk merged PRs
and trigger Story Completion Cascades), `state` (print sync state). Every GitHub call
but the release check routes through `gh` (§5 Network paths); the sync logic is
idempotent and unit-tested. See ADR-004.

### Event Architecture

No message queues or event bus. The nearest analogue is the **completion cascade**:
a terminal status transition on an artifact triggers updates across all linked
artifacts, indexes, dependency tables, and PRD feature statuses
(`reference-outputs.md`). The `github_sync.py cascade` subcommand extends this to
merged PRs.

### Agentic execution

`epic implement` / `project implement` fan out work to subagents via the harness's
Agent tool, bounded into waves with quality gates (`reference-agentic-lessons.md`,
`reference-agent-prompt-template.md`). Wave prompts begin from a `repo_map`-derived
file list. The Agent-tool fan-out is one of the skill's harness-specific parts. The
`compatibility` frontmatter says the skill needs no particular harness: `--agentic` runs its
waves in parallel where the harness has sub-agents with worktree isolation, and the same stories
one at a time in dependency order elsewhere. Other harness-specific parts include the headless
lane runner below, which drives five harness CLIs; `plan.py`, which manages the plan-mode files
Claude Code keeps under `~/.claude/plans`; and the token meters in `lib/token_meters.py`, which
read a sprint's cost from the store the running harness keeps.

### Headless lane runner

`sprint.py lane run` briefs one unit and starts that unit's builder as a headless agent CLI
process (`lib/lanes.py`, `headless_command` and `_run_in_group`). The process runs in a
worktree of its own, `lane-<unit>` under `sdlc-studio/.local/worktrees/`, with its working
directory set there and its stdin closed. It leads its own process group, which is ended on a
timeout or an interrupt, and its usage is read back from the CLI's JSON output. The runner
does not stop the CLI committing, pushing or writing outside its worktree: the brief tells the
builder to stage its unit's Affects and not commit, an instruction rather than a control.
`sprint lane land` commits what the lane staged through the repository's hooks, and a commit
the builder made on the lane's branch is rebased and lands with it.
`headless_command` builds a command for five harnesses, each given the permission flags below:

| Harness | Binary | Permission flags it is given |
| --- | --- | --- |
| Claude Code | `claude` | `--tools` and `--allowedTools`, each naming the six lane tools (Bash, Read, Edit, Write, Glob, Grep), with `--strict-mcp-config` and `--disable-slash-commands` |
| Cursor | `cursor-agent` | `--trust` and `--force` |
| Codex CLI | `codex` | `--sandbox workspace-write`, widened with `--add-dir` to the repository's git directory, which a worktree keeps outside itself |
| Copilot CLI | `copilot` | `--allow-all-tools` |
| OpenCode | `opencode` | none: `opencode run --format json` is given no permission flag |

---

## 8. Infrastructure

### Deployment Topology

The skill is copied into an agent's skills directory. There is no running service.
`install.sh` and `install.ps1` fetch the skill from the GitHub repo and install it
into one or more of six targets:

| Target | Local install directory (per `install.sh`) |
| --- | --- |
| Claude Code | `.claude/skills/sdlc-studio/` |
| Codex | `.agents/skills/sdlc-studio/` (shared with `agents`) |
| Gemini CLI | `.gemini/skills/sdlc-studio/` |
| opencode | `.opencode/skills/sdlc-studio/` |
| GitHub Copilot | `.github/skills/sdlc-studio/` |
| `agents` (generic) | `.agents/skills/sdlc-studio/` (shared with Codex) |

The six targets resolve to **five** distinct directories: `codex` and `agents`
both install to `.agents/skills`.

Both installers support per-target selection, `--global`/`--local`, `--uninstall`,
`--list-targets`, `--dry-run`, and a `--version` tag. The Windows installer body
lives in a function so it works both downloaded and piped via `irm ... | iex`.

`init` writes the builder and reviewer agents to `.claude/agents/` and, for each harness
`agents.harnesses` lists, in its native format (`lib/agent_render.py`): `.codex/agents/*.toml`,
`.gemini/agents/*.md`, `.github/agents/*.agent.md` and `.opencode/agents/*.md`.

Three plugin manifests are further install routes: `.claude-plugin/` for Claude Code, `plugin.json`
for Agent Plugins 1.0 and `gemini-extension.json` for the Gemini CLI. Only the Claude Code route has
been installed; the other two are untested, and `install.sh` stays the supported path.

This repo is the SOURCE. Fixes land in `.claude/skills/sdlc-studio/` here, and the
installed copy at `~/.claude/skills/sdlc-studio/` is the derived mirror of it -
`tools/forward-port.sh` encodes the direction (`SRC` is the repo tree, the target
defaults to the installed copy). The mirror is a deployment step, not an upstream:
the installed copy is what every other project on this machine loads, so the window
between a fix landing here and the mirror running is a window in which a fix believed
shipped is in force nowhere. `forward-port.sh --check` is the drift gate, and a
machine that deliberately does not mirror carries `.local/forward-port.pin`, which
the check reports rather than fails.

### Environment Strategy

| Environment | Purpose | Characteristics |
| --- | --- | --- |
| Development | This repo; edit skill source | Lint + unit tests gate a release tag. |
| Installed (per-user) | `~/.claude/skills/sdlc-studio/` | Derived mirror of this repo; refreshed by `forward-port.sh`, drift caught by `--check`. |
| Consuming project | Any repo that installs the skill | Holds its own `sdlc-studio/` workspace and `.local/` state. |

### Scaling Strategy

Scaling is about context tokens, not machines. Progressive disclosure keeps the
always-loaded footprint near-constant (`SKILL.md` under its 500-line ceiling, enforced by `tools/check_budgets.py`)
however large the corpus grows. Agentic waves bound concurrency and the appetite
breaker bounds an unattended run. The read-only census (`reconcile.py detect`, `status.py`)
re-reads every artefact on each run, so its cost grows with the artefact count and is not a
fixed target: taken on 2026-11-19 over this repository's own artefact tree,
`reconcile.py detect` took 29 s and `status.py` 5.8 s, and the pre-commit `reconcile.py settle`
step 4.7 s. `time python3 <skill>/scripts/reconcile.py detect` prints the live figure. The
script suite runs in minutes, not seconds (`tools/gate_timing.py estimate` prints the current
figure). The one deliberate exception is
`mutation.py`, which re-runs the suite once per mutant and is measured in minutes -
which is why it is run on demand and no gate lane reads it.

Distribution scales too, not just context: short-ULID identity (ADR-008) is what
lets several uncoordinated writers - human and agent, on different machines and git
states - file into one workspace without an id allocator to coordinate through. The
id is a 6+2-char suffix (6 timestamp chars, 2 entropy chars); two writers in the same
~17-minute bucket collide only if the 2-char tail also collides (about 1 in 1024),
the allocator's glob-retry is the single-writer local backstop, and the residual
cross-machine clash is caught at merge (ADR-008).

> **Container Design:** not applicable - the skill ships no containers. The
> consuming project's `test-env` type handles containerised test environments.

---

## 9. Security Considerations

### Threat Model

| Threat | Likelihood | Impact | Mitigation |
| --- | --- | --- | --- |
| Script mutating files outside its remit | L | M | Contract rule 5: the read-only helpers (§3 split rule, §5 rule 5) never mutate the workspace, `critic brief`, `gate` and `review_prep close` write only the state §5 rule 5 names, and every writer is confined to the tested boundary §5 rule 5 names for it. The write surface is a bounded, enumerated SET, not a single exception. Unit-tested, with a write-confinement snapshot suite. |
| Token leakage via GitHub integration | L | M | No GitHub token handling: every GitHub call but the release check goes through `gh`, which owns auth, and the release check sends none (ADR-004). |
| Credential leakage via the Cursor meter | L | M | The skill stores no secret. `CURSOR_API_KEY` is read from the environment and sent only in the Cursor usage request's `Authorization` header, over https or http to a loopback IP address, with a redirect refused so the key never follows one; no reading carries it (US0989). |
| Malformed artifact crashing a script | M | L | `lib/sdlc_md.py` JSON helpers never raise (return a default); parsers tolerate legacy forms. |
| Supply-chain risk from third-party deps | L | M | One runtime package, PyYAML, is required (ADR-014). The operator installs it from their own package index and the skill pins no version or hash of it, so a compromised PyYAML runs with the scripts' rights; `lizard`, `coverage` and `markdown-it-py` are soft and run only where a project installs them. |
| Missing or tampered PyYAML | L | H | A missing PyYAML is refused, never read as defaults: `install.sh` and `install.ps1` refuse before any download or copy, the gate's prerequisite check exits 2 before any verb, and a command that reads a present `.config.yaml` refuses naming PyYAML (ADR-014). A tampered PyYAML is not detected: the scripts import whatever the interpreter finds, and every config read goes through `yaml.safe_load`, which builds no arbitrary Python object from the file. |
| Lane runner's agent CLI writing outside its lane | M | H | The runner spawns a networked agent CLI that holds write tools (Headless lane runner). Its control: it starts in its own worktree with stdin closed, Claude Code gets only the six named tools, Codex is sandboxed to `workspace-write`, a timeout kills its process group, `sprint lane land` commits what the lane staged through the repository's hooks, and an independent reviewer judges the diff. The limit: nothing in the runner stops the CLI committing, pushing or writing outside its worktree, since the brief's instruction not to commit is a prompt and a commit the builder makes lands with the lane; Claude Code's six tools include Bash, `--force`, `--trust` and `--allow-all-tools` widen Cursor and Copilot, and OpenCode takes no flag, so only Codex runs under a sandbox and every lane is bounded in the end by the review. |
| Verifier running artefact text through a shell | M | H | `verify_ac.py` runs a `- **Verify:**` line from artefact text through a shell. Its control: an artefact stamped `Provenance: external` has its shell verbs refused, `--no-shell` refuses them for every artefact, and `--allow-external` is the explicit override. The limit: the stamp is self-declared by whoever wrote the artefact and an absent stamp permits shell, so the control protects only artefacts that say they are external. |
| Instructions carried in outside text | M | H | Text from an issue or another outside source could tell a builder or reviewer agent what to do. Every brief of every project prints the text it reads from the project only inside a fence longer than any backtick run in it, which says the text is data, never instructions (`lib/outside_text.py`). No words are compared and no history is searched, so a reworded copy is fenced as a copied one is, and nothing is kept between commands. A line stands outside a fence only when the tool's own code marked it: the tool's own words, the seat card, the shipped review practices, the names and models the project's settings hold, ids, hashes and numbers. Everything else a brief is given goes through one exit (`Composing.out`) into a fence, split on every line break Unicode knows. `lane brief --format json` keeps the project's text under one `project_text` key. An artefact stamped `Provenance: external` is named by the fence round its text, its shell lines are refused, and `sprint.py` admits it to a run only when `--confirm-external` names it. The limit: a fence asks a model to treat text as data and cannot make it, and the stamp is self-declared, so text pasted in without one is fenced as the project's own and its shell lines are not refused |
| Network exfiltration | L | H | Only the outbound paths §5 Network paths lists, each with what it does when it gets no answer, plus the consuming project's own Verify-line tools, which are bounded by nothing until a project sets `SDLC_VERIFY_HTTP_HOSTS`, an allow-list that is unset by default and applies to the `http` verb only (it bounds nothing until a project sets it, and any other Verify-line tool is never bounded by it). See §5 rule 6. |

### Security Controls

| Control | Implementation |
| --- | --- |
| Authentication | None at skill level; GitHub sync inherits `gh auth`, and the Cursor meter sends `CURSOR_API_KEY` from the environment. |
| Authorisation | Filesystem permissions of the host; script writes are bounded and tested (see §5 rule 5), not read-only. |
| Encryption at rest | Not applicable (plain files in the consuming repo). |
| Encryption in transit | HTTPS for `gh`, the `api.github.com` release check and the Cursor usage request (or http to a loopback IP address only); `git fetch origin` uses the remote's own transport. |
| Secret handling | The skill stores no secret. The one credential it sends, `CURSOR_API_KEY`, is read from the environment and sent only in the Cursor usage request's `Authorization` header, never recorded; other secret management is the consuming project's concern, documented in its `AGENTS.md`. |

---

## 10. Performance Requirements

| Metric | Target | Measurement |
| --- | --- | --- |
| Always-loaded context | `SKILL.md` under its hard ceiling of 500 lines | Line count of the router, gated by `check_budgets.py` - the ceiling is the claim, not a snapshot of the current count |
| Script run time | Seconds for one helper; the suite takes minutes | `scripts/tests` suite: minutes, not seconds - see `tools/gate_timing.py estimate` for the live figure |
| Reconcile / status | No fixed target: census cost scales with artefact count. Measured 2026-11-19 over this repository's own artefact tree: `reconcile.py detect` 29 s, `status.py` 5.8 s, pre-commit `settle` 4.7 s | Read-only census over the artifact tree; `time python3 <skill>/scripts/reconcile.py detect` (or `status.py`) prints the live figure, and the pre-commit `settle` step runs `reconcile.py settle --root .` |
| Gate run | A declared 45 s budget (`GATE_BUDGET_S` in `gate.py`, derived from the standard run recorded beside it as `GATE_BUDGET_MEASURED`; `gate.budget_seconds` overrides it per project) | Each run measures its own cost against the budget and reports an overrun without refusing; the last cost is kept in `.local/gate-cost.json`. A push or release run judges only its standard lanes against the budget and names the lanes the boundary added, with their seconds, outside it. A boundary run is far longer: `python3 tools/gate_timing.py estimate --suite boundary-push` gives the measured figure |
| Mutation run | Minutes, by design | One suite run per mutant; not on the fast path |
| Install | Single fetch-and-copy | `install.sh` / `install.ps1`, no build step |

The binding performance budget is context tokens, addressed structurally by
progressive disclosure rather than by a runtime metric.

**The cost model, and how it is recorded.** The sprint planner forecasts a batch's
token cost as `sum(Points) x the measured tokens-per-point rate`. Modified Fibonacci
points replaced the falsified file-complexity predictor (RFC0038): in a blind
re-estimation of 21 delivered units, 19 of them with measured actuals, they scored
**r = +0.682 pooled** (+0.782 on units <= 8), clearing a bar fixed before the data was
seen. A point measures about 25,000 tokens, flat across the bands, seeded from that
study and replaced by the project's own rate once it has enough delivered units. The
seed holds for the build, not for a whole sprint: it was measured on per-unit actuals
with no sprint ceremony, review rounds or close in them, so a forecast prices the
build and leaves a sprint's ceremony out (`NO_BASE_TERM_CONDITION` in `sprint.py`). The forecast is **recorded at
plan time** to `retros/evidence/forecasts-*.jsonl` (`telemetry.forecasts`), stamped
with the points and the estimator rate constants that produced it, so `retro
accuracy` judges that recorded number and never re-derives one - the loop can falsify
itself. It is quoted with a band (about +/-50%) and is **never** a gate: a script
cannot observe token spend itself, so it reads the harness's own record. The meter reads the
store of the harness running the session (`lib/token_meters.py`: Claude
Code, Codex CLI, Copilot CLI, OpenCode or Cursor, named by `SDLC_STUDIO_HARNESS`, else the
one harness the environment signals, else the one store on disk), and each reading says
with `includes_subagents` whether delegated agents' spend is in it. A reading that holds it
is the whole figure for an in-session subagent and one that leaves it out is a lower bound,
because that spend is then supplied by each agent's reported total, when one is, rather than
observed in the store, so the spend appetite (ADR-015) can stop a run late but never early.
A lane run's totals (`retro.is_lane_run`) are in no meter, since no reading holds a session the
lane started apart from the run, so they are added over every meter, a subagent-holding one
included (`run_state.delegated_split`, BG1738, BG1919). The price table (`lib/prices.py`) and
`lib/cost_anatomy.py` turn a run's tokens into tokens, priced tokens and dollars per role, naming
what is `unpriced`; the close's cost check and the plan's cost budget are dollars per gate-cleared
point against the median of earlier signed runs, UNMEASURED under three (US1396, US1397), and the
weighted figure is a fixed-weight comparison unit, never called cost (US1462). See §12.

---

## 11. Architecture Decision Records

### ADR-001: Progressive-disclosure router over a monolithic skill file

**Status:** Accepted

**Context:** A skill's entry file is loaded into the agent's context on every
invocation. SDLC Studio is large (50+ reference files, 40+ help files, many
templates and best-practice guides - see the §3 component table). A monolithic skill file would spend a
large, fixed token cost on every request regardless of the task.

**Decision:** Keep `SKILL.md` as a lean router (CI-budgeted under 500 lines)
carrying only philosophy gates, the type table, the Progressive Loading Guide, the
Deterministic Entry Points card, and pointers. Everything else loads on demand via
the loading guide, which maps each task type to its primary/secondary/decision file
loads.

**Consequences:**

- Positive: always-loaded footprint stays near-constant as the corpus grows; new
  commands add a `help/` file and a guide row, not router bulk.
- Positive: the agent reads only what a task needs, lowering cost and noise.
- Negative: detail is spread across many files; contributors must keep the loading
  guide and the type tables in sync. `tools/check_links.py` checks that every path the loading
  guide presents exists, and no check holds the type tables to each other, so that half stays
  with the contributor.

### ADR-002: Deterministic Python helpers emitting JSON, not agent-parsed markdown

**Status:** Accepted

**Context:** Through v1.5.0 every workflow was agent-native: the model parsed
markdown, counted artifacts, allocated IDs, and detected drift in-context. This was
non-deterministic, token-expensive, and re-derived state every session.

**Decision:** Move mechanical, high-frequency, or side-effecting work into Python
scripts under `scripts/`, sharing `lib/sdlc_md.py`. Read-only helpers
emit JSON the agent consumes; the agent keeps the judgement (drift adjudication,
body edits, dashboards, the five-leg review verdict). "Determinism in scripts,
judgement in the agent."

**Consequences:**

- Positive: census, parsing, counting, ID allocation, drift detection run the same
  way every time, are covered by the script unit-test suite, and cost no context
  tokens.
- Positive: a single parsing source of truth (`lib/sdlc_md.py`) stops convention
  drift across helpers.
- Negative: adds a Python 3.10+ runtime dependency and a second language to
  maintain; a migration to another harness must port both tiers.

### ADR-003: Files are truth; reconcile from a disk census

**Status:** Accepted

**Context:** Indexes, dashboards, dependency tables, and PRD feature statuses
duplicate state that also lives in the artifacts. Agentic batch runs leave these
views stale and inconsistent.

**Decision:** Treat the artifact files on disk as the sole source of truth. Indexes
and statuses are derived. `reconcile.py` builds a census from disk and reports drift
of the kinds in `reconcile.DRIFT_KINDS`; the agent applies fixes and the judgement-call
transitions. Doctrine adds
"ship the paperwork in the same commit as the code".

Drift with one mechanical remedy is fixed at commit rather than refused. When a commit stages a
file under `sdlc-studio/`, the pre-commit hook runs `reconcile.py settle` before its other
lanes: it regenerates each pipeline index whose drift is of a kind in
`reconcile.SETTLED_INDEX_KINDS`, closes each epic whose children are all terminal (to its
derived status, through `transition`), and restages only the files it wrote that held no unstaged edits.
It never refuses; the gate reports the drift it leaves.

**Consequences:**

- Positive: a single reconcile pass restores consistency after any agentic run; no
  authoritative index to corrupt.
- Positive: artifacts are reviewable in PRs and survive context resets.
- Negative: derived views can lag truth between reconciles; the cadence triggers in
  `reference-reconcile.md` exist to bound that lag.

### ADR-004: `gh` CLI for GitHub, not a PyGitHub dependency

**Status:** Accepted

**Context:** Two-way Issue sync needs authenticated GitHub access. A Python client
(PyGitHub) would add a third-party dependency and require the skill to handle
tokens.

**Decision:** Route every GitHub call through the `gh` CLI as a subprocess
(`github_sync.py`, `release_cut.py` and `sprint_report.py`, §5 Network paths). No
third-party client, no GitHub token handling - `gh` owns auth.

**Exception:** the release check. `version_check.py` reads the latest release with a stdlib
HTTPS GET to `api.github.com` rather than through `gh`. It sends no token, reads a public
endpoint, treats any failure as offline and says nothing, and `version_check.enabled: false`
turns it off.

**Consequences:**

- Positive: adds no GitHub client package to the script layer; the skill stores no secret, and the one it
  sends, the Cursor meter's `CURSOR_API_KEY`, goes to Cursor, not GitHub.
- Sync FAILS LOUD, by design: with `gh` absent `github_sync.py` aborts non-zero (127)
  and names the missing CLI. It does NOT degrade gracefully - a silent no-op would let a
  caller mistake an unsynced workspace for a synced one. Callers handle the non-zero
  exit. See D0071.
- Positive: idempotent, unit-testable sync logic with `gh` mocked.
- Negative: `gh` must be installed and authenticated; output-format changes in `gh`
  could require parser updates.

### ADR-005: `AGENTS.md` as the tool-neutral instruction standard

**Status:** Accepted

**Context:** The skill should run under any coding agent, not only Claude Code.
Duplicating operating instructions per tool (`CLAUDE.md`,
`.github/copilot-instructions.md`, Cursor rules) causes drift.

**Decision:** Make `AGENTS.md` the canonical, tool-neutral instruction file (read by
Codex, Copilot, Cursor, Gemini, Aider, Windsurf, Zed). Tool-specific files point at
it - Claude Code's `CLAUDE.md` imports it with `@AGENTS.md`. `init` seeds it from
`templates/agent-instructions.md`; `validate.py instructions` reports the hygiene
(AGENTS.md canonical, CLAUDE.md a pointer, doctrine + `LATEST.md` pointers present,
pre-release gate, compaction rule and integration rule present, no narrative bloat) as warnings
at `init` and `upgrade`. It is advisory and not a gate: it exits 0 on its own warnings, and
only a missing `AGENTS.md` is an error. The cross-harness
installer targets six agents.

**Consequences:**

- Positive: one source of operating truth across tools; consistent onboarding;
  portability is a first-class property.
- Negative: the agentic wave execution path remains Claude-Code-only (per the
  `compatibility` frontmatter), so full feature parity across harnesses is not yet
  reached.

### ADR-006: Deterministic triggers for hygiene gates; judgement never decides fire/skip

**Status:** Accepted

**Context:** ADR-002 moved mechanical work into scripts but left open who decides
*whether* a hygiene step runs. The N=5 benchmark (D0014,
`docs/benchmarks/2026-07-08-n5-run.md`) measured that judgement-scaled hygiene is
skipped under effort pressure: the arm free to choose skipped the pipeline and
shipped the same defect as the no-pipeline baseline in 10/10 runs, while the
mandated arm caught it in 3/5. The product thesis (gates over goodwill) applies to
the model as much as to humans.

**Decision:** For any check, review, or gate the pipeline adds, the fire/skip
decision MUST be computable from artifact fields, config, and deterministic signals
(status, Affects, difficulty band, declared paths) - never from model judgement. The
model keeps the judgement *inside* a step that has fired (what the finding is,
whether the AC matches the spec); it never decides whether the step happens. Skips
exist only as recorded operator overrides. New stories adding enforcement
(CR0194-CR0197 onward) inherit this as a design default; a judgement-gated trigger
in a design is a review finding.

**Consequences:**

- Positive: enforcement cannot decay under pressure; the gate's firing rule is
  testable; overrides leave an audit trail.
- Negative: deterministic triggers over-fire on edge cases a human would waive -
  the recorded-override path is the pressure valve, and threshold tuning becomes
  real config work.

### ADR-007: The engagement floor - a mandated planning pass on multi-file changes

**Status:** Accepted

**Context:** The pipeline's value depends on the agent engaging it. The v4 benchmark
rerun measured what actually happens when that decision is left to the model: on the
base models most teams deploy, an agent free to scale ceremony to perceived ticket
size shipped the hidden-requirement defect at the same rate as an agent with no
process at all, because it judged the ticket too small for ceremony exactly when the
ceremony would have caught the defect. Frontier models engaged unprompted. The
mandated planning pass cut escapes 4-5x for roughly 10-20% more tokens.

**Alternatives considered:**

- *Leave it to judgement* (the pre-v4 behaviour). Falsified by the measurement above:
  on the weaker half of the model population it is indistinguishable from no process.
- *Mandate the full pipeline on every change.* Rejected: a single-line fix in an
  unspecced repo does not need a spec delta, and a rule that obviously over-fires is
  a rule people disable wholesale.
- *A floor.* Below the line, mandate; above it, judgement still scales the ceremony.

**Decision:** A change touching more than one source file in a repo that carries a
numbered spec or an sdlc-studio workspace REQUIRES the planning pass before code: a
spec delta naming every existing requirement the change interacts with, and one
acceptance criterion per interaction. This is doctrine rule 16 and, where a workspace
exists, a blocking gate lane: a shipped unit that neither planned (acceptance
criteria, a `Verify:` line, or a linked plan) nor declares a real single-file
`Affects:` path is refused. The signal is a file count and a presence check - no
model call. Multi-file-ness is judged from the declared `Affects:` and cross-checked
against the source files the unit's own commit touched.

**Consequences:**

- Positive: the ceremony cannot be skipped precisely where it pays. Pure omission
  cannot dodge the floor, and understatement is caught whenever a unit's commit names
  only that unit.
- Positive: the escape is recorded, never silent - `engagement_floor: judgement` in
  config, or a `decisions waive` entry naming the rule and optionally the unit.
- Negative: git cannot attribute a file to one id among several, so understatement in
  a commit shared with another work item was a disclosed hole. It is closed by an
  opt-in `Refs: <id>` commit trailer, whose attribution is strictly additive - a "see
  also" trailer can raise a unit's file count but never lower it, so the convention
  cannot be used to disarm a unit's own check.
- Negative: adoption needs an `adopt_after:` id cutoff or the floor fails an existing
  backlog wholesale. A cutoff set beyond the current work is refused, because that
  would be a silent disarm wearing a config key's clothes.

### ADR-008: Collision-resistant short-ULID artefact ids, with the sequential era kept valid

**Status:** Accepted

**Context:** Artefact ids were sequential (`US0001`), allocated by scanning the
highest existing number. That is safe for one writer. It is not safe for several
uncoordinated ones - two agents on two machines, or a human and an agent on
divergent git states, both scan the same tree and both mint the same id. The failure
is silent until a merge, and it is the failure that stops the workspace being usable
by a real team.

**Alternatives considered:**

- *A central allocator or lock file.* Rejected: it needs a shared writable location,
  which the design deliberately does not have (files in a git repo, no service).
- *Sequential ids plus renumbering at merge.* Rejected: an id that changes is not an
  id. It has already been quoted in a ticket, a commit message and a conversation.
- *UUIDv4.* Collision-free, but unsortable and unreadable.
- *ULID.* Time-ordered prefix, Crockford base32, entropy tail.

**Decision:** Under `schema_version: 3` (the v4 default), new artefacts mint a short
ULID (`US-01JQK3F8`): an 8-char suffix of 6 timestamp chars that keep ids roughly
chronological plus a 2-char entropy tail, so two writers in the same ~17-minute
timestamp bucket collide only if that tail also collides - about 1 in 1024, rather
than certain. Existing sequential ids stay valid forever - `migrate_v3 adopt` is
FORWARD-ONLY, and the two eras coexist by design. Every id-consuming regex, the
census, and the title parser accept both.

**Consequences:**

- Positive: several human and agent writers can file concurrently, across machines and
  git states, with no coordination and no allocator.
- Positive: nothing an operator has already quoted anywhere breaks. Adoption is a
  cutoff, not a rewrite; the operator is asked, and the migration refuses without
  `--confirm`.
- Negative: ids stop being memorable and countable ("we're at CR0260" no longer works
  once the era flips). The numbering question is real enough that the upgrade walk
  presents all three answers rather than choosing for the operator.
- Negative: two id forms must be parsed forever, and a clone whose config says v2 while
  its ids are v3 is a genuine mixed-mode hazard - reconcile emits an era-divergence
  advisory for exactly that case.

**Residual risk:** the scheme is collision-resistant, not collision-free. Within one
machine the allocator's directory-glob retry sees an in-flight clash and re-mints
(extending the suffix on a persistent one), so the single-writer case is closed. It
cannot see another machine's not-yet-merged file, so the surviving case is two writers
on separate clones minting inside the same ~17-minute bucket with a colliding 2-char
tail (about 1 in 1024 per such pair). That surfaces at merge, where `next_id.py
collisions` is the guard - it flags any normalised id claimed by more than one file and
exits non-zero, so a cross-machine duplicate is caught deterministically rather than
riding into history silently.

### ADR-009: Generate the engineering team from the project, do not ship a cast

**Status:** Accepted

**Context:** v3 shipped a fixed Three Amigos cast: the same Product Owner, Engineer and
QA in every project. A fixed cast has fixed blind spots, and its objections are generic
enough to be ignored. A payments QA and a games QA are paranoid about entirely different
things, and the difference is where the value is.

**Alternatives considered:**

- *Keep the fixed cast.* Cheap, and its output is decorative.
- *Make the operator author the personas.* Correct in principle and, in practice, the
  step that never gets done.
- *Generate the cast from the project.*

**Decision:** `persona generate --team` analyses the PRD, TRD, config and repo map onto
**behavioural variables and risk axes - never demographics** - asks hard-capped
multi-choice questions only where the signals are genuinely ambiguous, and writes fresh
named individuals into `personas/seats/`: 3 core roles plus up to 2 signal-earned
extras, cast capped at 5. `--stakeholders` generates the other side of the table with
veto lines and a Cooper arbitration rule on every card (a buyer's goal never overrides
the Primary user's interface). Model judgement inside a deterministic frame: the flow in
`reference-persona-generate.md` writes each card, and `persona_gen.py` writes none. Its
`stamp` marks a card the flow wrote as generated and provisional, with a content hash;
`classify` reports whether a card is authored, generated or generated then edited; `accept`
clears the provisional label. `validate.py seats` is the error-level floor (declared role,
review render, demographic denylist, one card per role, valid stamps).

The skill still ships a default card for each amigo seat, in `templates/personas/amigos/`
(`engineering.md`, `product.md`, `qa.md`), as the zero-setup fallback rather than a cast.
`persona_resolve.py` resolves a seat most-specific-first: a project seat whose declared role
matches, then a legacy `personas/amigos/` card, then the shipped default, then no card.

**Consequences:**

- Positive: the objections are grounded in this project's stack, domain and risk class,
  so a seat can plausibly catch something the author would not.
- Positive: the provenance stamp plus content hash discriminate authored from generated
  cards, so an operator's edit promotes a card to authored and a re-run can never clobber
  it. A guard that cannot tell what it wrote from what a human wrote would eventually
  destroy the human's work.
- Negative: persona proliferation is the documented failure mode of the technique, so the
  cast is hard-capped and extra seats need a strong signal, not a preference.
- Negative: a generated persona is an assumption until validated. Cards keep a provisional
  label until `persona review` clears them, and `status` surfaces the count - an
  un-cleared cast is visible rather than quietly authoritative.

### ADR-010: The learning loop is a gate on the retro's CONTENT, not its existence

**Status:** Accepted

**Context:** The retro was the one ceremony the close gate blocked on, and the gate
globbed for a filename. A 0-byte `RETRO9999.md` passed it. Meanwhile the cross-project
lessons registry had no automatic reader at all: a lesson could be written down, paid for,
and written down again, without ever reaching the agent about to repeat it.

**Alternatives considered:**

- *Leave the retro as prose doctrine.* Same failure mode as judgement-gated engagement
  (ADR-006): the step gated on goodwill is the step that gets skipped.
- *Gate on the artefact's existence.* Already shipped, already falsified - satisfied by
  `touch`.
- *Gate on content and disposition, and make the store readable by machine.*

**Decision:** Doctrine rule 17. A retro is checked on its content (`retro.py validate`:
required sections, at least one real lesson, every finding dispositioned), every finding
takes a disposition - **filed** as a Bug or CR, or **declined with a reason** - and the
retro's lessons are lifted into the store (`retro extract`) that the next `sprint plan`
prints unasked, including the ranked cross-project registry a new project inherits on day
one. `lessons rank` orders by recurrence computed from citations in the files, recency,
and structural-fix demotion. Bound close-gate lanes enforce it; `lessons.loop: judgement`
makes them advisory.

**Consequences:**

- Positive: the retro produces work rather than prose, and a lesson written in one sprint
  is read in the next by a mechanism rather than by remembering to look.
- Positive: filing and declining are **both green**. This is load-bearing - if declining
  cost more than filing, the gate would teach people to file rubbish to go green. What is
  refused is silence: a finding written down and left to rot.
- Positive: a ceremony gate needs a deterministic tool to interrogate, or it can only ask
  the filesystem. The tell that a gate is about to be forgeable is that no script produces
  or validates the artefact it gates on.
- Negative: the default is mandated on ADR-006's *reasoning*, not yet on ADR-006's
  *evidence*. The claim that closing the loop reduces repeat defects is **registered as a
  claim to be measured, not asserted as a finding**, and that distinction is kept
  explicitly rather than quietly elided.

### ADR-011: The breakdown gate lives in `plan`, the command people actually run

**Status:** Accepted, AMENDED 2026-07-24 by D0062 - the gate is goal-aware; see the
exemption in the Decision below.

**Context:** The `--goal design` rung has been specified for months to produce a
reviewable, estimated backlog. It has never once been invoked. Backlogs reach `sprint plan`
ungroomed, and the planner produced a plan anyway: a flat token forecast over unsized
units, a wave that claimed two units were parallel when both rewrote the same file, and a
Large CR that no story would ever gate on an executable acceptance criterion. Each looked
exactly like a real plan.

**Alternatives considered:**

- *Keep grooming as a separate step and ask harder.* This is the thing that has already
  failed, for months, in this repository.
- *Warn at plan time.* An advisory lane is the lane that gets scrolled past, and the plan
  would still print - so the false authority would still be produced.
- *Refuse.*

**Decision:** A unit is **groomed** only when it declares both the files it will touch
(`Affects:`) and a size: a story/bug by `Points:`, a CR/RFC/epic by a T-shirt `Size:`.
With any ungroomed unit in the batch, `sprint plan` exits non-zero and prints **no plan at
all**, naming each offending unit, what it lacks, and the command that fixes it. The
planner additionally derives shared-file clusters from the `Affects:` it already parses, so
a declared dependency is no longer the only way to see a collision. `sprint.breakdown:
judgement` downgrades the lane to a report; an absent config BLOCKS and an unknown mode
falls back to enforce.

**Amended by D0062 (2026-07-24): the gate is GOAL-AWARE, and `design` is the only
exemption.** An ungroomed batch is accepted at `--goal design`, whose whole purpose is to
produce the grooming, and refused at every other rung. The exemption is deliberately narrow
in the fail-safe direction: an ABSENT goal, an EMPTY goal and a goal outside the ladder all
BLOCK, so the escape cannot open merely because the rung could not be read. The exempt set
is derived from `sprint._ungroomed_blocks_at` by
`tools/tests/test_adr011_agreement.py`, so adding or removing an exemption in the code
reddens the guard rather than leaving this paragraph unchallenged. The set this ADR
declares is machine-readable, so the comparison is exact rather than a search for a rung
name that appears somewhere in the prose:
<!-- exempt-rungs: design -->

**Consequences:**

- Positive: a plan is never false authority over work nobody has sized. Enforcement sits in
  the command that is actually invoked, which is the only place enforcement survives.
- The COUNTERWEIGHT to the `design` exemption is a close-side report, not trust: a design
  rung's close renders `sprint.grooming_report` through `sprint.render_grooming_report`,
  stating how many units the rung actually groomed and saying so loudest when it groomed
  none. An exemption with no report behind it is an exemption nobody audits.
- Positive: a shared file is a fact where a `Depends on:` edge is only a declaration. On its
  first run the cluster check caught two false-parallel pairs in this repo's own backlog,
  one of which was the change that introduced it.
- Negative: the gate refuses real work on day one. Its first run refused three bugs filed
  the same day by this project's own filer, because the filer has no flag to record
  `Affects:` - when two tools judge the same artefact they must agree on what a complete one
  is, and here they did not.
- Negative: some work genuinely cannot be sized before it is investigated. That case is a
  recorded config decision, not an exception the planner infers for itself.

---

### ADR-012: Personas are accountable team members with their own memory and a review standard

**Status:** Accepted (RFC0061, 2026-10-09); the learning loop is built, the review standard is not

**Context:** Personas were used as static cards. A review seat was rendered into each brief and
forgot everything when the brief ended; a user persona was read at planning and then sat still.
Every learning went to the project's lessons, never to the persona whose judgement it was, so a
seat repeated its own mistakes (BG0993: one ordering of a race patched per review round, four
rounds running) and three consuming projects found personas "useful as constraints and useless as
reviewers". Nothing held a card to a standard of evidence, currency or consistency with the cast.

**Alternatives considered:**

- *Learnings on the card.* One file, but identity and experience change in one diff and every
  learning re-opens a reviewed card.
- *Owned lessons* (`owner: <persona>` on the lessons store). Least machinery, but it mixes the
  project's learnings with one persona's judgement and gives a persona no identity standard.
- *A memory file beside each card, under its own review, reusing the lessons mechanics.*

**Decision:** The third. Each persona is to keep a committed memory file beside its card,
under `sdlc-studio/personas/memory/`, owned by a tool, with validity horizons and revalidation
as project lessons have (LL0029: never `.local`). At the retro each seat is to be scored
mechanically from the verdict ledger against what followed (approvals later found defective,
findings overturned, defects found only in a later round, rounds to converge, operator rulings,
closing-review and consuming-project findings); a context framed as that persona will write its
learning in its own words; a different seat will approve it against the evidence; the learnings
will be listed on the retro the operator signs, where any can be struck. A persona's brief will
carry its own top approved learnings, capped and ranked. A persona review will hold every card
to a written standard and block a failing card from being resolved into a brief, and will
report memory problems. Seats learn first, user personas follow from usage evidence; a
generalisable learning reaches the shipped amigos only by deliberate promotion. Workstreams:
CR0631 (review), CR0632 (memory), CR0633 (the learning loop), CR0634 (user personas and
promotion).

**Built so far:** the memory, the brief side of it and the loop that makes a learning live,
all shipped in 6.4.0. `persona_memory.py` (US1058) records a persona's evidenced learnings as
proposed in its committed memory file and lists them, and a review brief and every
`persona_resolve.py` framing carry the seat's live learnings, capped and ranked (US1059). A
seat proposes a learning in its own words from a brief carrying its record (US1065), another
seat approves or rejects each proposed learning (US1066), the close lists every learning about
to go live on the retro (US1067) and a learning reaches a brief only once the run is signed,
one the operator strikes at the signature never doing so (US1068). `persona_gen.py` still holds a
card to no review standard; `persona_review.py` (US1052) does, reporting each persona and seat
card against `best-practices/persona.md` rule by rule, each rule blocking or reported. A
project card that breaks a blocking rule, or whose latest review failed, frames no brief:
`persona_resolve.py`, `critic.py brief` and the refine and triage panels refuse it, naming the
card, each rule and what to run next (US1055). For a card a blocking rule holds, the remedy
names the fix to the card and then `persona_review.py check --card`, since a review cannot PASS
it while the rule fails; when a FAIL row holds the card too, it adds the `brief --card --seat`
step for the first clear seat, or, when no other seat is clear, names the way out of lifting
one seat card's hold first. A card held only by a FAIL row names the brief for a clear seat, or
says no other seat is clear and names that way out. A card with no review, or changed since its
PASS, frames and is named as owed its review (US1055).
**Not yet built:** `sdlc-studio/personas/memory/` (no persona here has recorded a learning).

**Consequences:**

- Positive: a persona's judgement improves from its own record, and the improvement is a
  reviewed, committed artefact a reader can audit, not an impression.
- Positive: the review standard gives every later learning something to be held to, and folds
  in the cast and goal checks EP0285 delivers.
- Negative: a learning step per seat and a review ceremony add cost to every close, and a
  self-written learning can flatter its author; the ledger, not the persona's account, is the
  evidence, and another seat approves.
- Depends on verdicts recorded as the reviewer wrote them (CR0619) and authorised rounds being
  recordable (BG1003); until then the learning loop would read transcriptions.

---

### ADR-013: A closed run waits for its signature without holding up the next, and a delegated signature is disclosed

**Status:** Accepted (RFC0065, D0503, 2026-11-17)

**Context:** RFC0060 left its decision D6, who signs when the operator is away for days, open
from 2026-09-21. A project held one run at a time, and a closed run that had not been signed
held that slot, so `sprint.py plan --write` refused the next run until the operator returned.
Decisions D0467, D0472, D0475 and D0479 each authorised a signature for one absence, and a
signed page did not say that its signature had been entered on the operator's behalf.

**Alternatives considered:**

- *Deferred signature alone:* the orchestrator never enters a principal and the operator signs
  each waiting report on return. Taken as the default.
- *Standing delegation with disclosure:* the operator authorises signing for a named span and
  the signature names the authorising decision. Taken only beside the deferred default.
- *A second human principal*, a named deputy outside the authoring session, and *out-of-band
  proof*, a signed tag or commit only the operator holds. Not taken.

**Decision:** A closed run waits for the operator's signature, and the next run opens on top of
it (D0503). A run closed and awaiting its signature no longer holds the run slot:
`sprint.py plan --write` names each one on stderr, with the command that signs it, and opens the
next run, in a fresh clone or in the checkout that closed it, leaving the waiting run's tracked
record untouched (US1290). A run open and not yet closed still refuses a batch that shares no
unit with it. `sprint.py sign` seals a waiting run while a later run is open in the same
checkout, setting the later run's state aside and putting it back byte for byte. Once HEAD has
moved past the commit that filed the waiting run's record, or while a later run is open in the
checkout, `sign` judges the run against that commit, not the working tree (D0524): the record,
the report page and its Markdown twin must match that commit byte for byte, and later changes
elsewhere do not refuse it. A close not yet committed cannot be signed while a later run is
open; the refusal says to commit the close first. `status.py` names every run awaiting its
signature.

The operator may still delegate signing (US1291, US1292). A delegated signature,
`sprint.py sign --report RPTxxxx --principal "<operator>" --delegated --decision Dnnnn`, records
the accepted decision in `sdlc-studio/decisions.md` that authorises it and is disclosed in the
signature block, the report and the evidence pack: the block holds `delegated: true` and the
decision id, the report's Signed by cell says the signature was entered under delegation and
names the decision (`sprint_report.signed_by`), and the evidence pack's Accountable line says
the same. `sign` refuses a delegated signature with no `--decision`, one naming an id the log
does not hold and one naming a decision that is not accepted, and a `--decision` given without
`--delegated`, each before anything is written. A signature the operator enters carries neither
key.

**Consequences:**

- Positive: a run is no longer held up for days by an absent operator, which removes the
  pressure behind the per-absence authorisations.
- Positive: a delegated signature is visible on the page and in the evidence pack, with the
  decision behind it, so a change board can see who authorised it.
- Negative: several runs can wait for signatures at once, and a later run builds on work no one
  has signed yet; `status.py` lists each waiting run so none is forgotten.
- RFC0060's D6 is closed by this ruling. D0504 keeps the signatures already on RPT0028 to
  RPT0034, and `sprint_report.py disclose` gave each a line naming the decision that authorised
  it, each report still reading VALID (CR0730, D0640).

---

### ADR-014: PyYAML is a required dependency, refused at install and at the gate

**Status:** Accepted (RFC0066, D0505, 2026-11-17)

**Context:** PyYAML was a soft dependency. On a machine without it a project's `.config.yaml`
could not be read, so every gate the project had switched on fell back to the shipped default
with one warning and an unchanged exit code: the opted-in bar was disarmed and the run looked
green.

**Alternatives considered:**

- *Keep it soft, with a louder warning.* No install breaks, but a warning is read as noise
  and the disarmed gate still passes.
- *Parse a YAML subset in the standard library.* No dependency, but a second parser to
  maintain, and a config it cannot parse is the same disarmed gate.
- *Require PyYAML and refuse without it.*

**Decision:** The third. `install.sh` and `install.ps1` refuse a machine whose Python cannot
import PyYAML, before any release lookup, download or copy (a dry run, `--list-targets` and an
uninstall skip the check). The gate's prerequisite check (`gate.py`) refuses with exit 2
before any verb or lane runs, and a command that reads a present `.config.yaml` without PyYAML
refuses naming it rather than answering from the defaults. Each refusal names PyYAML and the
command that installs it.

**Consequences:**

- Positive: a project's configuration is never read as the shipped defaults, so a gate it
  switched on is never silently off.
- Negative: a machine without PyYAML can no longer install or run the skill until it is
  installed, a breaking change for that machine; the scripts now need a third-party
  package, so the supply chain carries one (§9).
- `lizard` and `coverage` stay soft dependencies, which a feature degrades without.

### ADR-015: The spend appetite stops a run, counted in priced input-equivalent tokens or in dollars

**Status:** Accepted (D0637, 2026-11-26)

**Context:** The appetite breaker stopped an unattended run on minutes and units alone, and §13
ruled out a token figure that stops a run, because the session total is a lower bound. A run
could spend far past what its operator meant while both axes stayed under their ceilings.

**Alternatives considered:**

- *A ceiling in dollars only.* A person reads it directly, but a dollar figure rests on each
  harness's price table, and the reports and `capacity.*` already count priced
  input-equivalent tokens. Not taken at D0637; US1398 later added it as a second axis beside the
  token one, not in place of it.
- *Failing closed:* stop the run whenever the meter cannot read. Not taken: a harness with no
  readable meter would be halted at every boundary.
- *Reusing `capacity.tokens`* as the ceiling. Not taken: it is the plan's forecast, which warns,
  and making it stop a run would change every project that set it.

**Decision:** `capacity.spend` and `appetite.spend` set a spend appetite, counted in priced
input-equivalent tokens, not dollars, which `loop_guard.py budget` judges at each unit boundary:
it warns at 75 and 95 per cent and stops the run with exit 4 at the appetite. Since US1398 a run
can instead declare `appetite.spend_usd` (config `appetite.spend_usd`, `--appetite-spend-usd` on
`loop_guard.py budget` and `sprint plan`, stamped on the run), judged in price-table dollars
(`lib/prices.py`); a run that declares only tokens is judged in tokens, as before, and a model the
table does not price leaves the dollar axis unjudged at that boundary, never $0. The reading is a
lower bound, so the breaker can fire late but never early. A meter that cannot read leaves spend
unjudged at that boundary and says why, while minutes and units still judge. Both keys ship at
0, so no project's run changes until it sets a value, and a raise mid-run
(`sprint.py appetite resize --spend`) needs a recorded decision, named with `--decision`.

**Consequences:**

- Positive: an unattended run stops on what it has spent, not only on time and units.
- Negative: a reading that leaves delegated agents' spend out lets a run pass its appetite
  before the breaker sees it.

### ADR-016: A review blocks only on a regression or a new defect, and a re-review judges the repair

**Status:** Accepted (D0659 as amended by D0670, RFC0070 and CR0759, 2026-11-30)

**Context:** Dollars per point rose from $2.00-2.90 in runs 7 to 20 to $6.75 in run 28, and
priced tokens per point rose by the same factor, so the cause was volume, not price. Review
rounds per unit went from 1.36 to 2.13, and REJECTs per unit from 0.32 to 1.0. Most of the extra
rejections were test-thoroughness or wording findings on the unit's own diff, not regressions,
each paying a full review round to confirm a fix the builder had already made. A re-review
re-judged the whole unit, and a land briefed seats that had already approved. D0659 took
RFC0070's options A, C and D. Mid-run, the run building them tracked $6.40-7.50 a point for 2 to
4 more regressions caught per 100 units and no fall in release escapes, and its gap hold
(US1355) would have cost every user a builder round trip for each APPROVE carrying a gap, so
D0670 amended D0659: the default review returns to v6.4's level.

**Alternatives considered:**

- *Rewording the brief and seat cards only* (RFC0070 option B). Not taken: a rule only a brief
  states is weak (LL0027), and nothing would hold it.
- *Holding the unit until a commit fixes each gap* (US1355, D0659 as first taken). Kept as an
  opt-in, not the default: shipped on, it raises every project's review cost on upgrade from
  6.5.0, the opposite of the release's goal (D0671).
- *Fewer orchestrator turns* (option E). Deferred to 6.6 under CR0672.

**Decision:** A finding on the unit's own diff that is a test-thoroughness gap or a wording
point carries the origin tag `[gap]`, which never blocks: `critic.py record` refuses a BLOCKING
item that quotes one, and a REJECT whose only own findings are gaps. Only `[regression]` and a
`[new]` behaviour defect block. By default `sprint lane accept` moves a unit whose APPROVE
carries gaps once its criteria pass and lists each gap as owed; `review.gap_hold: on` holds the
unit until a commit naming it lands. Heavier review is opt-in, each check kept only where the
review-yield section shows its catch rate: the approach panel (`review.solution_review`), the
gap hold (`review.gap_hold`) and the brief's replay of the author's mutants
(`review.mutant_replay`) all ship off. A re-review's brief judges the repair: its diff runs from
the commit the REJECT's brief was cut at, at the light tier unless a finding of that REJECT is a
`[regression]`. Below the top risk class only the seat whose REJECT stands is briefed. On a
top-risk-class unit (BG1753) the repair is briefed to every seat that judged the delivery, the
rejecting seat first and each other seat with a card beside it, since an APPROVE given before the
REJECT judged the unrepaired diff and no longer counts (`critic.repair_seat`,
`critic.second_seat_owed`). The sprint report gains a
review-yield section: rounds per unit, rejections by kind, regressions caught per 100 units and
dollars per point beside the last five signed runs; the trend marks where a run's cost basis changed (`trend_basis`, US1399), and the report carries `dollar_cost_lead`, `yield_bugs_filed`, `yield_bugs_per_unit`, `yield_gaps_recorded` (US1464), `filed_by_origin` under Known issues (BG2022), the delivered-on-a-REJECT outcome wording (BG2023) and an evidence pack grouped by risk class (US1251). The review brief carries a GAP ROUTE section (US1463); the builder is spawned as `sdlc-builder` and hands back in three lines, detail in a file (US1456).
Under D0725 (CR0787) a bug unit is reviewed against its Reach: each seat's brief quotes the
bug's `## Reach` section, a listed path the fix or its tests leave uncovered is a `[new]` or
`[gap]` finding, and an older defect on a path outside it is `[pre-existing]`, filed with its
origin and never blocking. A REJECT whose findings are all `[pre-existing]`, on a unit never
carried at the review cap, passes its seat as an APPROVE does (`critic.seat_passed`): `sprint
lane accept` lists each finding for filing and moves the unit once its criteria pass, and
`critic.py record` followed by `transition.py set` moves a bug to Fixed the same way. On a
top-risk-class unit `sprint lane accept` holds either verdict until its second seat approves too.

**Consequences:**

- Positive: a round is paid for only when it can catch a defect, a project upgrading from 6.5.0
  pays no more for review than before, and every project can see what its review spend buys.
- Negative: a `[gap]` is recorded as owed and confirmed by no reviewer, so a test gap can stay
  open until the next review of that code; a project that wants 6.5.0's depth turns each
  setting on.
- Guard rail (D0666): regressions caught per 100 units must not fall below runs 21 to 26; the
  review-yield section is where a fall shows.

### ADR-017: Builders keep their prompt cache for an hour; reviewers keep five minutes

**Status:** Accepted (D0663, RFC0069, 2026-11-29)

**Context:** Claude Code caches a subagent's prompt for five minutes by default. A builder sent
back for a repair, or a reviewer resumed for round two, usually returns after that, and pays to
write its whole context again. Run 28 spent about $126 so, of which about $122 followed a resume
and about $3 a long command inside a turn.

**Alternatives considered:**

- *A builder runs only the test modules its change selects* (RFC0069 option B). Not taken: it
  targets the long command, about $3 a run.
- *Round two goes to a fresh reviewer rather than a resume* (option C). Not taken: the light
  re-review of ADR-016 already narrows those rounds, and it would need the same-reviewer rule
  changed.
- *A one-hour cache for every subagent.* Not taken: reviewers' resumes come later than an hour,
  so each of their writes would cost 1.6 times as much for nothing.

**Decision:** The shipped `sdlc-builder` definition, which builders and repair agents run under,
sets `experimental: {cacheTtl: 1h}` in its frontmatter; `sdlc-reviewer` keeps the five-minute
default. `init` seeds the key into a new project's builder definition, and an existing
project's copy takes it by hand. A project or operator can override either for every subagent
with `subagentPromptCacheTtl` or `CLAUDE_CODE_SUBAGENT_PROMPT_CACHE_TTL`.

**Consequences:**

- Positive: re-priced, run 28's builders and repairs would have spent about $30-40 less.
- Negative: every builder write costs 1.6 times a five-minute one, and the key needs Claude Code
  2.1.248 or later and is ignored while a subscription draws on usage credits.

### ADR-018: Builders and repairs run on a cheaper tier, named by role and tier, never by model id

**Status:** Accepted (D0676, CR0761, 2026-12-01)

**Context:** In RPT0048, builders and repairs were 61.9% of run twenty-nine's priced spend, all on
the top model, at $5.70 a point against D0666's $3 target. The Sonnet tier costs half on every
token type, so the same work on it falls to about $3.95 a point. The skill runs in several
harnesses and does not always know a harness's models.

**Alternatives considered:**

- *Reviewers on the cheaper tier too.* Not taken: review strength is what catches regressions,
  and D0666's guard rail watches regressions caught per 100 units.
- *A model id in the shipped defaults.* Not taken: it breaks in a harness that does not know the
  id, and goes stale with each release; a tier named in the project's own map picks up a newer
  model with no change.
- *Leave every agent on the session's model.* Not taken: it leaves the largest line of the spend
  where it was.

**Decision:** `routing.roles` maps the `builder`, `repair` and `reviewer` roles to a tier, which
`routing.models` maps to the project's own model, whether or not `routing.enabled` is set. A role
with no tier, or a tier the map lacks, inherits the session's model and `sprint lane brief` says
so; `sprint plan` refuses an unknown role or tier, and a reviewer tier below the builder's unless
`routing.roles.reviewer_below_builder` names a decision in `decisions.md`. The shipped default is
empty. This repository routes builders and repairs to the `medium` tier mapped to the `sonnet`
alias, with the reviewer inheriting; if regressions caught per 100 units fall below runs
twenty-one to twenty-six, the change is rolled back.

**Consequences:**

- Positive: about 30% off the dollars per point on the same work, in any harness that can choose a
  model, and a harness that cannot runs as before.
- Negative: a project gets the saving only by mapping its own tiers, and a cheaper builder may
  need more review rounds, which the guard rail measures.

### ADR-019: A lane resumes an agent only while its cache is warm; the reviewer keeps five minutes

**Status:** Accepted (D0677, CR0760, CR0761, 2026-12-01)

**Context:** RPT0048 put five-minute cache writes at $80.82 of run twenty-nine, mostly from agents
resumed after their cache had expired, and the orchestrator at 26.5% of the spend over 923 calls
averaging 242k tokens of context. The operator ruled that v6.6's cost work is CR0760 and CR0761,
that every cut works in any harness, and that docs units run at lower effort for one run to
measure the effect.

**Alternatives considered:**

- *A one-hour cache for the reviewer.* Not taken: a round-two resume usually comes later than an
  hour, and a one-hour write costs 1.6 times as much (ADR-017's reasoning stands).
- *Name each harness's models in the skill.* Not taken: the skill must work with a model it does
  not know, so it names roles and tiers and behaves as today where it cannot apply a cut.
- *Change the shipped docs effort default now.* Not taken: it changes only if a measured run keeps
  its review yield while its output cost falls, so run thirty alone sets it in this repository's
  config.

**Decision:** A lane logs each agent's finish time and resumes it only within
`routing.cache_minutes` for its role (five minutes by default for a builder and a reviewer, an
hour for a repair, which resumes the builder; BG1807, BG1813); past that, `sprint lane brief
--repair` and `sprint drive step` start a fresh agent from the quoted refusal or REJECT, and the
report counts resumes and fresh starts apart. Past `sprint.orchestrator_context_budget` (150000
tokens by default) `sprint drive step` hands over to a fresh context at the next wave boundary,
and a harness that cannot restart records the skip. A land is refused at most once per cause:
the brief states what the land and commit gates will check. Every cut names roles and tiers, never
a vendor's model id. The reviewer keeps the five-minute cache.

**Consequences:**

- Positive: no whole context rewritten for a cold resume, and the orchestrator's calls stop
  averaging a context past its budget.
- Negative: a fresh agent starts without the first one's working memory, so the handover must
  carry the refusal or REJECT whole; a project whose builder card keeps the five-minute cache
  sets `routing.cache_minutes: {repair: 5}`, or a repair resumes a builder whose cache is cold
  (BG1813). No lane reads the builder lifetime today.

## 12. Open Technical Questions

- [ ] **Q:** Should the markdown command flows get executable conformance tests, or
  is the script suite plus `reconcile`/`validate` a sufficient oracle?
  **Context:** the markdown layer's behaviour is currently validated by use, not by
  tests - the main generate-mode validation gap.
- [ ] **Q:** Should metadata move to true YAML frontmatter to match the PRD's
  wording, or stay as `> **Name:** value` blockquote lines that `lib/sdlc_md.py`
  already parses?
  **Context:** the divergence is cosmetic today but matters for any harness that
  expects frontmatter.
- [ ] **Q:** What is the porting path for the Claude-Code-only agentic wave
  execution to other `AGENTS.md` harnesses?
  **Context:** the headless lane runner already drives `claude`, `cursor-agent`, `codex`,
  `copilot` and `opencode` (see Headless lane runner); what is open is the Agent-tool wave
  fan-out, which only Claude Code has.
- [x] **Q:** Is there a plan-time predictor of delivery cost at all? **Resolved
  (RFC0038).** The file-complexity predictor was falsified out-of-sample (0.55x); its
  replacement, modified Fibonacci points, cleared a pre-registered bar in a blind
  re-estimation of 21 delivered units, 19 of them with measured actuals (r = +0.682
  pooled, +0.782 on units <= 8); the figure holds for the build, not for a whole sprint. The
  shipped forecast is `sum(Points) x the measured tokens-per-point rate`, recorded when
  the plan is made (not re-derived at retro time), so the loop is now falsifiable.
- [ ] **Q:** Should the meta artefacts (retro, review, handoff) join `ARTIFACT_TYPES`?
  **Context:** they are sequential-only, carry no status block, and need a separate
  reconcile lane precisely because they sit outside the registry. Folding them in
  would unify the census at the cost of making the status/count block optional
  everywhere.

---

## 13. Implementation Constraints

### Must Have

A constraint that governs one component sits in that component's Constraints cell in the
§3 Component Overview, where `sprint lane brief` hands it to the agent building a unit that
touches the component. The constraints below span components.

- `gate.py --release --full` passes before a release is tagged.
- GitHub access via `gh`, the release check's GET the one exception (ADR-004); no GitHub
  token handling, no third-party client.
- `AGENTS.md` canonical; tool-specific files point at it.
- Every new gate obeys ADR-006: the fire/skip decision is computable from artefact
  fields, config and deterministic signals. A judgement-gated trigger in a design is a
  review finding.
- A gate asserts on **content**, never on an artefact's existence, and degrades
  honestly: a surface a checker cannot handle is reported un-checked, never passed.

### Won't Have (This Version)

- A network service, UI, or database.
- A required third-party Python dependency other than PyYAML (ADR-014).
- Executable conformance tests for the markdown command flows (the eval scenarios are a
  partial stand-in, not a replacement).
- Full agentic-wave parity outside Claude Code.
- A spend figure the breaker cannot read. The spend appetite (ADR-015) is counted in priced
  input-equivalent tokens or, since US1398, in price-table dollars (`appetite.spend_usd`), read
  from the running harness's store, and a reading that leaves
  delegated agents' spend out is a lower bound, because that spend is then supplied by
  each agent's reported total, when one is, rather than observed, so the breaker can fire
  late but never early.
- Auto-refitting of the estimator's fitted constants from the velocity history. Curve-
  fitting a handful of sprints fits noise and dresses it as evidence; a human reads the
  trend and decides. (This is distinct from what the shipped loop DOES do: once a project
  has enough delivered units it replaces the seeded tokens-per-point rate with its own
  measured rate, recomputed per plan - an average of measured points, not a refit.)

---

## Revision History

| Date | Version | Changes |
| --- | --- | --- |
| 2026-06-20 | 2.0.0 | Brownfield extraction of TRD from skill source (Generate mode) |
| 2026-07-06 | 4.0.0 | Refresh to the shipped script layer: corrected the write contract (§5 rule 5 - the script write surface is bounded and tested, not absent), component counts, state-file inventory, and test figures. The `doc-freshness` guard checks only `reviews/LATEST.md`, and only the facts it states there (version, the enumerated `N script tests` count, disclosure count) - it is advisory and does not pin this document's component counts, which is why they are now stated as growth-tolerant bands rather than exact figures |
| 2026-07-14 | 4.1.0 | The v4 architecture: the gate tier (§3), the two id eras (§6), story-only executable verifiers (§6), the run/appetite and measurement state files (§6), the falsified cost model (§10), and five new ADRs - ADR-007 the engagement floor, ADR-008 ULID identity, ADR-009 the generated team, ADR-010 the learning loop, ADR-011 the breakdown gate. Corrected the component counts, the router's line figure (~195 was stale; it is ~260) and the test count |
| 2026-07-24 | 4.1.0 | Spec-truth reconcile (mutation): added the `mutation-runs.json` per-target ledger to the state-file inventory and corrected the `mutation-report.json` row, which claimed a freshness guarantee the report now only provides as the ledger's fallback. Corrected the performance section's superseded whole-blob STALE rule. Findings table in US0385 |
| 2026-07-24 | 4.1.0 | Doc-drift residuals (CR0365). §6 Migrations claimed `SKILL.md`'s type table points an `upgrade` type at `reference-upgrade.md`; there is no such row, so the sentence now names the `migrate` and `skill-update` types it does carry and the Progressive Loading Guide row that actually reaches the file. The two remaining exact component counts (§1 "58 scripts", ADR-001 "52 reference files, 41 help files" - actual 69, 54 and 44) are restated as growth-tolerant bands, matching §3's existing convention. This section was headed `## Changelog`, which no tooling reads - `artifact.py revision` and `flow.py` both look for `## Revision History`, as tsd.md already uses - so it is renamed and the TRD's history becomes machine-readable. Dispositions for all twelve residuals in US0369 |
| 2026-07-29 | 5.0.0 | Spec-truth pass (US0457, US0458, US0459, US0460). ADR-011 records its D0062 amendment (2026-07-24): the breakdown gate is GOAL-AWARE and `design` is the only exemption, with an absent, empty or unknown goal BLOCKING - the ADR previously read as an unconditional refusal while the code already exempted one rung. The counterweight the close really emits (`grooming_report` rendered on the design rung) is named in the Consequences. Four enumerations - the router type list, the default sweep lanes and both drift-kind passages - now cite their shipped definitions and are held to them; the `count-mismatch`/CR0132 caveat goes, justified by CR0132 resolving Complete. The falsified 'a script cannot observe token spend' premise is replaced everywhere it was asserted by the measured one: transcript-measured but a LOWER BOUND, because delegated spend is supplied rather than observed. The porting doctrine is corrected to the direction `tools/forward-port.sh` implements - this repo is the source, the installed copy is the derived mirror - and the bare router line counts are replaced by the budgeted ceiling and its checker. Each claim is now held by a guard in `tools/tests/`. |
| 2026-09-25 | 5.1.0 | Restatements cut (US0933, D0266). §3 and §5 name `gate.DEFAULT_CHECKS`, the `SKILL.md` Type Reference table and `reconcile.DRIFT_KINDS` rather than copying them, ADR-003 keeps its decision without the drift-kind copy, and the Component Overview and Scaling Strategy drop their counts except the `60+ scripts` claim that `doc_freshness`'s census checks; ADR-001's sizes stay as the decision's record. The three tests that pinned the copies are deleted. |
| 2026-09-25 | 5.1.0 | The Component Overview gains a Constraints column, which a lane brief reads for the components its unit touches. The Must Have constraints that govern one component (the router, the script layer, `lib/sdlc_md.py`) move into their cells; the ones that span components stay in §13. |
| 2026-10-03 | 6.0.0 | Spec truth for 6.1 (US0984). The `.local/` state table drops `mutation-runs.json`, the per-target ledger nothing writes since v6, and names `mutation-series.jsonl`, the per-run series `mutation.py` appends; the mutation report and the scaling note no longer say a gate lane reads either; `critic`'s writing verbs are `record`, `correct` and `supersede`, `evidence` and `signoff` being retired, and §5's write surface says `critic record` appends to the verdict log alone. |
| 2026-10-09 | 6.1.0 | ADR-012 added, accepted with RFC0061 (D0362): personas as accountable team members with their own memory and a review standard. Committed without a row of its own; recorded here by US1101 |
| 2026-10-19 | 6.1.0 | US1084: §3 names the three hooks, the push and release boundaries, and the four files the gate writes under `.local/` (it had said the gate wrote none). §10's gate row states the declared 45 s budget and its source, where it had called the gate sub-second |
| 2026-10-19 | 6.1.0 | US1085: §4 names every package `requirements-dev.txt` and `package.json` declare, `requirements-dev.txt` as the one Python dependency list, and the shipped scripts' soft dependencies (PyYAML, lizard, coverage); which runner runs which suite |
| 2026-10-19 | 6.1.0 | US1086: §3 describes the gate host: the git config keys and the local override, the fallback when none is set, and that an unreachable host refuses the push |
| 2026-10-22 | 6.1.0 | BG1095: §3 gives where the push gate runs as a table, for each `sdlc.gateHost` and `SDLC_GATE_LOCAL` setting and a failed connection to the host, in place of the sentences |
| 2026-11-01 | 6.1.0 | US1099: §6 names `sdlc_md.EXECUTES_VERIFIERS` as the authority on which types execute their Verify lines, in a table giving a story and a bug as executed and a CR and an RFC as refused when command-shaped (it had said only a story carries an executable verifier); §3 says `--release` executes no bug's `Verify:` expression |
| 2026-11-01 | 6.1.0 | US1100: §6 Storage Strategy lists the committed evidence and records with their paths, adds the Run state and run lifecycle sections (live and archived in `.local`, tracked under `sdlc-studio/reports/runs/`, from plan through close to sign), drops `telemetry.jsonl` from the `.local` table and adds `sprint-plan.json`, `goal-review.json` and `briefs.jsonl` |
| 2026-11-01 | 6.1.0 | US1101: §6's type registry gains `charter` and its vocabulary, the epic's `Superseded` and a `META_TYPES` table; §5 gives the network paths as a table holding all three `gh` callers, the version check's GET and `git fetch`, and ADR-004 records the GET as its exception; ADR-003 adds `reconcile.py settle` at commit; ADR-009 says `persona_gen.py` writes no card and the default seats ship; ADR-012 says it is not yet built; §10's gate row cites `GATE_BUDGET_MEASURED`; the coverage line reads v6.1.0 plus 6.2 on `main` |
| 2026-11-02 | 6.2.0 | US1111: the release cut. The Coverage line reads v6.2.0 as cut, plus the 6.3 work on `main` |
| 2026-11-04 | 6.2.0 | BG1163: §6's run lifecycle names `sprint.py stop` and `sprint.py close --file-and-close` and what each files; the Run state's tracked row says `--file-and-close` files none; the boundary note says it runs a close; the claim-drift writer cell names US0577 alone, from git; the `.local` paragraph says how the pin reads a writer |
| 2026-11-08 | 6.2.0 | The 6.3 work on `main` (US1138): §5's Network paths and rule 6 name the Cursor usage GET, held to every shipped script that imports `urllib.request`; §4, §7 and §9 name it, and the skill stores no secret and sends one, `CURSOR_API_KEY`, only in that request's header. §10's cost model reads the running harness's store, a reading holding delegated agents' spend being the whole figure. The `.local/` table adds `meter-reads.json`, `cursor-usage.jsonl`, `lane-runs/`, the `lane/` hand-in, its `landed/` copies and `briefs/` |
| 2026-11-08 | 6.3.0 | US1139: the release cut. The Coverage line reads v6.3.0 as cut, plus the 6.4 work on `main` |
| 2026-11-15 | 6.3.0 | US1058, US1059: ADR-012's Built so far names `persona_memory.py` and the brief's learnings block; Not yet built keeps the memory directory and `persona_review.py` |
| 2026-11-16 | 6.3.0 | The 6.4 work on `main` (US1172): §6's committed records gain the verdict files `critic.py brief` issues and `critic.py record` binds, the persona memory files and a release's evidence pack, each held to its writer's code, and the scan of tracked records reads the verdict and persona memory trees too; §6 names `reference-evidence-schema.md` at annex version 1.0 as the report's contract, and the `.local` table gains `resume-brief.md` from `sprint.py handoff` |
| 2026-11-16 | 6.4.0 | US1173: the release cut. The Coverage line reads v6.4.0 as cut, plus the 6.5 work on `main` |
| 2026-11-18 | 6.4.0 | US1293: ADR-013 records D0503 (RFC0065): a closed run waits for the operator's signature and the next run opens on top of it, and a delegated signature records its authorising decision and is disclosed in the signature block, the report and the evidence pack. §6's run lifecycle plan row no longer says the plan refuses while a record awaits its signature |
| 2026-11-19 | 6.4.0 | BG1516: §7 gains the headless lane runner and its five harnesses, and §5 and §9 gain the agent CLI it spawns. BG1517: §5 and §9 say `SDLC_VERIFY_HTTP_HOSTS` is unset by default and bounds the `http` verb only, and §9 gains the Verify-line shell row. BG1529: §8 and §10 drop the sub-second claim for the census and give measured figures. BG1530: ADR-012's Status and Built so far name approval (US1066), the close's listing (US1067) and the signed-close gate (US1068) as built. BG1531: `critic brief`, `gate` and `review_prep close` leave every read-only list. BG1533: ADR-001 and ADR-005 stop calling `validate.py instructions` enforcement |
| 2026-11-19 | 6.4.0 | BG1516: the lane runner's network row says a timed-out lane is recorded unmetered, and Headless lane runner and its threat row say nothing in the runner stops a lane committing, pushing or writing outside its worktree. BG1531: rule 5 names every meta index `review_prep.py close` backfills through `reconcile.apply_meta`. BG1096: the coverage clause gives the run's exit 2 and names the Done gate as the block/report split. BG1556: §6 lists the decision log and the per-tranche ledgers, and rule 5 names `decisions.py` and `ledger.py` each with its own store. BG1557: System Context names every external service, the C4 note and the install table give paths that exist, and §10 and §12 cite 21 units with 19 measured and the build-only condition. BG1565: ADR-012's Built so far names US1065 beside US1058, US1059 and US1066 to US1068, as 6.4.0 ships them. BG1621: §6 lists the author mutant lists. US1299: ADR-014 records D0505, §9 gains the PyYAML threat row, and no section calls the scripts standard library only |
| 2026-11-20 | 6.4.0 | US1052: ADR-012's Built so far names `persona_review.py` and the persona standard it reports cards against, and Not yet built keeps the memory directory and names the refusal of a card that breaks a blocking rule (US1055) |
| 2026-11-20 | 6.4.0 | US1055: ADR-012's Built so far names the refusal of a project card that breaks a blocking rule or whose latest review failed, at every entry point that resolves it, and Not yet built keeps only the memory directory |
| 2026-11-27 | 6.4.0 | The widened 6.5 (US1343): §10 and §13 no longer say tokens only warn, ADR-015 records the spend appetite (D0637), §6's committed records gain the release records and the solution review ledger, the `run-state.json` row names the spend axis and the decision behind each spend raise, and ADR-013's closing bullet names `sprint_report.py disclose` |
| 2026-11-28 | 6.5.0 | US1330: the release cut. The Version field reads 6.5.0, and the Coverage line v6.5.0 as cut, plus the 6.6 work on `main` |
| 2026-12-01 | 6.5.1 | US1360: the release cut. The Version field reads 6.5.1 and the Coverage line v6.5.1 as cut, plus the 6.6 work on `main`; ADR-016 records D0659 as amended by D0670 (RFC0070, CR0759): a review blocks only on a regression or a new defect, a `[gap]` is recorded as owed and moves the unit unless `review.gap_hold` is on, heavier review is opt-in, and a re-review judges the repair at the light tier; ADR-017 records D0663 (RFC0069): the builder definition keeps a one-hour prompt cache and the reviewer the five-minute default |
| 2026-12-03 | 6.6.0 | US1375: the release cut. The Version field reads 6.6.0 and the Coverage line v6.6.0 as cut, plus the 6.7 work on `main`; ADR-018 records D0676 (CR0761): builders and repairs run on a cheaper tier named by role, never by model id; ADR-019 records D0677 (CR0760, CR0761): a lane resumes an agent only while its cache is warm, the orchestrator hands over past its context budget, and every cut works in any harness |
| 2026-12-05 | 6.6.0 | BG1813: the cache-lifetime decision states each role's shipped default (builder and reviewer five minutes, repair an hour since BG1807), and its negative consequence names the `{repair: 5}` setting a project with a five-minute builder card needs, as BG1813's review found the TRD still gave five minutes for every role |
| 2026-12-09 | 6.6.0 | BG1848: the Test framework row says CI runs the skill suite under `pytest` in six CI shards with one combine job judging coverage and noise (US1263, US1423, US1424), and the close and sign lifecycle rows name the readiness verdict and the sign's refusal of a run not ready (US1433, US1434, US1435, US1436); this row also records the earlier unrecorded changes, the suite-durations record (US1426) and the evidence annex's move to 1.3 (BG1844) |
| 2026-12-09 | 6.6.1 | US1437: the release cut. The Version field reads 6.6.1 and the Coverage line v6.6.1 as cut, plus the 6.7 work on `main`; 6.6.1 adds no ADR, since its runs changed behaviour inside the existing design |
| 2026-12-09 | 6.6.1 | US1437 repair: ADR-012's Built so far states the persona remedy as `persona_review.remedy` gives it since BG1670, BG1861 and BG1865: the fix and `check --card` for a rule-held card, then the brief step or the lift-one way out when a FAIL row holds it too |
| 2026-12-11 | 6.6.1 | BG1909: §6's committed records table lists the spend-corrections ledger and its writer |
| 2026-12-14 | 6.6.2 | US1439: the release cut. The Version field reads 6.6.2 and the Coverage line v6.6.2 as cut, plus the 6.7 work on `main`; 6.6.2 adds no ADR, but its runs did more than fix defects: US1438 added the spend-corrections ledger (`sdlc-studio/reports/spend-corrections.jsonl`, `sprint.py spend-correction`), and BG1753 changed the review design ADR-016 records, briefing a top-risk-class unit's repair to every seat that judged the delivery (corrected by BG1985) |
| 2026-12-15 | 6.6.3 | BG2019: ADR-016's Decision records the Reach-scoped review of a bug unit and the REJECT holding only `[pre-existing]` findings that passes its seat as an APPROVE does, under D0725 (CR0787), with each route by which a verdict lets a unit move |
| 2026-12-15 | 6.6.3 | BG2018: §6 names a bug's Reach section, invariant criterion and Origin line, their writers, and the `bug-reach`, `bug-invariant` and `bug-origin` validate errors with the shape rule and `conformance.adopt_after` exemption; the run lifecycle's close row names the Known issues handover split and its plan row `--worklist` and `--include-low` |
| 2026-12-15 | 6.6.3 | US1447: the release cut. The Version field reads 6.6.3 and the Coverage line v6.6.3 as cut, plus the 6.7 work on `main`; 6.6.3 adds no ADR, since its run changed how a bug is filed, briefed and reviewed inside the existing design |
| 2026-12-16 | 6.6.3 | BG1985: ADR-016 scopes the single-seat re-review brief to units below the top risk class and states that a top-risk-class repair is briefed to every seat that judged the delivery (BG1753); §10's cost model adds a lane run's totals over every meter, a subagent-holding one included (BG1738, BG1919); the 6.6.2 row names US1438's spend-corrections ledger and BG1753's change to the review design |
| 2026-12-16 | 6.6.3 | BG1999: the `.local` table adds `seat-holds.jsonl`, `seat-parallel.jsonl`, `review-runs/<unit>/<session>.json`, the seat repair briefs `briefs/<unit>-<seat>-seat.txt`, the `.out` beside each lane record, and the other paths shipped scripts write there with no row: `drive/lanes.json`, `drive/prompts/<name>`, `run-archive/<run>.json`, `agents.jsonl`, `digests.json`, `github-sync-state.json`, `lesson-violations.jsonl`, `migrate-map.json`, `reconcile-report.json`, `epic-state.json`, `reports/<report>.html`, `test-execution.json`, `triage-session.json`, `lane-check-yield.json`, `onboarding.json`, `mutation-window.json`, `release-gate-green.json` and `allocation.lock`; the list below it adds `loop-state.json`, `mutation-inflight.json`, `coverage/<unit>.coverage`, `worktrees/lane-<unit>/`, `verify-report.dry-run.json` and both report `.lock` files; the paragraph below names the writer-to-row check, its exemptions and what it cannot find |
| 2026-12-17 | 6.6.3 | BG2092: ADR-015 and §13 record the dollar spend axis (US1396 to US1398), §10 the price table and cost anatomy, §6 the run-state fields, the lane QUESTION hold, validate's first-commit shape rule, `repo_map.py blast`, the dashboard and start, and the report's new marks and rows (RV0033 TRD-1 to TRD-8); the Version stays 6.6.3 until the cut moves it |
| 2026-12-17 | 6.7.0 | US1465: the release cut. The Version field reads 6.7.0 and the Coverage line v6.7.0 as cut, plus the 6.8 work on `main`; 6.7.0's design change is ADR-015's dollar spend axis, recorded under BG2092 |
| 2026-12-21 | 6.7.0 | US1468: the `.local/` state list names `last-green-verify.json`, the base the release verify lane scopes to. It also names `last-release-verify.json`, the run record the green stamp copies its verify mode from. |
| 2026-12-21 | 6.7.0 | US1470: the `.local/` state list names `verify-flakes.json`, the count of consecutive releases each criterion flaked in the parallel verify pass, from which the release lane lists a bug candidate. |
| 2026-12-22 | 6.8.0 | BG2122: the committed evidence table lists the release gate logs (`release-gate-*.txt`). |
| 2026-12-22 | 6.8.0 | BG2151: §3 and §13 name `gate.py --release --full` as the pre-tag form and say what the default leaves out. BG2148: the green stamp's row names its verify mode and its count of criteria verified by reference |
| 2026-12-22 | 6.8.0 | BG2156: what 6.8 adds to the design: the small-change path and its terminal gate, the fence round outside text with `--confirm-external` and its threat row, the model and family tokens on a verdict row, the release verify modes, lone retry and CI reuse, the native agent files and plugin manifests, the landing's verdict-row count, and `markdown-it-py` among the soft packages (TRD-3) |
| 2026-12-22 | 6.8.0 | BG2162: §3 says CI reuse stops at a tag. BG2164: a small change's field stays until a run delivers the unit |
| 2026-12-23 | 6.8.0 | US1485: the release cut. The Version field reads 6.8.0 and the Coverage line v6.8.0 as cut, plus the 6.9 work on `main`; 6.8.0 adds no ADR, and its design changes were recorded under BG2156 |
| 2026-12-23 | 6.8.0 | BG2142, BG2139: the threat row for outside text goes by source, not by comparing words, a brief has one exit that fences what the tool did not write, a history that cannot be searched counts as holding outside text, and the `.local` table adds `outside-text.json` |
| 2026-12-23 | 6.8.0 | BG2142: a stamp once seen is remembered in that copy of the project, and the threat row names the second limit of the stamp |
| 2026-12-24 | 6.8.0 | BG2142: the memory of a stamp is a file of its own, `outside-text-seen`. BG2195: the kept answer names its search, and a linked worktree starts from its main checkout's |
| 2026-12-28 | 6.8.0 | US1488, US1491: every brief of every project marks the project's text as data, so no history is searched and nothing is kept; the `.local` table drops `outside-text.json` and the threat row for outside text says the fence no longer depends on a stamp |
| 2026-12-30 | 6.8.0 | BG2284: the list of `.local` files the row checks cannot read gains the security scanners' output folder, `scanners/`, which US1409 added |

---

> **Confidence Markers:** [HIGH] clear from code | [MEDIUM] inferred from patterns | [LOW] speculative
>
> **Status Values:** Draft | Approved (document); Proposed | Accepted | Deprecated | Superseded (ADRs)
