<!--
Load when: /sdlc-studio bug or /sdlc-studio bug help
Dependencies: SKILL.md (always loaded first)
Related: reference-bug.md (deep workflow), templates/core/bug.md
-->

# /sdlc-studio bug - Bug Tracking

> **Source of truth:** `reference-bug.md` - Detailed workflow steps

## You can just ask

SDLC Studio is model-invoked - say it in plain language:

| Just say... | Runs |
| --- | --- |
| "Log a bug - the player keeps falling through the floor" | `/sdlc-studio bug` |
| "Show me the open bugs" | `/sdlc-studio bug list --status open` |
| "What critical bugs are still open?" | `/sdlc-studio bug list --severity critical` |
| "Start fixing the floor bug" | `/sdlc-studio bug fix --bug BG0003` |
| "Check that fix worked and close it" | `/sdlc-studio bug verify --bug BG0003` |
| "That bug is back - reopen it" | `/sdlc-studio bug reopen --bug BG0003` |

## File a bug non-interactively (the canonical path)

```bash
python3 <skill>/scripts/artifact.py new --type bug --title "Player falls through floor" \
  --summary "..." --steps "1. ..." --fix "..." \
  --reach "src/physics/collide.py" --reach "src/world/floor.py" \
  --invariant "No moving body passes through solid geometry on any path" \
  --origin regression --origin-source "US0042" \
  --affects "src/physics/collide.py, src/world/floor.py" --points 3   # summary + steps + fix are required
python3 <skill>/scripts/file_finding.py file --type bug --title "..." --severity High --summary "..." \
  --steps "1. ..." --fix "..." --reach "src/physics/collide.py" --invariant "No body falls through the floor on any path" \
  --origin pre-existing --origin-source "2026-03" \
  --affects "src/physics/collide.py" --points 3   # repro + fix + grooming
```

Every bug names the files it will touch (`--affects`) and its job size (`--points`, on the
modified Fibonacci scale 1, 2, 3, 5, 8, 13, 20 - the size of the work, where Severity is its
urgency). Both creators **refuse** a bug
without them, because `sprint plan` refuses to plan one: a unit that names no files cannot
be sized, and the planner cannot see that two units touch the same file. You know which
files are involved when you file; nobody knows it better at plan time. A project that has
recorded `sprint.breakdown: judgement` gets a warning here instead of a refusal, exactly as
its plan reports instead of blocking.

Every bug also names its **reach** and its **invariant**. `--reach` (repeatable, or a `reach`
list in `--fields-file`) lists every code path and entry point the defect reaches, not only the
one you reproduced, and lands as a `## Reach` section. `--invariant` is the rule the bug's
Impact states, worded to hold over every path in the reach; it is written as the first
criterion, `AC1 (invariant)`, ahead of any `--ac`. Leave either out and both creators and
`artifact.py batch` derive it from the bug's Affects and summary and warn, naming the field:
confirm or replace it before the bug is built, since only you know every path. A writer with no filer to ask
(`triage`, the review carry, the red-run filer) derives both from its source, never a
placeholder. A value that is not real text (a `{{...}}` slot, a bare list marker, dots or
punctuation alone) is refused naming the field, as is a missing one with nothing real to derive.

Every bug also records its **origin**: where the defect came from. `--origin` is one of
`regression` (a delivered unit broke what worked), `gap` (a recent fix was drawn too narrowly
and missed part of its own defect) or `pre-existing` (already true of the tree before the work
that found it), and `--origin-source` names the unit it came from or, for pre-existing, a rough
date. The bug carries it as an `Origin` line. Any other origin, or one with no source, is
refused. Leave it out and the creators derive one (from a review tag in the finding, else
pre-existing dated with the filing date), mark it as derived and warn; the run report counts a
derived origin as unrecorded, so confirm or replace it.

`file_finding.py file` also refuses a finding that shares every declared `Affects` path with an
artefact of its type and scores at or above the duplicate bar: it exits 1 and writes nothing,
naming that artefact, its status, the shared paths, the score and the flag that answers it. If
you have ruled the two distinct, `--distinct-from <id>` files it anyway and is recorded as a
`Distinct-from` line in its header.

A defect found in production is filed with `--escaped --shipped-in <release>` and, when you
know it, `--escaped-via <unit>`, on either creator. The release must be a git tag, named with
or without its leading `v` and recorded as the tag is spelt, and the unit a story or bug on
disk, or the creator exits 2 and writes nothing; a `CHANGELOG.md` version with no tag behind it
is refused too, because `escape.py trace` reads a release from its tag. A unit no commit of the
release names still files, with a note that the trace's `--confirm` will refuse it. The bug
carries `Escaped: yes`, `Shipped-in` and `Escaped-via` in its header and a Root Cause section, and `transition.py` will not set it Fixed until that section says why the
defect got through. `escape.py trace --bug BGxxxx` proposes the units its release shipped that
share a file with the fix, each with its recorded verdict and seat, and writes nothing;
`--confirm <unit>` records one as `Escaped-via`, with its verdict as `Escaped-verdict`.

A bug that puts right a wrong sentence shipped to users, such as a release-notes claim, can
carry `> **Corrects-claim:** <the wrong sentence>` in its header, as can a story. Its
`lane brief` and `critic.py brief` then list each tracked `.md`, `.mdx`, `.rst` or `.txt` page
and line that states the sentence, `sdlc-studio/` left out, and mark a page the unit's Affects
does not cover. Words are matched in any case and across a wrapped line, not across a blank one.

A bug at Critical, High or Medium severity cannot use `known_issues.py bar` as its `Verify:`:
the bar fails while that bug is open. Filing warns and `sprint.py plan` refuses it. A search for
the words is not refused, nor is a line with `||`, a pipe, `!`, `--at` or `--root`, which the check
does not follow.

Ids and index rows are **tool-allocated** - hand-authoring either is an error
(collision safety under concurrency and rebase). The interactive `/sdlc-studio bug`
below is a wrapper that delegates to this same allocation.

## Quick Reference

```
/sdlc-studio bug                        # Create new bug (interactive)
/sdlc-studio bug list                   # List all bugs
/sdlc-studio bug list --status open     # List open bugs
/sdlc-studio bug list --severity critical  # List critical bugs
/sdlc-studio bug list --epic EP0001     # List bugs for epic
/sdlc-studio bug fix --bug BG0001       # Start fixing a bug
/sdlc-studio bug verify --bug BG0001    # Verify bug fix
/sdlc-studio bug close --bug BG0001     # Close a bug
/sdlc-studio bug reopen --bug BG0001    # Reopen a closed bug
```

## Prerequisites

- For linking: Stories should exist in `sdlc-studio/stories/`
- For test integration: Test specs should exist in `sdlc-studio/test-specs/`

## Actions

### (default)

Create a new bug report with full traceability.

**What happens:**

1. Prompts for bug details (title, description, steps)
2. Determines severity and priority
3. Auto-detects affected stories/epics from description
4. Creates bug file using `templates/core/bug.md`
5. Updates `sdlc-studio/bugs/_index.md`
6. Optionally adds "Known Issue" note to affected story

**Interactive prompts:**

- Title (short description)
- Summary (detailed description)
- Reproduction steps
- Expected vs actual behaviour
- Severity (Critical/High/Medium/Low)
- Priority (P1/P2/P3/P4)
- Affected area (component, story, epic)

### list

List bugs with optional filtering.

**Filters:**

| Filter | Description |
| -------- | ------------- |
| `--status open` | Open bugs only |
| `--status fixed` | Fixed, awaiting verification |
| `--severity critical` | Critical severity only |
| `--priority P1` | P1 priority only |
| `--epic EP0001` | Bugs linked to epic |
| `--story US0001` | Bugs linked to story |
| `--assignee name` | Assigned to person |

**Output:**

```
## Open Bugs (12)

| ID | Title | Severity | Priority | Age |
|----|-------|----------|----------|-----|
| BG0003 | Player falls through floor | Critical | P1 | 2d |
| BG0007 | Score not saved | High | P2 | 5d |
```

### fix

Start fixing a bug with proper documentation.

A bug that declares one production file can be fixed outside a run: `small_change.py check`
says whether it fits, and [the path](../reference-sprint.md#small-change) keeps an independent
review before `transition.py set` marks it Fixed.

**What happens:**

1. Reads bug details
2. Updates bug status: Open → In Progress
3. Identifies linked stories/epics
4. Explores codebase for relevant code
5. Creates fix plan (similar to code plan)
6. Prompts to add regression test
7. Updates story with fix reference

**Workflow:**

```
/sdlc-studio bug fix --bug BG0001
```

Outputs:

- Root cause analysis
- Suggested fix approach
- Files to modify
- Test cases to add

After implementing:

```
/sdlc-studio bug fix --bug BG0001 --complete
```

Updates:

- Bug status → Fixed
- Fills in "Fix Description" section
- Adds test case references
- Updates story revision history

The move to Fixed is the one-call close. Its reviewer is a separate context that did not write the fix (a fresh subagent or a person, never the author under another name), given the brief whole: `critic.py brief --unit BG0001 --seat qa > brief.txt` writes the brief to the file and its fingerprint footer to stderr, and the file's text, unedited and not summarised, is the reviewer's prompt; the close carries that reviewer's verdict and the fingerprint the brief printed. A `--verdict` without `--brief` is warned on stderr, not refused. Record the criteria first with `verify_ac.py run --id BG0001` (see `verify`): the close refuses a recorded red, not a missing run.

```bash
python3 <skill>/scripts/transition.py set --id BG0001 --status Fixed --verdict approve --reviewer <R> --author <A> --brief <fingerprint>
```

### verify

Verify and close a bug fix (quick happy path).

**What happens:**

1. Reads bug and fix details
2. Runs the bug's criteria with `verify_ac.py run --id BG0001`, which stamps each green one `Verified` and records the result `transition.py` reads; a test run by hand records nothing
3. Checks fix addresses root cause
4. Updates status: Fixed → Closed (verified)
5. Updates verification section
6. Removes from "Open Bugs" in story (if linked)

**Requirements:**

- Bug must be in "Fixed" status
- Tests must pass

### close

Close a bug with reason selection.

**What happens:**

1. Prompts for close reason:
   - **Verified** - Fix confirmed working, its criteria recorded green by `verify_ac.py run --id BG0001` as in `verify` (a test run by hand records nothing)
   - **Rejected/Won't Fix** - Not a bug or won't address
2. Updates status → Closed
3. Records close reason
4. Updates metrics in index
5. Removes from "Open Bugs" in story (if linked)

**Note:** Use `bug verify` for the common case of closing a verified fix.

### reopen

Reopen a closed bug (regression found).

**What happens:**

1. Updates status: Closed → Open
2. Adds note about regression
3. Links to related test failure (if applicable)

## Severity Guide

| Severity | Description | Response Time |
| ---------- | ------------- | --------------- |
| Critical | System unusable, data loss, security issue | < 24 hours |
| High | Major feature broken, no workaround | < 3 days |
| Medium | Feature impaired, workaround exists | < 1 week |
| Low | Minor issue, cosmetic, edge case | Next release |

## Priority Guide

| Priority | Description |
| ---------- | ------------- |
| P1 | Fix immediately, blocks release |
| P2 | Fix this sprint |
| P3 | Fix this release |
| P4 | Fix when possible |

## Output

### Bug Report

**Location:** `sdlc-studio/bugs/BG{NNNN}-{slug}.md`

**Sections:**

- Summary and metadata
- Affected area (epic, story, component)
- Environment details
- Reproduction steps
- Expected vs actual behaviour
- Root cause (filled when fixing)
- Fix description (filled when fixing)
- Tests added (filled when fixing)
- Verification checklist

### Bug Index

**Location:** `sdlc-studio/bugs/_index.md`

**Contents:**

- Summary counts by status
- Counts by severity
- All bugs table
- Open bugs grouped by severity
- Recently fixed bugs
- Bugs by epic

## Integration

### Story Integration

When a bug is linked to a story:

- Story gets "Known Issues" section with bug reference
- When fixed, story revision history is updated
- Bug count shown in story metadata

### Test Integration

When fixing a bug:

- Prompt to add regression test
- Test case added to relevant test spec
- Test ID recorded in bug report
- `/sdlc-studio code test --bug BG0001` runs regression tests

### Status Integration

`/sdlc-studio status` shows:

```
### Bugs
- Critical: 1 open
- High: 3 open, 2 in progress
- Total: 12 open, 5 fixed, 23 closed
```

`/sdlc-studio hint` suggests:

```
## Next Step
**Action:** Fix critical bug
**Run:** `/sdlc-studio bug fix --bug BG0003`
**Why:** Critical bug open for 2 days
```

## Examples

```
# Create a bug interactively
/sdlc-studio bug

# List all open bugs
/sdlc-studio bug list --status open

# List critical bugs
/sdlc-studio bug list --severity critical

# List bugs for an epic
/sdlc-studio bug list --epic EP0002

# Start fixing a bug
/sdlc-studio bug fix --bug BG0003

# Mark fix complete
/sdlc-studio bug fix --bug BG0003 --complete

# Verify the fix
/sdlc-studio bug verify --bug BG0003

# Close the bug
/sdlc-studio bug close --bug BG0003

# Reopen if regression found
/sdlc-studio bug reopen --bug BG0003
```

## Bug Lifecycle

```
         ┌──────────────────────────────────────┐
         │                                      │
         ▼                                      │
      Open ──[fix]──▶ In Progress ──[complete]──▶ Fixed
         │                                        │
         │                                   [verify]
         │                                        │
         │                                        ▼
         ├──[close: won't fix]────────────────▶ Closed
         │                                        │
         └────────────────[reopen]────────────────┘
```

**Quick paths:**

- `bug verify` = verify fix + close (most common)
- `bug close` = prompt for reason (verified/rejected/won't fix)

## See Also

**REQUIRED for this workflow:**

- `reference-bug.md` - Bug workflow details

**Recommended:**

- `/sdlc-studio story help` - User Stories (context)
- `/sdlc-studio code fix help` - Code fix workflow (related)

**Optional (deep dives):**

- `reference-outputs.md` - Output formats reference
