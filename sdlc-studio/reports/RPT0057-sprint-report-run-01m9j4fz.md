# Sprint Report: RUN-01M9J4FZ

READY TO SIGN

## Goal

Every open bug is fixed, so the backlog holds only what Run B's own reviews newly find

**Verdict: Judged partial** - All 49 units left in the batch reached Fixed or Done on an independent review, including the cost meter fix (BG1904) and the corrected-spend ledger (US1438). The panel's three seats each judged the clause partial: BG1753 was dropped (its fix contradicts US1358 AC2), BG1884 and BG1885 stayed Open at the review cap with their carries BG1905 and BG1910, and BG1903 (filed this run, outside the batch) is still Open, so the backlog holds more than this run's own new findings (BG1912 to BG1946).

> **Run:** 2026-12-11T08:40:44Z to 2026-12-11T19:11:08Z (10.5h)
> **Verified on:** 1db3113d6e84352354d73e821fa475d05b387a11   **Fingerprint:** c9eaf45919cda86c

## Estimates

How far the plan's forecast was from what the run took. Points are compared over the
delivered units; minutes over the units' own measured minutes, summed over the units that also
carry a forecast; tokens over the whole run. The run's wall-clock span stands on its own
line with no ratio. Ratio is actual over forecast.

| Measure | Forecast | Actual | Ratio | Over |
| --- | --- | --- | --- | --- |
| Points | 82 | 82 | 1.0x | 49 of 49 delivered unit(s) |
| Minutes | 2743.2 | 6036.5 | 2.2x | measured active minutes (spans or agent minutes) against their forecast, over the 48 of 49 unit(s) planned or added and not dropped that carry both |
| Wall-clock span | 874.8 | 630.4 | 0.72x | the run's minutes, start to end, so waiting counts; never compared with the Minutes row's active work; forecast: the plan's points over points per elapsed hour (measured: median points per elapsed hour of RPT0052, RPT0053, RPT0054, RPT0055, RPT0056), never the active-minutes forecast, which the Minutes row compares; forecasts are descriptive: each is the plan's points times a rate measured from earlier runs, and no ratio refuses or warns |
| Priced cost | 159,000,214 | 81,953,004 | 0.52x | priced input-equivalent tokens, the run's headline cost, each component times its weight: input + output + cache write 16,640,031 (input 8,900 x1, output 2,214,601 x5, cache write 5m 12,664,020 x1.25, cache write 1h 1,752,510 x2, cache read 515,360,541 x0.1); the sum is the Tokens row; read from the main thread and every subagent transcript, once per message; forecast: the plan's points times its priced per point rate (measured: median priced per point of RETRO0160, RETRO0161, RETRO0162, RETRO0165, RETRO0166) |
| Tokens | 16,840,832 | 16,640,031 | 0.99x | the whole run: forecast over 49 of 49 unit(s) planned or added and not dropped; actual is the run meter, which reads the main thread and every subagent transcript, so the subagents are already in the reading and the 2 delegated total(s) supplied are not added |
| Priced per point | 1,939,027 | 999,427 | 0.52x | the Priced cost row over the 82 point(s) of the 49 delivered unit(s), in priced input-equivalent tokens per point; forecast: the plan's points times its priced per point rate (measured: median priced per point of RETRO0160, RETRO0161, RETRO0162, RETRO0165, RETRO0166) |
| Dollar cost | $636.00 | $176.83 | 0.28x | estimated US dollars: each model's own components in the Priced cost row times that model's list prices; price table effective 2026-11-30; covers 100.0% of the priced tokens; forecast: the plan's priced forecast at claude-opus-5-5's input price per million, price table effective 2026-11-30 |
| Dollars per point | $7.76 | $2.16 | 0.28x | the Dollar cost row over the 82 point(s) of the 49 delivered unit(s); price table effective 2026-11-30; forecast: the plan's priced forecast at claude-opus-5-5's input price per million, price table effective 2026-11-30 |

Each cell names its source. A figure labelled agent minutes or agent tokens sums the agent
totals tagged to that unit; an unlabelled one is measured over the unit's own open span. The
actual on the Minutes row above sums these minutes over the units that also carry a forecast;
spans of units open at the same time overlap, so that sum can exceed the wall-clock span.

| Unit | Dollars | Forecast minutes | Minutes | Forecast tokens | Tokens | Priced |
| --- | --- | --- | --- | --- | --- | --- |
| BG1900 | NOT MEASURED - no agent returned for it was priced from its own transcript | 33.9 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG1900 --delegated-minutes M` | 205,376 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG1900 --delegated-minutes M` | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG1900 --agent A` |
| BG1613 | NOT MEASURED - no agent returned for it was priced from its own transcript | 33.9 | 10.4 | 205,376 | 0 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG1613 --agent A` |
| BG1615 | NOT MEASURED - no agent returned for it was priced from its own transcript | 67.7 | 110.3 | 410,752 | 0 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG1615 --agent A` |
| BG1642 | NOT MEASURED - no agent returned for it was priced from its own transcript | 67.7 | 21.3 | 410,752 | 0 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG1642 --agent A` |
| BG1665 | NOT MEASURED - no agent returned for it was priced from its own transcript | 101.6 | 308.3 | 616,128 | NOT MEASURED - not recorded on its In Progress span | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG1665 --agent A` |
| BG1671 | NOT MEASURED - no agent returned for it was priced from its own transcript | 33.9 | 15.5 | 205,376 | 0 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG1671 --agent A` |
| BG1679 | NOT MEASURED - no agent returned for it was priced from its own transcript | 67.7 | 40.2 | 410,752 | 0 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG1679 --agent A` |
| BG1696 | NOT MEASURED - no agent returned for it was priced from its own transcript | 101.6 | 75.3 | 616,128 | 2,295,619 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG1696 --agent A` |
| BG1722 | NOT MEASURED - no agent returned for it was priced from its own transcript | 67.7 | 41.3 | 410,752 | 0 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG1722 --agent A` |
| BG1733 | NOT MEASURED - no agent returned for it was priced from its own transcript | 67.7 | 381.4 | 410,752 | NOT MEASURED - not recorded on its In Progress span | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG1733 --agent A` |
| BG1738 | NOT MEASURED - no agent returned for it was priced from its own transcript | 67.7 | 202.5 | 410,752 | NOT MEASURED - not recorded on its In Progress span | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG1738 --agent A` |
| BG1741 | NOT MEASURED - no agent returned for it was priced from its own transcript | 67.7 | 15.8 | 410,752 | 0 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG1741 --agent A` |
| BG1754 | NOT MEASURED - no agent returned for it was priced from its own transcript | 101.6 | 97.7 | 616,128 | 0 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG1754 --agent A` |
| BG1755 | NOT MEASURED - no agent returned for it was priced from its own transcript | 67.7 | 43.8 | 410,752 | 0 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG1755 --agent A` |
| BG1756 | NOT MEASURED - no agent returned for it was priced from its own transcript | 67.7 | 191.4 | 410,752 | NOT MEASURED - not recorded on its In Progress span | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG1756 --agent A` |
| BG1787 | NOT MEASURED - no agent returned for it was priced from its own transcript | 67.7 | 45.5 | 410,752 | 0 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG1787 --agent A` |
| BG1850 | NOT MEASURED - no agent returned for it was priced from its own transcript | 67.7 | 119.2 | 410,752 | 3,225,382 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG1850 --agent A` |
| BG1851 | $1.65 estimated | 101.6 | 5.9 agent minutes | 616,128 | 148,980 agent tokens | 553,136 priced |
| BG1852 | NOT MEASURED - no agent returned for it was priced from its own transcript | 33.9 | 72.4 | 205,376 | 1,583,651 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG1852 --agent A` |
| BG1854 | NOT MEASURED - no agent returned for it was priced from its own transcript | 33.9 | 69.1 | 205,376 | 1,616,738 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG1854 --agent A` |
| BG1878 | NOT MEASURED - no agent returned for it was priced from its own transcript | 33.9 | 42.2 | 205,376 | 0 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG1878 --agent A` |
| BG1879 | NOT MEASURED - no agent returned for it was priced from its own transcript | 67.7 | 185.3 | 410,752 | NOT MEASURED - not recorded on its In Progress span | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG1879 --agent A` |
| BG1880 | NOT MEASURED - no agent returned for it was priced from its own transcript | 33.9 | 377.3 | 205,376 | NOT MEASURED - not recorded on its In Progress span | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG1880 --agent A` |
| BG1881 | NOT MEASURED - no agent returned for it was priced from its own transcript | 33.9 | 260.9 | 205,376 | NOT MEASURED - not recorded on its In Progress span | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG1881 --agent A` |
| BG1882 | NOT MEASURED - no agent returned for it was priced from its own transcript | 67.7 | 120.5 | 410,752 | 0 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG1882 --agent A` |
| BG1883 | NOT MEASURED - no agent returned for it was priced from its own transcript | 33.9 | 302.1 | 205,376 | NOT MEASURED - not recorded on its In Progress span | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG1883 --agent A` |
| BG1886 | NOT MEASURED - no agent returned for it was priced from its own transcript | 67.7 | 232.5 | 410,752 | NOT MEASURED - not recorded on its In Progress span | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG1886 --agent A` |
| BG1887 | NOT MEASURED - no agent returned for it was priced from its own transcript | 67.7 | 93.7 | 410,752 | 2,190,979 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG1887 --agent A` |
| BG1888 | NOT MEASURED - no agent returned for it was priced from its own transcript | 67.7 | 62.1 | 410,752 | 1,603,042 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG1888 --agent A` |
| BG1889 | NOT MEASURED - no agent returned for it was priced from its own transcript | 67.7 | 299.9 | 410,752 | NOT MEASURED - not recorded on its In Progress span | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG1889 --agent A` |
| BG1890 | NOT MEASURED - no agent returned for it was priced from its own transcript | 33.9 | 189.1 | 205,376 | NOT MEASURED - not recorded on its In Progress span | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG1890 --agent A` |
| BG1891 | $1.29 estimated | 67.7 | 5.7 agent minutes | 410,752 | 126,143 agent tokens | 428,482 priced |
| BG1892 | NOT MEASURED - no agent returned for it was priced from its own transcript | 33.9 | 64.8 | 205,376 | 1,150,835 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG1892 --agent A` |
| BG1893 | NOT MEASURED - no agent returned for it was priced from its own transcript | 33.9 | 80.1 | 205,376 | 0 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG1893 --agent A` |
| BG1894 | NOT MEASURED - no agent returned for it was priced from its own transcript | 33.9 | 174.6 | 205,376 | NOT MEASURED - not recorded on its In Progress span | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG1894 --agent A` |
| BG1895 | NOT MEASURED - no agent returned for it was priced from its own transcript | 33.9 | 79.5 | 205,376 | 2,430,531 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG1895 --agent A` |
| BG1896 | NOT MEASURED - no agent returned for it was priced from its own transcript | 33.9 | 238.8 | 205,376 | NOT MEASURED - not recorded on its In Progress span | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG1896 --agent A` |
| BG1897 | NOT MEASURED - no agent returned for it was priced from its own transcript | 33.9 | 178.8 | 205,376 | NOT MEASURED - not recorded on its In Progress span | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG1897 --agent A` |
| BG1898 | NOT MEASURED - no agent returned for it was priced from its own transcript | 33.9 | 175.7 | 205,376 | NOT MEASURED - not recorded on its In Progress span | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG1898 --agent A` |
| BG1899 | NOT MEASURED - no agent returned for it was priced from its own transcript | 67.7 | 119.2 | 410,752 | 2,743,593 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG1899 --agent A` |
| BG1901 | NOT MEASURED - no agent returned for it was priced from its own transcript | 33.9 | 114.4 | 205,376 | 2,876,582 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG1901 --agent A` |
| BG1902 | NOT MEASURED - no agent returned for it was priced from its own transcript | 33.9 | 34.7 | 205,376 | 1,008,159 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG1902 --agent A` |
| BG1904 | NOT MEASURED - no agent returned for it was priced from its own transcript | 169.2 | 221.2 | 1,026,880 | NOT MEASURED - not recorded on its In Progress span | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG1904 --agent A` |
| US1438 | NOT MEASURED - no agent returned for it was priced from its own transcript | 101.6 | 88.1 | 616,128 | 2,679,423 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units US1438 --agent A` |
| BG1906 | NOT MEASURED - no agent returned for it was priced from its own transcript | 33.9 | 245.0 | 205,376 | 5,845,170 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG1906 --agent A` |
| BG1907 | NOT MEASURED - no agent returned for it was priced from its own transcript | 33.9 | 70.9 | 205,376 | 1,814,683 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG1907 --agent A` |
| BG1908 | NOT MEASURED - no agent returned for it was priced from its own transcript | 33.9 | 43.2 | 205,376 | 1,359,415 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG1908 --agent A` |
| BG1909 | NOT MEASURED - no agent returned for it was priced from its own transcript | 33.9 | 35.4 | 205,376 | 850,022 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG1909 --agent A` |
| BG1911 | NOT MEASURED - no agent returned for it was priced from its own transcript | 33.9 | 33.6 | 205,376 | 759,029 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG1911 --agent A` |

## Delivered to plan

| Measure | Units | Points |
| --- | --- | --- |
| Planned | 45 | 75 |
| Delivered of the plan | 42 | 69 |
| Added mid-run and delivered | 7 of 7 added | 13 |
| Dropped | 3 | 6 |
| Carried undelivered | 0 | 0 |

Points here are the sizes the plan recorded: a unit resized since keeps its planned size and
shows its current size below, and an added unit is sized when it is added. Added units are work
outside the plan and are never counted as delivering it. Points delivered at their current
size, plan and added together: 82.

| Unit | Planned points | Points | Outcome | Review rounds |
| --- | --- | --- | --- | --- |
| BG1900 | 1 | 1 | delivered | 1 |
| BG1613 | 1 | 1 | delivered | 1 |
| BG1615 | 2 | 2 | delivered | 2 |
| BG1642 | 2 | 2 | delivered | 1 |
| BG1665 | 3 | 3 | delivered | 2 |
| BG1671 | 1 | 1 | delivered | 1 |
| BG1679 | 2 | 2 | delivered | 1 |
| BG1696 | 3 | 3 | delivered | 1 |
| BG1722 | 2 | 2 | delivered | 1 |
| BG1733 | 2 | 2 | delivered | 1 |
| BG1738 | 2 | 2 | delivered | 1 |
| BG1741 | 2 | 2 | delivered | 1 |
| BG1753 | 3 | 3 | dropped - built and staged, but its fix contradicts US1358 AC2 (the rejecting seat's round-two APPROVE moves the unit on the standing approve) and critic.repair_seat still briefs only the rejecting seat, so landing it alone would hold every two-seat repair with no qa brief issued; carried to the next run with US1358 AC2 re-ruled and repair_seat in its Affects | 0 |
| BG1754 | 3 | 3 | delivered | 1 |
| BG1755 | 2 | 2 | delivered | 1 |
| BG1756 | 2 | 2 | delivered | 1 |
| BG1787 | 2 | 2 | delivered | 1 |
| BG1850 | 2 | 2 | delivered | 1 |
| BG1851 | 3 | 3 | delivered | 3 |
| BG1852 | 1 | 1 | delivered | 1 |
| BG1854 | 1 | 1 | delivered | 1 |
| BG1878 | 1 | 1 | delivered | 1 |
| BG1879 | 2 | 2 | delivered | 1 |
| BG1880 | 1 | 1 | delivered | 2 |
| BG1881 | 1 | 1 | delivered | 1 |
| BG1882 | 2 | 2 | delivered | 2 |
| BG1883 | 1 | 1 | delivered | 2 |
| BG1884 | 1 | 1 | dropped - carried at the review cap: BG1905 | 2 |
| BG1885 | 2 | 2 | dropped - carried at the review cap: BG1910 | 2 |
| BG1886 | 2 | 2 | delivered | 1 |
| BG1887 | 2 | 2 | delivered | 1 |
| BG1888 | 2 | 2 | delivered | 1 |
| BG1889 | 2 | 2 | delivered | 2 |
| BG1890 | 1 | 1 | delivered | 1 |
| BG1891 | 2 | 2 | delivered | 3 |
| BG1892 | 1 | 1 | delivered | 1 |
| BG1893 | 1 | 1 | delivered | 1 |
| BG1894 | 1 | 1 | delivered | 1 |
| BG1895 | 1 | 1 | delivered | 1 |
| BG1896 | 1 | 1 | delivered | 1 |
| BG1897 | 1 | 1 | delivered | 1 |
| BG1898 | 1 | 1 | delivered | 1 |
| BG1899 | 2 | 2 | delivered | 1 |
| BG1901 | 1 | 1 | delivered | 1 |
| BG1902 | 1 | 1 | delivered | 1 |
| BG1904 | 5 | 5 | added - no reason recorded; delivered | 1 |
| US1438 | 3 | 3 | added - no reason recorded; delivered | 1 |
| BG1906 | 1 | 1 | added - no reason recorded; delivered | 2 |
| BG1907 | 1 | 1 | added - no reason recorded; delivered | 1 |
| BG1908 | 1 | 1 | added - no reason recorded; delivered | 1 |
| BG1909 | 1 | 1 | added - no reason recorded; delivered | 1 |
| BG1911 | 1 | 1 | added - no reason recorded; delivered | 1 |

## Known issues handed over

2 open finding(s) raised in the run, 47 close gap(s), 0 carried unit(s)

| Issue | Priority | Detail |
| --- | --- | --- |
| BG1905 | Low | BG1884 did not converge in review: round 2 REJECT findings - deferred, ruled by Claude (orchestrator) |
| BG1910 | Low | BG1885 did not converge in review: round 2 REJECT findings - deferred, ruled by Claude (orchestrator) |
| unpriced | close gap | BG1900: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1900 --agent A` |
| unpriced | close gap | BG1613: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1613 --agent A` |
| unpriced | close gap | BG1615: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1615 --agent A` |
| unpriced | close gap | BG1642: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1642 --agent A` |
| unpriced | close gap | BG1665: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1665 --agent A` |
| unpriced | close gap | BG1671: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1671 --agent A` |
| unpriced | close gap | BG1679: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1679 --agent A` |
| unpriced | close gap | BG1696: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1696 --agent A` |
| unpriced | close gap | BG1722: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1722 --agent A` |
| unpriced | close gap | BG1733: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1733 --agent A` |
| unpriced | close gap | BG1738: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1738 --agent A` |
| unpriced | close gap | BG1741: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1741 --agent A` |
| unpriced | close gap | BG1754: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1754 --agent A` |
| unpriced | close gap | BG1755: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1755 --agent A` |
| unpriced | close gap | BG1756: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1756 --agent A` |
| unpriced | close gap | BG1787: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1787 --agent A` |
| unpriced | close gap | BG1850: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1850 --agent A` |
| unpriced | close gap | BG1852: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1852 --agent A` |
| unpriced | close gap | BG1854: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1854 --agent A` |
| unpriced | close gap | BG1878: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1878 --agent A` |
| unpriced | close gap | BG1879: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1879 --agent A` |
| unpriced | close gap | BG1880: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1880 --agent A` |
| unpriced | close gap | BG1881: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1881 --agent A` |
| unpriced | close gap | BG1882: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1882 --agent A` |
| unpriced | close gap | BG1883: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1883 --agent A` |
| unpriced | close gap | BG1886: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1886 --agent A` |
| unpriced | close gap | BG1887: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1887 --agent A` |
| unpriced | close gap | BG1888: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1888 --agent A` |
| unpriced | close gap | BG1889: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1889 --agent A` |
| unpriced | close gap | BG1890: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1890 --agent A` |
| unpriced | close gap | BG1892: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1892 --agent A` |
| unpriced | close gap | BG1893: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1893 --agent A` |
| unpriced | close gap | BG1894: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1894 --agent A` |
| unpriced | close gap | BG1895: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1895 --agent A` |
| unpriced | close gap | BG1896: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1896 --agent A` |
| unpriced | close gap | BG1897: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1897 --agent A` |
| unpriced | close gap | BG1898: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1898 --agent A` |
| unpriced | close gap | BG1899: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1899 --agent A` |
| unpriced | close gap | BG1901: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1901 --agent A` |
| unpriced | close gap | BG1902: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1902 --agent A` |
| unpriced | close gap | BG1904: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1904 --agent A` |
| unpriced | close gap | US1438: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units US1438 --agent A` |
| unpriced | close gap | BG1906: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1906 --agent A` |
| unpriced | close gap | BG1907: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1907 --agent A` |
| unpriced | close gap | BG1908: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1908 --agent A` |
| unpriced | close gap | BG1909: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1909 --agent A` |
| unpriced | close gap | BG1911: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1911 --agent A` |

## Sign-off

| Signed by | Date | Fingerprint signed |
| --- | --- | --- |
| Darren Benson | 2026-12-12T10:42:14Z | c9eaf45919cda86c |

Signing records the principal, the date and this report's fingerprint against RUN-01M9J4FZ.

## Appendix

### Goal judgement

What the close judged against the sprint goal: the goal panel's verdict, each open defect ruled
blocking with its reason, the count of blocking and leavable defects, and the caller-check. The
close refuses on none of them; they are here for the signer to weigh.

| Item | Ruling | Detail |
| --- | --- | --- |
| sprint goal | goal panel | partial over 1 clause(s), 3 seat(s), no seat matched the author; partial: Every open bug is fixed, so the backlog holds only what Run B's own reviews newly find |
| BG1903 | would block a release | priority high - a release cannot carry it, whatever the clause reasoning says |
| BG1912 | would block a release | priority medium - a release cannot carry it, whatever the clause reasoning says |
| BG1915 | would block a release | priority medium - a release cannot carry it, whatever the clause reasoning says |
| BG1919 | would block a release | priority medium - a release cannot carry it, whatever the clause reasoning says |
| BG1925 | would block a release | priority medium - a release cannot carry it, whatever the clause reasoning says |
| BG1932 | would block a release | priority medium - a release cannot carry it, whatever the clause reasoning says |
| BG1939 | would block a release | priority medium - a release cannot carry it, whatever the clause reasoning says |
| BG1941 | would block a release | priority medium - a release cannot carry it, whatever the clause reasoning says |
| BG1943 | would block a release | priority medium - a release cannot carry it, whatever the clause reasoning says |
| BG1945 | would block a release | priority medium - a release cannot carry it, whatever the clause reasoning says |
| open defects | defects vs goal | 10 BLOCKING, 31 leavable |
| batch | caller-check | 49 unit(s) of 49 ship a mechanism with no named caller |

### Tokens by model

| Model | Tokens |
| --- | --- |
| mixed | 16,640,031 |

Total 16,640,031, of which delegated 275,123. Coverage: 2 session(s);
read from stamps, with the opening reading taken from the legacy session_token_baseline this run predates the open stamp.

**Effort.** The reasoning effort each unit's agents were dispatched at, as the plan this run was
opened from stamped it: builder inherit (45 units); reviewer inherit (45 units).

**Prices.** Each model the Dollar cost row priced, at the prices this page was filed with (its
own price table), in US dollars per million tokens, beside that model's dollars.

| Model | Input | Output | Cache write 5m | Cache write 1h | Cache read | Effective | Source | Dollars |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| claude-opus-5-5 | $4.00 | $20.00 | $5.00 | $8.00 | $0.20 | 2026-11-06 | <https://platform.claude.com/docs/en/about-claude/pricing> (Model pricing table, read 2026-11-06) | $128.92 |
| claude-sonnet-5-5 | $2.00 | $10.00 | $2.50 | $4.00 | $0.10 | 2026-11-06 | <https://platform.claude.com/docs/en/about-claude/pricing> (Model pricing table, read 2026-11-06) | $47.91 |

**Cost by role.** The session's spend by role, each cell as `sprint cost --anatomy` prints it,
from 98eadee4-e2a4-402b-bf0e-afd12f29274a, 325 subagent transcript(s); total agents 120, calls 4,072, priced 81,895,084; $176.70 in dollars, no unpriced model's tokens excluded. Priced in input-equivalent tokens; split is each
part's share of the role's priced cost; context is input + cache write + cache read per call.

| Role | Agents | Calls | Priced tokens | Share | Cache read | Cache write | Output | First context | Avg context |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| orchestrator | 1 | 887 | 26,882,089 | 32.8% | 80.1% | 13.0% | 6.8% | 358,473 | 244,801 |
| builder | 2 | 55 | 981,618 | 1.2% | 50.6% | 30.2% | 19.2% | 53,201 | 94,610 |
| reviewer | 0 | 0 | 0 | 0.0% | not available | not available | not available | not available | not available |
| repair | 0 | 0 | 0 | 0.0% | not available | not available | not available | not available | not available |
| other | 117 | 3,130 | 54,031,377 | 66.0% | 54.5% | 28.7% | 16.7% | 53,536 | 98,061 |

**Spend by role and model.** orchestrator on claude-opus-5-5: 217,506,089 tokens, $64.45; builder on claude-opus-5-5: 5,241,194 tokens, $2.93; other on claude-opus-5-5: 103,450,216 tokens, $61.41; other on claude-sonnet-5-5: 205,288,614 tokens, $47.91.

**Cache-read trend.** Each role's cache-read share in this run, as the Cost by role table states
it, beside its mean over the 5 most recent pages signed before this page was generated that state the role's share, the run's own pages left out. The change is in percentage points; a role no earlier
page measures reads not available, never 0.

| Role | This run | Earlier mean | Change | Runs averaged | Pages averaged |
| --- | --- | --- | --- | --- | --- |
| orchestrator | 80.1% | 75.3% | +4.8 points | 5 | RPT0048, RPT0049, RPT0050, RPT0051, RPT0052 |
| builder | 50.6% | 50.7% | -0.1 points | 5 | RPT0048, RPT0049, RPT0050, RPT0051, RPT0052 |
| reviewer | not available | 41.0% | not available - this run's closing reading states no cache-read share for this role | 5 | RPT0047, RPT0049, RPT0050, RPT0051, RPT0052 |
| repair | not available | 49.2% | not available - this run's closing reading states no cache-read share for this role | 5 | RPT0045, RPT0047, RPT0048, RPT0050, RPT0052 |
| other | 54.5% | 48.8% | +5.7 points | 5 | RPT0045, RPT0046, RPT0047, RPT0048, RPT0052 |

**Cache writes by role.** Each role's cache writes at the run's closing reading, in tokens, split
into growth and re-writes after expiry: growth is a call's cache write within its kind's lifetime of the call before it in its transcript (300 seconds for cache_write_5m, 3,600 seconds for cache_write_1h), and a re-write follows a longer gap and counts the call's whole write, so it overstates by one turn. The re-write share is the role's
re-writes over its cache writes. A role reads not available when any agent in it has a model
call's usage record with no readable timestamp or no message id, and the share of a role that
wrote no cache reads not available, never 0.

| Role | Growth | Re-written after five-minute expiry | Re-written after one-hour expiry | Re-write share |
| --- | --- | --- | --- | --- |
| orchestrator | 1,423,266 | 0 | 327,409 | 18.7% |
| builder | 237,375 | 0 | 0 | 0.0% |
| reviewer | 0 | 0 | 0 | not available - this role wrote no cache |
| repair | 0 | 0 | 0 | not available - this role wrote no cache |
| other | 10,418,069 | 2,008,576 | 0 | 16.2% |

### DORA

| Key | This run | Mapping | Elite band | Derived from |
| --- | --- | --- | --- | --- |
| Deployment frequency | 131 | a push to main IS the deployment in this trunk-based repository: there is no separate deploy step, and CI on that commit is what decides whether the change stood up; with no forge run data a deployment is counted as a commit on main inside the run window | on demand | git history - 131 commit(s) on main inside the run window |
| Lead time for changes | 10h 1m | the span from the run's first commit on main to its last - per-commit lead time is not derived, because the work is committed locally and pushed in batches | under a day | git history - first to last of 131 commit(s) |
| Change failure rate | NOT MEASURED - no forge run data | a push to main IS the deployment in this trunk-based repository: there is no separate deploy step, and CI on that commit is what decides whether the change stood up; the rate is the share of push-triggered CI runs on main that concluded failure or timed out - a cancelled or skipped run is not a failed deployment | 0-15% | no push-triggered CI run is readable for this run window |
| Time to restore | NOT MEASURED - no forge run data | per red streak on main, in creation order, the span from its first failure's conclusion to the conclusion of the first push-triggered run created after it that concluded success, floored at zero; the median over the window's restored streaks, or not restored while the window's last streak is still red | under an hour | no push-triggered CI run is readable for this run window |

### Release change failure rate

NOT MEASURED - every release in the window is still inside the 14-day settling period: 6.5.0, 6.5.1, 6.6.0, 6.6.1; window 2026-09-13 to 2026-12-11 (both days included), 14-day settling period (consulted sdlc-studio/reports/releases.jsonl)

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
- Units the delivery review judged: 51
- Verdict rows per judged unit: 1.25
- REJECTs: 13, of which 7 name a [regression], 6 a [new] marked BLOCKING and 12 a [gap]
- Units whose REJECTs named a [regression]: 7 of 51, 13.7 per hundred judged units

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
| this run | this page | not signed | $2.16 | price table effective 2026-11-30 | this page's Estimates |

### Rulings

Persona seats ruled 0 time(s), 0 of them by citing a
precedent; the operator ruled 0 time(s).

### Waivers in force

no gate stood down for this seal - the log was read and carries no accepted waiver dated inside this report's window

### Lane yield

8 refusal(s) in this run. A refusal is a candidate catch when the next commit changed code or a test from what was refused, paperwork when it changed only artefacts, baselines, indexes or docs, and pending until a commit follows it. The tally is the closing clone's refusal log as the close read it. A measure, not a gate: listing a lane for deletion refuses nothing and
files nothing.

| Lane | Refusals | Candidate catches | Paperwork | Last three runs |
| --- | --- | --- | --- | --- |
| gate | 2 | 2 | 0 | 4 candidate catch(es) over 3 runs |
| links | 3 | 3 | 0 | 3 candidate catch(es) over 3 runs |
| markdown | 1 | 0 | 1 | delete candidate: 1 refusal(s) over 3 runs and no candidate catch |
| message-refs | 2 | 0 | 2 | delete candidate: 2 refusal(s) over 3 runs and no candidate catch |
| neutrality | 0 | 0 | 0 | 4 candidate catch(es) over 3 runs |
| repo-writes | 0 | 0 | 0 | delete candidate: 3 refusal(s) over 3 runs and no candidate catch |

### Lessons

42 lesson class(es) in force at this close.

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
