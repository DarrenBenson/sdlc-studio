<!-- Load when: user runs /sdlc-studio reconcile --verify or asks about executable acceptance criteria -->
<!-- Dependencies: reference-verify.md, reference-reconcile.md, scripts/verify_ac.py -->

# /sdlc-studio reconcile --verify - Help

## You can just ask

SDLC Studio is model-invoked - say it in plain language:

| Just say... | Runs |
| --- | --- |
| "Check our acceptance criteria actually pass" | `/sdlc-studio reconcile --verify` |
| "Show me what to expect first, do not change anything" | `/sdlc-studio reconcile --verify --dry-run` |
| "Just verify the login story" | `/sdlc-studio reconcile --verify --story US0001` |
| "What is failing right now?" | `/sdlc-studio reconcile --verify report` |
| "Give me the verification results as JSON" | `/sdlc-studio reconcile --verify report --format json` |

> **Source of truth:** `reference-verify.md` - Full design, DSL, report format

Execute acceptance-criterion verifiers across story files and update
each AC's `Verified:` state in place. Replaces manual checkbox ticks
with mechanical, repeatable verification against the live codebase.

## Quick Reference

```bash
/sdlc-studio reconcile --verify                       # All stories, apply mode
/sdlc-studio reconcile --verify --dry-run             # Preview, no writes
/sdlc-studio reconcile --verify --story US0001        # Single story
/sdlc-studio reconcile --verify --ids US0001,US0003   # Just these stories, one process
/sdlc-studio reconcile --verify --worklist tranche.md # The ids a tranche file names
/sdlc-studio reconcile --verify --from-run            # The open run's approved batch
/sdlc-studio reconcile --verify --scope verify        # Reconcile scoped to verify
/sdlc-studio reconcile --verify --timeout 300         # Raise per-verifier timeout
/sdlc-studio reconcile --verify report                # Print the latest report
/sdlc-studio reconcile --verify report --format json  # JSON report
```

## Prerequisites

- Python 3.10 or later
- Stories with `- **Verify:** <expression>` lines on at least some ACs
- The tools referenced by the verifiers on PATH (`pytest`, `jest`,
  `rg`, `curl`, `jq`, etc.)
- A writable `sdlc-studio/.local/` directory for the report

## Actions

### run

Walks stories, runs verifiers, updates `Verified:` state in place,
writes the report.

**What happens:**

1. Resolves `--dir` (default `sdlc-studio/stories`) or `--story`
2. For each story file, parses AC blocks with their optional
   `Verify:` and `Verified:` lines
3. For each AC with a `Verify:` line, builds a subprocess command
   from the DSL prefix and runs it with `cwd=--repo-root`
4. Classifies the result: passed (verifier exit 0), failed (non-zero),
   manual (no `Verify:` line). A `pytest` verifier that skips any test it selects fails (not yet
   one whose Verify line adds `-q`), and its FAIL line names each skipped test and the reason
5. Updates story files in place unless `--dry-run`:
   - passing AC whose `Verified:` was missing gets a new line
   - passing AC whose `Verified:` was `no` or `stale` gets upgraded
   - failing AC whose `Verified:` was `yes` gets downgraded
6. Writes `sdlc-studio/.local/verify-report.json`
7. Exit code: 0 if all ACs pass or are manual, 1 if any failed

**Usage:**

```text
/sdlc-studio reconcile --verify
/sdlc-studio reconcile --verify --story US0001 --dry-run
/sdlc-studio reconcile --verify --timeout 300
```

**Output example:**

```text
[APL] US0001-login.md: ac=5 pass=4 fail=1 partly_skipped=0 manual=0 unspecified=0 changes=2
        FAIL AC4: pytest tests/test_auth.py::test_locked_account
          | AssertionError: expected 423, got 200
[APL] US0002-logout.md: ac=3 pass=3 fail=0 partly_skipped=0 manual=0 unspecified=0 changes=0
total: pass=7 fail=1 partly_skipped=0 manual=0 unspecified=0
wrote sdlc-studio/.local/verify-report.json
```

The `[APL]` prefix means apply mode; `[DRY]` means dry run.

**Scoping the run to a batch.** A whole-workspace run re-executes every acceptance
criterion in the project, which on a large workspace costs minutes the sprint did not
need to spend. The selectors are mutually exclusive - one of `--story`, `--id`, `--ids`,
`--worklist` or `--from-run`:

```text
--ids US0001,US0003     explicit list; repeatable (--ids US0001 --ids US0003)
--worklist tranche.md   one id per line; bullets and `#` comments tolerated
--from-run              the story units of the open run's approved batch
```

Every form runs in ONE process. An id that resolves to no story file is an error (exit 2)
naming the id, never a skip a completion gate would read as green; `--from-run` with no run
open refuses rather than falling back to the whole workspace. Non-story ids in a worklist or
a run batch are dropped and reported. Scoped runs MERGE into the report, so out-of-scope
verdicts (and their freshness fields) survive untouched, and a shared story gets the same
verdict it would have got from the whole-workspace run.

`--fresh` rebuilds the report from the run alone. Combined with a scope that would delete
every verdict outside it, so the combination is refused (exit 2, nothing written): drop the
scope to rebuild the whole report, or drop `--fresh` so the scoped run merges into it.

### run --coverage

Measure which of a unit's OWN added lines its OWN verifiers executed, after the run:

```bash
python3 <skill>/scripts/verify_ac.py run --id US0042 --coverage            # the unit's run supplies the base ref
python3 <skill>/scripts/verify_ac.py run --id US0042 --coverage --base abc1234   # no run names it
```

The base ref is the one recorded by the run whose approved batch names the unit, open or
closed; with none, `--base <ref>` is required and its absence refuses. A line is the unit's
when a commit between that ref and HEAD names the unit in its subject or on a `Refs:` line
(one per line as the commit-msg hook writes them, or the older comma form), or when it is
still uncommitted; a cluster-mate's commit in a shared file is not this unit's. Coverage is
collected from the unit's own `pytest` selectors alone, on `SDLC_COVERAGE_PYTHON` when set
(else the current interpreter), following the child interpreters they spawn. A `shell`,
`grep`, `eval` or `http` verifier is listed `not traced`; a Python file with no traced
verifier is `not measured`; a non-Python file is `not measurable`. Exit 1 on any uncovered
added line; exit 2 naming the dependency when the module is missing (`coverage: not measured -
the coverage module is absent`), when it is older than 7.10 (`... is below the floor 7.10 ...`),
or when a verifier outruns the timeout under coverage. The `--report` JSON gains a `coverage` key carrying the
per-file uncovered lines, the base ref and a hash over the unit's Affects, so a gate can tell
a stale report from a current one. Data files live under `sdlc-studio/.local/coverage/`.

### coverage rule

Rule one uncovered added line equivalent, inside the artefact:

```bash
python3 <skill>/scripts/verify_ac.py coverage rule --id US0042 --file src/thing.py --line 88 \
    --reason "a defensive arm no fixture can reach without faking the OS"
```

The ruling is a row in the unit's own `## Coverage Rulings` table - file, line, the file's
content hash, reason, author, date - tracked with the artefact, never in `.local/`. A reason
shorter than 20 characters is refused, for a ruling and for its withdrawal alike. The terminal
transition subtracts live rulings from the uncovered lines. A ruling made on bytes the file no longer has is STALE: it asserts
nothing about the tree in front of you, so it is reported in every mode and blocks nothing -
whatever it once excused is either executed now or still uncovered and counted as such.
`coverage withdraw --id <unit> --file <path> --line <n> --reason <why>` retracts one on the
record: the row stays in the table, carrying both reasons, and counts for nothing after.

### The test plan

A unit's criteria and their `Verify:` selectors are its whole test plan. The
`verify_ac.py testplan` verb (`derive`, `probe`, `rule`, `withdraw`) is retired and exits 2
naming it. A `## Test Plan` section left in an older artefact is plain text: `run` verifies the
criteria around it, and `revert-check` exempts a criterion only through a reasoned
`Revert-check-exempt` field, never through a plan row.

### revert-check

`verify_ac.py revert-check --unit <id>` reverts the unit's production files to the base ref
(the open run's, or `--base <ref>`), re-runs the unit's own verifiers, and restores the files. A
criterion that goes red proves its tests reach the change; one that stays green proves they do
not. A verifier that times out, runs no test or skips part of what it selects is `unmeasured`
and decides nothing; a shell that exits 126 or 127 as the revert removed its script is red.

| Verdict | Exit | When |
| --- | --- | --- |
| pass | 0 | at least one measured criterion goes red without the change |
| refused | 1 | every measured criterion stays green without the change |
| not judged | 3 | nothing to measure: `Affects` names no production file (a directory there is not one), the revert changes no byte, or no criterion was measured |
| error | 1 | no unit with that id, or no base ref that resolves |

```text
verify_ac.py revert-check --unit US0001 --base HEAD~1        # exit 0: its test goes red
verify_ac.py revert-check --unit US0002 --base HEAD~1        # exit 1: its test stays green
verify_ac.py revert-check --unit US0001 --base HEAD          # exit 3: the revert changes no byte
verify_ac.py revert-check --unit US0003 --base HEAD~1        # exit 3: Affects names a directory
verify_ac.py revert-check --unit US0001 --base no-such-ref   # exit 1: the base does not resolve
```

### report

Prints the latest verification report in text or JSON. Reads
`sdlc-studio/.local/verify-report.json`.

**Usage:**

```text
/sdlc-studio reconcile --verify report
/sdlc-studio reconcile --verify report --format json
```

**Output example:**

```text
generated_at: 2026-04-15T12:34:56Z
US0001-login: ac=5 pass=4 fail=1 partly_skipped=0 manual=0 unspecified=0
  FAIL AC4: pytest tests/test_auth.py::test_locked_account
US0002-logout: ac=3 pass=3 fail=0 partly_skipped=0 manual=0 unspecified=0
total: pass=7 fail=1 partly_skipped=0 manual=0 unspecified=0
```

## Arguments

### run

| Flag | Effect | Default |
| --- | --- | --- |
| `--dir <path>` | Stories directory | sdlc-studio/stories |
| `--story <path>` | Single story file (overrides `--dir`) | none |
| `--id <id>`, `--unit <id>` | Single story by id, resolved under `--dir`; `verify_ac.py run --unit US0042` is the same run, as `revert-check --unit` takes it | none |
| `--ids <a,b>` | Scope to these story ids (comma-separated, repeatable) | none |
| `--worklist <path>` | Scope to the ids a tranche file names | none |
| `--from-run` | Scope to the open run's approved batch | false |
| `--fresh` | Rebuild the report from this run only (refused with a scope) | false |
| `--dry-run` | Do not modify story files | false |
| `--timeout <n>` | Per-verifier timeout in seconds | `SDLC_VERIFY_TIMEOUT` when it holds a positive integer, else 120 |
| `--report <path>` | Report output path | sdlc-studio/.local/verify-report.json |
| `--repo-root <path>` | Cwd for verifier commands | `.` |

### report

| Flag | Effect | Default |
| --- | --- | --- |
| `--report <path>` | Report input path | sdlc-studio/.local/verify-report.json |
| `--format text\|json` | Output format | text |

## Writing a Verifier

Attach a `- **Verify:**` bullet to any AC in a story file. The first
token is a type prefix; the rest is interpreted in that type's
semantics. Examples:

```markdown
### AC1: Happy path email login
- **Given** a registered account
- **When** the user submits valid credentials
- **Then** they are redirected to /dashboard
- **Verify:** pytest tests/unit/auth/test_login.py::test_email_happy
```

Supported prefixes: `pytest`, `jest`, `vitest`, `go`, `file`, `grep`,
`http`, `shell`. Anything unrecognised falls back to `shell`. See
`reference-verify.md#verify-dsl` for the full table and examples.

`jest` and `vitest` take a test file and a test name:
`vitest src/cart.test.ts -t "adds (two) items"` runs `vitest run src/cart.test.ts -t <name>`,
the file kept as its own argument. The name after `-t` (or `--testNamePattern`) is matched
literally, so a `(` or `.` in a test title needs no escaping. A line with no `-t`, such as
`jest "login happy path"`, passes its whole tail as the name pattern, a regex, as before. When
the bare binary is not on PATH, the runner is launched from the project's `node_modules/.bin`,
or else through `npx --no-install`, which never downloads one.

## Examples

**Preview verification on one story without writing:**

```text
/sdlc-studio reconcile --verify --story US0017 --dry-run
```

**Verify every story after a big refactor:**

```text
/sdlc-studio reconcile --verify
```

**Scope a reconcile run to only verification (skip index/drift fixes):**

```text
/sdlc-studio reconcile --scope verify
```

**Check what's failing right now:**

```text
/sdlc-studio reconcile --verify report
```

## Related Commands

- `/sdlc-studio reconcile` - Full drift reconciliation across stories,
  epics, PRD, CRs, indexes, and checkboxes
- `/sdlc-studio story create` - Generates best-effort `Verify:` lines
  per AC based on story type

## Shared Verify selectors

Two criteria of one artefact sharing a Verify selector cannot both discriminate: a regression in
either fails both, and neither tells you which broke. `lint` names each such pair, and the review
brief carries one advisory line per pair, so the seat judges whether the two assert one
indivisible behaviour or need splitting. Neither refuses anything.

```bash
python3 "$CLAUDE_SKILL_DIR/scripts/verify_ac.py" lint --bugs
```

The pair is judged within one artefact only. A bug naming the selector of the story that fixed it
is correct sharing - the bug's fix is the story's criteria - and is never reported.

## Whole suites and live identifiers

For a story still being authored, `lint` also warns on:

- a `Verify:` line that runs a whole suite, naming the narrower form.
  `quality.refuse_whole_suite_verify: true` refuses it, unless a `- **Whole-suite:** <why>` line
  under it says why the suite is the subject.
- a test file that matches a pattern in `quality.live_identifier_patterns` (your live hostnames,
  device ids or account ids). `quality.refuse_live_identifiers: true` refuses it.

## See Also

- `reference-verify.md` - Full design, DSL table, gated completion
- `reference-reconcile.md#verify-scope` - How reconcile invokes verify_ac
- `reference-outputs.md#story-completion-cascade` - The `quality.done_requires_verified` Done gate
- `scripts/verify_ac.py` - The implementation
