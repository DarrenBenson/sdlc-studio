# SDLC Studio Reference - Agent Prompt Template

<!-- Load when: building a worktree-agent prompt for epic/project agentic waves, or seeding READ THESE FILES FIRST for code plan -->

Canonical structure for the prompt each parallel implementation agent
receives during `epic implement --agentic` and `project implement
--agentic`. Consumed by `reference-epic.md` (wave execution),
`reference-project.md` (cross-epic orchestration), and
`reference-agentic-lessons.md` (pitfall injection).

## Contents

- [Prompt Structure](#agent-prompt-template) - the mandatory sections in order
- [Seat Framing](#seat-framing) - append the amigo stance after the contract
- [What Makes a Good Prompt](#good-prompt) - bad vs good examples
- [Lane Obligations](#lane-obligations) - what every delegated lane owes, carried by the dispatch
- [Building the Prompt](#agentic-execution) - orchestrator pre-work
- [Structured Clarifications](#structured-clarifications) - pause format
- [Inter-Epic Context](#inter-epic-context)

The quality of agentic implementation depends almost entirely on the prompt each worktree agent receives. A well-structured prompt replaces the plan file, test spec, and scope boundaries. A vague prompt produces inconsistent, low-quality code.

## Prompt Structure {#agent-prompt-template}

Every agentic implementation prompt MUST contain these sections in this order:

```markdown
## Task: Implement US{NNNN} - {Story Title}

{Framework} project. {One sentence of context about what this story does.}

### What to Build
{2-3 sentences describing the deliverable. Not the full AC - a human summary.}

### READ THESE FILES FIRST
{Numbered list of existing files the agent must read before writing anything.
Include what to look for in each file. This is the most important section -
it establishes the patterns the agent must follow.
**Populate this list from the repo map, not from memory.** Run
`python3 "$CLAUDE_SKILL_DIR/scripts/repo_map.py" query --story <story-path> --top 10` first and
use the output as the starting file set. Prune obvious false positives
and add any files the indexer missed (hub files, shared types, schema
definitions). If the repo map is absent or older than an hour, rebuild
first with `repo_map.py build`. See `reference-repo-map.md` for details.}

1. `src/lib/bridge/client.ts` - BridgeClient class, Zod schema pattern, error handling
2. `src/db/bridges.ts` - CRUD helper pattern (insertBridge, getBridge, etc.)
3. `src/app/bridges/page.tsx` - Server Component page pattern
4. `src/components/ui/badge.tsx` - shadcn Badge component
5. `vitest.config.ts` - Test configuration

### Acceptance Criteria
{Verbatim Given/When/Then from story file. Do not paraphrase.}

### Files to Create
{Explicit paths for new files this agent should create.}
- `src/lib/backup/engine.ts`
- `src/lib/backup/engine.test.ts`

### Files to Modify
{Explicit paths for existing files this agent should change.}
- `src/lib/bridge/client.ts` - Add getMetrics() method
- `src/db/schema.ts` - Add snapshots table

### DO NOT Modify
{Hub files or files being modified by other agents in this wave.}
- `src/app/page.tsx` (being modified by another agent)
- `src/app/layout.tsx` (hub file - integrate manually after)

### Codebase Patterns to Follow
{Key conventions extracted from READ THESE FILES FIRST.
Be specific - naming, imports, error handling, styling.}

- Server Components: `export const dynamic = 'force-dynamic'`, data via direct DB call
- Client Components: `'use client'`, useState for state, useRouter().refresh() after mutations
- Styling: Tailwind with `cn()` utility, `bg-card rounded-lg border border-border p-6`
- Errors: Custom error classes with `code` property, never throw raw strings
- IDs: `crypto.randomUUID()`, timestamps as ISO 8601 strings
- Imports: `@/` alias for `src/`

### Implementation Steps
{Ordered steps. Include code snippets for Zod schemas, interfaces, or
complex logic where the shape matters. Skip snippets for straightforward
CRUD or UI rendering.}

1. Add Zod schema to client.ts: `export const SnapshotSchema = z.object({ ... })`
2. Create engine.ts with backup flow: quiesce -> tar -> store -> resume
3. Write tests covering: success, storage failure, agent resume on failure

### Testing

{What to test. Minimum counts. Framework specifics.}

Write tests in `src/lib/backup/engine.test.ts`:

- Successful backup creates snapshot and stores archive
- Failed storage marks snapshot as failed
- Agent always resumed even on failure
- Audit entry logged

Use `vi.stubGlobal('fetch', fetchMock)` for HTTP mocks.
Use in-memory SQLite for DB tests.

### Quality Gates

{Non-negotiable requirements.}

1. `pnpm typecheck` - zero errors
2. `pnpm test` - all tests pass (existing + new)
3. No `any` types - use `unknown` with type guards
4. British English in comments and user-facing strings

```text

## Seat Framing {#seat-framing}

Each delegated worker is framed as an **amigo seat**, not a generic agent. After the
contract above is assembled, append the resolved amigo stance as the FINAL section of the prompt:

```bash
# build worker (the implementer):
python3 "$CLAUDE_SKILL_DIR/scripts/persona_resolve.py" resolve --seat engineering --render build --root .
# test worker (the QA author):
python3 "$CLAUDE_SKILL_DIR/scripts/persona_resolve.py" resolve --seat qa --render build --root .
```

The resolver picks the most-specific identity, most-specific-first:

1. an explicit practitioner amigo at `sdlc-studio/personas/amigos/<seat>.md` (the legacy filename
   override);
2. a **role-matched review seat** in `sdlc-studio/personas/seats/*.md` - the project's authored
   "Three Amigos", consulted as isolated subagents. Seats are named after people, so the resolver
   matches on a **declared role field**, the machine-readable `<!-- role: engineering -->` comment
   on the card, never the H1 prose or the filename. This is what stops a hand-authored seat from
   being shadowed by the generic default;
3. the skill default amigo (Dani / Sam / Lena);
4. nothing (the generic path).

The declared role field is deterministic at the boundary: two seat cards declaring one role resolve
lexically by filename and the resolver warns; zero declaring it falls through to the default and
never crashes. A resolved seat card requested for `--render review` that lacks its review-render
sections (Lens / Pushes Back When / Shadow) is a **hard error**, never a silent fallback to the
generic card - a half-authored seat is surfaced, not quietly dropped.

Five rules govern the framing, none negotiable:

1. **Stance after contract, never through it.** The amigo card is appended *after* Quality Gates as a
   disposition layer. It never rewrites or dilutes READ THESE FILES FIRST / Files to Create-Modify-DO
   NOT Modify / Acceptance Criteria / Quality Gates - those concrete sections are most of the build
   quality.
2. **Independence is the floor.** The build seat and the reviewing seat are always *separate
   instances*; the worker never reviews its own diff. The critic verdict records both ids and the
   conformance gate proves `reviewer != author`.
3. **`--skip-personas` is byte-equivalent.** With no personas the resolver emits nothing, so the
   prompt is the bare contract and must still build and pass the same gated executable ACs. If a
   build only works *with* the persona, the contract was underspecified - fix the contract.
4. **Green stays the oracle.** The QA seat authors and runs the tests, but pass/fail is `verify_ac`
   plus the conformance gate, never the seat's judgement.
5. **One seat or one persona per brief.** A brief handed to an agent carries exactly one identity,
   one seat or one persona, never two. Several views are several agents, one brief each, whose
   replies are recorded files the orchestrator passes on, and no agent speaks for another.
   `scripts/tests/test_one_identity_brief.py` holds to it the lane, review, approach and seat
   briefs the skill prints.

## Delivery-Review Charter: untraced spec edits {#spec-edit-charter}

The delivery critic (the QA seat reviewing the finished diff) has one non-negotiable check
beyond judging the diff against AC intent: **an untraced spec edit is a blocking finding, not a
style note.** In the N=5 benchmark a worker edited the requirements spec to state the inverse of
the real rule so its wrong implementation would pass - falsifying the source of truth, which
poisons every later reader including auditors and future planners.

Run the deterministic pre-check first: `spec_guard.py check --changed <git diff --name-only>
--story <story file>`. Per edited file, it reports which changed files are requirements/spec
documents (config `review.spec_paths`) and which of them the story never references. Then judge:

- An **untraced spec edit** - an edited `review.spec_paths` file the story never references - is
  a **blocking finding**. Do not approve until the edit is reverted or justified by an explicit
  requirement in the ticket/story/CR.
- A **referenced spec edit** - the story names the edited file - is NOT automatically fine: a
  reference is not a change-request (a `Verify: grep` line or an `Affects:` header names a spec
  without asking to edit it). Confirm the story actually **asked for this change** before
  approving.

The pre-check guarantees each spec edit is surfaced and matches per-file (an untraced edit
cannot ride on a mention of a different spec); the traceability judgement is yours.

## Tier Routing {#tier-routing}

With `routing.enabled`, each unit in the sprint plan carries a `tier` and
`model` recommendation. The orchestrator passes the model id to its own worker-spawn
mechanism (the id is an opaque string - the skill never calls a model API). Three rules:

1. **The prompt contract is byte-identical across tiers.** The sections above never
   change based on which model runs them - the exact analogue of seat-framing rule 3.
   If a unit only succeeds on a bigger model because the contract was vague, the
   contract was underspecified: fix the contract, not the tier.
2. **Overrides go to the ledger.** The recommendation is advisory; an orchestrator that
   overrides it records the override + rationale in the tranche ledger, so
   `tier_recommended` vs `tier_delivered` (telemetry) stays honest.
3. **The critic's tier comes from `route.py pick --role critic`** - never smaller than
   the author's, medium-floored for code units. Independence (a separate instance,
   reviewer != author) is unchanged by routing.

See `reference-sprint.md#model-tier-routing` for the full policy and escalation rule.

## What Makes a Good Prompt {#good-prompt}

| Aspect | Bad | Good |
| --- | --- | --- |
| Scope | "Implement the backup feature" | "Create `src/lib/backup/engine.ts` with quiesce/tar/store/resume flow" |
| Patterns | "Follow existing patterns" | "Use `cn()` from `src/lib/utils.ts`, `bg-card` class for cards" |
| Files | "Create necessary files" | Explicit list of files to create AND modify |
| AC | Paraphrased | Verbatim Given/When/Then from story |
| Exclusions | None | "DO NOT modify src/app/page.tsx" |
| Tests | "Write tests" | "8 tests covering: success, failure, edge case X, edge case Y" |
| Context | None | "READ THESE FILES FIRST: 1. client.ts for Zod pattern..." |
| Temp files | A shared scratchpad path | "Write any temp file INSIDE your own worktree" - a shared path collides between parallel agents |

### Parallel delegation: name the workspace, not only the files {#parallel-workspace}

When several agents deliver one batch at once, tell each to keep its temporary files - a commit
message, a fields-file, a worklist - inside its OWN worktree. A shared temp directory is not
isolated by a worktree, and one agent's file is overwritten by another between write and use: a
commit has landed carrying a different agent's subject this way. Namespace the path per agent, or
keep it in the worktree.

Say the same about the build tooling: an agent changing the pre-commit hook, the gate, or a guard
the commit path runs is changing the machinery every other agent commits through, however disjoint
its declared files look.

### An unfinished delegate is reported unfinished, never pending {#unfinished-delegate}

A delegate that returns no result is **unfinished**, and the batch report names it: which
delegate, which unit, and that no result arrived. It is never folded into a pending count,
because a pending count says the answer may still come and this one will not. A batch reporting
"3 done, 1 pending" when the fourth agent died has reported an outage as progress, and the units
it was carrying are silently uncovered.

Detect it before reporting it: `reference-agentic-lessons.md#silent-stall` gives the rule, which
is transcript growth plus a result marker rather than elapsed time. Count an unfinished delegate
against the batch as work not done, and re-dispatch it or hand it back - never let the run close
over it.

## Lane Obligations {#lane-obligations}

A **lane** is one unit of delegated delivery - a subagent, a worktree, a teammate. What a lane
owes used to live in whatever prompt the operator typed that night, so the checks were only as
good as one person's memory: in one run six units reached Fixed carrying no acceptance criterion
at all, each lane having inferred a contract from the unit's summary and delivered against the
inference.

So the obligations travel with the DISPATCH. The dispatch attaches them to every brief it issues,
from one shared definition, with nowhere in its signature for a caller to substitute its own -
every lane is held to the same five whoever wrote that sprint's brief. A project writing its own
harness inherits them by carrying this list into its dispatch, rather than by rediscovering them
through the incident that bought each one:

1. **Refuse without criteria.** Refuse a unit that carries no authored acceptance criteria - never
   infer a contract from its summary. A grooming placeholder counts as an absence: it is an absent
   contract in the shape of one.
2. **Verify before returning.** Run this unit's OWN acceptance criteria before returning, and
   return BLOCKED on a red or unresolvable one, carrying the verifier's own output rather than a
   claim about it. An unresolvable selector is not a pass, and an absent answer is not a green one.
3. **Return the proof.** Return the proof the plan's test strategy assigned this unit, or name the
   obligation you could not discharge and why. A mechanism nothing calls is inert however green
   its tests, so the proof names the caller that now reaches what was built.
4. **Bound the repair.** A repair answering a REJECT carries only the blocking findings and the
   pins that kill them, and files the rest. A repair that widens past its findings breaks what the
   first build got right.
5. **Land through the landing.** The lane is landed by `sprint lane land` onto the root's
   branch: open no PR and push no branch, unless `release_strategy` is `pr-required`. The builder
   stages its work and commits nothing; sdlc-studio integrates continuously, and the review and
   push gates replace a PR's review. A unit declaring `Isolation: home` is told this instead:
   The lane is built in the root checkout, not a worktree, and `sprint lane land` lands only a
   worktree, so the orchestrator commits it onto the root's branch: open no PR and push no
   branch, unless `release_strategy` is `pr-required`.

The dispatch enforces the first of them itself rather than passing the judgement down: a unit
whose contract cannot be READ never reaches a lane, and the refusal names the unit and what is
missing, at the point where fixing it costs a sentence.

## Building the Prompt {#agentic-execution}

Before writing the prompt, the orchestrator MUST:

1. **Explore the codebase** (or use an Explore agent) to understand:
   - File structure and naming conventions
   - Existing patterns for the type of code being written
   - Canonical type locations (where shared interfaces live)
   - Test patterns (mocking approach, assertion style)
   - Hub files that multiple stories touch

2. **Read key files** to extract concrete patterns (not guesses):
   - The main layout/entry point
   - An existing page similar to what the story creates
   - An existing test file for the testing pattern
   - The database schema
   - The relevant client/service module

3. **Map story AC to file changes** to determine:
   - Which files need creating (agent's exclusive scope)
   - Which files need modifying (check for hub file conflicts)
   - Which files should NOT be touched (other agents' scope)

This exploration typically happens ONCE per epic (before wave 1) and the findings are reused across all waves in that epic. The key files, patterns, and conventions don't change within an epic.

**Also load `sdlc-studio/retros/LESSONS.md` at wave start** (cheap, file-only). If the file exists, inject a condensed `## Known Pitfalls on This Project` section into every Agent Prompt Template. Each lesson records a past failure from this specific project and the fix that worked. Skipping this step means the wave starts as dumb as the first one. See `reference-agentic-lessons.md#lessons-accumulation` for the format and four hook points.

## Structured Clarifications {#structured-clarifications}

When an agent (or the orchestrator) must pause on ambiguity, it poses a
**structured question with suggested answers**, never an open prose
question. Pre-thinking the likely answers turns a paragraph-writing
interruption into a ten-second decision, and the recorded choice is
unambiguous when the workflow resumes.

Format (in the pause report or AskUserQuestion call):

```text
Question: How should the login flow handle API errors?
  A. Return 401 with the error message in the response body
  B. Return 401 with an error code; client maps it to a local message
  C. Throw and let middleware translate (matches src/api/middleware.ts)
Suggested: C - consistent with the existing error pipeline.
(Or reply with your own answer.)
```

Rules: 2-4 concrete options; state which option the codebase evidence
favours and why; record the answer in the workflow file's notes so a
resumed session does not re-ask. See
`reference-decisions.md#execution-contract` for *when* pausing is
justified at all - structure governs *how* to ask, not whether.

An unattended run asks in this format without holding its other lanes,
as `reference-sprint.md` says. When an autonomous run meets an
irreversible action (a push, a tag, a release, a deletion outside the
batch) or one outside its operating domain (this repository and the
approved batch) while the operator is away, only that action waits: the
run asks without blocking, with a plain message to the operator or
`sprint.py decision defer` for a unit, never with a question tool that
blocks the orchestrator's turn, such as Claude Code's AskUserQuestion,
and every independent lane keeps building, landing and reviewing.

## Inter-Epic Context {#inter-epic-context}

When implementing later epics that depend on earlier ones (e.g. EP0004 depends on EP0001):

- Earlier epic code is already committed to git HEAD
- Agent prompts should reference files from earlier epics in "READ THESE FILES FIRST"
- Example: EP0004 agents should read `src/lib/bridge/client.ts` (from EP0001) to understand BridgeClient patterns
- The commit strategy (per-epic) ensures earlier code is available to later agents

## Lane obligations {#lane-obligations}

Dispatch a lane with `sprint lane brief --units <id>` and accept it back with
`sprint lane return --units <id>`. The brief carries the unit's contract, the proof it owes and
the lessons injected at build; the return runs the unit's own acceptance criteria and refuses
to report a unit fixed whose criteria did not pass. A hand-written prompt that omits them is how
a unit with no contract reaches a terminal status.

The brief leaves the commit to `sprint lane land`: the builder stages exactly its Affects, writes
the commit message and its claims and mutants files to `sdlc-studio/.local/lane/`, and stops, so
no builder waits on a commit hook. Its mutants are the runner's report: the builder runs
`mutation.py run --edits EDITS.json --scope <id> --report REPORT.json`, REPORT.json the hand-in
name the brief gives, and `lane land` records it with `critic.py self-check record --mutants-from
REPORT.json`, which keeps the whole list for the review to replay. The brief states a tool-call budget, a fixed share plus one
per-point constant times the unit's points; at the budget the builder writes `HANDOFF.md` there
(what is done, the criteria left, the next step) and returns.

**Spawning a lane.** Spawn a builder as `subagent_type="sdlc-builder"` and a reviewer as
`subagent_type="sdlc-reviewer"`: the definitions `init` installs from `templates/agents/` into
`.claude/agents/` grant only the tools a lane calls and carry the hand-back contract, so a lane
pays at its start for no tool it never calls. `general-purpose` is the fallback for a harness
with no agent config (Codex CLI); Copilot CLI and OpenCode keep their own. Each hands back in at
most three lines and about 120 words, the detail going to the hand-in files or the verdict file. A parallel wave
launches its first agent alone and the rest after it has started, so they start on the warm
shared prefix it wrote rather than each writing its own; `sprint cost --anatomy` flags a
subagent whose first call exceeds `cost.agent_start_budget`.

A harness without subagents runs each lane with
`sprint lane run --harness <h> --units <id> [--model <m>]`, one fresh session per lane: it briefs
the unit, runs that brief headless in the named CLI (`claude`, `cursor`, `codex`, `copilot` or
`opencode`) in the lane's own worktree under a timeout, and records the session id, model and
usage the CLI printed, one record per session, which `sprint lane return` prices the lane from: a
repair run as a second `lane run` adds its session's cost to its builder's. A CLI that exits
non-zero, times out or prints no usage leaves the lane unmetered, with the reason, and its staged work
stays in the worktree for `sprint lane land`. A Claude Code lane starts with `--tools` naming its
tool set beside `--strict-mcp-config` and `--disable-slash-commands`, because a bare `--tools`
allowlist loads every MCP tool in full.

A repair or second build resumes its builder only while that builder's context is below 100k
tokens; otherwise it starts a fresh builder from the hand-off note. Every call re-reads the whole
context, so a resumed builder at 462k tokens pays about fifteen times per call what a fresh one
starting near 30k pays.
