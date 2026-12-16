# Sprint Report: RUN-01M9ZQN0

READY TO SIGN

## Goal

Agents start sessions from one dashboard, lane briefs carry the goal and cap hand-backs, and run costs lead in dollars.

**Verdict: Judged achieved** - All 21 units landed with an independent APPROVE. A three-seat panel run on main found: status.py start prints one digest and dashboard --brief one line; the lane brief opens with the sprint goal and caps the hand-back at three lines and about 120 words, with lane land enforcing QUESTION; cost --anatomy and the report lead with price-table dollars and name priced a comparison unit. Caveats filed as BG2076 (stale in-flight ledger, lane agents unattributed by role).

**Cost:** $66.17, $1.10 per point; previous signed run RUN-01M9Y2N9: $113.90, $1.81 per point

> **Run:** 2026-12-16T15:35:43Z to 2026-12-16T22:27:40Z (6.9h)
> **Verified on:** 088cb15367f8203886ee282e0e9f4aacb3c9b45e   **Fingerprint:** 5433543f9a26a5bf

## Estimates

How far the plan's forecast was from what the run took. Points are compared over the
delivered units; minutes over the units' own measured minutes, summed over the units that also
carry a forecast; tokens over the whole run. The run's wall-clock span stands on its own
line with no ratio. Ratio is actual over forecast.

| Measure | Forecast | Actual | Ratio | Over |
| --- | --- | --- | --- | --- |
| Points | 63 | 60 | 0.95x | 21 of 21 delivered unit(s) |
| Minutes | 2133.0 | 2107.9 | 0.99x | measured active minutes (spans or agent minutes) against their forecast, over the 21 of 21 unit(s) planned or added and not dropped that carry both |
| Wall-clock span | 1701.0 | 411.9 | 0.24x | the run's minutes, start to end, so waiting counts; never compared with the Minutes row's active work; forecast: the plan's points over points per elapsed hour (measured: median points per elapsed hour of RPT0060, RPT0061, RPT0062, RPT0063, RPT0064), never the active-minutes forecast, which the Minutes row compares; forecasts are descriptive: each is the plan's points times a rate measured from earlier runs, and no ratio refuses or warns |
| Dollar cost | $385.45 | $66.17 | 0.17x | estimated US dollars: each model's own components in the Priced (comparison unit) row times that model's list prices; price table effective 2026-11-30; covers 100.0% of the priced tokens; forecast: the plan's priced forecast at claude-opus-5-5's input price per million, price table effective 2026-11-30 |
| Dollars per point | $6.12 | $1.10 | 0.18x | the Dollar cost row over the 60 point(s) of the 21 delivered unit(s); price table effective 2026-11-30; forecast: the plan's priced forecast at claude-opus-5-5's input price per million, price table effective 2026-11-30 |
| Priced (comparison unit) | 96,362,343 | 30,507,598 | 0.32x | priced input-equivalent tokens, a fixed-weight comparison unit, not the run's cost, each component times its weight: input + output + cache write 7,991,292 (input 3,226 x1, output 975,150 x5, cache write 5m 6,538,010 x1.25, cache write 1h 474,906 x2, cache read 165,062,976 x0.1); the sum is the Tokens row; read from the main thread and every subagent transcript, once per message; forecast: the plan's points times its priced per point rate (measured: median priced per point of RETRO0173, RETRO0174, RETRO0175, RETRO0176, RETRO0177) |
| Tokens | 12,938,688 | 7,991,292 | 0.62x | the whole run: forecast over 21 of 21 unit(s) planned or added and not dropped; actual is the run meter, which reads the main thread and every subagent transcript, so the subagents are already in the reading |
| Priced per point | 1,529,561 | 508,460 | 0.33x | the Priced (comparison unit) row over the 60 point(s) of the 21 delivered unit(s), in priced input-equivalent tokens per point; forecast: the plan's points times its priced per point rate (measured: median priced per point of RETRO0173, RETRO0174, RETRO0175, RETRO0176, RETRO0177) |

Each cell names its source. A figure labelled agent minutes or agent tokens sums the agent
totals tagged to that unit; an unlabelled one is measured over the unit's own open span. The
actual on the Minutes row above sums these minutes over the units that also carry a forecast;
spans of units open at the same time overlap, so that sum can exceed the wall-clock span.

| Unit | Dollars | Forecast minutes | Minutes | Forecast tokens | Tokens | Priced |
| --- | --- | --- | --- | --- | --- | --- |
| US1449 | NOT MEASURED - no agent returned for it was priced from its own transcript | 101.6 | 61.0 | 616,128 | 680,531 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units US1449 --agent A` |
| US1450 | NOT MEASURED - no agent returned for it was priced from its own transcript | 67.7 | 20.2 | 410,752 | 844,685 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units US1450 --agent A` |
| US1451 | NOT MEASURED - no agent returned for it was priced from its own transcript | 33.9 | 37.8 | 205,376 | 1,337,983 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units US1451 --agent A` |
| US1452 | NOT MEASURED - no agent returned for it was priced from its own transcript | 33.9 | 51.0 | 205,376 | 2,087,784 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units US1452 --agent A` |
| US1453 | NOT MEASURED - no agent returned for it was priced from its own transcript | 169.2 | 101.7 | 1,026,880 | 2,134,878 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units US1453 --agent A` |
| US1454 | NOT MEASURED - no agent returned for it was priced from its own transcript | 101.6 | 63.0 | 616,128 | 1,831,345 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units US1454 --agent A` |
| US1455 | NOT MEASURED - no agent returned for it was priced from its own transcript | 33.9 | 72.1 | 205,376 | 1,654,154 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units US1455 --agent A` |
| US1456 | NOT MEASURED - no agent returned for it was priced from its own transcript | 67.7 | 65.3 | 410,752 | 1,214,750 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units US1456 --agent A` |
| US1457 | NOT MEASURED - no agent returned for it was priced from its own transcript | 101.6 | 102.3 | 616,128 | 2,581,712 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units US1457 --agent A` |
| US1458 | NOT MEASURED - no agent returned for it was priced from its own transcript | 101.6 | 221.4 | 616,128 | 5,077,049 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units US1458 --agent A` |
| US1459 | NOT MEASURED - no agent returned for it was priced from its own transcript | 67.7 | 159.5 | 410,752 | 4,201,578 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units US1459 --agent A` |
| US1460 | NOT MEASURED - no agent returned for it was priced from its own transcript | 101.6 | 162.8 | 616,128 | 2,670,209 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units US1460 --agent A` |
| US1461 | NOT MEASURED - no agent returned for it was priced from its own transcript | 33.9 | 43.7 | 205,376 | 1,869,507 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units US1461 --agent A` |
| US1396 | NOT MEASURED - no agent returned for it was priced from its own transcript | 270.8 | 83.9 | 1,643,008 | 3,322,419 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units US1396 --agent A` |
| US1397 | NOT MEASURED - no agent returned for it was priced from its own transcript | 169.2 | 116.2 | 1,026,880 | 3,306,106 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units US1397 --agent A` |
| US1398 | NOT MEASURED - no agent returned for it was priced from its own transcript | 169.2 | 238.2 | 1,026,880 | 3,519,044 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units US1398 --agent A` |
| US1399 | NOT MEASURED - no agent returned for it was priced from its own transcript | 101.6 | 159.2 | 616,128 | 2,219,924 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units US1399 --agent A` |
| US1251 | NOT MEASURED - no agent returned for it was priced from its own transcript | 169.2 | 50.9 | 1,026,880 | 2,134,177 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units US1251 --agent A` |
| US1252 | NOT MEASURED - no agent returned for it was priced from its own transcript | 101.6 | 151.1 | 616,128 | 2,888,571 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units US1252 --agent A` |
| US1462 | NOT MEASURED - no agent returned for it was priced from its own transcript | 101.6 | 90.6 | 616,128 | 1,480,992 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units US1462 --agent A` |
| BG2063 | NOT MEASURED - no agent returned for it was priced from its own transcript | 33.9 | 56.2 | 205,376 | 412,644 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG2063 --agent A` |

## Delivered to plan

| Measure | Units | Points |
| --- | --- | --- |
| Planned | 19 | 59 |
| Delivered of the plan | 19 | 59 |
| Added mid-run and delivered | 2 of 2 added | 4 |
| Dropped | 0 | 0 |
| Carried undelivered | 0 | 0 |

Points here are the sizes the plan recorded: a unit resized since keeps its planned size and
shows its current size below, and an added unit is sized when it is added. Added units are work
outside the plan and are never counted as delivering it. Points delivered at their current
size, plan and added together: 60.

| Unit | Planned points | Points | Outcome | Review rounds |
| --- | --- | --- | --- | --- |
| US1449 | 3 | 3 | delivered | 1 |
| US1450 | 2 | 2 | delivered | 1 |
| US1451 | 1 | 1 | delivered | 1 |
| US1452 | 1 | 1 | delivered | 1 |
| US1453 | 5 | 5 | delivered | 1 |
| US1454 | 3 | 3 | delivered | 1 |
| US1455 | 1 | 1 | delivered | 1 |
| US1456 | 2 | 2 | delivered | 1 |
| US1457 | 3 | 3 | delivered | 2 |
| US1458 | 3 | 3 | delivered | 2 |
| US1459 | 2 | 2 | delivered | 1 |
| US1460 | 3 | 3 | delivered | 1 |
| US1461 | 1 | 1 | delivered | 1 |
| US1396 | 8 | 5 | delivered | 2 |
| US1397 | 5 | 5 | delivered | 1 |
| US1398 | 5 | 5 | delivered | 2 |
| US1399 | 3 | 3 | delivered | 1 |
| US1251 | 5 | 5 | delivered | 1 |
| US1252 | 3 | 3 | delivered | 2 |
| US1462 | 3 | 3 | added - split from US1396 at the 8-point ceiling US0854 AC1 refuses; carries US1396's former AC2 and AC3; delivered | 1 |
| BG2063 | 1 | 1 | added - regression found on main: US1396's repair c6a66fccb broke older-page re-rendering; must be fixed before the push; delivered | 1 |

## Known issues handed over

13 open finding(s) raised in the run, 21 close gap(s), 0 carried unit(s); 21 handed to the next run, 13 Low left in the backlog for the next planned sweep. Filed bugs by origin: regression 1, gap 12, pre-existing 1, unrecorded 0.

### For the next run

| Issue | Priority | Detail |
| --- | --- | --- |
| unpriced | close gap | US1449: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units US1449 --agent A` |
| unpriced | close gap | US1450: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units US1450 --agent A` |
| unpriced | close gap | US1451: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units US1451 --agent A` |
| unpriced | close gap | US1452: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units US1452 --agent A` |
| unpriced | close gap | US1453: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units US1453 --agent A` |
| unpriced | close gap | US1454: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units US1454 --agent A` |
| unpriced | close gap | US1455: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units US1455 --agent A` |
| unpriced | close gap | US1456: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units US1456 --agent A` |
| unpriced | close gap | US1457: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units US1457 --agent A` |
| unpriced | close gap | US1458: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units US1458 --agent A` |
| unpriced | close gap | US1459: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units US1459 --agent A` |
| unpriced | close gap | US1460: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units US1460 --agent A` |
| unpriced | close gap | US1461: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units US1461 --agent A` |
| unpriced | close gap | US1396: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units US1396 --agent A` |
| unpriced | close gap | US1397: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units US1397 --agent A` |
| unpriced | close gap | US1398: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units US1398 --agent A` |
| unpriced | close gap | US1399: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units US1399 --agent A` |
| unpriced | close gap | US1251: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units US1251 --agent A` |
| unpriced | close gap | US1252: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units US1252 --agent A` |
| unpriced | close gap | US1462: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units US1462 --agent A` |
| unpriced | close gap | BG2063: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG2063 --agent A` |

### Low, left in the backlog for the next planned sweep

| Issue | Priority | Detail |
| --- | --- | --- |
| BG2064 | Low | help/status.md still shows the old four-pillar Visual Dashboard example and a Code table that status.py dashboard no longer prints - deferred, ruled by Claude for Darren Benson (operator), under D0732 and D0733 |
| BG2065 | Low | `repo_map` blast gives a wrong caller line for unparseable Python and for a file holding a form feed - deferred, ruled by Claude for Darren Benson (operator), under D0732 and D0733 |
| BG2066 | Low | The committed evidence-pack-6.6.3.md predates the risk-class grouping and the `evidence_schema` stamp (stale since 583f3f92b) - deferred, ruled by Claude for Darren Benson (operator), under D0732 and D0733 |
| BG2067 | Low | US1252 annex-conformance test leaves three mutants alive: no-priority issue form, the no-delivery Changes row, conditional rows - deferred, ruled by Claude for Darren Benson (operator), under D0732 and D0733 |
| BG2068 | Low | status.py start: not-run line can print in its own output, and the 12-hour window, future records and line order are unpinned - deferred, ruled by Claude for Darren Benson (operator), under D0732 and D0733 |
| BG2069 | Low | Agent-instructions template sits at 4997 of its 5000 characters, and help/init.md still lists the old separate onboarding steps instead of start - deferred, ruled by Claude for Darren Benson (operator), under D0732 and D0733 |
| BG2070 | Low | US1458 brief tests: 400-char goal-cut mutant survives, the 200-char boundary is unpinned, a truncated blast note passes AC2, and the changelog says 'lane brief' for both - deferred, ruled by Claude for Darren Benson (operator), under D0732 and D0733 |
| BG2071 | Low | US1462 cost wording and tests: unpriced-as-$0 mutant survives, role table has no dollars column, reference-retro and sprint-report template still say 'priced cost' - deferred, ruled by Claude for Darren Benson (operator), under D0732 and D0733 |
| BG2072 | Low | lane land question gate: empty Widen Affects, the home-lane isolated check, parenthetical paths and bulleted fields are unpinned or misread - deferred, ruled by Claude for Darren Benson (operator), under D0732 and D0733 |
| BG2073 | Low | US1398 dollar ceiling: resize carry-over, spend early return and re-plan raise fallback untested, and the refusal prints unbounded as '$0.00' - deferred, ruled by Claude for Darren Benson (operator), under D0732 and D0733 |
| BG2074 | Low | US1397 leftovers: US1095 AC1/AC2/AC4 still describe tokens, `cost.baseline_per_point` is a dead key, `run_dollars`' delegated branch is untested - deferred, ruled by Claude for Darren Benson (operator), under D0732 and D0733 |
| BG2075 | Low | US1399 trend basis: revalidate's `trend_basis_rule` line, `page_cost_marks`' value check and the annex's `yield_basis` row are unpinned or wrong - deferred, ruled by Claude for Darren Benson (operator), under D0732 and D0733 |
| BG2076 | Low | A landed lane still reads as in flight in the lane brief and the dashboard, and cost --anatomy puts every lane agent under other - deferred, ruled by Claude for Darren Benson (operator), under D0732 and D0733 |

## Sign-off

| Signed by | Date | Fingerprint signed |
| --- | --- | --- |
| Darren Benson (entered under delegation, authorised by decision D0733) | 2026-12-16T22:29:24Z | 5433543f9a26a5bf |

Signing records the principal, the date and this report's fingerprint against RUN-01M9ZQN0.

## Appendix

### Goal judgement

What the close judged against the sprint goal: the goal panel's verdict, each open defect ruled
blocking with its reason, the count of blocking and leavable defects, and the caller-check. The
close refuses on none of them; they are here for the signer to weigh.

| Item | Ruling | Detail |
| --- | --- | --- |
| sprint goal | goal panel | achieved over 3 clause(s), 3 seat(s), no seat matched the author; achieved: Agents start sessions from one dashboard; achieved: lane briefs carry the goal and cap hand-backs; achieved: run costs lead in dollars |
| open defects | defects vs goal | 0 BLOCKING, 40 leavable |
| batch | caller-check | 21 unit(s) of 21 ship a mechanism with no named caller |

### Tokens by model

| Model | Tokens |
| --- | --- |
| mixed | 7,991,292 |

Total 7,991,292, of which delegated NOT MEASURED - no delegated agent supplied a total, which is not the same fact as no work having been delegated. Coverage: 1 session(s);
read from stamps, with the opening reading taken from the legacy session_token_baseline this run predates the open stamp.

**Effort.** The reasoning effort each unit's agents were dispatched at, as the plan this run was
opened from stamped it: builder inherit (19 units); reviewer inherit (19 units).

**Prices.** Each model the Dollar cost row priced, at the prices this page was filed with (its
own price table), in US dollars per million tokens, beside that model's dollars.

| Model | Input | Output | Cache write 5m | Cache write 1h | Cache read | Effective | Source | Dollars |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| claude-opus-5-5 | $4.00 | $20.00 | $5.00 | $8.00 | $0.20 | 2026-11-06 | <https://platform.claude.com/docs/en/about-claude/pricing> (Model pricing table, read 2026-11-06) | $43.32 |
| claude-sonnet-5-5 | $2.00 | $10.00 | $2.50 | $4.00 | $0.10 | 2026-11-06 | <https://platform.claude.com/docs/en/about-claude/pricing> (Model pricing table, read 2026-11-06) | $22.85 |

**Cost by role.** The session's spend by role, each cell as `sprint cost --anatomy` prints it,
from ca5e8144-6c0d-5ed8-a8fb-2f6f5e62d2ce, 75 subagent transcript(s); total agents 52, calls 1,542, priced 30,507,598; $66.17 in dollars, no unpriced model's tokens excluded. Priced in input-equivalent tokens; split is each
part's share of the role's weighted comparison figure; context is input + cache write + cache read per call.

| Role | Agents | Calls | Priced tokens | Share | Cache read | Cache write | Output | First context | Avg context |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| orchestrator | 1 | 401 | 9,928,043 | 32.5% | 80.6% | 9.6% | 9.8% | 114,130 | 200,845 |
| builder | 0 | 0 | 0 | 0.0% | not available | not available | not available | not available | not available |
| reviewer | 0 | 0 | 0 | 0.0% | not available | not available | not available | not available | not available |
| repair | 0 | 0 | 0 | 0.0% | not available | not available | not available | not available | not available |
| other | 51 | 1,141 | 20,579,555 | 67.5% | 41.3% | 39.7% | 19.0% | 29,301 | 80,228 |

**Spend by role and model.** orchestrator on claude-opus-5-5: 80,733,138 tokens, $23.70; other on claude-opus-5-5: 24,583,694 tokens, $19.62; other on claude-sonnet-5-5: 67,737,436 tokens, $22.85.

**Cache-read trend.** Each role's cache-read share in this run, as the Cost by role table states
it, beside its mean over the 5 most recent pages signed before this page was generated that state the role's share, the run's own pages left out. The change is in percentage points; a role no earlier
page measures reads not available, never 0.

| Role | This run | Earlier mean | Change | Runs averaged | Pages averaged |
| --- | --- | --- | --- | --- | --- |
| orchestrator | 80.6% | 82.7% | -2.1 points | 5 | RPT0060, RPT0061, RPT0062, RPT0063, RPT0064 |
| builder | not available | 50.4% | not available - this run's closing reading states no cache-read share for this role | 5 | RPT0051, RPT0052, RPT0057, RPT0058, RPT0061 |
| reviewer | not available | 41.0% | not available - this run's closing reading states no cache-read share for this role | 5 | RPT0047, RPT0049, RPT0050, RPT0051, RPT0052 |
| repair | not available | 48.3% | not available - this run's closing reading states no cache-read share for this role | 5 | RPT0047, RPT0048, RPT0050, RPT0052, RPT0061 |
| other | 41.3% | 50.3% | -9.0 points | 5 | RPT0060, RPT0061, RPT0062, RPT0063, RPT0064 |

**Cache writes by role.** Each role's cache writes at the run's closing reading, in tokens, split
into growth and re-writes after expiry: growth is a call's cache write within its kind's lifetime of the call before it in its transcript (300 seconds for cache_write_5m, 3,600 seconds for cache_write_1h), and a re-write follows a longer gap and counts the call's whole write, so it overstates by one turn. The re-write share is the role's
re-writes over its cache writes. A role reads not available when any agent in it has a model
call's usage record with no readable timestamp or no message id, and the share of a role that
wrote no cache reads not available, never 0.

| Role | Growth | Re-written after five-minute expiry | Re-written after one-hour expiry | Re-write share |
| --- | --- | --- | --- | --- |
| orchestrator | 474,906 | 0 | 0 | 0.0% |
| builder | 0 | 0 | 0 | not available - this role wrote no cache |
| reviewer | 0 | 0 | 0 | not available - this role wrote no cache |
| repair | 0 | 0 | 0 | not available - this role wrote no cache |
| other | 4,004,466 | 2,533,544 | 0 | 38.8% |

### DORA

| Key | This run | Mapping | Elite band | Derived from |
| --- | --- | --- | --- | --- |
| Deployment frequency | 1 | a push to main IS the deployment in this trunk-based repository: there is no separate deploy step, and CI on that commit is what decides whether the change stood up | on demand | forge runs 49895433559 - 1 push-triggered run(s) on main in the run window |
| Lead time for changes | 6h 19m | the span from the run's first commit on main to its last - per-commit lead time is not derived, because the work is committed locally and pushed in batches | under a day | git history - first to last of 39 commit(s) |
| Change failure rate | 0% | a push to main IS the deployment in this trunk-based repository: there is no separate deploy step, and CI on that commit is what decides whether the change stood up; the rate is the share of push-triggered CI runs on main that concluded failure or timed out - a cancelled or skipped run is not a failed deployment | 0-15% | forge runs 49895433559 - 1 deployment(s); 0 failed on none |
| Time to restore | no restore needed | per red streak on main, in creation order, the span from its first failure's conclusion to the conclusion of the first push-triggered run created after it that concluded success, floored at zero; the median over the window's restored streaks, or not restored while the window's last streak is still red | under an hour | forge runs 49895433559 - no push-triggered run on main concluded failure |

### Release change failure rate

NOT MEASURED - no incident recorded: an incident is an issue whose `## Root Cause` section is written, triaged into the escaped bugs it caused; window 2026-09-18 to 2026-12-16 (both days included), 14-day settling period (consulted sdlc-studio/reports/releases.jsonl)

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
- Units the delivery review judged: 21
- Verdict rows per judged unit: 1.24
- REJECTs: 5, of which 0 name a [regression], 5 a [new] marked BLOCKING and 5 a [gap]
- Units whose REJECTs named a [regression]: 0 of 21, 0.0 per hundred judged units

This run's dollars per point beside the 5 most recent runs signed before this page was generated whose latest such page states a dollars per point, the run's own pages left out. Each earlier figure is shown as its page
filed it, under that run's own meter and price table, and is never re-priced, so part of a
difference can be measurement.

| Run | Report | Signed | Dollars per point | Qualifiers | Basis | Source |
| --- | --- | --- | --- | --- | --- | --- |
| RUN-01M9SYPR | RPT0060 | 2026-12-14 | $7.06 | price table effective 2026-11-30 | - | sdlc-studio/reports/RPT0060.json |
| RUN-01M9T50K | RPT0061 | 2026-12-15 | $4.50 | price table effective 2026-11-30 | - | sdlc-studio/reports/RPT0061.json |
| RUN-01M9WQJZ | RPT0062 | 2026-12-15 | $1.99 | price table effective 2026-11-30 | - | sdlc-studio/reports/RPT0062.json |
| RUN-01M9WXY2 | RPT0063 | 2026-12-15 | $4.05 | price table effective 2026-11-30 | - | sdlc-studio/reports/RPT0063.json |
| RUN-01M9Y2N9 | RPT0064 | 2026-12-16 | $1.81 | price table effective 2026-11-30 | - | sdlc-studio/reports/RPT0064.json |
| this run | this page | not signed | $1.10 | price table effective 2026-11-30 | basis changed: added dollar_cost_lead | this page's Estimates |

### Rulings

Persona seats ruled 0 time(s), 0 of them by citing a
precedent; the operator ruled 0 time(s).

### Waivers in force

no gate stood down for this seal - the log was read and carries no accepted waiver dated inside this report's window

### Lane yield

11 refusal(s) in this run. A refusal is a candidate catch when the next commit changed code or a test from what was refused, paperwork when it changed only artefacts, baselines, indexes or docs, and pending until a commit follows it. The tally is the closing clone's refusal log as the close read it. A measure, not a gate: listing a lane for deletion refuses nothing and
files nothing.

| Lane | Refusals | Candidate catches | Paperwork | Last three runs |
| --- | --- | --- | --- | --- |
| gate | 8 | 0 | 8 | delete candidate: 13 refusal(s) over 3 runs and no candidate catch |
| repo-writes | 3 | 1 | 2 | 4 candidate catch(es) over 3 runs |

### Lessons

51 lesson class(es) in force at this close.

| Lesson | Class | State | Hits this run | Hits in total |
| --- | --- | --- | --- | --- |
| LC-001 | mutant never applied | graduating (CR0751) | 0 | 5 |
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
| LC-033 | a bug groomed for a lane names its fragment | graduating (CR0791) | 0 | 2 |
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
| LC-068 | pin the sentence an upgrade note exists to say | active | 0 | 0 |
| LC-069 | a supported state change is tested through every consumer | active | 0 | 1 |
