# Sprint Report: RUN-01MAE0K0

READY TO SIGN

## Goal

Small fixes take a short reviewed path, outside text reaches agents only as data, and reviews state their model

**Verdict: Judged partial** - The small-change path runs end to end (US1047 to US1051), a unit's own outside text is fenced and refused unnamed (US1391 to US1393), and the report states each reviewer model family (US1242). The three goal seats judged it partial: another external unit's text reaches a brief through FILE HISTORY (BG2142), a small fix can close over code changed after its approval (BG2143), and most of this run's reviews record no model (BG2144). US1219, US1240, US1241 and BG2108 still owe a second approval. US1241 AC4's wording is the coordinator's provisional pick, not Darren's ruling

**Cost:** $90.87, $1.38 per point (price-table dollars, complete); previous signed run RUN-01MABYM7: $69.09, $1.69 per point (price-table dollars, complete)

> **Run:** 2026-12-22T04:29:47Z to 2026-12-22T10:34:24Z (6.1h)
> **Verified on:** 557ac098df12dbcf59e460be5a9a860ca5c52f0e   **Fingerprint:** 5409678a16479860

## Estimates

How far the plan's forecast was from what the run took. Points are compared over the
delivered units; minutes over the units' own measured minutes, summed over the units that also
carry a forecast; tokens over the whole run. The run's wall-clock span stands on its own
line with no ratio. Ratio is actual over forecast.

| Measure | Forecast | Actual | Ratio | Over |
| --- | --- | --- | --- | --- |
| Points | 71 | 66 | 0.93x | 30 of 30 delivered unit(s) |
| Minutes | 2031.2 | 2631.8 | 1.3x | measured active minutes (spans or agent minutes) against their forecast, over the 22 of 30 unit(s) planned or added and not dropped that carry both |
| Wall-clock span | 710.0 | 364.6 | 0.51x | the run's minutes, start to end, so waiting counts; never compared with the Minutes row's active work; forecast: the plan's points over points per elapsed hour (measured: median points per elapsed hour of RPT0067, RPT0068, RPT0069, RPT0070, RPT0071), never the active-minutes forecast, which the Minutes row compares; forecasts are descriptive: each is the plan's points times a rate measured from earlier runs, and no ratio refuses or warns |
| Dollar cost | not forecast: not priced: model claude-opus-5-6 is not in the price table (add it under pricing.models) | $90.87 | no ratio | estimated US dollars: each model's own components in the Priced (comparison unit) row times that model's list prices; price table effective 2026-12-22; covers 100.0% of the priced tokens |
| Dollars per point | not forecast: not priced: model claude-opus-5-6 is not in the price table (add it under pricing.models) | $1.38 | no ratio | the Dollar cost row over the 66 point(s) of the 30 delivered unit(s); price table effective 2026-12-22 |
| Priced (comparison unit) | 48,424,059 | 41,259,008 | 0.85x | priced input-equivalent tokens, a fixed-weight comparison unit, not the run's cost, each component times its weight: input + output + cache write 11,351,437 (input 3,166 x1, output 1,433,291 x5, cache write 5m 8,991,098 x1.25, cache write 1h 923,882 x2, cache read 210,027,501 x0.1); the sum is the Tokens row; read from the main thread and every subagent transcript, once per message; forecast: the plan's points times its priced per point rate (measured: median priced per point of RETRO0181, RETRO0182, RETRO0183, RETRO0184, RETRO0185) |
| Tokens | 14,581,696 | 11,351,437 | 0.78x | the whole run: forecast over 30 of 30 unit(s) planned or added and not dropped; actual is the run meter, which reads the main thread and every subagent transcript, so the subagents are already in the reading and the 8 delegated total(s) supplied are not added |
| Priced per point | 682,029 | 625,136 | 0.92x | the Priced (comparison unit) row over the 66 point(s) of the 30 delivered unit(s), in priced input-equivalent tokens per point; forecast: the plan's points times its priced per point rate (measured: median priced per point of RETRO0181, RETRO0182, RETRO0183, RETRO0184, RETRO0185) |

Each cell names its source. A figure labelled agent minutes or agent tokens sums the agent
totals tagged to that unit; an unlabelled one is measured over the unit's own open span. The
actual on the Minutes row above sums these minutes over the units that also carry a forecast;
spans of units open at the same time overlap, so that sum can exceed the wall-clock span.

| Unit | Dollars | Forecast minutes | Minutes | Forecast tokens | Tokens | Priced |
| --- | --- | --- | --- | --- | --- | --- |
| BG2120 | $0.5520 estimated | 67.7 | 3.7 agent minutes | 410,752 | 102,092 agent tokens | 355,214 priced |
| BG2118 | NOT MEASURED - no agent returned for it was priced from its own transcript | 67.7 | 17.5 | 410,752 | 1,405,344 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG2118 --agent A` |
| BG2121 | NOT MEASURED - no agent returned for it was priced from its own transcript | 67.7 | 283.5 | 410,752 | NOT MEASURED - not recorded on its In Progress span | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG2121 --agent A` |
| BG2122 | NOT MEASURED - no agent returned for it was priced from its own transcript | 33.9 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG2122 --delegated-minutes M` | 205,376 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG2122 --delegated-minutes M` | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG2122 --agent A` |
| US1467 | NOT MEASURED - no agent returned for it was priced from its own transcript | 67.7 | 107.6 | 410,752 | 5,670,819 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units US1467 --agent A` |
| BG2124 | NOT MEASURED - no agent returned for it was priced from its own transcript | 33.9 | 22.0 | 205,376 | 1,715,246 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG2124 --agent A` |
| US1474 | NOT MEASURED - no agent returned for it was priced from its own transcript | 67.7 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit US1474 --delegated-minutes M` | 410,752 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit US1474 --delegated-minutes M` | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units US1474 --agent A` |
| US1475 | NOT MEASURED - no agent returned for it was priced from its own transcript | 101.6 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit US1475 --delegated-minutes M` | 616,128 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit US1475 --delegated-minutes M` | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units US1475 --agent A` |
| US1242 | $2.64 estimated | 169.2 | 85.1 agent minutes | 1,026,880 | 444,103 agent tokens | 1,855,580 priced |
| US1421 | $0.7431 estimated | 33.9 | 4.8 agent minutes | 205,376 | 121,112 agent tokens | 505,544 priced |
| US1047 | NOT MEASURED - no agent returned for it was priced from its own transcript | 101.6 | 101.1 | 616,128 | 5,194,645 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units US1047 --agent A` |
| US1048 | NOT MEASURED - no agent returned for it was priced from its own transcript | 169.2 | 266.3 | 1,026,880 | NOT MEASURED - not recorded on its In Progress span | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units US1048 --agent A` |
| US1049 | NOT MEASURED - no agent returned for it was priced from its own transcript | 101.6 | 296.2 | 616,128 | NOT MEASURED - not recorded on its In Progress span | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units US1049 --agent A` |
| US1050 | NOT MEASURED - no agent returned for it was priced from its own transcript | 169.2 | 290.2 | 1,026,880 | NOT MEASURED - not recorded on its In Progress span | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units US1050 --agent A` |
| US1051 | $2.68 estimated | 169.2 | 33.7 agent minutes | 1,026,880 | 543,545 agent tokens | 1,806,509 priced |
| US1393 | NOT MEASURED - no agent returned for it was priced from its own transcript | 67.7 | 104.9 | 410,752 | 5,550,008 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units US1393 --agent A` |
| US1392 | NOT MEASURED - no agent returned for it was priced from its own transcript | 101.6 | 325.7 | 616,128 | NOT MEASURED - not recorded on its In Progress span | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units US1392 --agent A` |
| US1391 | NOT MEASURED - no agent returned for it was priced from its own transcript | 169.2 | 298.5 | 1,026,880 | NOT MEASURED - not recorded on its In Progress span | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units US1391 --agent A` |
| US1218 | NOT MEASURED - no agent returned for it was priced from its own transcript | 101.6 | 121.8 | 616,128 | 6,082,021 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units US1218 --agent A` |
| BG2125 | NOT MEASURED - no agent returned for it was priced from its own transcript | 169.2 | 67.2 | 1,026,880 | 3,379,171 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG2125 --agent A` |
| BG2126 | NOT MEASURED - no agent returned for it was priced from its own transcript | 67.7 | 67.3 | 410,752 | 3,372,777 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG2126 --agent A` |
| BG2127 | $0.8778 estimated | 33.9 | 39.0 agent minutes | 205,376 | 173,180 agent tokens | 556,874 priced |
| BG2128 | $0.5665 estimated | 33.9 | 31.8 agent minutes | 205,376 | 124,268 agent tokens | 349,280 priced |
| BG2129 | NOT MEASURED - no agent returned for it was priced from its own transcript | 33.9 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG2129 --delegated-minutes M` | 205,376 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG2129 --delegated-minutes M` | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG2129 --agent A` |
| BG2130 | $0.5230 estimated | 33.9 | 32.1 agent minutes | 205,376 | 128,463 agent tokens | 299,531 priced |
| BG2131 | NOT MEASURED - no agent returned for it was priced from its own transcript | 33.9 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG2131 --delegated-minutes M` | 205,376 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG2131 --delegated-minutes M` | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG2131 --agent A` |
| BG2135 | $0.5444 estimated | 33.9 | 31.7 agent minutes | 205,376 | 121,371 agent tokens | 334,368 priced |
| BG2136 | NOT MEASURED - no agent returned for it was priced from its own transcript | 33.9 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG2136 --delegated-minutes M` | 205,376 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG2136 --delegated-minutes M` | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG2136 --agent A` |
| BG2137 | NOT MEASURED - no agent returned for it was priced from its own transcript | 33.9 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG2137 --delegated-minutes M` | 205,376 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG2137 --delegated-minutes M` | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG2137 --agent A` |
| BG2138 | NOT MEASURED - no agent returned for it was priced from its own transcript | 33.9 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG2138 --delegated-minutes M` | 205,376 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG2138 --delegated-minutes M` | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG2138 --agent A` |

## Delivered to plan

| Measure | Units | Points |
| --- | --- | --- |
| Planned | 23 | 68 |
| Delivered of the plan | 19 | 55 |
| Added mid-run and delivered | 11 of 11 added | 16 |
| Dropped | 4 | 13 |
| Carried undelivered | 0 | 0 |

Points here are the sizes the plan recorded: a unit resized since keeps its planned size and
shows its current size below, and an added unit is sized when it is added. Added units are work
outside the plan and are never counted as delivering it. Points delivered at their current
size, plan and added together: 66.

| Unit | Planned points | Points | Outcome | Review rounds |
| --- | --- | --- | --- | --- |
| BG2120 | 2 | 2 | delivered | 1 |
| BG2108 | 2 | 2 | dropped - High-risk unit: its rejecting seat approved, but the product seat's round is past review.max_rounds in this run, so its second approval is a named run 5 item | 3 |
| BG2118 | 2 | 2 | delivered | 2 |
| BG2121 | 2 | 2 | delivered | 3 |
| BG2122 | 1 | 1 | delivered | 2 |
| US1467 | 2 | 2 | delivered | 2 |
| BG2124 | 1 | 1 | delivered | 1 |
| US1474 | 2 | 2 | delivered | 1 |
| US1475 | 3 | 3 | delivered | 1 |
| US1240 | 5 | 5 | dropped - High-risk unit: its rejecting seat approved, but the product seat's round is past review.max_rounds in this run, so its second approval is a named run 5 item | 5 |
| US1241 | 3 | 3 | dropped - High-risk unit: its rejecting seat approved, but the product seat's round is past review.max_rounds in this run, so its second approval is a named run 5 item | 5 |
| US1242 | 5 | 5 | delivered | 1 |
| US1421 | 1 | 1 | delivered | 1 |
| US1047 | 3 | 3 | delivered | 2 |
| US1048 | 5 | 5 | delivered | 3 |
| US1049 | 3 | 3 | delivered | 3 |
| US1050 | 5 | 5 | delivered | 3 |
| US1051 | 5 | 5 | delivered | 1 |
| US1393 | 2 | 2 | delivered | 1 |
| US1392 | 3 | 3 | delivered | 3 |
| US1391 | 5 | 5 | delivered | 3 |
| US1218 | 3 | 3 | delivered | 2 |
| US1219 | 3 | 3 | dropped - High-risk unit: its rejecting seat approved, but the qa seat's round is past review.max_rounds in this run, so its second approval is a named run 5 item | 5 |
| BG2125 | 5 | 1 | added - US1048's last review finding, a small fix the run can close; delivered | 1 |
| BG2126 | 2 | 1 | added - BG2108's last review finding, a small fix the run can close; delivered | 2 |
| BG2127 | 1 | 1 | added - carries the last findings of a unit rejected at the review cap; a small fix; delivered | 1 |
| BG2128 | 1 | 1 | added - carries the last findings of a unit rejected at the review cap; a small fix; delivered | 1 |
| BG2129 | 1 | 1 | added - carries the last findings of a unit rejected at the review cap; a small fix; delivered | 2 |
| BG2130 | 1 | 1 | added - carries the last findings of a unit rejected at the review cap; a small fix; delivered | 1 |
| BG2131 | 1 | 1 | added - carries the last findings of a unit rejected at the review cap; a small fix; delivered | 1 |
| BG2135 | 1 | 1 | added - The run's own spend is on claude-opus-5-6, which the shipped price table does not list, so the cost per point the run is held to cannot be read until it is priced; delivered | 1 |
| BG2136 | 1 | 1 | added - regression US1049's repair left on main: repaired before the push; delivered | 1 |
| BG2137 | 1 | 1 | added - US1050's last review finding, repaired in the same landing as BG2136; delivered | 1 |
| BG2138 | 1 | 1 | added - US1391's last review finding, repaired in the same landing as BG2136; delivered | 1 |

## Known issues handed over

3 open finding(s) raised in the run, 24 close gap(s), 0 carried unit(s); 24 handed to the next run, 3 Low left in the backlog for the next planned sweep. Filed bugs by origin: regression 5, gap 6, pre-existing 2, unrecorded 0.

### For the next run

| Issue | Priority | Detail |
| --- | --- | --- |
| cache-read | close gap | RETRO0186: builder's cache-read share 37.8% is 13.0 points below its mean 50.8% over 5 signed page(s) (RPT0057, RPT0058, RPT0061, RPT0069, RPT0071), more than 10. The retro names builder under `## Cost` |
| cache-read | close gap | RETRO0186: other's cache-read share 28.1% is 12.1 points below its mean 40.2% over 5 signed page(s) (RPT0066, RPT0068, RPT0069, RPT0070, RPT0071), more than 10. The retro names other under `## Cost` |
| unpriced | close gap | BG2118: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG2118 --agent A` |
| unpriced | close gap | BG2121: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG2121 --agent A` |
| unpriced | close gap | BG2122: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG2122 --agent A` |
| unpriced | close gap | US1467: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units US1467 --agent A` |
| unpriced | close gap | BG2124: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG2124 --agent A` |
| unpriced | close gap | US1474: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units US1474 --agent A` |
| unpriced | close gap | US1475: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units US1475 --agent A` |
| unpriced | close gap | US1047: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units US1047 --agent A` |
| unpriced | close gap | US1048: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units US1048 --agent A` |
| unpriced | close gap | US1049: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units US1049 --agent A` |
| unpriced | close gap | US1050: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units US1050 --agent A` |
| unpriced | close gap | US1393: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units US1393 --agent A` |
| unpriced | close gap | US1392: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units US1392 --agent A` |
| unpriced | close gap | US1391: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units US1391 --agent A` |
| unpriced | close gap | US1218: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units US1218 --agent A` |
| unpriced | close gap | BG2125: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG2125 --agent A` |
| unpriced | close gap | BG2126: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG2126 --agent A` |
| unpriced | close gap | BG2129: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG2129 --agent A` |
| unpriced | close gap | BG2131: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG2131 --agent A` |
| unpriced | close gap | BG2136: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG2136 --agent A` |
| unpriced | close gap | BG2137: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG2137 --agent A` |
| unpriced | close gap | BG2138: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG2138 --agent A` |

### Low, left in the backlog for the next planned sweep

| Issue | Priority | Detail |
| --- | --- | --- |
| BG2132 | Low | `test_carried_reviewer_id` fails when `test_sprint` runs before it in the same worker - deferred, ruled by Claude (orchestrator) |
| BG2133 | Low | An epic closed after its story took the small-change path is reported as owing a sprint close - deferred, ruled by Claude (orchestrator) |
| BG2134 | Low | A decorated external stamp such as external (github #12) reads as not external - deferred, ruled by Claude (orchestrator) |

## Sign-off

| Signed by | Date | Fingerprint signed |
| --- | --- | --- |
| Darren Benson (entered under delegation, authorised by decision D0743) | 2026-12-22T10:55:34Z | 5409678a16479860 |

Signing records the principal, the date and this report's fingerprint against RUN-01MAE0K0.

## Appendix

### Goal judgement

What the close judged against the sprint goal: the goal panel's verdict, each open defect ruled
blocking with its reason, the count of blocking and leavable defects, and the caller-check. The
close refuses on none of them; they are here for the signer to weigh.

| Item | Ruling | Detail |
| --- | --- | --- |
| sprint goal | goal panel | partial over 3 clause(s), 3 seat(s), no seat matched the author; partial: Small fixes take a short reviewed path; partial: outside text reaches agents only as data; partial: reviews state their model |
| BG2142 | would block a release | priority medium - a release cannot carry it, whatever the clause reasoning says |
| BG2143 | would block a release | priority medium - a release cannot carry it, whatever the clause reasoning says |
| open defects | defects vs goal | 2 BLOCKING, 9 leavable |
| batch | caller-check | 30 unit(s) of 30 ship a mechanism with no named caller |

### Tokens by model

| Model | Tokens |
| --- | --- |
| mixed | 11,351,437 |

Total 11,351,437, of which delegated 1,758,134. Coverage: 2 session(s);
read from stamps, with the opening reading taken from the legacy session_token_baseline this run predates the open stamp.

Harnesses the meter read: claude.

**Effort.** The reasoning effort each unit's agents were dispatched at, as the plan this run was
opened from stamped it: builder inherit (23 units); reviewer inherit (23 units).

**Prices.** Each model the Dollar cost row priced, at the prices this page was filed with (its
own price table), in US dollars per million tokens, beside that model's dollars.

| Model | Input | Output | Cache write 5m | Cache write 1h | Cache read | Effective | Source | Dollars |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| claude-haiku-5-5 | $0.10 | $0.50 | $0.125 | $0.20 | $0.01 | 2026-11-06 | <https://platform.claude.com/docs/en/about-claude/pricing> (Model pricing table, read 2026-11-06) | $0.0125 |
| claude-opus-5-6 | $4.00 | $20.00 | $5.00 | $8.00 | $0.20 | 2026-12-22 | <https://platform.claude.com/docs/en/about-claude/pricing> (Model pricing table, read 2026-12-22) | $59.17 |
| claude-sonnet-5-5 | $2.00 | $10.00 | $2.50 | $4.00 | $0.10 | 2026-11-06 | <https://platform.claude.com/docs/en/about-claude/pricing> (Model pricing table, read 2026-11-06) | $24.93 |
| claude-sonnet-5-6 | $2.00 | $10.00 | $2.50 | $4.00 | $0.10 | 2026-12-22 | <https://platform.claude.com/docs/en/about-claude/pricing> (Model pricing table, read 2026-12-22) | $6.76 |

**Cost by role.** The session's spend by role, each cell as `sprint cost --anatomy` prints it,
from af87cb51-db89-5026-b044-7ac49a6cf5bb, 10 subagent transcript(s); total agents 11, calls 270, priced 7,608,343; $15.61 in dollars, no unpriced model's tokens excluded. Priced in input-equivalent tokens; split is each
part's share of the role's weighted comparison figure; context is input + cache write + cache read per call.

| Role | Agents | Calls | Priced tokens | Share | Cache read | Cache write | Output | First context | Avg context |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| orchestrator | 1 | 100 | 3,419,752 | 44.9% | 70.8% | 19.5% | 9.8% | 47,896 | 245,398 |
| builder | 4 | 92 | 2,049,281 | 26.9% | 37.8% | 38.0% | 24.2% | 30,631 | 90,867 |
| reviewer | 0 | 0 | 0 | 0.0% | not available | not available | not available | not available | not available |
| repair | 0 | 0 | 0 | 0.0% | not available | not available | not available | not available | not available |
| other | 6 | 78 | 2,139,309 | 28.1% | 28.1% | 50.0% | 21.9% | 21,745 | 88,030 |

**Spend by role and model.** orchestrator on claude-opus-5-6: 24,606,473 tokens, $8.84; builder on claude-sonnet-5-6: 8,458,999 tokens, $3.32; other on claude-haiku-5-5: 182,576 tokens, $0.01; other on claude-sonnet-5-6: 6,777,471 tokens, $3.44.

**Cache-read trend.** Each role's cache-read share in this run, as the Cost by role table states
it, beside its mean over the 5 most recent pages signed before this page was generated that state the role's share, the run's own pages left out. The change is in percentage points; a role no earlier
page measures reads not available, never 0.

| Role | This run | Earlier mean | Change | Runs averaged | Pages averaged |
| --- | --- | --- | --- | --- | --- |
| orchestrator | 70.8% | 73.0% | -2.2 points | 5 | RPT0066, RPT0068, RPT0069, RPT0070, RPT0071 |
| builder | 37.8% | 50.8% | -13.0 points | 5 | RPT0057, RPT0058, RPT0061, RPT0069, RPT0071 |
| reviewer | not available | 41.0% | not available - this run's closing reading states no cache-read share for this role | 5 | RPT0047, RPT0049, RPT0050, RPT0051, RPT0052 |
| repair | not available | 47.2% | not available - this run's closing reading states no cache-read share for this role | 5 | RPT0048, RPT0050, RPT0052, RPT0061, RPT0071 |
| other | 28.1% | 40.2% | -12.1 points | 5 | RPT0066, RPT0068, RPT0069, RPT0070, RPT0071 |

**Cache writes by role.** Each role's cache writes at the run's closing reading, in tokens, split
into growth and re-writes after expiry: growth is a call's cache write within its kind's lifetime of the call before it in its transcript (300 seconds for cache_write_5m, 3,600 seconds for cache_write_1h), and a re-write follows a longer gap and counts the call's whole write, so it overstates by one turn. The re-write share is the role's
re-writes over its cache writes. A role reads not available when any agent in it has a model
call's usage record with no readable timestamp or no message id, and the share of a role that
wrote no cache reads not available, never 0.

| Role | Growth | Re-written after five-minute expiry | Re-written after one-hour expiry | Re-write share |
| --- | --- | --- | --- | --- |
| orchestrator | 332,686 | 0 | 0 | 0.0% |
| builder | 532,254 | 91,053 | 0 | 14.6% |
| reviewer | 0 | 0 | 0 | not available - this role wrote no cache |
| repair | 0 | 0 | 0 | not available - this role wrote no cache |
| other | 532,324 | 323,161 | 0 | 37.8% |

### DORA

| Key | This run | Mapping | Elite band | Derived from |
| --- | --- | --- | --- | --- |
| Deployment frequency | 21 | a push to main IS the deployment in this trunk-based repository: there is no separate deploy step, and CI on that commit is what decides whether the change stood up; with no forge run data a deployment is counted as a commit on main inside the run window | on demand | git history - 21 commit(s) on main inside the run window |
| Lead time for changes | 5h 51m | the span from the run's first commit on main to its last - per-commit lead time is not derived, because the work is committed locally and pushed in batches | under a day | git history - first to last of 21 commit(s) |
| Change failure rate | NOT MEASURED - no forge run data | a push to main IS the deployment in this trunk-based repository: there is no separate deploy step, and CI on that commit is what decides whether the change stood up; the rate is the share of push-triggered CI runs on main that concluded failure or timed out - a cancelled or skipped run is not a failed deployment | 0-15% | no push-triggered CI run is readable for this run window |
| Time to restore | NOT MEASURED - no forge run data | per red streak on main, in creation order, the span from its first failure's conclusion to the conclusion of the first push-triggered run created after it that concluded success, floored at zero; the median over the window's restored streaks, or not restored while the window's last streak is still red | under an hour | no push-triggered CI run is readable for this run window |

### Release change failure rate

NOT MEASURED - no incident recorded: an incident is an issue whose `## Root Cause` section is written, triaged into the escaped bugs it caused; window 2026-09-24 to 2026-12-22 (both days included), 14-day settling period (consulted sdlc-studio/reports/releases.jsonl)

### Calibration

| Rate | Value | Source |
| --- | --- | --- |
| Tokens per point | 205,376 | velocity-record |
| Minutes per point | 33.85 | measured on the newest rows, which name no single model: 5 row(s) newer than RETRO0162 outrank the rows up to it: median of RETRO0163, RETRO0164, RETRO0167, RETRO0169, RETRO0170 |

**Solution review: NOT MEASURED** - no unit in the run took a solution review (consulted sdlc-studio/reviews/solution-reviews.md)

**Review yield.** What the run's review spend bought, over every unit the delivery review judged
in the run. Rounds count verdict rows, one per seat per round, to two places; the Solution review
section splits its units by group to one place. A REJECT naming two kinds of finding counts under
both. A blocking new finding is a `[new]` marked BLOCKING. A [gap] never blocks, so the gap count is
of REJECTs that named one beside a blocking finding. Regressions caught counts each unit once, so a
regression named again after a failed repair does not count twice.

- Read from sdlc-studio/reviews/critic-verdicts.md
- Units the delivery review judged: 34
- Verdict rows per judged unit: 1.97
- REJECTs: 27, of which 9 name a [regression], 22 a [new] marked BLOCKING and 21 a [gap]
- Units whose REJECTs named a [regression]: 7 of 34, 20.6 per hundred judged units
- Bugs the run filed: 13, 0.38 per judged unit; gaps left recorded rather than filed: 111

This run's dollars per point beside the 5 most recent runs signed before this page was generated whose latest such page states a dollars per point, the run's own pages left out. Each earlier figure is shown as its page
filed it, under that run's own meter and price table, and is never re-priced, so part of a
difference can be measurement.

| Run | Report | Signed | Dollars per point | Qualifiers | Basis | Source |
| --- | --- | --- | --- | --- | --- | --- |
| RUN-01MA0PHX | RPT0066 | 2026-12-17 | $0.2907 | price table effective 2026-11-30 | - | sdlc-studio/reports/RPT0066.json |
| RUN-01MA2AYC | RPT0068 | 2026-12-17 | $2.29 | price table effective 2026-11-30 | - | sdlc-studio/reports/RPT0068.json |
| RUN-01MA5K5R | RPT0069 | 2026-12-20 | $2.49 | price table effective 2026-11-30 | - | sdlc-studio/reports/RPT0069.json |
| RUN-01MAAV49 | RPT0070 | 2026-12-21 | $0.8331 | price table effective 2026-11-30 | - | sdlc-studio/reports/RPT0070.json |
| RUN-01MABYM7 | RPT0071 | 2026-12-22 | $1.69 | price table effective 2026-11-30 | - | sdlc-studio/reports/RPT0071.json |
| this run | this page | not signed | $1.38 | price table effective 2026-12-22 | - | this page's Estimates |

**Reviews by model family.** The run's delivery verdict rows by the family of the model that
reviewed, read from each row's `reviewer-model` through the one family table. Reviews are verdict
rows, so the families' reviews sum to 67; rejections upheld are the REJECT rows no
supersession retires as recorded in error; escapes are the later bugs `retro.py seats` charges to
a family's approvals as missed. A row naming no model, or one the table does not list, is counted
as unknown and never as a guessed family, so a harness with one model and no tier map reads unknown
throughout: 59 of 67 verdict row(s) name no model the family table lists and are counted as unknown; no family is guessed.

| Family | Reviews | Rejections upheld | Escapes |
| --- | --- | --- | --- |
| anthropic | 8 | 4 | 0 |
| unknown | 59 | 23 | 0 |

High-risk units reviewed by a different family: 0 of 7. Same family: none.
Family unknown: BG2108, BG2118, US1240, US1241, US1218, US1219, BG2126. Each unit counts once, by its latest delivery verdict.

### Rulings

Persona seats ruled 0 time(s), 0 of them by citing a
precedent; the operator ruled 0 time(s).

### Waivers in force

1 gate(s) were not holding when this page was derived

- **US1467** - Forced-override: --force waived 1 gate(s) on In Progress (2026-12-22): US1467 is Done: moving it back to In Progress would reopen it, which only an explicit ask does

### Lane yield

4 refusal(s) in this run. A refusal is a candidate catch when the next commit changed code or a test from what was refused, paperwork when it changed only artefacts, baselines, indexes or docs, and pending until a commit follows it. The tally is the closing clone's refusal log as the close read it. A measure, not a gate: listing a lane for deletion refuses nothing and
files nothing.

| Lane | Refusals | Candidate catches | Paperwork | Last three runs |
| --- | --- | --- | --- | --- |
| gate | 3 | 1 | 2 | 1 candidate catch(es) over 3 runs |
| links | 0 | 0 | 0 | 1 candidate catch(es) over 3 runs |
| markdown | 0 | 0 | 0 | delete candidate: 2 refusal(s) over 3 runs and no candidate catch |
| message-refs | 0 | 0 | 0 | delete candidate: 1 refusal(s) over 3 runs and no candidate catch |
| repo-writes | 1 | 0 | 1 | delete candidate: 1 refusal(s) over 3 runs and no candidate catch |
| style | 0 | 0 | 0 | delete candidate: 3 refusal(s) over 3 runs and no candidate catch |
| unit-tests | 0 | 0 | 0 | delete candidate: 1 refusal(s) over 3 runs and no candidate catch |

### Lessons

51 lesson class(es) in force at this close.

| Lesson | Class | State | Hits this run | Hits in total |
| --- | --- | --- | --- | --- |
| LC-001 | mutant never applied | graduating (CR0751) | 0 | 6 |
| LC-019 | a push-gate guard the per-commit run skips | graduating (CR0713) | 0 | 3 |
| LC-020 | git and harness state a test leaks | active | 0 | 0 |
| LC-021 | lane paperwork the landing refuses | graduating (CR0740) | 0 | 3 |
| LC-022 | hand-in outside the lane folder | active | 0 | 0 |
| LC-023 | census missed by a narrow commit | active | 0 | 0 |
| LC-024 | second seat past the joint cap | active | 0 | 0 |
| LC-025 | mutant test outside Affects | active | 0 | 0 |
| LC-026 | a builder samples the modules it edits | active | 0 | 0 |
| LC-027 | a self-check recorded out of band | active | 0 | 0 |
| LC-028 | a criterion's premise is probed before it is written | active | 0 | 0 |
| LC-029 | a docs-only repair still mutates its unit's declared tests | active | 0 | 0 |
| LC-030 | a high-risk carry round briefs both seats at once | active | 0 | 0 |
| LC-031 | the paperwork commit stages every file a recorded row cites | active | 0 | 0 |
| LC-032 | a builder adding a timing test runs the census before hand-in | active | 0 | 0 |
| LC-033 | a bug groomed for a lane names its fragment | graduating (CR0791) | 0 | 3 |
| LC-034 | the page moves with the corpus | active | 0 | 0 |
| LC-035 | two seats' parallel REJECTs | active | 0 | 0 |
| LC-036 | rehearse through the gate host | active | 0 | 0 |
| LC-037 | the cut carries its exemption | active | 0 | 0 |
| LC-038 | Verify lines before the brief | active | 0 | 0 |
| LC-039 | rehearse the commit's own selection | active | 1 | 1 |
| LC-040 | commit a REJECT row before its light re-review | active | 0 | 0 |
| LC-041 | accept every Medium before the cut writes its notes | active | 0 | 0 |
| LC-042 | re-read the red run before the push | active | 0 | 0 |
| LC-043 | carry frictions as one change request | active | 0 | 0 |
| LC-044 | price a handed-over run per session | active | 0 | 0 |
| LC-045 | search by claim before scoping a notes fix | active | 0 | 0 |
| LC-046 | judge the bar after the move | active | 0 | 0 |
| LC-047 | price a long run by its sessions | active | 0 | 0 |
| LC-048 | count a derived record against its source | active | 0 | 0 |
| LC-049 | check the hand-in shape before the prewarm | active | 0 | 0 |
| LC-050 | a whole-goal seat answer needs a ruling | active | 0 | 0 |
| LC-051 | a spec claim pins its own row | graduating (CR0784) | 0 | 4 |
| LC-052 | a diff parser reads hunk structure | active | 0 | 0 |
| LC-053 | measure a timing diagnosis on a clean and a dirty tree | active | 0 | 0 |
| LC-054 | a reviewer judges in its own worktree | active | 0 | 0 |
| LC-055 | brief every reviewer on tracked-file rules | active | 0 | 0 |
| LC-056 | widen a fallback only where the header has no owner | active | 0 | 0 |
| LC-057 | select the hygiene and census tests whenever a test module changes | active | 0 | 0 |
| LC-058 | re-rule the story a bug fix contradicts in the same unit | active | 0 | 0 |
| LC-059 | run out-of-Affects mutants by hand and record them apart | active | 0 | 0 |
| LC-060 | pin sys.modules for any test that wraps a module a call-time import reads | active | 0 | 0 |
| LC-062 | a bug whose fix contradicts a shipped story goes to the operator at plan time | active | 0 | 0 |
| LC-063 | a version bump names every statement of the version first | active | 0 | 0 |
| LC-064 | a unit that changes a parser is reviewed against a reference parser | active | 0 | 0 |
| LC-065 | a background queue that can fail wakes the orchestrator | active | 0 | 0 |
| LC-066 | a bug's criteria assert the invariant its Impact states | active | 0 | 0 |
| LC-067 | each review seat gets its own helper folder and brief | active | 0 | 0 |
| LC-068 | pin the sentence an upgrade note exists to say | active | 0 | 1 |
| LC-069 | a supported state change is tested through every consumer | active | 0 | 1 |
