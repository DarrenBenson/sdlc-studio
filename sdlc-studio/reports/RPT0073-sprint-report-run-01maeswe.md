# Sprint Report: RUN-01MAESWE

NOT READY TO SIGN: 1 item(s): tick-verification

Answer each, or waive it on the record: `decisions.py waive --subject rule:sprint-checklist:<item> --rationale '<why>' --authorised-by '<the operator>'`.

## Goal

No outside text or unread code slips past a review, and the four held approvals are complete

**Verdict: Judged partial** - The four held approvals are complete. Every copy of six or more words that the reviewers could build is fenced and every small change closes only on the code its review read, but a paraphrase cannot be detected and BG2175 lets an edit made before a run takes the unit go unread

**Cost:** $152.02, $2.30 per point (price-table dollars, complete); previous signed run RUN-01MAE0K0: $90.87, $1.38 per point (price-table dollars, complete)

> **Run:** 2026-12-22T11:53:50Z to 2026-12-23T02:04:37Z (14.2h)
> **Verified on:** 4ad9202cf629e23c82ec218120587d7fb3b26815   **Fingerprint:** 8119306cfd4d7db3

## Estimates

How far the plan's forecast was from what the run took. Points are compared over the
delivered units; minutes over the units' own measured minutes, summed over the units that also
carry a forecast; tokens over the whole run. The run's wall-clock span stands on its own
line with no ratio. Ratio is actual over forecast.

| Measure | Forecast | Actual | Ratio | Over |
| --- | --- | --- | --- | --- |
| Points | 66 | 66 | 1.0x | 39 of 39 delivered unit(s) |
| Minutes | 541.7 | 2483.6 | 4.58x | measured active minutes (spans or agent minutes) against their forecast, over the 9 of 39 unit(s) planned or added and not dropped that carry both |
| Wall-clock span | 660.0 | 850.8 | 1.29x | the run's minutes, start to end, so waiting counts; never compared with the Minutes row's active work; forecast: the plan's points over points per elapsed hour (measured: median points per elapsed hour of RPT0068, RPT0069, RPT0070, RPT0071, RPT0072), never the active-minutes forecast, which the Minutes row compares; forecasts are descriptive: each is the plan's points times a rate measured from earlier runs, and no ratio refuses or warns |
| Dollar cost | $180.05 | $152.02 | 0.84x | estimated US dollars: each model's own components in the Priced (comparison unit) row times that model's list prices; price table effective 2026-12-22; covers 100.0% of the priced tokens; forecast: the plan's priced forecast at claude-opus-5-6's input price per million, price table effective 2026-12-22 |
| Dollars per point | $2.73 | $2.30 | 0.84x | the Dollar cost row over the 66 point(s) of the 39 delivered unit(s); price table effective 2026-12-22; forecast: the plan's priced forecast at claude-opus-5-6's input price per million, price table effective 2026-12-22 |
| Priced (comparison unit) | 45,013,914 | 47,116,415 | 1.05x | priced input-equivalent tokens, a fixed-weight comparison unit, not the run's cost, each component times its weight: input + output + cache write 17,790,571 (input 2,116 x1, output 1,426,060 x5, cache write 5m 14,616,793 x1.25, cache write 1h 1,745,602 x2, cache read 182,218,034 x0.1); the sum is the Tokens row; read from the main thread and every subagent transcript, once per message; forecast: the plan's points times its priced per point rate (measured: median priced per point of RETRO0181, RETRO0182, RETRO0183, RETRO0184, RETRO0185) |
| Tokens | 13,554,816 | 17,790,571 | 1.31x | the whole run: forecast over 39 of 39 unit(s) planned or added and not dropped; actual is the run meter, which reads the main thread and every subagent transcript, so the subagents are already in the reading |
| Priced per point | 682,029 | 713,885 | 1.05x | the Priced (comparison unit) row over the 66 point(s) of the 39 delivered unit(s), in priced input-equivalent tokens per point; forecast: the plan's points times its priced per point rate (measured: median priced per point of RETRO0181, RETRO0182, RETRO0183, RETRO0184, RETRO0185) |

Each cell names its source. A figure labelled agent minutes or agent tokens sums the agent
totals tagged to that unit; an unlabelled one is measured over the unit's own open span. The
actual on the Minutes row above sums these minutes over the units that also carry a forecast;
spans of units open at the same time overlap, so that sum can exceed the wall-clock span.

| Unit | Dollars | Forecast minutes | Minutes | Forecast tokens | Tokens | Priced |
| --- | --- | --- | --- | --- | --- | --- |
| BG2142 | NOT MEASURED - no agent returned for it was priced from its own transcript | 33.9 | 444.5 | 205,376 | 10,593,213 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG2142 --agent A` |
| BG2139 | NOT MEASURED - no agent returned for it was priced from its own transcript | 67.7 | 444.6 | 410,752 | 10,593,213 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG2139 --agent A` |
| BG2143 | NOT MEASURED - no agent returned for it was priced from its own transcript | 67.7 | 125.6 | 410,752 | 2,832,441 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG2143 --agent A` |
| US1219 | NOT MEASURED - no agent returned for it was priced from its own transcript | 101.6 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit US1219 --delegated-minutes M` | 616,128 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit US1219 --delegated-minutes M` | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units US1219 --agent A` |
| US1240 | NOT MEASURED - no agent returned for it was priced from its own transcript | 169.2 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit US1240 --delegated-minutes M` | 1,026,880 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit US1240 --delegated-minutes M` | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units US1240 --agent A` |
| US1241 | NOT MEASURED - no agent returned for it was priced from its own transcript | 101.6 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit US1241 --delegated-minutes M` | 616,128 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit US1241 --delegated-minutes M` | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units US1241 --agent A` |
| BG2108 | NOT MEASURED - no agent returned for it was priced from its own transcript | 67.7 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG2108 --delegated-minutes M` | 410,752 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG2108 --delegated-minutes M` | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG2108 --agent A` |
| BG2132 | NOT MEASURED - no agent returned for it was priced from its own transcript | 33.9 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG2132 --delegated-minutes M` | 205,376 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG2132 --delegated-minutes M` | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG2132 --agent A` |
| BG2134 | NOT MEASURED - no agent returned for it was priced from its own transcript | 33.9 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG2134 --delegated-minutes M` | 205,376 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG2134 --delegated-minutes M` | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG2134 --agent A` |
| BG2141 | NOT MEASURED - no agent returned for it was priced from its own transcript | 33.9 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG2141 --delegated-minutes M` | 205,376 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG2141 --delegated-minutes M` | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG2141 --agent A` |
| BG2144 | NOT MEASURED - no agent returned for it was priced from its own transcript | 33.9 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG2144 --delegated-minutes M` | 205,376 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG2144 --delegated-minutes M` | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG2144 --agent A` |
| BG2145 | NOT MEASURED - no agent returned for it was priced from its own transcript | 33.9 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG2145 --delegated-minutes M` | 205,376 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG2145 --delegated-minutes M` | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG2145 --agent A` |
| US1473 | NOT MEASURED - no agent returned for it was priced from its own transcript | 67.7 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit US1473 --delegated-minutes M` | 410,752 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit US1473 --delegated-minutes M` | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units US1473 --agent A` |
| BG2147 | NOT MEASURED - no agent returned for it was priced from its own transcript | 67.7 | 204.1 | 410,752 | 4,986,006 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG2147 --agent A` |
| BG2148 | NOT MEASURED - no agent returned for it was priced from its own transcript | 67.7 | 443.7 | 410,752 | 10,593,213 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG2148 --agent A` |
| BG2149 | NOT MEASURED - no agent returned for it was priced from its own transcript | 33.9 | 125.7 | 205,376 | 2,832,441 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG2149 --agent A` |
| BG2150 | NOT MEASURED - no agent returned for it was priced from its own transcript | 67.7 | 443.6 | 410,752 | 10,593,213 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG2150 --agent A` |
| BG2151 | NOT MEASURED - no agent returned for it was priced from its own transcript | 67.7 | 125.9 | 410,752 | 2,882,256 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG2151 --agent A` |
| BG2140 | NOT MEASURED - no agent returned for it was priced from its own transcript | 67.7 | 125.8 | 410,752 | 2,856,853 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG2140 --agent A` |
| BG2156 | NOT MEASURED - no agent returned for it was priced from its own transcript | 101.6 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG2156 --delegated-minutes M` | 616,128 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG2156 --delegated-minutes M` | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG2156 --agent A` |
| BG2159 | NOT MEASURED - no agent returned for it was priced from its own transcript | 33.9 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG2159 --delegated-minutes M` | 205,376 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG2159 --delegated-minutes M` | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG2159 --agent A` |
| BG2158 | NOT MEASURED - no agent returned for it was priced from its own transcript | 33.9 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG2158 --delegated-minutes M` | 205,376 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG2158 --delegated-minutes M` | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG2158 --agent A` |
| BG2160 | NOT MEASURED - no agent returned for it was priced from its own transcript | 33.9 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG2160 --delegated-minutes M` | 205,376 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG2160 --delegated-minutes M` | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG2160 --agent A` |
| BG2161 | NOT MEASURED - no agent returned for it was priced from its own transcript | 67.7 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG2161 --delegated-minutes M` | 410,752 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG2161 --delegated-minutes M` | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG2161 --agent A` |
| BG2162 | NOT MEASURED - no agent returned for it was priced from its own transcript | 67.7 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG2162 --delegated-minutes M` | 410,752 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG2162 --delegated-minutes M` | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG2162 --agent A` |
| BG2163 | NOT MEASURED - no agent returned for it was priced from its own transcript | 67.7 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG2163 --delegated-minutes M` | 410,752 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG2163 --delegated-minutes M` | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG2163 --agent A` |
| BG2164 | NOT MEASURED - no agent returned for it was priced from its own transcript | 67.7 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG2164 --delegated-minutes M` | 410,752 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG2164 --delegated-minutes M` | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG2164 --agent A` |
| BG2165 | NOT MEASURED - no agent returned for it was priced from its own transcript | 33.9 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG2165 --delegated-minutes M` | 205,376 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG2165 --delegated-minutes M` | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG2165 --agent A` |
| BG2168 | NOT MEASURED - no agent returned for it was priced from its own transcript | 33.9 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG2168 --delegated-minutes M` | 205,376 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG2168 --delegated-minutes M` | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG2168 --agent A` |
| BG2169 | NOT MEASURED - no agent returned for it was priced from its own transcript | 33.9 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG2169 --delegated-minutes M` | 205,376 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG2169 --delegated-minutes M` | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG2169 --agent A` |
| BG2170 | NOT MEASURED - no agent returned for it was priced from its own transcript | 67.7 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG2170 --delegated-minutes M` | 410,752 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG2170 --delegated-minutes M` | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG2170 --agent A` |
| BG2171 | NOT MEASURED - no agent returned for it was priced from its own transcript | 67.7 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG2171 --delegated-minutes M` | 410,752 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG2171 --delegated-minutes M` | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG2171 --agent A` |
| BG2172 | NOT MEASURED - no agent returned for it was priced from its own transcript | 67.7 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG2172 --delegated-minutes M` | 410,752 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG2172 --delegated-minutes M` | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG2172 --agent A` |
| BG2173 | NOT MEASURED - no agent returned for it was priced from its own transcript | 33.9 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG2173 --delegated-minutes M` | 205,376 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG2173 --delegated-minutes M` | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG2173 --agent A` |
| BG2174 | NOT MEASURED - no agent returned for it was priced from its own transcript | 67.7 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG2174 --delegated-minutes M` | 410,752 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG2174 --delegated-minutes M` | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG2174 --agent A` |
| BG2154 | NOT MEASURED - no agent returned for it was priced from its own transcript | 33.9 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG2154 --delegated-minutes M` | 205,376 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG2154 --delegated-minutes M` | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG2154 --agent A` |
| BG2176 | NOT MEASURED - no agent returned for it was priced from its own transcript | 33.9 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG2176 --delegated-minutes M` | 205,376 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG2176 --delegated-minutes M` | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG2176 --agent A` |
| BG2177 | NOT MEASURED - no agent returned for it was priced from its own transcript | 33.9 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG2177 --delegated-minutes M` | 205,376 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG2177 --delegated-minutes M` | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG2177 --agent A` |
| BG2178 | NOT MEASURED - no agent returned for it was priced from its own transcript | 33.9 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG2178 --delegated-minutes M` | 205,376 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG2178 --delegated-minutes M` | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG2178 --agent A` |

## Delivered to plan

| Measure | Units | Points |
| --- | --- | --- |
| Planned | 13 | 25 |
| Delivered of the plan | 13 | 25 |
| Added mid-run and delivered | 26 of 26 added | 41 |
| Dropped | 0 | 0 |
| Carried undelivered | 0 | 0 |

Points here are the sizes the plan recorded: a unit resized since keeps its planned size and
shows its current size below, and an added unit is sized when it is added. Added units are work
outside the plan and are never counted as delivering it. Points delivered at their current
size, plan and added together: 66.

| Unit | Planned points | Points | Outcome | Review rounds |
| --- | --- | --- | --- | --- |
| BG2142 | 1 | 1 | delivered | 3 |
| BG2139 | 2 | 2 | delivered | 3 |
| BG2143 | 2 | 2 | delivered | 2 |
| US1219 | 3 | 3 | delivered | 1 |
| US1240 | 5 | 5 | delivered | 1 |
| US1241 | 3 | 3 | delivered | 1 |
| BG2108 | 2 | 2 | delivered | 1 |
| BG2132 | 1 | 1 | delivered | 1 |
| BG2134 | 1 | 1 | delivered | 1 |
| BG2141 | 1 | 1 | delivered | 1 |
| BG2144 | 1 | 1 | delivered | 1 |
| BG2145 | 1 | 1 | delivered | 1 |
| US1473 | 2 | 2 | delivered | 1 |
| BG2147 | 2 | 2 | added - discharged carried at the review cap: BG2163; delivered | 3 |
| BG2148 | 2 | 2 | added - discharged carried at the review cap: BG2162; delivered | 6 |
| BG2149 | 1 | 1 | added - Medium found by the five-leg review before v6.8.0 (D0735 allows none at the tag); BG2140 shares BG2150's fix; delivered | 1 |
| BG2150 | 2 | 2 | added - discharged carried at the review cap: BG2164; delivered | 3 |
| BG2151 | 2 | 2 | added - Medium found by the five-leg review before v6.8.0 (D0735 allows none at the tag); BG2140 shares BG2150's fix; delivered | 1 |
| BG2140 | 2 | 2 | added - Medium found by the five-leg review before v6.8.0 (D0735 allows none at the tag); BG2140 shares BG2150's fix; delivered | 1 |
| BG2156 | 3 | 3 | added - the specs and help pages must describe 6.8 before the cut, and landing them with the review's fixes saves a landing; delivered | 2 |
| BG2159 | 1 | 1 | added - the release gate this run ends on must be a full verify; without this its green could hide criteria not run; delivered | 1 |
| BG2158 | 1 | 1 | added - discharged carried at the review cap: BG2168; delivered | 3 |
| BG2160 | 1 | 1 | added - discharged carried at the review cap: BG2169; delivered | 3 |
| BG2161 | 2 | 2 | added - discharged carried at the review cap: BG2170; delivered | 3 |
| BG2162 | 2 | 2 | added - discharged carried at the review cap: BG2172; delivered | 4 |
| BG2163 | 2 | 2 | added - answers the round 2 REJECT it carries, inside the brief's rule to fix what the review finds; delivered | 1 |
| BG2164 | 2 | 2 | added - discharged carried at the review cap: BG2171; delivered | 3 |
| BG2165 | 1 | 1 | added - answers the round 2 REJECT it carries, inside the brief's rule to fix what the review finds; delivered | 1 |
| BG2168 | 1 | 1 | added - Holds the findings of a unit carried at the review cap; fixed in the same run so the bar of fewer than 10 open bugs is met; delivered | 2 |
| BG2169 | 1 | 1 | added - discharged carried at the review cap: BG2173; delivered | 3 |
| BG2170 | 2 | 2 | added - discharged carried at the review cap: BG2174; delivered | 3 |
| BG2171 | 2 | 2 | added - carries a review finding of this run, to be fixed before the cut; delivered | 2 |
| BG2172 | 2 | 2 | added - carries a review finding of this run, to be fixed before the cut; delivered | 4 |
| BG2173 | 1 | 1 | added - carries a review finding of this run, to be fixed before the cut; delivered | 1 |
| BG2174 | 2 | 2 | added - carries a review finding of this run, to be fixed before the cut; delivered | 1 |
| BG2154 | 1 | 1 | added - the bar allows nine open bugs and a review found one more, so one of the listed Lows is fixed; delivered | 1 |
| BG2176 | 1 | 1 | added - carried at the review cap; the bar needs it closed before the tag, repaired in this run; delivered | 3 |
| BG2177 | 1 | 1 | added - found by a goal seat at the close; left open it would break the bar; delivered | 2 |
| BG2178 | 1 | 1 | added - carried at the review cap; the bar needs it closed before the tag, repaired in this run; delivered | 2 |

## Known issues handed over

10 open finding(s) raised in the run, 45 close gap(s), 0 carried unit(s); 47 handed to the next run, 8 Low left in the backlog for the next planned sweep. Filed bugs by origin: regression 8, gap 22, pre-existing 3, unrecorded 0.

### For the next run

| Issue | Priority | Detail |
| --- | --- | --- |
| CR0797 | Medium | Prevent or retire lesson LC-039 (rehearse the commit's own selection) - deferred, ruled by Claude (orchestrator) |
| CR0798 | Medium | Prevent or retire lesson LC-069 (a supported state change is tested through every consumer) - deferred, ruled by Claude (orchestrator) |
| cache-read | close gap | RETRO0187: orchestrator's cache-read share 60.7% is 10.9 points below its mean 71.6% over 5 signed page(s) (RPT0068, RPT0069, RPT0070, RPT0071, RPT0072), more than 10. The retro names orchestrator under `## Cost` |
| cache-read | close gap | RETRO0187: other's cache-read share 28.1% is 10.1 points below its mean 38.2% over 5 signed page(s) (RPT0068, RPT0069, RPT0070, RPT0071, RPT0072), more than 10. The retro names other under `## Cost` |
| retro-validate | close gap | - missing cache-read cause - the close recorded orchestrator's cache-read share 60.7%, -10.9 points against its mean 71.6% over 5 signed page(s), more than 10 down: add a `## Cost` bullet naming orchestrator that says why |
| retro-validate | close gap | - missing cache-read cause - the close recorded other's cache-read share 28.1%, -10.1 points against its mean 38.2% over 5 signed page(s), more than 10 down: add a `## Cost` bullet naming other that says why |
| checklist | close gap | tick-verification: Ticked criteria the tree supports - 4 ticked criterion/criteria unsupported |
| gate | close gap | retro: batch retro RETRO0187 incomplete - missing cache-read cause - the close recorded orchestrator's cache-read share 60.7%, -10.9 points against its mean 71.6% over 5 signed page(s), more than 10 down: add a `## Cost` bullet naming orchestrator that says why; missing cache-read cause - the close recorded other's cache-read share 28.1%, -10.1 points against its mean 38.2% over 5 signed page(s), more than 10 down: add a `## Cost` bullet naming other that says why |
| unpriced | close gap | BG2142: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG2142 --agent A` |
| unpriced | close gap | BG2139: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG2139 --agent A` |
| unpriced | close gap | BG2143: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG2143 --agent A` |
| unpriced | close gap | US1219: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units US1219 --agent A` |
| unpriced | close gap | US1240: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units US1240 --agent A` |
| unpriced | close gap | US1241: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units US1241 --agent A` |
| unpriced | close gap | BG2108: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG2108 --agent A` |
| unpriced | close gap | BG2132: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG2132 --agent A` |
| unpriced | close gap | BG2134: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG2134 --agent A` |
| unpriced | close gap | BG2141: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG2141 --agent A` |
| unpriced | close gap | BG2144: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG2144 --agent A` |
| unpriced | close gap | BG2145: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG2145 --agent A` |
| unpriced | close gap | US1473: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units US1473 --agent A` |
| unpriced | close gap | BG2147: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG2147 --agent A` |
| unpriced | close gap | BG2148: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG2148 --agent A` |
| unpriced | close gap | BG2149: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG2149 --agent A` |
| unpriced | close gap | BG2150: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG2150 --agent A` |
| unpriced | close gap | BG2151: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG2151 --agent A` |
| unpriced | close gap | BG2140: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG2140 --agent A` |
| unpriced | close gap | BG2156: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG2156 --agent A` |
| unpriced | close gap | BG2159: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG2159 --agent A` |
| unpriced | close gap | BG2158: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG2158 --agent A` |
| unpriced | close gap | BG2160: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG2160 --agent A` |
| unpriced | close gap | BG2161: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG2161 --agent A` |
| unpriced | close gap | BG2162: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG2162 --agent A` |
| unpriced | close gap | BG2163: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG2163 --agent A` |
| unpriced | close gap | BG2164: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG2164 --agent A` |
| unpriced | close gap | BG2165: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG2165 --agent A` |
| unpriced | close gap | BG2168: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG2168 --agent A` |
| unpriced | close gap | BG2169: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG2169 --agent A` |
| unpriced | close gap | BG2170: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG2170 --agent A` |
| unpriced | close gap | BG2171: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG2171 --agent A` |
| unpriced | close gap | BG2172: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG2172 --agent A` |
| unpriced | close gap | BG2173: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG2173 --agent A` |
| unpriced | close gap | BG2174: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG2174 --agent A` |
| unpriced | close gap | BG2154: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG2154 --agent A` |
| unpriced | close gap | BG2176: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG2176 --agent A` |
| unpriced | close gap | BG2177: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG2177 --agent A` |
| unpriced | close gap | BG2178: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG2178 --agent A` |

### Low, left in the backlog for the next planned sweep

| Issue | Priority | Detail |
| --- | --- | --- |
| BG2146 | Low | The review dispatch misstates which seats a high-risk unit still owes in two rare states - not-stop-ship, ruled by Claude (orchestrator) |
| BG2152 | Low | The changed-only release verify leaves out stories that a change does reach - not-stop-ship, ruled by Claude (orchestrator) |
| BG2153 | Low | An upgrade leaves a project's agent cards at their old text and says nothing - not-stop-ship, ruled by Claude (orchestrator) |
| BG2155 | Low | No persona or seat card has a recorded review, and nothing records that they were deferred - not-stop-ship, ruled by Claude (orchestrator) |
| BG2157 | Low | The unknown reviewer model warning names a remedy that cannot correct the row - not-stop-ship, ruled by Claude (orchestrator) |
| BG2166 | Low | A high-risk small fix that both seats reject once cannot close without a ruling - not-stop-ship, ruled by Claude (orchestrator) |
| BG2167 | Low | A brief fences the project's own Japanese text when it shares one six-letter word with outside text - not-stop-ship, ruled by Claude (orchestrator) |
| BG2175 | Low | An edit committed on the small-change path before a run takes the unit is not in that run's review brief - not-stop-ship, ruled by Claude (orchestrator) |

## Sign-off

| Signed by | Date | Fingerprint signed |
| --- | --- | --- |
| not yet signed | not yet signed | not yet signed |

Signing records the principal, the date and this report's fingerprint against RUN-01MAESWE.

## Appendix

### Goal judgement

What the close judged against the sprint goal: the goal panel's verdict, each open defect ruled
blocking with its reason, the count of blocking and leavable defects, and the caller-check. The
close refuses on none of them; they are here for the signer to weigh.

| Item | Ruling | Detail |
| --- | --- | --- |
| sprint goal | goal panel | partial over 2 clause(s), 2 seat(s), no seat matched the author; UNANSWERED (2 seat(s) silent): No outside text or unread code slips past a review; achieved: the four held approvals are complete |
| open defects | defects vs goal | 0 BLOCKING, 9 leavable |
| batch | caller-check | 38 unit(s) of 39 ship a mechanism with no named caller |

### Tokens by model

| Model | Tokens |
| --- | --- |
| claude-opus-5-6 | 17,790,571 |

Total 17,790,571, of which delegated NOT MEASURED - no delegated agent supplied a total, which is not the same fact as no work having been delegated. Coverage: 1 session(s);
read from stamps, with the opening reading taken from the legacy session_token_baseline this run predates the open stamp.

Harnesses the meter read: claude.

**Effort.** The reasoning effort each unit's agents were dispatched at, as the plan this run was
opened from stamped it: builder inherit (12 units), low (1 unit); reviewer inherit (12 units), medium (1 unit).

**Prices.** Each model the Dollar cost row priced, at the prices this page was filed with (its
own price table), in US dollars per million tokens, beside that model's dollars.

| Model | Input | Output | Cache write 5m | Cache write 1h | Cache read | Effective | Source | Dollars |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| claude-opus-5-6 | $4.00 | $20.00 | $5.00 | $8.00 | $0.20 | 2026-12-22 | <https://platform.claude.com/docs/en/about-claude/pricing> (Model pricing table, read 2026-12-22) | $152.02 |

**Cost by role.** The session's spend by role, each cell as `sprint cost --anatomy` prints it,
from b8ab6e5b-fc6b-5b52-9c41-490b4ef0402b, 19 subagent transcript(s); total agents 20, calls 991, priced 47,063,712; $151.90 in dollars, no unpriced model's tokens excluded. Priced in input-equivalent tokens; split is each
part's share of the role's weighted comparison figure; context is input + cache write + cache read per call.

| Role | Agents | Calls | Priced tokens | Share | Cache read | Cache write | Output | First context | Avg context |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| orchestrator | 1 | 431 | 15,195,499 | 32.3% | 60.7% | 22.9% | 16.4% | 173,501 | 217,920 |
| builder | 0 | 0 | 0 | 0.0% | not available | not available | not available | not available | not available |
| reviewer | 0 | 0 | 0 | 0.0% | not available | not available | not available | not available | not available |
| repair | 0 | 0 | 0 | 0.0% | not available | not available | not available | not available | not available |
| other | 19 | 560 | 31,868,213 | 67.7% | 28.1% | 57.3% | 14.6% | 30,657 | 186,065 |

**Spend by role and model.** orchestrator on claude-opus-5-6: 94,421,386 tokens, $42.35; other on claude-opus-5-6: 105,124,156 tokens, $109.56.

**Cache-read trend.** Each role's cache-read share in this run, as the Cost by role table states
it, beside its mean over the 5 most recent pages signed before this page was generated that state the role's share, the run's own pages left out. The change is in percentage points; a role no earlier
page measures reads not available, never 0.

| Role | This run | Earlier mean | Change | Runs averaged | Pages averaged |
| --- | --- | --- | --- | --- | --- |
| orchestrator | 60.7% | 71.6% | -10.9 points | 5 | RPT0068, RPT0069, RPT0070, RPT0071, RPT0072 |
| builder | not available | 48.3% | not available - this run's closing reading states no cache-read share for this role | 5 | RPT0058, RPT0061, RPT0069, RPT0071, RPT0072 |
| reviewer | not available | 41.0% | not available - this run's closing reading states no cache-read share for this role | 5 | RPT0047, RPT0049, RPT0050, RPT0051, RPT0052 |
| repair | not available | 47.2% | not available - this run's closing reading states no cache-read share for this role | 5 | RPT0048, RPT0050, RPT0052, RPT0061, RPT0071 |
| other | 28.1% | 38.2% | -10.1 points | 5 | RPT0068, RPT0069, RPT0070, RPT0071, RPT0072 |

**Cache writes by role.** Each role's cache writes at the run's closing reading, in tokens, split
into growth and re-writes after expiry: growth is a call's cache write within its kind's lifetime of the call before it in its transcript (300 seconds for cache_write_5m, 3,600 seconds for cache_write_1h), and a re-write follows a longer gap and counts the call's whole write, so it overstates by one turn. The re-write share is the role's
re-writes over its cache writes. A role reads not available when any agent in it has a model
call's usage record with no readable timestamp or no message id, and the share of a role that
wrote no cache reads not available, never 0.

| Role | Growth | Re-written after five-minute expiry | Re-written after one-hour expiry | Re-write share |
| --- | --- | --- | --- | --- |
| orchestrator | 1,743,202 | 0 | 0 | 0.0% |
| builder | 0 | 0 | 0 | not available - this role wrote no cache |
| reviewer | 0 | 0 | 0 | not available - this role wrote no cache |
| repair | 0 | 0 | 0 | not available - this role wrote no cache |
| other | 5,106,449 | 9,510,344 | 0 | 65.1% |

### DORA

| Key | This run | Mapping | Elite band | Derived from |
| --- | --- | --- | --- | --- |
| Deployment frequency | 25 | a push to main IS the deployment in this trunk-based repository: there is no separate deploy step, and CI on that commit is what decides whether the change stood up; with no forge run data a deployment is counted as a commit on main inside the run window | on demand | git history - 25 commit(s) on main inside the run window |
| Lead time for changes | 13h 9m | the span from the run's first commit on main to its last - per-commit lead time is not derived, because the work is committed locally and pushed in batches | under a day | git history - first to last of 25 commit(s) |
| Change failure rate | NOT MEASURED - no forge run data | a push to main IS the deployment in this trunk-based repository: there is no separate deploy step, and CI on that commit is what decides whether the change stood up; the rate is the share of push-triggered CI runs on main that concluded failure or timed out - a cancelled or skipped run is not a failed deployment | 0-15% | no push-triggered CI run is readable for this run window |
| Time to restore | NOT MEASURED - no forge run data | per red streak on main, in creation order, the span from its first failure's conclusion to the conclusion of the first push-triggered run created after it that concluded success, floored at zero; the median over the window's restored streaks, or not restored while the window's last streak is still red | under an hour | no push-triggered CI run is readable for this run window |

### Release change failure rate

NOT MEASURED - no incident recorded: an incident is an issue whose `## Root Cause` section is written, triaged into the escaped bugs it caused; window 2026-09-25 to 2026-12-23 (both days included), 14-day settling period (consulted sdlc-studio/reports/releases.jsonl)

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
- Units the delivery review judged: 39
- Verdict rows per judged unit: 2.00
- REJECTs: 36, of which 19 name a [regression], 22 a [new] marked BLOCKING and 34 a [gap]
- Units whose REJECTs named a [regression]: 13 of 39, 33.3 per hundred judged units
- Bugs the run filed: 33, 0.85 per judged unit; gaps left recorded rather than filed: 101

This run's dollars per point beside the 5 most recent runs signed before this page was generated whose latest such page states a dollars per point, the run's own pages left out. Each earlier figure is shown as its page
filed it, under that run's own meter and price table, and is never re-priced, so part of a
difference can be measurement.

| Run | Report | Signed | Dollars per point | Qualifiers | Basis | Source |
| --- | --- | --- | --- | --- | --- | --- |
| RUN-01MA2AYC | RPT0068 | 2026-12-17 | $2.29 | price table effective 2026-11-30 | - | sdlc-studio/reports/RPT0068.json |
| RUN-01MA5K5R | RPT0069 | 2026-12-20 | $2.49 | price table effective 2026-11-30 | - | sdlc-studio/reports/RPT0069.json |
| RUN-01MAAV49 | RPT0070 | 2026-12-21 | $0.8331 | price table effective 2026-11-30 | - | sdlc-studio/reports/RPT0070.json |
| RUN-01MABYM7 | RPT0071 | 2026-12-22 | $1.69 | price table effective 2026-11-30 | - | sdlc-studio/reports/RPT0071.json |
| RUN-01MAE0K0 | RPT0072 | 2026-12-22 | $1.38 | price table effective 2026-12-22 | - | sdlc-studio/reports/RPT0072.json |
| this run | this page | not signed | $2.30 | price table effective 2026-12-22 | - | this page's Estimates |

**Reviews by model family.** The run's delivery verdict rows by the family of the model that
reviewed, read from each row's `reviewer-model` through the one family table. Reviews are verdict
rows, so the families' reviews sum to 78; rejections upheld are the REJECT rows no
supersession retires as recorded in error; escapes are the later bugs `retro.py seats` charges to
a family's approvals as missed. A row naming no model, or one the table does not list, is counted
as unknown and never as a guessed family, so a harness with one model and no tier map reads unknown
throughout: 3 of 78 verdict row(s) name no model the family table lists and are counted as unknown; no family is guessed.

| Family | Reviews | Rejections upheld | Escapes |
| --- | --- | --- | --- |
| anthropic | 75 | 36 | 0 |
| unknown | 3 | 0 | 0 |

High-risk units reviewed by a different family: 0 of 7. Same family: none.
Family unknown: US1219, US1240, US1241, BG2108, BG2148, BG2162, BG2172. Each unit counts once, by its latest delivery verdict.

### Rulings

Persona seats ruled 0 time(s), 0 of them by citing a
precedent; the operator ruled 0 time(s).

### Waivers in force

no gate stood down for this seal - the log was read and carries no accepted waiver dated inside this report's window

### Lane yield

3 refusal(s) in this run. A refusal is a candidate catch when the next commit changed code or a test from what was refused, paperwork when it changed only artefacts, baselines, indexes or docs, and pending until a commit follows it. The tally is the closing clone's refusal log as the close read it. A measure, not a gate: listing a lane for deletion refuses nothing and
files nothing.

| Lane | Refusals | Candidate catches | Paperwork | Last three runs |
| --- | --- | --- | --- | --- |
| gate | 1 | 0 | 1 | 1 candidate catch(es) over 3 runs |
| links | 0 | 0 | 0 | 1 candidate catch(es) over 3 runs |
| markdown | 0 | 0 | 0 | delete candidate: 2 refusal(s) over 3 runs and no candidate catch |
| message-refs | 1 | 0 | 1 | delete candidate: 2 refusal(s) over 3 runs and no candidate catch |
| repo-writes | 0 | 0 | 0 | delete candidate: 1 refusal(s) over 3 runs and no candidate catch |
| style | 1 | 0 | 1 | delete candidate: 2 refusal(s) over 3 runs and no candidate catch |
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
| LC-039 | rehearse the commit's own selection | graduating (CR0797) | 1 | 2 |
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
| LC-051 | a spec claim pins its own row | graduating (CR0784) | 1 | 5 |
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
| LC-069 | a supported state change is tested through every consumer | graduating (CR0798) | 1 | 2 |
