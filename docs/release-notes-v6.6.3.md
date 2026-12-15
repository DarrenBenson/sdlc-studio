# SDLC Studio v6.6.3

**SDLC Studio 6.6.3 is the current release: a bug fix is scoped to the whole defect it names.
A filed bug lists every path the defect reaches, leads its criteria with an invariant and records
where it came from; reviewers judge the fix against that reach, an older defect found beside it
is filed rather than blocking, and a run's close leaves its Low follow-ups for the next planned
sweep.**

Every entry is in [the CHANGELOG's 6.6.3 section](../CHANGELOG.md#663---2026-12-15). From 6.6.2,
the "Upgrading from 6.6.2" section below is the whole path; from an earlier release, start with
[the existing-users page](existing-users.md).

## Why this release

The last three bug sweeps of the 6.6.2 cycle filed 81 follow-ups. A trace of them (CR0787) found most
were gaps in the sweep's own recent fixes, many were older defects a reviewer spotted next to the
code being fixed, and only a handful were regressions, so each sweep spent much of its time
re-raising its own work. One signed run, RUN-01M9T50K (reported in RPT0061), delivered CR0787's
five items in seven stories and fixed the two regressions it caused inside the run, and its reopening
fixed three more that review before the cut found (BG2012 to BG2014). The cut run, RUN-01M9WQJZ,
also corrects the PRD, TRD, TSD and sprint help wording that review found missing (BG2015, BG2017,
BG2018, BG2019, BG2021). The release record also
lists RPT0060, the report of RUN-01M9SYPR: its fixes shipped in 6.6.2, but it was signed after
the 6.6.2 cut was written.

## What changes for an upgrading project

- **A filed bug names its reach and an invariant (US1446).** `file_finding.py file --type bug`,
  `artifact.py new --type bug` and `artifact.py batch --type bug` take `--reach` (repeatable) and
  `--invariant`, write a `## Reach` section listing each path, and write the invariant as the
  first criterion, `AC1 (invariant)`. Leave either out and the command derives it from the bug's
  Affects and summary and warns, telling the filer to confirm it; a supplied value that is not
  real text is refused before any id is reserved.
- **A filed bug records its origin (US1441).** The same commands take `--origin
  regression|gap|pre-existing` with `--origin-source` (the unit it came from, or a rough date) and
  write an `Origin` line. An origin outside the three, or one with no source, is refused; left
  out, one is derived, marked derived and warned about. The run report's operator summary counts
  the run's filed bugs by origin.
- **`validate.py check` reports a new bug missing them (US1440).** An open bug filed with 6.6.3
  that has no real `## Reach`, no `(invariant)` first criterion or no valid `Origin` is reported
  as `bug-reach`, `bug-invariant` or `bug-origin`, each an error the gate's validate lane counts.
  The rule judges a bug by its shape, not its date: one in the earlier shape (no `## Reach`
  heading and no `(invariant)` criterion), one at or before `conformance.adopt_after`, or one at a
  terminal status is not judged (BG2013, `reference-upgrade.md`).
- **Reviewers judge a bug against its reach (US1442, BG2010).** A bug's `sprint.py lane brief`
  and each seat's `critic.py brief` quote its Reach; a listed path the fix misses is a `[new]` or
  `[gap]` finding, and an older defect outside the Reach is `[pre-existing]`, filed and not
  blocking. A REJECT holding only `[pre-existing]` findings no longer holds the bug: `critic.py
  record` then `transition.py set`, or `sprint.py lane accept`, moves it to Fixed. On a
  top-risk-class bug it passes the qa seat as an APPROVE does, and the second seat's APPROVE is
  still owed. A unit carried at the review cap stays In Progress.
- **A run's close leaves Low follow-ups for the next planned sweep (US1443).** `sprint report`
  hands Medium and higher follow-ups to the next run and Low ones to the backlog, each Known
  issues row naming where it goes. `sprint plan --worklist RPTxxxx` plans only the next run's
  items and refuses a report that hands over only Low ones; `--include-low` plans them too. The
  release bar is unchanged: only an open Medium or higher blocks a tag.

## What else changed

- **The skill's shipped examples are run (US1444).** `command_audit.py examples` runs every
  fenced shell example in `SKILL.md`, `help/` and `templates/` that invokes a skill script, each
  in its own scratch project, and names each that fails by file and line. The two bug-filing
  examples that left out `--severity` now pass it.
- **The bug, review and sprint pages describe whole-defect scope (US1445).** They teach
  `--reach`, `--invariant` and `--origin` with examples the filer accepts, say a bug unit is
  judged against its Reach, and state the stop rule.
- **Two regressions fixed inside the run (BG2002, BG2003).** The PRD's Environment Variables
  table names `PATH`, which the examples runner extends, and the confinement tests' write sweep
  lists the two files the runner writes into its scratch directory.

## Upgrading from 6.6.2

Reinstall, then carry each project across:

```bash
curl -fsSL https://raw.githubusercontent.com/DarrenBenson/sdlc-studio/main/install.sh | bash
python3 "$CLAUDE_SKILL_DIR/scripts/migrate.py"            # dry run: lists what it would change, writes nothing
python3 "$CLAUDE_SKILL_DIR/scripts/migrate.py" --apply    # restamps sdlc-studio/.version
```

**Pass `--reach`, `--invariant` and `--origin` with `--origin-source` when filing a bug.** A
filing script or agent instruction that leaves them out still files the bug, with derived values
and a warning per field; confirm or replace each before the bug is built.

**A bug in the new shape carries the three; bugs filed before the upgrade are not judged.** The
rule keys on a bug's shape, not its date: an open bug with a `## Reach` heading or an
`(invariant)` criterion, the shape the 6.6.3 filing commands write, must have a real `## Reach`
section, an `AC1 (invariant)` first criterion and an `> **Origin:**` line, or `validate.py check`
reports it as `bug-reach`, `bug-invariant` or `bug-origin`, errors the gate's validate lane
counts. A bug in the earlier shape is not judged, so your existing backlog needs no edit, but one
you add a `## Reach` heading to is. To exempt a bug in the new shape, set
`conformance.adopt_after` at or after its id (`reference-upgrade.md`).

**`sprint plan --worklist RPTxxxx` now leaves Low items out.** Pass `--include-low` to plan them
from the report too.

**A `[pre-existing]` finding no longer blocks a bug.** File it as its own bug; the unit moves on.

## Known issues

Every open finding this release ships is listed by id on [the disclosure page](known-issues.md),
which `tools/known_issues.py write` generates from the bug corpus at the cut, together with the
count below, so the two cannot disagree. The count is up from 10 at 6.6.2: the Low findings
filed since wait, under the new stop rule, for the next planned sweep, and none is Medium or
above.

**v6.6.3 discloses 49 open defects: 0 Medium, 49 Low.**

## Sources

Unit ids behind each passage, in this repository.

| Passage | Ids |
| --- | --- |
| Why this release | CR0787, EP0409, EP0410, RPT0060, RPT0061 |
| Reach and invariant at filing | US1446 |
| Origin at filing | US1441 |
| The validate rules | US1440 |
| Briefs and review against the reach | US1442, BG2010 |
| The close's stop rule | US1443 |
| Shipped examples run | US1444 |
| The docs | US1445 |
| Regressions fixed in the run | BG2002, BG2003 |
