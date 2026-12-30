# Help: gate

<!-- Load when: /sdlc-studio gate - running the ecosystem-neutral quality gate -->

## You can just ask

SDLC Studio is model-invoked - say it in plain language:

| Just say... | Runs |
| --- | --- |
| "Are we clear to commit this?" | `/sdlc-studio gate` |
| "Run the quality checks before I push" | `/sdlc-studio gate` |
| "Are we clear to tag?" | `/sdlc-studio gate --release --full` |
| "Can we close this sprint?" | `/sdlc-studio gate --require-retro RETRO0021` |
| "Is a sprint close still owed?" | `/sdlc-studio status` (the close-owed advisory) |
| "Just check the index and drift, nothing else" | `/sdlc-studio gate --only reconcile,duplicate-id` |
| "Skip the principles check this time" | `/sdlc-studio gate --skip constitution` |
| "Give me the gate result as JSON for the pipeline" | `/sdlc-studio gate --format json` |

A single, **ecosystem-neutral** quality gate over the deterministic checks. Run it in
any CI (or a pre-commit hook) to enforce the discipline on a consuming project's changes.

## Command

```bash
python3 "$CLAUDE_SKILL_DIR/scripts/gate.py" --root .          # run all checks, exit 1 on a blocking failure
python3 "$CLAUDE_SKILL_DIR/scripts/gate.py" --root . --release --full  # pre-tag: the same gate + an executing AC verify pass
python3 "$CLAUDE_SKILL_DIR/scripts/gate.py" --only conformance,reconcile
python3 "$CLAUDE_SKILL_DIR/scripts/gate.py" --skip constitution --format json
```

Prints a consolidated report and exits non-zero only when a **blocking** check fails; a non-blocking
failure is reported (`warn`) but does not fail the gate. No network, no CI/cloud assumption.

## The commit is judged on what it changed

The `conformance` and `validate` lanes run **diff-scoped** in the plain gate: they judge the
artefacts this working tree touched (staged, unstaged or untracked), so a commit that changes
nothing about a workspace's pre-existing backlog debt is not held hostage by it. A guard whose
cost is paid on every commit gets switched off, and `--no-verify` disarms every lane rather than
the noisy two.

Three rules keep the narrowing honest, and each is worth more than the time it saves:

- **It states its own scope.** Every scoped run prints the units it judged, the untouched ones
  it reported as advisory, by id, and the stages it therefore did not judge. A verdict is only
  readable next to what it did not examine.
- **Nothing is dropped from the report.** An untouched error is still printed, marked
  `ADVISORY`; only the count that decides the exit code narrows.
- **A repo-wide failure still blocks.** The census, the index, the doc-coverage stage, the
  DoR/DoD check tags and the id-named-file sweep all still run over everything. Narrowing the
  per-unit ledger is not a way to hide a repository-wide fault.

**A probe that cannot answer judges everything.** With no git, no commit to diff against, or a
`--root` that is not the repository top level, the lane falls back to the **whole workspace**,
says so in its detail, and takes the full cost. Unknown never means "nothing changed" - a scope
built on an unanswered probe would be an empty scope wearing a green tick, which is worse than
the slow check.

`--release` restores both lanes to the whole workspace (see below): a commit is judged on what it
changed, a tag on everything. The same function runs in both modes, so the two verdicts cannot
drift into disagreeing about what conformance or validity means.

The two scripts carry the same `--changed` flag for a run by hand:

```bash
python3 "$CLAUDE_SKILL_DIR/scripts/conformance.py" check --changed
python3 "$CLAUDE_SKILL_DIR/scripts/validate.py" check --changed
```

## When the whole suite runs, and when a selection does

The unit suites are the expensive half of the gate, and the price and the risk are not the
same at every moment. A wrong answer inside a working tree costs one more commit; a wrong
answer past a push or a tag is out of your hands and somebody else's to unwind. So the full
suite is confined to a **boundary**, and everywhere else the gate runs what the change can
reach.

| Moment | What runs | Why |
| --- | --- | --- |
| A commit | the tests the changed files reach | the answer is cheap to correct, and a five-minute wait per commit is what trains people to batch commits or reach for `--no-verify` |
| A **push** | the full suite, once, plus the standard lanes | the change is leaving your tree |
| A **release** | the full suite plus the two lanes below | a tag is a claim other people rely on |
| A sprint **close** | everything | the close is the moment the batch is declared done |

At a push and a tag, `full-suite` runs every test module of both suites once, as `--run-tests`
runs a selection: in parallel under pytest-xdist, the `serial_only` tests after, and the
`boundary_only` tests a commit leaves out included. It blocks, names each failing test, and keeps
the whole output in `sdlc-studio/.local/boundary-suite-last.log`.

Two lanes bind at the release boundary and nowhere else, because each costs minutes a push
should not pay: `release-rehearsal` drives a greenfield init and a v4 upgrade end to end;
`module-alone` runs every skill test module alone under `unittest` in a fresh interpreter from
the repository root, in parallel, with the `serial_only` partition after - the run that sees a
module passing only because a sibling imported a name first. A hung module is named after
`SDLC_MODULE_ALONE_TIMEOUT` seconds (1800 by default).

```bash
python3 "$CLAUDE_SKILL_DIR/scripts/gate.py" --suite-decision                  # what a commit owes
python3 "$CLAUDE_SKILL_DIR/scripts/gate.py" --suite-decision --staged         # staged paths only
python3 "$CLAUDE_SKILL_DIR/scripts/gate.py" --suite-decision --changed a.py   # what named paths select
python3 "$CLAUDE_SKILL_DIR/scripts/gate.py" --suite-decision --boundary push  # what a push owes
python3 "$CLAUDE_SKILL_DIR/scripts/gate.py" --run-tests tests/test_a.py       # run a selection
```

`--suite-decision` prints a `suite-decision: run|skip` sentinel, the `suite-mode:` it chose
(`none`, `reuse`, `selected` or `full`), and one `suite-selector:` line per test module a
selective run needs. It exits 0 when a run is owed. Set the boundary with `--boundary` or with
the `SDLC_GATE_BOUNDARY` environment variable, for a push step that runs the gate through a
wrapper. An unrecognised boundary is **refused**, never downgraded to the cheap path: a caller
who asked for everything and silently got a selection would be wrong about their coverage.

`--run-tests` runs the named modules under pytest, across every core when pytest-xdist is
installed, with the tests marked `serial_only` after on their own. It leaves out the tests
marked `boundary_only` - those that run the real gate, or a boundary lane, for 17-36s each - and the push's full suite runs them. The commit hook runs its selection through it and
reports the commit's elapsed time against a 90-second budget - a
report, never a refusal. Given a boundary (`--boundary push`), it runs the `boundary_only` tests
too, as the push's `full-suite` lane does, so a CI step can run the push's own plan and the two
give one verdict.

How a commit's selection is made, and why it is safe to keep it narrow:

- **Routes, read from the test sources.** A changed test module selects itself; `x.py` (or
  `x.sh`) selects `test_x.py`; a module that imports `x` or loads it by name (`load_script("x")`
  included) is selected for it, and so is a module that imports a fixture test module which does
  (one level, no further; the fixture's imports and loads are inherited, not its name or census
  subject); a module whose `test-census-subject` header names a changed path is selected for
  it; and so is a module whose `test-selection: reaches <path> ...` header, in its first 40
  lines, names one, every such marker counted, for a module that drives a script only through
  another script or a helper of its own (a `_run("x.py", ...)`) that is not a loader pattern the
  selector reads. A change to a widely imported helper selects its importers, not the whole
  suite. A change
  none of these reach runs **no** unit suite per commit, and says so: a library no test module
  imports, loads, is named for or declares, which tests drive only through another script, and a
  file that is not `.py` or `.sh` (a doc, template, artefact, hook or `pytest.ini`) that no
  module declares as its census subject or names in a `reaches` header.
- **The push is the backstop.** Whatever the selection misses, the full suite at the push
  boundary catches. A boundary never selects and never reuses a verdict.
- **An unchanged tree reuses the last green verdict.** Every tracked file is hashed by content,
  so a retry over the same tree costs nothing. Record a verdict with `--record-suite-verdict
  RUN-xxxx` (`--status red` for a failure, which is never reused). Every unknown - an absent,
  unreadable or malformed record, a red one, a tree that cannot be hashed - runs the suites.

## Your own security scanners

Name the scanners your project already uses under `gate.scanners` in `sdlc-studio/.config.yaml`
(each run of one bounded by `gate.scanner_timeout_seconds`), and the gate runs them
in a blocking `security-scan` lane. With none named the lane is not listed, and
`--only security-scan` says that none is configured.

```yaml
gate:
  scanners:
    lint: npx eslint --max-warnings 0 --no-warn-ignored {files}
    secrets: gitleaks detect --no-git --source .
  scanner_timeout_seconds: 300   # the default, for each run of a command
```

**The gate reads only a scanner's exit status**, so set each to exit non-zero on what should block:
`semgrep --error`, `eslint --max-warnings 0`. A command without `{files}`, such as the `gitleaks`
one, also reads files git ignores (a local `.env`).

**This runs your project's own commands**, as its git hooks do. Each is split as a shell would
split it and run from the root with no shell, so pipes, redirections and variables do not work;
put those in a script and name the script. A `{files}` word of its own stands for the files in
scope, one argument each (a name starting with `-` is passed as `./-name`). A command without it
runs once as written.

| Run | `{files}` holds |
| --- | --- |
| Plain, with anything staged | the staged files |
| Plain, with nothing staged | the working tree's changes and untracked files; with none, as in CI, every tracked file |
| `--boundary push` | the files the unpushed commits change, with the tree's own changes; with none, every tracked file |
| `--release` or `--boundary release` | every tracked file |

A push is judged on the commits of the checked-out branch.

Where git cannot say what changed, every tracked file is read, and where it cannot list those
the lane fails. Folders, submodules and symbolic links are left out. Staged files are read from
disk: one that differs from its staged copy is named, and one missing or no longer a file there
fails the lane, as does a tracked one at a push or release whose deletion is not staged. At a
push or release, a file a sparse checkout leaves out is counted as not read and does not fail it; a
staged one fails it. A list too long for one command line is split over several runs.

Files are read as they stand now. A secret added and removed again within the commits being pushed
is still in their history: find it with a scanner that reads history, named without `{files}`.

A settings file that cannot be read or parsed, and may name scanners, fails the lane as not run.

A scanner passes only when it exits 0. Any other exit fails the lane, and so does a scanner that
is not installed, cannot be started, ends on a signal or passes the timeout; the others still
run. A timeout ends the scanner and what it started (on Windows, the scanner alone).

What a scanner prints may hold the secret it found, so the gate never prints it. It is kept in
`sdlc-studio/.local/scanners/<name>.log`, readable by you alone, in a folder whose own
`.gitignore` keeps it out of commits. Each run removes the last run's logs, and a scanner that
exits 0 leaves none.

## The gate host's busy marker

A push gate that runs on a gate host (`sdlc.gateHost`) holds a busy marker while it runs: it
writes `sdlc-gate-busy`, JSON holding its `pid` and `since`, in the clone's
git common directory before the remote run starts and removes it on every exit. `sprint lane land` reads it
before its commit hooks start and waits for it to clear (see `help/sprint.md`). A project's own push gate script may write
the same file; a commit's selection through the host does not.

## `--release --full`: the one command before a tag

The pre-tag ritual is otherwise two commands - the gate, plus a separate verify run whose exit
code you have to remember not to discard. `--release --full` makes it one:

```bash
python3 "$CLAUDE_SKILL_DIR/scripts/gate.py" --root . --release --full || exit 1   # do not tag on a red exit
```

Without `--full` the lane is **changed-only**: once this checkout holds a green full verify, it
runs only the stories the files changed since then reach or may reach, and the rest are left out: counted as
not in scope, not run and never as green. That is a quick check between releases, not a green to tag on, and
`release_cut.py tag-check` refuses a changed-only green. With no full verify recorded every story
runs, and `gate.full_verify_every` (weekly by default) makes a due run full. The verdict's
`VERIFY MODE` names the mode, the base commit and the count not run. It says how many stories ran
because their reach is not known, and how many because a change reaches them by more than an import,
each with the commonest reason.

**What a changed-only run leaves out.** A story is left out only when its reach is known and no changed file is in it. A changed file is one of three kinds. *Source* (`.py`, `.pyi`, and the `.ts`, `.tsx`, `.js`, `.jsx`, `.mts`, `.cts`, `.mjs` and `.cjs` forms) runs the stories whose tests load it or name it. *Documentation* (`.md`, `.rst` or `.adoc` in the repository root or under `docs/` or `doc/`, and what is under `sdlc-studio/` except its `.config.yaml`) runs its own story, and the stories whose tests, or the code they load, name a document or a documentation folder. *Anything else* (data, templates, snapshots, styles, configuration, manifests, lock files) runs every story, and so does source that sets up a tool or runner, that nothing in the project imports or names, or that takes a library's name. Reach is known for `pytest` lines naming test files, with no option beyond `-q -v -x -s -k -m -r --tb --maxfail --no-header`, and for `vitest` or `jest` lines naming files beside `-t` (also `shell npx vitest run <file> -t`, with `--run` or `--reporter` allowed), in any folder. A `vitest "<name>"` line runs over the whole suite, so its story always runs. Reach is also known for `shell npx vitest run <file>` with no `-t` (or `node_modules/.bin/vitest run`, or `npx --no-install`), and for a `shell` line that joins such runs with `&&` to `grep`, `! grep` or `test` and `[ ]` with `-f`, `-s`, `-e` or `-r` over files it names in full; a change to a file such a check reads runs the story. `>/dev/null` and `2>&1` are allowed; a variable, a substitution, a pipe, a double pipe, `;`, `cd`, an environment prefix, a glob or a recursive `grep` is not. It is followed through Python and TypeScript or JavaScript imports, `tsconfig` paths and literal runner aliases included, and to every project file, module or folder a string names. Always run: a changed story; a criterion with no `Verify:` line; any other line (another shell command, go, the `grep`, `file` and `http` verbs, a `vitest` or `jest` line without both a file and `-t`); and a test whose code can reach a subprocess, a computed import, a path built from a file's own location or the folder it runs in, a folder listing, a framework or tool that loads a project by its own rules (Django, Streamlit, Next and the like), an import that is neither a file here, the standard library nor a declared dependency, a pytest fixture that comes from a plugin, a file git ignores, or a runner setting that remaps imports (`moduleNameMapper`). So a project that declares no dependencies runs the stories whose tests import one. A criterion with no `Verify:` line keeps the full verify red, so no green base is recorded until it has one or is marked `manual`. In a project whose tests start programs, list folders or share a set-up file that does, few or no stories are left out, whatever form its lines take. What it cannot see: a library outside its list that loads project files by a rule of its own, and a program a test talks to over the network. A run that leaves nothing out is recorded as full, unless a CI reference replaced a run.

`--release` restores the `conformance` and `validate` lanes to the **whole workspace** - the debt a
pre-commit run reported as advisory is judged here - and adds a blocking `verify` lane:

- **It executes.** Each story in scope has its `Verify:` expressions run *now*. It does not read the stored
  `verify-report.json`, because a merged report carries a story's last green forward until
  something re-runs it - and a stale green is exactly how a rotted verify layer reaches a tag.
- **It writes no tracked file.** No `- **Verified:**` back-annotation, no report rewrite, so it is
  safe to run twice. Its own records go under `sdlc-studio/.local/`: `last-release-verify.json`
  (this run's commit, mode and counts, which `release_cut.py record-green` copies onto the green
  stamp), `last-green-verify.json` (the base a changed-only run starts from, moved only by a green
  full run on a clean tree that executed every story) and `verify-flakes.json` (the criteria that
  keep flaking).
- **It retries a red alone.** An executable criterion that is red on a story claiming completion runs again alone, with nothing else verifying beside it and a longer timeout, whichever run gave the red (`gate.solo_retry_timeout_factor`). Green alone, it is reported as `FLAKY UNDER LOAD` and not counted red; red alone, it stays red, and so does a line whose test was skipped. A line refused as unsafe is never run by the retry. A criterion that hangs takes the longer timeout as well: by default 900 s, then up to 2,700 s more.
- **It can take a green CI run's word between tags, when told to.** With `gate.ci_reuse` on (off by
  default) `--release` verifies a story by reference, not by running it, when a CI job green on
  exactly this tree ran the test files its `pytest`, `vitest` or `jest` lines name. A job's entry in
  `gate.ci_reuse.jobs` says which runner it is: a plain list means pytest, and `{paths: [...],
  runner: vitest}` (or `jest`) names another. A story is executed when a criterion has no `Verify:` line or a `-m`
  option, names a test that is gone or not written plainly, or whose file or `conftest.py` shows a skip;
  when its lines need two runners; or when the runner's own configuration chooses which tests run. A job can pass
  with a test skipped in ways the files do not show, so `--full` takes nothing by reference and
  `tag-check` refuses a green that did. A run that took a reference is never recorded as full. The verdict counts the references apart, and the green stamp
  carries their count and CI run.
- **It batches vitest.** In a vitest project the file-scoped criteria, written
  `vitest <file> -t "<name>"`, and whole-file `shell npx vitest run <file>` lines are resolved from
  one batched vitest run (JSON reporter) over the named files, beside the jest and pytest batches.
  `vitest "<name>"` lines, where there are two or more, are answered from one run over the whole
  suite, selected by all their names; names too long for one command line are split into several
  such runs. A criterion the batch cannot answer (no test of that name, only skipped ones, a file
  that did not load, a run that met an error no test owns, or one that collected coverage) falls back to its own subprocess, and
  so does every criterion a failed batch run held; a red one is retried alone, as above. The cost
  line says how many the batch answered. A green comes only from a run that exited 0 and collected no coverage, and a test that depends on the order tests run in can differ between a shared run and its own, either way round (`reference-verify.md#shared-runs`).
- **It names the failures.** `2 red AC(s): US0001::AC3 (pytest tests/test_x.py::test_y), ...` -
  and the whole thing is one exit code, so tagging over a red AC layer means *ignoring a failing
  command* rather than misreading a passing-looking one.
- **A red AC fails the lane when its story CLAIMS to be finished.** A failing criterion on a
  story at `Ready`, `Superseded` or `Won't Implement` is unbuilt or abandoned work, not a
  regression - a `design` rung authors such criteria deliberately, and they are its product. Those
  are still executed and are reported on their own line with each story's status; what they do not
  do is block. Anything the status vocabulary cannot resolve - absent, misspelled, off-vocabulary -
  counts as claiming completion, so the exclusion cannot be reached by editing a status line.
- **You cannot deselect the lane and keep the verdict.** `--release --skip verify` (or an
  `--only` that leaves it out) is **refused**, not honoured: a release PASS printed over an
  unexamined AC layer is the passing-looking command this mode exists to abolish. Want the AC
  layer left alone? That is the standard gate - drop `--release`.

`--release` also binds a `review-legs` lane: every required **document leg** (PRD / TRD / TSD /
Persona) must be **present** or **explicitly waived**, or the release fails. A prose review can
call a missing leg "optional polish"; this lane cannot be talked around. Resolve an absent leg one
of two ways - add the artefact, or record a waiver:

```bash
python3 "$CLAUDE_SKILL_DIR/scripts/decisions.py" waive --leg tsd \
  --rationale "single-repo project; per-story Verify: discipline stands in for a TSD"
```

The lane then reports the leg as `waived (D00xx)`, never `optional`. The **CODE leg is out of
scope** (it has no single artefact whose presence can be tested); every verdict states that
exclusion, so a green lane is not misread as certifying the code. It is release-only for the same
reason as `verify`: a leg legitimately absent mid-build is not a standard-gate failure. Deselecting
it under `--release` is refused.

The cut before the tag, `release_cut.py changelog-cut --version X.Y.Z`, writes one committed
release record per version to `sdlc-studio/reports/releases.jsonl`: the version, the date of the
cut, the release before it, and the signed reports since the previous release, those no earlier
record names. A second cut of the same version leaves the record unchanged: one refused because
`CHANGELOG.md` already holds the version writes nothing, and a re-run after an interrupted cut
keeps the first record byte for byte. `escape.py failure-rate` reads these records
([help/deploy.md](deploy.md#commands)).

### Nothing to prove is not proof

The lane fails, rather than passing quietly, when it has examined nothing:

| Situation | Lane says |
| --- | --- |
| No stories under `sdlc-studio/stories` | FAIL - wrong `--root`, or a moved directory |
| A story with an **unspecified** AC (no `Verify:` line at all) | FAIL, and the story is named - so *deleting* a rotted `Verify:` line can never be the way to a green gate |
| A story whose ACs are all declared `Verify: manual` | PASS - a declared human-checked judgement is honest, and is not over-fired on |
| A verifier the trust boundary refused to run | FAIL, reported **BLOCKED**, never red (see below) |

The unspecified check is **per-story**, not repo-wide: an omitted `Verify:` line (nothing was
asserted about the AC) is distinct from a declared `Verify: manual` one (a judgement call). One
green executable AC elsewhere does not let a verifier-less story ride along - each story is judged on
its own ACs.

### The trust boundary (`--allow-external`)

A story stamped `Provenance: external`, or delivering a request so stamped or one that no file carries, does not get to reach a
shell: its `shell` / `http` / `eval` verifiers are **not executed** (`reference-verify.md`). The lane reports those ACs as
**unproven - BLOCKED**, never as red, because an unrun verifier is not evidence about the code - calling it a
failing AC sends you to debug a verifier that works. Unproven still fails the gate. Pass
`--allow-external` to run them once you trust the content; the AC then goes green or red on its
own merits.

A green `--release --full` is the *mechanical* half of the pre-tag checklist. The judgement items still
belong to the operator - see `templates/workflows/release-gate.md`.

## `--require-retro`: the one command that closes a sprint

```bash
python3 "$CLAUDE_SKILL_DIR/scripts/gate.py" --root . --require-retro RETRO0021 || exit 1
```

The close's learning loop is one obligation, so one flag carries all of it. Three blocking lanes:

- `retro` - the named batch retro exists in `sdlc-studio/retros/`.
- `lessons-summary` - the committed `retros/LESSONS-SUMMARY.md` is the digest of the **current**
  lessons log. The lane recomputes that digest and compares, so a lesson **closed** since the last
  regeneration fails it just as an added one does; there is no freshness stamp to forge, and
  reformatting the file cannot false-fire it. Fix: `lessons summary`.
- `lessons-validity` - no open lesson is past its `Review-by` horizon, and none lacks one
  (unprovable is not proven). Fix: `lessons revalidate --close` / `--extend` / `--stamp`.

Summarising the sprint's lessons and reading them at the next sprint's start used to be prose,
and prose gets skipped under effort pressure. Now the close **fails loud** without it, and
`sprint plan` prints the lessons into the plan the next sprint reads. `--require-lessons` runs the
two lessons lanes alone (a close with no retro due). Deselecting a bound lane
(`--skip lessons-summary`) is refused, not honoured.

## Owed closes: an advisory, not a gate

A delivery unit (epic / story / bug) that reached a terminal state since the close-owed baseline
with no retro's `Batch` naming it is an **owed close**. It is reported, never refused: `status`
and `hint` print an `advisory:` line naming the owed units, so a skipped close is seen where
operators look rather than discovered sprints later.

`--require-close` is retired. `sprint sign` seals each run, and the release tag
(`release_cut.py tag-check`) asks three things of the tagged commit, never whether a close is
owed: that the gate was recorded green on it, that the generated evidence page and the evidence
pack for the version CHANGELOG.md last cut are current with the signed reports it holds, and that
CI passed on it on the forge. The forge is skipped only for a clone with no remote, or one whose
remotes a signed-in `gh` reports are on no GitHub host; a `gh` that is missing or not signed in
refuses the tag. The detector could not read a unit delivered through a carry bug or closed by a
ruling, so as a gate it refused work that had been closed. Passing the flag exits 2 and names
its retirement.

`release_cut.py evidence-pack --version X.Y.Z --reports RPTxxxx,RPTyyyy` writes the release's
evidence pack under `sdlc-studio/reports/` from the named signed reports as committed. An unsigned
or unknown report refuses it, and nothing is written. The changes sit under one heading per
risk class, high first, by the class each unit's committed file records (none reads standard); a
high-risk change states its second seat's verdict on its own line, or that none is recorded.

**The baseline (run once, at adoption).** A project that adopts this after many sprints carries a
tail of historically-closed units that predate story-level retro batches. Stamp a one-time baseline -
the exact set of ids terminal at adoption - so only *later* closes can owe a retro:

```bash
python3 "$CLAUDE_SKILL_DIR/scripts/close_owed.py" baseline    # grandfathers the existing tail
python3 "$CLAUDE_SKILL_DIR/scripts/close_owed.py" detect      # what owes a close right now?
```

The pre-adoption tail is recorded and forgiven in `.close-owed-baseline.json`, never enforced
retroactively. Until a baseline is stamped the detector reports every uncovered unit and asks you to
baseline first, rather than inventing a cutoff.

**The Stop hook (optional).** `scripts/hooks/close_guard.py` wires the same detector into a project's
`.claude/settings.json` under `hooks.Stop`, so the agent is reminded of an owed close at the moment a
turn would end - the harness enforcing the Definition of Done's close clause rather than the agent's
recall. It is default-allow on any doubt and never hard-locks; a project that finds a per-turn
reminder too eager simply does not wire it and reads the `status` advisory instead.
A sprint is complete only when the close gate is green and shown, **never at "deployed"**.

### The checks

| Group | Checks | Blocks? |
| --- | --- | --- |
| **Artifact quality** | `conformance` (lifecycle stages), `validate` (structure/vocab), `integrity` (required links/refs) | yes |
| **Engagement floor** | `engagement-floor` (a shipped multi-file unit with no AC / Verify / linked plan) | yes (advisory under `engagement_floor: judgement`) |
| **Index consistency** | `reconcile` (file-census drift), `duplicate-id` | yes |
| **Skill docs (skill repo only)** | `doc-coverage` (every command/script documented) | yes |
| **Enforced by the project** | `constitution` (project principles), `provenance` (tool-created stamps) | yes, and in the plain gate, when `constitution.enforce` / `provenance.enforce` is set; otherwise on demand and advisory |
| **On demand (`--only <lane>`)** | `doc-surface`, `disclosure` (progressive-disclosure hygiene), `doc-freshness` (LATEST.md vs reality), `hook-enabled`, `batch-size` | never |
| **Executable ACs (`--release` only)** | `verify` (executes every story's `Verify:` expression with `--release --full`; without `--full`, only the stories the changed files reach) | yes |
| **Required legs (`--release` only)** | `review-legs` (every required document leg present or waived; CODE out of scope) | yes |
| **Sprint close (`--require-retro` / `--require-lessons` only)** | `retro` (the batch retro exists), `lessons-summary` (LESSONS-SUMMARY.md is current), `lessons-validity` (no expired or horizon-less open lesson) | yes |

The **artifact-quality** checks are the ones that police every artifact; the rest guard the
index and the skill's own docs. `--only` / `--skip` select a subset. A lane that can only advise
never refuses a commit, so a plain run leaves it out and pays nothing for it: each runs when named
with `--only`, and `doc-freshness` also runs at the sprint close (`--require-retro`), where it
reports and never blocks. A lane the project set to block stays in the plain gate: with
`constitution.enforce` or `provenance.enforce` set, that lane runs on every plain run and its
finding fails the gate. The `verify`
lane only joins the registry under `--release` (it runs test suites; the standard gate stays fast
and read-only for a pre-commit hook).

Mutation testing is not a gate lane, on demand or otherwise: run `mutation.py run` when you want to
probe a suite (see [mutation](mutation.md)). `--only mutation` is refused as an unknown lane.

## `--red-run`: a red CI run on main

When the one blocking wait on a push's CI run ends red, put the run through the gate before
anything is pushed again:

```bash
python3 "$CLAUDE_SKILL_DIR/scripts/gate.py" --red-run <run> --failed <test> [<test> ...] --token can-rerun
```

It gives one of three answers, and exits 0 only on the first:

- `rerun`: every failing test is named by an open bug filed as flaky (its title says "flaky" and
  its text names the test id). The red is recorded on that bug, under `## CI Red Runs`, and the
  answer is to rerun the failed jobs once, with `gh run rerun <run> --failed`.
- `stop`: stop and ask the operator. Either the run's earlier reds reach `ci.rerun_limit`
  (default one), or `--token cannot-rerun` says the agent's token may not rerun jobs. The reds
  are counted across every open bug's `## CI Red Runs` record, so a run whose reds land on two
  flakes has one limit. The red is still recorded on the bug, and the answer names the run and
  the bug.
- `regression`: a failing test no open flaky bug names, even beside known flakes, or an id that
  is only a file's path (what pytest prints for a module that will not collect). When a failing
  id names a file in the tree, a bug is filed through `file_finding.py` naming the run and the
  test, and a second red of the same run reuses it; an id that names no file is refused (exit 2)
  with nothing filed, for the operator to file. No rerun is offered, and nothing is pushed until
  main is green.

No answer skips or deselects a test. The policy is in `reference-test-validation.md#red-ci-run`.

## CI wiring (the gate is the mechanism; these are just examples)

Each example names its script through `$CLAUDE_SKILL_DIR`, the skill's install directory, so it
runs wherever your tool installed the skill (`install.sh --list-targets` names them). Set it
in the job or the hook, for example `CLAUDE_SKILL_DIR=.claude/skills/sdlc-studio`.

### GitHub Actions

```yaml
- name: SDLC gate
  env:
    CLAUDE_SKILL_DIR: .claude/skills/sdlc-studio
  run: python3 "$CLAUDE_SKILL_DIR/scripts/gate.py" --root .
```

### GitLab CI

```yaml
sdlc-gate:
  variables:
    CLAUDE_SKILL_DIR: .claude/skills/sdlc-studio
  script:
    - python3 "$CLAUDE_SKILL_DIR/scripts/gate.py" --root .
```

### Generic shell / pre-commit hook

```bash
# .git/hooks/pre-commit  (or any Jenkins/Buildkite/CircleCI step)
CLAUDE_SKILL_DIR="${CLAUDE_SKILL_DIR:-.claude/skills/sdlc-studio}"
python3 "$CLAUDE_SKILL_DIR/scripts/gate.py" --root . || {
  echo "SDLC gate failed - fix drift/conformance before committing"; exit 1; }
```

Any runner that can execute a shell command can run the gate; nothing here is
GitHub-specific.

### Opt-in commit-msg gate (engagement floor)

A separate, opt-in `commit-msg` hook checks that a commit subject naming more than
one work-item id (US/BG/CR) accounts for each one with a trailer. `Refs: <id>` says
the id owns the commit's files and lets the engagement floor attribute them per id
(otherwise such a commit is skipped and an understated `Affects` goes uncaught).
`Mentions: <id>` says the subject only mentions the id: the floor never reads it, so
in such a commit that id is attributed none of the files. Add `--strict` and it refuses the commit, printing the trailer lines to paste -
which is how this repo's own `.githooks/commit-msg` runs it, so the warning cannot
be read as enforcement while the commit lands anyway. Without `--strict` it warns
and exits 0. A single-id subject passes untouched either way. Wire it into any
project's own commit-msg hook:

```bash
# .git/hooks/commit-msg  ($1 is the message file git passes in)
floor="${CLAUDE_SKILL_DIR:-.claude/skills/sdlc-studio}/scripts/engagement_floor.py"
[ -f "$floor" ] || { echo "commit-msg: $floor not found - the check did not run" >&2; exit 0; }
CLAUDE_SKILL_DIR="${CLAUDE_SKILL_DIR:-.claude/skills/sdlc-studio}"
python3 "$CLAUDE_SKILL_DIR/scripts/engagement_floor.py" check-commit-msg --strict "$1"
```

It degrades honestly: with no git, no script, or an unparseable message it exits
without blocking, and a missing script is named in one line. See `reference-config.md` (Engagement Floor) for the trailer
grammar and the strict opt-in.

## See also

- `reference-scripts.md` - the script catalogue
- `reference-doctrine.md` - where the gate fits the operating discipline
