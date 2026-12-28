# BG2236: The run cost meter counts another Claude session's spend, and one transcript reached by two paths twice

> **Status:** Fixed
> **Created:** 2026-12-26
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Affects:** .claude/skills/sdlc-studio/scripts/lib/run_state.py, .claude/skills/sdlc-studio/scripts/lib/cost_anatomy.py, .claude/skills/sdlc-studio/scripts/sprint_report.py, .claude/skills/sdlc-studio/scripts/sprint.py, .claude/skills/sdlc-studio/scripts/tests/test_session_meter_identity.py, .claude/skills/sdlc-studio/scripts/tests/test_run_state.py, .claude/skills/sdlc-studio/scripts/tests/test_cost_anatomy.py, .claude/skills/sdlc-studio/reference-retro.md, changelog.d/BG2236.md, .claude/skills/sdlc-studio/scripts/retro.py, .claude/skills/sdlc-studio/reference-evidence-schema.md, tools/test-noise-baseline.json
> **Origin:** pre-existing (2026-12-26, derived: its filer named no origin)
> **Severity:** Medium
> **Points:** 5

## Summary

Two sessions worked on one machine from one start folder. The signed report RPT0018 of a consuming project says $33.61 and 12,010,262 priced tokens; its own session's spend was $15.88 and 5,040,935. The run's stamps hold three sources and `run_token_total` adds all three.

1. **Another session's spend, 4,024,405 priced.** `resolve_session` takes the most recently written transcript that names a path under the repository, whoever wrote it. One command in the other session named this repository's folder, and that was enough. `CLAUDE_CODE_SESSION_ID`, which Claude Code exports to every command and which names the one right file, is not read.
2. **The same session twice, 2,944,922 priced.** With `SDLC_STUDIO_TRANSCRIPTS` pointed at a folder that holds a link to the transcript, which is the remedy the tool itself prints, its stamps are kept under the link's path. Sources are compared as written, so the run's one session is summed as two.

3. **A session whose early records are gone, added 2026-12-27.** When a long session's context is compacted, its transcript can later hold only the records since that point. RUN-01MAR010's main transcript now starts at 05:07Z on 2026-12-26, though the run opened at 01:48Z in it. The meter read $72.75 at 05:57Z that day and $73.15 a day later, after about $19.50 of further work. The closing count is still larger than the opening one, so nothing is flagged and the low figure passes as whole.

The page called the figure complete. A signed cost can be wrong either way with nothing said. CR0746 asks for the session id so that a run driven from elsewhere is priced at all; this is a wrong figure where one is given.

## Reach

- `.claude/skills/sdlc-studio/scripts/lib/run_state.py`

## Steps to Reproduce

1. In a scratch home, put two transcripts under `.claude/projects/-work/`: `mine.jsonl` with 1,000 output tokens, and `other.jsonl` with 900,000, written later. Each holds a tool call that names a scratch repository.
2. Run `CLAUDE_CODE_SESSION_ID=mine sprint.py cost --session --anatomy --root <repo>` with that home: it reads `other`.
3. For the second fault, call `run_state.run_token_total` on a state whose stamps name one transcript by its own path and by a link to it: `session_count` is 2 and both deltas are added.

## Proposed Fix

Read the transcript `CLAUDE_CODE_SESSION_ID` names, wherever in the store it is filed, before any search by age. Keep each source as its resolved path, and count one session id once. Where a run's stamps name a session that is not the one that opened it, name it in the report's coverage line. Close CR0746 with it if its criteria are met.

## Acceptance Criteria

- [ ] **AC1 (invariant)** A run's cost counts each session that ran it once, and no session that did not
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_session_meter_identity.py::RunCostTests::test_each_session_that_ran_it_is_counted_once_and_no_other
  - **Verified:** yes (2026-12-28)
- [ ] **AC2** With `CLAUDE_CODE_SESSION_ID` naming a transcript in the store, the meter, `sprint.py cost --anatomy` and every stamp read that one, although another session's transcript names the repository and was written later. This holds in a repository the session was not started in (CR0746) and inside a folder named by `SDLC_STUDIO_TRANSCRIPTS`. With no such transcript the search by age is as it was
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_session_meter_identity.py::SessionIdTests::test_the_named_session_is_read_wherever_it_is_filed
  - **Verified:** yes (2026-12-28)
- [ ] **AC3** Stamps that name one transcript by its own path and by a link to it count as one session, and its spend is added once, in a run already stamped as in a new one
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_session_meter_identity.py::RunCostTests::test_a_link_and_its_transcript_are_one_session
  - **Verified:** yes (2026-12-28)
- [ ] **AC4** Where a run's stamps name a second session, the report's coverage line says so and gives each session's share
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_session_meter_identity.py::CoverageTests::test_the_report_names_each_session_and_its_share
  - **Verified:** yes (2026-12-28)
- [ ] **AC5** Where the transcript no longer holds records a stamp already counted, the reading carries the lost part forward. Where records may have gone after the last stamp, the run's figure is stated as a floor, in `sprint.py cost`, at the close and in the report, and never given as whole
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_session_meter_identity.py::LostRecordsTests::test_a_reading_taken_before_records_went_is_carried_forward
  - **Verified:** yes (2026-12-28)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-26 | sdlc-studio | Created via `new` (deterministic) |
| 2026-12-27 | Claude (v6.9 run 2) | Criteria given their tests for v6.9 run 2. AC2 takes in CR0746, which closes with this bug |
