# Retro Workflow Reference

<!-- Load when: writing or closing a retro, or wiring the close gate. Pairs with help/retro.md -->

Deep workflow for `/sdlc-studio retro`. Load with `help/retro.md`.

The retro is the **adapt** half of inspect-and-adapt. Inspecting is easy and teams do it
willingly; adapting is the half that gets skipped, because nothing forces a finding to
become anything. This is the machinery that forces it.

File: `sdlc-studio/retros/RETRO{NNNN}-{slug}.md` · Index: `sdlc-studio/retros/_index.md`
· Template: `templates/reviews/retro.md` · Script: `scripts/retro.py`

## The loop

```text
sprint closes
  -> retro created            artifact new --type retro
  -> findings dispositioned   filed as BG/CR, or declined with a reason
  -> lessons extracted        retro extract   -> lessons.jsonl (classed) or the prose log
  -> summary regenerated      lessons summary -> the digest
  -> close gate               retro validate  (blocking)
       |
next sprint plan prints the classes injected at plan, unasked, in the plan the agent reads
```

The last line is the whole point. A lesson that does not reach the next plan has not been
learned by anything except the person who wrote it, and they were not the one who needed it.

For an INTERACTIVE sprint (no runner, so no per-unit telemetry), supply the harness-tracked token
total: `retro.py accuracy --id RETROxxxx --tokens N --write`. That yields a real, descriptive sprint
tokens-per-point over the delivered points - the token count is deterministic, so report it as
not-yet-captured until you supply it, never as if it were unknowable. It stays descriptive,
never a target.

The close captures it itself with `--tokens-from-harness`, and the accuracy block then leads with one line of dollars per point from the price table and states the
run's cost in dollars below its unit table: the priced total and its cost per delivered point on one
line, then each component on its own line; the weighted total is a fixed-weight comparison unit, not the run's cost, and a retro written before this, whose paragraph opens `**Priced cost:`, is still read and rewritten. The VELOCITY.md row carries that figure as `Priced/pt`, under a
Source naming the meter's counting basis, such as
`harness (main thread and subagents, once per message)`. A bare `harness` row was counted on an
earlier basis, and earlier rows are never recomputed. The planner's tokens-per-point basis names
every Source it pooled, so a rate taken across two bases is never read as one figure.

**Which sessions a run's cost counts.** The meter reads the session `CLAUDE_CODE_SESSION_ID`
names, in whichever folder of Claude Code's store holds its transcript; inside a folder named by
`SDLC_STUDIO_TRANSCRIPTS` it reads that file when it is there. Without one it searches by age. A
transcript reached through a link and by its own path is one session. A run whose stamps name
more than one session says each one's share on the report's coverage line.

Each reading of the meter (a stamp, `sprint.py cost --anatomy`, the close) looks at every session
the run's stamps name, and the report states what the run's newest reading found. The total is
stated as a floor, naming the session, when:

- the session being read has lost records an earlier reading counted, as a compacted one can:
  they are carried forward;
- another session's transcript no longer holds all its newest reading counted: that reading's
  figure stands, with nothing added;
- another session holds records written after its newest reading: they are not in the total, and
  their priced tokens are stated.

A session whose transcript is gone or cannot be read could not be checked: a total with nothing
else to say is then stated as not known to be whole. Records lost after a session's newest
reading, before anything looked, cannot be seen.

The anatomy's rows sum to the run's total while a run is open and its stamps measure some spend:
`carried forward` holds what transcripts have lost, `gone <session>` what the stamps recorded of a
session with no transcript, and `difference` the rest. A call two sessions both hold, as a fork's
transcript repeats its parent's, is counted once in both; each session's own stamps record the
copies it counts, so a later stamp changes no total read over earlier ones. It is counted twice where no
stamp since the fork could read the parent. The report's table of spend by role is read before the close's own
reading, so it does not hold what is written between the two.

## What the close gate checks

`gate --require-retro RETROxxxx` delegates to `retro.py validate`, which reads the
**content**:

1. **Required sections present** - `Delivered`, `What went well`,
   `What was hard / what stalled`, `Lessons`, `Actions raised`. Each is a question the
   ceremony exists to ask; a retro that drops one did not hold the ceremony.
2. **At least one real lesson** - an unfilled `{{placeholder}}` is not a lesson. "This
   sprint taught us nothing" is a legitimate answer, but it must be *stated*, because it is
   a claim and not a default.
3. **Every finding dispositioned** - filed, or declined with a reason.
4. **A flagged run names its cost's cause** - only when the run's close recorded a `cost` or
   `cache-read` known issue for this retro, read from the run's record, so no other retro is
   asked for it. A `cost` issue (the run is over 1.5 x its baseline per point,
   [reference-sprint.md#cost-regression](reference-sprint.md#cost-regression)) needs a `##
   Cost` section with at least one bullet that is not a `{{placeholder}}`. Each `cache-read`
   issue (a role's cache-read share more than 10 points below its mean over earlier signed
   pages) needs a `## Cost` bullet that mentions the role by name, checked by word only (the
   role or its plural, any case, so the word `other` names the `other` role); `validate`
   names each role missed, with its share and mean.
5. **The Batch field omits no unit of the run's batch** - when the `> **Run:**` field names a
   run, each unit of its batch is in the `> **Batch:**` field, so a unit that joined after the
   close scaffolded the retro (`sprint.py batch add`) is measured, reported and closed. The run
   is read from the live run state when it is that run, else from the run archive; a run in
   neither, or a batch that is not a list, is not compared, and a live run state that cannot be
   read refuses by name. A unit the field names that the batch does not is left as written.

`retro.py cost-baseline add --retro RETROxxxx --since <iso> --until <iso>` records a past run
in `sdlc-studio/retros/COST-BASELINE.md`, once: the window's priced tokens from the harness
transcripts by the meter's own reader, its points, cost per point and weights. It never writes
VELOCITY.md, and a window holding no transcript record is refused with nothing written.

A gate that checks a file exists is satisfied by `touch`, and the one gate worth having is
the one an agent cannot satisfy without doing the work. Existence is not evidence.

**A close is a Definition-of-Done clause, not an optional extra.** `--require-retro` only fires
when someone runs it, so a close could silently lapse - the ceremony was mandated but had no
detector. `close_owed.py` closes that: a delivery unit that reached terminal since the one-time
close-owed baseline with no retro's `Batch` naming it is an **owed close**, surfaced as an
`advisory:` line on `status`/`hint` and optionally reinforced by the `hooks/close_guard.py` Stop
hook. It is reported, not refused: `sprint sign` seals each run. A sprint is complete only when
the close gate is green and shown, **never at "deployed"**. See `help/gate.md`.

## The disposition rule

A finding is dispositioned when it is **either**:

- **filed** as an artefact - the row carries a `BG` / `CR` / `US` / `RFC` id; or
- **declined with a reason** - `declined: already tracked upstream, not ours to fix`.

Both are green. This is deliberate and it is the load-bearing design decision:

> Declining must cost exactly what filing costs, or the gate teaches people to file rubbish
> to go green. If honesty is cheaper than noise, you get honesty. If it is dearer, you get
> noise, and a backlog nobody trusts.

What is refused is **silence** - a finding recorded and left undecided - and a bare
`declined` with no reason, which is silence wearing a decision's clothes.

### A caution on filing

A confident false finding is not free. Under a gate that turns findings into work, a wrong
one manufactures work for everyone downstream, and the cost of filing scales with how much
the process trusts you. Decline generously; file deliberately.

## The question, and why it is in the template

The template asks it outright:

> **Are there any CRs or Bugs you want to raise in this project to address any of the
> issues found?**

The template is what drives behaviour. The field evidence is unambiguous: in a consuming
project, 8 of 9 retros carry a `## Lessons` section - **because the template prompts for
one** - and those same 9 retros reference exactly *one* artefact id between them, because
nothing ever asked what to file. People answer the questions they are asked. Ask the
question, then enforce the answer. A gate on a question nobody was asked is just a wall.

## Seat evidence: each seat on its own record

`retro.py seats --id RETROxxxx [--format json]` reads the delivery verdict ledger over the
batch and attributes each row by `critic.recorded_seat`, the first `(<role>)` or
`(<role> seat)` group of its Reviewer cell, and each unit by the same group in its Author
cell; a name heuristic would hand a qa row that mentions the product finding to product. Per
seat it reports its APPROVE and REJECT counts, the round each reviewed unit converged in, the
units it built with their rounds and each round's blocking findings, and the defects found
only after its approval: a blocking finding of round k whose `file:line` no earlier round's
finding cites, charged only to a seat whose latest verdict before round k approved (each keyed
`round:<unit>r<k>`), with whether `git log` shows the cited file changing strictly between the
two rows' days, or that it cannot be told. A superseded row counts nowhere and is listed as
recorded in error with the supersession's reason; rows naming no seat are counted and named.
Read-only; `--format json` is the same record.

The record also charges each later bug to the approval that missed it, by the narrowest
evidence. A bug counts in the retro whose window holds its `Created` day: after the previous
retro's `Date`, on or before this retro's (a retro with no `Date` charges nothing, and says
so). A bug whose title reads `<unit> did not converge in review` is never charged: it records
the review's outcome, not a defect it let through. A bug carrying `Escaped-via` (written by
`escape.py trace --confirm`) is charged to that unit on the recorded link alone; when that
charges no seat, the bug is named as charged to no seat, with the reason: no live verdict on the
unit stands, only a REJECT does, its approval names no seat, a seat first approved it after the
bug's day, or no seat's latest verdict on or before that day approves it. Otherwise
the narrow rule applies: the bug cites the unit, shares an `Affects` file with it, and cites three
story, bug or change request ids or fewer above its Revision History, its own aside. The charge
goes to every seat whose latest verdict on the unit, on or before the bug's day, approved, in
any run, so a seat that reviewed nothing in the batch still appears with its misses. Each miss
carries its basis. When the bug's `Evidence` names the unit's review or its verdict file, and
names no other seat's, and the approving row carried a finding, the bug reads as approved over
the seat's own finding instead: the seat saw it and chose to pass.

Each seat then writes its learning from that record: `persona_memory.py learn-brief --persona
<seat> --retro RETROxxxx` briefs it with its own record alone, and `persona_memory.py propose`
records what it wrote as a proposed learning whose evidence is the record's ids. Another
seat then approves or rejects it with `approve-brief` and `approve`, naming the adverse items
it addresses (`reference-persona-learning.md#from-a-retro`).

## Persona learnings: what goes live when you sign

The close's `persona-memory` step writes a delimited `## Persona learnings` block on the retro:
every approved learning not yet live, whatever wrote it, with its seat, its approver and the
adverse items it addresses, each stamped Listed-in with the run. The same lines, printed by the
close, name each seat whose record holds adverse evidence (a defect found after its approval, a
later bug charged to it) and no learning listed, and say how many verdict rows name no seat, so
an empty block never reads as a clean run. A re-close replaces the block between its markers
and leaves the prose around it as written. It never blocks the close.

## Extraction: a lesson must leave the retro

`retro.py extract --id RETROxxxx` lifts the Try items (an older retro's `## Lessons`
bullets) into the lessons stores. Without it, a lesson lives only in the retro file, and the
retro file is read by nobody after the sprint that wrote it.

A Try item that names its failure class goes to the committed class store,
`sdlc-studio/lessons.jsonl`, one row per class (`id`, `class`, `rule`, `behaviour`,
`inject`, `hits`, `state`, `recorded_run`, `recorded_source`):

| Try item | Effect |
| --- | --- |
| `[LC-003] it happened again on US0123` | a hit `{run, unit, source}` on LC-003; no new lesson |
| `[new: class name] Rule. What to do differently.` | a new active class, injected at plan, build and review |
| `[new: class name \| build, review] ...` | the same, injected at the named phases only |
| untagged | the project lessons log, as before |

`lessons.py classes` lists every code, name, state and hit count, so the author cites the
class rather than recording it again. A `new` tag naming a class another retro recorded counts
as a hit on it. An unknown code, an unknown phase, a new class with no behaviour sentence, an
item that reads as a tag but does not parse (`[LC 001]`, `[LC-01]`, `(LC-001)`,
`[new scope drift]`) and an unreadable store are refused by `validate` and `extract`, which
then writes nothing. The plan output, each lane brief and the review brief (`critic.py brief`)
carry the live classes injected at their phase, rule plus behaviour, most-repeated first, and
no other lessons. The plan output and the review brief carry at most five and say how many
they left out. A lane brief carries every live build class, since a build class is never
retired for being quiet and leaves only when its graduation CR closes.

A Try item's hit counts once per retro item: it is keyed on the retro and the unit, not on the
run, so a manual `extract` followed by the close's own records one repeat. The run a hit names
is `--run`, else the open run, else the retro id. The close's citation hits (below) are keyed on
the run instead, one per class.

The close then acts on the store, with no operator step:

| When | The close |
| --- | --- |
| a REJECT this run recorded cites a class (`[new] the mutant never landed [LC-003]`) | adds a hit `{run, unit, source: critic:<run>, finding}`, once per run and unit; a hit on a retired class, cited or named again in a Try item, puts it back in force |
| a bug the report places in the run's window cites a class code in its `## Summary`, or the retro's Stop or Keep section cites one outside an HTML comment | adds a hit `{run, source: cited:<run>, finding}` naming the bug or the retro section, at most one per class per run and none when a REJECT or a Try item already hit the class this run; an unknown code is reported, and a cited retired class is back in force |
| a class has recurred twice after the run that recorded it (distinct run and unit; a hit naming no unit is one of its run's unit hits) | files one CR, `Prevent or retire lesson <id> (<class>)`, stamped with the closing run, naming the class, its rule and each hit with its finding text; its first criterion asks for the code path each hit names to be fixed, and any check it proposes must name the lane, refusal, baseline or pin it retires. The row reads `graduating` with the CR id |
| a `graduating` class's CR is at a terminal status in its own vocabulary | moves the row to `graduated` when the CR shipped (`Complete` or `Superseded`), and to `retired` when it was `Rejected`, since nothing was fixed (a later repeat puts it back in force); a CR still open, or a class with a hit recorded in this run (a cited REJECT, a Try item or a citation, on any pass of the close), leaves it `graduating` |
| an active class not injected at build was neither recorded nor hit in the last five runs this clone's archive knows (closing run last), and the archive knows more than five | retires it; a class recorded with no run open (by `class-add`, or a manual `extract`, which names the retro) counts the first close that finds it active, stamped once as its `quiet_from`, as the run that recorded it, so it gets the full five; a run the archive does not know, such as another clone's, is outside that window, and the class's next hit puts it back in force |

A `graduating` class is still injected and is never filed again; it reads `graduated` at the
first close after its CR ships, or `retired` if the CR is rejected. The sprint report's appendix lists each active or graduating class with its
hits this run and in total. That section is outside the report's fingerprint, because every
later close moves the store and a signed page must not move with it.

Extraction is idempotent by content, so re-running converges rather than duplicating - a
retro can be extracted, edited, and extracted again.

Promote a lesson to the **skill tier** (`lessons add --global`) only once it clearly
generalises beyond this project. The project tier is where a lesson goes first.

## See also

- `help/retro.md` - the command surface
- `help/lessons.md` - the two tiers and the promotion rule
- `reference-sprint.md` - the sprint close that requires the retro
- `reference-agentic-lessons.md` - how lessons accumulate and expire
