# RETRO-0186: Small fixes take a short path, outside text reaches agents as data, reviews state their model

> **Date:** 2026-12-22
> **Run:** RUN-01MAE0K0
> **Batch:** BG2120, BG2118, BG2122, US1467, BG2124, US1474, US1475, US1242, US1421, US1047, US1051, US1393, US1218, BG2125, BG2126, BG2127, BG2128, BG2129, BG2130, BG2131, BG2135, US1048, BG2136, BG2137, BG2138, BG2121, US1050

## Keep

- Pairing each capped unit's re-review with the review of the bug that fixed it, by the same reviewer: one reading of the code answered both.
- Reviewers who run the case on the path beside the repair: they caught two regressions that the authors' tests and the whole selected suite passed, a `Delivers` list joined by a middle dot (BG2129) and a stale small-change base (BG2136).
- Building the price rows in their own lane while the main landing ran, so the wait was used.

## Stop

- Rewording a doc sentence without searching the tests for it: `test_small_change_runbook` pinned the line, and the refused landing cost 13 minutes.
- Giving parallel reviewers one scratch directory with no private names: five wrote the same `mut.py` within half a minute, and the approving reviewers had to run their mutants again.
- Taking a high-risk unit to the review cap with one seat still owed: the cap then refuses the second seat, so four approved units (US1219, US1240, US1241, BG2108) could not finish in this run.

## Try

- [LC-039] Before changing a sentence in a reference page, help page or changelog fragment, search the tests for its words. Run every test module that quotes it before landing.
- [LC-005] When a repair changes how a field or a base is read, test every form the old code read, not only the form the finding names. List the old code's forms in the hand-in.
- Hand off and resume in a fresh session at each batch of reviews: the main thread averaged over 200,000 tokens of context a call.

## Known issues carried

| id | ruling | ruled by | date |
| --- | --- | --- | --- |
| BG2108 | deferred | Claude (orchestrator) | 2026-12-22 |
| BG2132 | deferred | Claude (orchestrator) | 2026-12-22 |
| BG2133 | deferred | Claude (orchestrator) | 2026-12-22 |
| BG2134 | deferred | Claude (orchestrator) | 2026-12-22 |
| BG2139 | deferred | Claude (orchestrator) | 2026-12-22 |
| BG2140 | deferred | Claude (orchestrator) | 2026-12-22 |
| BG2141 | deferred | Claude (orchestrator) | 2026-12-22 |
