# BG1804: Two shipped pages claim or name more than the release ships: the prose-flag refusal and the gate host's busy marker

> **Status:** Fixed
> **Severity:** Medium
> **Points:** 1
> **Affects:** changelog.d/US1368.md, .claude/skills/sdlc-studio/reference-scripts-create.md, .claude/skills/sdlc-studio/help/gate.md, changelog.d/BG1804.md
> **Created:** 2026-12-02
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01M8SNP2 - raised during the run, 2026-12-02T16:45:46Z

## Summary

US1368's changelog fragment (changelog.d/US1368.md) and reference-scripts-create.md:64 say a prose field passed as a flag is refused when its text shows a completed shell substitution, but only the `HAZARD_FIELDS` keys are checked (title, summary, steps, fix, impact, recommendation), so a mangled --ac or --option still files. US1369's help/gate.md busy-marker section names this repository's tools/remote-gate.sh, a repo-only tool, in a page every installed project reads. Both were owed as [gap]s on the units' approvals and must be true before the v6.6 cut publishes them.

## Steps to Reproduce

Read changelog.d/US1368.md and reference-scripts-create.md:64, then run file_finding.py file with an --ac value whose words are closed up around a removed token (two spaces where one word stood): it files. Read help/gate.md's 'The gate host's busy marker' section: it names tools/remote-gate.sh.

## Proposed Fix

Narrow the two claims to the fields the check covers, naming them, and say that list fields such as --ac and --option are not checked yet. Rewrite the busy-marker paragraph to describe the contract (a push gate on a gate host writes sdlc-gate-busy in the git common directory, with its pid and since, and removes it on exit) without naming a repo-only tool.

## Acceptance Criteria

- [ ] **AC1** The US1368 fragment and reference-scripts-create.md name the prose fields the refusal checks and say list fields such as --ac are not checked
  - **Verify:** shell ! grep -n 'a prose field passed as a flag' changelog.d/US1368.md && grep -n -- '--ac' changelog.d/US1368.md .claude/skills/sdlc-studio/reference-scripts-create.md
  - **Verified:** yes (2026-12-02)
- [ ] **AC2** help/gate.md describes the gate host's busy marker without naming a repo-only tool
  - **Verify:** shell ! grep -n 'tools/remote-gate.sh' .claude/skills/sdlc-studio/help/gate.md && grep -n 'sdlc-gate-busy' .claude/skills/sdlc-studio/help/gate.md
  - **Verified:** yes (2026-12-02)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-02 | sdlc-studio | Filed |
