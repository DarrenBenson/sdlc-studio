# RETRO-0191: Sprint steps finish by command and a run's cost counts every session, but three units stay open

> **Date:** 2026-12-28
> **Run:** -
> **Batch:** US1376, US1377, US1378, US1380, US1381, US1382, US1383, US1384, US1385, US1387, US1388, US1389, US1390, US1400, US1401, US1402, US1416, US1417, US1418, US1419, US1255, BG2236, BG2246, BG2247, BG2248

## Keep

- Giving a reviewer the class to attack and real runners to attack it with. Real vitest, jest and pytest found the false greens in BG2246 and BG2252; the stubs in the units' own tests agreed with the code each time.
- Running the staged tree's selected tests on the gate host before a commit is tried. It found a race in `drive` (a file missed while another process renamed it) that no test here had shown.
- Putting every third-review request on one card. Six answers came back at once, and the reviews for them ran together.

## Stop

- Guessing where a unit's work is from the files it declares. US1386 was rejected three times, each time for a worktree that looked like the unit's and was not.
- Writing an "in every case" criterion without its limits. BG2252's first criterion covered whatever can fail a run, so each review found one more way, and the last two were older than the unit.
- Answering a small rule with a large reader. US1418's second repair was a 200-line reader of shell lines; the rule that passed is about 50 lines and lets by what it cannot follow.

## Try

- Write the table of cases (whose work, where it is, which state) as the first test of a unit that decides between worktrees, rows or sessions, and have the first review judge the table.
- After a second REJECT, compare leaving the unit out with a third repair before the repair is written, and keep its code separable so that it can be taken out.

## What this run's record covers

- **The goal is judged partial.** It had three parts.
  - "Shipped commands finish every sprint step": not fully. `drive step` and the lane commands now carry a run through dependencies, timeouts, carried units, manual criteria and the paperwork commit. Two steps are still open: a REJECT recorded by hand (US1379, BG2263), and `lane return` of a lane that has not landed (US1386, BG2262). Their code was taken out because it was a regression.
  - "A run's cost counts the right sessions once": met. A run's cost is read over every session its stamps name, and says when it is only a floor (BG2236, US1390). This run's own reading is such a floor.
  - "TypeScript release gates run faster": met by sharing runs, not by skipping stories. In one real TypeScript project, one shared run of 28 seconds answers 548 of its 617 name-only lines; ten such lines took 61 seconds alone and 7 seconds shared. The changed-only gate still leaves out no story in any of the three real projects tried.
- **Shorter briefs are not claimed.** US1255 lets a lesson class name its files, so that a brief prints only the classes that apply. No class here names any yet, and a brief on this repository is 97 characters longer than before.
- **A false green is left (BG2264).** A pytest worker that fails after its session ends, or by `shouldfail` or `shouldstop` under pytest-xdist 3.5 or older, still reads as a pass in a batched run. It is older than this run, and the page says so.
- **The last round.** Six units had used their reviews. Darren Benson allowed one more for each (D0776 to D0781). US1384, US1390 and US1418 were approved. US1379, US1386 and BG2252 were rejected and are carried as BG2263, BG2262 and BG2264.
- **For run 3.** Start with BG2262, BG2263 and BG2264: each is Medium, so each holds the tag. BG2264's reviewer tried a repair of a few lines, and the verdict describes it.

## Cost

- **Scope:** 28 units built, 80 points; 25 units and 74 points delivered. Dollars are list prices, and count this session and its subagents once.
- **The report's figure is too low.** The session was restored at 08:13Z on 2026-12-28 without records the meter had already counted. The meter had read $89.32 at about 03:50Z that day, and the work since is added to that in the spend corrections ledger beside the report.
- **Cause:** about four fifths of the dollars are subagents. Thirteen units were rejected at their first review, and six of them needed a third.
- **Budget:** $150 was forecast at the plan. The last round was extra, allowed at about $10.

## Known issues carried

| id | ruling | ruled by | date |
| --- | --- | --- | --- |
| BG2262 | deferred | Claude (orchestrator) | 2026-12-28 |
| BG2263 | deferred | Claude (orchestrator) | 2026-12-28 |
| BG2264 | deferred | Claude (orchestrator) | 2026-12-28 |
| BG2253 | not-stop-ship | Claude (orchestrator) | 2026-12-28 |
| BG2254 | not-stop-ship | Claude (orchestrator) | 2026-12-28 |
| BG2255 | not-stop-ship | Claude (orchestrator) | 2026-12-28 |
| BG2256 | not-stop-ship | Claude (orchestrator) | 2026-12-28 |
| BG2257 | not-stop-ship | Claude (orchestrator) | 2026-12-28 |
| BG2258 | not-stop-ship | Claude (orchestrator) | 2026-12-28 |
| CR0802 | not-stop-ship | Claude (orchestrator) | 2026-12-28 |
