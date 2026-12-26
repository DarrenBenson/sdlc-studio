# SDLC Studio v6 for existing projects

You already run SDLC Studio on a project and want to know what v6 changes, what it removes
from your project and what you must change by hand. This page is the whole answer; the
[README](../README.md) stays focused on newcomers.

**The one-line summary: v6 retires the per-unit review ceremony, and `migrate` removes what your
project kept for it.** Plan review, the test-plan and repair-plan gates, the mutation ledger,
per-unit sign-off and the batch review are gone. One verdict per unit (`critic.py record`) decides
whether a unit was reviewed, and the operator signs the run once with `sprint.py sign`. Your
artefacts are safe: ids stay valid, nothing is renamed, and every judgement is reported to you
rather than made for you. The upgrade steps below are parsed out of this page and executed against
a fixture by the skill's test suite, so if they stop working, a build reddens rather than this
page misleading you.

## Upgrading to v6

### Upgrade steps

Install v6 first (the [README](../README.md) has the command), then run these from the project
root. The scripts live in the skill's `scripts/` directory; `/sdlc-studio migrate` runs the same.

```bash
migrate.py
migrate.py --apply
# add the conformance.adopt_after line migrate named, if it named one
gate.py
```

1. **`migrate`** is a dry run. It prints what it would upgrade deterministically and what needs a
   human, and writes nothing.
2. **`migrate --apply`** writes only the deterministic set, then prints the same needs-a-human
   list.
3. **Work the needs-a-human list.** On a project with history it names the
   `conformance.adopt_after: <id>` line to add under `conformance:` in
   `sdlc-studio/.config.yaml`, listing each unit the conformance lane would fail and what it
   misses, so you can check none of them is recent work before grandfathering it. `migrate` never
   writes that line: the cutoff is a judgement about your history.
4. **`gate.py`** judges the upgraded project (commit the upgrade first: on an uncommitted tree it
   judges only the diff). A lane that fails names its own remedy; an index `migrate` found drifted
   shows as a warning until `reconcile apply` regenerates it.

To see where the codebase itself stands, before or after the upgrade, run `audit --profile repo`:
a zero-setup, three-leg audit that puts every candidate finding through a refute panel and files
what it confirms as bugs and change requests.

**On the `6.0.0-rc.1` release candidate?** Reinstall. The candidate's version check reads a
pre-release as equal to its final release, so it never offers you the final. Later releases order
a pre-release below its final, so this happens once. Then run `migrate --apply` again: it restamps
`sdlc-studio/.version` with the version you now run.

### From 6.7.0 to 6.8.0

A project on 6.7.0 reinstalls, runs `migrate` (the dry run, which writes nothing) and then
`migrate --apply`, which restamps `sdlc-studio/.version`. No config key is retired. The rest of
this list is what 6.8.0 changes for a project's gate, runs and reviews ([the 6.8.0 release
notes](release-notes-v6.8.0.md)).

1. **Tag on `gate.py --release --full`.** Once a full verify is on record, `gate.py --release`
   can leave out a story the changed files do not reach, and `release_cut.py tag-check` refuses a
   changed-only green. In 6.8.0 it leaves a story out only when every `Verify` line is a bare
   `pytest` line (a file or a test, no option) and each test file is a `test_*.py` directly in
   `tools/tests` or the skill's own `scripts/tests`. Every other story runs, so a vitest, jest or
   Playwright project, or a Python project with its tests elsewhere, saves nothing.
   `gate.full_verify_every` sets how often a full run falls due (`weekly`).
2. **External units need confirming.** `sprint plan --write` and the batch commands refuse a unit
   stamped `Provenance: external`, or delivering a request so stamped, until you name it with
   `--confirm-external <id>`.
3. **More stories count as external, and their shell checks do not run.** The stamp is read by its
   first word, so `external (github #12)` is now external, and a story refined from an external
   request is stamped so itself. `verify_ac.py run` fails such a story's `shell` criterion and the
   release gate reports it blocked, where 6.7.0 ran it. Read the criteria, then pass
   `--allow-external` to run them. A story whose `Delivers` names a request so
   stamped, or one that no file carries, is held the same way (BG2202, BG2219).
   Once a project holds such a stamp, in its files or its git history, every brief prints project
   text inside a fence, and `lane brief --format json` moves those fields under `project_text`.
   The stamp is the only sign the tool has: outside text pasted in without one is not recognised,
   and a stamp cleared before it was ever committed is not known to another clone.
   A shallow clone, or a history git cannot open, is briefed as if it held one. A project in no git
   checkout, with nothing committed, or whose workspace git does not track is fenced only once a
   stamp has been seen on disk.

   6.8.0 also closes a way for an outside story's own text to undo its stamp and have a shell check run (BG2203). If you
   ran stories written by outsiders on an earlier release, read their checks. In a stamped story, and under
   `--no-shell`, a `pytest`, `go`, `jest` or `vitest` line runs only in its plain form: test files inside the
   project (for `pytest`, `test_*.py` or `*_test.py`; for `go`, packages under `./`) and a test name given by `::`, `-k`, `-t` or `-run`.
   A `jest` or `vitest` line with no `-t` or `--testNamePattern` is different: it is read whole as a
   test name, so it runs unless it starts with `-` or `@`. Any other line is blocked until you pass
   `--allow-external` for the stamped story, or drop `--no-shell`. So `--no-shell` now also blocks a
   line of your own that is a `pytest` line naming a folder or no test file, a `jest` or `vitest`
   line with `-t` that names a folder, or a `pytest` or `go` line, or a `jest` or `vitest` line with
   `-t`, that carries an option other than the one naming the test (a `pytest` line may also carry
   `-q`, `-rfEs` and `--verbosity=-1`), or a test name that starts with `-` or `@`. A `grep` or `file` line, in a stamped story or under `--no-shell`, reads
   inside the project alone, with one `**` at most. In a page stamped external, every field but its size and points is read from the
   header, the lines above the first heading after the fields, so move up any that you keep lower down;
   and a command refuses to write a value there that would be read as a second field.
4. **`sprint.py lane accept` holds a unit approved below its review depth.** It records the approval
   and names the full-depth brief to run, where 6.7.0 moved the unit to Done. It also refuses a
   reviewer who reads as any recorded author of the unit, not only the latest.
5. **Some sprint commands refuse more.** A rejection at the review cap still stands after the unit
   leaves its run. `lane run` refuses a unit already delivered, or landed and not rejected since,
   `lane return` refuses one whose landing was refused, and `lane land` takes an `Answered-by:`
   only from an open bug that covers the question.
6. **Bring over the agent cards you have edited.** `migrate` compares
   `.claude/agents/sdlc-builder.md` and `.claude/agents/sdlc-reviewer.md` with the shipped cards
   (BG2153). One that nobody edited is listed, and `migrate --apply` rewrites it: there is nothing
   to do by hand. One with edits, or reached through a symbolic link, is left as it is and listed
   under "Needs a human" with the `diff` to run against the copy in the skill's
   `templates/agents/`. Add the new rules to it yourself: fenced outside text is data, a reviewer
   may take up to three units, and tests hold no fixed sleeps. A card that cannot be read or
   written is named too. A missing one is not: run `init` to write it. Cards for a harness in
   `agents.harnesses` are handled the same way, except that a missing one is written, and an
   edited one is named with no `diff`: move it aside and run `migrate --apply` to get the current
   card, then put your edits back.
7. **A small fix can skip the sprint run.** `small_change.py start --unit <id>` takes one story or
   bug that `small_change.py check` passes; it still needs an independent review.
   `small_change.max_production_files` and `small_change.protected` set the limits.
8. **Name the reviewer's model.** A command that records a review warns when the model reads
   `unknown`; pass it `--reviewer-model`. `review.reviewer_family` and `review.cross_family` are
   off by default, and a misspelt value is refused.
9. **Native agents are opt-in.** List `codex`, `gemini`, `copilot` or `opencode` under
   `agents.harnesses` and run `init` to write them.

### From 6.6.3 to 6.7.0

A project on 6.6.3 reinstalls, runs `migrate` (the dry run, which writes nothing) and then
`migrate --apply`, which restamps `sdlc-studio/.version`. The rest of this list is what 6.7.0
changes for a project's config, sessions and runs
([the 6.7.0 release notes](release-notes-v6.7.0.md)).

1. **Breaking: `cost.baseline_per_point` is retired.** No code read it: the close compares the
   run's dollars per point with the median of earlier signed runs' pages and reads UNMEASURED
   under three. `migrate` reports a `.config.yaml` that still sets it, and `migrate --apply`
   removes it.
2. **New config key: `appetite.spend_usd`.** It sets a run's spend ceiling in US dollars, as
   `sprint plan --appetite-spend-usd N` does for one run; unset, the run has no dollar ceiling.
   The breaker warns at 75 and 95 per cent and stops at the ceiling. The token appetite
   (`appetite.spend`) is judged as before.
3. **Start each session with `/sdlc-studio start`.** `status.py start` prints one digest of the
   owed reviews, the dashboard, the hint, the top live lessons and the drift count.
4. **A builder that returns QUESTION holds its unit.** `sprint lane land` refuses the unit, with
   exit 2, until `.sdlc-hand-in/<unit>-question.md` is answered.

### From 6.6.2 to 6.6.3

A project on 6.6.2 reinstalls, runs `migrate` (the dry run, which writes nothing) and then
`migrate --apply`, which restamps `sdlc-studio/.version`. The rest of this list is what 6.6.3
changes for a project's bugs, reviews and run plans
([the 6.6.3 release notes](release-notes-v6.6.3.md)).

1. **Filing a bug takes `--reach`, `--invariant` and `--origin`.** `file_finding.py file`,
   `artifact.py new` and `artifact.py batch` for a bug take each path the defect reaches
   (`--reach`, repeatable), the invariant its first criterion states (`--invariant`) and where it
   came from (`--origin regression|gap|pre-existing` with `--origin-source`). Left out, each is
   derived and warned about; confirm it before the bug is built.
2. **A bug in the new shape is checked for them; bugs filed before the upgrade are not.** The
   rule keys on a bug's shape, not its date: `validate.py check` reports an open bug with a
   `## Reach` heading or an `(invariant)` criterion that has no real `## Reach`, no
   `AC1 (invariant)` first criterion or no valid `> **Origin:**` line as `bug-reach`,
   `bug-invariant` or `bug-origin`, errors the gate's validate lane counts. The filing commands
   write all three, deriving one left out with a warning. A bug in the earlier shape is not
   judged, so the existing backlog needs no edit; `conformance.adopt_after` exempts a bug in the
   new shape (`reference-upgrade.md`).
3. **A `[pre-existing]` finding no longer holds a bug.** A REJECT whose findings are all
   `[pre-existing]` lets the bug move to Fixed unless it is carried at the review cap, and a
   top-risk-class bug still waits for its second seat. File each finding as its own bug.
4. **`sprint plan --worklist RPTxxxx` plans only Medium and higher.** A run's close leaves its Low
   follow-ups in the backlog for the next planned sweep; pass `--include-low` to plan them from
   the report too.

### From 6.6.1 to 6.6.2

A project on 6.6.1 reinstalls, runs `migrate` (the dry run, which writes nothing) and then
`migrate --apply`, which restamps `sdlc-studio/.version`. The rest of this list is what 6.6.2
changes for a project's stories, bugs and run costs
([the 6.6.2 release notes](release-notes-v6.6.2.md)).

1. **A story is asked the Definition of Ready on every path to Ready or Done.** A Ready story
   missing `Affects` or `Points` is refused at Done however it reached Ready, unless a recorded
   override or `sprint.breakdown: judgement` lets it through. Fill in the field before the move.
2. **Reopening a Done story takes `--force`.** A move from Done to any status that is not
   terminal is refused without it, and the reopen is recorded in the story's `Forced-override`
   field.
3. **Filing a bug takes `--summary`, `--steps` and `--fix`.** `artifact.py new --type bug` and
   `batch --type bug` refuse a bug without them and write nothing, so a filing script or agent
   instruction that passed only a title needs the three.
4. **A run's cost may read NOT MEASURED where it read zero.** The meter reads the live session's
   transcript; when the only one it finds is a finished session it records no stamp and warns,
   naming `SDLC_STUDIO_TRANSCRIPTS`. Point that variable at the live session's transcript folder.

### From 6.6.0 to 6.6.1

A project on 6.6.0 reinstalls, runs `migrate` (the dry run, which writes nothing) and then
`migrate --apply`, which restamps `sdlc-studio/.version`. The rest of this list is what 6.6.1
changes when you sign a run ([the 6.6.1 release notes](release-notes-v6.6.1.md)).

1. **`sprint sign` refuses a run its close recorded as not ready.** The close records `READY TO
   SIGN` or `NOT READY TO SIGN: <n> item(s): <ids>`, and the sign names each unwaived checklist
   item and seals nothing. Answer the item, or waive it with `decisions.py waive --subject
   rule:sprint-checklist:<item> --rationale "<why>" --authorised-by "<who>"`, then close the run
   again and sign. A `not measured` row is never counted.
2. **A run closed under 6.6.0 signs as before.** Its close recorded no readiness verdict, so
   `sprint sign` does not judge it. To have its checklist judged first, run `sprint close` again
   under 6.6.1; an unsigned run needs no `sprint reopen`.
3. **A silent goal panel holds the sign.** A goal judged achieved beside a panel that was
   `UNANSWERED` reads NOT RUN on the `goal-judged` row. Have each seat answer with `sprint.py
   goal-review record`, or waive the row.
4. **`/sdlc-studio sprint sign "<name>"` names only who signs**, and refuses a name that is a
   report, run or retro id.
5. **A schema v3 project's indexes repair themselves.** The next `reconcile.py apply` writes each
   ULID row as the file spells its id and repairs a garbled `Stories by Epic` heading. No setting
   is needed.
6. **US1429's change was reverted (BG1845).** The push still runs the tests of the skill
   repository's own backlog records, as in 6.6.0; BG1834 and BG1835 on the known-issues page hold
   the open review findings of US1429 and BG1829, both carried at the review cap.
7. **CI runs in six shards.** For a contributor to the skill repository, `gate.py --run-tests`
   takes `--shard K/N` and `--durations FILE`, and one `skill-combine` job judges coverage and the
   noise budget over all six. A consuming project's own CI is unchanged.

### From 6.5.1 to 6.6.0

A project on 6.5.1 reinstalls, runs `migrate` (the dry run, which writes nothing) and then
`migrate --apply`, which restamps `sdlc-studio/.version`. The rest of this list is what 6.6.0
changes in your project's cost per point
([the 6.6.0 release notes](release-notes-v6.6.0.md)).

1. **A land is refused at most once per cause, with no setting.** `sprint lane brief` states the
   self-check's claim-surface rules and the command the commit hook runs (CR0760); `sprint lane
   land` names the self-check records it wrote rather than leaving a file deleted; and a land
   waits for, or names, a push gate holding the gate host (US1369). A light re-review that
   answers a full REJECT is counted against the REJECT its own commit records (US1370), so
   `sprint drive step`'s paperwork commit passes the conformance lane.
2. **A script that passes a mangled field now gets a refusal.** `file_finding.py` and `artifact.py
   new` refuse a flag-passed `--title`, `--summary`, `--steps`, `--fix`, `--impact` or
   `--recommendation` showing a completed shell substitution, where they warned and filed it.
   Pass the text through `--fields-file` to file it verbatim. List flags such as `--ac` and
   `--option` are not checked.
3. **Spend is shown by role and model.** `sprint cost --anatomy` and the sprint report show each
   role's tokens and dollars on each model, and name a model the price table does not list as
   unpriced, with the priced total saying it excludes them.
4. **Put builders and repairs on a cheaper tier if you want the saving.** `routing.roles` ships
   empty, so every role inherits the session's model until you set it in
   `sdlc-studio/.config.yaml`:

   ```yaml
   routing:
     models: {medium: <your model id or alias>}
     roles: {builder: medium, repair: medium}
   ```

   A reviewer tier below the builder's is refused unless `routing.roles.reviewer_below_builder`
   names a decision recorded in `decisions.md`.
5. **Match the builder's cache lifetime to its card's.** `routing.cache_minutes` ships at 5 for
   the builder, 60 for the repair and 5 for the reviewer. If you took 6.5.1's one-hour builder
   cache (`experimental: {cacheTtl: 1h}`), the repair, which resumes the builder, already ships at
   an hour. No lane reads the builder's lifetime today. A project whose builder card keeps the
   five-minute cache sets `routing.cache_minutes: {repair: 5}`; otherwise a repair resumes a
   builder whose cache is cold.
6. **The orchestrator hands over past 150000 tokens of context.** Raise
   `sprint.orchestrator_context_budget` to hand over later; `off` or a value that is not a
   positive whole number reads as 150000 and does not turn it off. An orchestrator that cannot
   restart passes `--cannot-restart WHY` to `sprint drive step`.

### From 6.5.0 to 6.5.1

A project on 6.5.0 reinstalls, runs `migrate` (the dry run, which writes nothing) and then
`migrate --apply`, which restamps `sdlc-studio/.version`. The rest of this list is what 6.5.1
changes in how you work
([the 6.5.1 release notes](release-notes-v6.5.1.md)).

1. **Your review gets cheaper with no change.** v6.5.0 raised the cost per point for no measured
   gain, so 6.5.1 returns the default review to v6.4's level (D0670, CR0759): one seat per unit
   unless your `risk.components` map classes the unit `high`, a second round only after a REJECT
   that names a regression or a new defect, and a `[gap]` finding (a test-thoroughness gap or a
   wording point on the unit's own diff) recorded as owed while the unit moves once its criteria
   pass.
2. **Each heavier check is opt-in.** Each ships off; turn one on in `sdlc-studio/.config.yaml`
   only where the sprint report's Review yield appendix shows it catching defects. The brief's
   replay of the author's recorded mutants, which 6.5.0 ran on every brief, is
   `review.mutant_replay: on`. The gap hold, new in 6.5.1, keeps a unit whose APPROVE carries a
   `[gap]` until a commit naming it lands, and is `review.gap_hold: on`. The solution review,
   which 6.5.0 also shipped off, is `review.solution_review`, set as in step 7 of the 6.5 list
   below: `min_points` or `risk_classes` turns it on, and `panel` alone, which names the seats,
   turns nothing on.
3. **Take up the builder's one-hour cache by hand.** `init` seeds it into a new project, but an
   existing project's `.claude/agents/sdlc-builder.md` is left as it is. Add these two lines to
   its frontmatter; Claude Code reads them from version 2.1.248, and a harness without the
   setting ignores them:

   ```yaml
   experimental:
     cacheTtl: 1h
   ```

4. **Add the `[gap]` line to your own seat cards.** A project whose seat cards override the
   shipped ones keeps its own Lens until it says that only a `[regression]` or a `[new]`
   behaviour defect blocks.

### From 6.4 to 6.5

A project already on 6.4 installs PyYAML, reinstalls and runs `migrate`. The rest of this list is
what 6.5 changes in how you work.

1. **Install PyYAML first.** 6.5 requires it: run `python3 -m pip install pyyaml`, or install
   your distribution's PyYAML package (such as `python3-yaml` on Debian and Ubuntu, or
   `python-yaml` on Arch). Both installers refuse without it, and so do
   `gate.py` and every command that reads a present `sdlc-studio/.config.yaml`, rather than read
   your settings as the shipped defaults.
2. **Reinstall.** A plain `install.sh` or `install.ps1` fetches the latest published release; pass
   `main` as the version for the moving branch.
3. **`migrate`** is the dry run, and `migrate --apply` writes what it lists. A 6.4 project owes it
   its version stamp in `sdlc-studio/.version`; `personas.standard: report` in
   `sdlc-studio/.config.yaml` when the project holds its own cards and sets no value; and the
   removal of `require_ac_verification` where it is set, a key no code read.
4. **Switch the persona standard on when you are ready.** Under `report` a card that breaks a
   blocking rule still frames its seat, with one stderr line naming it. Run
   `persona_review.py check`, fix each card it names, and set `personas.standard: block` once it
   holds no card ([the persona standard](../.claude/skills/sdlc-studio/reference-persona.md#persona-rules)).
5. **The new keys are optional.** Each takes its shipped default until you set it:
   `personas.standard` (`block`), `ci.wait_timeout_minutes` (30), which no shipped script reads
   yet (BG1613, listed in [known issues](known-issues.md)), `ci.rerun_limit` (1),
   `review.rendered_paths` (`[]`); the spend ceiling `appetite.spend` (0) and `capacity.spend`
   (0), in priced input-equivalent tokens, 0 for none; an effort per kind of unit,
   `routing.effort.docs` (`{}`), `routing.effort.bug` (`{}`) and `routing.effort.code` (`{}`);
   and the solution review's `review.solution_review.min_points` (0) and
   `review.solution_review.risk_classes` (`[]`).
6. **Name each cache-read fall in the retro.** When the close names a role whose cache-read share
   fell, `retro validate` refuses the retro until its `## Cost` section has a bullet naming each
   such role ([cost regression](../.claude/skills/sdlc-studio/reference-sprint.md#cost-regression)).
7. **Turn on the solution review when you want it.** It is off at the shipped defaults. Once on,
   a builder writes an approach note before any code and a seat reviews it. These lines in
   `sdlc-studio/.config.yaml` turn it on; they are example values that turn the review on, not a
   recommended default:

   ```yaml
   review:
     solution_review:
       min_points: 3
       risk_classes: [high]
       panel: [qa, product, persona]
   ```

   `panel` names the seats that review a note: `sprint lane land` takes a unit only when qa,
   product and, if its story names a Persona, that persona each hold a GO on one digest of the
   note; leave it out and one seat's GO is enough.
   A unit's risk class is read through `risk.components`. `sprint lane land` refuses a unit the
   settings name until a seat's GO stands on its approach note: `critic.py approach brief` briefs
   the seat on the note and `critic.py approach record` records its verdict. The rest is under
   [lanes](../.claude/skills/sdlc-studio/help/sprint.md#lanes-dispatching-work-and-accepting-it-back).

### From 6.3 to 6.4

A project already on 6.3 reinstalls and runs `migrate`. The rest of this list is what 6.4 changes
in how you work.

1. **Reinstall.** A plain `install.sh` or `install.ps1` fetches the latest published release; pass
   `main` as the version for the moving branch.
2. **`migrate`** is the dry run, and `migrate --apply` writes what it lists. A 6.3 project owes it
   at most the version stamp in `sdlc-studio/.version`: 6.4 retires no config key or command, so
   `--apply` removes nothing.
3. **Leave the verdict ledger as it is.** A 6.3 `sdlc-studio/reviews/critic-verdicts.md` has no
   `Source` column. The first verdict recorded on 6.4 adds it and pads every earlier row with `-`,
   keeping its cells, so the ledger needs nothing from you. Upgrade everyone who records verdicts
   together: 6.3 reads a row with the new column as malformed and skips it.
4. **Record from the verdict file.** `critic.py brief` names a file under
   `sdlc-studio/reviews/verdicts/<unit>/` for the reviewer's own block, and the record command
   its footer prints reads it with `--from-verdict`. Commit the file with its row.
5. **On Copilot, say how you are billed.** For a Copilot plan still billed per premium request
   (a Pro or Pro+ annual plan kept on request-based billing), set
   `pricing.copilot_billing: requests` in `sdlc-studio/.config.yaml`; the default bills Copilot
   by token, in AI credits.
6. **The new keys are optional.** Each reads its shipped default until you set it:
   `risk.components` (`{}`), `routing.effort.builder` and `routing.effort.reviewer` (`inherit`),
   `routing.effort.reviewer_below_builder` (`""`), `personas.memory.validity_days` (90),
   `personas.memory.inject_max` (5), `pricing.copilot_billing` (`tokens`) and
   `sprint.fresh_session` (`warn`).

### From 6.2 to 6.3

A project already on 6.2 reinstalls and runs `migrate`. The rest of this list is what 6.3 changes
in how you work.

1. **Reinstall.** A plain `install.sh` or `install.ps1` fetches the latest published release; pass
   `main` as the version for the moving branch.
2. **`migrate`** is the dry run, and `migrate --apply` writes what it lists. A 6.2 project owes it
   only the version stamp in `sdlc-studio/.version`: 6.3 retires no config key or command, so
   `--apply` removes nothing.
3. **Keep a branch and PR per change, if you want one.** `release_strategy` now ships as `trunk`:
   an agent commits each unit to `main` when its gate passes and pushes `main`, with no branch and
   no PR. To keep 6.2's behaviour, set `release_strategy: pr-required` in
   `sdlc-studio/.config.yaml`.
4. **`sprint lane land` now commits a lane.** A builder stages exactly its Affects, leaves its
   hand-in files under `sdlc-studio/.local/lane/` and stops. Then
   `sprint.py lane land --worktree <path> --units <id>` commits it through your hooks and records
   its self-check, and `sprint.py lane accept` finishes the unit once its reviewer answers.
5. **Draft the lean agent definitions.** Run `init.py run` again (`--dry-run` previews it). It
   drafts `.claude/agents/sdlc-builder.md` and `.claude/agents/sdlc-reviewer.md`, and any other
   file it seeds that is missing, and leaves every existing file as it is.
6. **Outside Claude Code, name the harness.** The meter reads one harness's store. Set
   `SDLC_STUDIO_HARNESS` when more than one harness is signalled or keeps a store for the repo,
   or the run's cost gets no reading.
7. **Fix a stale `gate.py --run-tests` selector.** One naming a missing file, or a test its file
   does not hold, is now refused by name with exit 2 before any test runs.

### From 6.1 to 6.2

A project already on 6.1 takes two steps. The
[6.2.0 release notes](release-notes-v6.2.0.md#upgrading-from-61) give the whole path.

1. **Reinstall**, as above.
2. **`migrate`**, then **`migrate --apply`**. For a 6.1 project the dry run lists one
   deterministic upgrade, the version stamp, and `--apply` writes it to `sdlc-studio/.version`
   and changes nothing else: 6.2 retires no config key or command. The new keys,
   `review.author_self_check`, `review.brief_diff_lines` and `cost.baseline_per_point`, read their
   shipped defaults until you set them.

Two records then need committing. The first `lessons` command, or `retro.py extract`, moves a
legacy `sdlc-studio/.local/lessons.md` to `sdlc-studio/retros/LESSONS.md` and says to commit it.
From the first 6.2 close, each run's record is filed under `sdlc-studio/reports/runs/` beside its
report: commit both.

### From 6.0 to 6.1

A project already on 6.0 takes three steps: 6.1 retires the handoff writers and one config key.

1. **Reinstall.** A plain `install.sh` or `install.ps1` now fetches the latest verified release
   (the [README](../README.md) has the command); pass `main` as the version for the moving
   branch.
2. **`migrate`** is the dry run: it prints what it would change and writes nothing.
3. **`migrate --apply`** removes `review.policy` from `sdlc-studio/.config.yaml`, the one key 6.1
   retires: every project now carries a unit whose REJECT stands at the review-round cap
   (`review.max_rounds`). Both runs also name each line of your markdown docs that still names a
   retired handoff command, with what replaced it, except in the root `AGENTS.md` and
   `CLAUDE.md`: there they look only for retired config keys and verbs, so they name
   `handoff.py generate` but not `artifact.py new --type handoff` or `gate.py --require-handoff`.
   Neither run reads CI files or scripts, so search those, and the two root files for the two
   flags, yourself.

| Retired in 6.1 | Use instead |
| --- | --- |
| `handoff.py generate`, `artifact.py new --type handoff` | The signed sprint report hands over the remaining work: `sprint.py sign` seals it, and `sprint.py plan --worklist RPTxxxx` plans its open items as the next run |
| `gate.py --require-handoff` | The signed sprint report from `sprint.py sign`, which the close files and the operator signs |

The HO files already in `sdlc-studio/handoffs/` stay readable: they resolve by id, reconcile
cleanly and are never rewritten, and `handoff.py show` still prints the remaining-work join
without writing anything.

### What `migrate --apply` removes and what it leaves to you

It writes only what is deterministic and reversible:

- every retired key in `sdlc-studio/.config.yaml` (named in the table below), with its children,
  keeping every other byte; a comment that explained a removed key stays, and is yours to delete;
- the two retired `[check:]` tags in the Definition of Ready and Done, keeping each criterion as a
  human-judged line;
- the `sdlc-studio/.version` stamp (a project created by v6's `init` already carries one) and a
  container's legacy `Effort` converted to a `Size`.

It reports, and never writes:

- each `AGENTS.md`, `CLAUDE.md`, Definition of Ready or Done line naming a retired key or a
  retired verb, with its line number: edit those by hand;
- the `conformance.adopt_after` cutoff (step 3);
- the frozen review records under `sdlc-studio/reviews/`, reported as history and left as
  written; `sdlc-studio/.local/mutation-runs.json` is read by nothing.

It cannot see your own scripts or CI: search them for each name below. Two defaults also changed:
`review.line_coverage` is `off` (set `report` or `block` to keep measuring) and
`triage.low_consolidation` is `false` (set `true` to keep folding Low findings into one request).
Four gate lanes are gone, `mutation`, `evidence-drift`, `derived-depth` and `close-owed`, and
`gate.py --only` with one of them fails as an unknown check name.

### What replaces each retired name

A retired verb or flag is refused by name (exit 2, the reason printed, nothing written) or fails
as an argparse error; a retired key is ignored where it is still set.

| Retired in v6 | Use instead |
| --- | --- |
| `critic.py signoff`, `critic.py signoff-brief`, `sprint.py close --apply-signoff`, `sprint.py call --apply-signoff`, `sprint.py call --principal`, `persona_resolve.py panel --ceremony signoff` | The operator signs the run once, after the close: `sprint.py sign --report <RPT> --principal <name>`. `refine` and `triage` panels resolve as before |
| `sprint.py close --principal`, `sprint.py close --author` | Pass them to `sprint.py sign`; `close` accepts and ignores them |
| `review.signoff`, `review.two_role_after` (keys), `review.two-role` (`[check:]` id) | The operator signs the run at `sprint.py sign`; `migrate --apply` removes the keys and strips the tag |
| `critic.py evidence`, `critic.py sprint-review`, `sprint.py review-batch` | One delivery verdict per unit: `critic.py record` |
| `critic.py repair` | Answer a REJECT with a round-2 `critic.py record` from the same reviewer, or carry the unit at the review cap |
| `critic.py brief --phase`, and the same flag on `record`, `correct`, `show` or `supersede`; `critic.py record --kind` | Drop the flag: every verdict is a delivery verdict |
| `mutation.py register`, `mutation.py retract`, `mutation.py retractions`, `mutation.py audit`, `mutation.py run --from-plan` | No ledger is kept: measure on demand with `mutation.py run --story <id>` |
| `mutation.py run --unit` | Drop the flag; `run` records a series row, read back with `mutation.py yield --run <id>` |
| `review.mutation_evidence` (key), `repair.mutation-evidence` (`[check:]` id) | No repair-mutation gate: `migrate --apply` removes the key and strips the tag |
| `verify_ac.py testplan` (`derive`, `probe`, `rule`, `withdraw`), `verify_ac.py depth`, `verify_ac.py depth-check`, `plan_review.py`, `repair_plan.py` | Nothing: a unit's criteria and `Verify:` selectors are its plan and its proof, and it reaches Done or Fixed on them |
| `plan_review` (the block), `review.test_plan_after`, `review.plan_falsifiability`, `review.repair_plan_gate`, `review.repair_design_threshold`, `review.require_brief_provenance`, `quality.depth_parity_gate` | Read by nothing: `migrate --apply` removes them |
| `artifact.py new --target`, `artifact.py close --depth`, `transition.py set --depth` | Drop the flag: an acceptance criterion's `Verify:` line is its proof |
| `review.line_coverage_after` | Under `review.line_coverage: block` every unit is judged: set `report` to keep older units moving, or rule the uncovered lines with `verify_ac.py coverage rule`. `migrate --apply` removes the key |
| `review.policy` | Nothing to choose: every project carries a unit whose REJECT stands at the review-round cap (`review.max_rounds`), filing its findings as a bug; `migrate --apply` removes the key |
| `require_ac_verification` | Nothing to choose: no script ever read the key. The Done gate is `quality.done_requires_verified`, on by default; `migrate --apply` removes the key and keeps that one |
| `cost.baseline_per_point` | Nothing to set: no code read it. The close compares the run's dollars per point with the median of earlier signed runs' pages and reads UNMEASURED under three; `migrate --apply` removes the key |
| `sprint.py preflight` | `sprint.py close --dry-run`; the close runs the same pre-flight first |
| `sprint.py plan --goal-review-waived`, `sprint.py plan --override-goal-review` | Drop the flag: a seat's goal verdict is printed as advice and never refuses the plan |
| `gate.py --require-close` | `close_owed.py detect`; `status` still reports an owed close |
| `gate.py --test-relevant` | `gate.py --suite-decision --staged`, or `--changed PATH...` |
| `verify_ac.py lint --ratchet`, `verify_ac.py lint --stamp` | `verify_ac.py lint`, which reports a shared selector and exits 0; no baseline is kept |
| `validate.py warning-ratchet` | `validate.py check`, which prints footprint warnings on open work and exits 0 |
| `persona_resolve.py panel --dry-run` | Drop the flag; it served the sign-off ceremony only |

The full inventory, with what each name did before, is the Breaking section of the first v6
release in [CHANGELOG.md](../CHANGELOG.md).

## What v6 refuses on day one, and how to clear it

| Gate | What it does on an upgraded project | Remedy |
| --- | --- | --- |
| `sprint.breakdown` (default `enforce`) | `sprint plan` refuses any batch holding a unit with no `Affects` or `Points`. A backlog older than both fields fires this on the first plan. | Groom the units you are about to plan (`sprint breakdown --stories Ready --bugs Open` lists them), or record `sprint.breakdown: judgement` in `sdlc-studio/.config.yaml` as a deliberate decision. Omission is not an escape: an absent config blocks. |
| `conformance.adopt_after` (default unset) | Unset judges EVERY story you have ever written, so whenever `gate.py` judges the whole workspace (a clean tree, or `--release`) it fails on history written before the rule existed. | Add the line `migrate` names. Ids at or below it are reported `exempt (pre-adoption)` and the gate judges forward only. |

## A project last upgraded on v4 or earlier

The same two commands, `migrate` then `migrate --apply`, take a project last upgraded on v4.1 or
earlier across in one pass. The path was rehearsed on copies of two real projects, one last on v4.1
(687 stories) and one on v2.4 (593 stories). Every `migrate` run exited 0 in under ten seconds, the
dry run wrote nothing, a second run found nothing left to apply, and the upgrade added no
validation error. The [rehearsal record](upgrade-rehearsal-v6.md) has the figures and findings.

On a `schema_version: 2` project (sequential ids such as `US0001`) `migrate --apply`:

- keeps `schema_version: 2` and every id: it never switches the numbering scheme (see the
  numbering question below, which is your decision);
- stamps `sdlc-studio/.version` from the version it records to the one you run, writing the file
  if the project predates it;
- converts each container's legacy `Effort` or `Points` to a T-shirt `Size` (45 files on the v2.4
  project), leaving the old line in place;
- removes any retired key or tag, as above.

What it leaves to you, each with the command it prints:

- **the `conformance.adopt_after` cutoff.** Older Done stories carry no recorded evidence the
  lane reads, so it fails them until you grandfather them; `migrate` names the line and each unit
  with what it misses. Check the list before you accept it: on the v4.1 project the proposed
  cutoff also covered units reviewed under the old ledger shape (BG0845).
- **index drift**: review it with `/sdlc-studio reconcile`, and `reconcile apply` regenerates the
  indexes. The report counts only part of what the gate's reconcile lane reads (BG0842).
- **a request accepted but never decomposed**: `refine apply --request <id> ...`, printed per
  request.
- **persona layout**: uncovered seat roles (`persona generate --team` grows seats from your
  project, or `migrate --apply --with-default-amigos` installs the shipped defaults), an index
  naming the old persona categories, and nested persona folders.
- **`AGENTS.md` and `CLAUDE.md` hygiene**: each finding against `templates/agent-instructions.md`
  (refresh from it, keeping your project's own sections), and any line naming a retired key or
  verb.
- **validate errors** the project already carried (136 and 562 on the two projects); the upgrade
  adds none.
- **a delivery unit sized only in `Effort`**: set its `Points` by judgement; there is no honest
  map from one to the other.

Two things the report does not name: units below the engagement floor, which surface only at the
gate (BG0843), and the `sdlc-studio/.gitignore` that `init` writes, which an upgraded project
never gets, so a gate run leaves its runtime state in `git status` (BG0844). Commit the upgrade,
then run `gate.py` on the clean tree, where it judges the whole workspace. Then
`sprint.breakdown` (above) refuses a plan until the units in it carry `Affects` and `Points`.

## The numbering question - three answers, all supported

When you run `project upgrade` on a v3-or-earlier project, it asks you explicitly how
to handle identity. There is no default that rewrites anything:

1. **Migrate everything** (`migrate_v3 apply --confirm`) - every artifact gets a ULID;
   old sequential ids are kept as aliases, so links and tickets keep resolving.
2. **Adopt forward-only** (`migrate_v3 adopt --confirm`) - the recommended path for a
   living project. Existing ids stay exactly as they are (still valid in tickets, chat,
   and docs); only NEW artifacts mint ULIDs. The two eras coexist by design and nothing
   is renamed.
3. **Stay sequential** - decline, and the project keeps sequential numbering entirely.
   You can revisit at any later upgrade.

Both migration commands refuse to run without `--confirm`, and refuse to touch a
directory that is not an sdlc-studio workspace. If your clones disagree (one machine
upgraded, another not), `reconcile` raises an era-divergence advisory rather than
letting two writers mint in different modes silently.

`project upgrade` without `--apply` is a report: it lists what would change (including
a `team-offer` entry and any legacy amigo cards that would migrate to `seats/`) and
applies nothing. The installer also refuses to downgrade a newer installed copy unless
you pass `--allow-downgrade`.

## Meeting the generated team on an existing project

`persona generate --team` is offered, never run for you. On a brownfield project it
works from the repo map alone (no PRD needed), asks at most four multi-choice
questions, and **never overwrites a card you authored or edited** - authored and
generated cards are discriminated by a provenance stamp plus a content hash, so your
edit promotes a card to authored and re-runs propose diffs instead of clobbering.
Generated cards stay labelled provisional-unverified until you review and accept them
(`persona review`); `status` counts the unreviewed ones so the label cannot silently
linger.

## Developing or testing the skill itself

- **Try a local working tree** without touching your global install:
  `./install.sh --from <dir> --target claude` installs from a directory instead of the
  frozen release, under the same identity and downgrade guards.
- **Check what changed since your version:** `project upgrade` reports the capability
  delta; [CHANGELOG.md](../CHANGELOG.md) carries the full history.
- **Run the repo's own gate** before contributing: `npm run lint` and `npm test`, or
  the plain Python/bash equivalents listed in [AGENTS.md](../AGENTS.md) - the
  pre-commit hook (`bash tools/enable-hooks.sh`) runs all of it on every commit.

## If something refuses you

- `autosprint` is still an alias of `sprint`.
- Default amigo cards are not auto-installed at upgrade; the generated team is offered first,
  existing cards are never deleted, and legacy `personas/amigos/` cards move to
  `personas/seats/` without overwriting a seat that already exists.
- New projects default to `schema_version: 3` (ULIDs); an existing project is never switched
  for you.
- If v6 refuses you something this page does not prepare you for, that is a bug - please file
  it.
