# Sprint Report: RUN-01M9Y2N9

NOT READY TO SIGN: 1 item(s): goal-judged

Answer each, or waive it on the record: `decisions.py waive --subject rule:sprint-checklist:<item> --rationale '<why>' --authorised-by '<the operator>'`.

## Goal

Every open bug is fixed, leaving the v6.7 release a clean base for its three CRs.

**Verdict: Judged partial** - 49 of the batch's units reached their terminal status on an independent review, but four were carried at the review cap (BG1971 as BG2048, BG1989 as BG2049, BG2000 as BG2057, BG2031 as BG2059) and the run's reviews filed new Low findings, so 28 bugs stay open: the base is cleaner, not clean.

> **Run:** 2026-12-15T23:56:22Z to 2026-12-16T14:07:16Z (14.2h)
> **Verified on:** fbeafaf8a59a9203d093d2b83c20553936310f14   **Fingerprint:** 9cd222cddc40018c

## Estimates

How far the plan's forecast was from what the run took. Points are compared over the
delivered units; minutes over the units' own measured minutes, summed over the units that also
carry a forecast; tokens over the whole run. The run's wall-clock span stands on its own
line with no ratio. Ratio is actual over forecast.

| Measure | Forecast | Actual | Ratio | Over |
| --- | --- | --- | --- | --- |
| Points | 65 | 65 | 1.0x | 49 of 49 delivered unit(s) |
| Minutes | 2168.0 | 6798.7 | 3.14x | measured active minutes (spans or agent minutes) against their forecast, over the 48 of 49 unit(s) planned or added and not dropped that carry both |
| Wall-clock span | 1755.0 | 850.9 | 0.48x | the run's minutes, start to end, so waiting counts; never compared with the Minutes row's active work; forecast: the plan's points over points per elapsed hour (measured: median points per elapsed hour of RPT0059, RPT0060, RPT0061, RPT0062, RPT0063), never the active-minutes forecast, which the Minutes row compares; forecasts are descriptive: each is the plan's points times a rate measured from earlier runs, and no ratio refuses or warns |
| Priced cost | 99,421,465 | 19,380,760 | 0.19x | priced input-equivalent tokens, the run's headline cost, each component times its weight: input + output + cache write 5,480,936 (input 2,036 x1, output 740,641 x5, cache write 5m 1,610,408 x1.25, cache write 1h 3,127,851 x2, cache read 74,068,072 x0.1); the Tokens row adds the 4,810,955 supplied by 57 delegated agent(s) to that sum, outside this priced figure; read from the main thread only, once per message - a lower bound, since a subagent's transcript was not read; forecast: the plan's points times its priced per point rate (measured: median priced per point of RETRO0173, RETRO0174, RETRO0175, RETRO0176, RETRO0177) |
| Tokens | 13,349,440 | 10,291,891 | NOT MEASURED - withheld - delegated spend not measured for every unit: BG2033, BG2050 supplied no agent total, so the actual undercounts the work the forecast covers; each lane records its builder's total with `sprint lane return --tokens N` | the whole run: forecast over 49 of 49 unit(s) planned or added and not dropped; actual is the main-thread meter plus 57 delegated agent(s)' reported totals, split in the appendix |
| Priced per point | 1,529,561 | 298,166 | 0.19x | the Priced cost row over the 65 point(s) of the 49 delivered unit(s), in priced input-equivalent tokens per point; forecast: the plan's points times its priced per point rate (measured: median priced per point of RETRO0173, RETRO0174, RETRO0175, RETRO0176, RETRO0177) |
| Dollar cost | $397.68 | $113.90 | 0.29x | estimated US dollars: each model's own components in the Priced cost row times that model's list prices; price table effective 2026-11-30; covers 100.0% of the priced tokens; adds the totals of 57 delegated agent(s) read from their own transcripts, each model at its own prices; forecast: the plan's priced forecast at claude-opus-5-5's input price per million, price table effective 2026-11-30 |
| Dollars per point | $6.12 | $1.75 | 0.29x | the Dollar cost row over the 65 point(s) of the 49 delivered unit(s); price table effective 2026-11-30; forecast: the plan's priced forecast at claude-opus-5-5's input price per million, price table effective 2026-11-30 |

Each cell names its source. A figure labelled agent minutes or agent tokens sums the agent
totals tagged to that unit; an unlabelled one is measured over the unit's own open span. The
actual on the Minutes row above sums these minutes over the units that also carry a forecast;
spans of units open at the same time overlap, so that sum can exceed the wall-clock span.

| Unit | Dollars | Forecast minutes | Minutes | Forecast tokens | Tokens | Priced |
| --- | --- | --- | --- | --- | --- | --- |
| US1448 | $1.49 estimated | 67.7 | 150.8 | 410,752 | 99,629 agent tokens | 478,141 priced |
| BG1945 | $5.51 estimated | 67.7 | 833.6 | 410,752 | 557,146 agent tokens | 1,989,317 priced |
| BG1968 | $1.11 estimated | 33.9 | 51.6 | 205,376 | 84,149 agent tokens | 335,786 priced |
| BG1972 | $0.3735 estimated | 33.9 | 136.5 | 205,376 | 71,908 agent tokens | 204,356 priced |
| BG1974 | $2.52 estimated | 67.7 | 143.9 | 410,752 | 160,971 agent tokens | 774,848 priced |
| BG1975 | $0.7637 estimated | 33.9 | 224.6 | 205,376 | 60,971 agent tokens | 227,196 priced |
| BG1976 | $1.37 estimated | 67.7 | 201.8 | 410,752 | 96,627 agent tokens | 420,393 priced |
| BG1977 | $1.50 estimated | 67.7 | 221.4 | 410,752 | 102,670 agent tokens | 477,869 priced |
| BG1978 | $1.35 estimated | 33.9 | 221.8 | 205,376 | 97,386 agent tokens | 411,552 priced |
| BG1980 | $2.23 estimated | 33.9 | 66.0 | 205,376 | 146,581 agent tokens | 718,295 priced |
| BG1982 | $1.02 estimated | 33.9 | 15.6 | 205,376 | 75,415 agent tokens | 316,389 priced |
| BG1983 | $0.5340 estimated | 33.9 | 166.1 | 205,376 | 45,955 agent tokens | 154,047 priced |
| BG1984 | $0.4938 estimated | 33.9 | 59.9 | 205,376 | 43,180 agent tokens | 143,799 priced |
| BG1985 | $0.7095 estimated | 33.9 | 50.9 | 205,376 | 55,868 agent tokens | 217,467 priced |
| BG1986 | $0.7195 estimated | 33.9 | 166.3 | 205,376 | 57,507 agent tokens | 214,862 priced |
| BG1987 | $1.30 estimated | 33.9 | 122.8 | 205,376 | 94,182 agent tokens | 387,980 priced |
| BG1988 | $1.02 estimated | 33.9 | 128.6 | 205,376 | 91,564 agent tokens | 292,871 priced |
| BG1990 | $0.2847 estimated | 33.9 | 10.9 | 205,376 | 52,587 agent tokens | 156,404 priced |
| BG1991 | $0.9863 estimated | 33.9 | 74.2 | 205,376 | 74,310 agent tokens | 294,501 priced |
| BG1992 | $0.6936 estimated | 33.9 | 50.6 | 205,376 | 58,301 agent tokens | 201,260 priced |
| BG1994 | $0.8919 estimated | 33.9 | 200.1 | 205,376 | 69,323 agent tokens | 262,399 priced |
| BG1995 | $1.44 estimated | 33.9 | 130.8 | 205,376 | 99,532 agent tokens | 440,794 priced |
| BG1996 | $1.29 estimated | 33.9 | 196.1 | 205,376 | 93,240 agent tokens | 393,231 priced |
| BG1997 | $0.9044 estimated | 33.9 | 51.2 | 205,376 | 67,578 agent tokens | 275,848 priced |
| BG1999 | $2.15 estimated | 67.7 | 321.1 | 410,752 | 167,489 agent tokens | 640,527 priced |
| BG2001 | $0.9517 estimated | 33.9 | 126.7 | 205,376 | 74,541 agent tokens | 273,688 priced |
| BG2004 | $1.33 estimated | 33.9 | 67.3 | 205,376 | 95,661 agent tokens | 407,100 priced |
| BG2005 | $1.15 estimated | 33.9 | 74.2 | 205,376 | 84,964 agent tokens | 353,014 priced |
| BG2006 | $1.98 estimated | 67.7 | 161.0 | 410,752 | 125,600 agent tokens | 639,908 priced |
| BG2007 | $1.45 estimated | 33.9 | 161.3 | 205,376 | 103,299 agent tokens | 440,541 priced |
| BG2008 | $1.11 estimated | 33.9 | 82.2 | 205,376 | 82,975 agent tokens | 330,981 priced |
| BG2009 | $0.3079 estimated | 33.9 | 308.6 | 205,376 | 59,121 agent tokens | 169,451 priced |
| BG2011 | $1.47 estimated | 67.7 | 18.6 | 410,752 | 105,916 agent tokens | 449,955 priced |
| BG2022 | $2.46 estimated | 67.7 | 84.4 | 410,752 | 151,745 agent tokens | 822,794 priced |
| BG2023 | $1.76 estimated | 67.7 | 66.7 | 410,752 | 120,217 agent tokens | 564,744 priced |
| BG2024 | $0.5417 estimated | 33.9 | 285.0 | 205,376 | 95,444 agent tokens | 313,536 priced |
| BG2025 | $1.46 estimated | 67.7 | 124.3 | 410,752 | 104,671 agent tokens | 436,145 priced |
| BG2026 | $1.30 estimated | 33.9 | 21.1 | 205,376 | 90,112 agent tokens | 398,196 priced |
| BG2027 | $1.54 estimated | 33.9 | 224.2 | 205,376 | 106,206 agent tokens | 482,905 priced |
| BG2028 | $1.40 estimated | 33.9 | 101.2 | 205,376 | 100,762 agent tokens | 434,678 priced |
| BG2029 | $1.29 estimated | 33.9 | 14.2 | 205,376 | 92,302 agent tokens | 398,186 priced |
| BG2030 | $0.6740 estimated | 67.7 | 134.0 | 410,752 | 102,499 agent tokens | 415,670 priced |
| BG2033 | NOT MEASURED - no agent returned for it was priced from its own transcript | 33.9 | NOT MEASURED - its span opened at 2026-12-16T00:03:24Z is still open (a lane briefed and never returned, or a unit not yet finished), so its time is unknown, not 0 | 205,376 | NOT MEASURED - its span opened at 2026-12-16T00:03:24Z is still open (a lane briefed and never returned, or a unit not yet finished), so its time is unknown, not 0 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG2033 --agent A` |
| BG2039 | $0.6121 estimated | 33.9 | 566.4 | 205,376 | 50,229 agent tokens | 182,442 priced |
| BG2040 | $0.5524 estimated | 67.7 | 29.7 | 410,752 | 92,548 agent tokens | 322,062 priced |
| BG2041 | $0.4138 estimated | 67.7 | 25.9 | 410,752 | 80,457 agent tokens | 229,495 priced |
| BG2042 | $0.5429 estimated | 67.7 | 59.8 | 410,752 | 86,616 agent tokens | 323,081 priced |
| BG2043 | $0.5047 estimated | 67.7 | 34.0 | 410,752 | 85,415 agent tokens | 294,915 priced |
| BG2050 | NOT MEASURED - no agent returned for it was priced from its own transcript | 33.9 | 30.4 | 205,376 | 1,057,472 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG2050 --agent A` |

## Delivered to plan

| Measure | Units | Points |
| --- | --- | --- |
| Planned | 50 | 64 |
| Delivered of the plan | 43 | 55 |
| Added mid-run and delivered | 6 of 6 added | 10 |
| Dropped | 7 | 9 |
| Carried undelivered | 0 | 0 |

Points here are the sizes the plan recorded: a unit resized since keeps its planned size and
shows its current size below, and an added unit is sized when it is added. Added units are work
outside the plan and are never counted as delivering it. Points delivered at their current
size, plan and added together: 65.

| Unit | Planned points | Points | Outcome | Review rounds |
| --- | --- | --- | --- | --- |
| US1448 | 2 | 2 | delivered | 1 |
| BG1945 | 2 | 2 | delivered | 2 |
| BG1968 | 1 | 1 | delivered | 1 |
| BG1971 | 2 | 2 | dropped - carried at the review cap: BG2048 | 0 |
| BG1972 | 1 | 1 | delivered | 2 |
| BG1974 | 2 | 2 | delivered | 1 |
| BG1975 | 1 | 1 | delivered | 1 |
| BG1976 | 2 | 2 | delivered | 2 |
| BG1977 | 2 | 2 | delivered | 1 |
| BG1978 | 1 | 1 | delivered | 1 |
| BG1980 | 1 | 1 | delivered | 1 |
| BG1982 | 1 | 1 | delivered | 1 |
| BG1983 | 1 | 1 | delivered | 1 |
| BG1984 | 1 | 1 | delivered | 1 |
| BG1985 | 1 | 1 | delivered | 1 |
| BG1986 | 1 | 1 | delivered | 1 |
| BG1987 | 1 | 1 | delivered | 2 |
| BG1988 | 1 | 1 | delivered | 1 |
| BG1989 | 1 | 1 | dropped - carried at the review cap: BG2049 | 2 |
| BG1990 | 1 | 1 | delivered | 1 |
| BG1991 | 1 | 1 | delivered | 1 |
| BG1992 | 1 | 1 | delivered | 1 |
| BG1993 | 2 | 2 | dropped - carried at the review cap: BG2040 | 2 |
| BG1994 | 1 | 1 | delivered | 1 |
| BG1995 | 1 | 1 | delivered | 2 |
| BG1996 | 1 | 1 | delivered | 1 |
| BG1997 | 1 | 1 | delivered | 1 |
| BG1998 | 1 | 1 | dropped - finishing in a manual lane alongside the drive (BG2037); re-added once accepted | 0 |
| BG1999 | 2 | 2 | delivered | 2 |
| BG2000 | 1 | 1 | dropped - carried at the review cap: BG2057 | 2 |
| BG2001 | 1 | 1 | delivered | 1 |
| BG2004 | 1 | 1 | delivered | 1 |
| BG2005 | 1 | 1 | delivered | 1 |
| BG2006 | 2 | 2 | delivered | 1 |
| BG2007 | 1 | 1 | delivered | 1 |
| BG2008 | 1 | 1 | delivered | 1 |
| BG2009 | 1 | 1 | delivered | 1 |
| BG2011 | 2 | 2 | delivered | 1 |
| BG2022 | 2 | 2 | delivered | 1 |
| BG2023 | 2 | 2 | delivered | 2 |
| BG2024 | 1 | 1 | delivered | 1 |
| BG2025 | 2 | 2 | delivered | 1 |
| BG2026 | 1 | 1 | delivered | 1 |
| BG2027 | 1 | 1 | delivered | 2 |
| BG2028 | 1 | 1 | delivered | 1 |
| BG2029 | 1 | 1 | delivered | 1 |
| BG2030 | 2 | 2 | delivered | 1 |
| BG2031 | 1 | 1 | dropped - carried at the review cap: BG2059 | 2 |
| BG2032 | 1 | 1 | dropped - carried at the review cap: BG2044 | 2 |
| BG2033 | 1 | 1 | delivered | 1 |
| BG2039 | 1 | 1 | added - regression from BG2026 in this run: main's release-notes test is red until it lands; delivered | 1 |
| BG2040 | 2 | 2 | added - carries BG1993 at the review cap; main's noise-budget test is red until it lands; delivered | 1 |
| BG2041 | 2 | 2 | added - regression this run landed on main; main's tools suite is red until it lands; delivered | 1 |
| BG2042 | 2 | 2 | added - regression this run landed on main; main's tools suite is red until it lands; delivered | 1 |
| BG2043 | 2 | 2 | added - regression this run landed on main; main's tools suite is red until it lands; delivered | 1 |
| BG2050 | 1 | 1 | added - Found on agentbox01 (git 2.43) when BG2030's landing was refused: two review-currency tests pin git's newer Z date form, so every commit selecting the module is refused on this host. A 1-point fix that unblocks the run's remaining landings.; delivered | 2 |

## Known issues handed over

21 open finding(s) raised in the run, 5 close gap(s), 0 carried unit(s); 6 handed to the next run, 20 Low left in the backlog for the next planned sweep. Filed bugs by origin: regression 12, gap 6, pre-existing 8, unrecorded 0.

### For the next run

| Issue | Priority | Detail |
| --- | --- | --- |
| CR0791 | Medium | Prevent or retire lesson LC-033 (a bug groomed for a lane names its fragment) - deferred, ruled by Claude for Darren Benson (operator), under D0732 and D0733 |
| cache-read | close gap | RETRO0178: other's cache-read share 35.9% is 18.5 points below its mean 54.4% over 5 signed page(s) (RPT0059, RPT0060, RPT0061, RPT0062, RPT0063), more than 10. The retro names other under `## Cost` |
| retro-validate | close gap | - missing cache-read cause - the close recorded other's cache-read share 35.9%, -18.5 points against its mean 54.4% over 5 signed page(s), more than 10 down: add a `## Cost` bullet naming other that says why |
| gate | close gap | retro: batch retro RETRO0178 incomplete - missing cache-read cause - the close recorded other's cache-read share 35.9%, -18.5 points against its mean 54.4% over 5 signed page(s), more than 10 down: add a `## Cost` bullet naming other that says why |
| unpriced | close gap | BG2033: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG2033 --agent A` |
| unpriced | close gap | BG2050: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG2050 --agent A` |

### Low, left in the backlog for the next planned sweep

| Issue | Priority | Detail |
| --- | --- | --- |
| BG2036 | Low | `test_lane_land`'s several-units transcript split test flaked on CI: land exited 0 but priced no return - deferred, ruled by Claude for Darren Benson (operator), under D0732 and D0733 |
| BG2037 | Low | sprint drive builds a unit that sprint decision defer --block holds Blocked - deferred, ruled by Claude for Darren Benson (operator), under D0732 and D0733 |
| BG2038 | Low | `reconcile._owned_columns` calls `conventions.status_column`, which has never existed, so status aliases are never kept out of field projection - deferred, ruled by Claude for Darren Benson (operator), under D0732 and D0733 |
| BG2044 | Low | BG2032 did not converge in review: round 2 REJECT findings - deferred, ruled by Claude for Darren Benson (operator), under D0732 and D0733 |
| BG2045 | Low | drive's paperwork commit is refused by repo-writes while its own parallel builders write under the lane worktrees - deferred, ruled by Claude for Darren Benson (operator), under D0732 and D0733 |
| BG2046 | Low | lane builders omit the Changelog: none line and the Refs trailers, so their lands are refused on message-refs - deferred, ruled by Claude for Darren Benson (operator), under D0732 and D0733 |
| BG2047 | Low | critic record refuses verdict-file findings in the forms reviewers write: a trailing origin tag, an escaped semicolon, a tag on a new line - deferred, ruled by Claude for Darren Benson (operator), under D0732 and D0733 |
| BG2048 | Low | BG1971 did not converge in review: round 2 REJECT findings - deferred, ruled by Claude for Darren Benson (operator), under D0732 and D0733 |
| BG2049 | Low | BG1989 did not converge in review: round 2 REJECT findings - deferred, ruled by Claude for Darren Benson (operator), under D0732 and D0733 |
| BG2051 | Low | BG0792 AC1 still states the 300 s release ceiling that BG1998 moved to 900 - deferred, ruled by Claude for Darren Benson (operator), under D0732 and D0733 |
| BG2052 | Low | The lane-land verify ceiling of 300 s records no measurement, so a slow criterion reads red at landing - deferred, ruled by Claude for Darren Benson (operator), under D0732 and D0733 |
| BG2053 | Low | BG2050's `_utc_stamp` names the wrong git version and leaves two branches unpinned - deferred, ruled by Claude for Darren Benson (operator), under D0732 and D0733 |
| BG2054 | Low | sprint breakdown tracebacks on a sprint-plan.json that is valid JSON but not an object - deferred, ruled by Claude for Darren Benson (operator), under D0732 and D0733 |
| BG2055 | Low | No test pins an `SDLC_VERIFY_TIMEOUT` override above the release gate's 900 s default - deferred, ruled by Claude for Darren Benson (operator), under D0732 and D0733 |
| BG2056 | Low | The carve-out reader excuses a key after a non-1 item that follows a lazy line under an unclosed comment item - deferred, ruled by Claude for Darren Benson (operator), under D0732 and D0733 |
| BG2057 | Low | BG2000 did not converge in review: round 2 REJECT findings - deferred, ruled by Claude for Darren Benson (operator), under D0732 and D0733 |
| BG2058 | Low | The carve-out reader opens a non-1 ordered list under paragraph text that does not start with a letter or digit - deferred, ruled by Claude for Darren Benson (operator), under D0732 and D0733 |
| BG2059 | Low | BG2031 did not converge in review: round 2 REJECT findings - deferred, ruled by Claude for Darren Benson (operator), under D0732 and D0733 |
| BG2060 | Low | A unit reviewed while dropped from the batch and then re-added reads unreviewed at the close - deferred, ruled by Claude for Darren Benson (operator), under D0732 and D0733 |
| BG2061 | Low | BG1971 re-created the shipped BG1927 fragment, and no check stops a consumed fragment coming back - deferred, ruled by Claude for Darren Benson (operator), under D0732 and D0733 |

## Sign-off

| Signed by | Date | Fingerprint signed |
| --- | --- | --- |
| not yet signed | not yet signed | not yet signed |

Signing records the principal, the date and this report's fingerprint against RUN-01M9Y2N9.

## Appendix

### Goal judgement

What the close judged against the sprint goal: the goal panel's verdict, each open defect ruled
blocking with its reason, the count of blocking and leavable defects, and the caller-check. The
close refuses on none of them; they are here for the signer to weigh.

| Item | Ruling | Detail |
| --- | --- | --- |
| sprint goal | goal panel | UNANSWERED over 1 clause(s), 3 seat(s), no seat matched the author; UNANSWERED (3 seat(s) silent): Every open bug is fixed, leaving the v6.7 release a clean base for its three CRs. |
| open defects | defects vs goal | 0 BLOCKING, 26 leavable |
| batch | caller-check | 41 unit(s) of 49 ship a mechanism with no named caller |

### Tokens by model

| Model | Tokens |
| --- | --- |
| claude-opus-5-5 | 2,630,159 |
| claude-sonnet-5-5 | 500,478 |
| mixed | 2,350,299 |

Total 10,291,891, of which delegated 4,810,955. Coverage: 57 session(s);
read from stamps.

**Effort.** The reasoning effort each unit's agents were dispatched at, as the plan this run was
opened from stamped it: builder inherit (50 units); reviewer inherit (50 units).

**Prices.** Each model the Dollar cost row priced, at the prices this page was filed with (its
own price table), in US dollars per million tokens, beside that model's dollars.

| Model | Input | Output | Cache write 5m | Cache write 1h | Cache read | Effective | Source | Dollars |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| claude-opus-5-5 | $4.00 | $20.00 | $5.00 | $8.00 | $0.20 | 2026-11-06 | <https://platform.claude.com/docs/en/about-claude/pricing> (Model pricing table, read 2026-11-06) | $101.19 |
| claude-sonnet-5-5 | $2.00 | $10.00 | $2.50 | $4.00 | $0.10 | 2026-11-06 | <https://platform.claude.com/docs/en/about-claude/pricing> (Model pricing table, read 2026-11-06) | $12.71 |

**Cost by role.** The session's spend by role, each cell as `sprint cost --anatomy` prints it,
from ca5e8144-6c0d-5ed8-a8fb-2f6f5e62d2ce, 13 subagent transcript(s); total agents 14, calls 428, priced 8,480,769; $21.44 in dollars, no unpriced model's tokens excluded. Priced in input-equivalent tokens; split is each
part's share of the role's priced cost; context is input + cache write + cache read per call.

| Role | Agents | Calls | Priced tokens | Share | Cache read | Cache write | Output | First context | Avg context |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| orchestrator | 1 | 155 | 3,726,664 | 43.9% | 76.2% | 14.0% | 9.8% | 47,621 | 184,895 |
| builder | 0 | 0 | 0 | 0.0% | not available | not available | not available | not available | not available |
| reviewer | 0 | 0 | 0 | 0.0% | not available | not available | not available | not available | not available |
| repair | 0 | 0 | 0 | 0.0% | not available | not available | not available | not available | not available |
| other | 13 | 273 | 4,754,106 | 56.1% | 35.9% | 42.3% | 21.7% | 28,858 | 68,493 |

**Spend by role and model.** orchestrator on claude-opus-5-5: 28,732,060 tokens, $9.23; other on claude-opus-5-5: 11,827,852 tokens, $8.83; other on claude-sonnet-5-5: 7,077,031 tokens, $3.39.

**Cache-read trend.** Each role's cache-read share in this run, as the Cost by role table states
it, beside its mean over the 5 most recent pages signed before this page was generated that state the role's share, the run's own pages left out. The change is in percentage points; a role no earlier
page measures reads not available, never 0.

| Role | This run | Earlier mean | Change | Runs averaged | Pages averaged |
| --- | --- | --- | --- | --- | --- |
| orchestrator | 76.2% | 84.0% | -7.8 points | 5 | RPT0059, RPT0060, RPT0061, RPT0062, RPT0063 |
| builder | not available | 50.4% | not available - this run's closing reading states no cache-read share for this role | 5 | RPT0051, RPT0052, RPT0057, RPT0058, RPT0061 |
| reviewer | not available | 41.0% | not available - this run's closing reading states no cache-read share for this role | 5 | RPT0047, RPT0049, RPT0050, RPT0051, RPT0052 |
| repair | not available | 48.3% | not available - this run's closing reading states no cache-read share for this role | 5 | RPT0047, RPT0048, RPT0050, RPT0052, RPT0061 |
| other | 35.9% | 54.4% | -18.5 points | 5 | RPT0059, RPT0060, RPT0061, RPT0062, RPT0063 |

**Cache writes by role.** Each role's cache writes at the run's closing reading, in tokens, split
into growth and re-writes after expiry: growth is a call's cache write within its kind's lifetime of the call before it in its transcript (300 seconds for cache_write_5m, 3,600 seconds for cache_write_1h), and a re-write follows a longer gap and counts the call's whole write, so it overstates by one turn. The re-write share is the role's
re-writes over its cache writes. A role reads not available when any agent in it has a model
call's usage record with no readable timestamp or no message id, and the share of a role that
wrote no cache reads not available, never 0.

| Role | Growth | Re-written after five-minute expiry | Re-written after one-hour expiry | Re-write share |
| --- | --- | --- | --- | --- |
| orchestrator | 260,069 | 0 | 0 | 0.0% |
| builder | 0 | 0 | 0 | not available - this role wrote no cache |
| reviewer | 0 | 0 | 0 | not available - this role wrote no cache |
| repair | 0 | 0 | 0 | not available - this role wrote no cache |
| other | 953,259 | 657,149 | 0 | 40.8% |

### DORA

| Key | This run | Mapping | Elite band | Derived from |
| --- | --- | --- | --- | --- |
| Deployment frequency | 1 | a push to main IS the deployment in this trunk-based repository: there is no separate deploy step, and CI on that commit is what decides whether the change stood up | on demand | forge runs 49681561385 - 1 push-triggered run(s) on main in the run window |
| Lead time for changes | 13h 39m | the span from the run's first commit on main to its last - per-commit lead time is not derived, because the work is committed locally and pushed in batches | under a day | git history - first to last of 119 commit(s) |
| Change failure rate | 0% | a push to main IS the deployment in this trunk-based repository: there is no separate deploy step, and CI on that commit is what decides whether the change stood up; the rate is the share of push-triggered CI runs on main that concluded failure or timed out - a cancelled or skipped run is not a failed deployment | 0-15% | forge runs 49681561385 - 1 deployment(s); 0 failed on none |
| Time to restore | no restore needed | per red streak on main, in creation order, the span from its first failure's conclusion to the conclusion of the first push-triggered run created after it that concluded success, floored at zero; the median over the window's restored streaks, or not restored while the window's last streak is still red | under an hour | forge runs 49681561385 - no push-triggered run on main concluded failure |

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
- Units the delivery review judged: 54
- Verdict rows per judged unit: 1.26
- REJECTs: 17, of which 7 name a [regression], 12 a [new] marked BLOCKING and 16 a [gap]
- Units whose REJECTs named a [regression]: 4 of 54, 7.4 per hundred judged units

This run's dollars per point beside the 5 most recent runs signed before this page was generated whose latest such page states a dollars per point, the run's own pages left out. Each earlier figure is shown as its page
filed it, under that run's own meter and price table, and is never re-priced, so part of a
difference can be measurement.

| Run | Report | Signed | Dollars per point | Qualifiers | Source |
| --- | --- | --- | --- | --- | --- |
| RUN-01M9RZ6R | RPT0059 | 2026-12-14 | $3.17 | price table effective 2026-11-30 | sdlc-studio/reports/RPT0059.json |
| RUN-01M9SYPR | RPT0060 | 2026-12-14 | $7.06 | price table effective 2026-11-30 | sdlc-studio/reports/RPT0060.json |
| RUN-01M9T50K | RPT0061 | 2026-12-15 | $4.50 | price table effective 2026-11-30 | sdlc-studio/reports/RPT0061.json |
| RUN-01M9WQJZ | RPT0062 | 2026-12-15 | $1.99 | price table effective 2026-11-30 | sdlc-studio/reports/RPT0062.json |
| RUN-01M9WXY2 | RPT0063 | 2026-12-15 | $4.05 | price table effective 2026-11-30 | sdlc-studio/reports/RPT0063.json |
| this run | this page | not signed | $1.75 | price table effective 2026-11-30 | this page's Estimates |

### Rulings

Persona seats ruled 0 time(s), 0 of them by citing a
precedent; the operator ruled 2 time(s).

### Waivers in force

1 gate(s) were not holding when this page was derived

- **D0533** - rule:sprint-checklist:goal-seat-reviewed (2026-11-18T19:22:52+00:00): Run seventeen's goal was never seat-reviewed before the plan: the review on record was of an earlier run's goal, and sprint plan printed advice and opened the run (BG1601). The window closed at the plan, so the operator authorised this waiver on 2026-11-18 to record the process failure; it is not a judgement that the review was unneeded. [kind: expired] [authorised by: Darren Benson]

### Lane yield

15 refusal(s) in this run. A refusal is a candidate catch when the next commit changed code or a test from what was refused, paperwork when it changed only artefacts, baselines, indexes or docs, and pending until a commit follows it. The tally is the closing clone's refusal log as the close read it. A measure, not a gate: listing a lane for deletion refuses nothing and
files nothing.

| Lane | Refusals | Candidate catches | Paperwork | Last three runs |
| --- | --- | --- | --- | --- |
| gate | 5 | 0 | 5 | delete candidate: 5 refusal(s) over 3 runs and no candidate catch |
| markdown | 0 | 0 | 0 | delete candidate: 1 refusal(s) over 3 runs and no candidate catch |
| repo-writes | 10 | 3 | 7 | 3 candidate catch(es) over 3 runs |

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
| LC-033 | a bug groomed for a lane names its fragment | graduating (CR0791) | 1 | 2 |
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
| LC-051 | a spec claim pins its own row | graduating (CR0784) | 1 | 4 |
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
| LC-069 | a supported state change is tested through every consumer | active | 1 | 1 |
