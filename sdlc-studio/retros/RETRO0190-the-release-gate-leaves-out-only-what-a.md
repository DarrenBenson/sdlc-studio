# RETRO-0190: The release gate leaves out only what a change cannot reach, and v6.8's bugs close

> **Date:** 2026-12-27
> **Run:** -
> **Batch:** BG2229, US1484, BG2199, BG2211, BG2225, BG2226, BG2230, BG2231, BG2232, BG2234, BG2235, BG2233, BG2228, BG2152, BG2223

## Keep

- Comparing the shortened release gate with the full one in throwaway Python, vitest and jest projects, story by story. It found misses that reading the code had not, and it is what the claim of missing nothing rests on.
- Trying the gate on three real TypeScript projects before the close. The throwaway projects all saved time and the real ones saved none (BG2246), so without this the goal would have been called met.
- Having each last review check the author's repair against its own cases. BG2209's reviewer drove 11,895 runs and found the one field left.

## Stop

- Building a gate against test projects written for it alone. Their `Verify:` lines were in the form the code expected, and the real projects' lines were not.
- Closing a finding one field at a time. BG2209 was rejected three times for the same fault on another field of the run state. The list of fields each verb reads should have come first.
- Taking a cost from the meter a day after the work without checking how far back the transcript goes.

## Try

- Before a repair of an "every path" criterion is briefed, list what the command reads and writes, in order, and drive each entry.
- Start a gate or performance unit with a reading on a real project, and make that reading one of its criteria.

## What this run's record covers

- **The goal is judged partial.** The gate leaves out only what a change cannot reach: the misses found in review were repaired, and none remains in any case tried, by the last reviews or against the full gate. It saves time in ordinary Python projects and in TypeScript projects whose `Verify:` lines name a test file. In the three real TypeScript projects tried it left out none of 824 stories, because of how their lines are written (BG2246). Of v6.8's bugs taken into the run, BG2209 stays open, and BG2224 and BG2227 were left for run 3, which should remove the code they mend.
- **The last round.** Six units had used their reviews. Darren Benson allowed one more for each (D0766 to D0773). BG2228, BG2152, BG2211, BG2223 and BG2233 were approved. BG2209 was rejected and is carried as BG2247; its landed repair is still better than what it replaced.
- **For run 2.** Start with BG2246 and BG2236 (D0764). BG2247's repair is one line and one more test case, and its page gives both.

## Cost

- **Scope:** 15 units, 30 points. Dollars are list prices, and count this session and its subagents once.
- **The report's figure is too low.** The transcript lost its records from before 05:07Z on 2026-12-26 (BG2236, third cause). The meter had read $72.75 at 05:57Z that day, and the work since is added to that. The sum is kept in the spend corrections ledger beside the report.
- **Cause:** about four fifths of the metered dollars are subagents, and BG2228 and BG2152, the gate, took most of the rounds.
- **Budget:** $83.13 was set at the plan. The last round was extra, allowed at about $10 to $15 more.

## Known issues carried

| id | ruling | ruled by | date |
| --- | --- | --- | --- |
| BG2209 | not-stop-ship | Claude (orchestrator) | 2026-12-27 |
| BG2224 | not-stop-ship | Claude (orchestrator) | 2026-12-27 |
| BG2227 | not-stop-ship | Claude (orchestrator) | 2026-12-27 |
| BG2236 | deferred | Claude (orchestrator) | 2026-12-27 |
| BG2237 | not-stop-ship | Claude (orchestrator) | 2026-12-27 |
| BG2238 | not-stop-ship | Claude (orchestrator) | 2026-12-27 |
| BG2240 | not-stop-ship | Claude (orchestrator) | 2026-12-27 |
| BG2242 | not-stop-ship | Claude (orchestrator) | 2026-12-27 |
| BG2244 | not-stop-ship | Claude (orchestrator) | 2026-12-27 |
| BG2246 | deferred | Claude (orchestrator) | 2026-12-27 |
| BG2247 | not-stop-ship | Claude (orchestrator) | 2026-12-27 |
