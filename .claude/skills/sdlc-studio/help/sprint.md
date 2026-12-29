<!--
Load when: /sdlc-studio sprint or /sdlc-studio sprint help
Dependencies: SKILL.md (always loaded first)
Related: reference-sprint.md (full workflow)
-->

# /sdlc-studio sprint - Goal-Driven Development loop

## You can just ask

SDLC Studio is model-invoked - say it in plain language:

| Just say... | Runs |
| --- | --- |
| "Do a sprint to deliver all the open bugs" | `/sdlc-studio sprint --bugs Open --goal done` |
| "Plan and break down the next sprint, but don't write code" | `/sdlc-studio sprint --crs Proposed --goal design` |
| "Build out epic 7 from end to end" | `/sdlc-studio sprint --epic EP0007 --goal done` |
| "Turn this PRD into epics and stories" | `/sdlc-studio sprint plan --prd prd.md --goal design` |
| "Select and estimate a sprint, then stop for my sign-off" | `/sdlc-studio sprint --crs Proposed --goal plan` |
| "Run the whole thing unattended" | `/sdlc-studio sprint --bugs Open --autonomous` |

Run a prioritised batch of work to a goal. You set the goal and the acceptance
criteria; the loop drives the batch to it: plan and approve -> build -> review -> close ->
sign -> learn. Each step, and the one command that performs it, is in
[the loop](../reference-sprint.md#the-loop), the only place the loop is described. Add
`--autonomous` to run unattended.

Set the orchestrating session up first: [orchestrator setup](../reference-sprint.md#orchestrator-setup)
names the folder to start from, the tools to turn off and when to start fresh.

> **Renamed from `autosprint`.** `/sdlc-studio autosprint ...` still works as a
> **deprecated alias** (the command is now the whole sprint lifecycle - `--goal plan` /
> `design` / `done` - so autonomy is the `--autonomous` flag, not the name). Prefer `sprint`.

## Quick Reference

```bash
/sdlc-studio sprint --crs Proposed --goal done      # deliver the proposed CRs
/sdlc-studio sprint --bugs Open --goal done         # deliver the open bugs
/sdlc-studio sprint --bugs Open --crs Proposed      # one mixed backlog-clear tranche
/sdlc-studio sprint --epic EP0007 --goal done       # deliver an epic
/sdlc-studio sprint --crs Proposed --goal design    # just the backlog (no code)
/sdlc-studio sprint --crs Proposed --goal plan       # select+sequence+estimate a sprint, stop
/sdlc-studio sprint plan --prd prd.md --goal design  # greenfield: the PRD into epics and stories
/sdlc-studio sprint --worklist <file> --order wsjf   # a tranche file, WSJF order
/sdlc-studio sprint --bugs Open --autonomous         # unattended: deterministic guardrails on
/sdlc-studio sprint decision defer --unit US0001 --question "..." --option "a|..." --option "b|..."  # set the unit aside, batch continues
/sdlc-studio sprint decision list                    # every accumulated decision, asked together, structured
/sdlc-studio sprint decision resolve --index 1 --choice a   # record the operator's ruling (run state + ledger)
/sdlc-studio sprint close                            # scaffolds the retro, then stops for you to fill it
/sdlc-studio sprint close --retro RETRO0001          # the close ceremony as one command (retro already filled)
/sdlc-studio sprint close --retro RETRO0001 --file-and-close  # bounded exit: file the ceremony debt, close honestly (refused while a hard gate is red or a batch unit is unanswered)
/sdlc-studio sprint sign "You"                       # SEAL: sign the prepared run - the last thing that happens
/sdlc-studio sprint sign "You" --strike M-0001 --strike-reason "loosens the bar"   # seal, striking a learning the close listed
/sdlc-studio sprint sign "You" --delegated --decision D0001   # seal on your behalf, under the accepted decision that delegates it
python3 <skill>/scripts/sprint.py sign "You"         # the same without the skill command; --report RPT0001 --principal "You" is the long form
python3 <skill>/scripts/sprint.py sign "You" --delegated --decision D0001   # the delegated form without the skill command
/sdlc-studio sprint plan --cycles 3 --goal done      # a standing policy: roll 3 cycles, regenerating the plan each time
/sdlc-studio sprint boundary --retro RETRO0001       # close this cycle down and open the next from the live backlog
/sdlc-studio sprint report --id RETRO0001             # the end-of-sprint report (the close draws it too)
python3 <skill>/scripts/sprint_report.py checklist --id RETRO0001   # the compulsory checklist alone; non-zero while an item is outstanding
```

**`/sdlc-studio sprint report --id RETROxxxx`** composes the end-of-sprint report - delivered units
and points, measured cost with rework counted, velocity, estimate-versus-actual, lessons and tickets
raised - from the retro, `retro accuracy` and the telemetry evidence log. Run it once the retro is
filled: after a close, or any time later to re-read what a past sprint delivered and cost. The close
ceremony draws the same page for you, so this is for a sprint you are revisiting or a run whose page
you want in another shape (`--format json`). The close captures an interactive sprint's
harness-tracked token cost itself - this run's DELTA from the baseline stamped when it opened, not
the session total, since one session can hold several sprints and the meter is cumulative. A run
with no baseline reports not-attributable rather than a number, and it states plainly when it
cannot attribute, so `--tokens N` is the manual override and `--elapsed-hours H` supplies the
elapsed the run-state cannot know. Read-only.

The report's Review yield appendix shows what the run's review spend bought: verdict rows per
judged unit, the run's REJECTs by the kind of finding they name (`[regression]`, a `[new]` marked
BLOCKING, `[gap]`), the units whose REJECTs named a regression per hundred judged units, and this
run's dollars per point beside the five most recent earlier signed runs that state one. A `[gap]`
never blocks, so the gap column counts REJECTs that named one beside a blocking finding. A figure
with nothing to read says so: a run with no verdict row reads NOT MEASURED, never 0, and fewer than
five earlier runs are listed with how many were found.

**The meter reads the harness running the session, and the headline is the priced cost.**
It reads one harness's store. `SDLC_STUDIO_HARNESS` (`claude`, `codex`, `copilot`, `opencode`
or `cursor`) chooses it, else the one harness the environment signals, else the one whose store
holds this repo, else Claude. Two candidates give no reading, never a sum
([token meters](../reference-sprint.md#token-meters)). Under Claude Code each reading counts every
assistant message once, from the session's transcript and from each subagent transcript beside
it (`<session-id>/subagents/agent-*.jsonl`, depth-2 agents included).
It carries input, output, cache write at 5 minutes and at 1 hour, and cache read, and prices
them in input-equivalent tokens from one weight table: input 1, output 5, cache write 1.25 (5
minutes) and 2.0 (1 hour), cache read 0.1 (D0390). The report's Estimates place a `Priced
cost` row directly before the `Tokens` row, and the close report's COST section opens on the
same figure, each with the input + output + cache-write sum beside it as a component. A
delegated total that the `Tokens` row adds is outside the priced figure, and both say so.
Beside them the report states estimated US dollars (the Dollar cost and Dollars per point rows,
and each unit's dollars), priced per model from the dated table in `templates/model-prices.json`
([dollar cost](../reference-sprint.md#dollar-cost)), adding a delegated total read from an agent's transcript and naming a supplied one unpriced with its token count; the appendix lists each priced model's prices.
`sprint plan` prints a Minutes, Wall-clock span, Priced cost and Dollar cost forecast for the batch, and `--write` records each per unit in the plan snapshot: priced per point is the median of the latest priced runs once three are recorded, dollars are the priced forecast times the work model's input price per million with the table's effective date, and the span is points over the median points per elapsed hour of the latest signed reports, never active minutes. A row with no rate prints `not forecast: <reason>`, and the plan goes on. The report's Priced cost, Priced per point, Dollar cost, Dollars per point and Wall-clock span rows then show forecast, actual and actual over forecast, the dollar rows naming the forecast's price table date; a row with no rate reads `not forecast: <reason>`, forecasts are stated as descriptive, and a page filed before this keeps its rows.
A model the table does not list is named, never counted as $0, and premium requests have a row of their own. A
session whose subagents directory is absent, or holds no `agent-*.jsonl`, reads the main thread
alone and says so, as a lower bound. Once a run holds a reading by this meter, each reading an
earlier meter took for it, in any session, is re-derived from its transcript up to the moment
it was taken. The report's `Tokens` and `Priced cost` rows, its cost appendix, the close
checklist and the close report's COST section each say how many were. Where the transcript no
longer holds those records, the total reads not attributable: never a difference, or a sum,
across two counting rules. A run whose stamps all predate the priced meter keeps the page it
had.

**Copilot billing:** `pricing.copilot_billing` says which basis the project's Copilot plan
bills on. The default, `tokens`, is token billing in AI credits: the Dollar cost row prices the
Copilot models' tokens and the premium requests are counted on their own row, unpriced.
`requests`, for a Copilot Pro or Pro+ annual plan kept on request-based billing, prices the
premium requests instead, and those models' tokens read not priced, never $0. Any other value
is refused ([model prices](../reference-config.md#pricing)).

**The compulsory checklist is part of that report, not a second document.** It carries one row per
STAGE of the cycle - the pre-plan reconcile, the goal's seat review, the grooming gate, the run
opening, the review verdicts, the ticked criteria the tree supports, the goal verdict, the retro,
the lessons - plus the figures a close otherwise re-derives by hand: planned against
delivered, what was dropped or held or carried over and why, scope creep as a count and a ratio, who
reviewed what under which seat and over how many lenses, the impediments still standing, the known
issues carried, and the cost. Every row but one is DERIVED from the tree, because a checklist that
asks an agent to retype what the tree already holds gets filled in from memory.

The exception is the carried known issues. Whether an open defect stops the ship is a judgement, so
it is recorded in the retro's `## Known issues carried` table (`| id | ruling | ruled by | date |`,
ruling one of `stop-ship`, `not-stop-ship`, `accepted-risk`, `deferred`) and read back here. An open
finding with no row is reported UNRULED: "we carried it" and "nobody looked" must never read the
same. A lesson's graduation CR is ruled by its class code (`| LC-002 | not-stop-ship | ... |`): its
own id is minted when the close files it, so no retro can name it ahead, and the row rules the CR
the lesson store links to that class. An unruled graduation CR names its class. A `stop-ship` ruling does not refuse the close or the seal - the signer decides - but it
cannot be missed: the report lists every STOP-SHIP known issue first, marked, and `sprint sign`
prints each one before it seals.

**The stop rule.** A sweep closes once its own units pass review; it does not chase the
follow-ups its reviews file. The signed report's Known issues are split: a Medium or higher item
is handed to the next run, and a Low item waits in the backlog for the next planned sweep, so a
close never queues its own Low tail as the next run. `sprint plan --worklist RPT<n>` takes only
the Medium and higher items that report handed over, names the Low ones it left on stderr, and
refuses a report that hands over only Low items; `--include-low` plans them too:

```bash
python3 <skill>/scripts/sprint.py plan --worklist RPT0007 --include-low
```

Only an open Medium or higher bug blocks a release; a Low one is carried, not a release blocker.
An older defect a reviewer finds beside a bug unit, outside its Reach, is filed as pre-existing
and joins neither the unit nor the sweep. `sprint lane accept` takes a REJECT whose findings
are all pre-existing as covering the unit, lists each one to file with its origin, and moves the
unit once its criteria pass. A top-risk-class bug still waits for its second seat: `lane accept`
holds it, saying a second seat is owed, until that seat's APPROVE, accepted there, moves it once
its criteria pass.

`sprint close` runs once and finishes. An unanswered item, an uncovered unit, a failing gate lane or
a report hold is recorded in run state `close_known_issues`, one row each, and handed over on the
report; the close carries it and sign refuses it. `close --dry-run` previews what the close
carries, a failing chain step, a failing gate lane, an uncovered unit, a stop-ship ruling or an
unfinished unit, as a `note ..., carried to the report` line, and states the checklist items the
close files. It says STOP, and exits non-zero, only where the close stops before its chain: no run
state, no sprint goal, a retro unnamed or not
found, an unjudged goal, or an identity or batch-repair refusal. A
unit status, Done-gate or installed-copy row is a `note` the close does not stop on. A step the
preview cannot evaluate is `??` and also exits non-zero. A checklist row the run gives nothing to measure (no
cost meter, no run record to join) is not a known issue: the report's appendix lists it as `not
measured` with its reason. A row that does not apply to the project is omitted. To answer an item
instead, record a waiver -
`decisions.py waive --subject rule:sprint-checklist:<item> --rationale "<why>" --authorised-by
"<who>"` - so closing without an item and forgetting it are different events in the record. A
checklist waiver with no `--authorised-by` is refused: an item set aside by nobody in
particular is a decision with no decider. What still stops it: no sprint goal,
no goal verdict, no retro, and an uncommitted change to a file a batch unit declares.

**The close is in two halves, and the signature is the second one.** `close` is PREPARE: it runs
every step that can change a fact - the nine-step chain, the velocity row, the
reconcile - files the report you are going to sign, and leaves the run OPEN. What moves after that
page is derived is only what the SIGNATURE ITSELF entails: the terminal transitions and the
cascades they imply. Nothing else does, and the page is written so that none
of those moves changes a figure it records - which is what makes signing a transaction rather than
the start of another day's work.

**`/sdlc-studio sprint sign "<you>"`** names only who signs. It runs `sprint.py sign`
with the report the run names, and `--strike` and `--delegated --decision` pass through to it.
A harness without the skill command runs
`sprint.py sign "<you>"`. The name is `--principal` by position, so naming one twice, differently,
is refused, and every refusal below holds for it.

**`sign --report RPTxxxx --principal "<you>"`** is SEAL, and it is the last thing that happens.
You sign the run once; no per-unit sign-off row is written. One command transitions each unit to
its own terminal - `Done` for a story, `Fixed` for a bug - (AC-verify gated, cascading its parent
and the request above it), then writes the run's one signature and its outcome, and stops. It does
NOT run the close tail: a fact that moves after a signature is a fact the signature did not cover.
A unit the close's retro (the one the filed page records) carries in `## Known issues carried`
with a valid ruling keeps the status it was ruled on and is named as carried, not moved: a bug
ruled not-stop-ship and left Open stays Open. Once the run
is sealed, `sprint.py reopen --reason` is the only way to change a batch unit's status.
`--strike M-NNNN --strike-reason "..."` strikes a persona learning the close listed on the retro,
so it never reaches a brief; a strike the close did not list refuses the seal.
`--delegated --decision Dnnnn` marks a signature entered on the principal's behalf. The
decision must be one `sdlc-studio/decisions.md` holds as accepted: no `--decision`, an id the
log does not hold and a decision that is not accepted are each refused before anything is
written, as is `--decision` without `--delegated`. The signature block records `delegated: true`
and the decision id, the sealed line names it, the report's Signed by cell says the signature
was entered under delegation and names the decision, and the release evidence pack says the
same on its Accountable line. A signature carries the two keys only when sealed under
`--delegated`, or when a disclosure adds them afterwards.
`sprint_report.py disclose --report RPTxxxx --decision Dnnnn` adds that statement to a report
signed before `--delegated` existed. It writes the report and its twin only, so the fingerprint,
the run record and the reports index are unchanged, and a report that read VALID before still
reads VALID; it neither checks nor repairs the page, so one that read INVALID still does. The
decision must be one `sdlc-studio/decisions.md` holds as accepted. An unsigned report, a decision
it does not hold as accepted, and a signature already recording a delegation under another
decision or none, are refused, writing nothing; a repeat under the same decision changes nothing
and exits 0, so the report carries one line however often it runs. The release evidence pack accepts that delegation when the decisions log committed
at the revision built holds the decision as accepted. The evidence page names each run's signer
in a Signed by column: a project that commits its own page regenerates it with
`sprint_report.py evidence --out docs/evidence.md`, or `evidence --check` and `release_cut.py
tag-check` refuse it.
A unit with no independent delivery APPROVE stops it before anything moves, naming the unit. The
close names the same units first - one short of its terminal as a known issue, one already moved
to Done in the pre-flight's blocking `review-coverage` row - so the page you sign already shows
them. A story or bug with an independent APPROVE owes only the signature at any status short of
its terminal, Ready included, so the close does not list it; `sign` moves no other kind, so a CR
owes only the signature at Review and is listed anywhere else. A unit
still rejected at the review round cap is not one of these: it was carried when its cap REJECT
was recorded, its findings filed as a bug and the unit dropped from the batch, so neither the
close nor the signature holds it. A batch unit with no independent APPROVE stays where it is and
is handed over as a known issue. It is
idempotent (a re-run resumes, skipping units already terminal), and it stops loudly at the first
unit whose Done gate is red, leaving the completed units done. A principal the authoring session
controls is refused BEFORE any of that, judged across the whole batch, so that refusal leaves
nothing written at all. It never runs without an explicit `--principal`.

`close --apply-signoff` no longer signs: it exits 2 and names `sign`. An alias would have kept the
old path alive in every operator's fingers, help file and runbook row, and the split would have
shipped with its own bypass intact.

**The sealed run record is tracked, so a signed report checks in any full clone.** `sign` files
`sdlc-studio/reports/runs/<RUN-ID>.json` beside the page, before it re-records the tree, so the
seal commit carries it; commit it with the page. It is the run record (`.local/run-state.json`)
as sealed - `signature`, `outcome`, `ended_at`, `reopened` and every other field - through one
projection: an absolute path inside the repository becomes repo-relative, any other becomes
`sha256:<12 hex>` of itself, which keeps the home directory and session transcript ids out of
the tree and still groups a session's token stamps. A page states `evidence_schema`, the
[evidence annex](../reference-evidence-schema.md#versioning) version it was filed under, and the
record copies it from the page, so a run signed after an upgrade keeps its page's version; a
page filed before the stamp leaves both without one. A page derived since then reads its run
record through the same projection and says so (`record_paths: portable`), so it names a
session outside the repository exactly as the tracked record does; a page derived before is
re-derived from the record as it stands. `sprint_report.py check --report RPTxxxx` reads the run
from the live record when it names the run, else this tracked record, else the `.local` archive
(a project whose earlier reports were signed before records were tracked). Once a tracked
record is committed, the signature is read from its committed history and never from `.local`.
A later commit whose signature differs is accepted only when it carries a fingerprint and
records a reopen the earlier version did not (`sprint.py reopen --reason ...`, then close and
sign again); a stripped signature, a re-pointed one with no reopen, and any signature change
that only the working copy carries are named against the version first committed with the
signature (exit 1). A re-signature therefore counts once it is committed. The trust root is
committed history: a verifier sees only the commits it holds. A depth-1 clone holds neither the
run's commits nor the signing commit, so `check` exits 2 and says the history is shallow rather
than judging the page.

Natural language works too: "do a sprint to deliver all open bugs"; "plan and break down the
next sprint" resolves to `--goal design` (the goals are cumulative stop-points).

## Flags

| Flag | Description | Default |
| --- | --- | --- |
| `<batch>` | status queries (`--bugs`/`--crs`/`--stories <status>` - **combinable** into one mixed tranche), `--worklist <file>` (ids one per line) or `--worklist RPTxxxx` (the open items the last signed report handed over), `--epic EPxxxx`, or a **PRD path** (greenfield authoring) | required |
| `--goal` | `triage` (plan) / `plan` (sprint plan) / `design` (Ready, estimated backlog) / `done` (delivered) | `done` |
| `--sprint-goal TEXT` | the Sprint Goal - one sentence of user value, 20 words or fewer (a longer goal is refused at plan; a run already open is never refused over its goal), judged at the closing review (`sprint goal-verdict --verdict achieved\|partial\|missed --note "..."`) and shown on the sprint report. Prompted interactively when absent; never invented | none |
| `--serves O-ID\|PERSONA` | (with `plan`, repeatable) the PRD outcome (from the PRD's `## Outcomes` section, `- **O1:** ...`) or persona card the Sprint Goal serves; naming one as a whole word in the goal traces it too. The plan prints `goal serves: ...`, or `goal serves: NONE` naming what the goal could serve when it serves none or only a Negative persona - advice, never a refusal. When it traces to a persona and none of the traced personas' End goals carries an executable Verify (a manual one does not count), it also prints `goal check: NONE - nothing can check this goal`, and `goal-review brief` lists those End goals with what checks each. Nothing is printed when the project has no outcomes and no persona cards | none |
| `--order` | `priority` / `wsjf` (priority over complexity) / `manual` | `priority` |
| `--epic EPxxxx` | (with `--stories`, repeatable) scope a story plan to one or more epics, not the whole status class | all epics |
| `--write` | (with `plan`) persist the sprint plan to `.local/sprint-plan.json`; the run record names it by `plan_digest` (`sha256:` and 64 hex), never by that path | off |
| `--confirm-external ID` | (with `plan --write`, `batch add`, `batch swap`, `batch add-epic` and `boundary`, repeatable) admit a unit whose text came from outside the project; without it each such unit is refused by name | none |
| `--strict` | (with `plan`) refuse to plan when the index has drift (reconcile-before-plan) | off |
| `--autonomous` | unattended mode: the deterministic guardrails (cap, repetition-breaker, completion oracle) enforce stop/stall instead of model discretion | off |

## One run slot

A project holds **exactly one run at a time**. What planning a second batch while a run is open
does depends on whether it overlaps the open run:

- A batch sharing **no unit** with the open run is **refused, not merged**. Folding an unrelated
  batch into the open run would leave it with one Sprint Goal describing a fraction of the work and
  a closing verdict that could not be given honestly, so `sprint plan --write` exits non-zero and
  changes nothing.
- An **overlapping re-plan** - a re-cut, or a blocker sweep pulling work in - **accumulates** into
  the same run under its unchanged id and start time. This needs no flag; it is the normal way a
  run's batch grows.

A run **closed and awaiting its signature** is the exception: it does not hold the slot and does
not block the next run (D0503). `sprint plan --write` names each such run on stderr, with the
`sign` command for it, and opens the next run on top of it, in the checkout that closed it or in
a fresh clone, leaving the waiting run's tracked record untouched. `sign` seals a waiting run
while a later run is open in the same checkout, setting that run's state aside and putting it
back byte for byte. Once HEAD has moved past the commit that filed the waiting run's record, or
while a later run is open in the checkout, `sign` judges the run against that commit, not the
working tree (D0524): the record, the report page and its Markdown twin must match that commit
byte for byte, and later changes elsewhere do not refuse it. A close not yet committed cannot be
signed while a later run is open; the refusal says to commit the close first. `status.py` names
every run awaiting its signature. A run open and not yet closed still holds the slot.

When a disjoint batch is refused there are **two ways forward**, and the refusal prints them as
runnable commands:

- **close the open run**, then plan this batch as its own run: `sprint close`
- **or re-plan the open run deliberately**, folding the batch in by planning a worklist that also
  names one of its units: `sprint plan --worklist <file> --write`

A run whose only close artefact is a **failed close attempt** is still open and protected, so it is
covered by this refusal rather than absorbing the next batch silently.

## One run slot, across checkouts

The slot holds in every clone, not only the one that closed the run. `.local/run-state.json`
exists only on the machine that wrote it, so `close` also files the run's record, still running,
at `sdlc-studio/reports/runs/<RUN-ID>.json`; commit it with the close's paperwork. Every figure
the page reads from the record cites that path, and a DORA figure read from the CI runs the
close froze cites it before the forge reading, so the page's sources open in a fresh clone. A
page filed citing `.local/run-state.json` still checks, as `check` never compares sources.

- In any clone, `sprint plan --write` names each run whose tracked record awaits its signature,
  with its report and the `sign` command, and opens the next run, as the closed-run exception
  above says. A live state or tracked record it cannot read is refused
  by name, with nothing written.
- `sign --report <id>` takes the run up from that record in a clone that does not hold it. Every
  check reads the record as it stands, and only a sign that passes them all writes it into the
  clone. An older, closed run held there is archived first; a later run still open there is set
  aside while the waiting run is sealed and put back byte for byte, never discarded. Once HEAD
  there has moved past the commit that filed the record, or a later run is open there, the run
  is judged against that commit, not the tree, as the closed-run exception above says, and a
  close not yet committed beside a later run is refused until it is committed.
- The tree check still holds there: the digest leaves the run records out, so a clone at the
  close's commit matches the tree the close recorded.
- A checkout whose copy of the run is older than its record - signed elsewhere, or reopened and
  re-closed elsewhere (the record carries more reopens) - takes the record up at its next `plan`,
  `sign` or `close`; the close then refuses, naming what to do next, so it never files a second
  page for a sealed run or files its older copy over a newer record. A run reopened in that checkout since the signature is its own and is never taken
  up. A close never strips a signature: a sealed, signed record that checkout has not
  reopened past is left as it is, and any other signed record keeps its signature when the close
  files over it, so only `sign` writes a new one.
- A run ended without a signature (`stop`) updates its record the same way, so it stops awaiting
  one, and `stop` names the record to commit. A `reopen` is not marked in the record until the
  run is closed again.

## The breakdown gate

`sprint plan` **refuses** a batch whose units are not groomed: every unit must declare
`Affects:` (the files it will touch) and `Points:` (its size on the modified Fibonacci scale -
one size vocabulary, every unit type). A unit above the split threshold is refused too. Ungroomed,
it exits non-zero and prints **no plan at all** - a
plan over unsized units cannot be sized or safely parallelised, and looks authoritative anyway.
The refusal names each unit, what it lacks, and the fix. `sprint breakdown <batch>` reports the
same census read-only. Opt out only as a recorded decision: `sprint.breakdown: judgement` in
`sdlc-studio/.config.yaml` makes the lane report instead of block.

**Risk class (advisory):** with a `risk.components` map in `.config.yaml`, the plan lists each
unit's class (a story's `Risk-class` tag; a bug's, which carries none, from its Affects) and
the second review seat each high-class unit needs, and flags a unit whose Affects touch a
component ranked above its tag, naming the file, the component and both classes. It refuses
nothing and asks nothing per unit: keep or re-tag the unit when you approve the plan. With no
map it prints one line saying every unit is standard.

## A small change needs no run

A single story or bug that declares one production file can skip the run through
`small_change.py`: [what the path keeps, skips and rules out](../reference-sprint.md#small-change),
and the commands in order in section 0 of
[the toolchain runbook](../reference-sprint-toolchain.md). When `sprint plan` previews a batch of
exactly one unit that passes `small_change.py check`, it prints the `small_change.py start`
command for it. The line is advice: the plan goes ahead either way.

## What happens

The steps, in order, with the command for each, are in
[the loop](../reference-sprint.md#the-loop); this page does not restate them. What a step does
when something goes wrong - a unit that will not go green, a question only you can answer, a
close you exit with debt filed - is under
[inside a run](../reference-sprint.md#inside-a-run). With `--autonomous` the guardrails there
(the attempt cap, the repetition breaker, the completion oracle) are scripts the model cannot
skip; without it they are model-instructed.

**Model-tier routing (opt-in):** with `routing.enabled` in `.config.yaml`, the plan
stamps each unit with an advisory `tier`/`model` recommendation (difficulty-scored by
`route.py` from complexity, scope, novelty and spec size), so cheap units run on your
smaller model and hard ones on your bigger one. Map tiers to your own models in
`routing.models`; see `reference-config.md#routing`.

**Reasoning effort:** `routing.effort.builder` and `routing.effort.reviewer` set the effort each
unit's builder and its reviewer are spawned at: `inherit` (the session's own effort, the
default), `low`, `medium`, `high`, `xhigh` or `max`. The `docs`, `bug` and `code` entries under
`routing.effort` set either role for one kind of unit, a role an entry leaves out taking the
default; they ship empty. A unit's kind is read from the unit: a bug by its id, else code when an
Affects path is a code file, else docs. `sprint plan` stamps each unit with its kind's pair,
routing enabled or not, and `sprint lane brief` names the unit's own effort. The plan refuses an
unknown kind, role or effort, naming the key, and refuses a reviewer below its builder, within a
kind as for the defaults, unless
`routing.effort.reviewer_below_builder` names a decision recorded in `sdlc-studio/decisions.md`
([routing](../reference-config.md#routing)).

**Model tier for each role:** `routing.roles` maps `builder`, `repair` and `reviewer` to a tier
that `routing.models` maps to the project's own model, whatever `routing.enabled` says. `sprint
lane brief` names the tier and the model for the builder, or the repair under `--repair`, and for
the reviewer; a role with no tier, or a tier with no model, inherits the session's model and the
brief says so. `lane run` reads only `--model`. `sprint plan` stamps `role_tiers` on each row only
when a role names a tier, refuses an unknown role or tier, and refuses a reviewer tier below the
builder's unless `routing.roles.reviewer_below_builder` names a decision recorded in
`sdlc-studio/decisions.md` ([routing](../reference-config.md#routing)).

## How big should a batch be

There is a trade-off, and no number is prescribed for it. The fixed per-sprint cost - the
ceremony, the one close, the review setup - is spread over the batch's points, so its share
per point falls as the batch grows. Review convergence cost pulls the other way: a bigger diff
carries more surface and more findings, so it takes more rounds to converge. Both directions
show in this project's own measured history (the eight build sprints in `retros/VELOCITY.md`
that carry a measured tokens/pt), but the sample is small and noisy and the arms point opposite
ways, so it fixes no optimum. Picking a batch-size number off this few measured sprints would
invent a target the data cannot defend. Read `retro.py velocity` and decide per batch.

## The review point

Each unit is reviewed by an independent seat, and its delivery verdict is recorded with
`critic.py record`: one verdict ledger says whether a unit was reviewed. `critic.py brief` names
a fresh file under `sdlc-studio/reviews/verdicts/<unit>/` for the reviewer's own block, and the
record command its footer prints reads it with `--from-verdict`, binding the row's `Source` cell
to the file's exact bytes; commit the file with its row. That command names both seats as
`<holder> (<role>)`: `--reviewer` the seat briefed, `--author` the seat `lane brief --seat`
(default engineering) recorded as building the unit. `critic.py record` warns, and records the
row as given, when a project declaring seats records an author without that form. A verdict from anywhere else is recorded
with `Source` `-` and the note that it was transcribed. By hand, each finding in
`--issues` carries an origin tag, and the items are separated by semicolons:

```bash
python3 <skill>/scripts/critic.py record --unit US0001 --verdict REJECT --reviewer "<seat>" \
  --author "<author>" --issues "[regression] the parser drops an empty line; [pre-existing] BG0123 slow gate"
```

`[regression]` (the diff broke something that worked at the base ref) and `[new]` (the diff
introduced a behaviour defect) block; `[pre-existing]` (already true of the tree, or already
recorded in an open Bug or CR) is reported and does not block. `[gap]` marks a
test-thoroughness gap where the code does what its criteria say (a surviving mutant, an
unpinned sentence or branch), or a wording point in a docstring, help page or changelog
fragment, on the unit's own diff. It is recorded as the unit's own finding and never blocks: a
review whose only findings are gaps is an APPROVE listing them, and `critic.py record` refuses
a BLOCKING item that quotes a gap and a REJECT whose only own findings are gaps. The gap is
owed; under `review.gap_hold: on` the builder fixes it inside the unit before it moves. A story review routes each
non-blocking `[gap]` by four rules (the brief's `--- GAP ROUTE ---` section, printed again after
the gaps `lane accept` lists): a `[gap]` inside the unit's own criteria is repaired in-round;
any other non-blocking `[gap]` stays recorded once, on the verdict row, and is not filed as a
bug; only a real defect a user would hit (a regression, a wrong output, an over-claim in shipped
docs) is filed, with its reach and an invariant criterion; and a gap an open bug already
records is `[pre-existing]` citing that bug's id and is not raised again. A bug unit's gaps
follow its reach as before. A finding with no tag is refused, and nothing
is written. `sprint.py review-batch`
is retired, and so are `critic.py evidence` and `critic.py sprint-review`. Reviewer and author
must differ - a self-review is the context that wrote the code agreeing with itself, and it
clears nothing.

`sprint close` records each batch unit no independent verdict covers as a known issue, naming
it: **the close asserts that coverage exists, it does not perform the review.** A rolling
boundary halts on any known issue rather than open the next cycle over it.

## In-flight controls: changing a run without lying about it

A run is a controllable object, not a train you either ride or abandon. Each control below is
RECORDED, so the close can say what the delivered batch was and why it differs from the plan.

```bash
# the goal, read by a seat BEFORE the run opens - advice printed with the plan, never a refusal
python3 <skill>/scripts/sprint.py goal-review record \
  --goal "<the sprint goal>" \
  --seat "engineering|yes|what done means|one increment?|optional note"

# reword the open run's goal: every verdict carries forward unless its seat asked to re-review,
# and the close judges the new wording (refused once the goal verdict is recorded)
python3 <skill>/scripts/sprint.py goal-review record --goal "<new wording>" \
  --amend-from "<the run's goal>" --requested-by operator

# trade units: one recorded decision, not a drop that happens to sit beside an add
python3 <skill>/scripts/sprint.py batch swap --out US0001,US0002 --in US0003 \
  --reason "the blocking one first"

# pull a unit from the batch the done-gate reads (NOT Deferred, which leaves it gated)
python3 <skill>/scripts/sprint.py batch drop US0001 --reason "premise unbuilt"

# put one in, under the same gates as the rest
python3 <skill>/scripts/sprint.py batch add US0004 --reason "found mid-run"

# put an EPIC's stories in as one priced set - the growth is one number, not five entries
python3 <skill>/scripts/sprint.py batch add-epic --epic EP0010 --status Ready

# raise the ceiling ON THE RECORD - the standing pair stays, so the close still reports the
# overage rather than a run that fitted
python3 <skill>/scripts/sprint.py appetite resize --units 16 --reason "an epic joined the batch"

# end a run that will not reach its goal - the next plan names what it waived
python3 <skill>/scripts/sprint.py stop --reason "the dependency slipped"

# resume a stopped run rather than minting a fresh one over the same work
python3 <skill>/scripts/sprint.py reopen --reason "the dependency landed"
```

### What a batch change puts on the record

Every `batch` call appends one entry to the run's `batch_changes` ledger. An entry carries
`action` (drop, add or the two halves of a swap), `id` (the unit, normalised), `at` (when), and
`reason` where one was given. `drop` REQUIRES `--reason` and refuses without one; `add` accepts
one and stores it. Adding a unit already in the batch is not an error and not a duplicate - it
records a `note` saying it was already there, because the call still happened and the history
should say so.

**A drop is not `Deferred`, and the difference is the point.** Dropping removes the unit from
the `batch` the done-gate reads and leaves its own status untouched, so it returns to the
backlog as ordinary work. Marking it Deferred keeps it in place and still blocks the close.
Dropping judges THIS batch; Deferred judges the work.

### Stopping, and what `--force` records

`stop` ends a run that will not reach its goal, and refuses while any batch unit is
unanswered - the close's own test: unfinished and not ruled, dropped or parked on a pending
decision, owed its adversarial pass, or carrying a standing REJECT. Stopping over live work
would leave units nobody ruled on. `--force` overrides that refusal and
answers nothing. It writes two lists onto the run record, and they answer different questions:
`could_have_proceeded` is the work the stop parked, which the pending decisions did not block;
`unanswered` is the stop-ship questions it waived, the set a close records on the report as
known issues.
Each is printed under its own label, and the next `sprint plan` names the waived units. Every
route that ends a run records `unanswered` the same way - a boundary stop too - and
`close --file-and-close`
refuses rather than record it, because filing defers ceremony debt and a stop-ship question is
answered, never filed.

### When a unit's `Affects` contradicts its own content

`sprint plan` reports any unit in ITS BATCH whose `Verify:` lines target a file the unit's
`Affects` omits, or whose `Affects` names a path not on disk. `sprint batch add` runs the same
check on the unit it adds, so joining a batch late is not a way past it.

Scoped to the batch, never the corpus: a defect in work nobody is planning cannot block a plan.
`validate.py check` reports only the undeclared half (a `Verify:` target the `Affects` omits), on
open work only, as advice; it never re-judges a finished unit.

`sprint.affects_check` decides what a finding does. The shipped default is `warn` - it reports
and refuses nothing, because a declaration naming a file the unit will CREATE is legitimate.
Set it to `block` once your tail is paid down and you want it kept at zero. An unknown value
falls back to `warn`.

### Appetite: the circuit breaker

The appetite is resolved once at plan time and stamped on the run. It is set by
`--appetite-minutes`, `--appetite-units`, `--appetite-spend` and `--appetite-spend-usd` on `plan`, and zero on an axis
means unbounded. Spend is counted in priced input-equivalent tokens, or in price-table dollars when a dollar ceiling
(`--appetite-spend-usd`, else config `appetite.spend_usd`) is set; a negative dollar ceiling is refused (exit 2) and a model the
table does not price leaves the dollar axis unjudged, never $0. A later edit to
`.config.yaml` does not move the ceiling `loop_guard budget` reads from the run.

Without the flag, `appetite.spend`, else `capacity.spend`, sets the spend ceiling; both ship at 0,
no spend ceiling. `loop_guard.py budget` warns at 75 and 95 per cent of it, and at the appetite
exits 4: units already dispatched finish and no further unit starts. A meter that cannot read
leaves spend unjudged at that boundary and says so (`spend: NOT JUDGED at this boundary`), while
minutes and units still stop the run.

The record keeps two pairs, not one. `units` and `minutes` are the ACCEPTED pair the breaker
stops on. `standing_units` and `standing_minutes` are the sprint capacity it was measured
against, and `over_appetite` flags when the accepted exceeds the standing on either axis. Both
pairs are kept so that `appetite resize` raises the ceiling **on the record**: the standing pair
does not move, so the close still reports the overage instead of a run that appears to have
fitted its budget all along. The spend axis is kept the same way, as `spend` and
`standing_spend`, with its own `over_spend` flag.

A spend raise needs a decision on the record as well as a reason:

```bash
python3 <skill>/scripts/sprint.py appetite resize --spend 1500000 --decision D0001 --reason "the epic grew"
```

`--decision` must name a row of `sdlc-studio/decisions.md`, or the resize is refused (exit 2)
and the run state is left as it was. Setting 0, which lifts the ceiling, is a raise. A
lowering, or a first ceiling on an unbounded run, needs only `--reason`. The change entry
records the spend before and after and the decision; a units or minutes resize keeps the
recorded spend. A negative spend is refused (exit 2) and named, whether it is `--spend`, or
`--appetite-spend`, `appetite.spend` or `capacity.spend` at `plan`. A re-plan over an open run
that would raise its spend, from the flag or an edited config, is refused (exit 2) and leaves
the run and the plan as they were: raise it with `appetite resize`, whose appetite a re-plan
keeps. A re-plan keeps the run's `standing_spend` too, so an edited `capacity.spend` cannot
hide an overage.

The dollar ceiling moves the same way, with `--spend-usd`:

```bash
python3 <skill>/scripts/sprint.py appetite resize --spend-usd 40 --decision D0001 --reason "the epic grew"
```

A raise of `appetite.spend_usd`, 0 (unbounded) included, needs `--decision`; a lowering needs
only `--reason`, a negative is refused (exit 2), and the change entry records the dollars
before and after. A re-plan that would raise the dollar ceiling is refused and names this
command.

### Rolling runs

`--cycles N` runs N sprints back to back, and `--stop-on empty-backlog` ends the sequence early
when nothing is left to select. The `boundary` verb is where each cycle turns over. Each cycle's
run is stamped with the plan's spend appetite, as the plan stamps the first, so a later config
edit does not move it; a negative spend in config stops the boundary.

A rolling run **regenerates the plan at each boundary** against the backlog as it stands then -
it does not queue plans up front. If you want a queue of runs planned in advance, that is the
charter queue below, which is a different thing: a charter is a run somebody intends, resolved
only when its turn comes.

The read-only verbs, which change nothing and are safe to run at any point:

```bash
# the census the planner reads: how many units, how many ungroomed, which share files
python3 <skill>/scripts/sprint.py breakdown --stories Ready --bugs Open

# every refusal the close would raise, in one pass, writing nothing
python3 <skill>/scripts/sprint.py close --retro RETROxxxx --dry-run

# record the Sprint Goal judgement at the close (achieved | partial | missed)
python3 <skill>/scripts/sprint.py goal-verdict --verdict achieved --note "<why it holds>"

# brief a delegated lane over the run's own batch, or over named units
python3 <skill>/scripts/sprint.py lane brief --units US0001,US0002

# resolve the head sprint charter against the backlog AS IT IS now, opening nothing
python3 <skill>/scripts/sprint.py next --dry-run
```

## The charter queue {#charter-queue}

A charter is a run that has not happened: its Sprint Goal, the rule that selects its batch, and
its appetite. `sprint next` materialises the head of the queue **against the backlog as it
stands at that moment**, never against the backlog as it stood when the charter was written - a
queue of frozen batches decays, because units land and units are delivered between authoring and
running.

```bash
# queue one, with prose for the reader and a query the tool can resolve
python3 <skill>/scripts/artifact.py new --type charter --title "<what this run is for>" \
  --fields-file charter.json    # {"goal": "...", "scope": "...", "scope_query": "--bugs Open"}

# resolve the head of the queue against the backlog now, naming who is running it.
# `next` REPORTS what it selects; `sprint plan --write` is what opens the run.
python3 <skill>/scripts/sprint.py next --runner "<who>"

# see the queue, and what the HEAD resolves to against the backlog right now
python3 <skill>/scripts/sprint.py queue show

# call the sprint at this point: descope the remainder BACK to the backlog, then close
python3 <skill>/scripts/sprint.py call --reason "<why the rest is not being done>" --retro RETROxxxx

# correct a plan somebody wrote: rank one to the head, withdraw one, or clear the lot
python3 <skill>/scripts/sprint.py queue reorder --charter SC0002 --rank 1
python3 <skill>/scripts/sprint.py queue cancel --charter SC0003 --reason "<why>"
python3 <skill>/scripts/sprint.py queue clear --reason "<why>"
```

Only the HEAD is resolved by `queue show`. Resolving every charter would be arithmetic over a
backlog the earlier runs will have changed before the later charters are reached - a number that
looks precise and is not.

`call` and `stop` are different acts. `stop` ABANDONS a run - it did not reach its goal and
says so. `call` FINISHES one: the units nobody started leave the batch, and the close chain then runs
against the Sprint Goal - so `call` completes what it starts rather than telling you to. It takes
the close's own flags - `--retro`, `--goal-verdict`, `--note` - and forwards them, so the close's
messages never name a flag this verb rejects. It signs nothing: signing is `sprint sign`, run on
the report the close files, and `call` refuses `--apply-signoff` or `--principal` before it
descopes anything. Without a
`--retro` it scaffolds one and stops, exactly as `sprint close` does. The bounded exit
(`--file-and-close`) is not among them: reach it with `sprint close` after the descope. The remainder returns to the
BACKLOG, never forward to the next charter - attaching it forward would make the next run
inherit a batch it never approved. Each descoped unit keeps its own status, because a drop
judges THIS BATCH and not the work.

A charter's goal review lives ON the charter, under `## Seat review`, not in `.local/`. Local
state does not travel: a charter pulled into another working copy must arrive carrying the review
that justified it, or the next operator cannot tell an examined plan from an unexamined one.
`next --runner` records who ran it beside who reviewed it and states plainly when they are the
same. Separation is RECORDED, never enforced - a queue is often planned and run by one person,
and refusing that would make it unusable for the operator it was built for. What would be
dishonest is leaving it unsaid.

A charter with no `Queue rank` sits in authoring order, which its id already carries, and an
unranked charter sorts AFTER every ranked one: absence is not rank zero, so ranking one charter
does not silently reshuffle the rest. `cancel` and `clear` withdraw rather than delete, each
keeping its reason, because a cancelled plan is a decision somebody made and the queue's shape
should stay explicable.

The scope is TWO fields on purpose. `Scope rule` is prose - the intent a reader judges when
deciding whether a queued run is still worth running. `Scope query` speaks `sprint plan`'s own
selector vocabulary (`--stories Ready`, `--bugs Open`, `--crs Proposed`, `--epic EPxxxx`), so
there is one selector grammar in the tool rather than two that drift.

`next` refuses, leaving the queue exactly as it was, when a run is already open, when the head
charter carries no resolvable `Scope query`, or when its scope selects nothing. A charter that
cannot be run is left Queued rather than silently spent: an empty scope usually means the work
was delivered by another run, and that is worth seeing rather than absorbing.

Each control that CHANGES the batch or the ceiling takes a `--reason` and stores it in the run
record: `batch drop`, `batch swap`, `batch add`, `appetite resize`, `stop` and `reopen`. It is
required on the ones where a silent change would be unexplainable - drop, swap, add, resize,
stop. `batch add-epic` records the epic as the reason when none is given. `goal-review record` takes no reason: its seat verdicts ARE the reasons.

An earlier version of this line claimed every control took a stored reason. It did not: several
verbs rejected the flag outright, and `batch add` accepted it and discarded it silently. Both
are corrected - a flag that is accepted and dropped is worse than one that refuses, because
nothing tells you it went nowhere.

A change nobody recorded is a change the close cannot explain, and the difference between the
planned batch and the delivered one is the thing a retro is actually for.

## Handing off and resuming in a fresh session

`sprint plan --write` ends by naming its next step: hand the run off, then start wave 1 in a
fresh session. The same pair carries a run across a compaction or a wave boundary.

```bash
# write the open run's resume brief, naming each lane's agent and any known issue
python3 <skill>/scripts/sprint.py handoff --agent <unit>=<agent-id> --issue "<text>"
# in the fresh session: print the brief and the next action the tree yields now
python3 <skill>/scripts/sprint.py resume
```

`handoff` writes the brief to `sdlc-studio/.local/resume-brief.md` and prints its path, its
estimated tokens against the 8,000 budget and the next action. Both flags repeat and both are
optional. With no open run, a brief over the budget or an `--agent` value that is not
`<unit>=<agent-id>`, it exits 2 and writes nothing. It writes no handoff record and no run-state
key.

`resume` reads only the tree. It prints the brief, then the next action the tree yields now: on
an unchanged tree that is the action the handoff recorded, and on a tree whose next action
moved since (a lane landed, say) it names the brief's own action as stale beside the current one. With no
brief on disk, a file that is not a brief, no open run or a brief of another run, it exits 2.

`resume` and `plan --write` also check the session they run in: its newest call's context
(input + cache write + cache read) against 80,000 tokens. `sprint.fresh_session` decides what
a session over it does. Under `warn`, the default, each entry warns on stderr with the
context, the threshold, the re-read the next 100 calls would pay (about one wave) and the
remedy, then goes on. Under `block`, `resume` exits 2 instead, printing nothing on stdout, so
you start a fresh session and run `resume` there. `plan --write` never refuses on it, under
`block` too, because `handoff` needs the run it opens. Under `off` the check reads nothing.
When the size cannot be read (no transcript, no per-call record, a harness other than Claude
Code), only `block` says so, and neither entry refuses. Any other value reads as `warn`.

## Prerequisites

- A batch to run (CRs/bugs/stories on disk, or a worklist file).
- The scripts: `sprint.py`, `conformance.py`, `ledger.py`, `loop_guard.py`,
  plus the reused `verify_ac`, `reconcile`, `review`.

## See Also

- `reference-sprint.md` - full workflow and guardrails
- `/sdlc-studio sprint report --id RETROxxxx` - the end-of-sprint report, composed from the
  retro, the accuracy pass and telemetry (`report.enabled: false` turns the page off)
- `/sdlc-studio status` - shows Blocked units after a run

## Lanes: dispatching work and accepting it back

A delivery lane is dispatched with a brief and accepted back with evidence. Both are commands, so
the obligations travel with the work rather than with whoever wrote the prompt.

```bash
python3 <skill>/scripts/sprint.py lane brief  --units US0123 US0124     # the contract, the obligations, the proof owed, the build lessons
python3 <skill>/scripts/sprint.py lane brief  --units US0125 --seat qa  # a unit the qa seat builds: its card frames the brief, and the review names it as the author
python3 <skill>/scripts/sprint.py lane return --units US0123 --proof unit="<evidence>"   # runs the unit's OWN criteria and reports each
```

`lane brief` **refuses** a unit that carries no authored acceptance criteria, or criteria the
verifier cannot read, and exits non-zero naming it. There is nothing to deliver against, and a
contract inferred from the summary is the lane's guess rather than the unit's specification.

A lane brief marks each unit in flight until `lane return` or `lane land` clears the mark. A lane
whose agent never started, or whose unit is already finished, is cleared by name:

```bash
python3 <skill>/scripts/sprint.py lane clear --units US0123
```

It drops the mark of a unit at a terminal status, or of one no subagent transcript since the mark
was briefed with, only where no worktree holds uncommitted work that may be the unit's. Every
other mark is kept with the reason and exit 2, an unreadable transcript store included.
`resume`, `lane brief` and `drive step` name a mark it would clear as stale, with that command,
and never say to wait on it.

No route starts a unit whose `Depends on` is open: a dependency that is not yet delivered (Done,
Fixed or its type's like), one closed without delivery, and an id no artefact has all hold it.
`lane brief` and `lane run` refuse it and name what it waits on; a repair brief is still issued,
as the work is already built. The `drive` walk and `drive step` name it and build the other units,
and a dependency in the batch is built first even where `batch add` put it in a later wave.
Its last line says to spawn the builder as `sdlc-builder` and to hand back in at most three lines and
about 120 words, the detail going to the hand-in files; `critic.py brief`'s verdict-file section says
the same of `sdlc-reviewer`, which writes its VERDICT block to the file and does not return it.

The brief also states the claim-surface rules for the unit (a fragment its Affects names needs
its own claim; a `changelog.d/` directory alone is no surface, so the changelog claim uses
`CHANGELOG`; a `.py` path is never a surface) and prints
`gate.py --root . --suite-decision --staged`, the commit hook's own test selection, which the
builder runs in full before handing back.

Each brief carries the history of the unit's files, the section its reviewer's `critic.py brief`
will show: the recent delivered units that changed them and the blocking defects their reviews
found. It opens with the prior-art instruction - run `git log -S <symbol>` before changing a
symbol you did not write, let the history outrank an artefact's account, and do not read the
artefact corpus in bulk. The corpus behind it is walked once per dispatch.

A brief is also a builder's whole brief for its unit. It lists the unit's Affects, one path per
line, and names the engineering seat card `persona_resolve` resolves (the project's own seat
before the shipped default) as the work render to adopt. It ends with the author self-check
`critic.py brief` prints on stderr, verbatim, then the closing commands. They run the unit's
criteria (`verify_ac.py run --id <id>`) and write the hand-in files to `sdlc-studio/.local/lane/`:
`<unit>-claims.json` and `<unit>-mutants.json`, the two self-check passes, then
`commit-msg.txt`, with the unit id in its subject and the rest in the project's own shape. Last,
they stage exactly its Affects (`git add -- <its Affects>`) and stop. The builder neither commits
nor records: `sprint lane land` commits the lane and records its self-check. A unit with no
Affects is told to declare them, and no staging command is printed. A sized unit's brief states a
tool-call budget of 25 plus 13 per point (38 for 1 point, 90 for 5); at it the builder writes
`HANDOFF.md` there with what is done, the criteria left, the next step and the files touched,
stages what it has and returns. A builder that finds a sibling of the unit's own defect class
outside its Affects, without which a criterion would be false, stops before staging and returns
QUESTION: it writes `.sdlc-hand-in/<unit>-question.md` (`sdlc-studio/.local/lane/<unit>-question.md`
for an `Isolation: home` lane) with `Sibling: <path>:<line> - <why>` and `Widen Affects: <path>, ...`,
and `lane land` holds the unit until the question is answered. HANDOFF stays the approach and budget
path. So a fresh agent builds each unit from its brief, while the
orchestrator holds the run state and the verdicts, waits on each builder's completion
notification rather than polling, and accepts the work back with `lane return`. Spawn the
builder as `sdlc-builder` and the reviewer as `sdlc-reviewer`, the definitions `init` drafts into
`.claude/agents/`; `general-purpose` is the fallback on a harness with no agent config. In a
parallel wave, launch the first agent alone and the rest once it has started. A harness
without subagents starts a fresh session per unit from the same brief, with one command:

```bash
python3 <skill>/scripts/sprint.py lane run --harness codex --units US0123 --model <model>
```

`lane run` briefs the one unit and runs the brief headless in `claude`, `cursor`, `codex`,
`copilot` or `opencode`, in the lane's worktree (`--worktree`, else
`sdlc-studio/.local/worktrees/lane-<unit>` with the id lowercased, `lane-us0101` for US0101, on
the branch of that name, which a lane removed without `lane land` leaves to the next run, else
created from HEAD) under `--timeout` seconds (default 3600), passing `--model` through. The CLI
runs in a session of its own; once it exits, or at its timeout, its process group is sent
SIGTERM, and whatever of it is still running 2 seconds on is sent SIGKILL, before the staged
files are read. A watchdog in a session of its own does the same if `sprint.py` dies first, a
SIGKILL to it or to its process group included, so no lane runs on with no timeout over it. It
writes one lane record per session to `sdlc-studio/.local/lane-runs/<unit>/<session>.json`,
keeping every earlier session's: the session id, model and usage normalised by `lib/harness_usage.py`, the files staged and, for
Claude Code, the first call's context. A later `lane return` with no `--tokens` or `--agent`
prices the unit from each session's record, in priced input-equivalent tokens and US dollars, so
a repair run with a second `lane run` adds its cost to its builder's and returning the unit again
counts each session once. A CLI that exits non-zero, times out or prints no usage
leaves the lane unmetered with the reason, never zero, and its staged work in the worktree for
`lane land`. A Claude Code lane runs with `--tools` naming its tool set beside
`--strict-mcp-config` and `--disable-slash-commands`: a bare `--tools` allowlist loads every MCP
tool in full. Exit 2 is a refusal before the CLI ran, which marks no lane in flight; 1 a CLI that
exited non-zero or timed out.

A unit whose tests set a temporary HOME declares `> **Isolation:** home` in its header, since a
worktree-isolated agent's command check refuses such a command. Its brief names the main
checkout as its lane instead of a worktree: run it as the wave's last lane, not through
`lane run`, with every other lane's commit held, and its builder stages the Affects there and
stops. `lane land` lands only a worktree, so the orchestrator commits with
`git commit -F sdlc-studio/.local/lane/commit-msg.txt`, records the self-check with
`critic.py self-check record`, and saves what `critic.py brief --unit <id> --seat qa` prints to
`sdlc-studio/.local/briefs/<id>-qa.txt`, the brief `lane accept` reads.

`lane return` runs every executable criterion and reports each with the runner's own output and
exit code, not a summary. It forces the outcome to `blocked` whenever a criterion did not pass,
**whatever the lane claimed** - a lane cannot inflate its own result. An unresolvable selector is
reported `unresolved` and blocks: an unanswerable check is not a passed one. Shell verifiers obey
the same provenance rule the authoritative runner uses, so an externally ingested artefact cannot
reach a shell through this path either.

An orchestrator should call `lane brief` before dispatching and `lane return` before accepting a
lane's work. Skipping them is how a unit with no contract reaches Fixed.

A builder working in its own git worktree stages its Affects and stops, leaving
`commit-msg.txt`, `<unit>-claims.json` and `<unit>-mutants.json` under
`sdlc-studio/.local/lane/`. One command then lands it, so the commit hook's minutes are paid in
no agent's context:

```bash
python3 <skill>/scripts/sprint.py lane land --worktree <path> --units US0123
```

`lane land` copies the hand-in files to `sdlc-studio/.local/lane/landed/<worktree>/`, commits
through the repository's hooks (never a bypass), rebases the branch onto the one the root has
checked out, fast-forwards that, and removes the worktree and its branch. It then records each
unit's self-check on the root and writes its QA brief to
`sdlc-studio/.local/briefs/<unit>-qa.txt`, one line per unit naming the review tier and brief
fingerprint. A high-risk unit's repair is briefed by `lane land` to every seat that judged the
delivery: the seat whose REJECT stands at the same `<unit>-qa.txt`, the path `lane accept` and
`sprint drive` read whichever seat the brief is for, and each other seat at
`<unit>-<seat>-seat.txt`, named on the unit's line. An APPROVE given before the REJECT no longer
counts, and the rejecting seat's reviewer still records round two first. A first delivery still
takes the qa brief.
`sprint lane review [--units <ids>]` reads only (but for a saved brief with no fences, as an
earlier version wrote one, which it cuts again) and prints the review dispatch: at most three units
of at most 3 points each to a reviewer, a larger unit or one with no Points alone, each unit's saved
brief and verdict file, every author the reviewer must not be, and the seats a high-risk unit
still owes: each with the saved brief that opens at that seat, or the `critic.py brief` command where
none is saved, and a note that both approvals are held where nothing is owed. A unit whose brief
could not be cut is shown `NOT WRITTEN` with the reason in a fence below its line. With no `--units` it
takes the whole run batch, so name the wave's units.
Where the project sets `sdlc.gateHost` and a push gate is running on it, `lane land` says the gate host is
held by a push gate before it starts the commit's hooks, waits for the gate's marker to clear for up to 1500 s, then
stops with a message naming that wait, so the hooks are not left to run into the 1800 s commit timeout. The marker
is `sdlc-gate-busy` in the clone's git common directory, JSON holding the gate's `pid` and `since`; a marker whose
process is gone, or older than six hours, is said to be stale and does not hold the land. A project with no
`sdlc.gateHost` is not checked.
The self-check records a land writes on the root (the ledger, and a unit's kept mutant list, which a record handed in with no runner report removes) are not committed by the land: it prints one line, `self-check records left for the paperwork commit: <paths>`, naming each of those paths that changed and no other, and the next `sprint drive step` paperwork commit carries them, so no tracked file is left deleted at the root.
A hook refusal prints the hook's output and the worktree to resume in, leaving the
staged change, the worktree and the root's branch as they were; a rebase conflict is aborted
and its files named. Exit 2 is a refusal before anything was committed, 1 a landing that
stopped or a unit left unbriefed. Re-run it after a repair: a committed branch is not committed
twice. After a REJECT, the QA brief a repair's landing writes for the seat whose REJECT stands is
that REJECT's re-review: the REJECT quoted with the probes its findings name, and the diff taken
from the commit its brief was cut at, at the light tier unless a finding of that REJECT is a
`[regression]` or its tier is absent, unknown or shallower than the band. A carried unit, a brief
cut on another clone, and a repair with no commit of the unit changing its Affects keep the brief
`critic.py brief` writes for a first review.

A unit `review.solution_review` names (its `min_points` or `risk_classes`; off by default)
takes a solution review before code, and `lane land` refuses it, exit 2 before anything moves,
unless the worktree holds its approach note, read from `.sdlc-hand-in/<unit>-approach.md` at the
worktree's top first and then from `sdlc-studio/.local/lane/<unit>-approach.md`, and, with no panel set, the unit's latest row in `sdlc-studio/reviews/solution-reviews.md` is a
GO recorded against the
note's digest as it stands. A missing note is refused with its path and
`sprint.py lane brief --units <id>`, which tells a worktree lane's builder to write it, and the
approach-hold HANDOFF.md, in `.sdlc-hand-in/`: untracked and not ignored, so `git status` shows
it and a harness that removes an unchanged worktree at hand-back keeps this one. An
`Isolation: home` lane, which has no worktree, keeps both under `sdlc-studio/.local/lane/`.
`lane land` refuses a staged path under `.sdlc-hand-in/`, keeps the folder under `landed/` and
clears it once every file in it has a byte-equal kept copy, or leaves it and the worktree with a
warning; `lane brief --repair` restores a kept note there. No verdict, a CHANGES
round, or a GO bound to an earlier text of the note (any edit, whitespace included, voids it;
the path is not compared) is refused naming which, with `critic.py approach brief` to brief a
seat on the note and `critic.py approach record` to record its verdict. Every refused unit is
named in one message, and a landing of several worktrees lands none of them. A worktree that
`lane brief --repair` recreated holds no hand-in, so when the last landing kept the note under
`sdlc-studio/.local/lane/landed/<worktree>/` the refusal says to copy it back: its digest is
unchanged, so its GO still holds. An agreed unit's landing prints one line naming its GO, round
and digest, for information; an unnamed unit lands as before. The check runs when a landing
begins, so `--resume` does not repeat it. Only `lane land` checks this: `sprint drive` and
`lane run` have no step that writes or reviews a note yet, so a unit the setting names stops at
their land step; take it through `lane brief`, its note, `critic.py approach brief` and
`critic.py approach record`, or leave `min_points` at 0 and `risk_classes` empty. A unit
committed in the orchestrator's own tree is not checked.

With `review.solution_review.panel` set, each seat it names is its own agent and its own review,
and the land needs a GO from every seat that sits on the unit, not only the latest row: the
approach is agreed only when every seat has a GO on the note as it stands, so a product GO alone
under `[product, qa]` is refused naming "qa seat: no verdict recorded". A seat the panel names
does not sit on a unit when it is the seat building the unit (the seat its lane brief recorded,
else engineering), or when it is `persona` and the unit's story names no Persona, so under
`[qa, product, persona]` a unit with no Persona is agreed on a qa GO and a product GO alone; the
lane brief names each seat skipped and why. It relays each seat's reply by seat and round,
quoting a CHANGES item by item, and says the approach is agreed only then.

Once the reviewer answers that brief, one command finishes the unit:

```bash
python3 <skill>/scripts/sprint.py lane accept --unit US0123 --verdict <file> --reviewer <name> --agent <id>
```

`lane accept` records the verdict with `critic.py record` against the fingerprint and tier
`critic.py brief` noted for the brief the reviewer answered: the saved QA brief, or, for a verdict
file opening with a `BRIEF:` line, the brief that issued that file, a second seat's or a
rejoinder's. A header naming no brief noted for the unit, or one noted before the landing that
saved the QA brief (a re-brief of its scope is not one), is refused. A saved brief naming no
file it issued is dated by the last note of its fingerprint; one naming a file no note records
cannot be dated, so a verdict another noted brief issued is refused. The verdict is recorded under the author of the unit's latest self-check unless
`--author` names one. On an APPROVE it runs `verify_ac.py run`, moves a story to Done or a
bug to Fixed, and calls `lane return`, passing `--agent`, `--tokens`, `--minutes`, `--proof` and
`--gap` through. A high-risk unit takes two independent seats: an APPROVE that leaves it without a second seat's is recorded and held, moves nothing and says the second seat is owed, and that seat's verdict shares the held round, its APPROVE moving the unit and its REJECT opening the repair below the review cap; a REJECT on a round held at the cap opens none. When that REJECT's repair is landed, the rejecting seat's APPROVE moves the unit on the other seat's APPROVE that stands, which judged an earlier round's diff and counts as the second seat, with no further brief; a `[gap]` hold or a red criterion still stops the move. A REJECT moves nothing and prints the round and the BLOCKING findings, plus the
carrying bug's id at the review cap. A red criterion leaves the unit where it was, named in the
verifier's output. Exit 2 is a refusal before anything was recorded, 1 a unit not moved or a
non-zero return, 0 a unit moved and returned.

By default an APPROVE whose only findings are `[gap]`s moves the unit as any APPROVE does and
lists each gap as owed. `review.gap_hold: on` is the opt-in hold: such an APPROVE is recorded
and moves nothing, writes `Gap hold: open since <sha>` on the unit, lists each gap (gaps only)
and names the command that closes them, `lane accept --unit <id>` with no `--verdict`, carrying
only the `lane return` flags it was given (`--agent`, `--tokens`, `--minutes`, `--model`,
`--proof`, `--gap`), not `--timeout` or `--root`:

```bash
python3 <skill>/scripts/sprint.py lane accept --unit US0123
```

It moves the unit, with no review round, once a commit naming it (its subject or a `Refs:` line)
has landed since the hold and changed a file its Affects declares, and `verify_ac.py run`
passes. It writes `Gap hold: closed by <sha>`, records no verdict and writes no brief, then
returns the lane as an APPROVE's accept does; the brief a gap fix's `lane land` writes needs no
reviewer. It refuses before such a commit, on a red criterion, while a seat's REJECT stands or a
second seat is owed, and once the hold is closed, so a re-run never returns the lane twice; with
no hold it refuses as a missing `--verdict` does, exit 2. A held unit moved to Done by hand still
owes its gaps: `sign` stops at it and the close's `review-coverage` row names it.

See where a session's tokens went, by role, and the tool outputs that cost most:

```bash
python3 <skill>/scripts/sprint.py cost --anatomy
```

`cost --anatomy` reads the transcripts the meter reads and prints, per role, the agents, calls, priced
tokens and share, and the context per call. It reads the open run's window, the records after its
`started_at`; `--session` reads the whole session, as it does with no run open. The header names
the main thread's start context. It splits each role's cache writes into growth and re-writes
after 5-minute and 1-hour expiry, reading a write's lifetime from its kind; a role with an untimed
usage record reads not available for its split. A Subagent starts section flags each subagent whose first call
carries more context than `cost.agent_start_budget` (30000 tokens by default; `off` flags none).
Below the role table, an orchestrator averaging over 150,000 tokens of context a call is flagged
with the remedy: hand off at each wave boundary with `sprint.py handoff` and `sprint.py resume`.
It counts an agent whose own record shows a review (spawned as `sdlc-reviewer`, or given a `critic.py brief`) as a reviewer though no verdict names it, and shows each role's tokens and dollars on each model, naming a model with no price as unpriced and saying the priced total excludes it.
`reference-sprint.md#cost-anatomy` has the detail.

Correct a sealed run's spend without touching its signed report:

```bash
python3 <skill>/scripts/sprint.py spend-correction record --run RUN-01M9G9F2 --usd 12.34 --priced 5000000 --basis "session transcripts" --reason "the meter read zero"
python3 <skill>/scripts/sprint.py spend-correction show --run RUN-01M9G9F2 --format json
```

`record` appends one row to `sdlc-studio/reports/spend-corrections.jsonl` and `show` prints the signed reading, the current correction and the superseded ones.

The pair also measures the unit. `lane brief` opens the unit's span (a unit already In Progress
keeps the span it has) and a passing `lane return` closes it, so the sprint report states the
unit's minutes and tokens over that span. A blocked return leaves the span open. A lane briefed
and never returned stays open through the close and reads NOT MEASURED, never a time measured to
the close or to the sign.

`lane return --tokens N --minutes M` records the builder agent's own reported totals against the
unit, as the delegated record `retro.py accuracy --delegated-unit` writes, so they count once in
the run's delegated spend and the unit's row reads them as agent tokens and agent minutes. Agent
minutes take precedence over the lane span, which is the fallback. Both are optional. `--minutes`
with no `--tokens` is not recorded and says so. A total given for several units at once is split
between them by their Points, and each unit's record says so. `--model X` records the model the
builder reported beside its total, as `retro.py accuracy --delegated-model X` does, and a total
given with no model records none, never the session's. The
Estimates tokens ratio is withheld unless every live unit delivered or carrying a span (a lane
brief or a move to In Progress during the run opens one) supplied its delegated spend: the
main-thread meter cannot see a delegated agent, so a ratio over a partial actual understates the
run. A meter whose readings hold the subagent transcripts already counts the builders, so over
it a supplied `--tokens` total is kept on the record but not added, and the ratio is not
withheld.

`retro.py accuracy --id RETROxxxx --delegated-tokens N` records one delegated agent's own total
against the open run, and `--delegated-harness HARNESS` (`claude`, `cursor`, `copilot`,
`opencode` or `codex`) names the harness whose metered session ran the agent as a subagent.
Where that harness's reading in the run already holds its subagents' spend, as an opencode
session's does beside a Claude main thread, the total is kept on the record but left out of the
report's Tokens figures, which read every session's stamps, so it is not counted twice. The
retro's accuracy total is one capture, the closing session's own reading: it leaves the total
out only when that capture is the tagged harness's reading and holds its subagents, and its
basis then says adding it would count that spend twice. Under any other capture, such as a
Claude close, the total is added, since that capture does not read the tagged harness's
session. Any other name is refused and nothing is recorded, and a total with no harness is
added as before. Leave the flag off for an agent that ran as a session of its own, which no
reading holds; a lane return's record names no harness for the same reason.

## Driving a wave

`sprint drive` walks the open run's current wave with no model between its steps, so the
orchestrator's context pays only for the stops:

```bash
python3 <skill>/scripts/sprint.py drive --harness claude --model <model> --timeout 3600
```

Each unit walks seven steps, with one line printed per step: build (`lane run`, headless in the
`--harness` CLI), land (`lane land`), brief (the QA brief the landing wrote and the verdict file
it names), review (that brief run headless in the same CLI, in the root, which writes the verdict
file), accept (`lane accept`), return (the priced `lane return` an APPROVE's accept runs) and
paperwork (one commit through the hooks of the changes under `sdlc-studio/`, leaving out every
other unit's artefact and verdict folder; the commit hook counts a light re-review's APPROVE
against a full REJECT whose row that same commit records). Units with disjoint Affects build at once; a unit
sharing a file with an earlier unit of the wave starts once that unit has landed. Landings,
accepts and paperwork commits take the root one at a time. The current wave is the first wave of
the plan holding a unit not yet at a terminal status, or at one with its paperwork uncommitted.

Drive stops at five points only: a refusal (a step that exits non-zero, or leaves nothing for the
next step to read), a warning (a WARNING line on the stderr of a step that exited 0), a REJECT
(recorded; drive briefs and spawns no repair), a rebase conflict (the whole wave stops; the
landing before it stands and the lane stays committed in its worktree) and a wave end (no unit of
the next wave starts). Each stop prints a decision record of at most 30 lines: the unit, the step,
the stop, the exit status, what it quotes (the warning line, the BLOCKING findings, the
conflicting files), the last lines of the step's output, where the whole output is kept
(`sdlc-studio/.local/drive/<unit>/<step>.log`) and, on its last `resume:` line, one command that
resumes it; what must be done before that command stands above it, on `first:` and `then:` lines,
and quoted text and paths are in fences; where more than 8 paths are owed, the `first:` line names
the `git status` command that lists them all. A REJECT's record
names the repair-scope brief, `sprint.py lane brief --repair --units <unit>`. Re-running drive
resumes each unit: a worktree holding a hand-in starts at its landing, a landing that stopped
after its commit is finished with `lane land --resume`, a completed landing starts at its brief,
and a verdict file already written is not reviewed again. A unit moved with its paperwork
uncommitted, as a warning at accept or a refused paperwork commit leaves it, stops every re-run
until the paperwork commit its record names is made; after a refused commit the record says so,
with its exit status and where its output is kept. Exit 2 is a refusal before anything ran, or a
review that could not start after the unit's build and landing ran (its brief over the size
limit, or the CLI gone from PATH); 0 a wave end, otherwise the stopped step's own status.
Under `sprint.drive_load_mode: wait` and a load over the threshold, drive prints a waiting line in
place of each build it would start. A wave holding a build so withheld for load exits 0 with no
decision record and no wave end, unless something else stopped it; run drive again once the load
falls.

`--timeout N`, on `drive`, `drive step` or `lane accept`, is each Verify line's timeout when the
criteria are run, and no outer limit stops a run before it; on `drive` it also bounds each
session. A `lane accept` or `drive step` whose criteria run or status move stopped after the
APPROVE was recorded is run again as it was: it says the APPROVE is recorded already, records no
second row and goes on from the criteria, while the unit's Affects are byte for byte what the
brief was cut over and its criteria those briefed.

An orchestrator that spawns its own agents hands each agent's return to one command instead:

```bash
python3 <skill>/scripts/sprint.py drive step --after <agent-id>
```

For a builder's hand-back, from its worktree `agent-<id>`, `drive step` lands the lane, records
the self-check, writes the QA brief and prices the return from the agent's transcript; the same
command finishes a landing that stopped after its commit with `lane land --resume`, from its land
record once the worktree is gone. For a repair builder's, the reviewer's prompt is the round's
rejoinder (`critic.py brief --rejoinder`, quoting the unanswered REJECT, scoped to the repair as
`lane land`'s brief is), addressed to the
reviewer who rejected, to resume rather than replace. Past the role's `routing.cache_minutes` since that reviewer's verdict, the same prompt instead says to start a fresh reviewer of the same seat, and `lane brief --repair` prints an `Agent:` line saying to resume the builder or, past the lifetime, to start a fresh agent from the brief and the quoted refusal or REJECT; with no finish time logged it resumes and says the cache's warmth is unknown. For a reviewer's hand-back, whose verdict
is in the file its prompt named, it records the verdict: an APPROVE is verified, moved, returned
and its paperwork committed, and a REJECT under `review.max_rounds` is answered by the repair
brief. The reviewer is never the unit's builder, and an id drive's record does not already name
as the unit's reviewer is taken only when that agent's transcript, in the session's subagents
directory, names the verdict file; any other id is refused and nothing is recorded. An APPROVE
whose accept stops on a warning names the unit's paperwork commit as what to do first, and the same
`drive step --after <agent-id>` as its resume, which goes on from the recorded accept; run before that commit,
the step stops again, as a re-run of `drive` does. The last line printed is the next prompt's
path: the reviewer's, the repair builder's, or the builder's of the wave's next unit not yet
briefed, building or landed, by `drive step` or by `lane brief`; otherwise it says what the wave
waits on, or that it has ended. A REJECT at the round cap, like every other stop, prints the
decision record, naming the cap and the operator's ruling owed, and no path. Under `sprint.drive_load_mode: wait` and a load over the threshold it prints a waiting line in place of a builder's prompt, a repair's or the next unit's, exits 0, and prints the prompt when the same command is run again under the threshold. `--unit` names the
unit a reviewer answered when several verdicts are written at once. Exit 2 is a refusal that
changed nothing, such as an agent the run has no lane for. The prompts, and the record of which reviewer answers which unit, are kept under
`sdlc-studio/.local/drive/`. When a step ends a wave that is not the last and the orchestrator's context exceeds `sprint.orchestrator_context_budget` (150000 tokens by default), it writes the resume brief and says to continue in a fresh context with `sprint.py resume`; below the budget it asks nothing. A context the meter cannot read, or `--cannot-restart WHY` from an orchestrator that cannot restart, skips the handover: the run continues, the skip is recorded in the run's `handover_skips`, and `sprint.py report` prints it.
