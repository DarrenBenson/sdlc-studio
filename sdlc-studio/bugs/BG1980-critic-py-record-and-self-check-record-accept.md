# BG1980: critic.py record and self-check record accept the git user as a unit's Author, so a unit built outside a lane is attributed to the operator and the refusal only surfaces at sign or evidence-pack time

> **Status:** Fixed
> **Severity:** Low
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/scripts/critic.py, .claude/skills/sdlc-studio/scripts/tests/test_critic.py, changelog.d/BG1980.md
> **Created:** 2026-12-14
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** none open - raised outside a delivery batch, 2026-12-14T17:04:08Z

## Summary

BG1900 was built in the orchestrator's main thread, outside a lane, and committed under the operator's git identity. Its 2026-12-11 qa verdict row and its self-check row were recorded with Author "Darren Benson", the git user, because the recorder passed the committing identity when no builder was named. Neither critic.py record nor critic.py self-check record checks the Author cell against the git user or the run's accountable principal, so the wrong attribution was accepted silently. It surfaced twice, much later: sprint sign refused Darren Benson as BG1900's author on 2026-12-12 (fixed for the verdict row by a supersession), and `release_cut.py` evidence-pack refused RPT0057 on 2026-12-14 on the self-check row, which has no supersede path and had to be corrected by hand under D0724.

## Steps to Reproduce

Record a self-check or a verdict for a unit with --author set to the repository's git config user.name (the operator), then sign the run as that operator or build the release evidence pack: the refusal names the operator as an author of the report's own units.

## Proposed Fix

At record time, refuse an Author cell that matches the repository's git user.name (or the configured accountable principal) unless it is typed human, naming the builder seat or delegation id to use instead. Give self-check rows the same supersede path verdict rows have, so a wrong row is retired by an authorised record rather than a hand edit.

## Acceptance Criteria

- [ ] **AC1** critic.py record and critic.py self-check record refuse an --author that is the repository's git user.name, unless typed human, and the refusal names the builder id to pass instead
  - **Verify:** manual run critic.py record and critic.py self-check record in a scratch repository whose git user.name is the --author and see both refuse, naming the builder id to use
- [ ] **AC2** a self-check row can be retired by an authorised supersession record, as a verdict row can, and `evidence_pack.unit_authors` then drops it
  - **Verify:** manual supersede a self-check row in a scratch repository and see evidence_pack.unit_authors no longer list its author

## Impact

A slip at record time blocks the operator's signature and the release evidence pack days later, and the only repair for a self-check row is a hand edit to an append-only ledger.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-14 | sdlc-studio | Filed |
