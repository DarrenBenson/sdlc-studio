# Sprint Report: RUN-01M96Y8T

READY TO SIGN

## Goal

CI on main runs the full suite in fifteen minutes or less, and v6.6.1 ships six consumer fixes

**Verdict: Judged partial** - CI clause met: three consecutive green Lint runs on main at 8m42s, 11.6 min and 9.8 min (47969815830, 48009097915, 48057342907), against 42.7 min before the shards. Fix clause met in the tree: 15 consumer bugs Fixed (BG1815-BG1828, BG1830) plus US1433-US1436, all on an independent APPROVE. Not met yet: v6.6.1 has not shipped (the tag is the operator's), the 31 commits since 8d7013765 are unpushed so their CI time is unmeasured, and US1429 and BG1829 were carried at the review cap (BG1834, BG1835).

> **Run:** 2026-12-07T00:25:53Z to 2026-12-08T17:02:57Z (40.6h)
> **Verified on:** 88561b1aedd008344e9103f217b8049ff7df8aec   **Fingerprint:** ae61d21733d31a27

## Estimates

How far the plan's forecast was from what the run took. Points are compared over the
delivered units; minutes over the units' own measured minutes, summed over the units that also
carry a forecast; tokens over the whole run. The run's wall-clock span stands on its own
line with no ratio. Ratio is actual over forecast.

| Measure | Forecast | Actual | Ratio | Over |
| --- | --- | --- | --- | --- |
| Points | 78 | 78 | 1.0x | 33 of 33 delivered unit(s) |
| Minutes | 484.0 | 10478.6 | 21.65x | measured active minutes (spans or agent minutes) against their forecast, over the 33 of 33 unit(s) planned or added and not dropped that carry both |
| Wall-clock span | 2808.0 | 2437.1 | 0.87x | the run's minutes, start to end, so waiting counts; never compared with the Minutes row's active work; forecast: the plan's points over points per elapsed hour (measured: median points per elapsed hour of RPT0047, RPT0048, RPT0049, RPT0050, RPT0051), never the active-minutes forecast, which the Minutes row compares; forecasts are descriptive: each is the plan's points times a rate measured from earlier runs, and no ratio refuses or warns |
| Priced cost | 151,244,106 | 95,632,379 | 0.63x | priced input-equivalent tokens, the run's headline cost, each component times its weight: input + output + cache write 15,190,724 (input 10,188 x1, output 3,303,730 x5, cache write 5m 5,400,784 x1.25, cache write 1h 6,476,022 x2, cache read 594,005,171 x0.1); the sum is the Tokens row; read from the main thread and every subagent transcript, once per message; forecast: the plan's points times its priced per point rate (measured: median priced per point of RETRO0159, RETRO0160, RETRO0161, RETRO0162, RETRO0165) |
| Tokens | 16,019,328 | 15,190,724 | 0.95x | the whole run: forecast over 33 of 33 unit(s) planned or added and not dropped; actual is the run meter, which reads the main thread and every subagent transcript, so the subagents are already in the reading and the 52 delegated total(s) supplied are not added |
| Priced per point | 1,939,027 | 1,226,056 | 0.63x | the Priced cost row over the 78 point(s) of the 33 delivered unit(s), in priced input-equivalent tokens per point; forecast: the plan's points times its priced per point rate (measured: median priced per point of RETRO0159, RETRO0160, RETRO0161, RETRO0162, RETRO0165) |
| Dollar cost | $604.98 | $215.98 | 0.36x | estimated US dollars: each model's own components in the Priced cost row times that model's list prices; price table effective 2026-11-30; covers 100.0% of the priced tokens; forecast: the plan's priced forecast at claude-opus-5-5's input price per million, price table effective 2026-11-30 |
| Dollars per point | $7.76 | $2.77 | 0.36x | the Dollar cost row over the 78 point(s) of the 33 delivered unit(s); price table effective 2026-11-30; forecast: the plan's priced forecast at claude-opus-5-5's input price per million, price table effective 2026-11-30 |

Each cell names its source. A figure labelled agent minutes or agent tokens sums the agent
totals tagged to that unit; an unlabelled one is measured over the unit's own open span. The
actual on the Minutes row above sums these minutes over the units that also carry a forecast;
spans of units open at the same time overlap, so that sum can exceed the wall-clock span.

| Unit | Dollars | Forecast minutes | Minutes | Forecast tokens | Tokens | Priced |
| --- | --- | --- | --- | --- | --- | --- |
| US1264 | $1.66 estimated | 18.6 | 215.4 agent minutes | 616,128 | 240,322 agent tokens | 1,095,432 priced |
| US1263 | $1.79 estimated | 31.1 | 77.7 agent minutes | 1,026,880 | 197,418 agent tokens | 1,243,478 priced |
| US1422 | $0.4596 estimated | 6.2 | 49.9 agent minutes | 205,376 | 66,479 agent tokens | 282,466 priced |
| US1423 | $2.59 estimated | 18.6 | 62.6 agent minutes | 616,128 | 236,732 agent tokens | 1,910,647 priced |
| US1425 | $1.67 estimated | 6.2 | 405.1 agent minutes | 205,376 | 240,512 agent tokens | 1,083,436 priced |
| US1426 | $5.10 estimated | 12.4 | 663.0 agent minutes | 410,752 | 583,219 agent tokens | 2,517,151 priced |
| US1424 | $4.81 estimated | 31.1 | 104.3 agent minutes | 1,026,880 | 428,491 agent tokens | 2,675,976 priced |
| US1427 | $1.69 estimated | 18.6 | 196.7 agent minutes | 616,128 | 240,350 agent tokens | 1,105,884 priced |
| US1428 | $9.76 estimated | 31.1 | 1954.2 agent minutes | 1,026,880 | 985,913 agent tokens | 5,439,828 priced |
| US1430 | $1.43 estimated | 18.6 | 72.3 agent minutes | 616,128 | 179,951 agent tokens | 950,072 priced |
| US1431 | $2.50 estimated | 31.1 | 1045.3 agent minutes | 1,026,880 | 358,155 agent tokens | 1,598,690 priced |
| US1432 | $0.3500 estimated | 12.4 | 18.6 agent minutes | 410,752 | 52,235 agent tokens | 213,191 priced |
| BG1815 | $0.7236 estimated | 12.4 | 46.9 agent minutes | 410,752 | 80,468 agent tokens | 513,561 priced |
| BG1816 | $2.51 estimated | 18.6 | 90.0 agent minutes | 616,128 | 283,193 agent tokens | 1,006,775 priced |
| BG1817 | $4.98 estimated | 12.4 | 237.8 agent minutes | 410,752 | 488,485 agent tokens | 2,106,939 priced |
| BG1818 | $0.4989 estimated | 12.4 | 51.6 agent minutes | 410,752 | 67,751 agent tokens | 327,304 priced |
| BG1819 | $1.81 estimated | 6.2 | 1601.0 agent minutes | 205,376 | 322,626 agent tokens | 1,060,766 priced |
| BG1820 | $0.3117 estimated | 12.4 | 14.0 agent minutes | 410,752 | 48,996 agent tokens | 187,273 priced |
| BG1821 | $1.27 estimated | 6.2 | 1689.5 agent minutes | 205,376 | 199,884 agent tokens | 791,646 priced |
| BG1822 | $0.4204 estimated | 12.4 | 20.2 agent minutes | 410,752 | 61,697 agent tokens | 260,700 priced |
| BG1823 | $0.3635 estimated | 6.2 | 12.9 agent minutes | 205,376 | 55,211 agent tokens | 227,963 priced |
| BG1824 | $0.7253 estimated | 12.4 | 66.2 agent minutes | 410,752 | 112,233 agent tokens | 437,719 priced |
| BG1825 | $0.9324 estimated | 6.2 | 605.1 agent minutes | 205,376 | 176,792 agent tokens | 527,331 priced |
| BG1826 | $0.6708 estimated | 12.4 | 154.9 agent minutes | 410,752 | 119,063 agent tokens | 392,565 priced |
| BG1827 | $2.43 estimated | 12.4 | 68.8 agent minutes | 410,752 | 302,068 agent tokens | 757,110 priced |
| US1433 | $4.72 estimated | 18.6 | 216.2 agent minutes | 616,128 | 515,970 agent tokens | 2,271,429 priced |
| US1434 | $1.27 estimated | 18.6 | 76.5 agent minutes | 616,128 | 131,709 agent tokens | 915,048 priced |
| BG1828 | $1.10 estimated | 18.6 | 28.9 agent minutes | 616,128 | 158,408 agent tokens | 692,196 priced |
| BG1830 | $2.16 estimated | 6.2 | 29.9 agent minutes | 205,376 | 204,018 agent tokens | 739,260 priced |
| BG1831 | $0.4688 estimated | 6.2 | 27.9 agent minutes | 205,376 | 69,304 agent tokens | 293,411 priced |
| US1435 | $2.56 estimated | 12.4 | 83.0 agent minutes | 410,752 | 233,569 agent tokens | 864,152 priced |
| BG1832 | $6.25 estimated | 12.4 | 364.8 agent minutes | 410,752 | 590,843 agent tokens | 2,600,060 priced |
| US1436 | $3.84 estimated | 12.4 | 127.5 agent minutes | 410,752 | 327,097 agent tokens | 1,901,359 priced |

## Delivered to plan

| Measure | Units | Points |
| --- | --- | --- |
| Planned | 19 | 55 |
| Delivered of the plan | 18 | 50 |
| Added mid-run and delivered | 15 of 16 added | 28 |
| Dropped | 2 | 6 |
| Carried undelivered | 0 | 0 |

Points here are the sizes the plan recorded: a unit resized since keeps its planned size and
shows its current size below, and an added unit is sized when it is added. Added units are work
outside the plan and are never counted as delivering it. Points delivered at their current
size, plan and added together: 78.

| Unit | Planned points | Points | Outcome | Review rounds |
| --- | --- | --- | --- | --- |
| US1264 | 3 | 3 | delivered | 1 |
| US1263 | 5 | 5 | delivered | 1 |
| US1422 | 1 | 1 | delivered | 1 |
| US1423 | 3 | 3 | delivered | 1 |
| US1425 | 1 | 1 | delivered | 3 |
| US1426 | 2 | 2 | delivered | 3 |
| US1424 | 5 | 5 | delivered | 2 |
| US1429 | 5 | 5 | dropped - carried at the review cap: BG1834 | 2 |
| US1427 | 3 | 3 | delivered | 1 |
| US1428 | 5 | 5 | delivered | 2 |
| US1430 | 3 | 3 | delivered | 2 |
| US1431 | 5 | 5 | delivered | 2 |
| US1432 | 2 | 2 | delivered | 1 |
| BG1815 | 2 | 2 | delivered | 1 |
| BG1816 | 3 | 3 | delivered | 2 |
| BG1817 | 2 | 2 | delivered | 3 |
| BG1818 | 2 | 2 | delivered | 1 |
| BG1819 | 1 | 1 | delivered | 2 |
| BG1820 | 2 | 2 | delivered | 1 |
| BG1821 | 1 | 1 | added - BG1818's qa review found it; BG1818 first exposes the defect to ULID projects, so it ships in v6.6.1 with BG1818 (D0697 bug lane); delivered | 2 |
| BG1822 | 2 | 2 | added - operator 2026-12-07: consumer-reported test-spec/ULID defects ship in v6.6.1 (D0702); delivered | 1 |
| BG1823 | 1 | 1 | added - operator 2026-12-07: consumer-reported test-spec/ULID defects ship in v6.6.1 (D0702); delivered | 1 |
| BG1824 | 2 | 2 | added - operator 2026-12-07: consumer-reported test-spec/ULID defects ship in v6.6.1 (D0702); delivered | 2 |
| BG1825 | 1 | 1 | added - operator 2026-12-07: consumer-reported test-spec/ULID defects ship in v6.6.1 (D0702); delivered | 1 |
| BG1826 | 2 | 2 | added - operator 2026-12-07: consumer-reported close/retro defect ships in v6.6.1; delivered | 1 |
| BG1827 | 2 | 2 | added - operator 2026-12-07: consumer-reported close preview defect ships in v6.6.1 (D0703); delivered | 2 |
| US1433 | 3 | 3 | added - operator 2026-12-07: CR0774 fast-tracked into v6.6.1 (D0703); delivered | 2 |
| US1434 | 3 | 3 | added - operator 2026-12-07: CR0774 fast-tracked into v6.6.1 (D0703); delivered | 1 |
| BG1828 | 3 | 3 | added - operator 2026-12-07: Copilot cost defects ship in v6.6.1 (D0704); delivered | 2 |
| BG1829 | 1 | 1 | dropped - carried at the review cap: BG1835 | 2 |
| BG1830 | 1 | 1 | added - operator 2026-12-07: Copilot cost defects ship in v6.6.1 (D0704); delivered | 2 |
| BG1831 | 1 | 1 | added - push gate refused main over two regressions from this run (D0705); delivered | 1 |
| US1435 | 2 | 2 | added - operator 2026-12-07: CR0779 fast-tracked into v6.6.1 (D0704); delivered | 2 |
| BG1832 | 2 | 2 | added - CI red on main at 45a2d1dee from this run's coverage step (US1263, US1422); delivered | 2 |
| US1436 | 2 | 2 | added - operator ruling 2026-12-08: CR0780 joins the run for v6.6.1; delivered | 2 |

## Known issues handed over

20 open finding(s) raised in the run, 3 close gap(s), 0 carried unit(s)

| Issue | Priority | Detail |
| --- | --- | --- |
| BG1844 | High | The push gate is red on main: two landed units added report envelope marks the evidence annex lacks, and the fresh-project loop now signs over a silent goal panel - not-stop-ship, ruled by orchestrator |
| CR0781 | High | status prints the finished dashboard, so an agent relays it instead of laying it out from JSON - not-stop-ship, ruled by orchestrator |
| BG1837 | Medium | The retro capture adds a supplied delegated total over a Claude reading that already holds the sub-agents when the run's stamps predate them - not-stop-ship, ruled by orchestrator |
| BG1838 | Medium | reconcile apply writes a v3 artefact's id into an added row's Title cell, and the title projection never repairs it, because the heading pattern cannot match a ULID - not-stop-ship, ruled by orchestrator |
| BG1843 | Medium | reconcile apply writes a garbled heading into the story index's Stories by Epic view when a story's Epic field is a markdown link - not-stop-ship, ruled by orchestrator |
| CR0775 | P2 | sprint plan refuses a repository with no commit, whose empty base ref makes tick verification unanswerable, and an unreviewed Sprint Goal unless told to skip - not-stop-ship, ruled by orchestrator |
| CR0778 | P2 | Price a Copilot run's delegated agents per unit and per role from the session's agentId-tagged usage records - not-stop-ship, ruled by orchestrator |
| CR0782 | Medium | One re-runnable start-of-work command prints the session digest the agent-instructions start steps ask for - not-stop-ship, ruled by orchestrator |
| CR0783 | Medium | The router states its help-file gate on one line at the top, and status flags agent instructions left with template placeholders - not-stop-ship, ruled by orchestrator |
| BG1829 | Low | A Copilot run's report names Claude transcripts and offers a lane return --agent remedy that cannot work on Copilot - not-stop-ship, ruled by orchestrator |
| BG1833 | Low | Every commit in a clone with no gate host is refused by repo-writes, because the unit-tests lane writes sdlc-studio/.local/suite-durations.json inside the guard's window - not-stop-ship, ruled by orchestrator |
| BG1834 | Low | US1429 did not converge in review: round 2 REJECT findings - not-stop-ship, ruled by orchestrator |
| BG1835 | Low | BG1829 did not converge in review: round 2 REJECT findings - not-stop-ship, ruled by orchestrator |
| BG1836 | Low | artifact.py new --dry-run on a schema v3 project previews a ULID id that the real run does not create - not-stop-ship, ruled by orchestrator |
| BG1839 | Low | artifact.py new --type workflow appends the row to the Completed Workflows table, so detect reports index-status-column on a fresh project - not-stop-ship, ruled by orchestrator |
| BG1840 | Low | reconcile reports a held Deps cell on every apply when an epic depends on a ULID epic that has no file, because the derived spelling drops the dash - not-stop-ship, ruled by orchestrator |
| BG1841 | Low | A linked Blocked By cell derives no Deps cell, because `epic_declared_deps` counts the id twice (link text and link target) - not-stop-ship, ruled by orchestrator |
| BG1842 | Low | A test-spec's Spec cell is never re-synced from its heading, by reconcile fields or by artifact retitle, because both look for a Title column - not-stop-ship, ruled by orchestrator |
| CR0776 | P3 | sprint plan seats both review seats up front and flags planning-tier units and unowned seams in the batch - not-stop-ship, ruled by orchestrator |
| CR0777 | P3 | The close ingests delegated agents' usage, or warns that it is missing, instead of needing --delegated flags on retro accuracy - not-stop-ship, ruled by orchestrator |
| cache-read | close gap | RETRO0166: repair's cache-read share 41.9% is 10.4 points below its mean 52.3% over 5 signed page(s) (RPT0044, RPT0045, RPT0047, RPT0048, RPT0050), more than 10. The retro names repair under `## Cost` |
| retro-validate | close gap | - missing cache-read cause - the close recorded repair's cache-read share 41.9%, -10.4 points against its mean 52.3% over 5 signed page(s), more than 10 down: add a `## Cost` bullet naming repair that says why |
| gate | close gap | retro: batch retro RETRO0166 incomplete - missing cache-read cause - the close recorded repair's cache-read share 41.9%, -10.4 points against its mean 52.3% over 5 signed page(s), more than 10 down: add a `## Cost` bullet naming repair that says why |

## Sign-off

| Signed by | Date | Fingerprint signed |
| --- | --- | --- |
| Darren Benson | 2026-12-08T23:23:35Z | ae61d21733d31a27 |

Signing records the principal, the date and this report's fingerprint against RUN-01M96Y8T.

## Appendix

### Goal judgement

What the close judged against the sprint goal: the goal panel's verdict, each open defect ruled
blocking with its reason, the count of blocking and leavable defects, and the caller-check. The
close refuses on none of them; they are here for the signer to weigh.

| Item | Ruling | Detail |
| --- | --- | --- |
| sprint goal | goal panel | partial over 2 clause(s), 3 seat(s), no seat matched the author; partial: CI on main runs the full suite in fifteen minutes or less; partial: v6.6.1 ships six consumer fixes |
| BG1837 | would block a release | priority medium - a release cannot carry it, whatever the clause reasoning says |
| BG1838 | would block a release | priority medium - a release cannot carry it, whatever the clause reasoning says |
| BG1843 | would block a release | priority medium - a release cannot carry it, whatever the clause reasoning says |
| BG1844 | would block a release | priority high - a release cannot carry it, whatever the clause reasoning says |
| open defects | defects vs goal | 4 BLOCKING, 53 leavable |
| batch | caller-check | 33 unit(s) of 33 ship a mechanism with no named caller |

### Tokens by model

| Model | Tokens |
| --- | --- |
| mixed | 15,190,724 |

Total 15,190,724, of which delegated 8,563,140. Coverage: 1 session(s);
read from stamps, with the opening reading taken from the legacy session_token_baseline this run predates the open stamp.

**Effort.** The reasoning effort each unit's agents were dispatched at, as the plan this run was
opened from stamped it: builder inherit (19 units); reviewer inherit (19 units).

**Prices.** Each model the Dollar cost row priced, at the prices this page was filed with (its
own price table), in US dollars per million tokens, beside that model's dollars.

| Model | Input | Output | Cache write 5m | Cache write 1h | Cache read | Effective | Source | Dollars |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| claude-opus-5-5 | $4.00 | $20.00 | $5.00 | $8.00 | $0.20 | 2026-11-06 | <https://platform.claude.com/docs/en/about-claude/pricing> (Model pricing table, read 2026-11-06) | $168.22 |
| claude-sonnet-5-5 | $2.00 | $10.00 | $2.50 | $4.00 | $0.10 | 2026-11-06 | <https://platform.claude.com/docs/en/about-claude/pricing> (Model pricing table, read 2026-11-06) | $47.75 |

**Cost by role.** The session's spend by role, each cell as `sprint cost --anatomy` prints it,
from 1fa96419-a991-4f94-a27d-e03a2c6510c9, 78 subagent transcript(s); total agents 76, calls 4,648, priced 95,632,379; $215.98 in dollars, no unpriced model's tokens excluded. Priced in input-equivalent tokens; split is each
part's share of the role's priced cost; context is input + cache write + cache read per call.

| Role | Agents | Calls | Priced tokens | Share | Cache read | Cache write | Output | First context | Avg context |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| orchestrator | 1 | 1,346 | 40,662,159 | 42.5% | 81.3% | 9.2% | 9.4% | 190,199 | 247,083 |
| builder | 31 | 1,666 | 26,965,944 | 28.2% | 53.8% | 28.7% | 17.6% | 17,353 | 89,357 |
| reviewer | 24 | 932 | 16,002,169 | 16.7% | 42.3% | 27.6% | 30.1% | 17,142 | 76,467 |
| repair | 17 | 624 | 10,756,771 | 11.2% | 41.9% | 30.8% | 27.2% | 17,514 | 75,793 |
| other | 3 | 80 | 1,245,336 | 1.3% | 44.1% | 39.2% | 16.7% | 36,986 | 73,602 |

**Spend by role and model.** orchestrator on claude-opus-5-5: 333,340,071 tokens, $96.51; builder on claude-sonnet-5-5: 149,815,245 tokens, $39.43; reviewer on claude-opus-5-5: 72,229,938 tokens, $50.46; repair on claude-opus-5-5: 30,159,290 tokens, $21.25; repair on claude-sonnet-5-5: 17,721,639 tokens, $6.38; other on claude-sonnet-5-5: 5,929,712 tokens, $1.94.

**Cache-read trend.** Each role's cache-read share in this run, as the Cost by role table states
it, beside its mean over the 5 most recent pages signed before this page was generated that state the role's share, the run's own pages left out. The change is in percentage points; a role no earlier
page measures reads not available, never 0.

| Role | This run | Earlier mean | Change | Runs averaged | Pages averaged |
| --- | --- | --- | --- | --- | --- |
| orchestrator | 81.3% | 75.3% | +6.0 points | 5 | RPT0047, RPT0048, RPT0049, RPT0050, RPT0051 |
| builder | 53.8% | 50.1% | +3.7 points | 5 | RPT0047, RPT0048, RPT0049, RPT0050, RPT0051 |
| reviewer | 42.3% | 40.6% | +1.7 points | 4 | RPT0047, RPT0049, RPT0050, RPT0051 |
| repair | 41.9% | 52.3% | -10.4 points | 5 | RPT0044, RPT0045, RPT0047, RPT0048, RPT0050 |
| other | 44.1% | 50.9% | -6.8 points | 5 | RPT0044, RPT0045, RPT0046, RPT0047, RPT0048 |

**Cache writes by role.** Each role's cache writes at the run's closing reading, in tokens, split
into growth and re-writes after expiry: growth is a call's cache write within its kind's lifetime of the call before it in its transcript (300 seconds for cache_write_5m, 3,600 seconds for cache_write_1h), and a re-write follows a longer gap and counts the call's whole write, so it overstates by one turn. The re-write share is the role's
re-writes over its cache writes. A role reads not available when any agent in it has a model
call's usage record with no readable timestamp or no message id, and the share of a role that
wrote no cache reads not available, never 0.

| Role | Growth | Re-written after five-minute expiry | Re-written after one-hour expiry | Re-write share |
| --- | --- | --- | --- | --- |
| orchestrator | 1,879,921 | 0 | 0 | 0.0% |
| builder | 2,828,425 | 0 | 1,035,424 | 26.8% |
| reviewer | 2,359,049 | 1,170,088 | 0 | 33.2% |
| repair | 1,533,732 | 564,060 | 115,938 | 30.7% |
| other | 278,047 | 112,122 | 0 | 28.7% |

### DORA

| Key | This run | Mapping | Elite band | Derived from |
| --- | --- | --- | --- | --- |
| Deployment frequency | 5 | a push to main IS the deployment in this trunk-based repository: there is no separate deploy step, and CI on that commit is what decides whether the change stood up | on demand | forge runs 48057342907/48009097915/47969815830/47948267626/47852517559 - 5 push-triggered run(s) on main in the run window |
| Lead time for changes | 39h 24m | the span from the run's first commit on main to its last - per-commit lead time is not derived, because the work is committed locally and pushed in batches | under a day | git history - first to last of 108 commit(s) |
| Change failure rate | 20% | a push to main IS the deployment in this trunk-based repository: there is no separate deploy step, and CI on that commit is what decides whether the change stood up; the rate is the share of push-triggered CI runs on main that concluded failure or timed out - a cancelled or skipped run is not a failed deployment | 0-15% | forge runs 48057342907/48009097915/47969815830/47948267626/47852517559 - 5 deployment(s); 1 failed on 45a2d1deef5c9a5eb715fc5b95b2db3ece3c4a65 |
| Time to restore | 8h 29m | per red streak on main, in creation order, the span from its first failure's conclusion to the conclusion of the first push-triggered run created after it that concluded success, floored at zero; the median over the window's restored streaks, or not restored while the window's last streak is still red | under an hour | forge runs 47852517559/47948267626 - each red streak on main restored by the first push-triggered run created after its first failure that concluded success |

### Release change failure rate

NOT MEASURED - every release in the window is still inside the 14-day settling period: 6.5.0, 6.5.1, 6.6.0; window 2026-09-10 to 2026-12-08 (both days included), 14-day settling period (consulted sdlc-studio/reports/releases.jsonl)

### Calibration

| Rate | Value | Source |
| --- | --- | --- |
| Tokens per point | 205,376 | velocity-record |
| Minutes per point | 6.21 | measured on claude-opus-5-5: median of RETRO0131, RETRO0132, RETRO0133, RETRO0162 |

**Solution review: NOT MEASURED** - no unit in the run took a solution review (consulted sdlc-studio/reviews/solution-reviews.md)

**Review yield.** What the run's review spend bought, over every unit the delivery review judged
in the run. Rounds count verdict rows, one per seat per round, to two places; the Solution review
section splits its units by group to one place. A REJECT naming two kinds of finding counts under
both. A blocking new finding is a `[new]` marked BLOCKING. A [gap] never blocks, so the gap count is
of REJECTs that named one beside a blocking finding. Regressions caught counts each unit once, so a
regression named again after a failed repair does not count twice.

- Read from sdlc-studio/reviews/critic-verdicts.md
- Units the delivery review judged: 35
- Verdict rows per judged unit: 1.66
- REJECTs: 21, of which 10 name a [regression], 16 a [new] marked BLOCKING and 21 a [gap]
- Units whose REJECTs named a [regression]: 10 of 35, 28.6 per hundred judged units

This run's dollars per point beside the 5 most recent runs signed before this page was generated whose latest such page states a dollars per point, the run's own pages left out. Each earlier figure is shown as its page
filed it, under that run's own meter and price table, and is never re-priced, so part of a
difference can be measurement.

| Run | Report | Signed | Dollars per point | Qualifiers | Source |
| --- | --- | --- | --- | --- | --- |
| RUN-01M8B7DJ | RPT0047 | 2026-11-28 | $6.75 | price table effective 2026-11-12 | sdlc-studio/reports/RPT0047.json |
| RUN-01M8P5VR | RPT0048 | 2026-12-01 | $5.70 | price table effective 2026-11-30 | sdlc-studio/reports/RPT0048.json |
| RUN-01M8SNP2 | RPT0049 | 2026-12-03 | $2.30 | price table effective 2026-11-30 | sdlc-studio/reports/RPT0049.json |
| RUN-01M8XZ1C | RPT0050 | 2026-12-05 | $4.98 | price table effective 2026-11-30 | sdlc-studio/reports/RPT0050.json |
| RUN-01M93MJX | RPT0051 | 2026-12-05 | $3.58 | price table effective 2026-11-30 | sdlc-studio/reports/RPT0051.json |
| this run | this page | not signed | $2.77 | price table effective 2026-11-30 | this page's Estimates |

### Rulings

Persona seats ruled 0 time(s), 0 of them by citing a
precedent; the operator ruled 10 time(s).

### Waivers in force

no gate stood down for this seal - the log was read and carries no accepted waiver dated inside this report's window

### Lane yield

19 refusal(s) in this run. A refusal is a candidate catch when the next commit changed code or a test from what was refused, paperwork when it changed only artefacts, baselines, indexes or docs, and pending until a commit follows it. The tally is the closing clone's refusal log as the close read it. A measure, not a gate: listing a lane for deletion refuses nothing and
files nothing.

| Lane | Refusals | Candidate catches | Paperwork | Last three runs |
| --- | --- | --- | --- | --- |
| gate | 9 | 4 | 5 | 4 candidate catch(es) over 3 runs |
| links | 4 | 0 | 4 | delete candidate: 4 refusal(s) over 3 runs and no candidate catch |
| markdown | 2 | 0 | 2 | delete candidate: 2 refusal(s) over 3 runs and no candidate catch |
| repo-writes | 4 | 0 | 4 | delete candidate: 4 refusal(s) over 3 runs and no candidate catch |

### Lessons

33 lesson class(es) in force at this close.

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
