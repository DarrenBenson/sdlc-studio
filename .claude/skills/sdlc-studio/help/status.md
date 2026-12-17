<!--
Load when: /sdlc-studio status or /sdlc-studio status help
Dependencies: SKILL.md (always loaded first)
Related: reference-tsd.md (status workflow details)
-->

# /sdlc-studio status

Shows a visual dashboard of project health across three pillars: Requirements, Code, and Tests.

## You can just ask

SDLC Studio is model-invoked - say it in plain language:

| Just say... | Runs |
| --- | --- |
| "How is the project doing?" | `/sdlc-studio status` |
| "Give me the one-line summary" | `python3 "$CLAUDE_SKILL_DIR/scripts/status.py" --brief` |
| "Refresh the numbers after that test run" | `/sdlc-studio status --full` |
| "How is test coverage looking?" | `/sdlc-studio status --testing` |
| "What's in flight right now?" | `/sdlc-studio status --workflows` |
| "What's left in the backlog?" | `python3 "$CLAUDE_SKILL_DIR/scripts/status.py" backlog` |
| "What should I do next?" | `/sdlc-studio hint` |
| "What is owed at session start?" | `/sdlc-studio start` |

> **Deterministic helper.** Run `python3 "$CLAUDE_SKILL_DIR/scripts/status.py" dashboard` and
> relay the printed text as it stands; do not lay the page out yourself. Run live lint /
> type-check / coverage yourself - the page says so. `pillars --format json` stays for tools;
> its last key, `rendered_by`, names this template and `status.py dashboard` as the form to relay,
> so never render the JSON yourself.
>
> If `sdlc-studio/rfcs/` exists, optionally surface a one-line **Design Exploration** count under Requirements (e.g. `🧭 RFCs: 1 Draft, 0 In Review` – open design questions awaiting a decision). RFCs are pre-CR exploration and do not gate pipeline health; the line is informational only.

`status.py start` records its last run in `sdlc-studio/.local/start-last-run.json` (session id and
UTC time), and until it has run this session the dashboard's NEXT STEPS names `/sdlc-studio start`
(script form `status.py start`) as not run. The session is `SDLC_STUDIO_SESSION_ID`, else
`CLAUDE_CODE_SESSION_ID`, else any record under 12 hours old. A record that cannot be read reads as
not run, and the line says so. `--brief` is unchanged. `status.py start`'s own digest never carries the line, whether or not its record could be written.

## Usage

```bash
/sdlc-studio status              # Quick status (uses cache if available)
/sdlc-studio status --full       # Full refresh, updates cache
/sdlc-studio status --testing    # Testing pillar only
/sdlc-studio status --workflows  # Workflow state only
/sdlc-studio status --brief      # One-line summary (status.py --brief)
```

## Pre-flight: Version Check

**First tool call:** `Glob: sdlc-studio/.version` (`init` writes it; the schema also lives in
`sdlc-studio/.config.yaml`, which is read when `.version` is missing)

| Result | Action |
| --- | --- |
| No sdlc-studio/ directory | Proceed (new project) |
| `schema_version` 2 or 3 (in .version or .config.yaml) | Proceed (current schemas) |
| Both absent, or `schema_version` < 2 | Check `sdlc-studio/.local/upgrade-dismissed.json` |
| └─ dismissed: true | Proceed |
| └─ not dismissed | Prompt user (see below) |

**Prompt if needed:**

```text
question: "Project uses a superseded artefact schema. Upgrade to the current one?"
header: "Upgrade"
options:
  - "Preview" → run upgrade --dry-run, then continue
  - "Not now" → continue
  - "Don't ask again" → write dismissal file, continue
```

**Output prefix:** Start response with `**Schema:** v2 ✓` / `**Schema:** v3 ✓` or
`**Schema:** superseded (reason)`

## Visual Dashboard

`status.py dashboard` prints the sections below, each from the `pillars` census. The example
shows the layout; the numbers are illustrative.

```text
Run:          no run open
==========================================================
                       SDLC STATUS
==========================================================

REQUIREMENTS
   PRD: yes
   Personas: yes
   Epics: 3 (67% ready+)
   Stories: 12 (100% done)

CODE
   TRD: yes
   Lint, type-check, coverage: run project lint/type-check/coverage live; not derivable from files

TESTS
   TSD: yes
   Test specs: 2
   Stories with unverified ACs: 0

REVIEWS
   Review files: 2
   Latest: yes

BUGS / BACKLOG
   Bugs: open=2 fixed=1 total=3
   Discovery backlog: 4
   Delivery backlog: 5

----------------------------------------------------------
NEXT STEPS
   story plan / story implement - pipeline seeded; pick the next Ready story (judgment)
   /sdlc-studio start (script form: status.py start) - not run this session

SUGGESTED: /sdlc-studio story plan / story implement
==========================================================
```

## Pillars

### 📋 Requirements (PRD Status)

Tracks specification completeness:

| Metric | Source | Calculation |
| --- | --- | --- |
| PRD | `sdlc-studio/prd.md` | Exists + feature count |
| Personas | `sdlc-studio/personas.md` | Count defined |
| Epics | `sdlc-studio/epics/EP*.md` | % in Ready/Done status |
| Stories | `sdlc-studio/stories/US*.md` | % in Done status |

`status.py pillars` prints these as counts and per-type percentages (`epics=N (P% ready+)`,
`stories=N (P% done)`); it computes no weighted score across them.

**Exemptions:** Project-level documents (PRD, TRD, TSD, Personas, Brand Guide) are exempt from lifecycle status checks. See `reference-outputs.md` → [Project-Level Document Exemptions](../reference-outputs.md#project-level-exemptions).

### 💻 Code (TRD Status)

Tracks the TRD only. Lint, type-check and coverage are not derivable from files, so the
dashboard prints one line saying to run them live and shows no verdict, TODO count or coverage figure:

| Metric | Source | Calculation |
| --- | --- | --- |
| TRD | `sdlc-studio/trd.md` | Exists |

### 🧪 Tests (TSD Status)

Tracks the test specification and verification census; no coverage percentage is printed:

| Metric | Source | Calculation |
| --- | --- | --- |
| TSD | `sdlc-studio/tsd.md` | Exists |
| Test specs | `sdlc-studio/test-specs/TS*.md` | Count |
| Unverified ACs | `.local/verify-report.json` | Stories with failed, stale or manual ACs |

### 🔍 Reviews

Tracks review currency and findings:

| Metric | Primary Source | Fallback Source |
| --- | --- | --- |
| PRD reviewed | `.local/review-state.json` | Scan `sdlc-studio/reviews/RV*.md` for PRD/unified reviews |
| TRD reviewed | `.local/review-state.json` | Scan `sdlc-studio/reviews/RV*.md` for TRD/unified reviews |
| TSD reviewed | `.local/review-state.json` | Scan `sdlc-studio/reviews/RV*.md` for TSD/unified reviews |
| Epics current | `.local/review-state.json` | Scan `sdlc-studio/reviews/RV*-ep*.md` for cascade reviews |
| Stories current | `.local/review-state.json` | Epic cascade reviews cover stories |
| Open findings | `sdlc-studio/reviews/` | Parse `> **Status:**` in review files |

**IMPORTANT - Fallback when review-state.json is missing:**

If `.local/review-state.json` does not exist, the status dashboard MUST NOT report 0% reviews. Instead:

1. Glob `sdlc-studio/reviews/RV*.md` to discover existing review files
2. Parse each file's `> **Date:**` header for the review timestamp
3. Match reviews to artifacts:
   - Files containing "unified" or "prd" or "trd" or "tsd" in title → document reviews
   - Files containing `ep{NNNN}` in filename → epic cascade reviews
4. Compare review dates against artifact modification dates (via git log)
5. Report findings based on discovered reviews
6. **Recommend creating review-state.json** by running `/sdlc-studio review` to establish proper tracking

Reported as which reviews exist and which are stale; no weighted score is computed.

**Stale detection:**

An artifact needs re-review when:

- Artifact file modified since last review
- Code files modified since last review (stories)
- No review exists

## Next Steps Prioritisation

Next steps are prioritised by impact:

1. **Missing foundations** - PRD, TRD, TSD not created
2. **Blocking items** - Epics blocking stories, failing tests
3. **Pipeline work** - the next Ready story
4. **Session start** - `/sdlc-studio start` not yet run

## Suggested Command

The dashboard includes a suggested `/sdlc-studio` command based on the highest-priority next step:

| Next Step Type | Suggested Command |
| --- | --- |
| Missing PRD | `/sdlc-studio prd create` or `prd generate` |
| Missing TRD | `/sdlc-studio trd create` or `trd generate` |
| Missing TSD | `/sdlc-studio tsd create` |
| Epic incomplete | `/sdlc-studio epic review --epic {id}` |
| Stories ready | `/sdlc-studio story implement --story {id}` |
| Lint failures | `/sdlc-studio code review` |
| Test failures | `/sdlc-studio test-spec review` |
| Coverage gaps | `/sdlc-studio test-automation generate` |

The command maps directly to the first item in NEXT STEPS. For detailed guidance, use `/sdlc-studio hint`.

## Workflow Status

With `--workflows` flag, shows active and paused workflows:

```text
Workflows:
  Active      1 story workflow (US0024 - phase 5/8)
  Paused      0
  Completed   7 story workflows, 1 epic workflow

Resume:
  /sdlc-studio story implement --story US0024 --from-phase 5
```

## Brief Mode

`/sdlc-studio status --brief` runs `python3 "$CLAUDE_SKILL_DIR/scripts/status.py" dashboard --brief`
(also `status.py --brief` and `pillars --brief`, byte-identical) and prints exactly one line from the
artefact census and the hint ladder, with no run line, advisories or update notice. The dashboard
renderer produces that line, so the three forms cannot differ:

```text
SDLC: epics 3 (67% ready+), stories 12 (100% done) | TRD yes | TSD no | reviews 2 | next /sdlc-studio tsd
```

## Data Sources

| Data | Primary Source | Fallback |
| --- | --- | --- |
| Feature count | Parse PRD headings | Count "##" sections |
| Census counts | `sdlc-studio/` artefact files | Show "unknown" |

## When to Use

- **Session start** - See what needs attention
- **After changes** - Verify progress
- **Before commit** - Check all pillars healthy
- **Onboarding** - Understand project state

## Caching

For large projects, status uses cached results by default:

| Mode | Behaviour |
| --- | --- |
| Default (quick) | Uses cached results if available, shows timestamp |
| `--full` | Runs fresh analysis, updates cache |

Cache location: `sdlc-studio/.local/status-cache.json`

**When to use `--full`:**

- After running tests
- After significant code changes
- When cache is stale (more than a few hours old)

**Quick mode still updates:**

- PRD/TRD/TSD existence checks (fast)
- Epic/Story status markers (fast file reads)

**Quick mode caches:**

- Artefact census counts

## Index Reconciliation

The `--full` status check includes index reconciliation to detect drift between files and indexes:

### What it checks

1. **Missing index entries:** Glob `sdlc-studio/plans/PL*.md` and `sdlc-studio/test-specs/TS*.md`, compare with entries in `_index.md`. Report files that exist but have no index entry.

2. **Status mismatches:** For each indexed artifact, compare the status in the index table with the `> **Status:**` header in the actual file. Flag any discrepancies.

3. **Stale statuses:** Cross-reference story status with linked plan/test-spec/workflow status. If a story is in any terminal status (Done, Won't Implement, Deferred, Superseded) but its plan, test spec, or workflow is still in a non-terminal status (Draft/In Progress/Ready/Created), flag it as stale. See `reference-outputs.md` → [Story Completion Cascade](../reference-outputs.md#story-completion-cascade) for the expected target statuses.

4. **ID collisions:** Detect multiple files sharing the same ID prefix (e.g., `PL0184-*.md` matching two files). Report these for resolution.

### Output format

If issues are found, add an INTEGRITY section to the dashboard:

```text
🔗 INTEGRITY                        ⚠️ Issues found
   ⚠️ 3 plans missing from index
   ⚠️ 2 test specs with stale status (story Done, spec Draft)
   ⚠️ 1 ID collision (PL0184)
```

### Why this matters

Without reconciliation, indexes drift over time as artifacts are created during workflows but index updates are skipped or fail. This produces misleading dashboard counts and phantom entries in status reports.

## Reconcile Recommendation Line {#reconcile-recommendation}

`/sdlc-studio status` reads `sdlc-studio/.local/reconcile-state.json` and emits a one-line recommendation when one or more reconcile-cadence triggers fired since the last reconcile. Triggers are defined in `reference-reconcile.md#cadence-triggers`:

- Epic close (`Status → Done`)
- Ship event (tagged release / merge to main)
- CR `action` (CR → Epic+Stories generation)
- More than 7 days since last reconcile

When any trigger is open, status appends:

```text
ℹ️  Reconcile recommended because: epic EP0042 closed, v3.55.3 shipped (2 triggers since last reconcile)
   Run: /sdlc-studio reconcile
```

The recommendation is advisory – it doesn't block any other workflow. Reconcile is cheap and idempotent; running it more often than strictly necessary is harmless. The cost of skipping a recommended reconcile is silent drift that surfaces later as a review finding or, worse, an inconsistent ship.

If `reconcile-state.json` does not exist (project hasn't yet adopted the cadence triggers), the recommendation line is suppressed and no error is emitted.

A persistent `count-mismatch` that `reconcile apply` does not clear is usually an
out-of-vocab status: the finding names the offending status, its artifacts, and the
`status_vocab.<type>` config remedy directly - see
`reference-reconcile.md#count-mismatch-diagnosis` and `scripts/validate.py check`.

## The open-run line {#open-run-line}

The dashboard's first line names the run you are standing in, because a reader arriving after a
context reset needs that before any census below it. It emits exactly these fields:

| Field | Meaning |
| --- | --- |
| `run_id` | the open run's id |
| `rung` | the goal LADDER rung the run was opened at (`triage`/`plan`/`design`/`done`), or `unset` |
| `sprint-goal` | the Sprint Goal sentence, quoted, or `sprint-goal=unset` |
| `batch` | how many units the batch holds |
| `remaining` | how many are not yet terminal |

`rung` and `sprint-goal` carry distinct labels on purpose: a bare `goal=` read as either, and a
reader who takes `rung=done` for their Sprint Goal re-plans against an already-open run.

`remaining` is not a second definition. It is `handoff build`'s own count - terminal by
`sdlc_md.terminal_statuses`, with terminal-but-not-delivered (Won't Implement, Rejected) counted
as dropped rather than remaining - so the dashboard and the handoff cannot answer the same
question differently.

Three states, not two:

```text
Run:          RUN-01KZ56M6 (rung=done, sprint-goal="...", batch=7, remaining=2)
Run:          no run open
Run:          UNREADABLE run state at sdlc-studio/.local/run-state.json - ...
```

An unreadable run state is never reported as "no run open". They are different facts, and
reporting the wrong one orphans the run it failed to read. In `--format json` the key is
`run`, present and explicitly `null` when none is open, so a consumer can tell an absent run
from an older schema.

**Re-anchor after a context reset** with this command - see
[templates/agent-instructions.md#operating-doctrine](../templates/agent-instructions.md#operating-doctrine),
which carries the session-start and post-compaction instruction.

## See Also

- `/sdlc-studio hint` - Single actionable next step
- `/sdlc-studio help` - Full command reference
- `reference-tsd.md` - Detailed status workflow
- `reference-outputs.md#status-vocabulary` - Valid status values and transitions
