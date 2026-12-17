# Sprint Report: RUN-01MA0PHX

READY TO SIGN

## Goal

Open bugs fall below twenty with none at Medium or above, and a v6.7 bar holds the release to it

**Verdict: Judged achieved** - Open bugs stand at 14, all Low, under the v6.7 bar of fewer than 20 with none at Medium or above; the bar is in tools/known_issues.py BARS and known_issues.py bar reports it met. Two carve-out carries (BG2080, BG2081) stay open, held under BG2082.

**Cost:** $18.89, $0.2907 per point; previous signed run RUN-01MA245S: $7.57, $0.6884 per point

> **Run:** 2026-12-17T00:23:52Z to 2026-12-17T15:11:45Z (14.8h)
> **Verified on:** 04f9affbfd7500a7cbbfed9d9e034c304ee7102c   **Fingerprint:** 8745c9bb88f3bc94

## Estimates

How far the plan's forecast was from what the run took. Points are compared over the
delivered units; minutes over the units' own measured minutes, summed over the units that also
carry a forecast; tokens over the whole run. The run's wall-clock span stands on its own
line with no ratio. Ratio is actual over forecast.

| Measure | Forecast | Actual | Ratio | Over |
| --- | --- | --- | --- | --- |
| Points | 65 | 65 | 1.0x | 38 of 38 delivered unit(s) |
| Minutes | 1930.3 | 2326.1 | 1.21x | measured active minutes (spans or agent minutes) against their forecast, over the 33 of 40 unit(s) planned or added and not dropped that carry both |
| Wall-clock span | 904.9 | 887.9 | 0.98x | the run's minutes, start to end, so waiting counts; never compared with the Minutes row's active work; forecast: the plan's points over points per elapsed hour (measured: median points per elapsed hour of RPT0061, RPT0062, RPT0063, RPT0064, RPT0065), never the active-minutes forecast, which the Minutes row compares; forecasts are descriptive: each is the plan's points times a rate measured from earlier runs, and no ratio refuses or warns |
| Dollar cost | $409.92 | $18.89 | 0.05x | estimated US dollars: each model's own components in the Priced (comparison unit) row times that model's list prices; price table effective 2026-11-30; covers 16.1% of the priced tokens; not priced, and never counted as $0: mixed (83.9% of the priced tokens); adds the totals of 50 delegated agent(s) read from their own transcripts, each model at its own prices; not priced, and never counted as $0: 9 supplied delegated total(s) with no token price (no per-model split, or a plan billed by request) (BG2047 build lane: 61,367 tokens; BG2048 build lane: 82,741 tokens; BG2064 build lane: 60,666 tokens; BG2065 build lane: 56,415 tokens; BG2046 build lane: 90,000 tokens; BG2071 build lane: 63,506 tokens; BG2037 build lane: 88,917 tokens; BG2057 build lane: 150,000 tokens; BG2049 build lane: 150,000 tokens), so the dollars leave 803,612 tokens unpriced; forecast: the plan's priced forecast at claude-opus-5-5's input price per million, price table effective 2026-11-30 |
| Dollars per point | $6.12 | $0.2907 | 0.05x | the Dollar cost row over the 65 point(s) of the 38 delivered unit(s); price table effective 2026-11-30; forecast: the plan's priced forecast at claude-opus-5-5's input price per million, price table effective 2026-11-30 |
| Priced (comparison unit) | 102,480,587 | 60,497,498 | 0.59x | priced input-equivalent tokens, a fixed-weight comparison unit, not the run's cost, each component times its weight: input + output + cache write 11,983,925 (input 6,206 x1, output 1,618,947 x5, cache write 5m 7,788,264 x1.25, cache write 1h 2,570,508 x2, cache read 375,202,106 x0.1); the Tokens row adds the 3,049,160 supplied by 59 delegated agent(s) to that sum, outside this priced figure; read from the main thread only, once per message - a lower bound, since a subagent's transcript was not read; the meter was re-read at the close of 2026-12-17T15:10:51Z, after the run was reopened at 2026-12-17T15:00:15Z, so this figure runs from the run's open to that close; forecast: the plan's points times its priced per point rate (measured: median priced per point of RETRO0174, RETRO0175, RETRO0176, RETRO0177, RETRO0179) |
| Tokens | 13,760,192 | 13,490,978 | NOT MEASURED - withheld - delegated spend not measured for every unit: BG1971, BG1993, BG2031, BG2032 supplied no agent total, so the actual undercounts the work the forecast covers; each lane records its builder's total with `sprint lane return --tokens N` | the whole run: forecast over 40 of 40 unit(s) planned or added and not dropped; actual is the main-thread meter plus 59 delegated agent(s)' reported totals, split in the appendix |
| Priced per point | 1,529,561 | 930,731 | 0.61x | the Priced (comparison unit) row over the 65 point(s) of the 38 delivered unit(s), in priced input-equivalent tokens per point; forecast: the plan's points times its priced per point rate (measured: median priced per point of RETRO0174, RETRO0175, RETRO0176, RETRO0177, RETRO0179) |

Each cell names its source. A figure labelled agent minutes or agent tokens sums the agent
totals tagged to that unit; an unlabelled one is measured over the unit's own open span. The
actual on the Minutes row above sums these minutes over the units that also carry a forecast;
spans of units open at the same time overlap, so that sum can exceed the wall-clock span.

| Unit | Dollars | Forecast minutes | Minutes | Forecast tokens | Tokens | Priced |
| --- | --- | --- | --- | --- | --- | --- |
| BG2048 | $0.3239 estimated | 67.7 | 7.0 agent minutes (1 of 2 agents) | 410,752 | 133,162 agent tokens | 193,252 priced |
| BG2059 | $0.4043 estimated | 33.9 | 38.9 | 205,376 | 59,207 agent tokens | 251,292 priced |
| BG2062 | $0.3635 estimated | 101.6 | 44.2 | 616,128 | 56,992 agent tokens | 221,478 priced |
| BG1971 | NOT MEASURED - no agent returned for it was priced from its own transcript | 67.7 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG1971 --delegated-minutes M` | 410,752 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG1971 --delegated-minutes M` | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG1971 --agent A` |
| BG1989 | NOT MEASURED - no agent returned for it was priced from its own transcript | 33.9 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG1989 --delegated-minutes M` | 205,376 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG1989 --delegated-minutes M` | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG1989 --agent A` |
| BG1993 | NOT MEASURED - no agent returned for it was priced from its own transcript | 67.7 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG1993 --delegated-minutes M` | 410,752 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG1993 --delegated-minutes M` | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG1993 --agent A` |
| BG2000 | NOT MEASURED - no agent returned for it was priced from its own transcript | 33.9 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG2000 --delegated-minutes M` | 205,376 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG2000 --delegated-minutes M` | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG2000 --agent A` |
| BG2031 | NOT MEASURED - no agent returned for it was priced from its own transcript | 33.9 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG2031 --delegated-minutes M` | 205,376 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG2031 --delegated-minutes M` | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG2031 --agent A` |
| BG2032 | NOT MEASURED - no agent returned for it was priced from its own transcript | 33.9 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG2032 --delegated-minutes M` | 205,376 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG2032 --delegated-minutes M` | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG2032 --agent A` |
| BG2036 | $0.3618 estimated | 33.9 | 8.6 | 205,376 | 56,447 agent tokens | 224,010 priced |
| BG2037 | $0.4136 estimated | 67.7 | 10.0 agent minutes (1 of 3 agents) | 410,752 | 163,786 agent tokens | 241,126 priced |
| BG2038 | $0.1647 estimated | 33.9 | 6.9 | 205,376 | 28,277 agent tokens | 92,621 priced |
| BG2044 | $0.4362 estimated | 33.9 | 111.9 | 205,376 | 75,818 agent tokens | 247,264 priced |
| BG2045 | $0.3565 estimated | 67.7 | 333.6 | 410,752 | 66,412 agent tokens | 200,022 priced |
| BG2046 | $0.1986 estimated | 33.9 | 10.0 agent minutes (1 of 2 agents) | 205,376 | 123,484 agent tokens | 116,756 priced |
| BG2047 | $0.3555 estimated | 67.7 | 6.0 agent minutes (1 of 2 agents) | 410,752 | 115,915 agent tokens | 216,392 priced |
| BG2051 | $0.1123 estimated | 33.9 | 73.7 | 205,376 | 21,782 agent tokens | 61,141 priced |
| BG2052 | $0.3455 estimated | 67.7 | NOT MEASURED - 0 of its 2 tagged agent(s) reported minutes, so its minutes are unknown - an agent's minutes are recorded with its `--delegated-tokens` as `--delegated-minutes M` when it reports, and cannot be added afterwards | 410,752 | 63,086 agent tokens | 188,537 priced |
| BG2053 | $0.1503 estimated | 33.9 | 53.8 | 205,376 | 27,134 agent tokens | 84,774 priced |
| BG2054 | $0.1340 estimated | 33.9 | 92.5 | 205,376 | 24,935 agent tokens | 74,837 priced |
| BG2055 | $0.2894 estimated | 33.9 | 36.0 | 205,376 | 46,914 agent tokens | 172,667 priced |
| BG2056 | $0.2497 estimated | 67.7 | 77.8 | 410,752 | 42,193 agent tokens | 146,138 priced |
| BG2058 | $0.2292 estimated | 67.7 | 14.3 | 410,752 | 37,758 agent tokens | 135,749 priced |
| BG2060 | $0.3246 estimated | 67.7 | 101.4 | 410,752 | 51,680 agent tokens | 194,218 priced |
| BG2061 | $0.1593 estimated | 67.7 | 34.3 | 410,752 | 28,632 agent tokens | 89,269 priced |
| BG2064 | $0.2376 estimated | 33.9 | 1.0 agent minutes (1 of 2 agents) | 205,376 | 100,279 agent tokens | 137,052 priced |
| BG2065 | $0.2346 estimated | 67.7 | 1.0 agent minutes (1 of 2 agents) | 410,752 | 94,509 agent tokens | 133,299 priced |
| BG2066 | $0.1511 estimated | 33.9 | 25.0 | 205,376 | 28,137 agent tokens | 83,685 priced |
| BG2067 | $0.2339 estimated | 67.7 | 15.6 | 410,752 | 39,061 agent tokens | 130,952 priced |
| BG2068 | $0.1886 estimated | 67.7 | 13.9 | 410,752 | 33,773 agent tokens | 104,670 priced |
| BG2069 | $0.3688 estimated | 33.9 | 28.2 | 205,376 | 67,477 agent tokens | 202,495 priced |
| BG2070 | $0.3638 estimated | 33.9 | 128.4 | 205,376 | 63,888 agent tokens | 205,568 priced |
| BG2071 | $0.2193 estimated | 101.6 | 2.0 agent minutes (1 of 2 agents) | 616,128 | 101,640 agent tokens | 123,943 priced |
| BG2072 | $0.2118 estimated | 67.7 | 131.4 | 410,752 | 34,934 agent tokens | 124,188 priced |
| BG2073 | $0.3326 estimated | 67.7 | 68.3 | 410,752 | 50,624 agent tokens | 204,585 priced |
| BG2074 | $0.4370 estimated | 101.6 | 166.6 | 616,128 | 71,887 agent tokens | 257,194 priced |
| BG2075 | $0.4996 estimated | 67.7 | 304.5 | 410,752 | 83,856 agent tokens | 293,921 priced |
| BG2076 | $0.7889 estimated | 67.7 | 149.5 | 410,752 | 121,991 agent tokens | 497,307 priced |
| US1463 | $0.3350 estimated | 67.7 | 126.9 | 410,752 | 54,657 agent tokens | 199,167 priced |
| US1464 | $0.7454 estimated | 101.6 | 102.9 | 616,128 | 108,429 agent tokens | 474,967 priced |

## Delivered to plan

| Measure | Units | Points |
| --- | --- | --- |
| Planned | 40 | 64 |
| Delivered of the plan | 36 | 60 |
| Added mid-run and delivered | 2 of 2 added | 5 |
| Dropped | 2 | 2 |
| Carried undelivered | 2 | 2 |

Points here are the sizes the plan recorded: a unit resized since keeps its planned size and
shows its current size below, and an added unit is sized when it is added. Added units are work
outside the plan and are never counted as delivering it. Points delivered at their current
size, plan and added together: 65.

| Unit | Planned points | Points | Outcome | Review rounds |
| --- | --- | --- | --- | --- |
| BG2048 | 2 | 2 | delivered | 4 |
| BG2049 | 1 | 1 | dropped - carried at the review cap: BG2080 | 2 |
| BG2057 | 1 | 1 | dropped - carried at the review cap: BG2081 | 2 |
| BG2059 | 1 | 1 | delivered | 1 |
| BG2062 | 3 | 3 | delivered | 1 |
| BG1971 | 2 | 2 | delivered | 1 |
| BG1989 | 1 | 1 | carried - no reason recorded | 0 |
| BG1993 | 2 | 2 | delivered | 1 |
| BG2000 | 1 | 1 | carried - no reason recorded | 0 |
| BG2031 | 1 | 1 | delivered | 1 |
| BG2032 | 1 | 1 | delivered | 1 |
| BG2036 | 1 | 1 | delivered | 1 |
| BG2037 | 2 | 2 | delivered | 2 |
| BG2038 | 1 | 1 | delivered | 1 |
| BG2044 | 1 | 1 | delivered | 1 |
| BG2045 | 2 | 2 | delivered | 2 |
| BG2046 | 1 | 1 | delivered | 2 |
| BG2047 | 2 | 2 | delivered | 3 |
| BG2051 | 1 | 1 | delivered | 1 |
| BG2052 | 2 | 2 | delivered | 1 |
| BG2053 | 1 | 1 | delivered | 1 |
| BG2054 | 1 | 1 | delivered | 1 |
| BG2055 | 1 | 1 | delivered | 1 |
| BG2056 | 2 | 2 | delivered | 3 |
| BG2058 | 2 | 2 | delivered | 2 |
| BG2060 | 2 | 2 | delivered | 1 |
| BG2061 | 2 | 2 | delivered | 1 |
| BG2064 | 1 | 1 | delivered | 3 |
| BG2065 | 2 | 2 | delivered | 2 |
| BG2066 | 1 | 1 | delivered | 1 |
| BG2067 | 2 | 2 | delivered | 1 |
| BG2068 | 2 | 2 | delivered | 1 |
| BG2069 | 1 | 1 | delivered | 1 |
| BG2070 | 1 | 1 | delivered | 1 |
| BG2071 | 3 | 3 | delivered | 2 |
| BG2072 | 2 | 2 | delivered | 2 |
| BG2073 | 2 | 2 | delivered | 1 |
| BG2074 | 3 | 3 | delivered | 2 |
| BG2075 | 2 | 2 | delivered | 1 |
| BG2076 | 2 | 2 | delivered | 1 |
| US1463 | 2 | 2 | added - CR0792: Darren Benson approved (17/12/2026 02:34 UTC) run 3 tightening feature reviews; refined into EP0415; delivered | 1 |
| US1464 | 3 | 3 | added - CR0792: Darren Benson approved (17/12/2026 02:34 UTC) run 3 tightening feature reviews; refined into EP0415; delivered | 1 |

## Known issues handed over

14 open finding(s) raised in the run, 10 close gap(s), 2 carried unit(s); 10 handed to the next run, 16 Low left in the backlog for the next planned sweep. Filed bugs by origin: regression 3, gap 14, pre-existing 4, unrecorded 0.

### For the next run

| Issue | Priority | Detail |
| --- | --- | --- |
| review-coverage | close gap | 2 unit(s) in this batch are covered by NO independent review: BG1989, BG2000 |
| checklist | close gap | known-issues: 2 batch unit(s) the run cannot end over: BG1989 (Open) - unanswered delivery REJECT - findings NONE filed; BG2000 (Open) - unanswered delivery REJECT - findings NONE filed |
| unpriced | close gap | BG1971: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1971 --agent A` |
| unpriced | close gap | BG1989: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1989 --agent A` |
| unpriced | close gap | BG1993: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1993 --agent A` |
| unpriced | close gap | BG2000: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG2000 --agent A` |
| unpriced | close gap | BG2031: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG2031 --agent A` |
| unpriced | close gap | BG2032: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG2032 --agent A` |
| report-hold:terminal-gate | close gap | 2 batch unit(s) whose terminal gate is UNMET - BG1989: BG1989 -> Fixed blocked (1 requirement(s), all listed): BG1989 carries an unanswered delivery REJECT (qa-seat-BG1989-claude (qa)'s REJECT of 2026-12-16; qa-seat-BG1989-claude (qa)'s REJECT of 2026-12-16): 8 finding(s) outstanding - the recorded shape still excuses a key when the quote's nested list item opens its fence on a continuation line: `- # h\n  > - x\n  >   ```\n>   ~~~\n> Verified: yes\n> ~~~\n` and the smaller `- a\n  > - x\n  >   ```\n>   ```\n> Verified: yes\n` read the key as code in markdown-it commonmark, but `_fenced_lines` reads prose and `_excused` returns True at head. The item line `> - x` (whitespace-padded) has more quote markers than the outer item, so `nested` is False, `outer` is emptied and `list_column` overwritten (gate.py:1639-1640), the fence's `block_in` lacks the outer item, and the unindented `>` line stays inside the fence. The same holds for an HTML comment (`- a\n  > - x\n  >   <!--\n>   ```\n> Verified: yes\n`) and for `- a\n  > - x\n>   ```\n> Verified: yes\n`. The fix covers only the opener on the item's own line or in a quote with no list of its own, and no test has a list item inside the quote with the opener on a later line. The base reads these the same way, so this diff did not cause it; it is tagged new under the brief's reach rule, as an uncovered path of this unit's own defect; counting a tab after a list marker by columns makes `-\t# h\n  - \n    Verified: yes\n` and `-\ta\n  - \n    Verified: yes\n` read the last line as code, where the base and markdown-it read prose (gate.py:1641-1642). It fails closed (a genuine close is refused, never excused) and the space-indented spelling `-   # h` already over-reads at the base because an empty list item is not recognised, so it is not held; the changelog sentence "A fence or HTML comment opened in such a quote now ends with the list item" is false when the quote holds a list of its own (changelog.d/BG1989.md:3); AC1's alternative record is absent: the bug file holds neither the rebuilt shape nor the variants tried (BG1989 bug file, Acceptance Criteria) .... A REJECT has two exits: a round-2 APPROVE from the reviewer who rejected, or carrying the unit at the review cap: that reviewer's round-2 REJECT, recorded in the open run, files the findings as a bug and drops the unit from the batch, so the run closes without it. A carried unit is still refused Done: it is delivered again in a later run and reaches Done on an APPROVE from the reviewer who rejected it (the same reviewer id), which the review cap admits however many rounds that run recorded. A ruling in a retro's `Known issues carried` table does not discharge it, and a `--force` waiver is recorded in the artefact's `Forced-override` field. Override with --force.; BG2000: BG2000 -> Fixed blocked (1 requirement(s), all listed): BG2000 carries an unanswered delivery REJECT (qa-seat-BG2000-claude (qa)'s REJECT of 2026-12-16; qa-seat-BG2000-claude (qa)'s REJECT of 2026-12-16): 7 finding(s) outstanding - the new paragraph-continuation rule excuses a key CommonMark reads as code once the reader has already misplaced its containers: `1. a\n   2. ## h\n  x\n2. ## h\n         Verified: x` (and the `)` form) is excused at HEAD and refused at the base ref, while markdown-it and micromark both read line 5 as an indented code block in the second item. The reader takes the nested `2. ## h` as an item, because the item's own first line `1. a` never sets `prose` (the `not number_of` guard at gate.py:1739 tests the marker line, not its content), so the heading lets the col-2 `x` close every list, and the col-0 `2. ## h` then satisfies `continues` (gate.py:1668-1671) as paragraph text and opens no item. At the base the `_NUMBERED_ITEM` shape was only an indent-test waiver and the item opened. A differential fuzz (head vs base vs CommonMark, 120k shapes) found this family as the only fail-open change, a second instance being (opening with four spaces) `- b\n3. b\n   2) ## h\ntext\n2) ## h\n        Verified: x`. It contradicts the fragment's own claim that where the reader cannot tell it still reads the line as code (changelog.d/BG2000.md:5); the `in_paragraph` guard of `continues` is unpinned: dropping it (gate.py:1670) passes FencedLinesContainerTests and CloseOwned tests, yet makes (opening with three spaces) `2) ## h\n     Verified: x` at document start excused where CommonMark reads code, so a later edit can drop it green; the sibling filter `outer = [c for c in outer if c <= columns]` (gate.py:1712) is unpinned: replacing it with a no-op survives, yet excuses (opening with two spaces) `x\n  - b\n    - b\n   - ~~~\n    Verified: x` (CommonMark: code); the docstring (gate.py:1569-1571) says a non-1 item continues when the line above is paragraph text starting with a letter or digit in the same item, but a list item's own first line (`1) a`) is never counted as that text, so `1) a\n   2) ## h` still opens a nested list, against CommonMark .... A REJECT has two exits: a round-2 APPROVE from the reviewer who rejected, or carrying the unit at the review cap: that reviewer's round-2 REJECT, recorded in the open run, files the findings as a bug and drops the unit from the batch, so the run closes without it. A carried unit is still refused Done: it is delivered again in a later run and reaches Done on an APPROVE from the reviewer who rejected it (the same reviewer id), which the review cap admits however many rounds that run recorded. A ruling in a retro's `Known issues carried` table does not discharge it, and a `--force` waiver is recorded in the artefact's `Forced-override` field. Override with --force. |
| report-hold:unanswered-review | close gap | 2 batch unit(s) whose review is unanswered - BG1989: Open - unanswered delivery REJECT; BG2000: Open - unanswered delivery REJECT |

### Low, left in the backlog for the next planned sweep

| Issue | Priority | Detail |
| --- | --- | --- |
| BG2080 | Low | BG2049 did not converge in review: round 2 REJECT findings - not-stop-ship, ruled by Claude (orchestrator) |
| BG2081 | Low | BG2057 did not converge in review: round 2 REJECT findings - not-stop-ship, ruled by Claude (orchestrator) |
| BG2082 | Low | The close's carve-out reader is a hand-rolled CommonMark reader that does not converge: a fuzz still finds fail-open shapes - not-stop-ship, ruled by Claude (orchestrator) |
| BG2083 | Low | A hand batch drop of a unit carried at the review cap lets transition set Fixed move it without the carry reason - not-stop-ship, ruled by Claude (orchestrator) |
| BG2084 | Low | lane run and lane return misread a unit's landing state - not-stop-ship, ruled by Claude (orchestrator) |
| BG2085 | Low | lane run cannot run a repair: it renders only the first-build brief, so repair cost is unmeasured - not-stop-ship, ruled by Claude (orchestrator) |
| BG2086 | Low | The carry and rejoinder paperwork trips its own refusals - not-stop-ship, ruled by Claude (orchestrator) |
| BG2087 | Low | A retired config key or a new test module reaches only the push gate before its coupled edits are checked - not-stop-ship, ruled by Claude (orchestrator) |
| BG2088 | Low | Three shipped pages over-claim: status INTEGRITY section, upgrade exceptions, report dollars - not-stop-ship, ruled by Claude (orchestrator) |
| BG2089 | Low | `release_cut.py` calls a signed 6.6.3 evidence pack stale and tells the operator to rebuild it - not-stop-ship, ruled by Claude (orchestrator) |
| BG2094 | Low | Dollar cost reporting mixes cost bases, hides a partly priced role and offers no on-record raise of a dollar ceiling - not-stop-ship, ruled by Claude (orchestrator) |
| BG2095 | Low | Answered-by releases a lane question on any bug id, the unit's own included - not-stop-ship, ruled by Claude (orchestrator) |
| BG2096 | Low | Three constants are copied across files with only a comment to keep them in step - not-stop-ship, ruled by Claude (orchestrator) |
| BG2097 | Low | reference-reconcile.md says status reads reconcile-state.json and prints a reconcile line, but no script reads that file - not-stop-ship, ruled by Claude (orchestrator) |
| BG1989 | carried unit | planned and not delivered by this run |
| BG2000 | carried unit | planned and not delivered by this run |

## Sign-off

| Signed by | Date | Fingerprint signed |
| --- | --- | --- |
| Darren Benson (entered under delegation, authorised by decision D0733) | 2026-12-17T15:27:53Z | 8745c9bb88f3bc94 |

Signing records the principal, the date and this report's fingerprint against RUN-01MA0PHX.

## Appendix

### Goal judgement

What the close judged against the sprint goal: the goal panel's verdict, each open defect ruled
blocking with its reason, the count of blocking and leavable defects, and the caller-check. The
close refuses on none of them; they are here for the signer to weigh.

| Item | Ruling | Detail |
| --- | --- | --- |
| sprint goal | goal panel | partial over 2 clause(s), 3 seat(s), no seat matched the author; partial: Open bugs fall below twenty with none at Medium or above; partial: a v6.7 bar holds the release to it |
| open defects | defects vs goal | 0 BLOCKING, 18 leavable |
| batch | caller-check | 40 unit(s) of 40 ship a mechanism with no named caller |

### Tokens by model

| Model | Tokens |
| --- | --- |
| claude-sonnet-5-5 | 848,605 |
| mixed | 9,593,213 |

Total 13,490,978, of which delegated 3,049,160. Coverage: 24 session(s);
read from stamps, with the opening reading taken from the legacy session_token_baseline this run predates the open stamp.

**Effort.** The reasoning effort each unit's agents were dispatched at, as the plan this run was
opened from stamped it: builder NOT MEASURED - the plan on disk is not the plan the run record names (sha256:608ac4da4e9c40340ff9a2a9c7028e1fa16b6af33e813bcb29c2fd0c7f29b253); reviewer NOT MEASURED - the plan on disk is not the plan the run record names (sha256:608ac4da4e9c40340ff9a2a9c7028e1fa16b6af33e813bcb29c2fd0c7f29b253).

**Prices.** Each model the Dollar cost row priced, at the prices this page was filed with (its
own price table), in US dollars per million tokens, beside that model's dollars.

| Model | Input | Output | Cache write 5m | Cache write 1h | Cache read | Effective | Source | Dollars |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| claude-sonnet-5-5 | $2.00 | $10.00 | $2.50 | $4.00 | $0.10 | 2026-11-06 | <https://platform.claude.com/docs/en/about-claude/pricing> (Model pricing table, read 2026-11-06) | $18.89 |

**Cost by role.** The session's spend by role, each cell as `sprint cost --anatomy` prints it,
from ca5e8144-6c0d-5ed8-a8fb-2f6f5e62d2ce, 175 subagent transcript(s); total agents 97, calls 1,931, priced 33,789,520; $77.68 in dollars, no unpriced model's tokens excluded. Priced in input-equivalent tokens; split is each
part's share of the role's weighted comparison figure; context is input + cache write + cache read per call.

| Role | Agents | Calls | Priced tokens | Share | Cache read | Cache write | Output | First context | Avg context |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| orchestrator | 1 | 414 | 10,120,445 | 30.0% | 77.7% | 11.2% | 11.1% | 365,866 | 191,320 |
| builder | 0 | 0 | 0 | 0.0% | not available | not available | not available | not available | not available |
| reviewer | 0 | 0 | 0 | 0.0% | not available | not available | not available | not available | not available |
| repair | 0 | 0 | 0 | 0.0% | not available | not available | not available | not available | not available |
| other | 96 | 1,517 | 23,669,075 | 70.0% | 38.0% | 41.1% | 20.9% | 29,097 | 64,433 |

**Spend by role and model.** orchestrator on claude-opus-5-5: 79,431,964 tokens, $24.75; other on claude-opus-5-5: 36,290,214 tokens, $29.16; other on claude-sonnet-5-5: 62,442,235 tokens, $23.76.

**Cache-read trend.** Each role's cache-read share in this run, as the Cost by role table states
it, beside its mean over the 5 most recent pages signed before this page was generated that state the role's share, the run's own pages left out. The change is in percentage points; a role no earlier
page measures reads not available, never 0.

| Role | This run | Earlier mean | Change | Runs averaged | Pages averaged |
| --- | --- | --- | --- | --- | --- |
| orchestrator | 77.7% | 80.7% | -3.0 points | 5 | RPT0062, RPT0063, RPT0064, RPT0065, RPT0067 |
| builder | not available | 50.4% | not available - this run's closing reading states no cache-read share for this role | 5 | RPT0051, RPT0052, RPT0057, RPT0058, RPT0061 |
| reviewer | not available | 41.0% | not available - this run's closing reading states no cache-read share for this role | 5 | RPT0047, RPT0049, RPT0050, RPT0051, RPT0052 |
| repair | not available | 48.3% | not available - this run's closing reading states no cache-read share for this role | 5 | RPT0047, RPT0048, RPT0050, RPT0052, RPT0061 |
| other | 38.0% | 42.6% | -4.6 points | 5 | RPT0062, RPT0063, RPT0064, RPT0065, RPT0067 |

**Cache writes by role.** Each role's cache writes at the run's closing reading, in tokens, split
into growth and re-writes after expiry: growth is a call's cache write within its kind's lifetime of the call before it in its transcript (300 seconds for cache_write_5m, 3,600 seconds for cache_write_1h), and a re-write follows a longer gap and counts the call's whole write, so it overstates by one turn. The re-write share is the role's
re-writes over its cache writes. A role reads not available when any agent in it has a model
call's usage record with no readable timestamp or no message id, and the share of a role that
wrote no cache reads not available, never 0.

| Role | Growth | Re-written after five-minute expiry | Re-written after one-hour expiry | Re-write share |
| --- | --- | --- | --- | --- |
| orchestrator | 564,528 | 0 | 0 | 0.0% |
| builder | 0 | 0 | 0 | not available - this role wrote no cache |
| reviewer | 0 | 0 | 0 | not available - this role wrote no cache |
| repair | 0 | 0 | 0 | not available - this role wrote no cache |
| other | 6,089,352 | 1,698,912 | 0 | 21.8% |

### DORA

| Key | This run | Mapping | Elite band | Derived from |
| --- | --- | --- | --- | --- |
| Deployment frequency | 3 | a push to main IS the deployment in this trunk-based repository: there is no separate deploy step, and CI on that commit is what decides whether the change stood up | on demand | forge runs 50067363444/50059722988/50057667487 - 3 push-triggered run(s) on main in the run window |
| Lead time for changes | 14h 33m | the span from the run's first commit on main to its last - per-commit lead time is not derived, because the work is committed locally and pushed in batches | under a day | git history - first to last of 92 commit(s) |
| Change failure rate | 33% | a push to main IS the deployment in this trunk-based repository: there is no separate deploy step, and CI on that commit is what decides whether the change stood up; the rate is the share of push-triggered CI runs on main that concluded failure or timed out - a cancelled or skipped run is not a failed deployment | 0-15% | forge runs 50067363444/50059722988/50057667487 - 3 deployment(s); 1 failed on 3214980d9e431bcb97931e85d4045f84aecac41c |
| Time to restore | 0h 10m | per red streak on main, in creation order, the span from its first failure's conclusion to the conclusion of the first push-triggered run created after it that concluded success, floored at zero; the median over the window's restored streaks, or not restored while the window's last streak is still red | under an hour | forge runs 50057667487/50059722988 - each red streak on main restored by the first push-triggered run created after its first failure that concluded success |

### Release change failure rate

NOT MEASURED - no incident recorded: an incident is an issue whose `## Root Cause` section is written, triaged into the escaped bugs it caused; window 2026-09-19 to 2026-12-17 (both days included), 14-day settling period (consulted sdlc-studio/reports/releases.jsonl)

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
- Units the delivery review judged: 40
- Verdict rows per judged unit: 1.48
- REJECTs: 17, of which 6 name a [regression], 14 a [new] marked BLOCKING and 14 a [gap]
- Units whose REJECTs named a [regression]: 4 of 40, 10.0 per hundred judged units
- Bugs the run filed: 21, 0.53 per judged unit; gaps left recorded rather than filed: 102

This run's dollars per point beside the 5 most recent runs signed before this page was generated whose latest such page states a dollars per point, the run's own pages left out. Each earlier figure is shown as its page
filed it, under that run's own meter and price table, and is never re-priced, so part of a
difference can be measurement.

| Run | Report | Signed | Dollars per point | Qualifiers | Basis | Source |
| --- | --- | --- | --- | --- | --- | --- |
| RUN-01M9WQJZ | RPT0062 | 2026-12-15 | $1.99 | price table effective 2026-11-30 | - | sdlc-studio/reports/RPT0062.json |
| RUN-01M9WXY2 | RPT0063 | 2026-12-15 | $4.05 | price table effective 2026-11-30 | - | sdlc-studio/reports/RPT0063.json |
| RUN-01M9Y2N9 | RPT0064 | 2026-12-16 | $1.81 | price table effective 2026-11-30 | - | sdlc-studio/reports/RPT0064.json |
| RUN-01M9ZQN0 | RPT0065 | 2026-12-16 | $1.10 | price table effective 2026-11-30 | basis changed: added dollar_cost_lead | sdlc-studio/reports/RPT0065.json |
| RUN-01MA245S | RPT0067 | 2026-12-17 | $0.6884 | price table effective 2026-11-30 | - | sdlc-studio/reports/RPT0067.json |
| this run | this page | not signed | $0.2907 | price table effective 2026-11-30 | - | this page's Estimates |

### Rulings

Persona seats ruled 0 time(s), 0 of them by citing a
precedent; the operator ruled 0 time(s).

### Waivers in force

1 gate(s) were not holding when this page was derived

- **D0425** - rule:sprint-checklist:closing-review (2026-11-06T22:00:09+00:00): RUN-01M6RZQZ: the row reads each unit's latest verdict, and US1130 and US1133 end on correct round-2 REJECTs because each was carried at the review cap. Their findings were carried as BG1258 and BG1274, both in this batch and both Fixed on independent APPROVEs (BG1258 round 1; BG1274 round 2), so the defects the REJECTs found are fixed and independently reviewed. The row does not read a carry discharged through its carrying bug, filed as a bug at this close. Precedent: D0131. [kind: deliberate] [authorised by: Claude Opus 5.5 (orchestrator, under the operator's standing rule that sprints run autonomously; named for the operator at the sign)]

### Lane yield

14 refusal(s) in this run. A refusal is a candidate catch when the next commit changed code or a test from what was refused, paperwork when it changed only artefacts, baselines, indexes or docs, and pending until a commit follows it. The tally is the closing clone's refusal log as the close read it. A measure, not a gate: listing a lane for deletion refuses nothing and
files nothing.

| Lane | Refusals | Candidate catches | Paperwork | Last three runs |
| --- | --- | --- | --- | --- |
| gate | 3 | 0 | 3 | delete candidate: 16 refusal(s) over 3 runs and no candidate catch |
| markdown | 1 | 1 | 0 | 1 candidate catch(es) over 3 runs |
| message-refs | 3 | 1 | 2 | 1 candidate catch(es) over 3 runs |
| repo-writes | 6 | 5 | 1 | 9 candidate catch(es) over 3 runs |
| unit-tests | 1 | 1 | 0 | 1 candidate catch(es) over 3 runs |

### Lessons

51 lesson class(es) in force at this close.

| Lesson | Class | State | Hits this run | Hits in total |
| --- | --- | --- | --- | --- |
| LC-001 | mutant never applied | graduating (CR0751) | 1 | 6 |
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
| LC-033 | a bug groomed for a lane names its fragment | graduating (CR0791) | 1 | 3 |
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
| LC-068 | pin the sentence an upgrade note exists to say | active | 1 | 1 |
| LC-069 | a supported state change is tested through every consumer | active | 0 | 1 |
