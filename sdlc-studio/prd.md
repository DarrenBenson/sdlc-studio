# Product Requirements Document

**Project:** SDLC Studio
**Version:** 6.8.0
**Last Updated:** 2026-12-17
**Status:** Generated (brownfield extraction; epics/stories validated and closed out 2026-07-09, commit 841471e)

> Generated in **Generate mode** by reverse-engineering the skill's own source.
> This is a migration blueprint: detailed enough to rebuild SDLC Studio on a
> different harness. Per `reference-philosophy.md`, features are not "Done" until
> tests validate the spec against the implementation. Confidence markers and
> status values are defined at the foot of this document.
>
> **Coverage:** v6.8.0 as cut, plus the 6.9 work on `main` since. The v6 line
> covers the refusal gates (the breakdown gate, the executable-criteria gate on
> Done, the vacuous-verifier refusal), one independent review per unit and one
> signature per run (`sprint sign`), the cost work that made the gate cheap enough
> to leave on, and the derived sprint close, which files the sprint report that
> hands over the remaining work. The tables below describe what is built; the
> release that first carried a feature is `CHANGELOG.md`'s record, not a marker
> here. The document version tracks the product version; it is not itself a
> release artefact.

---

## Mission

**Human in the lead, not just in the loop.**

SDLC Studio takes a deliberate position against the prevailing direction of AI
coding tools. A wave of frameworks is inventing new, AI-native ways to deliver
software: fresh artifact formats, fresh ceremonies, fresh vocabularies for the
model to follow. We did the opposite. Software engineering already worked out how
to ship software that survives contact with reality - clear requirements,
acceptance criteria, traceability from intent to code, change control, and a
definition of done that means done. Those practices are not dated; they are the
part of two decades of agile and DevOps practice that earned its place. Teams
quietly dropped them not because they were wrong, but because maintaining them by
hand was expensive, so specifications went stale and the discipline lapsed. That
economics has changed. An agent can now author the requirements, keep them
current, and prove the code against them, with acceptance criteria as a
machine-checkable oracle and continuous reconciliation keeping every artifact
true to what was built. SDLC Studio wraps an agentic system around the proven
lifecycle rather than replacing it: the agent carries the cost of the ceremony,
and the discipline stays.

This is also why the lifecycle maps so cleanly onto what the field now calls loop
engineering. An agent is a model running in a loop that cannot reliably judge its
own exit condition; the software lifecycle has always been that loop - specify,
build, validate against the specification, reconcile, change, repeat - with
acceptance criteria as the test that closes it. The current wave of spec-driven
and eval-driven tooling is rediscovering, one piece at a time, a cycle the SDLC
described in full long ago. SDLC Studio treats the lifecycle as the loop and
acceptance criteria as the oracle, which is what makes a fully autonomous
delivery loop (see RFC-0001) a natural next step rather than a new invention.

We call the resulting discipline **Goal-Driven Development**: the human sets the
goal and acceptance criteria, the agent drives the lifecycle to them (the lineage
Test-Driven -> Behaviour-Driven -> Eval-Driven -> Goal-Driven). The `sprint`
command is its executable form, and it runs as lean Scrum. A Sprint Goal is one
sentence of user value, 20 words or fewer, that traces to an outcome below or to a
persona; `sprint.py plan` orders and sizes the batch, and the operator approves the
plan once. Each unit is built against its acceptance criteria and reviewed by one
reviewer in at most two rounds: round two re-checks the fixes, and a unit still
rejected at the cap is carried as a known issue rather than reviewed a third time.
A question in a persona seat's lens is ruled by that seat and recorded with
`decisions.py rule`, so the run does not wait on it. `sprint.py close` runs the
close in one pass once its preconditions hold (a committed batch, a sprint goal, a goal
verdict and a retro) and files the one-page sprint report, which states every known
issue rather than being withheld over one and leads with whether it is ready to sign,
and `sprint.py sign` seals it once every unanswered item is answered or waived and the run is
closed again, since the sign reads only the verdict the close recorded. The report
hands each Medium or higher known issue to the next run and leaves each Low one in the backlog
for the next planned sweep, so a worklist plan (`sprint.py plan --worklist RPTxxxx`) takes the
Medium and higher items and `--include-low` adds the Low ones. What went
wrong is recorded as a failure class in `sdlc-studio/lessons.jsonl`, whose rule is
carried into the next plan, build and review.

**Gates over goodwill.** v4 turns the most-skipped parts of that discipline from
prose into mechanism, because a rule enforced by judgement is the rule that gets
skipped under effort pressure - measured on the product's own benchmark, not
assumed. The engagement floor, the breakdown gate, the release gate and the
learning loop all share one shape: the fire/skip decision is computable from
artefact fields and config, never from the model's own read of how big the job
feels; the escape is a recorded operator decision, never an omission; and an
absent config blocks rather than disarms (see TRD ADR-006 through ADR-011).

**Every gate earns its place.** Gates over goodwill has a failure mode of its own: a process
that turns each failure into a lesson and each lesson into a gate, and never removes one,
ratchets until the work becomes the process. By September 2026, 82% of this repository's
sprint units served its own machinery. So the counterweight is part of the discipline: a new
check, refusal, baseline or pin names the measured yield that justifies it or the constraint
it retires; a derived fact is generated, never pinned by hand; a repeated failure is fixed in
the code path before a check is added; and a lane whose refusals catch no real defect is
deleted. The persona seats apply this while they build, review and rule (LL0056, lesson
class LC-008).

---

## Outcomes

What the product is for, numbered so a Sprint Goal can name the one it serves
(`sprint.py plan --serves O3`, or `O3` in the goal). Each outcome cites each persona
End goal it answers, numbered as on that persona's card in
[`sdlc-studio/personas/`](./personas/index.md).

- **O1:** A unit reaches Done only when its acceptance criteria run green against the code, so shipped means verified (Maya Okafor, End goal 1)
- **O2:** The true state of the work is on disk and one command away after any session, reset or compaction (Maya Okafor, End goal 2)
- **O3:** A sprint runs from one approved plan to one signed report, pausing only for a decision that is genuinely the operator's (Maya Okafor, End goal 3)
- **O4:** Specs, indexes and code stay reconciled, and drift is reported when it happens rather than found later (Maya Okafor, End goal 4)
- **O5:** The process stays small enough to serve the work: a repeated failure is fixed in the code path, and a check that catches nothing is deleted (Maya Okafor, End goal 5; Abena Osei, End goal 6)
- **O6:** An inherited codebase yields a specification validated against its code that the team can trust (Jonah Reyes, End goal 1)
- **O7:** A team adopts the lifecycle a piece at a time, read-only first, with no big-bang migration (Jonah Reyes, End goal 2)
- **O8:** Humans and agents are held to the same artefacts and the same gates (Jonah Reyes, End goal 3)
- **O9:** A project upgrades to a new skill release with the mechanical changes made for it and the judgement calls reported rather than guessed (Jonah Reyes, End goal 4)
- **O10:** A change that reaches a change board carries one evidence pack, built from what the run recorded rather than written afterwards and readable without running the tool: what changed, which criteria passed, who reviewed it independently, what is known to be wrong, and the person accountable for it, never 'the agent'; every specification it rests on names its accountable owner the same way (Abena Osei, End goal 1; Abena Osei, End goal 2; Graham Doyle, End goal 1; Graham Doyle, End goal 2)
- **O11:** Each team sees what its delivery costs per point, in money, against a monthly budget it declares, whichever harness ran the work (Abena Osei, End goal 3)
- **O12:** A defect that escapes to production is traced to the unit and the verdict that let it through, and the next plan, build and review carry what it taught, so the same mistake does not ship twice (Abena Osei, End goal 4; Graham Doyle, End goal 3)
- **O13:** The committed record of reports, run records, verdicts and lessons is versioned and complete, so people who never open a terminal follow progress, evidence and cost on the read-only companion dashboard, without the operator's machine or anyone to translate (Abena Osei, End goal 5)

---

## 1. Project Overview

### Product Name

SDLC Studio - a Claude Code skill for managing the full software development
lifecycle.

### Purpose

SDLC Studio does not invent a new way to build software with AI. It takes the
practices software teams have proven over two decades of agile and DevOps -
requirements, acceptance criteria, traceability, change control, a real
definition of done - and builds an agentic system that executes them, using
machine-checkable acceptance criteria and continuous reconciliation to keep every
artifact true to the code. The agent carries the cost of the discipline; the
discipline stays.

### Tech Stack

- **Markdown** – the skill is a progressive-disclosure set of instruction files:
  the `SKILL.md` router, about 55 reference files (`reference-*.md`), about 45 help
  files (`help/*.md`), about 90 templates, about 20 best-practice guides and a
  cross-project lessons registry. No runtime beyond the agent reading them.
- **Python 3.10+ and PyYAML** – about 70 scripts under `scripts/`, deterministic
  helpers sharing a `lib/` package whose parsing core is `lib/sdlc_md.py`.
  PyYAML is a required dependency, the one third-party package they need: it reads
  the project config, and the installers and the gate's prerequisite check refuse a
  machine without it (`python3 -m pip install pyyaml` installs it).
- **Soft runtime deps** – `gh` CLI (sync), `pytest`/`jest`/`vitest`/`go`/`curl`/
  `jq`/`rg` (whichever a project's AC Verify lines invoke), `git` (id allocation,
  the engagement floor's commit attribution).

### Architecture Pattern

Progressive-disclosure router. `SKILL.md` is the only always-loaded file; all
detail is loaded on demand via a loading guide. Deterministic, side-effect-bearing
work (id allocation, artefact creation, drift detection, AC verification, mutation
checking, repo indexing, GitHub sync, the gates) is delegated to Python scripts so
the agent reasons over JSON, not raw files. Judgement stays with the agent; the
decision to *run* a gate never does. See the TRD for the full architecture.

---

## 2. Problem Statement

### Problem Being Solved

AI-assisted delivery drifts: specs and code diverge, statuses go stale, ids
collide, acceptance criteria are vague, and agentic batch runs leave artifacts
inconsistent. SDLC Studio imposes a governed lifecycle with machine-checkable
acceptance criteria, census-based drift detection, and completion cascades so the
paperwork stays true to the code without manual bookkeeping.

Underneath that sits a second, harder problem the v4 work is aimed at: **an agent
under effort pressure skips the process it is told to follow.** The project's own
benchmark measured it - on the base models most teams run, an agent free to judge
whether a ticket was "big enough for ceremony" shipped the same defect as an agent
with no process at all, precisely on the tickets where the ceremony would have
caught it. Stronger models engaged unprompted; weaker ones did not, and the
judgement call is where the process leaks. So the parts of the lifecycle that
matter most are enforced mechanically: a planning floor, a grooming gate and a
verified definition of Done, with each repeated failure recorded as a class whose
rule reaches the next plan, build and review.

### Target Users

The design target is declared in the persona registry,
[`sdlc-studio/personas/index.md`](./personas/index.md), which is the authority:

- **Primary for the shipped skill (the design target):** Abena Osei, head of engineering in an
  audited organisation, who leads several three-person teams directing the agents the
  organisation licenses and answers for every release at a change approval board.
- **Primary for the repository tooling, which does not ship:** Rowan Achterberg, who maintains
  this repository's own tooling (`tools/`, `.githooks/` and `.github/`) and forward-ports the
  skill (D0379). The PRD's Outcomes stay the shipped product's; a repository-only Sprint Goal
  names him with `--serves` instead (D0380).
- **Secondary (served, never at the shipped skill's Primary's expense):** Maya Okafor, a solo
  founder-engineer who wants a disciplined, trustworthy lifecycle driven by an agent rather than
  vibe-coding, and the way in for a builder who starts alone; Jonah Reyes, a small-team lead
  adopting sdlc-studio on an inherited brownfield repo.
- **Served (affected by the product without using it):** Graham Doyle, who chairs the
  change approval board and approves a release from the evidence it carries, without
  running the tool.
- **Negative (deliberately not designed for):** Trevor Hale, a GUI-first operator
  wanting non-technical staff to run the tool and a human approval on every change. A
  signal to decline, not a backlog.

Each entry links to a full persona card. `tools/tests/test_persona_coherence.py`
reads the registry at check time and fails if this section and the registry name
different people, so the two cannot drift apart unnoticed.

### Context

Distributed as a skill installed to `.claude/skills/sdlc-studio/`. This repo is
the skill's own source: fixes land here and `tools/forward-port.sh` mirrors them to
the installed copy at `~/.claude/skills/sdlc-studio/` (see Forward-porting in
`AGENTS.md`). Tool-neutral by
design: `AGENTS.md` is the cross-tool instruction standard, with `CLAUDE.md`
importing it.

---

## 3. Feature Inventory

Baseline: v6.8.0 as cut, plus the 6.9 work on `main` (the skill is in production
use); each row's Status column gives its feature's state. Confidence **[HIGH]**
unless noted – extracted directly from source. The Epic column maps each feature to
its owning epic (see `sdlc-studio/epics/`); a few rows delivered before the
per-request epic decomposition cite their governing RFC or CR instead.

> **Complete vs Ready:** these statuses describe the *implementation* - the
> features ship and work. The generated spec that documents them was tracked at
> epic and story level as **Ready** until the test suite validated it against the
> implementation, at which point the epics and stories were transitioned to **Done**
> in the verified close-out of 2026-07-09 (commit 841471e). **Complete is not the
> same as calibrated:** the first token predictor under "Sizing and velocity" was
> falsified and replaced, and the points-based forecast that ships cleared the bar set
> before its data was seen (see §10).
>
> **Location column:** each entry names the reference/help doc and the
> deterministic script that *backs* the command. The script is the read-only or
> analytical core; orchestration - applying reconcile auto-fixes, the `--verify`
> delegation, the review CODE leg and cadence, the `status --full` render - is
> performed by the skill command around the script. See the EP0005 stories for
> exact per-script scope.

| Feature | Description | Status | Priority | Location | Epic |
| --- | --- | --- | --- | --- | --- |
| PRD (create/generate) | Author or reverse-engineer requirements | Complete | High | help/prd.md, reference-prd.md | EP0001 |
| TRD (create/generate) | Technical architecture, ADRs, optional modules | Complete | High | help/trd.md, templates/modules/trd | EP0001 |
| TSD | Project-level test strategy | Complete | Medium | help/tsd.md | EP0001 |
| Personas (create/generate) | User personas, inferred from code in generate mode | Complete | Medium | reference-persona-generate.md | EP0001 |
| Consult / Chat | Persona consultation + Three Amigos pressure-test | Complete | Medium | reference-consult.md, reference-workflow-personas.md | EP0001 |
| Epic decomposition | Group PRD features into epics, perspectives | Complete | High | reference-epic.md | EP0002 |
| Story generation | Stories with implementation-ready AC (create + `generate`) | Complete | High | reference-story.md | EP0002 |
| Change Requests | Post-PRD change lifecycle, `cr action`, `cr sync` | Complete | High | reference-cr.md | EP0006 |
| RFCs | Design exploration of unsettled space, spawns CRs | Complete | Medium | reference-rfc.md | EP0006 |
| Bug tracking | Bug lifecycle with traceability + hypothesis discipline | Complete | High | reference-bug.md | EP0006 |
| Code plan | Implementation plan for a story | Complete | High | reference-code.md | EP0003 |
| Code implement | Execute a plan (TDD-gated) | Complete | High | reference-code.md | EP0003 |
| Plan-file lifecycle | Claude Code plan files: list/archive | Complete | Low | reference-plan-files.md, scripts/plan.py | EP0003 |
| Test spec | Consolidated plan + cases + fixtures | Complete | High | reference-test-spec.md | EP0004 |
| Test automation | Generate executable tests | Complete | High | help/test-automation.md | EP0004 |
| Test environment | Containerised test env setup | Complete | Low | help/test-env.md | EP0004 |
| Reconcile | Census-based drift detection + auto-fix; `--verify` | Complete | High | reference-reconcile.md, scripts/reconcile.py | EP0005 |
| Verify AC | Executable AC verifier DSL; its vitest and jest verbs select a test by file and name | Complete | High | reference-verify.md, scripts/verify_ac.py | EP0005 |
| Review | Unified PRD/TRD/TSD/Persona + CODE review, cadence | Complete | High | reference-review.md, scripts/review_prep.py | EP0005 |
| Status / Hint | Pipeline dashboard + single next step | Complete | High | help/status.md, scripts/status.py | EP0005 |
| Project orchestration | `project plan` / `project implement`, dependency order | Complete | High | reference-project.md | EP0007 |
| Epic implement (agentic) | Wave analysis + subagent fan-out, quality gates | Complete | High | reference-epic.md, reference-agentic-lessons.md | EP0007 |
| Repo map | AST repo indexer (stdlib), ranks files for a story | Complete | Medium | reference-repo-map.md, scripts/repo_map.py | EP0008 |
| GitHub sync | Two-way Issues sync via `gh` (CR/story/epic) | Complete | Medium | reference-github-sync.md, scripts/github_sync.py | EP0008 |
| Validate | Skill + instructions + seat hygiene checks; `validate.py check` also errors on an open bug's missing Reach, invariant or Origin (see Whole-defect bug filing) | Complete | Medium | scripts/validate.py | EP0008 |
| Project constitution | An optional `sdlc-studio/constitution.md` declares a project's principles. One carrying a backticked `rule:` from a fixed vocabulary (story-requires-epic, links-resolve, ac-requires-verify, story-has-ac, status-in-vocab, no-index-drift) is asserted by `constitution.py check`; the rest is advisory prose. The `constitution` gate lane runs on demand, and joins the plain gate, where a violation fails it, once `constitution.enforce: true` is set | Complete | Medium | help/gate.md, scripts/constitution.py, scripts/gate.py | CR0040 |
| Lessons registry | Cross-project lessons-learned, recall before decisions | Complete | Medium | lessons/, scripts/lessons.py | EP0009 |
| Init / Onboarding | Project config + doctrine onboarding + agent-instructions seed | Complete | High | help/init.md, reference-doctrine.md | EP0009 |
| Operator heuristics | Live-service patterns, deploy readiness, release gate | Complete | Medium | reference-operator-heuristics.md, reference-deploy-readiness.md | EP0009 |
| Upgrade | Schema migration between versions, incl. the v2 -> v3 id walk | Complete | Low | reference-upgrade.md, scripts/migrate_v3.py | EP0008 |
| Cross-tool portability | AGENTS.md standard, cross-harness installer (`install.sh --list-targets` prints its targets) | Complete | High | templates/agent-instructions.md, install scripts | EP0009 |

### v3 and v4 capabilities

| Feature | Description | Status | Priority | Location | Epic |
| --- | --- | --- | --- | --- | --- |
| Sprint loop (Goal-Driven) | A prioritised batch driven along `triage -> plan -> design -> done`; WSJF order, dependency waves, agentic execution. A Sprint Goal of 20 words or fewer traced to a PRD outcome or persona, one plan approval, one reviewer per unit for at most two rounds, and a one-pass close that files the one-page sprint report `sprint sign` seals | Complete | High | reference-sprint.md, scripts/sprint.py | EP0031, EP0032 |
| Engagement floor | A multi-file change in a spec-bearing repo REQUIRES the planning pass. Deterministic gate lane: a shipped unit that neither planned (AC / `Verify:` / linked plan) nor declares a real single-file `Affects:` is refused. Opt out only by recorded config or waiver. Its `adopt_after` escape refuses a ULID cutoff while BG0959 is open | Complete | High | reference-doctrine.md (rule 16), reference-config.md, scripts/engagement_floor.py | EP0031 |
| Breakdown gate | `sprint plan` REFUSES an ungroomed batch (a unit must declare `Affects:` and a size, a story or bug must carry acceptance criteria with at least one `Verify:` line or `manual` marker, and no unit may be pointed above the split ceiling). Exits non-zero and prints no plan. `sprint.breakdown: judgement` downgrades it to a report; an absent config BLOCKS | Complete | High | reference-sprint.md#breakdown, scripts/sprint.py | CR0260 |
| Definition of Ready at transition and the Done reopen | `transition.py` asks a story the Definition of Ready `sprint plan` applies (a declared `Affects:` that is not a typo, and `Points:` on the scale) when it moves to Ready or to Done, from any status but Ready and Done, and again on a move from Ready to Done that misses an enforced item; the project's `definition-of-ready.md` decides which items enforce, a recorded `> **Decision-Override:** <reason>` lets the move through with its reason reported, and `sprint.breakdown: judgement` reports instead of refusing. A Done story moved to any status that is not terminal is a reopen, refused unless `--force` asks for it, and the forced move records what it waived in the story's `Forced-override` field and a Revision History row | Complete | High | scripts/transition.py, reference-decisions.md | BG1679, BG1912, BG1956, BG1967 |
| Sprint capacity | `capacity.tokens/minutes/units` and `capacity.spend` - one number per axis feeding both the plan-time fit check and the run-time appetite breaker. An over-budget batch is flagged at plan time and still plans; tokens are a forecast and warn, while minutes, units and `capacity.spend`, counted in priced input-equivalent tokens, and `appetite.spend_usd`, counted in price-table dollars, feed the breaker that stops the run | Complete | Medium | reference-config.md#capacity, scripts/sprint.py, scripts/loop_guard.py | CR0259, EP0380 (US1332, US1333) |
| Run appetite / breaker | `--appetite-minutes` / `--appetite-units` / `--appetite-spend` / `--appetite-spend-usd` bound an unattended run; the breaker stops it cleanly at a unit boundary with exit 4, its own exit code. The spend axis is counted in priced input-equivalent tokens, or in price-table dollars when `--appetite-spend-usd` or `appetite.spend_usd` sets a dollar ceiling (a model the table does not price leaves it unjudged, never $0), and warns at 75 and 95 per cent. A meter that cannot read leaves it unjudged at that boundary while minutes and units still stop the run, and `sprint.py appetite resize --spend` raises it only with `--decision` naming a recorded decision | Complete | High | reference-sprint.md#appetite, scripts/loop_guard.py | EP0032, EP0380 (US1332, US1333) |
| Sizing and velocity loop | Modified Fibonacci **Points** (1, 2, 3, 5, 8, 13, 20) size a story/bug and a T-shirt **Size** sizes a CR/RFC/epic - the one size vocabulary (Effort S/M/L is retired). Forecast = sum(Points) x the measured tokens-per-point rate; WSJF = CoD / Points; `retro accuracy` judges the recorded plan-time forecast against measured actuals; `retros/VELOCITY.md` is a committed history. **Points are the first cost predictor to clear the pre-registered bar** (r = +0.68, §10) | Complete | Medium | scripts/sprint.py, scripts/retro.py, scripts/telemetry.py | RFC0038, EP0048 |
| Distributed identity (schema v3) | Collision-free ULID ids (`US-01JQK3F8`) so uncoordinated writers - human and agent, across machines and git states - never mint the same id. Sequential ids stay valid; `migrate_v3 adopt` is forward-only and the two eras coexist | Complete | High | reference-upgrade.md, scripts/migrate_v3.py, scripts/lib/sdlc_md.py | EP0012, EP0028 |
| Generated team (seats) | `persona generate --team` grows fresh named engineering seats from THIS project (PRD/TRD/config/repo map) onto behavioural variables and risk axes, never demographics. 3 core roles + up to 2 signal-earned extras, cast capped at 5. Provenance stamp + content hash keep an operator's edit from being clobbered | Complete | High | reference-persona-generate.md#team-generation, scripts/persona_gen.py | EP0030 |
| Stakeholder panel | `persona generate --stakeholders` generates the other side of the table (buyer, compliance, ops, served) with veto lines and the Cooper arbitration rule on every card: a buyer goal never overrides the Primary user's interface | Complete | Medium | reference-persona-generate.md, templates/personas/stakeholder-template.md | EP0030 |
| Cooper persona arbitration | Personas arbitrate rather than decorate: a multi-Primary cast warns, two Primaries on one `Interface:` is an error, `**Serves:**` tags feed a coverage check, and every consult carries the Primary test plus a per-seat objection quota | Complete | Medium | reference-persona.md, scripts/validate.py | EP0030 |
| Learning loop | Each repeated failure is a failure class in `sdlc-studio/lessons.jsonl` (`LC-NNN`: a rule, a behaviour and the phases it is injected at). The plan, the build brief and the review brief each carry their phase's live classes, at most five; a retro Try item or a review finding cites its class, and the close counts the hit, files one CR for a class repeated twice after it was recorded and retires a class quiet for five runs. A retro is still checked on its content and every finding takes a disposition; `lessons.loop: judgement` makes those close lanes advisory | Complete | High | reference-retro.md, scripts/retro.py, scripts/lessons.py, sdlc-studio/lessons.jsonl | EP0010 |
| Lessons ranking | `lessons rank` orders the registry by recurrence (computed from citations in the files, never asserted), recency, and structural-fix demotion - a lesson whose class a shipped guard now makes impossible stops crowding out live ones | Complete | Medium | scripts/lessons.py | EP0010 |
| Mutation testing | Proves the tests can FAIL, where `verify_ac` proves they pass: a bounded declared fault set applied to a surface, re-running the suite per mutation, reporting killed / survived / error / unviable. An opt-in run (`mutation.py run`) that reports its yield; no gate lane reads it | Complete | High | help/mutation.md, reference-test-best-practices.md, scripts/mutation.py | EP0011 |
| Quality gate (`gate`) | One portable, ecosystem-neutral exit code over the deterministic checks (conformance, reconcile, validate, integrity, duplicate-id, doc-coverage, engagement-floor, doc-freshness, ...), plus bound close lanes (retro, lessons, review currency) and `--release`, which executes the stories' `Verify:` lines: every one under `--full` or when `gate.full_verify_every` falls due, else those the changed files reach once a full verify is on record. A project that names its own scanners in `gate.scanners` adds the blocking `security-scan` lane, which runs them over the files in scope and never counts one that did not run as a pass | Complete | High | help/gate.md, scripts/gate.py | EP0026, EP0031 |
| Independence gate | Author != reviewer, enforced mechanically; a bug reaches Fixed only while its recorded `verify_ac` run is green | Complete | High | scripts/transition.py, scripts/critic.py | EP0026 |
| Handoff guide | Retired as a written record (US0978): the signed sprint report hands over the remaining work and a worklist plan (`sprint plan --worklist RPTxxxx`) takes its Medium and higher items, without `--include-low` refusing a report that hands over only Low ones, and `--include-low` adds the Low ones. `handoff.py show` still prints the remaining-work join - delivered with evidence, remaining with a per-item pointer and a copilot-tail / judgement tag - and a Done unit whose ACs are red or stale reads as remaining, not delivered; the HO files already written stay readable | Complete | Medium | scripts/handoff.py | EP0032 |
| Adversarial audit | Pressure-tests the workspace and its artefacts, seeding its lens set from the ranked lessons registry | Complete | Medium | reference-audit.md, scripts/readiness.py | EP0026 |
| Triage and noise control | An `inbox` lane for findings under schema v3; duplicate and noise detection on filing | Complete | Medium | scripts/triage_noise.py, scripts/file_finding.py | EP0014 |
| Decisions ledger and waivers | A recorded decision is the only escape from a gate: `decisions waive --subject rule:<lane>[:<id>]` names a subject and leaves an audit trail | Complete | High | reference-decisions.md, scripts/decisions.py | EP0019 |
| Repo review / lite on-ramp | `audit --profile repo` gives an existing repo a zero-setup taster; the lite profile is the on-ramp | Complete | Medium | reference-audit.md, scripts/audit_cost.py, scripts/lite_profile.py | EP0016 |
| PVD (multi-repo) | The Product Vision Document above the PRD; cross-repo `Depends on:` resolution through its manifest | Complete | Low | reference-pvd.md, scripts/pvd.py, scripts/lib/xrepo.py | EP0032 |
| Id allocation | Deterministic next-id (sequential era) and collision-free ULID minting (v3), remote-aware, serialised by an allocation lock | Complete | High | scripts/next_id.py, scripts/artifact.py | EP0008, EP0012 |
| Skill self-update / version check | `hint`/`status` compare the installed version against the latest GitHub release over a direct HTTPS GET (`api.github.com`); default on, `version_check.enabled` opt-out, 5s timeout, silent when offline; `skill-update` installs a newer release | Complete | Low | help/skill-update.md, reference-skill-update.md, scripts/version_check.py | EP0008 |
| Two-backlog workflow | A request backlog (CR/RFC/Issue) sits beside the product backlog: `plan` refuses a request as a sprint unit (G1), a request's terminal status is derived from its children (G2), request/child links resolve both ways (G3), `status` reports the two backlogs apart (G4), and reconcile flags an accepted childless request as undecomposed (G5). Gated by `two_backlog.enforce`, default off so an upgrade keeps the old flow until it opts in | Complete | High | reference-sprint.md, scripts/lib/sdlc_md.py, scripts/sprint.py | EP0033, EP0034 |
| refine (request decomposition) | `refine` turns a CR/RFC into an epic plus sized stories with the two-backlog links wired; `refine.py add` appends further epics to an already-decomposed request, and `show` lists an existing decomposition read-only | Complete | High | reference-scripts-create.md, scripts/refine.py | EP0035, EP0036, EP0039 |
| Migration to the sizing model | `migrate_v3 sizing` converts legacy Effort to a T-shirt `Size` or point band deterministically and reports the units a human must re-size; the `migrate` orchestrator runs the project upgrade, that sizing pass and an artefact-review sweep in one dry-run report, applying only the safe set | Complete | Medium | reference-upgrade.md, scripts/migrate.py, scripts/migrate_v3.py | EP0037, EP0042 |
| Issue type and triage | An `Issue` discovery artefact joins the vocabulary; `triage` refiles an Issue into bugs atomically, reconcile flags an untriaged Issue, and an Issue's terminal status derives from its children | Complete | Medium | help/issue.md, help/triage.md, scripts/triage.py, scripts/file_finding.py | EP0038 |
| Amigo consult in refine/triage | refine and triage route a request's open questions to the resolved seat cards by lens, record which seats were consulted, degrade gracefully when seats are absent, and hold the author != reviewer independence line | Complete | Medium | reference-consult.md, scripts/refine.py, scripts/triage.py | EP0040 |
| Command-surface audit | `command_audit.py` enumerates every command and route with a keep/fold/retire disposition mapped to the process spine, a dead-route check confirms each kept command's tooling runs, `hint`/`status` surface the Discovery-versus-Delivery backlog split, and `command_audit.py examples` runs every fenced shell example in `SKILL.md`, `help/` and `templates/` that invokes a skill script, each in a scratch project made by `init.py`, names each that fails with its file and line, and exits 1 when one fails | Complete | Low | scripts/command_audit.py, scripts/status.py | EP0041 |
| reconcile apply creates a missing index | `reconcile apply` materialises a missing pipeline or meta `_index.md` from its template, clearing missing-index drift rather than only reporting it | Complete | Low | reference-reconcile.md, scripts/reconcile.py | EP0043 |
| Audit cost pre-flight | `audit` estimates the agents, tokens and wall-time of a scoped run and confirms above a threshold before a large adversarial fan-out | Complete | Low | reference-audit.md, scripts/audit_cost.py | EP0044 |
| Interactive sprint token capture | `retro` records an interactive sprint's actual token count and computes its tokens-per-point, retiring the "interactive means UNMEASURED" framing while keeping the forecast-is-not-a-gate guards | Complete | Low | reference-retro.md, scripts/retro.py | EP0045 |
| Sprint close-down reminder | A close-owed detector names terminal delivery units filed since the last retro; `status`/`hint` nudge (an advisory, not a gate; `sprint sign` seals each run). An optional Stop hook, `close_guard.py`, a project wires into its own settings by hand, reminds once at a turn end and never locks | Complete | Medium | reference-sprint.md, scripts/gate.py, scripts/handoff.py, scripts/hooks/`close_guard.py` | EP0046 |
| Backlog triage in plan | Triage lenses (duplicate/subsumed/superseded by Affects-overlap and title similarity, plus oversized, stale and orphaned-dependency) run as a pass inside `sprint plan` - oversized blocks, judgement lenses report, drops are logged - with filing-time duplicate detection and a `status` summary | Complete | Medium | reference-sprint.md, scripts/backlog_triage.py, scripts/sprint.py | EP0047 |

### v5 and v6 capabilities

| Feature | Description | Status | Priority | Location | Epic |
| --- | --- | --- | --- | --- | --- |
| Charter queue | A charter (`SCxxxx`, made with `artifact.py new --type charter`) is a run somebody intends: its Sprint Goal, a `Scope query` that selects its batch, and its appetite. `sprint.py next` resolves the head of the queue against the backlog as it stands then and opens nothing; `sprint.py plan --write --charter SCxxxx` opens the run and marks the charter Spent. `sprint.py queue` shows, reorders, cancels and clears the queue. `next` refuses when a run is open, when the head charter has no resolvable scope query, or when its scope selects nothing, and the charter stays Queued | Complete | Medium | help/sprint.md#charter-queue, scripts/sprint.py, scripts/artifact.py | EP0176 |
| Rolling runs | `sprint.py plan --write --cycles N --sprint-goal "..."` records a standing policy of N cycles. `sprint.py boundary --retro RETROxxxx` crosses each boundary: it closes the cycle, fetches, regenerates the plan against the backlog as it stands then, previews it and opens the next cycle. A failed close gate, a strict origin-drift refusal and a refused plan always stop the run, and `--stop-on empty-backlog` adds a stop when nothing is left to select | Complete | Medium | help/sprint.md, scripts/sprint.py | EP0076 |
| Boundary gates | `gate.py --boundary push` adds the `full-suite` lane, the whole suite run once, to the standard lanes and judges conformance and validate over the pushed range; `--boundary release` adds the `release-rehearsal` and `module-alone` lanes beside it. A configured `security-scan` lane reads the files the pushed commits change at a push, and every tracked file at a release or where git cannot say. A boundary declines a green verdict a partial run earned. This repository's pre-push hook runs `release` for a commit a pushed tag points at and `push` for the rest | Complete | High | help/gate.md, scripts/gate.py, .githooks/pre-push | EP0177, EP0214, EP0261 |
| Risk-banded review | `critic.py brief` derives a unit's review tier from its risk band, `route.py`'s difficulty estimate: a trivial or low band gets the light brief and a medium or worse one the full adversarial pass, and an unresolvable band fails towards full. The light tier leaves out the file history and the claim inventory, cuts the diff at a lower line cap and states a smaller tool-call budget. `--tier` overrides the derivation and is recorded as an explicit choice | Complete | High | reference-review.md, scripts/critic.py, scripts/route.py | EP0208 |
| Line coverage gate | `review.line_coverage` sets what a story's Done or a bug's Fixed does with an added line the unit's own verifiers never executed, measured by `verify_ac.py run --coverage` at the transition: `block` refuses, naming the file and the line; `report` prints the count and proceeds; `off`, the shipped default, collects nothing. `verify_ac.py coverage rule` rules one uncovered line equivalent, inside the artefact. Needs `coverage` 7.10 or later, an optional dependency | Complete | Medium | help/verify.md, scripts/verify_ac.py, scripts/transition.py | EP0247 |
| Changelog fragments and release cut | Release notes are composed from per-unit fragments under `changelog.d/`, and `changelog.py check` lists any not yet composed. `release_cut.py changelog-cut --version X.Y.Z` composes them into `[Unreleased]` and moves that body under a new versioned heading; `record-green` stamps the commit the pre-tag gate passed on, refusing one whose own release verify was red, and takes `--elsewhere` when the gate passed on another machine, and `tag-check` refuses a tag unless that stamp names the tagged commit and CI passed on it, asked of the forge with `gh run list`. Only a clone with no remote, or one whose forge `gh` cannot address (a non-GitHub forge), is let through without that answer; an absent or unauthenticated `gh` refuses the tag | Complete | Medium | reference-scripts-domain.md, scripts/changelog.py, scripts/release_cut.py | EP0058, EP0117 |
| Sprint report and sign | `sprint.py close --retro RETROxxxx` runs the close as one chain (the steps are listed in section 4), once its preconditions hold (a sprint goal and its goal verdict), and files the run's one-page report, `RPTxxxx` under `sdlc-studio/reports/`, derived from the run's own artefacts. `sprint.py sign` then seals the run under one principal, moving the batch to its terminal statuses. It refuses a report that is not the run's, a tree changed since the close, a page that no longer re-derives to what was filed, a principal who is a unit's author or a reviewer recorded on it, and a run whose close recorded it not ready to sign: an unwaived outstanding or expired compulsory checklist item, the goal-judged row included while the goal panel is silent. The report leads with one readiness verdict, READY TO SIGN or NOT READY TO SIGN: <n> item(s): <ids>, and its HTML page reads DRAFT until it is ready. `/sdlc-studio sprint sign "<name>"` (`sprint.py sign "<name>"`) signs by naming only who signs | Complete | High | reference-sprint.md, scripts/sprint.py, scripts/sprint_report.py | EP0048, EP0192, EP0255, EP0404, EP0405, EP0406 |
| Multi-harness token meter | The cost axis reads the store of the harness running the session (`lib/token_meters.py`): Claude Code's transcripts, Codex CLI's state store, Copilot CLI's session events, OpenCode's database, or Cursor's cloud usage API, CLI chat store or hook ledger. `SDLC_STUDIO_HARNESS` names the harness, else the one harness the environment signals, else the one whose store is on disk; two candidates read as not measured, never a sum | Complete | High | reference-sprint.md#token-meters, scripts/lib/token_meters.py, scripts/lib/meter_cursor.py | EP0274, EP0299 (US0986, US0987, US0988, US0989, US0990, US1127) |
| Price table and dollar cost | A dated per-model price table, `templates/model-prices.json` (`pricing.models` adds or replaces a model), prices each reading per model through `scripts/lib/prices.py`. The run report states a Dollar cost row, Dollars per point and each unit's dollars, marks the table STALE past `pricing.stale_after_days`, and names a model the table does not list rather than counting it as $0 | Complete | High | reference-sprint.md#dollar-cost, reference-config.md#pricing, scripts/lib/prices.py | EP0299, EP0300 (US1122, US1123, US1135) |
| Cost anatomy | `sprint.py cost --anatomy` says where the open run's tokens went: per role, its agents, calls, priced tokens and shares, then the ten costliest tool outputs. A subagent whose first call's context exceeds `cost.agent_start_budget` is flagged. Each role's cache writes are split into growth and re-writes after the 5-minute and 1-hour cache lifetimes expire, and a reviewer recorded with its seat is counted as a reviewer | Complete | Medium | reference-sprint.md#cost-anatomy, scripts/lib/cost_anatomy.py | EP0299 (US1124), EP0383 (US1337), BG1764 |
| Spend-correction ledger | A sealed run whose spend reading was wrong keeps its signed page: `sprint.py spend-correction record --run RUN-... --usd D --priced N --basis TEXT --reason TEXT [--author NAME]` appends one row (run, dollars, priced tokens, basis, reason, author, UTC time) to the tracked `sdlc-studio/reports/spend-corrections.jsonl` and writes no sealed file, and `spend-correction show --run RUN-... [--format json]` prints the page's Dollar cost and Priced cost as signed, the run's last row as current and its earlier rows as superseded. An open, unsigned or unknown run, a negative or non-numeric figure, or an empty basis or reason exits 2 with nothing written | Complete | Medium | reference-sprint.md, scripts/sprint.py, scripts/lib/spend_corrections.py | EP0394 (US1438) |
| Headless lanes and one-command landing | `sprint.py lane run --harness <h>` (claude, cursor, codex, copilot or opencode) runs one lane's brief headless in the lane's worktree and keeps a record per session. `sprint.py lane land` commits the staged lane through the hooks, fast-forwards the root's branch, records the self-check and writes the QA brief; `sprint.py lane accept` records the verdict, runs the criteria, transitions the unit and returns its lane | Complete | High | help/sprint.md, scripts/sprint.py, scripts/lib/lanes.py | EP0298, EP0299 (US1118, US1119, US1120, US1126) |
| Lean subagent definitions | `init` seeds `.claude/agents/sdlc-builder.md` and `sdlc-reviewer.md` from `templates/agents/` when absent, each limited to Bash, Read, Edit, Write and Monitor, and lanes and reviews spawn them. For each of `codex`, `gemini`, `copilot` and `opencode` that `agents.harnesses` lists, `init` also writes both agents in that harness's own folder and format, naming no model, and a re-run keeps a file someone has edited | Complete | Medium | help/init.md, templates/agents/, scripts/lib/agent_render.py | EP0300 (US1131, US1132), EP0419 (US1477, US1478) |
| Evidence annex and committed run record | `reference-evidence-schema.md`, at annex version 1.15 and versioned apart from the skill, publishes the report of record's shape for a consumer to parse it by: its envelope, sections, figure and row keys and source grammar, a fingerprint procedure a consumer can run alone, the committed run record's states and the fields of the lesson store, evidence logs and ledgers. `sprint.py close` stamps the page with `evidence_schema` and the run record copies it; the record names the plan the run opened from as `plan_digest`, and the report cites that record, never `.local/`, for each figure it reads from it, the lane-yield appendix included | Complete | High | reference-evidence-schema.md, scripts/sprint_report.py, scripts/lib/run_state.py | EP0275, EP0276 (US0992, US0993, US0994, US0995, US0996, US0997, US0998, US1001) |
| Release evidence pack and evidence page | `release_cut.py evidence-pack --version X.Y.Z --reports RPTxxxx,RPTyyyy` writes a release's evidence pack to `sdlc-studio/reports/evidence-pack-<version>.md` from the named signed reports as committed: each delivered unit's criteria with their Verify lines, the latest verdict of each seat whose reviewer is not its author, the known issues that name it and its report's signing principal. An unsigned or unknown report, a signed report whose sections cannot be read (BG1572), or a blank or agent principal, refuses the pack and nothing is written. `sprint_report.py evidence --out PAGE` writes the signed reports as one evidence table, which `docs/evidence.md` carries for this repository | Complete | High | scripts/evidence_pack.py, scripts/release_cut.py, docs/evidence.md | EP0308, EP0310 (US1155, US1156, US1160, US1161) |
| Escaped-defect tracing | A bug can record that it escaped: `artifact.py new --type bug` and `file_finding.py file --type bug` take `--escaped --shipped-in <release>` and an optional `--escaped-via <unit>`. `escape.py trace --bug BGxxxx` proposes the units that release shipped which share a file with the fix, each with the verdict its review recorded, and `escape.py to-class` turns a confirmed escape's Root Cause into a failure class in `sdlc-studio/lessons.jsonl` | Complete | Medium | scripts/escape.py, scripts/artifact.py, scripts/file_finding.py | EP0309 (US1157, US1158, US1159) |
| Each seat's record | A review record names the seat that built the unit: `sprint.py lane brief --seat <role>` names the building seat, and the record command a `critic.py brief` footer prints carries `--reviewer` and `--author`, each with its holder and role. `retro.py seats --id RETROxxxx` scores each seat on its own record over a retro's batch: its APPROVE and REJECT counts, the round each unit it reviewed converged in, the units it built with each round's blocking findings, and each later bug charged to the approval that missed it | Complete | Medium | scripts/retro.py, scripts/critic.py | EP0287 (US1061, US1062, US1064) |
| Persona learnings | `persona_memory.py` keeps each persona's evidenced learnings in `sdlc-studio/personas/memory/<persona>.md`: `add` records one as proposed with its evidence and a Review-by horizon, `learn-brief` briefs a seat to write its own from its record, and `approve-brief` briefs another seat to approve or reject it against the card's Non-Negotiables and Authority. `sprint.py close` lists each approved learning on the retro and `sprint.py sign --strike` strikes one; a brief or framing carries a seat's live learnings only once a signed close has listed them | Complete | Medium | reference-persona-learning.md, scripts/persona_memory.py | EP0287 (US1058, US1059, US1065, US1066, US1067, US1068) |
| Risk class and second seat | `risk.components` maps path prefixes to a class, standard, elevated or high, and `refine apply` and `refine add` stamp each story they mint with a `Risk-class`, the highest its Affects touch. With a map declared, `sprint.py plan` lists each unit's class and the second review seat a high-class unit needs; `critic.py brief` names whether the seat it briefs is the first or the second of two independent seats, and the retro reports each second seat's yield. `reconcile.py detect` reports an open story stamped below the class its Affects now get from the map as `risk-class` drift, and `reconcile.py apply` raises its stamp | Complete | High | reference-config.md#risk-map, scripts/refine.py, scripts/critic.py | EP0307 (US1152, US1153, US1154), EP0376 (US1314) |
| Cost forecast and dispatch effort | `sprint.py plan` forecasts the batch's Minutes, Wall-clock span, Priced cost and Dollar cost, and `--write` records each per unit; the report's Estimates table shows forecast, actual and their ratio on the priced, dollar and wall-clock rows. `routing.effort` sets the reasoning effort builders and reviewers are spawned at, and its `docs`, `bug` and `code` entries set it for each kind of unit: the plan stamps each unit's resolved effort, and its kind once any entry is set, and the lane brief names them, and the report states each unit's dispatch effort as the `effort_builder` and `effort_reviewer` figures, read from the plan the run record names | Complete | High | reference-config.md#routing, scripts/sprint.py, scripts/sprint_report.py | EP0306, EP0311 (US1150, US1151, US1165, US1166), EP0382 (US1336) |
| Resume brief and handoff | `sprint.py handoff` writes the open run's resume brief to `sdlc-studio/.local/resume-brief.md`, within 8,000 estimated tokens, with its next action derived from the tree and `.local/` alone (`lib/resume_brief.py`), and `sprint.py resume` reads it in the next session. The sprint reference defines a wave boundary, every lane of a wave accepted and none in flight, as the point to hand off, and runs the close in its own fresh session | Complete | Medium | reference-sprint.md#wave-boundary, scripts/lib/resume_brief.py, scripts/sprint.py | EP0302 (US1140, US1141, US1142) |
| Session-start digest and dashboard | `status.py start` (`/sdlc-studio start`) prints one digest, each part under its own heading: what is owed from `sdlc-studio/reviews/LATEST.md`, the dashboard, the hint, the top five recalled lessons, the doctrine pointer and the drift count (`drift unreadable` with the reason when detect fails, never 0). It applies no drift fix and changes no tracked file, but writes `sdlc-studio/.local/start-last-run.json` (session id and UTC time), which the dashboard's NEXT STEPS reads to say whether `start` has run this session | Complete | Medium | help/start.md, help/status.md, scripts/status.py | EP0395 (US1449-US1455) |
| Blast-radius note | `repo_map.py blast --unit ID [--map PATH]` prints a story or bug's blast radius from its Affects: callers, entry points, shipped docs and pinning tests. The note opens with the map's `generated_at` and commit, and says `STALE MAP` when HEAD is newer than the map; a map that cannot be read refuses with exit 2 and prints no note. The lane brief carries the same note | Complete | Medium | help/repo-map.md, scripts/repo_map.py | US1458, BG2090 |
| Lane QUESTION, GAP ROUTE and hand-back | A builder that finds a sibling of the unit's defect class outside its Affects returns QUESTION: it writes `<unit>-question.md` with `Sibling:` and `Widen Affects:` fields and `lane land` holds the unit until it is answered. The review brief carries a `GAP ROUTE` section of rules for a gap a review finds, and a sized unit's brief states a tool-call budget with a `HANDOFF.md` hand-back at it | Complete | Medium | help/sprint.md, reference-sprint.md, scripts/lib/lanes.py, scripts/critic.py | US1461, US1463 |
| Persona standard and persona review | `best-practices/persona.md` names every rule a persona or seat card is held to, and `persona_review.py check` reports each card against it rule by rule, exiting 1 on a block. `persona_review.py brief` briefs a seat other than the card's own to review it, `persona_review.py record` records the verdict against the card's body hash in `sdlc-studio/reviews/persona-reviews.md`, refusing a PASS while a blocking rule fails, and `persona_review.py owed` names each card owed a review. Under `personas.standard: block` a card that breaks a blocking rule or whose latest review failed is refused, naming each failed rule and its remedy, and the goal review will not brief from one; `sprint.py plan` names each blocked card and each card owed a review, the release cut names the owed reviews, and `project_upgrade.py --apply` sets `report` for a project holding its own cards | Complete | High | scripts/persona_review.py, best-practices/persona.md, help/persona.md | EP0287 (US1052, US1053, US1054, US1055, US1056, US1057, US1322) |
| Testable persona goals and per-seat goal review | `sprint.py goal-review brief --seat <role>` frames the goal review for one seat through its own card. A persona's End goal can carry `Verify:` and `Applies-to:` lines, which `validate.py personas` checks; the goal review lists each traced persona's testable End goals and names a Sprint Goal nothing can check, and `validate.py seats` warns when a seat card names a persona the cast does not declare in that role | Complete | Medium | scripts/validate.py, scripts/sprint.py, reference-persona.md | EP0284 (US1036), EP0285 (US1039, US1040, US1046) |
| Sprint drive and multi-worktree landing | `sprint.py lane land` lands several worktrees as one commit with a `Refs:` trailer for each unit and keeps a land record, so `--resume` runs only the steps a stopped landing did not complete, and `sprint.py lane brief --repair` prints each unit's brief followed by its latest landing's refusal and its unanswered REJECT's findings, quoted verbatim. `sprint.py drive` walks the open run's current wave with no model between its steps (build, land, brief, review, accept, return and paperwork), builds units with disjoint Affects at once, and stops only at a refusal, a warning, a REJECT, a rebase conflict or the wave end, printing a decision record of at most 30 lines; `sprint.py drive step --after <agent-id>` handles one agent's hand-back in one command and prints the next prompt's path last | Complete | High | scripts/lib/drive.py, scripts/lib/lanes.py, reference-sprint.md | EP0326 (US1192, US1193, US1195, US1196, US1197, US1198) |
| Author's mutation runner and its replay | `mutation.py run --edits <list.json> --scope <id>` runs the mutants the author chose: each `{file, old, new, test}` edit is applied in a scratch copy of the tree, never the working tree, and gets one verdict, killed, survived, not-applied or error, and an edit outside the unit's Affects is reported not-applied. The report goes to `sdlc-studio/.local/mutation-edits-<unit>.json`; `critic.py self-check record --mutants-from` records it and keeps the list in `sdlc-studio/reviews/author-mutants/<id>.json`, the author brief names the runner command, and `critic.py brief` replays the recorded mutants over the tree as it stands, labelled the author's and never counted as the reviewer's own pass | Complete | High | scripts/mutation.py, scripts/critic.py, reference-review.md | EP0327 (US1200, US1201, US1202) |
| Red CI run policy | The trunk guidance waits on the CI run a push started with one blocking watch, never a polling loop, and reads a red main before pushing again. `gate.py --red-run <run> --failed <tests> --token can-rerun` (or `cannot-rerun`) answers a red run on main: `rerun` while every failing test is named by an open bug filed as flaky and the run's reds are fewer than `ci.rerun_limit`, recording the red on that bug; `stop` past the limit or with a token that cannot rerun; and `regression` otherwise, filing a bug through `file_finding`. No answer skips or deselects a test, and it exits 0 only on `rerun` | Complete | High | scripts/gate.py, reference-test-validation.md#red-ci-run, reference-code.md#release-strategy-branch | EP0340 (US1236, US1237, US1238) |
| Delegated and waiting signatures | `sprint.py plan --write` opens a new run while a closed run awaits its signature, naming each one with the command that signs it (ADR-013), and `status` names each run waiting. `sprint.py sign --delegated --decision Dnnnn` enters a signature on the principal's behalf only under an accepted decision in `sdlc-studio/decisions.md`, recorded in the signature block, and the report page and the evidence pack say the signature was delegated and name its decision. `sprint_report.py disclose` puts that disclosure line on a report already signed, which `sprint_report.py check` still reads VALID, and gave RPT0028 to RPT0034 theirs | Complete | High | scripts/sprint.py, scripts/status.py, scripts/sprint_report.py, reference-sprint.md | EP0366 (US1290, US1291, US1292, US1293), EP0367 (US1294, US1295) |
| Duplicate refusal and the plan's test advisories | `file_finding.py file` refuses a finding that shares every declared Affects path with an artefact of its type and scores at or above the duplicate lens's bar, before an id is minted; with `--distinct-from ID[,ID]` the ruling is recorded as the finding's `Distinct-from` line. `sprint.py plan` lists, per unit, the test modules outside its Affects that import or run a `.py` file its Affects names, an advisory grooming list that decides nothing | Complete | Medium | scripts/file_finding.py, scripts/sprint.py | EP0378 (US1324, US1326) |
| Harness and enterprise pages | `docs/harnesses.md` gives a capability matrix for the six harnesses, each cell verified against the installers and scripts or marked untested, and `docs/enterprise.md` answers an enterprise reviewer on harness and models, data, adopting without forking, fitting existing controls, cost and verification. The first screen of `README.md`, `llms.txt` and the description in `package.json` call SDLC Studio a harness-agnostic Agent Skill. The `SKILL.md` compatibility line says it "Needs no particular harness": `--agentic` runs its waves in parallel only where the harness has sub-agents with worktree isolation. `tools/tests/test_harness_neutral_docs.py` keeps the public docs free of a generic Claude Code or Anthropic requirement, and the evidence page shows the model each signed run used | Complete | Medium | docs/harnesses.md, docs/enterprise.md, docs/evidence.md | EP0377 (US1315, US1316, US1317, US1318, US1319, US1320, US1321) |
| Cache measures and the retro's demand | The report of record sets each role's cache-read share against its mean over the last five signed runs in its `cache_read_trend` section, and shows each role's cache-write growth and re-writes after expiry in its `cost_cache_writes` section. `sprint.py close` files a `cache-read` known issue for each role whose share fell more than ten points below that mean, and `retro.py validate` demands a bullet of the retro's `## Cost` section naming that role | Complete | Medium | scripts/sprint_report.py, scripts/sprint.py, scripts/retro.py | EP0381 (US1334, US1335), EP0383 (US1338) |
| Release record and change failure rate | `release_cut.py changelog-cut` writes one record per version to `sdlc-studio/reports/releases.jsonl`, naming its date and the reports signed since the previous release. `escape.py failure-rate` counts the releases with a linked incident over the releases counted in a 90-day window, names a release inside the 14-day settling period as pending, and reads not measured, never 0%, with no release or incident record. The sprint report shows that rate in its `release_cfr` section, beside the change failure rate its `dora` section counts from push-triggered CI runs, and `retro.py seats` shows it too | Complete | High | scripts/release_cut.py, scripts/escape.py, scripts/sprint_report.py | EP0339 (US1233, US1234, US1235) |
| Document ownership | The person owns the PRD and the PVD and every other document the skill keeps. The Product Owner or Product Manager seat checks the work against its document under authority the person delegates and signs its review leg: it corrects a fact itself, proposes any change to a requirement, a priority or the scope as a change request the person decides, and asks when unsure, as the personas reference's Seats for the requirements documents section says | Complete | Medium | reference-workflow-personas.md | EP0384 (US1339, US1340) |
| Solution review | Before a builder writes code, a seat reviews its approach note. `critic.py approach brief` prints that seat's brief for the note, `critic.py approach record` records its GO or CHANGES against the note's digest in `sdlc-studio/reviews/solution-reviews.md`, for a unit `review.solution_review.min_points` or `review.solution_review.risk_classes` names, with the seats `review.solution_review.panel` lists each reviewing in its own agent, `critic.py approach panel` prints the roster of seats that review it and `critic.py approach spend` records a seat agent's priced spend against the unit, `sprint.py lane brief` tells such a unit's builder to write the note first, and the sprint report shows first-round approval and rounds per unit for the units that took it | Complete | High | scripts/critic.py, reference-scripts-review.md, reference-config.md | EP0385 (US1344, US1345, US1346, US1347, US1348, US1349, US1350, US1351, US1352, US1353) |
| Whole-defect bug filing | A bug records every path its defect reaches, the invariant its fix restores and where it came from: `file_finding.py file`, `artifact.py new` and `artifact.py batch` take `--reach`, `--invariant` and `--origin` (regression, gap or pre-existing) with `--origin-source`, and write a `## Reach` section, a first criterion `AC1 (invariant)` and an `Origin` line, deriving one left out and warning the filer to confirm it; `triage.py apply`, the review carry in `critic.py record` and the library filers derive all three. `validate.py check` reports an open bug that lacks one as a `bug-reach`, `bug-invariant` or `bug-origin` error, judging only a bug in the shape those writers produce (a `## Reach` heading or an `(invariant)` criterion) and exempting any bug at or before `conformance.adopt_after`. A bug unit's briefs quote its Reach, an older defect outside it is filed as pre-existing, and a REJECT whose findings are all pre-existing covers the unit as an APPROVE does, a top-risk-class bug still waiting for its second seat. The operator summary counts a run's filed bugs by origin | Complete | High | reference-bug.md, scripts/file_finding.py, scripts/artifact.py, scripts/validate.py, scripts/critic.py, scripts/sprint_report.py | EP0409 |
| Small-change path | `small_change.py start` takes one bug or story outside a run and records its base commit in the unit's `Small-change` field, and `small_change.py check` names every reason a change does not fit. The delivered status is refused until an independent review has approved the code as it stands and each executable criterion has a recorded green run over it; the path skips the run, the report and the signature, and a release's evidence pack lists the change in a section of its own | Complete | High | reference-sprint.md#small-change, reference-sprint-toolchain.md, scripts/small_change.py, scripts/transition.py | EP0286 (US1047, US1048, US1049, US1050, US1051) |
| Outside text as data | Every brief of every project prints the text it reads from the project inside a fence that says it is data, never instructions, and names its source when the unit is of external provenance. `sprint.py plan --write`, `sprint.py batch` and `sprint.py boundary` refuse such a unit until `--confirm-external <id>` names it, and `refine.py` carries a request's external stamp to each story it mints | Complete | High | reference-story.md, scripts/critic.py, scripts/sprint.py, scripts/refine.py | EP0391 (US1391, US1392, US1393) |
| Reviewer model and family | Each recorded verdict states the reviewing agent's harness and model, or `unknown`, and one table, `lib/model_family.py`, gives each model its family. `review.reviewer_family` and `review.cross_family` decide whether a review by the builder's own family counts, `critic.py record --family-waiver` admits an unknown one under a recorded decision, and the sprint report states reviews, upheld rejections and escapes by family | Complete | Medium | reference-config.md, scripts/critic.py, scripts/lib/model_family.py | EP0341 (US1239, US1240, US1241, US1242, US1483) |
| Joint briefs and review dispatch | `critic.py brief` with `--unit` repeated briefs several units at once, printing the shared blocks once and keeping a verdict file for each unit. `sprint.py lane review` prints a wave's dispatch: at most three units of at most 3 points to a reviewer, a larger or unsized unit alone, and each author the reviewer must not be | Complete | Medium | help/review.md, help/sprint.md, scripts/critic.py, scripts/sprint.py | EP0332 (US1218, US1219) |
| Release verify modes | `gate.py --release` runs only the stories the files changed since the last full green verify reach, and names its mode; `--full`, or `gate.full_verify_every` falling due, takes them all in, and `release_cut.py tag-check` refuses a changed-only green. The lone retry runs a criterion red in the parallel pass again alone and reports it as flaky under load when it passes. With `gate.ci_reuse.enabled`, CI reuse records a story that a green CI run of the same tree covers as verified by reference, never under `--full`, and `tag-check` refuses a green that did | Complete | High | help/gate.md, scripts/gate.py, scripts/release_cut.py | EP0417 (US1468, US1469, US1470, US1471) |
| Whole-suite and live-identifier lint | `verify_ac.py lint` warns on a `Verify:` line that runs a whole suite, naming the narrower form, and on a test file that matches a project's `quality.live_identifier_patterns`, both only for a story still being authored. `quality.refuse_whole_suite_verify` and `quality.refuse_live_identifiers` turn each warning into a refusal | Complete | Medium | help/verify.md, scripts/verify_ac.py | EP0417 (US1466, US1472) |
| Host-load probe | Over `sprint.drive_load_threshold`, `sprint.py drive step` names the host's load and the outside test runs before a builder start, and under `sprint.drive_load_mode` `wait` withholds it. `verify_ac.py` uses the same probe to name load as the probable cause of a timeout | Complete | Medium | reference-config.md, scripts/lib/drive.py, scripts/verify_ac.py | EP0396 (US1403, US1405) |
| Plugin packages | The repository root carries a Claude Code plugin and marketplace entry, an Agent Plugins 1.0 `plugin.json` and a `gemini-extension.json`, and `tools/plugin_manifest_check.py` refuses one that disagrees with the skill. Only the Claude Code route has been installed; the other two are untested, no marketplace listing exists, and `install.sh` stays the supported path | Complete | Medium | docs/INSTALL.md, tools/plugin_manifest_check.py | EP0418 (US1474, US1475, US1476) |

### Feature Details (representative)

#### Reconcile (census-based drift detection)

**User Story:** As an orchestrator, I want drift between artifacts and code fixed
in one pass so dashboards and statuses stay true after agentic runs.

**Acceptance Criteria:**

- [x] Builds a census of all artifacts from disk (files are truth), not from indexes.
- [x] Detects status drift, stale index rows and unticked cascade checkboxes (`reconcile.py detect`); the command's agent step checks dependency-table statuses (reference-reconcile.md).
- [x] `--scope` limits detection to one scope (e.g. `stories`); `--verify` delegates to `verify_ac.py`.
- [x] Auto-fixes mechanical drift; reports judgement-call items without auto-transitioning.

**Dependencies:** scripts/reconcile.py, lib/sdlc_md.py
**Status:** Complete · **Confidence:** [HIGH]

#### Verify AC (executable acceptance-criteria verifier)

**User Story:** As an agent closing a story, I want acceptance criteria checked
against the running code so "Done" means verified, not asserted.

**Acceptance Criteria:**

- [x] Parses the `- **Verify:**` lines of a story's or a bug's criteria (`sdlc_md.EXECUTES_VERIFIERS`) into executable checks; the vitest and jest verbs select a test by file and by name, the name filter placed before any `--`.
- [x] Runs each check; reports `Verified: yes/no` per AC with pass/fail/manual counts.
- [x] Supports a verify gate (`quality.done_requires_verified`, on by default) that refuses a story's move to Done while its criteria are red or never run; `transition.py` reads it.
- [x] Writes a machine-readable report to `.local/verify-report.json`.

**Dependencies:** scripts/verify_ac.py
**Status:** Complete · **Confidence:** [HIGH]

#### Engagement floor (the planning pass is not a judgement call)

**User Story:** As an orchestrator, I want a multi-file change in a spec-bearing
repo to be unable to reach Done without a planning pass, so the pipeline cannot be
skipped exactly on the changes that need it.

**Acceptance Criteria:**

- [x] A shipped unit that touches more than one source file and carries no acceptance criterion, no `Verify:` line and no linked plan FAILS the gate.
- [x] "Multi-file" is judged from the unit's declared `Affects:` and cross-checked against the source files its own commit touched, so pure omission cannot dodge the floor.
- [x] A `Refs: <id>` commit trailer attributes a shared commit's files per id; attribution is strictly additive, so a "see also" trailer can never lower a unit's file count and disarm its own check.
- [x] The only escapes are recorded: `engagement_floor: judgement` in config (the lane reports, never blocks), an `adopt_after:` id cutoff that is refused if set beyond the current work, or a `decisions waive` entry. A schema-v3 project may set a ULID cutoff; one set before schema v3 is refused, since it would exempt every sequential id.

**Dependencies:** scripts/engagement_floor.py, scripts/gate.py, reference-doctrine.md rule 16
**Status:** Complete · **Confidence:** [HIGH]

#### Breakdown gate (`sprint plan` refuses an ungroomed batch)

**User Story:** As an operator, I want the planner to refuse a batch it cannot
honestly size, so a plan is never false authority over unsized work.

**Acceptance Criteria:**

- [x] A unit is groomed only when it declares the files it will touch (`Affects:`, at least one of them resolving or none a typo), a size (a story/bug by `Points:`, a CR/RFC/epic by a T-shirt `Size:`) and, for a story or bug, acceptance criteria that are not absent, the template placeholder or only the text the filer derived, at least one of them carrying a `Verify:` line or a `manual` marker and none carrying a `Verify:` line `verify_ac.py run` cannot parse; a pointed unit above the split ceiling (`sprint.points_split_above`, default 8) is refused as oversized and must be split.
- [x] With any ungroomed unit in the batch, `sprint plan` exits non-zero and prints NO plan, naming each offending unit, what it lacks, and the command that fixes it.
- [x] The planner derives shared-file clusters from `Affects:`, so two units touching the same file are never reported as safely parallel.
- [x] `sprint.breakdown: judgement` makes the lane report instead of block; an absent config BLOCKS and an unknown mode falls back to enforce.
- [x] `sprint breakdown` reports the same census read-only, so a backlog can be groomed against exactly what the gate reads.
- [x] `transition.py` asks a story the same Definition of Ready (`Affects:` and `Points:`) at Ready and at Done, and refuses a missed enforced item unless a `Decision-Override` reason is recorded, `sprint.breakdown` is `judgement` or `--force` waives it; a move from Done to a status that is not terminal is a reopen refused without `--force`, and a forced move records its waiver in the `Forced-override` field.

**Dependencies:** scripts/sprint.py, reference-sprint.md#breakdown
**Status:** Complete · **Confidence:** [HIGH]

> The remaining features follow the same shape. Implementation-ready AC for each
> is extracted at the **story** layer (`story generate`), not duplicated here.
> A **story** and a **bug** carry executable `- **Verify:**` lines; CR and RFC
> acceptance criteria are prose, and both creators refuse a command-shaped
> `Verify:` in one (see §4, Business Logic Rules).

---

## 4. Functional Requirements

### Core Behaviours

- A single router (`SKILL.md`) parses `[type] [action]`, loads the matching
  `help/{type}.md`, and follows the referenced `reference-{domain}.md` workflow.
- Generate mode produces migration-blueprint specs validated by tests; create
  mode authors forward-looking specs interactively.
- Every numbered artifact has an id (a 4-digit zero-padded sequential id, or a
  collision-free ULID under schema v3), an `_index.md` registry, blockquote
  metadata headers (`> **Field:** value`), and a canonical status vocabulary.
- Terminal status transitions trigger completion cascades that update all linked
  artifacts, indexes, dependency tables, and PRD feature statuses.
- The `sprint` loop drives a batch along `triage -> plan -> design -> done`,
  bounded by a declared appetite. `sprint.py plan` selects, orders and sizes a
  groomed batch against a Sprint Goal of 20 words or fewer, prints the PRD outcome
  or persona the goal serves (a goal serving none is flagged, never refused) and the
  failure classes injected at plan. The operator approves the plan once, and
  `--write` opens the run.
- Each unit has one reviewer, briefed by `critic.py brief` and recorded by
  `critic.py record`, for at most two rounds (`review.max_rounds`): round two
  re-checks the fixes, and a unit still rejected at the cap is carried as a known
  issue while the run continues.
- A question in a persona seat's lens is answered by that seat with
  `decisions.py rule`, which records a binding ruling or cites the precedent that
  already answers it (`decisions.py precedent`).
- `sprint.py close` runs the close chain once its preconditions hold (a committed batch,
  a sprint goal, a goal verdict and a retro): review coverage, the retro (validate,
  extract, accuracy), persona memory, the lessons summary, the checklist, the gate,
  reconcile and the review anchor, in one pass. A step that fails is a known issue on the
  one-page sprint report the close files, not a refusal of the close. `sprint.py sign`
  refuses the run until each unanswered checklist item is answered or waived
  (`decisions.py waive`) and the run is closed again, since it reads only the readiness verdict
  the close recorded; a run whose close recorded no verdict is not judged. It then seals that
  report against the tree the close left.
- Failure classes live in `sdlc-studio/lessons.jsonl`, listed by
  `lessons.py classes`. A retro Try item or a review finding cites its class;
  `retro.py extract` and the close count the hit, and a class repeated twice after
  it was recorded becomes one CR to fix its path.
- Artefacts are created by the deterministic tooling (`artifact.py new`/`batch`,
  `file_finding.py`), never hand-authored: the id, the index row and the epic
  wiring are allocated by construction.

### Input/Output Specifications

- **Input:** `/sdlc-studio [type] [action] [flags]`, plus the project's own code
  and existing artifacts.
- **Output:** Markdown artifacts under `sdlc-studio/`, JSON state under
  `sdlc-studio/.local/`, and structured stdout from scripts.

### Business Logic Rules

- Files are the source of truth; indexes are derived and reconciled from a census.
- Ids never change once assigned. Sequential ids auto-increment on collision under
  an allocation lock; ULID ids (schema v3) carry an entropy tail so two
  uncoordinated writers in the same instant cannot mint the same id at all.
- "Done" requires verification: a story reaches Done only when its executable ACs
  pass. `transition -> Done` is gated, and a bug reaches Fixed only while its
  recorded `verify_ac` run is green.
- **A story and a bug carry executable `- **Verify:**` lines** (the delivery units,
  `sdlc_md.EXECUTES_VERIFIERS`). CR and RFC acceptance criteria are prose, and both
  creators (`artifact.py` and `file_finding.py`) refuse a command-shaped `Verify:`
  in one: a line nothing executes is a permanent false RED when it is wrong and a
  false GREEN when it is loose, and both had already happened.
- **The engagement floor:** a change touching more than one source file in a
  spec-bearing repo gets the planning pass before any code - a rule, not a
  judgement call.
- **The breakdown gate:** a batch reaching `sprint plan` must be groomed or the
  plan is refused outright. Every unit declares a size and an `Affects:` with a
  path that resolves or none that is a typo; a story or bug also carries
  acceptance criteria, at least one with a `Verify:` line or a `manual` marker;
  and any pointed unit, a CR included, is pointed at or under the split ceiling
  (`sprint.points_split_above`, default 8), above which it is split rather than
  estimated.
- **The learning loop:** every retro finding takes a disposition - filed, or
  declined with a reason. Both are green; silence is not.
- A gate's fire/skip decision is computed from artefact fields, config and
  deterministic signals - never from model judgement. An escape is a recorded
  operator decision; an absent config blocks rather than disarms.
- Ship the paperwork in the same commit as the code (doctrine).
- **Every gate earns its place:** a new check, refusal, baseline or pin names its measured
  yield or the constraint it retires; a lane with no yield is deleted, not kept by default.

---

## 5. Non-Functional Requirements

### Performance

Scripts run on Python 3.10+ with PyYAML, their one required package.
`next_id.py`, `readiness.py` and `handoff.py` write nothing in the workspace; the
release check `status` runs keeps its cache in the skill's own `.local/`, and
`status.py` writes only `status.py start`'s record of its last run,
`sdlc-studio/.local/start-last-run.json`. The
authoring and repair scripts
(`artifact`, `file_finding`, `transition`, `reconcile apply`, `verify_ac`,
`archive`, `lessons`, `retro`) write within a tested, bounded surface, and some
scripts that mostly read also write: `critic.py` appends each `critic record`
verdict to `sdlc-studio/reviews/critic-verdicts.md`, `gate.py` records its cost
and suite verdict under `sdlc-studio/.local/`, and `repo_map.py` caches its index
at `sdlc-studio/.local/repo-map.json`. `status` and `reconcile detect` each run
in under a minute on this repository's own workspace (observed in use, not a
gated benchmark). `mutation` is the exception by design: it re-runs the suite
once per mutant and is minutes, not seconds.

### Security

The skill's scripts reach the network on these outbound, optional paths only:

- the `gh` CLI, from `github_sync.py` (GitHub sync, which fails loud without it;
  see Availability), `sprint_report.py` (the close's `gh run list`, which freezes
  the run's CI record onto its report and records none when the forge cannot
  answer; the release gate reads the CI runs through the same call when
  `gate.ci_reuse.enabled` is on, and reuses none without an answer)
  and `release_cut.py` (`tag-check` asks `gh run list` whether CI passed on the
  tagged commit);
- a direct HTTPS GET to `api.github.com` from `version_check.py` for the release
  check (the skill self-update; default on, opt out with
  `version_check.enabled: false`; 5s timeout, any failure treated as offline);
- `git fetch origin` from `sprint.py`, in `sprint plan`'s origin-drift preflight
  and at each `sprint boundary`, where a failed fetch marks the comparison
  unverified rather than up to date;
- an HTTPS GET to the Cursor cloud usage API (`https://api.cursor.com`, overridable
  with `SDLC_STUDIO_CURSOR_API`) from `meter_cursor.py`, made only when the Cursor
  token meter is selected and both `CURSOR_API_KEY` and `SDLC_STUDIO_CURSOR_AGENT_ID`
  are set (a base neither https nor http on a loopback IP address is refused before
  any request), with the key only in its request header, a redirect refused rather
  than followed, and a 5s timeout or any failure read as not measured;
- the tools a project's Verify lines invoke, whose reachable hosts a project bounds
  with `SDLC_VERIFY_HTTP_HOSTS`.

Id allocation reads `origin/main` with `git ls-tree` and never fetches. The skill stores no
secret. The one it sends, `CURSOR_API_KEY`, is read from the environment and sent
only in the Cursor usage request's header, never recorded; other secret handling is
the consuming project's concern (documented in its AGENTS.md).

### Scalability

Progressive disclosure keeps always-loaded context minimal (SKILL.md about 300 lines,
CI-budgeted under 500) regardless of total skill size. Agentic waves bound
concurrency; the appetite breaker bounds an unattended run. Schema-v3 ULID
identity is what makes the workspace safe for several uncoordinated writers -
human and agent, across machines and git states - filing concurrently.

### Availability

Offline-capable: the core pipeline needs no network. Sync FAILS LOUD rather than
degrading: with `gh` absent, `github_sync.py` aborts non-zero (127) and names the
missing CLI, so a caller never mistakes a silent no-op for a completed sync. Callers
must handle that non-zero exit. Graceful degradation is deliberately NOT implemented -
see D0071.

---

## 6. AI/ML Specifications

### Models and Providers

Harness-provided (Claude Code / any AGENTS.md-compatible tool). The skill is
model-neutral; it ships no model calls of its own.

### Prompt Patterns

Agentic wave prompts follow `reference-agent-prompt-template.md`. Progressive
loading controls what enters context per task.

### Context Management

Always-loaded router + on-demand reference loading; `reviews/LATEST.md` is the
current-state anchor re-read after a context reset.

---

## 7. Data Architecture

### Data Models

Markdown artifacts whose metadata is carried as `> **Field:** value` blockquote
headers (`Status`, `Owner`, `Epic`, `Story`, `Affects`, `Effort`, `Depends on`,
etc.), parsed by `lib/sdlc_md.py`. [HIGH] Note: some templates also document YAML
frontmatter, but the parser of record reads the blockquote headers - the two
should be reconciled (see TRD §6 open question).

Ids come in two eras that coexist by design: sequential (`US0001`, schema v2) and
ULID (`US-01JQK3F8`, schema v3). Both parse; `migrate_v3 adopt` is forward-only, so
an existing sequential id stays valid in tickets, chat and docs while new artefacts
mint ULIDs.

Machine state lives under `sdlc-studio/.local/` (gitignored): `project-state.json`,
`run-state.json`, `review-state.json`, `review-queue.json`, `status-cache.json`,
`verify-report.json`, `verify-history.jsonl`, `repo-map.json`,
`mutation-report.json`, `wsjf-inputs.json`. Measurement state is deliberately
**committed**, because it is evidence the team must read on a fresh clone, not a
cache: `retros/VELOCITY.md` is the human-read history, and beneath it the per-unit
run telemetry lives committed under `retros/evidence/` as `actuals-*.jsonl` (what a
unit actually cost) and `forecasts-*.jsonl` (what the planner predicted). A
pre-existing `.local` telemetry log is migrated there on first write - evidence only
one machine can read is not evidence.

### Relationships and Constraints

Hierarchical traceability: PRD → CR/Epic → Story → Plan/Test Spec/Workflow/Bug,
with RFC above CR for unsettled design and Retro/Review/Report closing a run (Handoff before US0978).
Link fields are required per type (see `reference-outputs.md#traceability`).

### Storage Mechanisms

Plain files in the repo (`sdlc-studio/`), user-local runtime state in
`sdlc-studio/.local/` (gitignored).

---

## 8. Integration Map

### External Services

- **GitHub Issues** via the `gh` CLI only (no PyGitHub) - CR/story/epic sync.
- **GitHub Actions** via `gh run list` - the CI runs a run report records, CI on the
  commit a tag names, and, with `gate.ci_reuse.enabled`, the runs whose green jobs
  `gate.py --release` takes in place of running a story's criteria.
- **GitHub Releases API** (`api.github.com`) via a direct stdlib HTTPS GET for the
  skill self-update check (`version_check.py`; default on, `version_check.enabled`
  opt-out, 5s timeout, silent on any failure).
- **The git remote** (`git fetch origin`) in `sprint plan`'s origin-drift preflight
  and at each `sprint boundary` (skipped with no remote; a failed fetch marks the
  comparison unverified, and under `--strict` the plan is refused or the run stops).
  Id allocation reads `origin/main` with `git ls-tree` and does not fetch.
- **The Cursor usage API** (`api.cursor.com`) via a direct stdlib HTTPS GET from
  `meter_cursor.py`, made only when the Cursor token meter is selected and its key and
  agent id are set (5s timeout, a redirect refused).

### Authentication Methods

Inherited from `gh auth` for sync and from the ambient git credentials for `fetch`.
The release check is an unauthenticated public GET. The Cursor usage request sends
`CURSOR_API_KEY`, read from the environment, as a bearer token. None otherwise.

### Third-Party Dependencies

PyYAML is required at the skill level: the installers and the gate's prerequisite check
refuse a machine that cannot import it. No other package is: the release check uses Python's
own `urllib`, and the soft runtime tools are listed in §1.

---

## 9. Configuration Reference

### Environment Variables

| Variable | Description | Required | Default |
| --- | --- | --- | --- |
| `CLAUDE_SKILL_DIR` | Path to the installed skill, used in the commands the docs print to invoke scripts; the harness sets it; no script reads it | No | resolved by harness |
| `SDLC_AUTHOR` | Author identity (`Name; type; version`, or a bare name) stamped as `Raised-by` when a creation path is given no explicit author; a multi-line value is refused | No | the invoking agent's own identity |
| `SDLC_VERIFY_HTTP_HOSTS` | Comma-separated host allow-list for the `http` AC verifier: non-empty turns on restricted mode and a target host outside it is refused | No | unset (unrestricted, subject only to the http/https scheme floor) |
| `SDLC_TRIAGE_SESSION` | Keys the triage session for the `triage.session_cap` filing budget; set a fresh value to start a new budget | No | `default` |
| `SDLC_DEBUG` | `1` emits one stderr line from each swallowed-advisory site (the opt-in diagnostic channel) | No | unset |
| `SDLC_STUDIO_REQUIRE_CHECKSUM` | Require a checksum on install (sensitive environments); read by the installer, not by a script | No | unset |
| `SDLC_STUDIO_HARNESS` | Names the harness running the session (`claude`, `cursor`, `codex`, `copilot` or `opencode`, any case) and so which token meter reads its usage; wins over the variables that signal a harness | No | detected from the signals below |
| `CURSOR_API_KEY` | **Secret.** The Cursor cloud API key, sent only in the request header of the usage call and never recorded | Only for the Cursor meter | unset |
| `SDLC_STUDIO_CURSOR_AGENT_ID` | Agent id of a Cursor cloud run, which the usage call reads that run's tokens by; it also signals the Cursor harness | Only for the Cursor meter | unset |
| `SDLC_STUDIO_CURSOR_API` | Network endpoint override for the Cursor usage call (default `https://api.cursor.com`); a base neither https nor http on a loopback address is refused | No | `https://api.cursor.com` |
| `CURSOR_AGENT` | Signals a Cursor session | No | set by Cursor |
| `CURSOR_CONFIG_DIR` | The Cursor CLI's config directory the Cursor meter reads | No | `$XDG_CONFIG_HOME/cursor`, else `~/.cursor` |
| `CLAUDECODE` | Signals a Claude Code session | No | set by Claude Code |
| `CLAUDE_CODE_SESSION_ID` | Names the session whose transcript attributes a verdict to its main thread, and the session `status.py start` records its run under when `SDLC_STUDIO_SESSION_ID` is unset | No | set by Claude Code |
| `SDLC_STUDIO_SESSION_ID` | Names the session `status.py start` records its run under, and the dashboard reads it to tell whether `start` ran this session; wins over `CLAUDE_CODE_SESSION_ID` | No | unset |
| `CODEX_HOME` | Codex CLI's home, which holds the state store the meter reads | No | `~/.codex` |
| `CODEX_THREAD_ID` | The thread id that signals a Codex session | No | set by Codex |
| `COPILOT_HOME` | Copilot CLI's home, which holds the session event files the meter reads | No | `~/.copilot` |
| `OPENCODE` | Signals an OpenCode session | No | set by OpenCode |
| `OPENCODE_DB` | Names OpenCode's database (relative to its data directory unless absolute) | No | `$XDG_DATA_HOME/opencode/opencode.db` |
| `SDLC_STUDIO_TRANSCRIPTS` | Where the harness keeps its per-session transcripts, for tests and non-standard installs | No | Claude Code's folder for this repository, then any other folder of its projects store holding a session that works under the repository |
| `HOME` | Home directory the meters and the git-config reader resolve `~` against | No | the login's own |
| `XDG_CONFIG_HOME` | Where git's XDG config and the Cursor config are looked for | No | `~/.config` |
| `XDG_DATA_HOME` | Where the OpenCode data directory is looked for | No | `~/.local/share` |
| `GIT_CONFIG_GLOBAL` | Git's own: the global config file the author identity is read from, alone, when set | No | unset |
| `GIT_INDEX_FILE` | Git's own: the index a commit hook reads and stages | No | set by git |
| `PYTHONPATH` | Extended, never replaced, when the verify lane and the gate run a child under a temporary first entry | No | unset |
| `PATH` | Extended, never replaced, by `command_audit.py examples`, which puts a directory of stub harness CLIs at the head of PATH for the whole scratch run: the seeding steps (`init.py run`, `artifact.py new`) and every example's child run under it; otherwise read as the host sets it | No | the host's own |
| `PYTEST_ADDOPTS` | Extended, never replaced, by `migrate.py` while it collects a project's tests, with `-p no:cacheprovider`, and restored after | No | unset |
| `PYTHONDONTWRITEBYTECODE` | Cleared by `migrate.py` while it collects a project's tests, and restored after | No | unset |
| `PYTHONPYCACHEPREFIX` | Set by `migrate.py` to a private temporary directory while it collects a project's tests, and restored after | No | unset |
| `SDLC_VERIFY_TIMEOUT` | The ceiling in seconds for one criterion's verifier, read by the release gate's verify lane and by `verify_ac.py run` when `--timeout` is not given; a value that is not a positive integer is ignored | No | 900 at the gate, 120 for `verify_ac.py run` |
| `SDLC_VERIFY_RED_DETAIL` | A file `verify_ac.py run` and the release gate's verify lane append each red criterion's own verifier output to, one block per failing criterion on a unit whose status claims completion; the scheduled corpus lane sets it so a red it reports can be read in its own log | No | unset (no detail is written) |
| `SDLC_VERIFY_BATCH_TIMEOUT` | The ceiling in seconds for the pytest batch the verify lane runs | No | 3600 |
| `SDLC_VERIFY_WORKERS` | How many stories the verify lane runs at once | No | the core count, at most 8 |
| `SDLC_COVERAGE_PYTHON` | The interpreter the coverage measurement runs under | No | the running interpreter |
| `SDLC_MODULE_ALONE_TIMEOUT` | Seconds a test module run alone may take at the gate | No | 1800 |
| `SDLC_GATE_BOUNDARY` | The spelling of `gate.py --boundary` (`push` or `release`) for a hook that cannot pass arguments | No | unset |
| `SDLC_STUDIO_BOUNDARY_SUITE` | `1` runs the tests marked boundary-only; they skip otherwise | No | unset |
| `SDLC_STUDIO_MUTATION_RUN` | Set by `mutation.py` on itself and its suites so a run's own processes are told apart | No | set by the run |
| `SDLC_AUDIT_PACKS_SKILL_DIR` | A directory read as the skill's audit packs, so a test of a stub pack never writes into the shipped folder | No | the skill's own |

`SDLC_ENGAGEMENT_STRICT` is retired: the engagement floor's `commit-msg` gate blocks
unconditionally under `--strict`, and the one escape is `git commit --no-verify`.

### Feature Flags

Project config (`sdlc-studio/.config.yaml`, defaults in
`templates/config-defaults.yaml`). The gate-bearing keys are the ones that matter.
Most share one shape: the default is ON, the opt-out is a recorded value, and an
**absent** config blocks rather than disarms. Eight ship **OFF** or advisory, each for
incremental adoption: `review.line_coverage` (`off`: a close pays for coverage only in a
project that asked, and `coverage` is an optional dependency), `review.author_self_check`
(`report`: a project upgrading is not refused on its first review),
`constitution.enforce` (`false`: a violation is advisory until the project opts in),
`provenance.enforce` (`false`: `provenance check` names an unstamped artefact and exits 0
until the project opts in), `sprint.affects_check` (`warn`: an `Affects` naming a file the
unit will create is legitimate, and refusing it would refuse ordinary work),
`sprint.fresh_session` (`warn`: a session over the threshold is named with its re-read cost
and goes on, so no project is refused `resume` until it asks for `block`),
`two_backlog.enforce` (`false`: an existing project pulling a newer skill keeps its old
flow until it opts in, since the release must not break it) and
`quality.require_full_sections` (`false`: an unstamped story is structurally identical to
the pre-tier stories that reach Done today, so judging it would refuse them).

| Key | Default | Effect |
| --- | --- | --- |
| `engagement_floor` | `floor` | `judgement` makes the lane report, never block. A mapping form carries `adopt_after:` (a forward-only id cutoff; set beyond the current work it is refused as a silent disarm) |
| `sprint.breakdown` | `enforce` | `judgement` makes `sprint plan` report an ungroomed batch instead of refusing it |
| `lessons.loop` | `enforce` | `judgement` makes the retro/lessons close lanes advisory |
| `two_backlog.enforce` | `false` | The two-backlog hard gates (plan refuses a request, terminal status derived from children, `undecomposed` drift, CR-creation Size demand). OFF for upgrade safety; one config line turns it on |
| `capacity.tokens` / `.minutes` / `.units` | 500000 / 240 / 8 | The sprint ceiling. Tokens are a forecast and warn only; minutes, units and `capacity.spend` feed the run breaker, so spend can stop a run |
| `capacity.spend`, `appetite.spend` | `0` | The spend ceiling, counted in priced input-equivalent tokens (`appetite.spend_usd` is its dollar twin, in price-table dollars, 0 unbounded): a set value stops the run at a unit boundary once its spend reaches it, and `appetite.spend` pins it apart from `capacity.spend`. `capacity.spend` 0 sets no ceiling, and `appetite.spend` 0 inherits it. A raise mid-run needs a recorded decision |
| `appetite.minutes` / `.units` | 0 (inherit `capacity`) | Pin one axis of the run breaker independently of capacity |
| `review.line_coverage` | `off` | `report` or `block` judge a unit's changed lines by coverage; `off` pays for none, and `block` refuses naming `coverage` when it is absent |
| `review.author_self_check` | `report` | `block` refuses a review brief until the author has recorded the self-check; `report` prints the section and proceeds |
| `constitution.enforce` | `false` | `true` makes a violation of a machine-checkable principle fail `constitution check` |
| `quality.done_requires_verified` | `true` | The hard Done gate: a story cannot transition to Done while its executable ACs are red or never-run. Set false to downgrade it to an advisory warn |
| `quality.require_full_sections` | off | Hold every story to the full template's sections, not just the stamped ones |
| `schema_version` | 2 (the fallback for a project that declares none; `init` stamps 3 on a new project) | 1 = legacy, 2 = modular, 3 = distributed identity + triage |
| `release_strategy` | `trunk` | Commit each unit to `main` when its gate passes, then push, with no branch or pull request. `pr-required` opts back into a branch and pull request per change; `solo-dev`, the earlier name, reads as `trunk` |
| `risk.components` | `{}` | Path prefixes mapped to a risk class, `standard`, `elevated` or `high`: refine stamps each story it mints with the highest its Affects touch, and a high-class unit gets a second review seat. With no map every story is `standard` |
| `routing.effort.builder`, `routing.effort.reviewer` | `inherit` | The reasoning effort each unit's builder and reviewer are spawned at: `inherit` (the session's own), `low`, `medium`, `high`, `xhigh` or `max`. The plan stamps each unit's resolved builder and reviewer effort, a kind entry (below) before these, and `sprint plan` refuses any other value |
| `routing.effort.reviewer_below_builder` | `""` | A decision id that lets a reviewer's effort sit below its builder's; without one `sprint plan` refuses that pair |
| `routing.effort.docs`, `routing.effort.bug`, `routing.effort.code` | `{}` | Each maps a role, `builder` or `reviewer`, to an effort for units of that kind: a unit is a bug by its id, else code when an Affects path ends in a code extension, else docs. Each ships empty, so the role defaults above apply |
| `review.solution_review.min_points` | `0` | A unit of this many points or more takes a solution review: a seat reviews the builder's approach note before any code, and `critic.py approach record` records its GO or CHANGES. At `0` no unit takes it by points |
| `review.solution_review.risk_classes` | `[]` | The risk classes whose units take a solution review whatever their points, read through `risk.components`. Empty by default, so with `min_points` `0` the step is off |
| `review.solution_review.panel` | `[]` | The seats that review a unit's approach before any code, each its own agent; empty means one seat's GO agrees it. This repository sets it to `[qa, product, persona]`, so the approach is agreed only when every seat has a GO on the note as it stands |
| `pricing.copilot_billing` | `tokens` | The basis the Copilot plan bills on: `tokens` prices each id the Copilot block rates and counts the premium requests unpriced; `requests`, for a plan still on request-based billing, prices the premium requests instead. Any other value is refused |
| `personas.memory.validity_days` | 90 | Days from a learning's `Added` to the `Review-by` that `persona_memory.py add` stamps |
| `personas.memory.inject_max` | 5 | Most live learnings a seat's brief or framing carries; the rest are counted as withheld |
| `personas.standard` | `block` | How the persona standard holds the project's own cards: `block` refuses a card that breaks a blocking rule or whose latest review failed, and `report` frames it and prints one `persona card blocked (report mode):` line. `project_upgrade.py --apply` sets `report` for a project holding its own cards with no value set |
| `ci.wait_timeout_minutes` | `30` | Set for the one blocking watch on the CI run a push started, in minutes. No script reads it while BG1613 is open: the trunk guidance fences the watch with `timeout 30m` whatever the value |
| `ci.rerun_limit` | `1` | The reruns one red run may have when every failure is a filed flaky bug; at the limit `gate.py --red-run` answers `stop` and the operator is asked |
| `review.rendered_paths` | `[]` | Globs of the files the project's build consumes, such as a static site's pages; `critic.py caller-check`, which the close runs, reads a file one covers as no mechanism, so a unit changing only such files is not asked for a named caller |
| `small_change.max_production_files`, `small_change.protected` | `1`, `[]` | The most production files a unit on the small-change path may declare, and the globs that never take it |
| `review.reviewer_family` | `any` | `different` refuses a verdict whose reviewer and author models share a family, and an unknown one without a `--family-waiver` |
| `review.cross_family` | `off` | On a high-risk unit, `block` records a same-family or unknown-family verdict without counting it as the independent review; `warn` counts it and marks its row |
| `agents.harnesses` | `[]` | The harnesses `init` writes the builder and reviewer agents for: `codex`, `gemini`, `copilot`, `opencode` |
| `gate.scanners` | `{}` | The project's own security scanners, `name: command`, run by the blocking `security-scan` lane; `{files}` stands for the files in scope |
| `gate.scanner_timeout_seconds` | `300` | The ceiling on each run of a scanner command; a value that is not a positive number reads as `300` |
| `gate.full_verify_every` | `weekly` | When `gate.py --release` verifies every criterion without `--full`: `weekly`, every Nth release, or `never` |
| `gate.solo_retry_timeout_factor`, `gate.flake_bug_after` | `3`, `3` | The timeout factor of the lone retry, and the consecutive flaky releases after which a criterion is listed as a bug candidate |
| `gate.ci_reuse.enabled`, `gate.ci_reuse.jobs` | `false`, `{}` | Whether a green CI run of the same tree stands in for running a story's criteria without `--full`, and the test files each CI job runs |
| `quality.refuse_whole_suite_verify` | `false` | `true` makes `verify_ac.py lint` refuse a whole-suite `Verify:` line that no `Whole-suite:` line explains |
| `quality.live_identifier_patterns`, `quality.refuse_live_identifiers` | `[]`, `false` | The patterns `verify_ac.py lint` looks for in a test file, and whether a match is refused rather than warned |
| `sprint.drive_load_mode`, `sprint.drive_load_threshold` | `warn`, `4.0` | What `sprint.py drive step` does over the load threshold (`wait`, `warn` or `off`), and the one-minute load average that sets it |

Plus story-quality thresholds, review interval, commit strategy and coverage
targets. See `reference-config.md` for the full reference.

---

## 10. Quality Assessment

### Tested Functionality

The Python scripts have unit tests (`scripts/tests/`, and `tools/tests/` covers
the repo-only CI checkers), and `npm test` runs both. Markdown is guarded by the
`npm run lint` chain, whose checks `package.json` names, each of which except
markdownlint runs without npm - see AGENTS.md "Testing".
`tools/enable-hooks.sh` installs the tracked hooks: pre-commit runs the cheap
guards, commit-msg checks the message and then runs the test modules the staged
change selects, and pre-push runs the full suite at push.

### Untested Areas

The markdown command *behaviours* (process flows in `reference-*.md`) have no
executable tests – they are validated by use, by the scripts they invoke, and by the
eval scenarios (`tools/eval_run.py`) that drive a fixture project through a flow and
record a per-behaviour verdict. This is still the main gap a generated test backlog
would close.

### The cost model: a falsified predictor, then Fibonacci points

Stated plainly, because the product's own doctrine is that a claim registered as
evidence must survive being wrong - and this one was wrong before it was right.

The first sprint planner forecast a batch's token cost from the cognitive complexity
of the files a unit declares. That predictor was **falsified**: fitted to six units it
scored 1.09x in-sample, then 0.55x out-of-sample on the next sprint, under-forecasting
monotonically (a prior coefficient over-forecast by 3.3x). The diagnosis was that the
*input* carried no plan-time signal - file complexity does not measure the work done
in a file, and the thing cost actually tracked (tool-uses, r = 0.926) is an output,
unknowable when planning.

RFC0038 replaced it rather than re-fitting it. The bar was set **before** the data
was seen (pooled r >= 0.50, within-sprint correlations must not flip sign, beat Effort
0.35 clearly, predict a held-out sprint within 0.75x-1.25x), then 20 delivered units
across four sprints were re-estimated in modified Fibonacci points blind to outcome.
Points cleared every clause: **r = +0.682 pooled** (and +0.782 on units <= 8) against
Effort's 0.35 and file-complexity's 0.03. Points are the first cost predictor this
project has found that works. The shipped model is `forecast = sum(Points) x the
tokens-per-point rate in force`. A plan prices from the project's own measured rate:
the rolling median tokens per point of its latest `retros/VELOCITY.md` rows for the
model doing the work, which `retro.py velocity` prints (or, with no usable row, the
per-unit evidence log), unless the operator records an override in
`estimate.tokens_per_point`. The blind study's seed of 25,000 tokens
per point prices a plan only while the project has measured no rate of its own.
Effort S/M/L is retired; a unit too big to size on the scale is decomposed, not
estimated.

`retro accuracy` judges only the forecast recorded at plan time and never re-derives
one from the live constants, so a recalibration cannot rewrite what a past sprint is
deemed to have predicted. The forecast ships quoted with a band (honest to about
+/-50%), never a gate; `retro accuracy` and the committed `retros/VELOCITY.md` keep
the next miss visible.

### Technical Debt

Known historical id collisions documented in `reference-outputs.md`. Generate-mode
validation (tests against behaviour) is not yet wired for the markdown layer.

The live backlog is listed in `reviews/LATEST.md`; `bugs/_index.md` is the register
of record.

The honest residue: the loop measures itself - a first predictor was falsified and a
second (Fibonacci points) cleared a pre-registered bar (above). The sizing feature is
Complete and, unlike its predecessor, earns a cost claim - held to a band, never a
gate. Calibration is the project's own: a plan prices from its measured
tokens-per-point rate, and the seed stands only for a project that has measured
none.

---

## 11. Open Questions

- Should the markdown command flows get executable conformance tests, or is the
  scripts' test suite plus reconcile/validate plus the eval scenarios sufficient as
  the oracle?
- ~~Is there a plan-time predictor of delivery cost at all?~~ **Closed (RFC0038).** File
  complexity was falsified and tool-uses is an output, but modified Fibonacci points
  cleared a pre-registered bar (r = +0.68 pooled, +0.78 on units <= 8) in a blind
  re-estimation of 20 delivered units. The shipped forecast is sum(Points) x the
  measured tokens-per-point rate; the per-unit estimate stays, sized on the scale.
- The learning loop is mandated on the engagement floor's *reasoning* and not yet on
  its *evidence*. The claim that closing the loop cuts repeat defects is registered
  as a claim to be measured. What experiment settles it?
- Does the repo want a committed, self-managed `sdlc-studio/` workspace long-term
  (this brownfield run), or is it a one-off design vehicle for RFC0001?

---

## Changelog

| Date | Version | Changes |
| --- | --- | --- |
| 2026-06-20 | 2.0.0 | Brownfield extraction of PRD from skill source (Generate mode) |
| 2026-07-14 | 4.1.0 | Refresh to the v4 feature set: the engagement floor, the breakdown gate, sprint capacity and the run appetite, the sizing and velocity loop (with its falsification stated), ULID identity, the generated team and stakeholder panel, the learning loop, the mutation gate and the release gate. `autosprint` renamed to `sprint`. Corrected the corpus and test counts, replaced the closed 2026-07-04 enforcement-gap list, and expanded the config reference to the gate-bearing keys |
| 2026-09-25 | 5.1.0 | Lean refresh (US0929): a numbered Outcomes section citing persona End goals, for a Sprint Goal to trace to; the Mission and Core Behaviours describe the loop as it runs (a goal of 20 words or fewer, one plan approval, one reviewer for at most two rounds with carried known issues, persona rulings, the one-page report); the learning loop is described as failure classes in `lessons.jsonl` |
| 2026-10-03 | 6.0.0 | Spec truth for 6.1 (US0984): the Coverage note describes the v6 line (one independent review per unit, one signature per run, the signed report handing over the remaining work) in place of the two-role review and mutation evidence v6 retired, and the Mutation gate row is renamed Mutation testing, since no gate lane reads a run |
| 2026-10-19 | 6.0.0 | A skill-maintainer card is the Primary for the repository tooling beside Maya Okafor (US1079, BG1066): the Target Users section names the repository's own tooling (`tools/`, `.githooks/` and `.github/`) as his, and keeps the Outcomes the shipped product's |
| 2026-11-01 | 6.1.0 | Baseline refresh (US1103): the baseline reads v6.1.0 plus the 6.2 work on `main`, and the release markers are gone, RV0028 PRD-5 having found every marked row shipped by v6.0.0. The inventory gains rows for the capabilities RV0028 PRD-10 names: the charter queue, rolling runs, the boundary gates, risk-banded review, the line coverage gate, changelog fragments and the release cut, the project constitution, and the sprint report and sign. The refine row names `refine.py add`, a subcommand, where it said `--add` |
| 2026-11-01 | 6.1.0 | Outcomes O5 and O9 (US1082): O5 cites Maya Okafor's End goal 5 and O9 answers Jonah Reyes's End goal 4 |
| 2026-11-01 | 6.1.0 | Rules, NFRs and cost model (US1104): stories and bugs execute their Verify lines, per `sdlc_md.EXECUTES_VERIFIERS`; the groomed definition names the criteria check and the split ceiling; the network paths add the close's and the tag check's `gh run list` and drop the fetch that id allocation never made; `critic`, `gate` and `repo_map` leave the read-only set; a plan prices from the measured tokens-per-point rate, the 25,000 seed standing only where none is measured. Derived counts are bands. The engagement floor and Verify AC read Partial while BG0959, BG1023 and BG1063 are open, and the detail criteria that hold are ticked, Reconcile's `--scope` corrected to one scope. Per-ship history leaves §10 for this table: BG0133 and BG0136 fixed the accuracy judge and the finder's `Affects:`, and the 2026-07-04 enforcement-gap retrospective closed |
| 2026-11-02 | 6.2.0 | Release cut (US1111): the Coverage note and the Feature Inventory baseline read v6.2.0 as cut, plus the 6.3 work on `main` |
| 2026-11-04 | 6.2.0 | The Security NFR names the Cursor usage call `meter_cursor.py` makes, and its wording is tightened to match the test that pins it (BG1210, BG1216) |
| 2026-11-08 | 6.2.0 | The 6.3 work on `main` (US1138): the Feature Inventory gains rows for the multi-harness token meter, the price table and dollar cost, cost anatomy, headless lanes with one-command landing and the lean subagent definitions |
| 2026-11-08 | 6.3.0 | Release cut (US1139): the Coverage note and the Feature Inventory baseline read v6.3.0 as cut, plus the 6.4 work on `main` |
| 2026-11-09 | 6.3.0 | The personas and outcomes follow the Primary change (US1146, US1147, US1148): Abena Osei is the shipped skill's Primary and Maya Okafor Secondary, Graham Doyle joins as Served, the PRD leads with human in the lead, and O10 to O13 cite Abena Osei and Graham Doyle |
| 2026-11-16 | 6.3.0 | The 6.4 work on `main` (US1172): the Feature Inventory gains a row each for the evidence annex and committed run record, the release evidence pack and evidence page, escaped-defect tracing, each seat's record, persona learnings, the risk class and second seat, the cost forecast and dispatch effort, and the resume brief and handoff; the flags table gains `risk.components`, `routing.effort`, `pricing.copilot_billing` and the `personas.memory` keys at the defaults `reference-config.md` states |
| 2026-11-16 | 6.4.0 | Release cut (US1173): the Coverage note and the Feature Inventory baseline read v6.4.0 as cut, plus the 6.5 work on `main` |
| 2026-11-19 | 6.4.0 | PRD truth repairs (BG1525, BG1526, BG1527, BG1528, BG1162, BG1168, BG1180, BG1553, BG1554, BG1555): section 9 names the gate keys that ship off and the right defaults, the status note, Context, Security and Integration passages say what the code does, the Environment Variables table lists every variable the scripts read, the close-down row describes the hand-wired reminder, one account of the sprint close names every chain step, and the PRD tests check each of these and the Changelog's row for every change |
| 2026-11-20 | 6.4.0 | PyYAML required (US1299): the tech stack bullet, the Performance requirement and the Third-Party Dependencies section name PyYAML as the one required third-party package, which the installers and the gate's prerequisite check refuse a machine without, and the earlier standard-library wording is gone |
| 2026-11-21 | 6.4.0 | Unparseable Verify lines (BG0981): the Breakdown gate's first criterion says a groomed story or bug carries no `Verify:` line `verify_ac.py run` cannot parse |
| 2026-11-21 | 6.4.0 | Verify AC (BG1023): the vitest and jest verbs select a test by file and name, so the parse criterion is ticked and the row no longer names BG1023 as holding it; the feature stays Partial, held by BG1063 |
| 2026-11-22 | 6.4.0 | Environment variables (BG1578): the table gains `SDLC_VERIFY_RED_DETAIL`, the file `verify_ac.py run` appends each red criterion's own verifier output to, which the scheduled corpus lane sets |
| 2026-11-22 | 6.4.0 | Environment variables (BG1578): `SDLC_VERIFY_TIMEOUT` names both its readers and their defaults, 300 s at the release gate and 120 s for `verify_ac.py run`, which now reads it when `--timeout` is not given, and `SDLC_VERIFY_RED_DETAIL` names the release gate's verify lane, which the corpus lane runs, beside `verify_ac.py run` as writing the file |
| 2026-11-23 | 6.4.0 | Verify AC (BG1063): the retired `require_ac_verification` key leaves the gate-bearing keys and the configuration table, the verify gate criterion names `quality.done_requires_verified` and is ticked, and the feature and its row read Complete |
| 2026-11-23 | 6.4.0 | Engagement floor (BG0959): the floor takes a ULID `adopt_after` cutoff on a schema-v3 project and refuses one set before schema v3, so the escapes criterion is ticked and the feature is Complete |
| 2026-11-25 | 6.4.0 | The 6.5 work on `main` (US1329): the Feature Inventory gains a row each for the persona standard and persona review, testable persona goals and the per-seat goal review, the sprint drive and multi-worktree landing, the author's mutation runner and its replay, the red CI run policy, delegated and waiting signatures, the duplicate refusal and the plan's test advisories, and the harness and enterprise pages; the risk class row names reconcile's `risk-class` drift; the flags table gains `personas.standard`, `ci.wait_timeout_minutes`, `ci.rerun_limit` and `review.rendered_paths` at the defaults `reference-config.md` states |
| 2026-11-26 | 6.4.0 | Evidence annex and committed run record (US1334): the annex is at version 1.1, since the report of record gains the cache-read trend section, each role's cache-read share against its mean over the last five signed runs. |
| 2026-11-27 | 6.4.0 | The widened 6.5 (US1343): the Sprint capacity, Run appetite, Cost anatomy, Cost forecast and Delegated and waiting signatures rows name the spend appetite, the per-kind effort, the cache-write split and `sprint_report.py disclose`; the inventory gains rows for the cache measures, the release record and change failure rate, the person's ownership of the documents and the solution review; the flags table gains `capacity.spend`, `appetite.spend`, the `routing.effort` kind entries and `review.solution_review.min_points` and `.risk_classes` |
| 2026-11-28 | 6.5.0 | Release cut (US1330): the Version field, the Coverage note and the Feature Inventory baseline read v6.5.0 as cut, plus the 6.6 work on `main` |
| 2026-11-30 | 6.5.0 | Evidence annex and committed run record (US1359): the annex is at version 1.2, since the report of record gains the review yield section, what the run's review spend bought beside the dollars per point of the last five signed runs. |
| 2026-12-01 | 6.5.1 | Release cut (US1360): the Version field, the Coverage note and the Feature Inventory baseline read v6.5.1 as cut, plus the 6.6 work on `main` |
| 2026-12-03 | 6.6.0 | Release cut (US1375): the Version field, the Coverage note and the Feature Inventory baseline read v6.6.0 as cut, plus the 6.7 work on `main` |
| 2026-12-08 | 6.6.0 | Evidence annex version (BG1844, BG1847): the Evidence annex and committed run record row cites the annex at version 1.3, which catalogues the two report marks `unit_id_spelling` and `harness_wording` |
| 2026-12-09 | 6.6.0 | Sprint report and sign (BG1848, after US1433, US1434, US1435 and US1436): the row and Core Behaviours say the report leads with a readiness verdict, sign refuses a run the close recorded not ready (the goal-judged row reads a silent goal panel as not run), and sign takes the signer's name alone; the Mission says the same |
| 2026-12-09 | 6.6.1 | Release cut (US1437): the Version field, the Coverage note and the Feature Inventory baseline read v6.6.1 as cut, plus the 6.7 work on `main` |
| 2026-12-09 | 6.6.1 | Release cut repair (US1437): the sprint close and sign passages say the run is closed again after an item is answered or waived, as the sign reads only the recorded verdict, and the Release evidence pack row names the refusal of a malformed signed report (BG1572) |
| 2026-12-11 | 6.6.1 | Evidence annex version (BG1900): the Evidence annex and committed run record row cites the annex at version 1.4, which catalogues the report mark `harness_billing` |
| 2026-12-14 | 6.6.2 | Evidence annex version (BG1961, D0721): the Evidence annex and committed run record row cites the annex at version 1.5, which catalogues the report mark `unmeasured_dollar_reach` and states that a delegated total naming a harness is priced in that harness's part |
| 2026-12-14 | 6.6.2 | Release cut (US1439): the Version field, the Coverage note and the Feature Inventory baseline read v6.6.2 as cut, plus the 6.7 work on `main` |
| 2026-12-14 | 6.6.2 | Environment Variables row for PATH (BG2002, filed as BG1979 and renumbered by 218cafdd, under CR0787): the table names PATH, which `command_audit.py examples` extends, never replaces, with a directory of stub harness CLIs for each example's child |
| 2026-12-15 | 6.6.3 | Evidence annex version (BG2012): the Evidence annex and committed run record row cites the annex at version 1.6, which catalogues the report mark `handover_split` and the row key `issue_handover` |
| 2026-12-15 | 6.6.3 | Whole-defect bug filing and the stop rule (BG2015, under CR0787): a Feature Inventory row names the bug's Reach, invariant and Origin, their writers, the `bug-reach`, `bug-invariant` and `bug-origin` validate errors with the shape rule and `adopt_after` exemption, Reach-scoped review and the origin count; the Validate and Command-surface audit rows name the bug checks and `command_audit.py examples`; the Handoff guide row and the core-loop paragraph say a worklist plan takes Medium and higher items and `--include-low` adds the Low ones |
| 2026-12-15 | 6.6.3 | Release cut (US1447): the Version field, the Coverage note and the Feature Inventory baseline read v6.6.3 as cut, plus the 6.7 work on `main` |
| 2026-12-16 | 6.6.3 | Readiness, reopen, spend correction and the transcripts default (BG1982): the Breakdown gate's criteria and a Feature Inventory row state the Definition of Ready `transition.py` asks at Ready and at Done and the Done reopen that needs `--force` and records `Forced-override`; a Feature Inventory row names the `sprint.py spend-correction` ledger; the `SDLC_STUDIO_TRANSCRIPTS` default names the repository's folder and any folder of the store whose session works under the repository |
| 2026-12-16 | 6.6.3 | Environment Variables row for PATH (BG2026): the row says the stub directory heads PATH for the whole `command_audit.py examples` scratch run, seeding included, not only each example's child, and a test holds the clause to the code |
| 2026-12-16 | 6.6.3 | Evidence annex version (BG2022): the Evidence annex and committed run record row cites the annex at version 1.7, which catalogues the Known issues figure `filed_by_origin`, the run's filed bugs counted by origin on the report page and in its annex as the operator summary counts them |
| 2026-12-16 | 6.6.3 | Evidence annex version (US1396): the Evidence annex and committed run record row cites the annex at version 1.8, which catalogues the Goal figure `cost_line` and the report mark `dollar_cost_lead`: the sprint report leads its cost with dollars, a Cost line under the verdict and the Dollar cost rows ahead of the Priced cost row, a fixed-weight comparison unit |
| 2026-12-16 | 6.6.3 | Release gate ceiling (BG1998): the `SDLC_VERIFY_TIMEOUT` Environment Variables row gives the release gate's default as 900 s, up from 300 s, and a test holds the row to the constant |
| 2026-12-16 | 6.6.3 | Evidence annex version (US1252): the Evidence annex and committed run record row cites the annex at version 1.9, which describes the release evidence pack's headings and entry labels and the `evidence_schema` stamp the pack's head now carries |
| 2026-12-16 | 6.6.3 | Evidence annex version (US1399): the Evidence annex and committed run record row cites the annex at version 1.10, which lists the Review yield row key `yield_basis` and the report mark `trend_basis`: the dollars-per-point trend marks the rows whose cost basis changed |
| 2026-12-16 | 6.7.0 | `status.py start` record (US1454, 15a3c34d): the Performance NFR says `status.py` writes only `start`'s last-run record, and the Environment Variables table names `SDLC_STUDIO_SESSION_ID`, which `start` and the dashboard read |
| 2026-12-17 | 6.7.0 | Evidence annex version (US1464): the Evidence annex and committed run record row cites the annex at version 1.11, which lists the Review yield figures `yield_bugs_filed`, `yield_bugs_per_unit` and `yield_gaps_recorded` |
| 2026-12-17 | 6.7.0 | PRD truth repairs (BG2091, RV0033 PRD-1 to PRD-8): the Feature Inventory gains rows for the session-start digest, the blast-radius note and the lane QUESTION, GAP ROUTE and hand-back; the run appetite, capacity and configuration rows name the dollar spend axis (`--appetite-spend-usd`, `appetite.spend_usd`); the help pages for sprint, status, repo map and start state what the commands print |
| 2026-12-17 | 6.7.0 | Release cut (US1465): the Version field, the Coverage note and the Feature Inventory baseline read v6.7.0 as cut, plus the 6.8 work on `main` |
| 2026-12-21 | 6.8.0 | Evidence annex version (BG2106, BG2107): the Evidence annex and committed run record row cites the annex at version 1.12, which adds the `dollar_basis` envelope mark |
| 2026-12-21 | 6.8.0 | Evidence annex version (US1414): the Evidence annex and committed run record row cites the annex at version 1.13, which adds the `harnesses_read` envelope mark and the `harnesses` figure of the `cost` section |
| 2026-12-22 | 6.8.0 | Evidence annex version (US1242): the Evidence annex and committed run record row cites the annex at version 1.14, which adds the `reviewer_family` section, the run's reviews, upheld rejections and escapes by reviewer model family |
| 2026-12-22 | 6.8.0 | Evidence annex version (BG2147): the Evidence annex and committed run record row cites the annex at version 1.15, which adds the evidence pack's section of small changes shipped with no run report |
| 2026-12-22 | 6.8.0 | What 6.8 ships (BG2156): eight Feature Inventory rows (the small-change path, outside text as data, the reviewer's model and family, joint briefs and review dispatch, the release verify modes, the two lints, the host-load probe and the plugin packages), `agents.harnesses` on the Lean subagent definitions row, their keys in the flags table, and the release gate's CI read in Security and External Services |
| 2026-12-22 | 6.8.0 | BG2162: the release-gate rows say that CI reuse never applies under `--full` and that `tag-check` refuses a green that used it, and name the due full run |
| 2026-12-23 | 6.8.0 | Release cut (US1485): the Version field, the Coverage note and the Feature Inventory baseline read v6.8.0 as cut, plus the 6.9 work on `main`, and the release-cut row names `record-green --elsewhere` (BG2172) |
| 2026-12-23 | 6.8.0 | BG2142: the Environment Variables table gains `GIT_DIR`, which decides whether a history that will not open is one the project has |
| 2026-12-28 | 6.8.0 | US1488, US1491: every brief fences the project's text and no brief searches the history, so the Environment Variables table loses `GIT_DIR`, which no script reads, and the outside-text Feature Inventory row says so |
| 2026-12-30 | 6.8.0 | US1409, US1410, BG2281: the Quality gate and Boundary gates rows name the `security-scan` lane, and the settings table gains `gate.scanners` and `gate.scanner_timeout_seconds` |

---

> **Confidence Markers:** [HIGH] clear from code | [MEDIUM] inferred from patterns | [LOW] speculative
>
> **Status Values:** Complete | Partial | Stubbed | Broken | Not Started
