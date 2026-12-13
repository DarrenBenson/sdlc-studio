# Sprint Report: RUN-01M9N1TC

NOT READY TO SIGN: 1 item(s): tick-verification

Answer each, or waive it on the record: `decisions.py waive --subject rule:sprint-checklist:<item> --rationale '<why>' --authorised-by '<the operator>'`.

## Goal

Every bug open at the sweep's plan is fixed and independently reviewed, leaving only the sweep's own new findings

**Verdict: Judged partial** - 40 of the 42 plan-time bugs are Fixed on an independent APPROVE (BG1884 after a fourth round under D0717, BG1903 dropped as fixed before the run under D0716); BG1945 is carried to CR0786 under D0715, and the only other open bugs are the run's own new findings BG1952 to BG1964

> **Run:** 2026-12-12T11:50:12Z to 2026-12-13T16:52:38Z (29.0h)
> **Verified on:** b582607a78ab071defe77281ed6876da4f141c03   **Fingerprint:** a851befdd5bb785e

## Estimates

How far the plan's forecast was from what the run took. Points are compared over the
delivered units; minutes over the units' own measured minutes, summed over the units that also
carry a forecast; tokens over the whole run. The run's wall-clock span stands on its own
line with no ratio. Ratio is actual over forecast.

| Measure | Forecast | Actual | Ratio | Over |
| --- | --- | --- | --- | --- |
| Points | 53 | 53 | 1.0x | 40 of 40 delivered unit(s) |
| Minutes | 1626.1 | 5697.4 | 3.5x | measured active minutes (spans or agent minutes) against their forecast, over the 36 of 40 unit(s) planned or added and not dropped that carry both |
| Wall-clock span | 524.8 | 1742.4 | 3.32x | the run's minutes, start to end, so waiting counts; never compared with the Minutes row's active work; forecast: the plan's points over points per elapsed hour (measured: median points per elapsed hour of RPT0053, RPT0054, RPT0055, RPT0056, RPT0057), never the active-minutes forecast, which the Minutes row compares; forecasts are descriptive: each is the plan's points times a rate measured from earlier runs, and no ratio refuses or warns |
| Priced cost | 102,768,431 | 56,499,167 | 0.55x | priced input-equivalent tokens, the run's headline cost, each component times its weight: input + output + cache write 12,590,100 (input 5,688 x1, output 1,411,228 x5, cache write 5m 9,704,241 x1.25, cache write 1h 1,468,943 x2, cache read 343,691,513 x0.1); the sum is the Tokens row; read from the main thread and every subagent transcript, once per message; forecast: the plan's points times its priced per point rate (measured: median priced per point of RETRO0160, RETRO0161, RETRO0162, RETRO0165, RETRO0166) |
| Tokens | 10,884,928 | 12,590,100 | 1.16x | the whole run: forecast over 40 of 40 unit(s) planned or added and not dropped; actual is the run meter, which reads the main thread and every subagent transcript, so the subagents are already in the reading and the 3 delegated total(s) supplied are not added |
| Priced per point | 1,939,027 | 1,066,022 | 0.55x | the Priced cost row over the 53 point(s) of the 40 delivered unit(s), in priced input-equivalent tokens per point; forecast: the plan's points times its priced per point rate (measured: median priced per point of RETRO0160, RETRO0161, RETRO0162, RETRO0165, RETRO0166) |
| Dollar cost | $411.07 | $135.78 | 0.33x | estimated US dollars: each model's own components in the Priced cost row times that model's list prices; price table effective 2026-11-30; covers 100.0% of the priced tokens; forecast: the plan's priced forecast at claude-opus-5-5's input price per million, price table effective 2026-11-30 |
| Dollars per point | $7.76 | $2.56 | 0.33x | the Dollar cost row over the 53 point(s) of the 40 delivered unit(s); price table effective 2026-11-30; forecast: the plan's priced forecast at claude-opus-5-5's input price per million, price table effective 2026-11-30 |

Each cell names its source. A figure labelled agent minutes or agent tokens sums the agent
totals tagged to that unit; an unlabelled one is measured over the unit's own open span. The
actual on the Minutes row above sums these minutes over the units that also carry a forecast;
spans of units open at the same time overlap, so that sum can exceed the wall-clock span.

| Unit | Dollars | Forecast minutes | Minutes | Forecast tokens | Tokens | Priced |
| --- | --- | --- | --- | --- | --- | --- |
| BG1947 | NOT MEASURED - no agent returned for it was priced from its own transcript | 33.9 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG1947 --delegated-minutes M` | 205,376 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG1947 --delegated-minutes M` | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG1947 --agent A` |
| BG1753 | $1.11 estimated | 169.2 | 8.1 agent minutes | 1,026,880 | 102,990 agent tokens | 368,477 priced |
| BG1885 | NOT MEASURED - no agent returned for it was priced from its own transcript | 67.7 | 740.2 | 410,752 | 5,935,903 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG1885 --agent A` |
| BG1910 | NOT MEASURED - no agent returned for it was priced from its own transcript | 67.7 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG1910 --delegated-minutes M` | 410,752 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG1910 --delegated-minutes M` | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG1910 --agent A` |
| BG1928 | NOT MEASURED - no agent returned for it was priced from its own transcript | 33.9 | 679.2 | 205,376 | 3,077,275 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG1928 --agent A` |
| BG1884 | NOT MEASURED - no agent returned for it was priced from its own transcript | 33.9 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG1884 --delegated-minutes M` | 205,376 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG1884 --delegated-minutes M` | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG1884 --agent A` |
| BG1905 | NOT MEASURED - no agent returned for it was priced from its own transcript | 33.9 | 663.5 | 205,376 | 2,721,071 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG1905 --agent A` |
| BG1922 | NOT MEASURED - no agent returned for it was priced from its own transcript | 33.9 | 72.5 | 205,376 | 2,773,031 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG1922 --agent A` |
| BG1943 | NOT MEASURED - no agent returned for it was priced from its own transcript | 33.9 | 29.3 | 205,376 | 1,339,902 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG1943 --agent A` |
| BG1912 | NOT MEASURED - no agent returned for it was priced from its own transcript | 67.7 | 186.7 | 410,752 | 8,226,718 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG1912 --agent A` |
| BG1913 | NOT MEASURED - no agent returned for it was priced from its own transcript | 67.7 | 18.9 | 410,752 | 1,710,029 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG1913 --agent A` |
| BG1914 | NOT MEASURED - no agent returned for it was priced from its own transcript | 33.9 | 43.6 | 205,376 | 2,594,751 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG1914 --agent A` |
| BG1915 | NOT MEASURED - no agent returned for it was priced from its own transcript | 67.7 | 44.9 | 410,752 | 3,076,413 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG1915 --agent A` |
| BG1916 | NOT MEASURED - no agent returned for it was priced from its own transcript | 33.9 | NOT MEASURED - its span opened at 2026-12-12T11:51:57Z is still open (a lane briefed and never returned, or a unit not yet finished), so its time is unknown, not 0 | 205,376 | NOT MEASURED - its span opened at 2026-12-12T11:51:57Z is still open (a lane briefed and never returned, or a unit not yet finished), so its time is unknown, not 0 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG1916 --agent A` |
| BG1917 | NOT MEASURED - no agent returned for it was priced from its own transcript | 33.9 | 89.2 | 205,376 | 3,991,776 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG1917 --agent A` |
| BG1918 | NOT MEASURED - no agent returned for it was priced from its own transcript | 33.9 | 59.3 | 205,376 | 3,342,317 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG1918 --agent A` |
| BG1919 | NOT MEASURED - no agent returned for it was priced from its own transcript | 67.7 | 784.9 | 410,752 | 9,230,806 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG1919 --agent A` |
| BG1920 | NOT MEASURED - no agent returned for it was priced from its own transcript | 33.9 | 57.8 | 205,376 | 3,342,317 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG1920 --agent A` |
| BG1921 | NOT MEASURED - no agent returned for it was priced from its own transcript | 33.9 | 38.2 | 205,376 | 2,545,039 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG1921 --agent A` |
| BG1923 | NOT MEASURED - no agent returned for it was priced from its own transcript | 33.9 | 56.3 | 205,376 | 3,340,326 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG1923 --agent A` |
| BG1924 | NOT MEASURED - no agent returned for it was priced from its own transcript | 33.9 | 44.9 | 205,376 | 1,866,738 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG1924 --agent A` |
| BG1925 | NOT MEASURED - no agent returned for it was priced from its own transcript | 33.9 | 37.6 | 205,376 | 2,339,745 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG1925 --agent A` |
| BG1926 | NOT MEASURED - no agent returned for it was priced from its own transcript | 33.9 | 58.1 | 205,376 | 3,769,965 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG1926 --agent A` |
| BG1927 | $1.05 estimated | 67.7 | 4.2 agent minutes | 410,752 | 95,067 agent tokens | 341,230 priced |
| BG1929 | NOT MEASURED - no agent returned for it was priced from its own transcript | 33.9 | 80.9 | 205,376 | 4,465,507 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG1929 --agent A` |
| BG1930 | NOT MEASURED - no agent returned for it was priced from its own transcript | 33.9 | 45.1 | 205,376 | 1,273,824 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG1930 --agent A` |
| BG1931 | NOT MEASURED - no agent returned for it was priced from its own transcript | 33.9 | 124.9 | 205,376 | 4,439,600 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG1931 --agent A` |
| BG1932 | NOT MEASURED - no agent returned for it was priced from its own transcript | 67.7 | 73.6 | 410,752 | 3,282,282 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG1932 --agent A` |
| BG1933 | NOT MEASURED - no agent returned for it was priced from its own transcript | 33.9 | 88.0 | 205,376 | 3,629,275 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG1933 --agent A` |
| BG1934 | NOT MEASURED - no agent returned for it was priced from its own transcript | 33.9 | 73.6 | 205,376 | 3,903,630 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG1934 --agent A` |
| BG1935 | NOT MEASURED - no agent returned for it was priced from its own transcript | 33.9 | 78.5 | 205,376 | 4,218,301 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG1935 --agent A` |
| BG1936 | NOT MEASURED - no agent returned for it was priced from its own transcript | 33.9 | 73.9 | 205,376 | 3,355,547 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG1936 --agent A` |
| BG1937 | NOT MEASURED - no agent returned for it was priced from its own transcript | 33.9 | 24.5 | 205,376 | 937,047 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG1937 --agent A` |
| BG1938 | NOT MEASURED - no agent returned for it was priced from its own transcript | 33.9 | 75.0 | 205,376 | 3,350,828 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG1938 --agent A` |
| BG1939 | NOT MEASURED - no agent returned for it was priced from its own transcript | 33.9 | 72.7 | 205,376 | 3,337,164 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG1939 --agent A` |
| BG1940 | NOT MEASURED - no agent returned for it was priced from its own transcript | 33.9 | 28.4 | 205,376 | 1,281,787 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG1940 --agent A` |
| BG1941 | NOT MEASURED - no agent returned for it was priced from its own transcript | 67.7 | 451.9 | 410,752 | 1,879,641 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG1941 --agent A` |
| BG1942 | NOT MEASURED - no agent returned for it was priced from its own transcript | 33.9 | 29.0 | 205,376 | 1,293,856 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG1942 --agent A` |
| BG1944 | $0.1792 estimated | 33.9 | 0.5 agent minutes | 205,376 | 49,427 agent tokens | 107,370 priced |
| BG1946 | NOT MEASURED - no agent returned for it was priced from its own transcript | 33.9 | 659.8 | 205,376 | 2,407,398 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG1946 --agent A` |

## Delivered to plan

| Measure | Units | Points |
| --- | --- | --- |
| Planned | 42 | 56 |
| Delivered of the plan | 40 | 53 |
| Added mid-run and delivered | 0 of 0 added | 0 |
| Dropped | 2 | 3 |
| Carried undelivered | 0 | 0 |

Points here are the sizes the plan recorded: a unit resized since keeps its planned size and
shows its current size below, and an added unit is sized when it is added. Added units are work
outside the plan and are never counted as delivering it. Points delivered at their current
size, plan and added together: 53.

| Unit | Planned points | Points | Outcome | Review rounds |
| --- | --- | --- | --- | --- |
| BG1947 | 1 | 1 | delivered | 1 |
| BG1753 | 5 | 5 | delivered | 2 |
| BG1885 | 2 | 2 | delivered | 1 |
| BG1910 | 2 | 2 | delivered | 1 |
| BG1928 | 1 | 1 | delivered | 1 |
| BG1884 | 1 | 1 | delivered | 2 |
| BG1905 | 1 | 1 | delivered | 1 |
| BG1922 | 1 | 1 | delivered | 1 |
| BG1943 | 1 | 1 | delivered | 1 |
| BG1903 | 1 | 1 | dropped - Operator ruling D0716: its fix (e45a73ef8) landed before this run's base; only its review and move to Fixed were recorded here. It stays Fixed | 1 |
| BG1912 | 2 | 2 | delivered | 2 |
| BG1913 | 2 | 2 | delivered | 1 |
| BG1914 | 1 | 1 | delivered | 1 |
| BG1915 | 2 | 2 | delivered | 2 |
| BG1916 | 1 | 1 | delivered | 1 |
| BG1917 | 1 | 1 | delivered | 1 |
| BG1918 | 1 | 1 | delivered | 1 |
| BG1919 | 2 | 2 | delivered | 2 |
| BG1920 | 1 | 1 | delivered | 1 |
| BG1921 | 1 | 1 | delivered | 1 |
| BG1923 | 1 | 1 | delivered | 1 |
| BG1924 | 1 | 1 | delivered | 1 |
| BG1925 | 1 | 1 | delivered | 1 |
| BG1926 | 1 | 1 | delivered | 1 |
| BG1927 | 2 | 2 | delivered | 3 |
| BG1929 | 1 | 1 | delivered | 1 |
| BG1930 | 1 | 1 | delivered | 1 |
| BG1931 | 1 | 1 | delivered | 1 |
| BG1932 | 2 | 2 | delivered | 1 |
| BG1933 | 1 | 1 | delivered | 1 |
| BG1934 | 1 | 1 | delivered | 1 |
| BG1935 | 1 | 1 | delivered | 1 |
| BG1936 | 1 | 1 | delivered | 1 |
| BG1937 | 1 | 1 | delivered | 1 |
| BG1938 | 1 | 1 | delivered | 1 |
| BG1939 | 1 | 1 | delivered | 1 |
| BG1940 | 1 | 1 | delivered | 1 |
| BG1941 | 2 | 2 | delivered | 1 |
| BG1942 | 1 | 1 | delivered | 1 |
| BG1944 | 1 | 1 | delivered | 2 |
| BG1945 | 2 | 2 | dropped - Carried out of the sweep unfixed on the operator's ruling D0715: its fix would rewrite a shipped story's criteria, so the close preview's behaviour is decided as CR0786 | 0 |
| BG1946 | 1 | 1 | delivered | 1 |

## Known issues handed over

13 open finding(s) raised in the run, 38 close gap(s), 0 carried unit(s)

| Issue | Priority | Detail |
| --- | --- | --- |
| BG1952 | Medium | `_twin_edits` raises AttributeError on a bare-string `not_measured` marker - deferred, ruled by Claude (orchestrator) |
| BG1953 | Medium | Mixed-harness pricing misprices a delegated lane under `copilot_billing`: requests - deferred, ruled by Claude (orchestrator) |
| BG1954 | Medium | artifact.py new leaves {{steps}} and {{fix}} placeholders in a bug body when they are omitted - deferred, ruled by Claude (orchestrator) |
| BG1955 | Medium | Lane land suite selection missed `test_close_cost_regression.py` and `test_lean_no_depth_gate.py` for a transition.py change - deferred, ruled by Claude (orchestrator) |
| BG1956 | Medium | transition.py lets an ungated Ready entry reach Done without Affects or Points, and accepts Done to Ready unasked - deferred, ruled by Claude (orchestrator) |
| BG1957 | Medium | Status aliases are not applied by `reconcile.find_data_header` or by `row_from_header` callers - deferred, ruled by Claude (orchestrator) |
| BG1958 | Medium | Money reporting: `delegated_split` docstring is untrue and reach is hidden when the whole Dollar row is NOT MEASURED - deferred, ruled by Claude (orchestrator) |
| BG1963 | Medium | Order-, cwd- and timing-dependent tests fail in batch, under load or outside the repo root - deferred, ruled by Claude (orchestrator) |
| BG1964 | Medium | A review round allowed past the cap is counted as round one of a new delivery, so the carry at the cap never fires - deferred, ruled by Claude (orchestrator) |
| BG1959 | Low | Markdown writers: star-log Status bullet after a paragraph or thematic break, and fence reader ignores container boundaries - deferred, ruled by Claude (orchestrator) |
| BG1960 | Low | lessons: add --global refusal names no placeholder, fence info string is exempt, unclosed-fence scan is quadratic - deferred, ruled by Claude (orchestrator) |
| BG1961 | Low | Small wording and paperwork defects from the sweep - deferred, ruled by Claude (orchestrator) |
| BG1962 | Low | Unpinned mutants found by the sweep's reviews - deferred, ruled by Claude (orchestrator) |
| checklist | close gap | tick-verification: Ticked criteria the tree supports - 1 ticked criterion/criteria unsupported |
| unpriced | close gap | BG1947: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1947 --agent A` |
| unpriced | close gap | BG1885: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1885 --agent A` |
| unpriced | close gap | BG1910: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1910 --agent A` |
| unpriced | close gap | BG1928: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1928 --agent A` |
| unpriced | close gap | BG1884: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1884 --agent A` |
| unpriced | close gap | BG1905: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1905 --agent A` |
| unpriced | close gap | BG1922: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1922 --agent A` |
| unpriced | close gap | BG1943: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1943 --agent A` |
| unpriced | close gap | BG1912: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1912 --agent A` |
| unpriced | close gap | BG1913: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1913 --agent A` |
| unpriced | close gap | BG1914: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1914 --agent A` |
| unpriced | close gap | BG1915: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1915 --agent A` |
| unpriced | close gap | BG1916: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1916 --agent A` |
| unpriced | close gap | BG1917: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1917 --agent A` |
| unpriced | close gap | BG1918: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1918 --agent A` |
| unpriced | close gap | BG1919: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1919 --agent A` |
| unpriced | close gap | BG1920: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1920 --agent A` |
| unpriced | close gap | BG1921: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1921 --agent A` |
| unpriced | close gap | BG1923: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1923 --agent A` |
| unpriced | close gap | BG1924: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1924 --agent A` |
| unpriced | close gap | BG1925: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1925 --agent A` |
| unpriced | close gap | BG1926: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1926 --agent A` |
| unpriced | close gap | BG1929: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1929 --agent A` |
| unpriced | close gap | BG1930: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1930 --agent A` |
| unpriced | close gap | BG1931: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1931 --agent A` |
| unpriced | close gap | BG1932: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1932 --agent A` |
| unpriced | close gap | BG1933: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1933 --agent A` |
| unpriced | close gap | BG1934: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1934 --agent A` |
| unpriced | close gap | BG1935: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1935 --agent A` |
| unpriced | close gap | BG1936: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1936 --agent A` |
| unpriced | close gap | BG1937: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1937 --agent A` |
| unpriced | close gap | BG1938: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1938 --agent A` |
| unpriced | close gap | BG1939: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1939 --agent A` |
| unpriced | close gap | BG1940: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1940 --agent A` |
| unpriced | close gap | BG1941: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1941 --agent A` |
| unpriced | close gap | BG1942: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1942 --agent A` |
| unpriced | close gap | BG1946: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1946 --agent A` |

## Sign-off

| Signed by | Date | Fingerprint signed |
| --- | --- | --- |
| not yet signed | not yet signed | not yet signed |

Signing records the principal, the date and this report's fingerprint against RUN-01M9N1TC.

## Appendix

### Goal judgement

What the close judged against the sprint goal: the goal panel's verdict, each open defect ruled
blocking with its reason, the count of blocking and leavable defects, and the caller-check. The
close refuses on none of them; they are here for the signer to weigh.

| Item | Ruling | Detail |
| --- | --- | --- |
| sprint goal | goal panel | partial over 1 clause(s), 3 seat(s), no seat matched the author; partial: Every bug open at the sweep's plan is fixed and independently reviewed, leaving only the sweep's own new findings |
| BG1945 | would block a release | priority medium - a release cannot carry it, whatever the clause reasoning says |
| BG1952 | would block a release | priority medium - a release cannot carry it, whatever the clause reasoning says |
| BG1953 | would block a release | priority medium - a release cannot carry it, whatever the clause reasoning says |
| BG1954 | would block a release | priority medium - a release cannot carry it, whatever the clause reasoning says |
| BG1955 | would block a release | priority medium - a release cannot carry it, whatever the clause reasoning says |
| BG1956 | would block a release | priority medium - a release cannot carry it, whatever the clause reasoning says |
| BG1957 | would block a release | priority medium - a release cannot carry it, whatever the clause reasoning says |
| BG1958 | would block a release | priority medium - a release cannot carry it, whatever the clause reasoning says |
| BG1963 | would block a release | priority medium - a release cannot carry it, whatever the clause reasoning says |
| BG1964 | would block a release | priority medium - a release cannot carry it, whatever the clause reasoning says |
| open defects | defects vs goal | 10 BLOCKING, 4 leavable |
| batch | caller-check | 40 unit(s) of 40 ship a mechanism with no named caller |

### Tokens by model

| Model | Tokens |
| --- | --- |
| mixed | 12,590,100 |

Total 12,590,100, of which delegated 247,484. Coverage: 1 session(s);
read from stamps, with the opening reading taken from the legacy session_token_baseline this run predates the open stamp.

**Effort.** The reasoning effort each unit's agents were dispatched at, as the plan this run was
opened from stamped it: builder inherit (42 units); reviewer inherit (42 units).

**Prices.** Each model the Dollar cost row priced, at the prices this page was filed with (its
own price table), in US dollars per million tokens, beside that model's dollars.

| Model | Input | Output | Cache write 5m | Cache write 1h | Cache read | Effective | Source | Dollars |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| claude-opus-5-5 | $4.00 | $20.00 | $5.00 | $8.00 | $0.20 | 2026-11-06 | <https://platform.claude.com/docs/en/about-claude/pricing> (Model pricing table, read 2026-11-06) | $114.30 |
| claude-sonnet-5-5 | $2.00 | $10.00 | $2.50 | $4.00 | $0.10 | 2026-11-06 | <https://platform.claude.com/docs/en/about-claude/pricing> (Model pricing table, read 2026-11-06) | $21.48 |

**Cost by role.** The session's spend by role, each cell as `sprint cost --anatomy` prints it,
from 98eadee4-e2a4-402b-bf0e-afd12f29274a, 429 subagent transcript(s); total agents 95, calls 2,605, priced 56,438,383; $135.65 in dollars, no unpriced model's tokens excluded. Priced in input-equivalent tokens; split is each
part's share of the role's priced cost; context is input + cache write + cache read per call.

| Role | Agents | Calls | Priced tokens | Share | Cache read | Cache write | Output | First context | Avg context |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| orchestrator | 1 | 647 | 20,136,750 | 35.7% | 79.3% | 14.6% | 6.1% | 253,188 | 248,976 |
| builder | 3 | 45 | 817,078 | 1.4% | 45.9% | 32.4% | 21.6% | 53,570 | 88,116 |
| reviewer | 0 | 0 | 0 | 0.0% | not available | not available | not available | not available | not available |
| repair | 0 | 0 | 0 | 0.0% | not available | not available | not available | not available | not available |
| other | 91 | 1,913 | 35,484,556 | 62.9% | 50.7% | 33.4% | 15.9% | 53,634 | 98,939 |

**Spend by role and model.** orchestrator on claude-opus-5-5: 161,335,161 tokens, $48.62; builder on claude-opus-5-5: 3,595,731 tokens, $2.16; builder on claude-sonnet-5-5: 404,821 tokens, $0.18; other on claude-opus-5-5: 116,222,034 tokens, $63.39; other on claude-sonnet-5-5: 74,175,098 tokens, $21.30.

**Cache-read trend.** Each role's cache-read share in this run, as the Cost by role table states
it, beside its mean over the 5 most recent pages signed before this page was generated that state the role's share, the run's own pages left out. The change is in percentage points; a role no earlier
page measures reads not available, never 0.

| Role | This run | Earlier mean | Change | Runs averaged | Pages averaged |
| --- | --- | --- | --- | --- | --- |
| orchestrator | 79.3% | 75.3% | +4.0 points | 5 | RPT0049, RPT0050, RPT0051, RPT0052, RPT0057 |
| builder | 45.9% | 51.0% | -5.1 points | 5 | RPT0049, RPT0050, RPT0051, RPT0052, RPT0057 |
| reviewer | not available | 41.0% | not available - this run's closing reading states no cache-read share for this role | 5 | RPT0047, RPT0049, RPT0050, RPT0051, RPT0052 |
| repair | not available | 49.2% | not available - this run's closing reading states no cache-read share for this role | 5 | RPT0045, RPT0047, RPT0048, RPT0050, RPT0052 |
| other | 50.7% | 49.8% | +0.9 points | 5 | RPT0046, RPT0047, RPT0048, RPT0052, RPT0057 |

**Cache writes by role.** Each role's cache writes at the run's closing reading, in tokens, split
into growth and re-writes after expiry: growth is a call's cache write within its kind's lifetime of the call before it in its transcript (300 seconds for cache_write_5m, 3,600 seconds for cache_write_1h), and a re-write follows a longer gap and counts the call's whole write, so it overstates by one turn. The re-write share is the role's
re-writes over its cache writes. A role reads not available when any agent in it has a model
call's usage record with no readable timestamp or no message id, and the share of a role that
wrote no cache reads not available, never 0.

| Role | Growth | Re-written after five-minute expiry | Re-written after one-hour expiry | Re-write share |
| --- | --- | --- | --- | --- |
| orchestrator | 966,000 | 0 | 501,510 | 34.2% |
| builder | 212,077 | 0 | 0 | 0.0% |
| reviewer | 0 | 0 | 0 | not available - this role wrote no cache |
| repair | 0 | 0 | 0 | not available - this role wrote no cache |
| other | 7,496,721 | 1,995,443 | 0 | 21.0% |

### DORA

| Key | This run | Mapping | Elite band | Derived from |
| --- | --- | --- | --- | --- |
| Deployment frequency | 2 | a push to main IS the deployment in this trunk-based repository: there is no separate deploy step, and CI on that commit is what decides whether the change stood up | on demand | forge runs 49091825520/48988318015 - 2 push-triggered run(s) on main in the run window |
| Lead time for changes | 28h 36m | the span from the run's first commit on main to its last - per-commit lead time is not derived, because the work is committed locally and pushed in batches | under a day | git history - first to last of 104 commit(s) |
| Change failure rate | 0% | a push to main IS the deployment in this trunk-based repository: there is no separate deploy step, and CI on that commit is what decides whether the change stood up; the rate is the share of push-triggered CI runs on main that concluded failure or timed out - a cancelled or skipped run is not a failed deployment | 0-15% | forge runs 49091825520/48988318015 - 2 deployment(s); 0 failed on none |
| Time to restore | no restore needed | per red streak on main, in creation order, the span from its first failure's conclusion to the conclusion of the first push-triggered run created after it that concluded success, floored at zero; the median over the window's restored streaks, or not restored while the window's last streak is still red | under an hour | forge runs 49091825520/48988318015 - no push-triggered run on main concluded failure |

### Release change failure rate

NOT MEASURED - no incident recorded: an incident is an issue whose `## Root Cause` section is written, triaged into the escaped bugs it caused; window 2026-09-15 to 2026-12-13 (both days included), 14-day settling period (consulted sdlc-studio/reports/releases.jsonl)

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
- Units the delivery review judged: 41
- Verdict rows per judged unit: 1.20
- REJECTs: 4, of which 2 name a [regression], 2 a [new] marked BLOCKING and 4 a [gap]
- Units whose REJECTs named a [regression]: 2 of 41, 4.9 per hundred judged units

This run's dollars per point beside the 5 most recent runs signed before this page was generated whose latest such page states a dollars per point, the run's own pages left out. Each earlier figure is shown as its page
filed it, under that run's own meter and price table, and is never re-priced, so part of a
difference can be measurement.

| Run | Report | Signed | Dollars per point | Qualifiers | Source |
| --- | --- | --- | --- | --- | --- |
| RUN-01M8SNP2 | RPT0049 | 2026-12-03 | $2.30 | price table effective 2026-11-30 | sdlc-studio/reports/RPT0049.json |
| RUN-01M8XZ1C | RPT0050 | 2026-12-05 | $4.98 | price table effective 2026-11-30 | sdlc-studio/reports/RPT0050.json |
| RUN-01M93MJX | RPT0051 | 2026-12-05 | $3.58 | price table effective 2026-11-30 | sdlc-studio/reports/RPT0051.json |
| RUN-01M96Y8T | RPT0052 | 2026-12-08 | $2.77 | price table effective 2026-11-30 | sdlc-studio/reports/RPT0052.json |
| RUN-01M9J4FZ | RPT0057 | 2026-12-12 | $2.16 | price table effective 2026-11-30 | sdlc-studio/reports/RPT0057.json |
| this run | this page | not signed | $2.56 | price table effective 2026-11-30 | this page's Estimates |

### Rulings

Persona seats ruled 0 time(s), 0 of them by citing a
precedent; the operator ruled 5 time(s).

### Waivers in force

no gate stood down for this seal - the log was read and carries no accepted waiver dated inside this report's window

### Lane yield

3 refusal(s) in this run. A refusal is a candidate catch when the next commit changed code or a test from what was refused, paperwork when it changed only artefacts, baselines, indexes or docs, and pending until a commit follows it. The tally is the closing clone's refusal log as the close read it. A measure, not a gate: listing a lane for deletion refuses nothing and
files nothing.

| Lane | Refusals | Candidate catches | Paperwork | Last three runs |
| --- | --- | --- | --- | --- |
| gate | 1 | 0 | 1 | 4 candidate catch(es) over 3 runs |
| links | 0 | 0 | 0 | 3 candidate catch(es) over 3 runs |
| markdown | 1 | 1 | 0 | 1 candidate catch(es) over 3 runs |
| message-refs | 1 | 0 | 1 | delete candidate: 3 refusal(s) over 3 runs and no candidate catch |
| neutrality | 0 | 0 | 0 | 4 candidate catch(es) over 3 runs |

### Lessons

45 lesson class(es) in force at this close.

| Lesson | Class | State | Hits this run | Hits in total |
| --- | --- | --- | --- | --- |
| LC-001 | mutant never applied | graduating (CR0751) | 0 | 4 |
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
| LC-033 | a bug groomed for a lane names its fragment | active | 0 | 1 |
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
| LC-051 | a spec claim pins its own row | graduating (CR0784) | 0 | 2 |
| LC-052 | a diff parser reads hunk structure | active | 0 | 0 |
| LC-053 | measure a timing diagnosis on a clean and a dirty tree | active | 0 | 0 |
| LC-054 | a reviewer judges in its own worktree | active | 0 | 0 |
| LC-055 | brief every reviewer on tracked-file rules | active | 0 | 0 |
| LC-056 | widen a fallback only where the header has no owner | active | 0 | 0 |
| LC-057 | select the hygiene and census tests whenever a test module changes | active | 0 | 0 |
| LC-058 | re-rule the story a bug fix contradicts in the same unit | active | 0 | 0 |
| LC-059 | run out-of-Affects mutants by hand and record them apart | active | 0 | 0 |
| LC-060 | pin sys.modules for any test that wraps a module a call-time import reads | active | 0 | 0 |
| LC-061 | a reviewer's in-scope pre-existing shape becomes a bug at once | active | 0 | 0 |
| LC-062 | a bug whose fix contradicts a shipped story goes to the operator at plan time | active | 0 | 0 |
