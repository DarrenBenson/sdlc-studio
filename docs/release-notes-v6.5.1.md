# SDLC Studio v6.5.1

**SDLC Studio 6.5.1 is the current release: the default review returns to v6.4's level, so a
project stops paying for review rounds that catch no defect, and every heavier check is a
setting you turn on.**

Every entry is in [the CHANGELOG's 6.5.1 section](../CHANGELOG.md#651---2026-12-01). From 6.5.0, the
"Upgrading from 6.5.0" section below is the whole path; from an earlier release, start with
[the existing-users page](existing-users.md).

## Why this release

v6.5.0 raised the cost per point for no measured gain. Runs seven to twenty cost $2.00 to
$2.90 a point; run twenty-eight, which finished 6.5.0, cost $6.75, and the run building this
release tracked $6.40 to $7.50 before it changed course. That extra review caught 2 to 4 more
regressions per 100 units inside the runs, and no fewer defects escaped into a release. Review
rounds per unit rose from 1.36 to 2.13 and REJECTs per unit from 0.32 to 1.0, mostly over test
gaps and wording rather than defects. Every project pays its own review loop's tokens, so the
operator returned the default review to v6.4's level (D0670) and shipped it in this release
(D0671), delivered by CR0759.

## What changed for your review cost

- **The default review is v6.4's again.** One seat reviews each unit, unless your
  `risk.components` map classes the unit `high`. A second round follows only a REJECT
  that names a regression or a new defect. A finding that is only a test-thoroughness gap or a
  wording point on the unit's own diff is tagged `[gap]`, recorded as owed, and the unit moves
  once its criteria pass. A review brief no longer replays the author's recorded mutants, a
  mutation-runner run of up to 600 seconds per brief.
- **Each heavier check is opt-in, with its own setting.** Each ships off, and is worth turning
  on only where the review-yield appendix shows it catching defects:

  | Check | Setting | What turning it on does |
  | --- | --- | --- |
  | The solution review | `review.solution_review`: `min_points` or `risk_classes` turns it on, and `panel` names its seats | A seat, or a panel of seats, reviews the builder's approach note before any code |
  | The gap hold | `review.gap_hold` (US1363) | `sprint lane accept` holds a unit whose APPROVE carries a `[gap]` until a commit naming it lands, then `sprint.py lane accept --unit <id>` moves it |
  | The brief's mutant replay | `review.mutant_replay` (US1365) | `critic.py brief` replays the author's recorded mutants and prints each one's recorded and replayed verdicts |

- **A review blocks only on a regression or a new defect.** `critic.py record` refuses a
  BLOCKING item that quotes a `[gap]`, and a REJECT whose only own findings are gaps, naming
  each and writing nothing. The shipped QA, product and engineering seat cards say the same in
  their Lens. Delivered by US1354 and US1356.
- **A re-review judges the repair, not the whole unit again.** After a REJECT, the brief `sprint
  lane land` writes for the repair quotes the prior verdict, takes its diff from the commit the
  REJECT's brief was cut at, and is at the light tier unless a finding of that REJECT is a
  `[regression]`. Only the seat whose REJECT stands is briefed; a seat whose APPROVE stands is
  not briefed again. Delivered by US1357 and US1358.
- **The sprint report shows what the review spend bought.** `sprint.py close` files a Review
  yield appendix: verdict rows per judged unit, REJECTs by the kind of finding they name,
  regressions caught per hundred judged units, and this run's dollars per point beside the five
  most recent earlier signed runs. Delivered by US1359.

## What else changed

- **A builder keeps its prompt cache for an hour.** The shipped `sdlc-builder` definition, which
  builders and repair agents run under, sets a one-hour prompt cache, so a builder sent back for
  a repair within the hour reads its context from cache instead of writing it again;
  `sdlc-reviewer` keeps the five-minute default. Delivered by US1361.
- **The run meter reads Workflow agents, and the price table is current.** The meter, `sprint.py
  cost --anatomy` and `sprint.py lane return --agent` read the transcripts of the agents Claude
  Code's Workflow tool spawns, so a run that drove agents that way no longer reads short. The
  price table lists Claude Fable 5.2 and Claude Mythos 5.2, and prices a long Claude Haiku 5.5
  request at its long-context rate. `sprint lane return --agent` no longer counts one transcript
  twice. Delivered by BG1795, BG1796 and BG1786.
- **An irreversible action waits on its own.** When an autonomous run meets a push, a tag, a
  release, a deletion outside the batch or an action outside its operating domain while the
  operator is away, only that action waits: the run asks without blocking, and every
  independent lane keeps building, landing and reviewing. Delivered by US1362.
- **An approach note survives its worktree.** A builder's approach note and HANDOFF.md go in
  `.sdlc-hand-in/` at the worktree's top, which a harness removing an unchanged worktree keeps.
  Delivered by BG1797.

## Upgrading from 6.5.0

Reinstall, then carry each project across:

```bash
curl -fsSL https://raw.githubusercontent.com/DarrenBenson/sdlc-studio/main/install.sh | bash
python3 "$CLAUDE_SKILL_DIR/scripts/migrate.py"            # dry run: lists what it would change, writes nothing
python3 "$CLAUDE_SKILL_DIR/scripts/migrate.py" --apply    # restamps sdlc-studio/.version
```

**Your review gets cheaper with no change.** A project that set none of the three settings
above gets v6.4's level on upgrade. Of the three, only the mutant replay is a check 6.5.0 ran by
default: set `review.mutant_replay: on` in `sdlc-studio/.config.yaml` to keep it. The gap hold is
new in 6.5.1 and ships off; `review.gap_hold: on` turns it on, and costs a builder round trip
for each APPROVE that carries a `[gap]`. The solution review already shipped off in 6.5.0, so a
project that turned it on keeps its settings: it takes a unit only when `min_points` or
`risk_classes` names it, and `panel` alone, which names the seats, turns nothing on.

**The builder's cache is yours to take up.** `init` seeds the one-hour cache into a new
project's `.claude/agents/sdlc-builder.md`, but an existing project's copy is left as it is.
Add these two lines to its frontmatter to take the change:

```yaml
experimental:
  cacheTtl: 1h
```

Claude Code reads the key from version 2.1.248, a harness without the setting ignores it, and
`subagentPromptCacheTtl` or `CLAUDE_CODE_SUBAGENT_PROMPT_CACHE_TTL` overrides it for every
subagent.

**Your own seat cards keep their words.** A project whose seat cards override the shipped ones
keeps its own Lens until it adds the line saying only a `[regression]` or a `[new]` behaviour
defect blocks.

**Figures across the upgrade are not like for like.** The retro's seat ledger no longer counts a
`[gap]` as blocking, so `found_after_approval` before and after differ in kind; and a run opened
before the upgrade and closed after it prices its Claude Haiku spend at the base rate, saying
the figure is a lower bound.

## Known issues

Every open finding this release ships is listed by id on [the disclosure page](known-issues.md),
which `tools/known_issues.py write` generates from the bug corpus at the cut, together with the
count below, so the two cannot disagree.

**v6.5.1 discloses 49 open defects: 0 Medium, 49 Low.**

## For contributors to this repository

This repository now reviews its own work at the level the skill ships: no unit takes an approach
panel unless the operator asks, a missing self-check is noted rather than refused, and only
`gate.py` and `.githooks` keep the high risk class and so a second seat (US1364, D0672). The
6.5.0 release-notes test skips a copy without the v6.5.0 tag once the CHANGELOG carries its
section (BG1798).

## Sources

Unit ids behind each passage, in this repository.

| Passage | Ids |
| --- | --- |
| Why this release | CR0759, D0666, D0670, D0671 (`sdlc-studio/decisions.md`) |
| The default review is v6.4's again | CR0759, US1354, US1363, US1364, US1365 |
| Each heavier check is opt-in | US1344, US1355, US1363, US1365 |
| A review blocks only on a regression or a new defect | D0659, US1354, US1356 |
| A re-review judges the repair | US1357, US1358 |
| The review spend | US1359 |
| A builder keeps its prompt cache for an hour | D0663, US1361 |
| The run meter and the price table | BG1786, BG1795, BG1796 |
| An irreversible action waits on its own | US1362 |
| An approach note survives its worktree | BG1797 |
| For contributors | US1364, BG1798 |
