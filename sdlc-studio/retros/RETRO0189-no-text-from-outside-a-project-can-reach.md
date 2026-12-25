# RETRO-0189: No text from outside a project can reach a briefed agent as an instruction, however it was copied or reworded

> **Date:** 2026-12-25
> **Run:** RUN-01MAHA74
> **Batch:** BG2139, BG2175, BG2133, BG2155, BG2196, BG2142, BG2189, BG2153, BG2197, BG2193, BG2194, BG2195, BG2198, BG2201, BG2202, BG2203, BG2204, BG2205, BG2206, BG2207, BG2208, BG2210, BG2212, BG2214, BG2215, BG2216, BG2217, BG2219, BG2220, BG2221, BG2222, BG2166, BG2183, BG2213, BG2218, BG2167

## Keep

- Deciding by source, once a promise is absolute. Seven review rounds went into telling a copy by its words, and each found another way to write one. Fencing all of a project's text needed no rule about wording, and it removed more code and page text than it added.
- One test that names no wording: change everything the project says, and require every line outside a fence to stay the same. Given fuller text to read, it found a leak nobody had listed, a persona's name in the panel lines.
- Planting a fault in every section a brief prints. Three of the first 28 went unseen, each because the fixture gave that section nothing to say.
- Rehearsing the full release gate on a throwaway commit while a decision was awaited. It found three red criteria that no commit or push gate runs, and one of them led to a search that made the suite slow.

## Stop

- Reading "suite: all" as every test. `tools/run-suite.sh all` stops at the first red suite, so the tools suite never ran on the first try and three failures were found an hour later.
- Having a repair reviewed on a base that lacks the commit it leans on. BG2211's last round was rejected for lines that were in BG2142's repair and not in the commit the reviewer was given, and no round was left to put it right.
- Writing two checks under one criterion on a page whose commit gate does not read it. The push gate refused it half an hour later.

## Try

- Give a fixture a premise check: before a test says a section is safe, assert that the section printed the planted words at all.
- Run the release gate's verify lane on the changed criteria before the cut, so that a criterion made out of date by the run's own work is found in minutes.

## What this run's record covers

- **The units.** The run was planned for BG2142 and BG2139, and four more joined its batch as it went. Thirty others were fixed beside it, each with its own independent review, and were added to the batch at the close so that one signed report covers all that was delivered. Their forecasts were therefore made after the work and say nothing about the estimator.
- **BG2200.** It carries the findings of BG2142's second rejection and is closed on the same commits. It is left out of the batch so that its five points are not counted twice.
- **BG2142's reviews.** It did not pass first time. QA rejected three rounds and engineering four before both approved it on 2026-12-25, in a last round that Darren Benson allowed (D0756, D0760). The ledger holds engineering's verdicts and QA's last; QA's others are word for word on BG2200's page.
- **The goal's two limits.** The tool knows outside text by its stamp. Text pasted in with no stamp is read as the project's own words. A stamp cleared before it was ever committed is known only to the copy of the project that saw it, so another clone does not fence that text.
- **What stays open.** BG2209 was rejected twice. BG2211 was rejected in its last round for lines that are in BG2142's repair and were not in the commit its reviewer was given. Both are Low and wait for v6.9.
- **Repairs to tests alone.** BG2191, BG2192, BG2201, BG2207 and BG2213 changed tests and no shipped code. No limit was raised and no test was skipped or removed.
- **The five-leg review.** RV0034 stands for this release and predates this run. Each fix since had its own independent review, and the release gate runs on the exact commit to be tagged.

## Cost

- **Scope:** 36 units. The dollars are list prices, and the exact figure is in this run's report.
- **Cause:** most of it is subagents, and most of those were reviewers and builders of the external text fence, which took five rounds. The security fault (BG2203) took three.
- **Points:** the small fixes each paid for a review, planted faults and a commit gate of 8 to 25 minutes, whatever their size.

## Known issues carried

| id | ruling | ruled by | date |
| --- | --- | --- | --- |
| BG2152 | not-stop-ship | Claude (orchestrator) | 2026-12-25 |
| BG2199 | not-stop-ship | Claude (orchestrator) | 2026-12-25 |
| BG2209 | not-stop-ship | Claude (orchestrator) | 2026-12-25 |
| BG2211 | not-stop-ship | Claude (orchestrator) | 2026-12-25 |
| BG2223 | not-stop-ship | Claude (orchestrator) | 2026-12-25 |
| BG2224 | not-stop-ship | Claude (orchestrator) | 2026-12-25 |
| BG2225 | not-stop-ship | Claude (orchestrator) | 2026-12-25 |
| BG2226 | not-stop-ship | Claude (orchestrator) | 2026-12-25 |
| BG2227 | not-stop-ship | Claude (orchestrator) | 2026-12-25 |
