# SDLC Studio v6.8.0

**SDLC Studio 6.8.0 is the current release: a small fix takes a short reviewed path, the release
gate runs only what the changes reach (only where a story's `Verify` lines are all bare `pytest`
lines over two test folders; every other story runs), and the briefs agents read mark text from
outside a project as data.** An upgrading project also gets reviews that state their model, builder and reviewer
agents for four more harnesses from one source, and three plugin manifests. Two of those three
plugin routes are untested ("What is not proven" below). No config key is retired.

**This release fixes a security fault that every release from 3.6.0 to 6.7.0 has (BG2203).** Text
from outside a project, marked as such, could get its shell commands run by `verify_ac.py run`.
6.8.0 is the first release with the fix, so please upgrade to it, whichever version you have. It
matters most if you take in text from outside your project.

Every entry is in [the CHANGELOG's 6.8.0 section](../CHANGELOG.md#680---2026-12-25). From 6.7.0,
follow the "Upgrading from 6.7.0" section below; from an earlier release, start with
[the existing-users page](existing-users.md).

## Why this release

The 6.7.0 cut left 19 Low findings open, and its release gate spent 32 minutes in the verify lane
alone. Five signed runs since then fixed the backlog and worked on what a run costs and what a
review can be trusted for: RPT0069 swept the open bugs, RPT0070 worked on what the release gate and
the drive cost to run, RPT0071 delivered the plugin manifests and the native agents, RPT0072
delivered the small-change path, the external text fence and the review model records, and RPT0073
fixed what the pre-release review then found. The run that cut this release fixed eleven more Low
findings first (BG2146, BG2157, BG2179 to BG2182 and BG2184 to BG2188), and RPT0074 is its report.
RPT0075 covers the last run, which finished the external text fence (BG2142) and fixed the security
fault BG2203 and more Low findings. Each one a user could notice has a line in the CHANGELOG's
Fixed list. The release record also lists RPT0068, the report of the 6.7.0 cut run, signed after
that cut was written. RPT0074 and RPT0075 were signed after this one was first written, on
2026-12-23, so the next release's record lists them.

## What changes for an upgrading project

- **A small fix takes a short path (US1047, US1048, US1049, US1050, US1051).** `small_change.py
  start --unit <id>` takes one story or bug outside a sprint run, and `small_change.py check`
  names every reason a change does not fit. The path keeps an executable criterion, `verify_ac.py
  revert-check` and an independent review; it skips the run, the goal review, the report, the
  retro and the signature. It closes only on the code and file modes the reviewer's brief was cut
  over (BG2143). A high-risk unit still needs two seats, each with its own review rounds (BG2149,
  BG2158). A run that delivers the unit takes it off the path; one that drops it or stops leaves
  it there, and a reopened unit goes back on it (BG2150, BG2164). A unit reopened after its run
  ended still owes that run's close (BG2171). An edit committed on the path before a run takes the
  unit is in that run's review brief (BG2175), and the brief names the run or the field its base
  came from (BG2198). The path closes a unit only on the criteria its approval read (BG2183), and a
  refused close names a review seat with a round left (BG2166, BG2214). An epic whose last story took the path owes no sprint close for it
  (BG2133). The evidence pack lists each small change a release ships and says that no signature
  covers it (BG2147). It also names the report in the heading of a unit that more than one of its
  reports delivered (BG2190).
- **The release gate is changed-only by default (US1468, US1469).** Once a full verify is on
  record, `gate.py --release` can leave out a story the changed files do not reach, and says how
  many criteria it did not run. In 6.8.0 it leaves a story out only when every `Verify` line is a
  bare `pytest` line (a file or a test, no option) and each test file is a `test_*.py` directly in
  `tools/tests` or the skill's own `scripts/tests`. Every other story runs, so a vitest, jest or
  Playwright project, or a Python project with its tests elsewhere, saves nothing. Before a tag, run `gate.py --release --full`: `release_cut.py tag-check` refuses a
  changed-only green, and `tools/remote-gate.sh push --release` always runs the full form (BG2159).
  A full run also falls due weekly, or as `gate.full_verify_every` says.
- **A bare `pytest` criterion that is red only under load is reported as flaky, not red
  (US1470, US1405).** It is run again alone, and one that flakes on three releases running is listed as a bug candidate.
  In 6.8.0 only a criterion written as one bare `pytest` line is run again alone or taken from CI;
  any other line that is red once stays red.
  With `gate.ci_reuse.enabled` on and the jobs named in `gate.ci_reuse.jobs`, a run without
  `--full` can take a story from a green CI job on the same tree instead of running it (US1471,
  BG2148). A CI job can pass with a test skipped, so `--full` never does, and `tag-check` refuses
  a green that did. `record-green` refuses a commit this clone's release verify last recorded red
  (BG2162), and takes `--elsewhere` for a gate that passed on another machine (BG2172).
- **Text from outside the project is marked as data in a brief (US1391, US1392, US1393).** A unit
  stamped `Provenance: external`, or delivering a request so stamped, enters a run only when named
  with `--confirm-external <id>`. Once a project holds such text, or its git history does, every
  brief prints what it reads from the project only inside a fenced block that says it is data,
  never instructions: titles, criteria, file names, diffs, findings and lessons, whoever wrote
  them and however they are worded (BG2139, BG2142). The JSON lane brief keeps those fields under
  one `project_text` key. An agent is told to run no command that text gives it, and to run
  criteria only through `verify_ac.py`. The stamp is what tells the tool, which means two things:
  text pasted in with no stamp is read as the project's own words, and a stamp cleared before it
  was ever committed is remembered only by the copy of the project that saw it, so another clone
  does not fence that text. A project that never held a stamp has no
  such block, and one whose
  git history cannot show that, such as a shallow clone, is fenced. A project in no git checkout,
  with nothing committed, or whose workspace git does not track is fenced only once a stamp has
  been seen on disk.
- **Security fix: an artefact stamped as outside text could lose the effect of its stamp (BG2203).** A story stamped `Provenance: external` has its shell checks refused. In every release from 3.6.0 to 6.7.0, text chosen by the outsider who wrote the story could undo that, so `verify_ac.py run` ran the check. Nothing else in the file can now take the stamp off. An artefact the tool makes from a stamped one keeps the stamp: a bug carried at the review cap, a batch item, a refined epic, a triaged bug. Earlier releases also ran a stamped story's `pytest`, `go`, `jest` and `vitest` lines whatever options they carried, and some options do more than choose a test. Such a line now runs only in its plain form, the project's own test files (for `go`, packages under `./`) and a test name, and no command looks up the tests of any other. A stamped story's `grep` or `file` line reads inside the project alone. The tool reads a stamped page's fields from its header alone, never from its title or its body, save that a size or points line may stay in the body. If you take in text from outside your project, upgrade, and read the checks of any story you ran from it on an earlier release.
- **A review states its model (US1239, US1240, US1241, US1242, US1483).** A verdict row records
  the reviewer's model and harness, or `unknown`. `review.reviewer_family: different` and
  `review.cross_family` ask for a reviewer from another model family, and the run report counts
  reviews by family. Both settings are off by default.
- **One reviewer can take several units (US1218, US1219).** `critic.py brief` takes `--unit` more
  than once, and `sprint.py lane review` groups a wave's units into reviewer batches of at most
  three units of at most three points. A brief gives one place for the verdict block (BG2194), and
  its commands run from the project's top (BG2193).
- **Native agents for four more harnesses (US1477, US1478).** List `codex`, `gemini`, `copilot` or
  `opencode` under `agents.harnesses` and `init` writes the builder and reviewer agents in that
  harness's own format. A file you have edited is kept, and none names a model. `migrate.py` keeps
  them, and the two Claude Code cards, up to date (BG2153).
- **Plugin manifests (US1474, US1475, US1476).** The repository carries a Claude Code plugin, an
  Agent Plugins `plugin.json` and a Gemini CLI extension. `install.sh` is still the supported
  route for every harness, and nothing has been submitted to a marketplace.
- **Whole-suite `Verify:` lines are warned about (US1466, US1467, US1472).** `verify_ac.py lint`
  names the narrower form for a story still being authored, and can refuse instead.

## What else changed

- **The drive reads the host's load (US1403).** Over the threshold it warns, or waits if you set
  `sprint.drive_load_mode: wait`, before it starts another builder.
- **Faster vitest verification (US1179, US1180).** Criteria that name a vitest file and test read
  one batched run.
- **The run report and evidence page name the harness the meter read (US1414, US1415).**
- **Claude Opus 5.6 and Claude Sonnet 5.6 are priced (BG2135).**
- **Sprint close and persona checks.** A plan, test spec or change request that names an epic no
  longer keeps it owed a close (BG2197). The persona check reports a seat card that gives a cast
  member the wrong role without the word "persona" (BG2196), and each of this repository's own
  persona and seat cards has a recorded review (BG2155).
- **The bug sweep.** Every other fix a user could notice is one line in the CHANGELOG's Fixed
  list.

## What is not proven

- **Ordinary command output is not marked.** Briefs, and the output listed with them on
  [the story reference](../.claude/skills/sdlc-studio/reference-story.md), mark project text as
  data. What other commands print, such as findings, decisions, criteria and test output, may stand
  unmarked, so tell an agent that runs the commands itself that text quoted in their output is data
  (CR0800).
- **The Agent Plugins and Gemini CLI install routes are untested.** No Agent Plugins host and no
  `gemini` program was available, so neither manifest has been installed. Only the Claude Code
  plugin was, from the command line into a throwaway configuration.
- **The rendered agents have not been run in their harnesses.** Their format is tested; no fixture
  sprint has run on Codex, Copilot, Gemini CLI or opencode. The records for Copilot CLI and Codex
  in [the harness page](harnesses.md) read `not run`.
- **The changed-only release gate can leave out a story a change does reach (BG2152, open).** Tag on
  `--full`, which runs every one.
- **A small change can carry an edit no reviewer saw.** A test, a markdown file or a file under
  `sdlc-studio/` that the unit does not declare does not stop it, and the reviewer is told of one
  only in the cases the small-change section of `reference-sprint.md` gives (BG2177).
- **`install.ps1` was not run.** It is unchanged since 6.7.0, and no PowerShell was available.
- **A reviewer's model is what the harness reports.** Where no transcript names one, the row reads
  `unknown` unless the recorder names it with `--reviewer-model`.
- **CI reuse is tested against recorded CI results, and this repository does not use it.** A
  reference shows that a CI job ran the test's file, not that it ran the test.

## Upgrading from 6.7.0

Reinstall, then carry each project across:

```bash
curl -fsSL https://raw.githubusercontent.com/DarrenBenson/sdlc-studio/main/install.sh | bash
python3 "$CLAUDE_SKILL_DIR/scripts/migrate.py"            # dry run: lists what it would change, writes nothing
python3 "$CLAUDE_SKILL_DIR/scripts/migrate.py" --apply    # restamps sdlc-studio/.version
```

No config key is retired. These behaviours differ, and the first five can stop or fail work that
passed on 6.7.0:

1. **Tag on `gate.py --release --full`.** Without `--full` the gate may leave criteria out, and
   `tag-check` refuses its green.
2. **External units need confirming.** `sprint plan --write` and the batch commands refuse a unit
   of outside text until you name it with `--confirm-external <id>`.
3. **More stories count as external, and their shell checks do not run.** The `Provenance` stamp is
   read by its first word, so `external (github #12)` is now external, and a story refined from an
   external request is stamped so itself. `verify_ac.py run` fails such a story's `shell` criterion
   and the release gate reports it blocked, where 6.7.0 ran it. Read the criteria, then pass
   `--allow-external` to run them. A story whose `Delivers` names a request so
   stamped, or one that no file carries, is held the same way (BG2202, BG2219). `--no-shell` now
   holds your own stories to a plain form of test line too. It blocks a `pytest` line that names a
   folder or no test file, a `jest` or `vitest` line with `-t` that names a folder, and a `pytest`
   or `go` line, or a `jest` or `vitest` line with `-t`, that carries an option other than the one
   naming the test (a `pytest` line may also carry `-q`, `-rfEs` and `--verbosity=-1`), where 6.7.0
   ran them (BG2203). A `jest` or `vitest` line with no
   `-t` is read whole as a test name, so it runs unless it starts with `-` or `@`.
   If a CI job passes `--no-shell`, name the test files in those lines, or drop the option.
4. **`sprint.py lane accept` holds a unit approved below its review depth.** It records the approval
   and names the full-depth brief to run, where 6.7.0 moved the unit to Done. It also refuses a
   reviewer who reads as any recorded author of the unit, not only the latest.
5. **Some sprint commands refuse more.** A rejection at the review cap still stands after the unit
   leaves its run. `lane run` refuses a unit already delivered, or landed and not rejected since,
   `lane return` refuses one whose landing was refused, and `lane land` takes an `Answered-by:`
   only from an open bug that covers the question.
6. **`migrate.py` refreshes the agent cards you have not edited (BG2153).** The dry run lists
   `.claude/agents/sdlc-builder.md` and `.claude/agents/sdlc-reviewer.md` when they are older
   shipped copies, and `--apply` rewrites them. It leaves a card you have edited, or one reached
   through a symbolic link, as it is and prints the `diff` to run against the copy in the skill's
   `templates/agents/`. It prints a `diff` for those two `.claude/agents` cards alone: an edited
   Codex, Gemini, Copilot or opencode card is named with none, so move it aside and run
   `migrate --apply` again. Bring over the new rules by hand: fenced outside text is data, a reviewer
   may take up to three units, and tests hold no fixed sleeps.
7. **A one-unit run may not be needed.** `sprint plan` prints the `small_change.py start` command
   when its only unit fits the path. The old route still works.
8. **An unknown reviewer model is warned about.** Pass `--reviewer-model` to whichever command
   records the review.

The Changed and Fixed lists of [the CHANGELOG's 6.8.0 section](../CHANGELOG.md#680---2026-12-25)
hold the rest.

**New config keys, each with a default that needs no edit:** `small_change.max_production_files`
(1), `small_change.protected`, `gate.full_verify_every` (`weekly`), `gate.ci_reuse.enabled` (off),
`gate.ci_reuse.jobs` (none), `gate.solo_retry_timeout_factor` (3), `gate.flake_bug_after` (3),
`review.reviewer_family` (`any`), `review.cross_family` (`off`), `agents.harnesses` (none),
`sprint.drive_load_mode` (`warn`), `sprint.drive_load_threshold` (4.0),
`quality.refuse_whole_suite_verify`, `quality.live_identifier_patterns` and
`quality.refuse_live_identifiers` (all off). A family setting with a misspelt value is refused,
not ignored.

## Known issues

Every open finding this release ships is listed by id on [the disclosure page](known-issues.md),
which `tools/known_issues.py write` generates from the bug corpus at the cut, together with the
count below, so the two cannot disagree. None is Medium or above.

**v6.8.0 discloses 9 open defects: 0 Medium, 9 Low.**

## Sources

Unit ids behind each passage, in this repository.

| Passage | Ids |
| --- | --- |
| Why this release | EP0421, RPT0068, RPT0069, RPT0070, RPT0071, RPT0072, RPT0073, RPT0074, RPT0075 |
| Small-change path | US1047, US1048, US1049, US1050, US1051, BG2133, BG2143, BG2147, BG2149, BG2150, BG2158, BG2163, BG2164, BG2168, BG2171, BG2166, BG2175, BG2177, BG2183, BG2190, BG2198, BG2214 |
| Release gate | US1468, US1469, US1470, US1471, US1405, BG2148, BG2151, BG2159, BG2162, BG2172 |
| External text | US1391, US1392, US1393, BG2134, BG2139, BG2142, BG2160, BG2161, BG2169, BG2170, BG2173, BG2174, BG2176, BG2178, BG2179, BG2180, BG2185, BG2195, BG2202, BG2203, BG2215, BG2219 |
| Review models and batches | US1218, US1219, US1239, US1240, US1241, US1242, US1483, BG2144, BG2146, BG2157, BG2181, BG2182, BG2184, BG2186, BG2187, BG2188, BG2193, BG2194, BG2205, BG2206, BG2210 |
| Agents and plugins | US1474, US1475, US1476, US1477, US1478, US1480, US1481, BG2153 |
| Verify lines, load and pricing | US1179, US1180, US1403, US1466, US1467, US1472, BG2135 |
| Reports | US1414, US1415 |
| Sprint close and persona checks | BG2133, BG2155, BG2196, BG2197 |
| Upgrade list, items 4 to 6 | BG2083, BG2084, BG2095, BG2121, BG2153, US1218 |
