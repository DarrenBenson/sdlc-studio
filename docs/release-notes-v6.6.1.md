# SDLC Studio v6.6.1

**SDLC Studio 6.6.1 is the current release: a 6.6.1 close records whether the run is ready to
sign, and `sprint sign` refuses a run that close recorded as not ready, naming each unwaived
checklist item.**

Every entry is in [the CHANGELOG's 6.6.1 section](../CHANGELOG.md#661---2026-12-09). From 6.6.0,
the "Upgrading from 6.6.0" section below is the whole path; from an earlier release, start with
[the existing-users page](existing-users.md).

## Why this release

A 6.6.0 close carried an unanswered checklist item onto the report as a known issue, and the sign
then sealed the run anyway, so a signed report could hold an item nobody had answered. Three runs
(RUN-01M96Y8T, RUN-01M9BZ3M and RUN-01M9CSD6) closed that gap, brought the push gate on main back
to green, and fixed most of the schema v3 index and report defects a project on ULID ids meets;
BG1840 (a held Deps cell for a ULID epic with no file) and BG1852 (`sprint sign` printing the
dashless key) ship open and are on the disclosure page.

## What changed when you sign a run

- **`sprint sign` refuses a run the close recorded as not ready (CR0774).** The close records one
  readiness verdict, `READY TO SIGN` or `NOT READY TO SIGN: <n> item(s): <ids>`, counting every
  unwaived outstanding or expired checklist item and never a `not measured` row. The sign reads
  that recorded verdict, names each unwaived item and seals nothing. Waive the item and close the
  run again, and it signs. A STOP-SHIP ruling stays a verdict the signer is shown, not a refusal.
  A run closed before 6.6.1 carries no recorded verdict and is not judged.
- **The report leads with that verdict.** The filed Markdown, `render --to markdown` and the HTML
  page (marked `DRAFT - not ready to sign`, with a banner) all open with it, and `render` reads
  the recorded verdict rather than re-judging a filed report against the live checklist.
- **A silent goal panel holds the sign.** The checklist's `goal-judged` row reads the goal panel
  the close recorded as well as the author's verdict: a goal judged achieved beside a panel that
  was `UNANSWERED`, with every seat silent, reads NOT RUN until the panel answers or the row is
  waived.
- **The close says what the sign will refuse.** `sprint close` and its pre-flight label a row past
  its window `holds sprint sign until waived`, with the waiver command, and `sprint close
  --dry-run` shows an outstanding compulsory row as a `note` carried to the report and exits 0,
  as the real close does.
- **`/sdlc-studio sprint sign "<name>"` names only who signs.** It runs `sprint.py sign "<name>"`,
  which signs the run's own report as `--principal "<name>"` does. A name that is a report, run
  or retro id is refused, while a person's name that only starts like one, such as Runa2, is
  accepted.
- **Older runs still sign.** A run closed before 6.6.0 is no longer refused over the cost-by-role
  figure its page was filed without, and a unit the close carried under a not-stop-ship ruling no
  longer stops the sign.

## What else changed

- **Schema v3 projects index cleanly.** `reconcile.py apply` writes a ULID row's id, Epic cell,
  Deps cell and title as the artefact's file spells them, groups stories under their epic when the
  Epic field is a markdown link, and no longer writes a garbled heading into `Stories by Epic`.
  `reconcile.py detect` checks ULID epic rows, and a fresh project's test-spec index now has an
  `ID` column. `artifact.py new --dry-run` and `artifact.py batch --dry-run` show a placeholder
  rather than an id the real run will not use, and `archive.py archive` finds a ULID index's
  master table.
- **The sprint report prints a v3 unit's id as its file spells it**, in the Markdown and the HTML
  page, and a report filed before that still revalidates and signs.
- **The evidence annex moves to version 1.3**, documenting the `unit_id_spelling` and
  `harness_wording` keys every filed report carries.
- **Token figures stop double-counting sub-agents.** The retro capture and the Copilot meter no
  longer add a supplied `--delegated-tokens` total on top of a reading that already holds the
  agents.
- **Smaller fixes.** Every shipped script is tracked executable; `config.get` parses each config
  file once per distinct content; the mutation runner reads changed lines under `color.ui=always`;
  the release evidence pack refuses a malformed report instead of raising a traceback; a persona
  card held by a failing rule names the rule to fix, then the check, then the brief when a FAIL
  review holds it too; `close_guard.py` is tracked executable; `file_finding.py file --dry-run`
  on a v3 project shows a placeholder id; the mutation runner reads changed lines under
  `diff.external` and textconv drivers; a refined request no longer ends in a blank line; and
  `lessons.py revalidate --close` leaves a blank line after a paragraph before its Status bullet.
  The same markdownlint rule still breaks after an ordered list item or an indented continuation
  line, which ships open as BG1860.

## Upgrading from 6.6.0

Reinstall, then carry each project across:

```bash
curl -fsSL https://raw.githubusercontent.com/DarrenBenson/sdlc-studio/main/install.sh | bash
python3 "$CLAUDE_SKILL_DIR/scripts/migrate.py"            # dry run: lists what it would change, writes nothing
python3 "$CLAUDE_SKILL_DIR/scripts/migrate.py" --apply    # restamps sdlc-studio/.version
```

**A run closed under 6.6.0 signs as before.** A 6.6.0 close recorded no readiness verdict, so
`sprint sign` does not judge a run that close left awaiting its signature, and signs it over any
unanswered item its report carries. To have its checklist judged first, run `sprint close` again
under 6.6.1: an unsigned run needs no `sprint reopen`, and the re-close records the verdict. If it
reads not ready, answer each item, or record a waiver with `decisions.py waive --subject
rule:sprint-checklist:<item> --rationale "<why>" --authorised-by "<who>"`, then close again and
sign. A `not measured` row is never counted against the verdict.

**Answer the goal panel before you close.** A goal panel left unanswered now holds the sign. Have
each seat record its answer with `sprint.py goal-review record`, or waive the `goal-judged` row.

**The backlog-record test marker is not in this release.** US1429's change, which left the
tests of this repository's own backlog records off the push and ran them weekly, was reverted
before the cut (BG1845), so the push still runs them as in 6.6.0. US1429 and BG1829 (a Copilot
run's report offering a `lane return --agent` remedy) were both carried at the review cap without
an approval, so BG1834 and BG1835 on the disclosure page hold their open review findings. BG1829's
code ships, but its CHANGELOG entry was dropped until BG1835 is fixed.

**Nothing else needs a setting.** The readiness verdict, the close's labels and the v3 index
repairs apply on upgrade; the next `reconcile.py apply` repairs an index that already holds a
garbled heading.

## Known issues

Every open finding this release ships is listed by id on [the disclosure page](known-issues.md),
which `tools/known_issues.py write` generates from the bug corpus at the cut, together with the
count below, so the two cannot disagree.

**v6.6.1 discloses 48 open defects: 0 Medium, 48 Low.**

## For contributors to this repository

CI now runs the skill suite as six shards. `gate.py --run-tests` takes `--shard K/N` and
`--durations FILE`, places each module on the shard with the least recorded seconds from
`tools/test-durations.json`, and records each test's measured seconds in
`sdlc-studio/.local/suite-durations.json`. One `skill-combine` job judges the 80% coverage floor
and the noise budget over every shard, through `tools/test_noise.py --judge-shards`.

## Sources

Unit ids behind each passage, in this repository.

| Passage | Ids |
| --- | --- |
| Why this release | CR0774, RPT0052, RPT0053 |
| `sprint sign` refuses a run not ready | CR0774, US1433, US1434 |
| Older runs still sign | BG1815 |
| The backlog-record test marker is not in this release | US1429, BG1845, BG1834, BG1835, BG1829 |
| The close says what the sign will refuse | BG1827 |
| The sprint report prints a v3 id | BG1830 |
| Every shipped script is executable | BG1064 |
| The mutation runner under colour | BG1200 |
| The second-wave fixes: diff drivers, executable hook, v3 dry-run ids, persona remedy | BG1857, BG1863, BG1858, BG1859, BG1864, BG1861, BG1865 |
| The lessons log blank line, and the case still open | BG1146, BG1860 |
| Evidence pack refusal | BG1572 |
| The review-currency gate under git diff settings | BG1866, BG1867, BG1868 |
