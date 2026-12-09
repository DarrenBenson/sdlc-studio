# Sprint Report: RUN-01M9CSD6

READY TO SIGN

## Goal

v6.6.1 is tagged and released with fewer than 50 open bugs, and every release gate green

**Verdict: Judged partial** - Every precondition the goal names is met at the close: 26 bugs Fixed on independent APPROVE (the three gate units on two seats each), the v6.6.1 cut Done on a round-two APPROVE, 48 open bugs all Low so the release bar holds, and the five-leg RV0030 review recorded. The tag and release are by construction after the signed close, so they are not judged here; the release gates run and the tag is cut in the same session once the signature lands.

> **Run:** 2026-12-09T07:02:02Z to 2026-12-09T11:59:07Z (5.0h)
> **Verified on:** 10767cf745819b4ea5a774d755fbca47df66aaac   **Fingerprint:** 60024ff211e729ba

## Estimates

How far the plan's forecast was from what the run took. Points are compared over the
delivered units; minutes over the units' own measured minutes, summed over the units that also
carry a forecast; tokens over the whole run. The run's wall-clock span stands on its own
line with no ratio. Ratio is actual over forecast.

| Measure | Forecast | Actual | Ratio | Over |
| --- | --- | --- | --- | --- |
| Points | 32 | 32 | 1.0x | 27 of 27 delivered unit(s) |
| Minutes | 33.9 | 77.3 | 2.28x | measured active minutes (spans or agent minutes) against their forecast, over the 1 of 27 unit(s) planned or added and not dropped that carry both |
| Wall-clock span | 1152.0 | 297.1 | 0.26x | the run's minutes, start to end, so waiting counts; never compared with the Minutes row's active work; forecast: the plan's points over points per elapsed hour (measured: median points per elapsed hour of RPT0049, RPT0050, RPT0051, RPT0052, RPT0053), never the active-minutes forecast, which the Minutes row compares; forecasts are descriptive: each is the plan's points times a rate measured from earlier runs, and no ratio refuses or warns |
| Priced cost | 62,048,864 | 0 | 0.0x | priced input-equivalent tokens, the run's headline cost, each component times its weight: input + output + cache write 0 (input 0 x1, output 0 x5, cache write 5m 0 x1.25, cache write 1h 0 x2, cache read 0 x0.1); the sum is the Tokens row; read from the main thread and every subagent transcript, once per message; forecast: the plan's points times its priced per point rate (measured: median priced per point of RETRO0160, RETRO0161, RETRO0162, RETRO0165, RETRO0166) |
| Tokens | 6,572,032 | NOT MEASURED - the run meter read no spend between its readings | NOT MEASURED - needs both a forecast and an actual | the whole run: forecast over 27 of 27 unit(s) planned or added and not dropped; actual is the run meter, which reads the main thread and every subagent transcript, so the subagents are already in the reading |
| Priced per point | 1,939,027 | 0 | 0.0x | the Priced cost row over the 32 point(s) of the 27 delivered unit(s), in priced input-equivalent tokens per point; forecast: the plan's points times its priced per point rate (measured: median priced per point of RETRO0160, RETRO0161, RETRO0162, RETRO0165, RETRO0166) |
| Dollar cost | $248.20 | NOT MEASURED - the reading holds no priced tokens | NOT MEASURED - needs both a forecast and an actual | estimated US dollars: each model's own components in the Priced cost row times that model's list prices; price table effective 2026-11-30; forecast: the plan's priced forecast at claude-opus-5-5's input price per million, price table effective 2026-11-30 |
| Dollars per point | $7.76 | NOT MEASURED - the reading holds no priced tokens | NOT MEASURED - needs both a forecast and an actual | the Dollar cost row over the 32 point(s) of the 27 delivered unit(s); price table effective 2026-11-30; forecast: the plan's priced forecast at claude-opus-5-5's input price per million, price table effective 2026-11-30 |

Each cell names its source. A figure labelled agent minutes or agent tokens sums the agent
totals tagged to that unit; an unlabelled one is measured over the unit's own open span. The
actual on the Minutes row above sums these minutes over the units that also carry a forecast;
spans of units open at the same time overlap, so that sum can exceed the wall-clock span.

| Unit | Dollars | Forecast minutes | Minutes | Forecast tokens | Tokens | Priced |
| --- | --- | --- | --- | --- | --- | --- |
| BG1572 | NOT MEASURED - no agent returned for it was priced from its own transcript | 33.9 | 77.3 | 205,376 | 0 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG1572 --agent A` |
| BG1018 | NOT MEASURED - no agent returned for it was priced from its own transcript | 33.9 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG1018 --delegated-minutes M` | 205,376 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG1018 --delegated-minutes M` | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG1018 --agent A` |
| BG1146 | NOT MEASURED - no agent returned for it was priced from its own transcript | 33.9 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG1146 --delegated-minutes M` | 205,376 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG1146 --delegated-minutes M` | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG1146 --agent A` |
| BG1200 | NOT MEASURED - no agent returned for it was priced from its own transcript | 33.9 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG1200 --delegated-minutes M` | 205,376 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG1200 --delegated-minutes M` | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG1200 --agent A` |
| BG1836 | NOT MEASURED - no agent returned for it was priced from its own transcript | 33.9 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG1836 --delegated-minutes M` | 205,376 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG1836 --delegated-minutes M` | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG1836 --agent A` |
| BG1841 | NOT MEASURED - no agent returned for it was priced from its own transcript | 33.9 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG1841 --delegated-minutes M` | 205,376 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG1841 --delegated-minutes M` | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG1841 --agent A` |
| BG1846 | NOT MEASURED - no agent returned for it was priced from its own transcript | 33.9 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG1846 --delegated-minutes M` | 205,376 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG1846 --delegated-minutes M` | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG1846 --agent A` |
| BG1849 | NOT MEASURED - no agent returned for it was priced from its own transcript | 33.9 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG1849 --delegated-minutes M` | 205,376 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG1849 --delegated-minutes M` | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG1849 --agent A` |
| BG1670 | NOT MEASURED - no agent returned for it was priced from its own transcript | 33.9 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG1670 --delegated-minutes M` | 205,376 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG1670 --delegated-minutes M` | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG1670 --agent A` |
| BG0964 | NOT MEASURED - no agent returned for it was priced from its own transcript | 33.9 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG0964 --delegated-minutes M` | 205,376 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG0964 --delegated-minutes M` | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG0964 --agent A` |
| BG1669 | NOT MEASURED - no agent returned for it was priced from its own transcript | 33.9 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG1669 --delegated-minutes M` | 205,376 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG1669 --delegated-minutes M` | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG1669 --agent A` |
| BG1064 | NOT MEASURED - no agent returned for it was priced from its own transcript | 33.9 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG1064 --delegated-minutes M` | 205,376 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG1064 --delegated-minutes M` | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG1064 --agent A` |
| BG1740 | NOT MEASURED - no agent returned for it was priced from its own transcript | 33.9 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG1740 --delegated-minutes M` | 205,376 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG1740 --delegated-minutes M` | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG1740 --agent A` |
| US1437 | NOT MEASURED - no agent returned for it was priced from its own transcript | 101.6 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit US1437 --delegated-minutes M` | 616,128 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit US1437 --delegated-minutes M` | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units US1437 --agent A` |
| BG1856 | NOT MEASURED - no agent returned for it was priced from its own transcript | 33.9 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG1856 --delegated-minutes M` | 205,376 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG1856 --delegated-minutes M` | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG1856 --agent A` |
| BG1857 | NOT MEASURED - no agent returned for it was priced from its own transcript | 67.7 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG1857 --delegated-minutes M` | 410,752 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG1857 --delegated-minutes M` | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG1857 --agent A` |
| BG1858 | NOT MEASURED - no agent returned for it was priced from its own transcript | 33.9 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG1858 --delegated-minutes M` | 205,376 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG1858 --delegated-minutes M` | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG1858 --agent A` |
| BG1859 | NOT MEASURED - no agent returned for it was priced from its own transcript | 67.7 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG1859 --delegated-minutes M` | 410,752 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG1859 --delegated-minutes M` | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG1859 --agent A` |
| BG1861 | NOT MEASURED - no agent returned for it was priced from its own transcript | 67.7 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG1861 --delegated-minutes M` | 410,752 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG1861 --delegated-minutes M` | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG1861 --agent A` |
| BG1862 | NOT MEASURED - no agent returned for it was priced from its own transcript | 33.9 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG1862 --delegated-minutes M` | 205,376 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG1862 --delegated-minutes M` | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG1862 --agent A` |
| BG1863 | NOT MEASURED - no agent returned for it was priced from its own transcript | 33.9 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG1863 --delegated-minutes M` | 205,376 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG1863 --delegated-minutes M` | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG1863 --agent A` |
| BG1864 | NOT MEASURED - no agent returned for it was priced from its own transcript | 33.9 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG1864 --delegated-minutes M` | 205,376 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG1864 --delegated-minutes M` | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG1864 --agent A` |
| BG1865 | NOT MEASURED - no agent returned for it was priced from its own transcript | 33.9 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG1865 --delegated-minutes M` | 205,376 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG1865 --delegated-minutes M` | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG1865 --agent A` |
| BG1855 | NOT MEASURED - no agent returned for it was priced from its own transcript | 33.9 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG1855 --delegated-minutes M` | 205,376 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG1855 --delegated-minutes M` | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG1855 --agent A` |
| BG1866 | NOT MEASURED - no agent returned for it was priced from its own transcript | 33.9 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG1866 --delegated-minutes M` | 205,376 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG1866 --delegated-minutes M` | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG1866 --agent A` |
| BG1867 | NOT MEASURED - no agent returned for it was priced from its own transcript | 33.9 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG1867 --delegated-minutes M` | 205,376 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG1867 --delegated-minutes M` | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG1867 --agent A` |
| BG1868 | NOT MEASURED - no agent returned for it was priced from its own transcript | 33.9 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG1868 --delegated-minutes M` | 205,376 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG1868 --delegated-minutes M` | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG1868 --agent A` |

## Delivered to plan

| Measure | Units | Points |
| --- | --- | --- |
| Planned | 14 | 16 |
| Delivered of the plan | 14 | 16 |
| Added mid-run and delivered | 13 of 13 added | 16 |
| Dropped | 0 | 0 |
| Carried undelivered | 0 | 0 |

Points here are the sizes the plan recorded: a unit resized since keeps its planned size and
shows its current size below, and an added unit is sized when it is added. Added units are work
outside the plan and are never counted as delivering it. Points delivered at their current
size, plan and added together: 32.

| Unit | Planned points | Points | Outcome | Review rounds |
| --- | --- | --- | --- | --- |
| BG1572 | 1 | 1 | delivered | 1 |
| BG1018 | 1 | 1 | delivered | 1 |
| BG1146 | 1 | 1 | delivered | 1 |
| BG1200 | 1 | 1 | delivered | 1 |
| BG1836 | 1 | 1 | delivered | 1 |
| BG1841 | 1 | 1 | delivered | 1 |
| BG1846 | 1 | 1 | delivered | 1 |
| BG1849 | 1 | 1 | delivered | 3 |
| BG1670 | 1 | 1 | delivered | 2 |
| BG0964 | 1 | 1 | delivered | 1 |
| BG1669 | 1 | 1 | delivered | 1 |
| BG1064 | 1 | 1 | delivered | 1 |
| BG1740 | 1 | 1 | delivered | 1 |
| US1437 | 3 | 3 | delivered | 2 |
| BG1856 | 1 | 1 | added - found by this run's review; fixed here so the release bar of fewer than 50 open bugs holds at the tag; delivered | 1 |
| BG1857 | 2 | 2 | added - found by this run's review; fixed here so the release bar of fewer than 50 open bugs holds at the tag; delivered | 1 |
| BG1858 | 1 | 1 | added - found by this run's review; fixed here so the release bar of fewer than 50 open bugs holds at the tag; delivered | 1 |
| BG1859 | 2 | 2 | added - found by this run's review; fixed here so the release bar of fewer than 50 open bugs holds at the tag; delivered | 1 |
| BG1861 | 2 | 2 | added - found by this run's review; fixed here so the release bar of fewer than 50 open bugs holds at the tag; delivered | 1 |
| BG1862 | 1 | 1 | added - BG1146's test class after the `__main__` guard fails the push gate's hygiene test; fixed here so main can push; delivered | 1 |
| BG1863 | 1 | 1 | added - found by this run's review; fixed here so the release bar of fewer than 50 open bugs holds at the tag; delivered | 1 |
| BG1864 | 1 | 1 | added - found by this run's review; fixed here so the release bar of fewer than 50 open bugs holds at the tag; delivered | 1 |
| BG1865 | 1 | 1 | added - found by this run's review; fixed here so the release bar of fewer than 50 open bugs holds at the tag; delivered | 2 |
| BG1855 | 1 | 1 | added - BG1849 converged at round 3; the one remaining gap (the seven-character boundary) is a one-line test pin, closed here; delivered | 1 |
| BG1866 | 1 | 1 | added - RV0030 CODE leg found a Medium fail-open gate; the release bar bars an open Medium, so it is fixed here before the tag; delivered | 2 |
| BG1867 | 1 | 1 | added - BG1866's review found a fourth route to the same Medium fail-open; the release bar bars an open Medium, so it is fixed here before the tag; delivered | 2 |
| BG1868 | 1 | 1 | added - BG1867's review found a third gap in the same carve-out; a three-line fix, closed here before the tag; delivered | 2 |

## Known issues handed over

2 open finding(s) raised in the run, 27 close gap(s), 0 carried unit(s)

| Issue | Priority | Detail |
| --- | --- | --- |
| BG1860 | Low | lessons close still breaks MD032 after an ordered list item or an indented continuation line - not-stop-ship, ruled by orchestrator |
| BG1869 | Low | the review-currency carve-out excuses an added line that merely mentions a close-owned field name - not-stop-ship, ruled by orchestrator |
| unpriced | close gap | BG1572: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1572 --agent A` |
| unpriced | close gap | BG1018: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1018 --agent A` |
| unpriced | close gap | BG1146: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1146 --agent A` |
| unpriced | close gap | BG1200: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1200 --agent A` |
| unpriced | close gap | BG1836: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1836 --agent A` |
| unpriced | close gap | BG1841: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1841 --agent A` |
| unpriced | close gap | BG1846: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1846 --agent A` |
| unpriced | close gap | BG1849: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1849 --agent A` |
| unpriced | close gap | BG1670: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1670 --agent A` |
| unpriced | close gap | BG0964: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG0964 --agent A` |
| unpriced | close gap | BG1669: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1669 --agent A` |
| unpriced | close gap | BG1064: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1064 --agent A` |
| unpriced | close gap | BG1740: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1740 --agent A` |
| unpriced | close gap | US1437: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units US1437 --agent A` |
| unpriced | close gap | BG1856: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1856 --agent A` |
| unpriced | close gap | BG1857: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1857 --agent A` |
| unpriced | close gap | BG1858: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1858 --agent A` |
| unpriced | close gap | BG1859: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1859 --agent A` |
| unpriced | close gap | BG1861: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1861 --agent A` |
| unpriced | close gap | BG1862: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1862 --agent A` |
| unpriced | close gap | BG1863: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1863 --agent A` |
| unpriced | close gap | BG1864: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1864 --agent A` |
| unpriced | close gap | BG1865: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1865 --agent A` |
| unpriced | close gap | BG1855: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1855 --agent A` |
| unpriced | close gap | BG1866: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1866 --agent A` |
| unpriced | close gap | BG1867: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1867 --agent A` |
| unpriced | close gap | BG1868: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1868 --agent A` |

## Sign-off

| Signed by | Date | Fingerprint signed |
| --- | --- | --- |
| Darren Benson | 2026-12-09T12:00:34Z | 60024ff211e729ba |

Signing records the principal, the date and this report's fingerprint against RUN-01M9CSD6.

## Appendix

### Goal judgement

What the close judged against the sprint goal: the goal panel's verdict, each open defect ruled
blocking with its reason, the count of blocking and leavable defects, and the caller-check. The
close refuses on none of them; they are here for the signer to weigh.

| Item | Ruling | Detail |
| --- | --- | --- |
| sprint goal | goal panel | partial over 2 clause(s), 3 seat(s), no seat matched the author; partial: v6.6.1 is tagged and released with fewer than 50 open bugs; partial: every release gate green |
| open defects | defects vs goal | 0 BLOCKING, 48 leavable |
| batch | caller-check | 23 unit(s) of 27 ship a mechanism with no named caller |

### Tokens by model

| Model | Tokens |
| --- | --- |
| mixed | 0 |

Total 0, of which delegated NOT MEASURED - no delegated agent supplied a total, which is not the same fact as no work having been delegated. Coverage: 1 session(s);
read from stamps, with the opening reading taken from the legacy session_token_baseline this run predates the open stamp.

**Effort.** The reasoning effort each unit's agents were dispatched at, as the plan this run was
opened from stamped it: builder inherit (14 units); reviewer inherit (14 units).

**Prices: NOT MEASURED** - the reading holds no priced tokens (consulted sdlc-studio/.config.yaml, .claude/skills/sdlc-studio/templates/model-prices.json)

**Cost by role.** The session's spend by role, each cell as `sprint cost --anatomy` prints it,
from 1fa96419-a991-4f94-a27d-e03a2c6510c9, 78 subagent transcript(s); total agents 1, calls 0, priced 0; not available in dollars, no unpriced model's tokens excluded. Priced in input-equivalent tokens; split is each
part's share of the role's priced cost; context is input + cache write + cache read per call.

| Role | Agents | Calls | Priced tokens | Share | Cache read | Cache write | Output | First context | Avg context |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| orchestrator | 1 | 0 | 0 | not available | not available | not available | not available | not available | not available |
| builder | 0 | 0 | 0 | not available | not available | not available | not available | not available | not available |
| reviewer | 0 | 0 | 0 | not available | not available | not available | not available | not available | not available |
| repair | 0 | 0 | 0 | not available | not available | not available | not available | not available | not available |
| other | 0 | 0 | 0 | not available | not available | not available | not available | not available | not available |

**Spend by role and model.** none.

**Cache-read trend.** Each role's cache-read share in this run, as the Cost by role table states
it, beside its mean over the 5 most recent pages signed before this page was generated that state the role's share, the run's own pages left out. The change is in percentage points; a role no earlier
page measures reads not available, never 0.

| Role | This run | Earlier mean | Change | Runs averaged | Pages averaged |
| --- | --- | --- | --- | --- | --- |
| orchestrator | not available | 75.3% | not available - this run's closing reading states no cache-read share for this role | 5 | RPT0048, RPT0049, RPT0050, RPT0051, RPT0052 |
| builder | not available | 50.7% | not available - this run's closing reading states no cache-read share for this role | 5 | RPT0048, RPT0049, RPT0050, RPT0051, RPT0052 |
| reviewer | not available | 41.0% | not available - this run's closing reading states no cache-read share for this role | 5 | RPT0047, RPT0049, RPT0050, RPT0051, RPT0052 |
| repair | not available | 49.2% | not available - this run's closing reading states no cache-read share for this role | 5 | RPT0045, RPT0047, RPT0048, RPT0050, RPT0052 |
| other | not available | 48.8% | not available - this run's closing reading states no cache-read share for this role | 5 | RPT0045, RPT0046, RPT0047, RPT0048, RPT0052 |

**Cache writes by role.** Each role's cache writes at the run's closing reading, in tokens, split
into growth and re-writes after expiry: growth is a call's cache write within its kind's lifetime of the call before it in its transcript (300 seconds for cache_write_5m, 3,600 seconds for cache_write_1h), and a re-write follows a longer gap and counts the call's whole write, so it overstates by one turn. The re-write share is the role's
re-writes over its cache writes. A role reads not available when any agent in it has a model
call's usage record with no readable timestamp or no message id, and the share of a role that
wrote no cache reads not available, never 0.

| Role | Growth | Re-written after five-minute expiry | Re-written after one-hour expiry | Re-write share |
| --- | --- | --- | --- | --- |
| orchestrator | 0 | 0 | 0 | not available - this role wrote no cache |
| builder | 0 | 0 | 0 | not available - this role wrote no cache |
| reviewer | 0 | 0 | 0 | not available - this role wrote no cache |
| repair | 0 | 0 | 0 | not available - this role wrote no cache |
| other | 0 | 0 | 0 | not available - this role wrote no cache |

### DORA

| Key | This run | Mapping | Elite band | Derived from |
| --- | --- | --- | --- | --- |
| Deployment frequency | 1 | a push to main IS the deployment in this trunk-based repository: there is no separate deploy step, and CI on that commit is what decides whether the change stood up | on demand | forge runs 48276196427 - 1 push-triggered run(s) on main in the run window |
| Lead time for changes | 4h 44m | the span from the run's first commit on main to its last - per-commit lead time is not derived, because the work is committed locally and pushed in batches | under a day | git history - first to last of 76 commit(s) |
| Change failure rate | 0% | a push to main IS the deployment in this trunk-based repository: there is no separate deploy step, and CI on that commit is what decides whether the change stood up; the rate is the share of push-triggered CI runs on main that concluded failure or timed out - a cancelled or skipped run is not a failed deployment | 0-15% | forge runs 48276196427 - 1 deployment(s); 0 failed on none |
| Time to restore | no restore needed | per red streak on main, in creation order, the span from its first failure's conclusion to the conclusion of the first push-triggered run created after it that concluded success, floored at zero; the median over the window's restored streaks, or not restored while the window's last streak is still red | under an hour | forge runs 48276196427 - no push-triggered run on main concluded failure |

### Release change failure rate

NOT MEASURED - every release in the window is still inside the 14-day settling period: 6.5.0, 6.5.1, 6.6.0, 6.6.1; window 2026-09-11 to 2026-12-09 (both days included), 14-day settling period (consulted sdlc-studio/reports/releases.jsonl)

### Calibration

| Rate | Value | Source |
| --- | --- | --- |
| Tokens per point | 205,376 | velocity-record |
| Minutes per point | 33.85 | measured on the newest rows, which name no single model: 3 row(s) newer than RETRO0162 outrank the rows up to it: median of RETRO0163, RETRO0164, RETRO0167 |

**Solution review: NOT MEASURED** - no unit in the run took a solution review (consulted sdlc-studio/reviews/solution-reviews.md)

**Review yield.** What the run's review spend bought, over every unit the delivery review judged
in the run. Rounds count verdict rows, one per seat per round, to two places; the Solution review
section splits its units by group to one place. A REJECT naming two kinds of finding counts under
both. A blocking new finding is a `[new]` marked BLOCKING. A [gap] never blocks, so the gap count is
of REJECTs that named one beside a blocking finding. Regressions caught counts each unit once, so a
regression named again after a failed repair does not count twice.

- Read from sdlc-studio/reviews/critic-verdicts.md
- Units the delivery review judged: 27
- Verdict rows per judged unit: 1.30
- REJECTs: 5, of which 4 name a [regression], 2 a [new] marked BLOCKING and 5 a [gap]
- Units whose REJECTs named a [regression]: 3 of 27, 11.1 per hundred judged units

This run's dollars per point beside the 5 most recent runs signed before this page was generated whose latest such page states a dollars per point, the run's own pages left out. Each earlier figure is shown as its page
filed it, under that run's own meter and price table, and is never re-priced, so part of a
difference can be measurement.

| Run | Report | Signed | Dollars per point | Qualifiers | Source |
| --- | --- | --- | --- | --- | --- |
| RUN-01M8P5VR | RPT0048 | 2026-12-01 | $5.70 | price table effective 2026-11-30 | sdlc-studio/reports/RPT0048.json |
| RUN-01M8SNP2 | RPT0049 | 2026-12-03 | $2.30 | price table effective 2026-11-30 | sdlc-studio/reports/RPT0049.json |
| RUN-01M8XZ1C | RPT0050 | 2026-12-05 | $4.98 | price table effective 2026-11-30 | sdlc-studio/reports/RPT0050.json |
| RUN-01M93MJX | RPT0051 | 2026-12-05 | $3.58 | price table effective 2026-11-30 | sdlc-studio/reports/RPT0051.json |
| RUN-01M96Y8T | RPT0052 | 2026-12-08 | $2.77 | price table effective 2026-11-30 | sdlc-studio/reports/RPT0052.json |
| this run | this page | not signed | NOT MEASURED - the reading holds no priced tokens | price table effective 2026-11-30 | this page's Estimates |

### Rulings

Persona seats ruled 0 time(s), 0 of them by citing a
precedent; the operator ruled 0 time(s).

### Waivers in force

no gate stood down for this seal - the log was read and carries no accepted waiver dated inside this report's window

### Lane yield

7 refusal(s) in this run. A refusal is a candidate catch when the next commit changed code or a test from what was refused, paperwork when it changed only artefacts, baselines, indexes or docs, and pending until a commit follows it. The tally is the closing clone's refusal log as the close read it. A measure, not a gate: listing a lane for deletion refuses nothing and
files nothing.

| Lane | Refusals | Candidate catches | Paperwork | Last three runs |
| --- | --- | --- | --- | --- |
| gate | 2 | 1 | 1 | 5 candidate catch(es) over 3 runs |
| links | 3 | 0 | 3 | delete candidate: 7 refusal(s) over 3 runs and no candidate catch |
| markdown | 0 | 0 | 0 | delete candidate: 2 refusal(s) over 3 runs and no candidate catch |
| message-refs | 2 | 0 | 2 | delete candidate: 2 refusal(s) over 3 runs and no candidate catch |
| repo-writes | 0 | 0 | 0 | delete candidate: 5 refusal(s) over 3 runs and no candidate catch |

### Lessons

35 lesson class(es) in force at this close.

| Lesson | Class | State | Hits this run | Hits in total |
| --- | --- | --- | --- | --- |
| LC-001 | mutant never applied | graduating (CR0751) | 0 | 3 |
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
| LC-033 | a bug groomed for a lane names its fragment | active | 0 | 0 |
| LC-034 | the page moves with the corpus | active | 0 | 0 |
| LC-035 | two seats' parallel REJECTs | active | 0 | 0 |
| LC-036 | rehearse through the gate host | active | 0 | 0 |
| LC-037 | the cut carries its exemption | active | 0 | 0 |
| LC-038 | Verify lines before the brief | active | 0 | 0 |
| LC-039 | rehearse the commit's own selection | active | 0 | 0 |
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
| LC-051 | a spec claim pins its own row | active | 1 | 1 |
| LC-052 | a diff parser reads hunk structure | active | 0 | 0 |

### Not measured

Close checklist rows this run gave nothing to measure. Nothing is known to be wrong, so none is
a known issue; nothing is known to be right, so none reads as done.

| Row | State | Why |
| --- | --- | --- |
| cost: Cost, velocity and estimate accuracy | not measured | no per-unit telemetry, no measured run total and no supplied sprint total, so what this sprint cost is not attributable - which is not zero |
