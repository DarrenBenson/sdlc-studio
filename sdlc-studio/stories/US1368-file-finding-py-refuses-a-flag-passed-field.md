# US1368: `file_finding.py` refuses a flag-passed field carrying a completed-substitution mark and accepts the same text through `--fields-file`

> **Status:** Done
> **Risk-class:** elevated
> **Delivers:** CR0760
> **Created:** 2026-12-01
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Affects:** .claude/skills/sdlc-studio/scripts/file_finding.py, .claude/skills/sdlc-studio/scripts/artifact.py, .claude/skills/sdlc-studio/scripts/tests/test_file_finding.py, .claude/skills/sdlc-studio/scripts/tests/test_artifact.py, .claude/skills/sdlc-studio/scripts/tests/test_shell_hazard_rate.py, .claude/skills/sdlc-studio/reference-scripts-create.md, changelog.d/, .claude/skills/sdlc-studio/scripts/tests/test_file_finding_substitution_refusal.py, changelog.d/US1368.md
> **Epic:** EP0388
> **Points:** 3
> **Persona:** Jonah Reyes

## User Story

**As** Jonah Reyes, team lead of a three-developer team running the skill's sprints on an inherited codebase
**I want** `file_finding.py` to refuse a field passed as a flag whose text shows a completed shell substitution, and accept the same text through `--fields-file`
**So that** a mangled finding is never filed, where today the warning is easy to miss and the text later turns a gate red

## Acceptance Criteria

### AC1: a flag field with a substitution mark is refused and mints nothing

- **Given** a `file_finding.py file` call that passes a prose field by flag, such as `--summary`, whose text carries a mark `shell_hazards` detects (a space before punctuation, a collapsed space, or a dangling preposition)
- **When** it runs
- **Then** it exits non-zero, names the field and the mark, tells the caller to pass the field through `--fields-file`, allocates no id and writes no file
- **Fails on:** HEAD, which warns and files anyway; in run twenty-nine such a text later turned the push gate red through `test_shell_hazard_rate.py`
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_file_finding_substitution_refusal.py::FileFindingSubstitutionRefusalTests::test_a_flag_field_with_a_substitution_mark_is_refused_and_mints_nothing
- **Verified:** yes (2026-12-02)
- **Caller:** `file_finding.py file`, and `artifact.py new`, which runs the same check

### AC2: the same text through `--fields-file` is filed verbatim

- **Given** the text from AC1 in a fields file
- **When** `file_finding.py file --fields-file <doc>` runs
- **Then** the finding is filed with the text unchanged and no refusal
- **Fails on:** a refusal that also fires on a fields file, which leaves no way to file a finding whose text legitimately reads that way
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_file_finding_substitution_refusal.py::FileFindingSubstitutionRefusalTests::test_the_same_text_through_a_fields_file_is_filed_verbatim
- **Verified:** yes (2026-12-02)
- **Caller:** `file_finding.py file --fields-file`

### AC3: clean text is not refused

- **Given** the clean corpus `test_shell_hazard_rate.py` holds
- **When** each text is passed as a flag field
- **Then** none is refused, and the false-positive rate the module pins still holds
- **Fails on:** a refusal broad enough to block ordinary prose
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_shell_hazard_rate.py
- **Verified:** yes (2026-12-02)
- **Caller:** `file_finding.py file`

## Summary

`file_finding.py` warns when a flag-passed field looks like a shell already substituted into it, then files it anyway (CR0760). The warning was ignored in run twenty-nine and the text later failed the push gate. A flag field carrying such a mark is now refused, and `--fields-file`, which no shell touches, stays the way to file it.

## Scope notes

- AC3's Verify is the existing module, run whole.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-01 | sdlc-studio | Created via `new` (deterministic) |
| 2026-12-01 | orchestrator | Groomed for run thirty: criteria authored from CR0760 and the run-twenty-nine evidence |
