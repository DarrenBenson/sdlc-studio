<!--
Load when: /sdlc-studio review or /sdlc-studio code review or /sdlc-studio epic review or review help
Dependencies: SKILL.md (always loaded first)
Related: reference-review.md (document review), reference-refactor.md (code review), reference-epic.md (epic review cascade)
-->

# Review Commands

## You can just ask

SDLC Studio is model-invoked - say it in plain language:

| Just say... | Runs |
| --- | --- |
| "Check our specs all line up" | `/sdlc-studio review` |
| "Just give me a quick health check on the docs" | `/sdlc-studio review --quick` |
| "Look over the PRD for me" | `/sdlc-studio review --focus prd` |
| "Review the work on this epic and what changed" | `/sdlc-studio epic review` |
| "Go through the login code for security problems" | `/sdlc-studio code review --focus security` |
| "Check the code for that story" | `/sdlc-studio code review --story US0001` |

SDLC Studio supports these reviews:

- **Document review:** Unified PRD, TRD, TSD review with cross-document consistency
- **Epic review:** Cascading review of epic and changed stories (default behaviour)
- **Code review:** Design pattern and quality review of implementation

Hunting for weaknesses in an existing repository is not a review - it is an audit.
The zero-setup pass over a repo that has never run sdlc-studio is
`/sdlc-studio audit --profile repo` (architecture, code-quality, defensive-security,
verified by the refute panel and filed as Bugs or CRs). See `help/audit.md`.

## Before a unit review: the author's self-check

A unit's independent review starts from `critic.py brief`, which prints on stderr the claim
inventory and mutation pass for the author to run first. Run the mutants through the runner,
then record both passes from its report:

```bash
python3 <skill>/scripts/mutation.py run --edits <list.json> --scope <id> --report <report>
python3 <skill>/scripts/critic.py self-check record --unit <id> --author "<seat>" \
  --claims claims.json --mutants-from <report>
```

`mutation.py run --edits <list.json> --scope <id>` applies each `{file, old, new, test}` entry,
one at a time, in a scratch copy of the tree, runs its test there and prints one verdict line
each: killed, survived, `not-applied` (an edit outside the unit's Affects, or whose old text is
absent or not unique) or `error`. `critic.py self-check record` with `--mutants-from <report>`
keeps the report's list in `sdlc-studio/reviews/author-mutants/<id>.json`; `--mutants
mutants.json` takes a list written by hand instead. When `review.mutant_replay` is `on`,
`critic.py brief` then replays that list against the tree as it stands, marks a mutant whose
replayed verdict differs from its recorded one, and labels the replay the author's, not the
reviewer's own mutation pass; by default, `off`, the brief replays nothing.

The record is refused, naming the cause and writing nothing, when a claim is unruled, FALSE, or
every claim is UNVERIFIABLE; when the commit message or a changelog fragment the unit's Affects
declares has no claim; or when a mutant names a test file the unit does not declare, has no
result of killed or survived, or survived with no answer, or is a report row the runner did not
apply or judge. The row it writes to
`sdlc-studio/reviews/author-self-checks.md` carries a digest of the unit's Affects content and
the commit it was taken at. Another unit's commits to a shared file are set aside, hunk by hunk
where need be, whether they land before or after the author's own or the author's commit is
cherry-picked. One beneath the author's own change, committed, uncommitted or cherry-picked, is
taken back out hunk by hunk, which `git merge-file` cannot do for a change on or next to a line
the author's own change touches (it reads the two as a conflict), so the record then reads as
stale until it is recorded again, as it does when the unit's own change moves. See
[the author's self-check](../reference-review.md#author-self-check).

## Retiring a verdict row

`critic.py supersede` retires a delivery verdict row that records an event which did not happen
by appending a record that names it; the row stays. The row is found by `--unit` and `--date`,
narrowed with `--reviewer`, `--verdict` and `--brief <fingerprint>` (the row's Brief cell, `-`
for none), so one of two rows that differ only in their brief can be retired alone. While the
narrowing matches several rows it is refused, naming each one's fingerprint, and nothing is
written. See [correcting the verdict log](../reference-review.md#superseding-a-verdict).

## The review brief

`critic.py brief --unit <id> --seat <seat>` prints the brief a reviewer is given. Beside the seat
charter, the criteria and the return contract it carries:

- VERIFY COMMAND: `python3 <skill>/scripts/verify_ac.py run --id <id> --dry-run`, the one command that runs the unit's Verify lines. Run from the repo root, it writes nothing to the unit's file.
- UNIT DIFF, when a run names the unit and it declares Affects: the unit's committed work since the run's base (for a unit carried at the review cap, the commit its capping REJECT judged), never the working tree. It is each changed Affects file's `git diff <base> HEAD -- <file>`, unless other work shares those files: when the commits since the base that change them include both commits naming the unit, in the subject or on a `Refs:` line, and commits that do not, it holds only the unit's own, oldest first, each as a `commit <sha> <subject>` line and its `git diff <sha>^ <sha> -- <file>` (a merge against its first parent), and a last line names the commits left out and the `git diff <base> HEAD` that shows them with the unit's. When every such commit names the unit, or none does, it is the whole diff from the base. Either way it is held to `review.brief_diff_lines` (400 lines at full, 150 at light); past the cap, one line names each file cut or left out, how many of its lines are not shown and the command that prints it. A diff with no committed change says so, and one git cannot take is named rather than read as empty. With no run naming the unit, the brief says no base is recorded and carries no diff.
- A tool-call budget, 40 at full and 15 at light, stated in the brief and not enforced.
- The seat's own live learnings (approved, listed by a signed close and inside their Review-by date), at most `personas.memory.inject_max` (5), one whose evidence cites a unit sharing a file with this one ranked first ([into the brief](../reference-persona-learning.md#into-the-brief)).
- On a high-class unit only, its risk class and whether this seat is the first or the second of its two independent seats ([what a second seat caught](retro.md#what-a-second-review-seat-caught)).
- Last, a fresh file no other brief names under the main checkout's `sdlc-studio/reviews/verdicts/<unit>/`, for the reviewer's own block, with the `UNIT:` and `BRIEF:` lines it opens with.

**The verdict is recorded from that file.** The footer's record command, `critic.py record --unit <id> --from-verdict <file>`, binds the row to the file's exact bytes in the ledger's `Source` column (the hash and the file's name), and refuses, with exit 2 and nothing written, a file whose bytes an earlier row's `Source` already carries; a verdict given any other way is recorded as transcribed. A verdict written by the context that edited the unit, as the session's Claude Code transcripts show, is recorded as a self-review whatever reviewer it names: `critic.py record`, `transition.py set --verdict` and `artifact.py close --verdict` each add `self-review:<path>` to its `Source`, and the close's review coverage and `sprint sign` do not count it. After a REJECT, `--rejoinder`, with no value, quotes the seat's unanswered REJECT from the ledger ([the verdict log](../reference-review.md#superseding-a-verdict)).

**Several units in one brief.** Repeat `--unit` (`critic.py brief --unit <id> --unit <id> --seat <seat>`)
and the shared blocks print once; each unit keeps its own section, tier, verdict file and record
command. One refused unit refuses the whole brief.

**The reviewer's model family.** `review.reviewer_family: different` makes `critic.py record` refuse
a verdict whose reviewer and author models share a family. `review.cross_family` (`warn` or `block`)
acts on high-risk units only: `block` records such a verdict without counting it as the independent
review. A model whose family is unknown is admitted by `--family-waiver <decision id>`. See
[the review settings](../reference-config.md#review-configuration).

The light tier drops the files' history, the claim inventory and the two mutation practices,
and is refused only for a practice it carries. See
[the standing review practices](../reference-review.md#the-standing-review-practices).

---

# /sdlc-studio review - Document Review

Review all specification documents together and check cross-document consistency. The default chain is **PRD + TRD + TSD + Persona**, written into a single unified anchor at `sdlc-studio/reviews/LATEST.md` for fresh-conversation orientation.

## Quick Reference

```bash
/sdlc-studio review                    # Run all document reviews (PRD + TRD + TSD + Persona)
/sdlc-studio review --quick            # Fast check using cached data
/sdlc-studio review --focus prd        # Run only PRD review
/sdlc-studio review --focus trd        # Run only TRD review
/sdlc-studio review --focus tsd        # Run only TSD review
/sdlc-studio review --focus persona    # Run only Persona review
/sdlc-studio review --skip-personas    # Run PRD+TRD+TSD only (skip Persona pass)
```

## Flags

| Flag | Description | Default |
| ------ | ------------- | --------- |
| `--quick` | Use cached data, skip codebase analysis | false |
| `--focus` | Review specific document only (`prd`, `trd`, `tsd`, `persona`) | all |
| `--skip-personas` | Drop Persona Review from the default chain | false |

## What Happens

1. **PRD Review** - Compare features against implementation
2. **TRD Review** - Check architecture matches reality
3. **TSD Review** - Verify coverage and quality gates
4. **Persona Review** - Verify personas are still load-bearing (not stale, still consulted, still referenced)
5. **Cross-Document Check** - Validate consistency between documents
6. **Write LATEST.md** - Overwrite `sdlc-studio/reviews/LATEST.md` with the unified anchor (template: `templates/reviews/unified-anchor.md`)

If `sdlc-studio/personas/` does not exist or contains no persona files, step 4 is skipped automatically and the chain falls back to the legacy 3-doc behaviour. No flag needed.

## Cross-Document Checks

| Check | What It Verifies |
| ------- | ------------------ |
| PRD → TRD | Every feature has architecture documentation |
| TRD → TSD | Every component has test strategy |
| PRD → TSD | Every NFR has a quality gate |
| PRD → Persona | Every primary user persona referenced in PRD §1/§2 exists in `personas/` |
| Persona → CRs / Stories | Every persona has been consulted on ≥1 CR or story within the staleness window (default 90 days; configurable via `personas.staleness_days`) |
| Persona → Persona | No duplicate personas (same role + name) – catches stale entries left behind after rename |

## Output: LATEST.md

Every full run writes `sdlc-studio/reviews/LATEST.md` (overwrites any prior copy) using the unified-anchor template. LATEST.md is intended as the **first read in a fresh conversation** – it carries: the headline, the four-doc status table, CR rollup, persona delta, cross-doc consistency, priority actions, production state, and links to the dated `RV{NNNN}-unified-*.md` history. Do not delete LATEST.md by hand; it is rewritten on the next review.

## Example Output

```text
══════════════════════════════════════════════════════════
                   DOCUMENT REVIEW SUMMARY
══════════════════════════════════════════════════════════

📋 PRD REVIEW                          2 findings
   Features: 14 defined
   ⚠️ 2 features need attention

📐 TRD REVIEW                          1 finding
   ✅ Architecture current

🧪 TSD REVIEW                          3 findings
   ⚠️ Coverage below target

──────────────────────────────────────────────────────────
🔗 CROSS-DOCUMENT CONSISTENCY

   PRD → TRD: ✅ 14/14 features have architecture
   TRD → TSD: ⚠️ API tests but no contract tests
   PRD → TSD: ⚠️ NFR "p95 < 200ms" not in quality gates

▶️ NEXT: /sdlc-studio test-automation generate
══════════════════════════════════════════════════════════
```

## See Also

- `reference-review.md` - Detailed review workflows
- `/sdlc-studio status` - Quick dashboard

---

# /sdlc-studio epic review - Cascading Review

Epic review now **cascades by default** - it reviews the epic and all changed stories/code.

## Quick Reference

```bash
/sdlc-studio epic review                  # Cascade review (default)
/sdlc-studio epic review --quick          # Epic only, skip stories
/sdlc-studio epic review --resume         # Resume from pause point
/sdlc-studio epic review --epic EP0001    # Target specific epic
```

## Flags

| Flag | Description | Default |
| ------ | ------------- | --------- |
| `--quick` | Skip cascade, review only the epic | false |
| `--resume` | Resume from where review paused | false |
| `--epic` | Target specific epic | next epic |

## What Happens (Cascade Mode)

1. **Build review queue** - Identifies stories/code changed since last review
2. **Review changed stories** - Checks spec against implementation
3. **Review changed code** - Runs code quality checks
4. **Review epic** - Checks epic-level AC and status
5. **Store findings** - Creates RV{NNNN} review files
6. **Update state** - Updates `.local/review-state.json` timestamps

## Modified-Since Detection

Only artifacts changed since their last review are included in cascade:

| Artifact Type | Detection Method |
| --------------- | ------------------ |
| Epic spec | File mtime or git log |
| Story spec | File mtime or git log |
| Story code | Code file mtime or git log |

## Review Findings

Findings are stored in `sdlc-studio/reviews/RV{NNNN}-{artifact-id}-review.md` with severity levels:

| Severity | Meaning | Action |
| ---------- | --------- | -------- |
| Critical | Blocks progress | Must address |
| Important | Quality concern | Should address |
| Suggestion | Improvement opportunity | Consider |

## Example Output

```text
## Epic Review: EP0001 - User Authentication

### Cascade Summary
| Type | Reviewed | Skipped | Findings |
|------|----------|---------|----------|
| Story specs | 3 | 2 (unchanged) | 5 |
| Story code | 2 | 3 (unchanged) | 3 |
| Epic | 1 | 0 | 2 |

### Stories Reviewed
- US0001: 2 important issues
- US0003: 1 important issue, 2 suggestions

### Stories Skipped (unchanged since last review)
- US0002: Reviewed 2026-01-25
- US0004: Reviewed 2026-01-26
```

## Resume Capability

If review is interrupted:

```bash
# Review paused mid-execution
# Resume from where it stopped
/sdlc-studio epic review --resume
```

State is persisted in `.local/review-queue.json`.

## Quick Mode

Skip the cascade for a fast status check:

```bash
/sdlc-studio epic review --quick
```

Reviews only epic-level status, no story deep-dive.

---

# /sdlc-studio code review - Design Pattern & Quality Review

## Quick Reference

```bash
/sdlc-studio code review                  # Review next In Progress story
/sdlc-studio code review --story US0001   # Review specific story
/sdlc-studio code review --file src/api.ts  # Review specific file
/sdlc-studio code review --focus security   # Focus on security patterns
```

## Prerequisites

- Story must have implementation (In Progress, Review, or Done status)
- For story-scoped review: Plan must exist with file mappings

## What Happens

1. Load story acceptance criteria and technical notes
2. Explore implementation code
3. Load language best practices (`best-practices/{language}.md`)
4. Identify pattern violations, anti-patterns, improvements
5. Generate review report with file:line references
6. Categorise findings (Critical, Important, Suggestion)

## Review Focus Areas

| Focus | Description | Checks |
| ------- | ------------- | -------- |
| `patterns` | Design pattern adherence | SOLID, DRY, separation of concerns |
| `security` | Security vulnerabilities | Injection, auth, data exposure |
| `performance` | Performance issues | N+1 queries, memory leaks, blocking |
| `testing` | Test quality | Coverage, assertions, isolation |
| `all` | All areas (default) | Combined review |

## Options

| Option | Description | Default |
| -------- | ------------- | --------- |
| `--story` | Review specific story's code | next In Progress |
| `--file` | Review specific file | all story files |
| `--focus` | Review focus area | all |
| `--severity` | Minimum severity to report | all |

## Output

**Console report format:**

```markdown
## Code Review: US0001 - User Authentication

### Summary

| Category | Count |
|----------|-------|
| Critical | 1 |
| Important | 3 |
| Suggestions | 5 |

### Critical Issues

1. **SQL Injection Risk** - src/db/queries.ts:45
   - Raw string interpolation in SQL query
   - Fix: Use parameterised queries

### Important Issues

1. **Missing Error Handling** - src/api/handler.ts:78
   - Async operation without try-catch
   - Fix: Add error boundary

2. **Duplicated Validation Logic** - src/validators/user.ts:23, src/validators/admin.ts:45
   - Same email validation repeated
   - Fix: Extract to shared utility

3. **Overly Complex Method** - src/services/auth.ts:120-180
   - 60-line method with 4 levels of nesting
   - Fix: Consider extract-method refactoring

### Suggestions

1. **Consider Extract Method** - src/services/auth.ts:120-180
   - Method could be split for readability
   - See: /sdlc-studio code refactor --type extract-method

2. **Magic Number** - src/config.ts:34
   - `timeout: 30000` should be a named constant
   - Fix: `const DEFAULT_TIMEOUT_MS = 30000`
```

## Severity Levels

| Level | Description | Action |
| ------- | ------------- | -------- |
| Critical | Security or correctness issue | Must fix before merge |
| Important | Maintainability or reliability | Should fix |
| Suggestion | Improvement opportunity | Consider fixing |

## Examples

```bash
# Review all code for next story
/sdlc-studio code review

# Review specific story
/sdlc-studio code review --story US0003

# Security-focused review
/sdlc-studio code review --focus security

# Review single file
/sdlc-studio code review --file src/auth/login.ts

# Show only critical and important issues
/sdlc-studio code review --severity important
```

## Next Steps

After review:

```bash
# Fix critical issues first
/sdlc-studio code refactor --type extract-method  # If suggested

# Re-run tests
/sdlc-studio code test --story US0001

# Verify AC still met
/sdlc-studio code verify --story US0001
```

## See Also

- `reference-refactor.md` - Review and refactoring workflows
- `/sdlc-studio code refactor help` - Guided refactoring
- `/sdlc-studio code check help` - Automated linting
- `best-practices/{language}.md` - Language-specific guidelines
