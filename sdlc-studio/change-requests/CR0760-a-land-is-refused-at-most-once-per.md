# CR-0760: A land is refused at most once per cause: the builder brief states what the land and commit gates will check, and a builder can run the commit's own selection before hand-back

> **Status:** In Progress
> **Decomposed-into:** EP0388
> **Priority:** High
> **Type:** Improvement
> **Size:** M
> **Affects:** .claude/skills/sdlc-studio/scripts/lib/lanes.py, .claude/skills/sdlc-studio/scripts/sprint.py, .claude/skills/sdlc-studio/templates/agents/sdlc-builder.md, .claude/skills/sdlc-studio/reference-sprint-toolchain.md, .claude/skills/sdlc-studio/scripts/file_finding.py, .claude/skills/sdlc-studio/scripts/tests/test_sprint.py, .claude/skills/sdlc-studio/scripts/tests/test_file_finding.py
> **Evidence:** sdlc-studio/.local/run-notes-RUN-01M8P5VR.md (2026-12-01 lessons); lane land logs under sdlc-studio/.local/drive/<unit>/land.log for US1355, US1360, US1363, US1364, US1365, BG1798
> **Date:** 2026-12-01
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01M8P5VR - raised during the run, 2026-12-01T05:53:03Z

## Summary

Run RUN-01M8P5VR (v6.5.1) spent many orchestrator turns on lands refused for causes the builder could have checked before hand-back. Each refusal costs a resume of the builder, a re-land and an orchestrator turn, the coordination overhead D0666 names as v6.6's first cost lever. Observed refusals: (1) the self-check's claim-surface rule, seen five times (US1355/US1357, US1364 twice, BG1798, US1360): a unit whose Affects names `changelog.d/<ID>.md` must carry a claim with that surface, a unit naming only `changelog.d/` must use `CHANGELOG`, and a `.py` path is never a surface, yet the brief states none of it; (2) the commit gate's selected modules failing on tests outside Affects that pin a changed default (US1363, US1364, US1365 twice, US1360's harness-neutral docs test), because a builder ran its own modules rather than `gate.py --suite-decision --staged`; (3) a reference page's Reading Guide drift after a heading moved (US1363, US1365); (4) a repair touching another unit's files making the commit-msg hook demand `Refs:` and a fragment for that unit; (5) a land's self-check record leaving deleted tracked files under `reviews/author-mutants/` uncommitted at the root, so the next commit's neutrality lane refuses; (6) a land's commit hooks stopped at 1800 s while the push gate held the gate host. (7) drive's paperwork commits a REJECT's row only with the APPROVE that answers it, while the pre-commit conformance lane counts a light re-review of a full REJECT only once that row is in history, so drive's own order is refused (US1360; worked round by committing the REJECT's row first, 5161ffebd). Two orchestrator mistakes compounded them: a builder told to use bare `git stash` in a worktree whose stash stack other builders share, and a filed step text kept despite `file_finding.py`'s space-before-punctuation warning, which later turned the push gate red through `test_shell_hazard_rate.py`.

## Impact

Every project running sprints with `sprint lane`/`sprint drive`: each refusal above is a builder resume and an orchestrator turn paid for no defect caught.

## Acceptance Criteria

- [ ] `sprint.py lane brief` prints the claim surfaces the unit's self-check will accept and require, and the command that lists the commit's selected test modules
- [ ] `sprint.py lane land` commits the self-check records it writes, or names them for the paperwork commit, so no tracked file is left deleted at the root
- [ ] `file_finding.py` refuses, rather than warns on, a field carrying a completed-substitution mark unless the caller passes the field through `--fields-file`
- [ ] A land whose commit hooks would contend with a running push gate on the gate host waits for it or says so before starting
- [ ] `sprint.py drive step` commits a light re-review's paperwork, answering a full REJECT recorded in the same run, without a refusal from the pre-commit conformance lane

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-01 | sdlc-studio | Raised |
