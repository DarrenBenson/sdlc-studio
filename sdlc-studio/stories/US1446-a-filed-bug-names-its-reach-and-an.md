# US1446: A filed bug names its reach and an invariant criterion drawn from its Impact

> **Status:** Done
> **Risk-class:** elevated
> **Delivers:** CR0787
> **Created:** 2026-12-14
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Affects:** .claude/skills/sdlc-studio/templates/core/bug.md, .claude/skills/sdlc-studio/scripts/file_finding.py, .claude/skills/sdlc-studio/scripts/artifact.py, .claude/skills/sdlc-studio/scripts/triage.py, .claude/skills/sdlc-studio/scripts/tests/test_file_finding.py, .claude/skills/sdlc-studio/scripts/tests/test_artifact.py, .claude/skills/sdlc-studio/scripts/tests/test_issue_triage.py, changelog.d/US1446.md, .claude/skills/sdlc-studio/scripts/tests/test_bug_reach.py, .claude/skills/sdlc-studio/scripts/critic.py, .claude/skills/sdlc-studio/templates/agent-instructions.md, .claude/skills/sdlc-studio/help/bug.md, .claude/skills/sdlc-studio/SKILL.md, .claude/skills/sdlc-studio/scripts/tests/test_lean_finding_writer_keeps_input.py, .claude/skills/sdlc-studio/scripts/tests/test_lean_carry_bug_groomed.py
> **Epic:** EP0409
> **Points:** 3
> **Persona:** Abena Osei

## User Story

**As a** Abena Osei
**I want** A filed bug names its reach and an invariant criterion drawn from its Impact
**So that** CR0787 is delivered by work that can be planned and checked

## Acceptance Criteria

### AC1: The bug template and every filing input carry a Reach section and an invariant criterion

- **Given** `templates/core/bug.md`, `file_finding.py file --type bug` (flags and `--fields-file`) and `artifact.py new --type bug`
- **When** a bug is filed naming its reach (each code path and entry point the defect reaches, one per line) and its invariant (the rule the bug's Impact states, worded to hold over every path in the reach)
- **Then** the bug file carries a `## Reach` section listing each path given, and its first acceptance criterion is labelled `(invariant)` and holds the invariant text, so a reader sees the rule the fix must restore before the examples the filer saw
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_bug_reach.py::BugReachFilingTests::test_a_filed_bug_carries_its_reach_and_invariant_criterion
- **Verified:** yes (2026-12-14)

### AC2: Invariant: No path that writes a bug file writes one without a reach and an invariant

- **Given** every path in the skill that writes a bug file: `artifact.py new` and `batch` with `--type bug`, `file_finding.py file --type bug` by flags and by fields file, `triage.py`'s decomposition of an Issue, `critic.py`'s carry of a capped unit to a bug, and any other writer the builder finds (named in the hand-back)
- **When** each is driven through its shipped entry point in a throwaway project, once with a reach and invariant supplied and once without
- **Then** each either writes a bug whose Reach section and invariant criterion hold real text (no `{{...}}` placeholder, not empty) or refuses before any id is reserved, naming the missing field; a writer with no filer to ask (triage, the carry) writes a reach derived from the unit or Issue it came from and an invariant taken from the finding's Impact, never a placeholder. Fails on: any writer that produces a bug with no `## Reach` section, an empty one, or no `(invariant)` criterion
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_bug_reach.py::EveryBugWriterTests::test_no_writer_produces_a_bug_without_reach_and_invariant
- **Verified:** yes (2026-12-14)

### AC3: The shipped examples of filing a bug pass the reach and invariant

- **Given** the bug-filing commands shown in `templates/agent-instructions.md`, `help/bug.md` and `SKILL.md`'s Deterministic Entry Points table
- **When** each is run as written in a throwaway project
- **Then** each is accepted by the tool (none teaches a command the tool now refuses for a missing reach or invariant)
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_bug_reach.py::BugReachFilingTests::test_shipped_bug_filing_examples_are_accepted
- **Verified:** yes (2026-12-14)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-14 | sdlc-studio | Created via `new` (deterministic) |
