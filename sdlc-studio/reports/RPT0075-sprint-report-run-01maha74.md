# Sprint Report: RUN-01MAHA74

READY TO SIGN

## Goal

No text from outside a project can reach a briefed agent as an instruction, however it was copied or reworded

**Verdict: Judged partial** - Once a project is known to hold outside text, every brief fences all project text, however it was copied or reworded, and both reviewers of BG2142 approved it. The goal says no text at all, and the tool knows outside text by its stamp alone: text pasted in with no stamp, and in another clone text whose stamp was cleared before it was committed, are read as the project's own

**Cost:** NOT MEASURED - this page's Estimates state no Dollar cost and Dollars per point

> **Run:** 2026-12-23T11:31:24Z to 2026-12-25T16:58:23Z (53.4h)
> **Verified on:** ea452a926c19610a4d995857c22efcfcd2b4a5d9   **Fingerprint:** dbe76f38f1af0e71

## Estimates

How far the plan's forecast was from what the run took. Points are compared over the
delivered units; minutes over the units' own measured minutes, summed over the units that also
carry a forecast; tokens over the whole run. The run's wall-clock span stands on its own
line with no ratio. Ratio is actual over forecast.

| Measure | Forecast | Actual | Ratio | Over |
| --- | --- | --- | --- | --- |
| Points | 53 | 53 | 1.0x | 36 of 36 delivered unit(s) |
| Minutes | 1795.3 | NOT MEASURED - no unit carries a measured time (an In Progress span or agent minutes) | NOT MEASURED - needs both a forecast and an actual | the whole run: forecast over 36 of 36 unit(s) planned or added and not dropped; no unit carries both a forecast and a measured time |
| Wall-clock span | 683.7 | 3207.0 | 4.69x | the run's minutes, start to end, so waiting counts; never compared with the Minutes row's active work; forecast: the plan's points over points per elapsed hour (measured: median points per elapsed hour of RPT0070, RPT0071, RPT0072, RPT0073, RPT0074), never the active-minutes forecast, which the Minutes row compares; forecasts are descriptive: each is the plan's points times a rate measured from earlier runs, and no ratio refuses or warns |
| Dollar cost | $151.17 | NOT MEASURED - no model the reading names is in the price table: mixed (not priced: the reading spans more than one model and carries no per-model split) | NOT MEASURED - needs both a forecast and an actual | estimated US dollars: each model's own components in the Priced (comparison unit) row times that model's list prices; price table effective 2026-12-22; forecast: the plan's priced forecast at claude-opus-5-6's input price per million, price table effective 2026-12-22 |
| Dollars per point | $2.85 | NOT MEASURED - no model the reading names is in the price table: mixed (not priced: the reading spans more than one model and carries no per-model split) | NOT MEASURED - needs both a forecast and an actual | the Dollar cost row over the 53 point(s) of the 36 delivered unit(s); price table effective 2026-12-22; forecast: the plan's priced forecast at claude-opus-5-6's input price per million, price table effective 2026-12-22 |
| Priced (comparison unit) | 37,793,611 | 23,872,911 | 0.63x | priced input-equivalent tokens, a fixed-weight comparison unit, not the run's cost, each component times its weight: input + output + cache write 11,609,236 (input 182 x1, output 114,488 x5, cache write 5m 9,106,028 x1.25, cache write 1h 2,388,538 x2, cache read 71,406,779 x0.1); the sum is the Tokens row; read from the main thread and every subagent transcript, once per message; forecast: the plan's points times its priced per point rate (measured: median priced per point of RETRO0183, RETRO0184, RETRO0185, RETRO0187, RETRO0188) |
| Tokens | 14,284,136 | 6,831,796 | 0.48x | the whole run: forecast over 36 of 36 unit(s) planned or added and not dropped; actual is the run meter, which reads the main thread and every subagent transcript, so the subagents are already in the reading |
| Priced per point | 713,087 | 450,432 | 0.63x | the Priced (comparison unit) row over the 53 point(s) of the 36 delivered unit(s), in priced input-equivalent tokens per point; forecast: the plan's points times its priced per point rate (measured: median priced per point of RETRO0183, RETRO0184, RETRO0185, RETRO0187, RETRO0188) |

Each cell names its source. A figure labelled agent minutes or agent tokens sums the agent
totals tagged to that unit; an unlabelled one is measured over the unit's own open span. The
actual on the Minutes row above sums these minutes over the units that also carry a forecast;
spans of units open at the same time overlap, so that sum can exceed the wall-clock span.

| Unit | Dollars | Forecast minutes | Minutes | Forecast tokens | Tokens | Priced |
| --- | --- | --- | --- | --- | --- | --- |
| BG2142 | NOT MEASURED - no agent returned for it was priced from its own transcript | 169.2 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG2142 --delegated-minutes M` | 1,347,560 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG2142 --delegated-minutes M` | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG2142 --agent A` |
| BG2139 | NOT MEASURED - no agent returned for it was priced from its own transcript | 101.6 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG2139 --delegated-minutes M` | 808,536 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG2139 --delegated-minutes M` | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG2139 --agent A` |
| BG2175 | NOT MEASURED - no agent returned for it was priced from its own transcript | 33.9 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG2175 --delegated-minutes M` | 269,512 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG2175 --delegated-minutes M` | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG2175 --agent A` |
| BG2133 | NOT MEASURED - no agent returned for it was priced from its own transcript | 67.7 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG2133 --delegated-minutes M` | 539,024 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG2133 --delegated-minutes M` | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG2133 --agent A` |
| BG2155 | NOT MEASURED - no agent returned for it was priced from its own transcript | 33.9 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG2155 --delegated-minutes M` | 269,512 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG2155 --delegated-minutes M` | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG2155 --agent A` |
| BG2196 | NOT MEASURED - no agent returned for it was priced from its own transcript | 33.9 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG2196 --delegated-minutes M` | 269,512 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG2196 --delegated-minutes M` | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG2196 --agent A` |
| BG2189 | NOT MEASURED - no agent returned for it was priced from its own transcript | 33.9 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG2189 --delegated-minutes M` | 269,512 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG2189 --delegated-minutes M` | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG2189 --agent A` |
| BG2153 | NOT MEASURED - no agent returned for it was priced from its own transcript | 67.7 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG2153 --delegated-minutes M` | 539,024 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG2153 --delegated-minutes M` | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG2153 --agent A` |
| BG2197 | NOT MEASURED - no agent returned for it was priced from its own transcript | 33.9 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG2197 --delegated-minutes M` | 269,512 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG2197 --delegated-minutes M` | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG2197 --agent A` |
| BG2193 | NOT MEASURED - no agent returned for it was priced from its own transcript | 33.9 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG2193 --delegated-minutes M` | 269,512 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG2193 --delegated-minutes M` | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG2193 --agent A` |
| BG2194 | NOT MEASURED - no agent returned for it was priced from its own transcript | 33.9 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG2194 --delegated-minutes M` | 269,512 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG2194 --delegated-minutes M` | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG2194 --agent A` |
| BG2195 | NOT MEASURED - no agent returned for it was priced from its own transcript | 67.7 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG2195 --delegated-minutes M` | 539,024 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG2195 --delegated-minutes M` | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG2195 --agent A` |
| BG2198 | NOT MEASURED - no agent returned for it was priced from its own transcript | 33.9 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG2198 --delegated-minutes M` | 269,512 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG2198 --delegated-minutes M` | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG2198 --agent A` |
| BG2201 | NOT MEASURED - no agent returned for it was priced from its own transcript | 33.9 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG2201 --delegated-minutes M` | 269,512 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG2201 --delegated-minutes M` | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG2201 --agent A` |
| BG2202 | NOT MEASURED - no agent returned for it was priced from its own transcript | 67.7 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG2202 --delegated-minutes M` | 539,024 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG2202 --delegated-minutes M` | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG2202 --agent A` |
| BG2203 | NOT MEASURED - no agent returned for it was priced from its own transcript | 169.2 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG2203 --delegated-minutes M` | 1,347,560 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG2203 --delegated-minutes M` | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG2203 --agent A` |
| BG2204 | NOT MEASURED - no agent returned for it was priced from its own transcript | 33.9 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG2204 --delegated-minutes M` | 269,512 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG2204 --delegated-minutes M` | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG2204 --agent A` |
| BG2205 | NOT MEASURED - no agent returned for it was priced from its own transcript | 33.9 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG2205 --delegated-minutes M` | 269,512 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG2205 --delegated-minutes M` | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG2205 --agent A` |
| BG2206 | NOT MEASURED - no agent returned for it was priced from its own transcript | 33.9 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG2206 --delegated-minutes M` | 269,512 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG2206 --delegated-minutes M` | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG2206 --agent A` |
| BG2207 | NOT MEASURED - no agent returned for it was priced from its own transcript | 33.9 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG2207 --delegated-minutes M` | 269,512 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG2207 --delegated-minutes M` | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG2207 --agent A` |
| BG2208 | NOT MEASURED - no agent returned for it was priced from its own transcript | 33.9 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG2208 --delegated-minutes M` | 269,512 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG2208 --delegated-minutes M` | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG2208 --agent A` |
| BG2210 | NOT MEASURED - no agent returned for it was priced from its own transcript | 33.9 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG2210 --delegated-minutes M` | 269,512 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG2210 --delegated-minutes M` | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG2210 --agent A` |
| BG2212 | NOT MEASURED - no agent returned for it was priced from its own transcript | 33.9 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG2212 --delegated-minutes M` | 269,512 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG2212 --delegated-minutes M` | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG2212 --agent A` |
| BG2214 | NOT MEASURED - no agent returned for it was priced from its own transcript | 33.9 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG2214 --delegated-minutes M` | 269,512 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG2214 --delegated-minutes M` | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG2214 --agent A` |
| BG2215 | NOT MEASURED - no agent returned for it was priced from its own transcript | 33.9 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG2215 --delegated-minutes M` | 269,512 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG2215 --delegated-minutes M` | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG2215 --agent A` |
| BG2216 | NOT MEASURED - no agent returned for it was priced from its own transcript | 33.9 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG2216 --delegated-minutes M` | 269,512 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG2216 --delegated-minutes M` | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG2216 --agent A` |
| BG2217 | NOT MEASURED - no agent returned for it was priced from its own transcript | 33.9 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG2217 --delegated-minutes M` | 269,512 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG2217 --delegated-minutes M` | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG2217 --agent A` |
| BG2219 | NOT MEASURED - no agent returned for it was priced from its own transcript | 33.9 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG2219 --delegated-minutes M` | 269,512 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG2219 --delegated-minutes M` | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG2219 --agent A` |
| BG2220 | NOT MEASURED - no agent returned for it was priced from its own transcript | 67.7 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG2220 --delegated-minutes M` | 539,024 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG2220 --delegated-minutes M` | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG2220 --agent A` |
| BG2221 | NOT MEASURED - no agent returned for it was priced from its own transcript | 33.9 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG2221 --delegated-minutes M` | 269,512 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG2221 --delegated-minutes M` | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG2221 --agent A` |
| BG2222 | NOT MEASURED - no agent returned for it was priced from its own transcript | 67.7 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG2222 --delegated-minutes M` | 539,024 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG2222 --delegated-minutes M` | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG2222 --agent A` |
| BG2166 | NOT MEASURED - no agent returned for it was priced from its own transcript | 33.9 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG2166 --delegated-minutes M` | 269,512 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG2166 --delegated-minutes M` | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG2166 --agent A` |
| BG2183 | NOT MEASURED - no agent returned for it was priced from its own transcript | 67.7 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG2183 --delegated-minutes M` | 539,024 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG2183 --delegated-minutes M` | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG2183 --agent A` |
| BG2213 | NOT MEASURED - no agent returned for it was priced from its own transcript | 33.9 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG2213 --delegated-minutes M` | 269,512 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG2213 --delegated-minutes M` | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG2213 --agent A` |
| BG2218 | NOT MEASURED - no agent returned for it was priced from its own transcript | 33.9 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG2218 --delegated-minutes M` | 269,512 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG2218 --delegated-minutes M` | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG2218 --agent A` |
| BG2167 | NOT MEASURED - no agent returned for it was priced from its own transcript | 33.9 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG2167 --delegated-minutes M` | 269,512 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG2167 --delegated-minutes M` | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG2167 --agent A` |

## Delivered to plan

| Measure | Units | Points |
| --- | --- | --- |
| Planned | 2 | 8 |
| Delivered of the plan | 2 | 8 |
| Added mid-run and delivered | 34 of 34 added | 45 |
| Dropped | 0 | 0 |
| Carried undelivered | 0 | 0 |

Points here are the sizes the plan recorded: a unit resized since keeps its planned size and
shows its current size below, and an added unit is sized when it is added. Added units are work
outside the plan and are never counted as delivering it. Points delivered at their current
size, plan and added together: 53.

| Unit | Planned points | Points | Outcome | Review rounds |
| --- | --- | --- | --- | --- |
| BG2142 | 5 | 5 | delivered | 5 |
| BG2139 | 3 | 3 | delivered | 2 |
| BG2175 | 1 | 1 | added - The release bar is fewer than 10 open bugs and 11 would stay open; these three close it without touching BG2142's files; delivered | 2 |
| BG2133 | 2 | 2 | added - The release bar is fewer than 10 open bugs and 11 would stay open; these three close it without touching BG2142's files; delivered | 2 |
| BG2155 | 1 | 1 | added - The release bar is fewer than 10 open bugs and 11 would stay open; these three close it without touching BG2142's files; delivered | 2 |
| BG2196 | 1 | 1 | added - A 1-point finding from BG2155's card reviews; fixing it leaves room under the release bar; delivered | 2 |
| BG2189 | 1 | 1 | added - Fixed in this run, outside its batch, each with its own independent review; added so that the signed report covers all that the run delivered; delivered | 2 |
| BG2153 | 2 | 2 | added - Fixed in this run, outside its batch, each with its own independent review; added so that the signed report covers all that the run delivered; delivered | 4 |
| BG2197 | 1 | 1 | added - Fixed in this run, outside its batch, each with its own independent review; added so that the signed report covers all that the run delivered; delivered | 2 |
| BG2193 | 1 | 1 | added - Fixed in this run, outside its batch, each with its own independent review; added so that the signed report covers all that the run delivered; delivered | 2 |
| BG2194 | 1 | 1 | added - Fixed in this run, outside its batch, each with its own independent review; added so that the signed report covers all that the run delivered; delivered | 1 |
| BG2195 | 2 | 2 | added - Fixed in this run, outside its batch, each with its own independent review; added so that the signed report covers all that the run delivered; delivered | 1 |
| BG2198 | 1 | 1 | added - Fixed in this run, outside its batch, each with its own independent review; added so that the signed report covers all that the run delivered; delivered | 1 |
| BG2201 | 1 | 1 | added - Fixed in this run, outside its batch, each with its own independent review; added so that the signed report covers all that the run delivered; delivered | 1 |
| BG2202 | 2 | 2 | added - Fixed in this run, outside its batch, each with its own independent review; added so that the signed report covers all that the run delivered; delivered | 3 |
| BG2203 | 5 | 5 | added - Fixed in this run, outside its batch, each with its own independent review; added so that the signed report covers all that the run delivered; delivered | 3 |
| BG2204 | 1 | 1 | added - Fixed in this run, outside its batch, each with its own independent review; added so that the signed report covers all that the run delivered; delivered | 1 |
| BG2205 | 1 | 1 | added - Fixed in this run, outside its batch, each with its own independent review; added so that the signed report covers all that the run delivered; delivered | 1 |
| BG2206 | 1 | 1 | added - Fixed in this run, outside its batch, each with its own independent review; added so that the signed report covers all that the run delivered; delivered | 3 |
| BG2207 | 1 | 1 | added - Fixed in this run, outside its batch, each with its own independent review; added so that the signed report covers all that the run delivered; delivered | 1 |
| BG2208 | 1 | 1 | added - Fixed in this run, outside its batch, each with its own independent review; added so that the signed report covers all that the run delivered; delivered | 1 |
| BG2210 | 1 | 1 | added - Fixed in this run, outside its batch, each with its own independent review; added so that the signed report covers all that the run delivered; delivered | 2 |
| BG2212 | 1 | 1 | added - Fixed in this run, outside its batch, each with its own independent review; added so that the signed report covers all that the run delivered; delivered | 1 |
| BG2214 | 1 | 1 | added - Fixed in this run, outside its batch, each with its own independent review; added so that the signed report covers all that the run delivered; delivered | 1 |
| BG2215 | 1 | 1 | added - Fixed in this run, outside its batch, each with its own independent review; added so that the signed report covers all that the run delivered; delivered | 1 |
| BG2216 | 1 | 1 | added - Fixed in this run, outside its batch, each with its own independent review; added so that the signed report covers all that the run delivered; delivered | 2 |
| BG2217 | 1 | 1 | added - Fixed in this run, outside its batch, each with its own independent review; added so that the signed report covers all that the run delivered; delivered | 1 |
| BG2219 | 1 | 1 | added - Fixed in this run, outside its batch, each with its own independent review; added so that the signed report covers all that the run delivered; delivered | 2 |
| BG2220 | 2 | 2 | added - Fixed in this run, outside its batch, each with its own independent review; added so that the signed report covers all that the run delivered; delivered | 1 |
| BG2221 | 1 | 1 | added - Fixed in this run, outside its batch, each with its own independent review; added so that the signed report covers all that the run delivered; delivered | 1 |
| BG2222 | 2 | 2 | added - Fixed in this run, outside its batch, each with its own independent review; added so that the signed report covers all that the run delivered; delivered | 2 |
| BG2166 | 1 | 1 | added - Fixed in this run, outside its batch, each with its own independent review; added so that the signed report covers all that the run delivered; delivered | 3 |
| BG2183 | 2 | 2 | added - Fixed in this run, outside its batch, each with its own independent review; added so that the signed report covers all that the run delivered; delivered | 2 |
| BG2213 | 1 | 1 | added - Fixed in this run, outside its batch, each with its own independent review; added so that the signed report covers all that the run delivered; delivered | 3 |
| BG2218 | 1 | 1 | added - Fixed in this run, outside its batch, each with its own independent review; added so that the signed report covers all that the run delivered; delivered | 1 |
| BG2167 | 1 | 1 | added - Fixed in this run, outside its batch, each with its own independent review; added so that the signed report covers all that the run delivered; delivered | 1 |

## Known issues handed over

8 open finding(s) raised in the run, 38 close gap(s), 0 carried unit(s); 38 handed to the next run, 8 Low left in the backlog for the next planned sweep. Filed bugs by origin: regression 5, gap 9, pre-existing 18, unrecorded 0.

### For the next run

| Issue | Priority | Detail |
| --- | --- | --- |
| cache-read | close gap | RETRO0189: orchestrator's cache-read share 55.7% is 12.8 points below its mean 68.5% over 5 signed page(s) (RPT0070, RPT0071, RPT0072, RPT0073, RPT0074), more than 10. The retro names orchestrator under `## Cost` |
| gate | close gap | review-current: reviews/LATEST.md is current with all artefacts but UNCOMMITTED - commit the close paperwork (re-running `review` will not change this) |
| unpriced | close gap | BG2142: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG2142 --agent A` |
| unpriced | close gap | BG2139: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG2139 --agent A` |
| unpriced | close gap | BG2175: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG2175 --agent A` |
| unpriced | close gap | BG2133: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG2133 --agent A` |
| unpriced | close gap | BG2155: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG2155 --agent A` |
| unpriced | close gap | BG2196: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG2196 --agent A` |
| unpriced | close gap | BG2189: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG2189 --agent A` |
| unpriced | close gap | BG2153: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG2153 --agent A` |
| unpriced | close gap | BG2197: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG2197 --agent A` |
| unpriced | close gap | BG2193: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG2193 --agent A` |
| unpriced | close gap | BG2194: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG2194 --agent A` |
| unpriced | close gap | BG2195: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG2195 --agent A` |
| unpriced | close gap | BG2198: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG2198 --agent A` |
| unpriced | close gap | BG2201: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG2201 --agent A` |
| unpriced | close gap | BG2202: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG2202 --agent A` |
| unpriced | close gap | BG2203: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG2203 --agent A` |
| unpriced | close gap | BG2204: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG2204 --agent A` |
| unpriced | close gap | BG2205: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG2205 --agent A` |
| unpriced | close gap | BG2206: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG2206 --agent A` |
| unpriced | close gap | BG2207: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG2207 --agent A` |
| unpriced | close gap | BG2208: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG2208 --agent A` |
| unpriced | close gap | BG2210: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG2210 --agent A` |
| unpriced | close gap | BG2212: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG2212 --agent A` |
| unpriced | close gap | BG2214: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG2214 --agent A` |
| unpriced | close gap | BG2215: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG2215 --agent A` |
| unpriced | close gap | BG2216: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG2216 --agent A` |
| unpriced | close gap | BG2217: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG2217 --agent A` |
| unpriced | close gap | BG2219: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG2219 --agent A` |
| unpriced | close gap | BG2220: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG2220 --agent A` |
| unpriced | close gap | BG2221: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG2221 --agent A` |
| unpriced | close gap | BG2222: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG2222 --agent A` |
| unpriced | close gap | BG2166: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG2166 --agent A` |
| unpriced | close gap | BG2183: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG2183 --agent A` |
| unpriced | close gap | BG2213: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG2213 --agent A` |
| unpriced | close gap | BG2218: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG2218 --agent A` |
| unpriced | close gap | BG2167: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG2167 --agent A` |

### Low, left in the backlog for the next planned sweep

| Issue | Priority | Detail |
| --- | --- | --- |
| BG2199 | Low | An epic whose children are accounted for in different ways stays owed a close until a retro names it - not-stop-ship, ruled by Claude (orchestrator) |
| BG2209 | Low | A run state file damaged in a way JSON allows still stops a brief with a traceback - not-stop-ship, ruled by Claude (orchestrator) |
| BG2211 | Low | A verify run can make its own approval stale where a Unicode line separator stands before a heading mark - not-stop-ship, ruled by Claude (orchestrator) |
| BG2223 | Low | A settings file the tool cannot read has part of its text quoted outside a fence - not-stop-ship, ruled by Claude (orchestrator) |
| BG2224 | Low | A linked worktree misses a stamp seen from the main checkout when .local cannot be written - not-stop-ship, ruled by Claude (orchestrator) |
| BG2225 | Low | `persona_resolve.py` resolve crashes when the personas memory folder cannot be entered - not-stop-ship, ruled by Claude (orchestrator) |
| BG2226 | Low | Six behaviours that v6.8's last reviews read as right have no test that fails without them - not-stop-ship, ruled by Claude (orchestrator) |
| BG2227 | Low | A saved brief that cannot be cut again is kept when the batch spells its unit id another way - not-stop-ship, ruled by Claude (orchestrator) |

## Sign-off

| Signed by | Date | Fingerprint signed |
| --- | --- | --- |
| Darren Benson (entered under delegation, authorised by decision D0743) | 2026-12-25T17:15:54Z | dbe76f38f1af0e71 |

Signing records the principal, the date and this report's fingerprint against RUN-01MAHA74.

## Appendix

### Goal judgement

What the close judged against the sprint goal: the goal panel's verdict, each open defect ruled
blocking with its reason, the count of blocking and leavable defects, and the caller-check. The
close refuses on none of them; they are here for the signer to weigh.

| Item | Ruling | Detail |
| --- | --- | --- |
| sprint goal | goal panel | partial over 1 clause(s), 1 seat(s), no seat matched the author; partial: No text from outside a project can reach a briefed agent as an instruction, however it was copied or reworded |
| open defects | defects vs goal | 0 BLOCKING, 9 leavable |
| batch | caller-check | 35 unit(s) of 36 ship a mechanism with no named caller |

### Tokens by model

| Model | Tokens |
| --- | --- |
| mixed | 6,831,796 |

Total 6,831,796, of which delegated NOT MEASURED - no delegated agent supplied a total, which is not the same fact as no work having been delegated. Coverage: 1 session(s);
read from stamps, with the opening reading taken from the legacy session_token_baseline this run predates the open stamp.

Harnesses the meter read: claude.

**Effort.** The reasoning effort each unit's agents were dispatched at, as the plan this run was
opened from stamped it: builder inherit (2 units); reviewer inherit (2 units).

**Prices: NOT MEASURED** - no model the reading names is in the price table: mixed (not priced: the reading spans more than one model and carries no per-model split) (consulted sdlc-studio/.config.yaml, .claude/skills/sdlc-studio/templates/model-prices.json)

**Cost by role.** The session's spend by role, each cell as `sprint cost --anatomy` prints it,
from b8ab6e5b-fc6b-5b52-9c41-490b4ef0402b, 61 subagent transcript(s); total agents 36, calls 895, priced 37,985,488; $129.77 in dollars, no unpriced model's tokens excluded. Priced in input-equivalent tokens; split is each
part's share of the role's weighted comparison figure; context is input + cache write + cache read per call.

| Role | Agents | Calls | Priced tokens | Share | Cache read | Cache write | Output | First context | Avg context |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| orchestrator | 1 | 142 | 5,198,679 | 13.7% | 55.7% | 31.0% | 13.3% | 364,360 | 209,536 |
| builder | 0 | 0 | 0 | 0.0% | not available | not available | not available | not available | not available |
| reviewer | 0 | 0 | 0 | 0.0% | not available | not available | not available | not available | not available |
| repair | 0 | 0 | 0 | 0.0% | not available | not available | not available | not available | not available |
| other | 35 | 753 | 32,786,808 | 86.3% | 29.5% | 53.3% | 17.1% | 69,268 | 147,115 |

**Spend by role and model.** orchestrator on claude-opus-5-6: 29,892,874 tokens, $15.00; other on claude-opus-4-8: 7,546,129 tokens, $7.70; other on claude-opus-5-6: 104,355,599 tokens, $107.07.

**Cache-read trend.** Each role's cache-read share in this run, as the Cost by role table states
it, beside its mean over the 5 most recent pages signed before this page was generated that state the role's share, the run's own pages left out. The change is in percentage points; a role no earlier
page measures reads not available, never 0.

| Role | This run | Earlier mean | Change | Runs averaged | Pages averaged |
| --- | --- | --- | --- | --- | --- |
| orchestrator | 55.7% | 68.5% | -12.8 points | 5 | RPT0070, RPT0071, RPT0072, RPT0073, RPT0074 |
| builder | not available | 48.3% | not available - this run's closing reading states no cache-read share for this role | 5 | RPT0058, RPT0061, RPT0069, RPT0071, RPT0072 |
| reviewer | not available | 41.0% | not available - this run's closing reading states no cache-read share for this role | 5 | RPT0047, RPT0049, RPT0050, RPT0051, RPT0052 |
| repair | not available | 47.2% | not available - this run's closing reading states no cache-read share for this role | 5 | RPT0048, RPT0050, RPT0052, RPT0061, RPT0071 |
| other | 29.5% | 31.6% | -2.1 points | 5 | RPT0070, RPT0071, RPT0072, RPT0073, RPT0074 |

**Cache writes by role.** Each role's cache writes at the run's closing reading, in tokens, split
into growth and re-writes after expiry: growth is a call's cache write within its kind's lifetime of the call before it in its transcript (300 seconds for cache_write_5m, 3,600 seconds for cache_write_1h), and a re-write follows a longer gap and counts the call's whole write, so it overstates by one turn. The re-write share is the role's
re-writes over its cache writes. A role reads not available when any agent in it has a model
call's usage record with no readable timestamp or no message id, and the share of a role that
wrote no cache reads not available, never 0.

| Role | Growth | Re-written after five-minute expiry | Re-written after one-hour expiry | Re-write share |
| --- | --- | --- | --- | --- |
| orchestrator | 514,567 | 0 | 290,401 | 36.1% |
| builder | 0 | 0 | 0 | not available - this role wrote no cache |
| reviewer | 0 | 0 | 0 | not available - this role wrote no cache |
| repair | 0 | 0 | 0 | not available - this role wrote no cache |
| other | 6,679,761 | 7,309,253 | 0 | 52.2% |

### DORA

| Key | This run | Mapping | Elite band | Derived from |
| --- | --- | --- | --- | --- |
| Deployment frequency | 40 | a push to main IS the deployment in this trunk-based repository: there is no separate deploy step, and CI on that commit is what decides whether the change stood up; with no forge run data a deployment is counted as a commit on main inside the run window | on demand | git history - 40 commit(s) on main inside the run window |
| Lead time for changes | 52h 50m | the span from the run's first commit on main to its last - per-commit lead time is not derived, because the work is committed locally and pushed in batches | under a day | git history - first to last of 40 commit(s) |
| Change failure rate | NOT MEASURED - no forge run data | a push to main IS the deployment in this trunk-based repository: there is no separate deploy step, and CI on that commit is what decides whether the change stood up; the rate is the share of push-triggered CI runs on main that concluded failure or timed out - a cancelled or skipped run is not a failed deployment | 0-15% | no push-triggered CI run is readable for this run window |
| Time to restore | NOT MEASURED - no forge run data | per red streak on main, in creation order, the span from its first failure's conclusion to the conclusion of the first push-triggered run created after it that concluded success, floored at zero; the median over the window's restored streaks, or not restored while the window's last streak is still red | under an hour | no push-triggered CI run is readable for this run window |

### Release change failure rate

NOT MEASURED - no incident recorded: an incident is an issue whose `## Root Cause` section is written, triaged into the escaped bugs it caused; window 2026-09-27 to 2026-12-25 (both days included), 14-day settling period (consulted sdlc-studio/reports/releases.jsonl)

### Calibration

| Rate | Value | Source |
| --- | --- | --- |
| Tokens per point | 269,512 | velocity-record |
| Minutes per point | 33.85 | measured on the newest rows, which name no single model: 5 row(s) newer than RETRO0162 outrank the rows up to it: median of RETRO0163, RETRO0164, RETRO0167, RETRO0169, RETRO0170 |

**Solution review: NOT MEASURED** - no unit in the run took a solution review (consulted sdlc-studio/reviews/solution-reviews.md)

**Review yield.** What the run's review spend bought, over every unit the delivery review judged
in the run. Rounds count verdict rows, one per seat per round, to two places; the Solution review
section splits its units by group to one place. A REJECT naming two kinds of finding counts under
both. A blocking new finding is a `[new]` marked BLOCKING. A [gap] never blocks, so the gap count is
of REJECTs that named one beside a blocking finding. Regressions caught counts each unit once, so a
regression named again after a failed repair does not count twice.

- Read from sdlc-studio/reviews/critic-verdicts.md
- Units the delivery review judged: 36
- Verdict rows per judged unit: 1.83
- REJECTs: 22, of which 9 name a [regression], 15 a [new] marked BLOCKING and 20 a [gap]
- Units whose REJECTs named a [regression]: 9 of 36, 25.0 per hundred judged units
- Bugs the run filed: 32, 0.89 per judged unit; gaps left recorded rather than filed: 102

This run's dollars per point beside the 5 most recent runs signed before this page was generated whose latest such page states a dollars per point, the run's own pages left out. Each earlier figure is shown as its page
filed it, under that run's own meter and price table, and is never re-priced, so part of a
difference can be measurement.

| Run | Report | Signed | Dollars per point | Qualifiers | Basis | Source |
| --- | --- | --- | --- | --- | --- | --- |
| RUN-01MAAV49 | RPT0070 | 2026-12-21 | $0.8331 | price table effective 2026-11-30 | - | sdlc-studio/reports/RPT0070.json |
| RUN-01MABYM7 | RPT0071 | 2026-12-22 | $1.69 | price table effective 2026-11-30 | - | sdlc-studio/reports/RPT0071.json |
| RUN-01MAE0K0 | RPT0072 | 2026-12-22 | $1.38 | price table effective 2026-12-22 | - | sdlc-studio/reports/RPT0072.json |
| RUN-01MAESWE | RPT0073 | 2026-12-23 | $2.30 | price table effective 2026-12-22 | - | sdlc-studio/reports/RPT0073.json |
| RUN-01MAGDKE | RPT0074 | 2026-12-23 | $1.63 | price table effective 2026-12-22 | - | sdlc-studio/reports/RPT0074.json |
| this run | this page | not signed | NOT MEASURED - no model the reading names is in the price table: mixed (not priced: the reading spans more than one model and carries no per-model split) | price table effective 2026-12-22 | - | this page's Estimates |

**Reviews by model family.** The run's delivery verdict rows by the family of the model that
reviewed, read from each row's `reviewer-model` through the one family table. Reviews are verdict
rows, so the families' reviews sum to 66; rejections upheld are the REJECT rows no
supersession retires as recorded in error; escapes are the later bugs `retro.py seats` charges to
a family's approvals as missed. A row naming no model, or one the table does not list, is counted
as unknown and never as a guessed family, so a harness with one model and no tier map reads unknown
throughout: every one of 66 verdict row(s) names a model the family table lists.

| Family | Reviews | Rejections upheld | Escapes |
| --- | --- | --- | --- |
| anthropic | 66 | 22 | 8 |
| unknown | 0 | 0 | 2 |

High-risk units reviewed by a different family: 0 of 3. Same family: none.
Family unknown: BG2142, BG2202, BG2219. Each unit counts once, by its latest delivery verdict.

### Rulings

Persona seats ruled 0 time(s), 0 of them by citing a
precedent; the operator ruled 13 time(s).

### Waivers in force

no gate stood down for this seal - the log was read and carries no accepted waiver dated inside this report's window

### Lane yield

4 refusal(s) in this run. A refusal is a candidate catch when the next commit changed code or a test from what was refused, paperwork when it changed only artefacts, baselines, indexes or docs, and pending until a commit follows it. The tally is the closing clone's refusal log as the close read it. A measure, not a gate: listing a lane for deletion refuses nothing and
files nothing.

| Lane | Refusals | Candidate catches | Paperwork | Last three runs |
| --- | --- | --- | --- | --- |
| gate | 3 | 0 | 3 | delete candidate: 4 refusal(s) over 3 runs and no candidate catch |
| markdown | 1 | 0 | 1 | delete candidate: 1 refusal(s) over 3 runs and no candidate catch |
| message-refs | 0 | 0 | 0 | delete candidate: 1 refusal(s) over 3 runs and no candidate catch |
| style | 0 | 0 | 0 | delete candidate: 1 refusal(s) over 3 runs and no candidate catch |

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
| LC-039 | rehearse the commit's own selection | graduating (CR0797) | 0 | 2 |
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
| LC-051 | a spec claim pins its own row | graduating (CR0784) | 0 | 5 |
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
| LC-068 | pin the sentence an upgrade note exists to say | graduating (CR0799) | 0 | 2 |
| LC-069 | a supported state change is tested through every consumer | graduating (CR0798) | 0 | 2 |
