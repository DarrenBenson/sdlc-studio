# RETRO-0174: RUN-01M9T50K: a bug fix covers the whole defect

> **Date:** 2026-12-15
> **Run:** RUN-01M9T50K
> **Batch:** US1439, US1440, US1441, US1442, US1443, US1444, US1445, BG1979, BG1980, BG1987

## Keep

- Filing a regression the moment a land is refused, and fixing it through its own lane inside the run. BG1979 (the PRD's PATH row) and BG1980 (the example runner's scratch writes) were both caused by US1444, both found by another unit's commit gate, and both landed and reviewed before the close, so no unit was waived past a red test.
- Asking the reviewer to judge the edge case the builder flagged as untested. US1442's reviewer probed the review cap by both routes, at the head and at its parent, and found a carried bug being moved to Fixed. The repair keyed on the carry, and the round-two probe confirmed both routes now hold it.
- Re-ruling a criterion on the record when the build showed the first wording broke existing callers. D0724 moved a missing origin to derive-and-warn, the same rule US1439 uses for reach, and the story's AC1 and Affects were amended before the land, so the reviewer judged the story as it stood.

- Asking a persona seat for a ruling overnight instead of stopping for the operator. When US1442's full-depth review found a deadlock past the cap, the product seat ruled to fix it in this run (D0725); BG1987 carried the finding, took one repair round and closed with an independent APPROVE.

## Stop

- Starting a land on a second machine while another clone holds the gate host. US1442 was stopped at the 1800s commit cap four times, because its 350-module selection fell back to a local run of about 40 minutes. The lane's busy marker only sees its own clone (now BG1983).
- Letting builders check out a detached HEAD. BG1980's and US1445's worktrees could not be landed until a branch was cut in each.

## Try

- Before a land on a second machine, check the gate host's lock is free, and queue lands behind each other rather than starting them side by side.
- Brief a high-risk repair's round two at the full tier from the start. US1442's light-tier round two counted for the record but not for conformance, so the unit needed a third, full pass.

## Known issues carried

| id | ruling | ruled by | date |
| --- | --- | --- | --- |
| BG1981 | deferred | Claude (orchestrator) | 2026-12-15 |
| BG1982 | deferred | Claude (orchestrator) | 2026-12-15 |
| BG1983 | deferred | Claude (orchestrator) | 2026-12-15 |
| BG1984 | deferred | Claude (orchestrator) | 2026-12-15 |
| BG1985 | deferred | Claude (orchestrator) | 2026-12-15 |
| BG1986 | deferred | Claude (orchestrator) | 2026-12-15 |
