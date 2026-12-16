# SDLC Studio v6.6.2

**SDLC Studio 6.6.2 is the current release: a story is asked the Definition of Ready on every
path to Ready or Done, a Done story reopens only on `--force`, a bug is refused without its
summary, steps and fix, and a run's cost is read from the live session's transcript.**

Every entry is in [the CHANGELOG's 6.6.2 section](../CHANGELOG.md#662---2026-12-14). From 6.6.1,
the "Upgrading from 6.6.1" section below is the whole path; from an earlier release, start with
[the existing-users page](existing-users.md).

## Why this release

6.6.1 shipped with 48 Low findings open, and the reviews of the runs that fixed them found more.
Five signed runs (RUN-01M9FYJY, RUN-01M9G9F2, RUN-01M9J4FZ, RUN-01M9N1TC and RUN-01M9RZ6R,
reported in RPT0055 to RPT0059) and this run, RUN-01M9SYPR, which cuts the release, fixed most
of the bugs open at each run's plan and the follow-ups their own reviews filed; each report names
the units it carried or dropped. Most entries are fixes; one is new: a ledger for correcting a
sealed run's spend. The release record also lists RPT0054, the report of RUN-01M9CSD6: its
fixes shipped in 6.6.1, but it was signed after the 6.6.1 cut was written.

## What changes for an upgrading project

- **A story is asked the Definition of Ready on every path (BG1679, BG1912, BG1956).**
  `transition.py set --status Ready` refuses a Draft or Proposed story that misses it, a story
  moved to Ready or Done through Blocked, Planned, In Progress or Review is asked as one from
  Draft is, and a Ready story missing an enforced item (`Affects` or `Points`) is refused at
  Done however it reached Ready, unless a recorded override or `sprint.breakdown: judgement`
  lets it through.
- **A Done story reopens only on `--force` (BG1967).** Moving a Done story to any status that is
  not terminal is refused unless `--force` asks for the reopen, which is recorded in its
  `Forced-override` field.
- **A bug needs its summary, steps and fix (BG1954, BG1969).** `artifact.py new --type bug` and
  `batch --type bug` refuse a bug without them before any id is reserved, instead of writing
  placeholders that validate then reports as unresolved, and `triage` mints each bug with
  scaffold lines in their place. Pass `--summary`, `--steps` and `--fix`.
- **A run's cost is read from the live session (BG1904).** The token meter reads the live
  session's transcript in the repository's folder of the harness store or in any folder of the
  store whose session works under the repository. A run whose only candidate is a finished
  session records no stamp and warns, naming `SDLC_STUDIO_TRANSCRIPTS`, so its cost reads NOT
  MEASURED rather than zero.
- **A run read by more than one harness is priced part by part (BG1941, BG1953, BG1888).** Each
  harness's tokens are priced at that harness's own prices, so a Copilot part on a plan billed by
  request is no longer priced at a token rate beside a Codex part on the same model id.
- **A sealed run's spend can be corrected (US1438).** `sprint.py spend-correction record` appends
  a corrected spend to the tracked `sdlc-studio/reports/spend-corrections.jsonl` without touching
  the signed report, and `spend-correction show` prints the signed reading beside its
  corrections.
- **`sprint sign` signs a run with later commits on top of its close (BG1948, BG1949).** The sign
  re-derives the page from the close commit with the machine state the close read, and writes
  the signature onto the page again.

## What else changed

- **The `grep` Verify verb reads its flags (BG1024, BG1896, BG1929).** A leading `-E`, `-q`,
  `-r`, `-R`, `-i` or `-e <pattern>` is a flag, `--` ends the flags, and an unknown leading flag
  or a chained grep is refused, so a criterion can no longer pass by matching flag text.
- **The review-currency carve-out excuses only close bookkeeping (BG1869, BG1891, BG1927,
  BG1959, BG1970).** A changed line that merely mentions a close-owned field, or one inside a
  code fence or an indented code block, is no longer excused. BG1971 (indented heading and break
  lines the code reader still over-reads) ships open.
- **Status notes and deferrals (BG1733, BG1939, BG1754).** `transition.py set` carries a
  parenthesised status note onto the new status unless it holds a release tag or a date, and a
  story blocked by `sprint decision defer --block` returns to its earlier status when its last
  open blocking decision is resolved.
- **Indexes (BG0946, BG1839, BG1840, BG1842, BG1881, BG1893, BG1895, BG1913, BG1914, BG1926,
  BG1931, BG1957).** A row is filed in the table a declared status-column alias names; index
  stamps follow their rows; and `reconcile apply` rewrites a Deps cell in another id spelling
  while holding one that marks or repeats an id.
- **Lessons (BG1011, BG1860, BG1884, BG1890, BG1905, BG1922, BG1950, BG1960).** `lessons add
  --global` no longer writes unfilled template sections and accepts template syntax inside code,
  and `lessons revalidate --close` gives its Status bullet the marker and blank line markdownlint
  wants after a list, a nested item or a thematic break. BG1974 (a marker taken from inside a raw
  HTML block) ships open.
- **Retitles and links (BG1435, BG1566, BG1889, BG1897, BG1918, BG1920).** A retitle repoints a
  reference-style definition and a root Markdown file's links, and the link checker reads every
  help page.
- **Smaller fixes.** `status.py --brief` exists (BG0977); `config.py show` without PyYAML names
  the fix rather than raising (BG1642); `init.py run` seeds `personas.standard: block` (BG1671)
  and fills the TSD's coverage tokens (BG1880, BG1908); `atomic_write` keeps line endings as
  given, so CRLF text no longer doubles its CR on Windows (BG1917); the release cut leaves
  `changelog.d/.gitkeep` behind (BG1787); and the mutation runner reports an edit that breaks
  compilation as an error row rather than a kill (BG1615).

## Upgrading from 6.6.1

Reinstall, then carry each project across:

```bash
curl -fsSL https://raw.githubusercontent.com/DarrenBenson/sdlc-studio/main/install.sh | bash
python3 "$CLAUDE_SKILL_DIR/scripts/migrate.py"            # dry run: lists what it would change, writes nothing
python3 "$CLAUDE_SKILL_DIR/scripts/migrate.py" --apply    # restamps sdlc-studio/.version
```

**A story in Ready that misses `Affects` or `Points` is refused at Done.** Fill in the field, or
record an override, before the move. A project on `sprint.breakdown: judgement` is let through.

**Reopening a Done story takes `--force`.** A script or habit that moved a Done story back to
Draft or Ready now passes `--force`, and the reopen is recorded in `Forced-override`.

**Filing a bug takes `--summary`, `--steps` and `--fix`.** A filing script or agent instruction
that passed only a title is refused, writing nothing; add the three.

**A run that reads NOT MEASURED where it read zero is the meter telling the truth.** Point
`SDLC_STUDIO_TRANSCRIPTS` at the folder holding the live session's transcript if the harness
files it elsewhere.

**Nothing else needs a setting.** The index, lessons and link fixes apply on upgrade.

## Known issues

Every open finding this release ships is listed by id on [the disclosure page](known-issues.md),
which `tools/known_issues.py write` generates from the bug corpus at the cut, together with the
count below, so the two cannot disagree.

**v6.6.2 discloses 10 open defects: 0 Medium, 10 Low.**

## Sources

Unit ids behind each passage, in this repository.

| Passage | Ids |
| --- | --- |
| Why this release | RPT0055, RPT0056, RPT0057, RPT0058, RPT0059 |
| The Definition of Ready on every path | BG1679, BG1912, BG1956, BG1966 |
| A Done story reopens only on `--force` | BG1967 |
| A bug needs its summary, steps and fix | BG1954, BG1969 |
| The cost read from the live session | BG1904, BG1925 |
| Pricing part by part | BG1888, BG1941, BG1953, BG1958 |
| The corrected-spend ledger | US1438, BG1932 |
| Sign over later commits | BG1948, BG1949 |
| The `grep` Verify verb | BG1024, BG1896, BG1929 |
| The review-currency carve-out | BG1869, BG1891, BG1927, BG1959, BG1970 |
