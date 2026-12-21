# Evidence from the runs

Every sprint run of SDLC Studio whose report was signed, by its operator or under a decision that
delegated the signature, one row per run, read from the run's latest signed report of record in
`sdlc-studio/reports/`. Nothing in the table is typed by hand:
the table is written by the command under [Regenerating this page](#regenerating-this-page), and
the same command checks that it still matches the reports. A report nobody signed is left out.
Dollars per point reads not recorded for a run whose report predates that figure, and NOT
MEASURED where the report itself recorded that the cost could not be priced. Model names each
`price_model` the report priced or, where it priced none, each `model_name` its tokens-by-model
rows give, or, where it has neither, the `model` figure of its cost section, and reads not
recorded where none of these names a model. The reports do not yet record the harness each run
ran in, so the table cannot show it; CR0743 adds that record.

## The runs

<!-- BEGIN GENERATED -->
The newest report this page covers is RPT0070, signed at 2026-12-21T09:03:55Z.

Each column reads one field of the report its row names:

- Run: `run_id`.
- Report: `report_id`.
- Goal verdict: `goal_verdict` in the `goal` section.
- Verdict note: `goal_verdict_note` in the `goal` section, shown when the verdict is not Judged achieved and `-` when it is, or not recorded where the report holds no note.
- Dollars per point: `est_actual` of the `estimates` row whose `est_measure` is Dollars per point, or not recorded where the report holds no such row.
- Model: `price_model` of each `cost_prices` row, or, where the report priced no model, `model_name` of each `cost` row that names one rather than mixed or unrecorded, or, where it has neither, the `model` figure of the `cost` section when that names one, or not recorded where none of these names a model.
- Harness: `harnesses` of the `cost` section, the harnesses the run's meter read, or not recorded where the report holds no such figure.
- Hours to signature: the hours from `generated_at` to `signature.signed_at`.
- Signed by: `signature.principal`, followed where `signature.delegated` is true by the statement that the signature was entered under delegation and the decision in `signature.decision` that authorised it, as the report's Signed by cell gives it; a signature holding neither key shows the principal alone, which says only that the report records no delegation.

| Run | Report | Goal verdict | Verdict note | Dollars per point | Model | Harness | Hours to signature | Signed by |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| RUN-01MAAV49 | RPT0070 | Judged partial | Every planned unit but US1473 landed Done or Fixed on independent review and the bugs open at the start are all fixed, but the push gate has not judged main: devserver1 was unreachable all run and the local boundary suite ran agentbox01 out of memory, and five new Low bugs (BG2105, BG2108 to BG2111) were filed and carried. | $0.8331 | claude-opus-5-5, claude-sonnet-5-5 | not recorded | 0.0 | Darren Benson |
| RUN-01MA5K5R | RPT0069 | Judged partial | 18 of 20 units Fixed; BG2087 and BG2095 carried (to BG2099, Fixed, and BG2101); four Low bugs open, under the bar of ten; three seats judged the clause partial | $2.49 | claude-opus-5-5, claude-sonnet-5-5 | not recorded | 0.0 | Darren Benson (entered under delegation, authorised by decision D0737) |
| RUN-01MA2AYC | RPT0068 | Judged achieved | - | $2.29 | claude-opus-5-5, claude-sonnet-5-5 | not recorded | 0.0 | Darren Benson (entered under delegation, authorised by decision D0733) |
| RUN-01MA0PHX | RPT0066 | Judged achieved | - | $0.2907 | claude-sonnet-5-5 | not recorded | 0.1 | Darren Benson (entered under delegation, authorised by decision D0733) |
| RUN-01MA245S | RPT0067 | Judged partial | No Medium remains and the blast note says when its map is stale (BG2090, two seats approved); the docs units fixed what RV0033 named, but BG2097 (Low) shows a reference page still describes a reader that does not exist, so the docs clause is partial | $0.6884 | claude-opus-5-5, claude-sonnet-5-5 | not recorded | 0.1 | Darren Benson (entered under delegation, authorised by decision D0733) |
| RUN-01M9ZQN0 | RPT0065 | Judged achieved | - | $1.10 | claude-opus-5-5, claude-sonnet-5-5 | not recorded | 0.0 | Darren Benson (entered under delegation, authorised by decision D0733) |
| RUN-01M9Y2N9 | RPT0064 | Judged partial | Every unit the batch still holds reached its terminal status on an independent review, but seven planned bugs were carried at the review cap (BG1971, BG1989, BG1993, BG2000, BG2031, BG2032 and BG1945, as BG2048, BG2049, BG2040, BG2057, BG2059, BG2044 and BG2062) and the run's reviews filed new Low findings, so 27 bugs stay open: the base is cleaner, not clean. | $1.81 | claude-opus-5-5, claude-sonnet-5-5 | not recorded | 0.1 | Darren Benson (entered under delegation, authorised by decision D0733) |
| RUN-01M9WXY2 | RPT0063 | Judged achieved | - | $4.05 | claude-opus-5-5 | not recorded | 0.0 | Darren Benson (entered under delegation, authorised by decision D0731) |
| RUN-01M9WQJZ | RPT0062 | Judged partial | All seven units delivered on independent APPROVE and v6.6.3 is cut with 49 open findings, all Low, disclosed; the goal is met only when the tag is published, which follows the close | $1.99 | claude-opus-5-5 | not recorded | 0.1 | Darren Benson (entered under delegation, authorised by decision D0730) |
| RUN-01M9T50K | RPT0061 | Judged achieved | - | $4.50 | claude-opus-5-5, claude-sonnet-5-5 | not recorded | 0.1 | Darren Benson (entered under delegation, authorised by decision D0729) |
| RUN-01M9SYPR | RPT0060 | Judged partial | The three Medium bugs are Fixed on independent APPROVE and the release bar holds with no waiver (9 open, all Low); the v6.6.2 tag itself follows this close, after push, CI and gate.py --release | $7.06 | claude-opus-5-5 | not recorded | 0.0 | Darren Benson |
| RUN-01M9RZ6R | RPT0059 | Judged achieved | - | $3.17 | claude-opus-5-5, claude-sonnet-5-5 | not recorded | 0.1 | Darren Benson |
| RUN-01M9N1TC | RPT0058 | Judged partial | 40 of the 42 plan-time bugs are Fixed on an independent APPROVE (BG1884 after a fourth round under D0717, BG1903 dropped as fixed before the run under D0716); BG1945 is carried to CR0786 under D0715, and the only other open bugs are the run's own new findings BG1952 to BG1964 | $2.56 | claude-opus-5-5, claude-sonnet-5-5 | not recorded | 0.1 | Darren Benson |
| RUN-01M9J4FZ | RPT0057 | Judged partial | All 49 units left in the batch reached Fixed or Done on an independent review, including the cost meter fix (BG1904) and the corrected-spend ledger (US1438). The panel's three seats each judged the clause partial: BG1753 was dropped (its fix contradicts US1358 AC2), BG1884 and BG1885 stayed Open at the review cap with their carries BG1905 and BG1910, and BG1903 (filed this run, outside the batch) is still Open, so the backlog holds more than this run's own new findings (BG1912 to BG1946). | $2.16 | claude-opus-5-5, claude-sonnet-5-5 | not recorded | 15.2 | Darren Benson |
| RUN-01M9G9F2 | RPT0056 | Judged partial | All 26 planned bugs reached Fixed on an independent review (five after one repair round with the same reviewer, BG1869 with a second seat), so the first half holds. The panel's three seats each judged the clause partial: the run's own report cannot measure its cost (every unit NOT MEASURED), and the reviews raised 20 follow-ups (BG1880 to BG1899), so the 'so' is not yet delivered. | NOT MEASURED | not recorded | not recorded | 0.1 | Darren Benson |
| RUN-01M9FYJY | RPT0055 | Judged partial | Partial. Clause 1 partial: BG1872 to BG1877 and BG1799 are Fixed on independent APPROVEs, but the refusal RV0030 PERSONA-4 cites is untouched and open as BG1879. Clause 2 partial: on StudyPC a clean release gate no longer reads US0031 AC3 or US0284 AC4 red (GateRealWrapperTests 214s to 13s), but it still finished FAIL (uncomposed fragments and known-issues drift that the next cut clears, and verify criteria that pass in the main checkout), so it was not shown green. | NOT MEASURED | not recorded | not recorded | 0.7 | Darren Benson |
| RUN-01M9CSD6 | RPT0054 | Judged partial | Every precondition the goal names is met at the close: 26 bugs Fixed on independent APPROVE (the three gate units on two seats each), the v6.6.1 cut Done on a round-two APPROVE, 48 open bugs all Low so the release bar holds, and the five-leg RV0030 review recorded. The tag and release are by construction after the signed close, so they are not judged here; the release gates run and the tag is cut in the same session once the signature lands. | NOT MEASURED | not recorded | not recorded | 0.0 | Darren Benson |
| RUN-01M9BZ3M | RPT0053 | Judged partial | Push gate clause met: devserver1's push boundary passed 42ba22a7e with 11,236 tests and CI run 48217931091 was green in 9.5 minutes. Defect clause met for single defects: no bug at Medium or above is open and none is ruled stop-ship (BG1837, BG1838, BG1843, BG1844, BG1845, BG1847, BG1848 and BG1853 Fixed on independent APPROVEs). Not met as a release: D0560's bar of fewer than 50 open bugs fails, 59 Low bugs open, so v6.6.1 waits on an operator ruling. | NOT MEASURED | not recorded | not recorded | 2.8 | Darren Benson |
| RUN-01M96Y8T | RPT0052 | Judged partial | CI clause met: three consecutive green Lint runs on main at 8m42s, 11.6 min and 9.8 min (47969815830, 48009097915, 48057342907), against 42.7 min before the shards. Fix clause met in the tree: 15 consumer bugs Fixed (BG1815-BG1828, BG1830) plus US1433-US1436, all on an independent APPROVE. Not met yet: v6.6.1 has not shipped (the tag is the operator's), the 31 commits since 8d7013765 are unpushed so their CI time is unmeasured, and US1429 and BG1829 were carried at the review cap (BG1834, BG1835). | $2.77 | claude-opus-5-5, claude-sonnet-5-5 | not recorded | 3.3 | Darren Benson |
| RUN-01M93MJX | RPT0051 | Judged achieved | - | $3.58 | claude-opus-5-5, claude-sonnet-5-5 | not recorded | 0.0 | Darren Benson (entered under delegation, authorised by decision D0691) |
| RUN-01M8XZ1C | RPT0050 | Judged achieved | - | $4.98 | claude-opus-5-5, claude-sonnet-5-5 | not recorded | 0.0 | Darren Benson (entered under delegation, authorised by decision D0684) |
| RUN-01M8SNP2 | RPT0049 | Judged partial | Cost met: $2.60 a point over 51 points ($132.47), under D0666s $3 and 54% below run 29s $5.70, built on Sonnet with Opus review. Report part partial: spend by role and model and unpriced tokens now show per session (US1371), but sprint cost prices only the newest session, so a run handed over under D0682 needed pricing session by session (CR0762). | $2.30 | claude-opus-5-5, claude-sonnet-5-5 | not recorded | 0.1 | Darren Benson (entered under delegation, authorised by decision D0682) |
| RUN-01M8P5VR | RPT0048 | Judged achieved | - | $5.70 | claude-opus-5-5 | not recorded | 0.1 | Darren Benson (entered under delegation, authorised by decision D0661) |
| RUN-01M8B7DJ | RPT0047 | Judged achieved | - | $6.75 | claude-opus-5-5, claude-sonnet-5-5 | not recorded | 0.1 | Darren Benson (entered under delegation, authorised by decision D0545) |
| RUN-01M89MN1 | RPT0046 | Judged partial | The notes, pages and specs of 6.5 as first scoped say only what the code does (US1327-US1329, US1331 Done) and the release bar holds (48 open, all Low), but v6.5.0 is not yet ready to tag: the operator widened the release (D0635, D0638), so the cut (US1330) and the widened paperwork (US1341-US1343) moved to run twenty-eight. | $9.81 | claude-opus-5-5 | not recorded | 0.1 | Darren Benson (entered under delegation, authorised by decision D0545) |
| RUN-01M87B5M | RPT0045 | Judged achieved | - | $4.70 | claude-opus-5-5, claude-sonnet-5-5 | not recorded | 0.2 | Darren Benson (entered under delegation, authorised by decision D0545) |
| RUN-01M866KQ | RPT0044 | Judged achieved | - | $2.94 | claude-opus-5-5, claude-sonnet-5-5 | not recorded | 0.1 | Darren Benson (entered under delegation, authorised by decision D0545) |
| RUN-01M84Z8Z | RPT0043 | Judged achieved | - | $2.94 | claude-opus-5-5, claude-sonnet-5-5 | not recorded | 0.1 | Darren Benson (entered under delegation, authorised by decision D0545) |
| RUN-01M836YT | RPT0042 | Judged partial | 24 of the 25 planned Medium bugs fixed, each on an independent APPROVE with a test that fails without the fix; BG0967 (Medium) did not converge in three rounds and is carried under BG1723 for a rule-based redesign in run twenty-four | $4.17 | claude-opus-5-5, claude-sonnet-5-5 | not recorded | 0.1 | Darren Benson (entered under delegation, authorised by decision D0545) |
| RUN-01M80RTZ | RPT0041 | Judged partial | 25 of the 28 planned Medium bugs are Fixed, each with a test that fails without its fix (every unit approved by an independent qa review, 13 of them in a ruled third round); BG1475, BG1532 and BG1625 were rejected in their ruled third rounds and carry to the next run under BG1707, BG1714 and BG1717. Three Lows filed this run (BG1700 to BG1702) were added and Fixed. | $4.79 | claude-opus-5-5 | not recorded | 0.1 | Darren Benson (entered under delegation, authorised by decision D0545) |
| RUN-01M7YPFD | RPT0040 | Judged partial | 31 of the 32 Medium bugs in the sprint, lane, transition and verify scripts are Fixed, each with a test its mutation pass shows fails without the fix; BG1534 is carried open after its ruled third round rejected | $3.65 | claude-opus-5-5 | not recorded | 0.1 | Darren Benson (entered under delegation, authorised by decision D0545) |
| RUN-01M7VNR0 | RPT0039 | Judged partial | Partial. Clause two (each seat's goal brief uses its own card) is achieved by all three close-time seats; clause three (persona docs match the code) by two of three, product reading partial over BG1669's missing persona_review.py owed entry. Clause one is partial by all three: the enforced standard holds (persona_review.py check blocks=0, and every entry point that frames from a card refuses a held one), but this repository's own seven cards carry no Evidence section and are owed a review (BG1666), so the cards meet the blocking rules only. The close panel reads the partial answers as unanswered (BG1673). | $2.88 | claude-opus-5-5, claude-sonnet-5-5 | not recorded | 13.2 | Darren Benson (entered under delegation, authorised by decision D0545) |
| RUN-01M7TTK3 | RPT0038 | Judged achieved | - | $2.05 | claude-opus-5-5, claude-sonnet-5-5 | not recorded | 0.2 | Darren Benson (entered under delegation, authorised by decision D0545) |
| RUN-01M7SS62 | RPT0037 | Judged achieved | - | $2.64 | claude-opus-5-5 | not recorded | 0.1 | Darren Benson (entered under delegation, authorised by decision D0539) |
| RUN-01M7QMZ0 | RPT0036 | Judged partial | The repository's front door is done: the GitHub About box, the README first screen, docs/harnesses.md, docs/enterprise.md, the skill metadata and llms.txt present SDLC Studio as harness-agnostic with people in the lead, every claim checked against the tree. CR0742 names the website home page as the third front-door surface; it lives in the website's own repository and is delivered by a change request run there next, so a reviewer who lands on the site still reads the old positioning. | $2.18 | claude-opus-5-5 | not recorded | 0.2 | Darren Benson (entered under delegation, authorised by decision D0535) |
| RUN-01M7NTY5 | RPT0035 | Judged partial | Every gate the audit named now refuses work it never judged, and a run closed in the operator's absence awaits a signature that must name its authority; BG1582 leaves one sign path (HEAD past the close commit, no later run open) that skips the whole-tree check, deferred to the operator | $2.00 | claude-opus-5-5 | not recorded | 4.9 | Darren Benson (entered under delegation, authorised by decision D0528) |
| RUN-01M7HA6R | RPT0034 | Judged achieved | - | $2.08 | claude-opus-5-5 | not recorded | 0.1 | Darren Benson (entered under delegation, authorised by decision D0493) |
| RUN-01M7GEHM | RPT0033 | Judged achieved | - | $2.18 | claude-opus-5-5 | not recorded | 0.1 | Darren Benson (entered under delegation, authorised by decision D0493) |
| RUN-01M7EYR3 | RPT0032 | Judged achieved | - | $2.35 | claude-opus-5-5 | not recorded | 0.1 | Darren Benson (entered under delegation, authorised by decision D0479) |
| RUN-01M7E52T | RPT0031 | Judged achieved | - | $2.27 | claude-opus-5-5, claude-sonnet-5-5 | not recorded | 0.1 | Darren Benson (entered under delegation, authorised by decision D0475) |
| RUN-01M78TKD | RPT0030 | Judged partial | All 24 planned units, 49 points, delivered on independent APPROVEs (four after one repair round each). Lanes land and die cleanly (BG1336, BG1337, BG1339, BG1344, BG1261, BG1262) and verifiers no longer read green wrongly or leak (BG1005, BG1009, BG0991, BG1112, BG1190, BG1228). Cost is priced over the whole window and for long Grok prompts (BG1279, BG1305, BG1330, BG1331), but every lane this run was multi-unit and lane return cannot split one builder's total, so per-unit cost stays unpriced (BG1397). BG1420, added when the push gate found five red tests, fixed them but was carried as BG1425 after its repair's round-2 review. | $2.28 | claude-opus-5-5, claude-sonnet-5-5 | not recorded | 35.3 | Darren Benson (entered under delegation, authorised by decision D0472) |
| RUN-01M77177 | RPT0029 | Judged achieved | - | $2.22 | claude-haiku-5-5, claude-opus-5-5 | not recorded | 0.1 | Darren Benson (entered under delegation, authorised by decision D0467) |
| RUN-01M7061X | RPT0028 | Judged achieved | - | $2.48 | not recorded | not recorded | 15.7 | Darren Benson (entered under delegation, authorised by decision D0654) |
| RUN-01M6RZQZ | RPT0027 | Judged partial | Run seven's cost features now hold: all seven hardening bugs are Fixed and the non-Claude models are priced (US1135), and every agent starts leaner (AGENTS.md at 6,580 chars, the lean builder and reviewer definitions at about 16k start context against 34k). Commits got only partly leaner: the self-written trailers landed after a carry (US1133, fixed in-run as BG1274), the quiet commit path (US1134) went to 6.4 under D0419, and Copilot's token billing (CR0685) and the pricing gaps (BG1266) are carried. | $2.89 | not recorded | not recorded | 0.7 | Darren Benson |
| RUN-01M6RAP7 | RPT0026 | Judged partial | Every supported CLI harness is now metered on one normalised basis, per lane through lane run and per session through the Copilot, OpenCode and Codex readers, with dollars per model and a per-role table; partial because the role table reads the whole session rather than the run (BG1254), only Claude models are priced so far, a two-model lane session prices at one model (BG1252), and the benchmark cannot yet run a real session (BG1248) | NOT MEASURED | not recorded | not recorded | 0.4 | Darren Benson |
| RUN-01M6NH7W | RPT0025 | Judged achieved | - | not recorded | not recorded | not recorded | 13.8 | Darren Benson |
| RUN-01M6F74P | RPT0024 | Judged partial | The release verify lane ran at default ceilings in 1,272 s on the gate host (6.2.0's took 4,447 to 6,582 s) and band drift and the commit frictions are fixed, but the one release gate on the closing commit did not pass first time: three criteria need Python 3.10 and pdftotext, which the gate host lacks (BG1220), one red came from a filed bug's own text, and the fragments lane refuses any commit before a cut. | not recorded | not recorded | not recorded | 9.4 | Darren Benson |
| RUN-01M6A3K2 | RPT0023 | Judged partial | Every lesson is judged and the commit gate fell from 38.6s to 14.6s, but the push gate stayed at about 610s and filed false sentences remain in the TRD, TSD and a persona card (D0394) | not recorded | not recorded | not recorded | 0.0 | Darren Benson |
| RUN-01M5EM9N | RPT0022 | Judged partial | The self-check gate, the priced cost meter and the regression flag shipped and hold on main; 6.2's blockers (BG0963 and the rest) moved to run four, and the run's own cost per point did not improve. | not recorded | not recorded | not recorded | 91.5 | Darren Benson |
| RUN-01M59TRM | RPT0021 | Judged partial | Every clause of the goal holds on main, but two of the eleven units are carried, so the definition of done recorded at goal review (all eleven terminal, plus a live proof) is not met. Pushes are judged on devserver1 against exactly the commit pushed, proven live (US1075, US1077, US1078). The TRD and TSD were judged accurate (US1084, US1085, and US1086's documents). The weekly run reads true: dispatched run 39389634097 has corpus-verify at red-criteria 0, baseline 0 (BG1054, BG1099). US1076 (BG1078) and US1086 (BG1095) hit the review cap on test repairs that did not converge; their behaviour and documents are on main. | not recorded | claude-opus-5-5 | not recorded | 5.9 | Darren Benson |
| RUN-01M4R168 | RPT0020 | Judged achieved | - | not recorded | claude-opus-5-5 | not recorded | 1.5 | Darren Benson |
| RUN-01M45FV6 | RPT0019 | Judged achieved | - | not recorded | claude-opus-5-5 | not recorded | 0.2 | Darren Benson |
| RUN-01M40TSJ | RPT0018 | Judged achieved | - | not recorded | claude-opus-5-5 | not recorded | 0.0 | Darren Benson |
| RUN-01M3ZAGE | RPT0016 | Judged achieved | - | not recorded | claude-opus-5-5 | not recorded | 7.0 | Darren Benson |
| RUN-01M3Y7DP | RPT0015 | Judged achieved | - | not recorded | claude-opus-5-5 | not recorded | 4.5 | Darren Benson |
| RUN-01M3VF2J | RPT0014 | Judged achieved | - | not recorded | claude-opus-5-5 | not recorded | 11.5 | Darren Benson |
| RUN-01M3T8N1 | RPT0013 | Judged achieved | - | not recorded | claude-opus-5-5 | not recorded | 0.1 | Darren Benson |
| RUN-01M3RPSK | RPT0012 | Judged achieved | - | not recorded | claude-opus-5-5 | not recorded | 0.8 | Darren Benson |
| RUN-01M3HR74 | RPT0011 | Judged achieved | - | not recorded | not recorded | not recorded | 2.9 | Darren Benson |
| RUN-01M3CK1K | RPT0010 | Judged achieved | - | not recorded | not recorded | not recorded | 1.9 | Darren Benson |
| RUN-01M3BK9Y | RPT0009 | Judged partial | History-aware review landed in full: every lane brief carries its files' history and prior art, and goals trace to PRD outcomes (CR0594, EP0264). Eleven of twelve review-paperwork deletions landed; the repair ledger (US0914) is still read, cut under D0269 because deleting it strips critiqued from 35 historical units. 35 of 36 batch units, 111 points. | not recorded | not recorded | not recorded | 0.2 | Darren Benson |
| RUN-01M39MC0 | RPT0008 | Judged partial | Half one missed by 3s: a one-line gate.py commit measured 93s end to end against 90 (229s at the start), with its suites down to 43s; code commits this run cleared in 60-75s. The rest is the sequential pre-commit, as US0891 was carried (BG0759). Half two not delivered: US0904's lane-yield log was carried at the review cap on a one-character defect (BG0761). Deleted: the warning ratchet, verify ratchet, boundary roster and release-notes count pin, plus eight advisory lanes off the commit. | not recorded | not recorded | not recorded | 1.7 | Darren Benson |
| RUN-01M3891F | RPT0007 | Judged partial | The sprint learns from repeated mistakes without being told: lessons are failure classes that count repeats from retros and cited REJECTs, reach the plan, build and review briefs, graduate to a CR on a second repeat and retire when quiet, with a bundled seed for new projects (US0887, US0888). Commits do not yet clear in about a minute: a paperwork commit clears in seconds and a push fell from about 750s to 284s, but a code commit that reaches a widely imported script still took 165-258s under this machine's load against the 90s budget (BG0754). | not recorded | not recorded | not recorded | 1.5 | Darren Benson |
| RUN-01M36R3D | RPT0006 | Judged achieved | - | not recorded | not recorded | not recorded | 5.2 | Darren Benson |
| RUN-01M33WJ3 | RPT0005 | Judged partial | Clauses 1-3 delivered in full; Clause 4 - a goal authored as checked clauses with a derived verdict - NOT attempted, dropped to the next run with EP0258 intact under D0250. This verdict is ASSERTED by its author because nothing yet derives it, which is exactly what Clause 4 exists to end. | not recorded | claude-opus-5 | not recorded | 7.6 | Darren Benson |
| RUN-01M306PY | RPT0003 | Judged achieved | - | not recorded | claude-opus-5 | not recorded | 1.3 | Darren Benson |
| RUN-01M2SPNS | RPT0002 | Judged achieved | - | not recorded | claude-opus-5 | not recorded | 21.1 | Darren Benson |
<!-- END GENERATED -->

## What Judged partial means

The closing review judges each run against its Sprint Goal, and the close records that judgement
as achieved, partial or missed, with a note giving the reason
([the loop](../.claude/skills/sdlc-studio/reference-sprint.md#the-loop)). Judged partial means the
run delivered work but did not reach its goal as worded. The goal cannot be reworded once the
verdict is recorded, so a partial verdict stands as the reading of a run that fell short.

The reason shown beside a partial verdict is that note, printed as the report holds it: the
`goal_verdict_note` figure of the report's `goal` section
([report figure keys](../.claude/skills/sdlc-studio/reference-evidence-schema.md#report-figure-keys)).
A run judged achieved carries a note too; the table shows `-` for it, and the note is in that
run's report. A note reading not recorded is one the report never held.

## How the wait for a signature is measured

Hours to signature runs from the moment the report of record was built, at the run's close, to
the moment its signature was entered. The first is the report's `generated_at`; the second is
`signature.signed_at`, written when the signature is entered
([report envelope keys](../.claude/skills/sdlc-studio/reference-evidence-schema.md#report-envelope-keys)).
It is the time a finished run waited for its signature, entered by its accountable person or by a
delegate on a recorded decision, not the time the run took. A long wait is a run signed after a night, a weekend or a review of
its own; the report's figures do not change while it waits, because signing seals the report
that was built.

## Regenerating this page

Run this from the repository root after a run is signed:

```bash
python3 .claude/skills/sdlc-studio/scripts/sprint_report.py evidence --out docs/evidence.md
```

It rewrites the table between the generation markers and leaves every other line of this page
as it is. Add `--check` to write nothing: it exits 1 naming each run whose row differs from the
reports the page names, so a hand-edited cell is caught. A report signed after the newest one the
page names is reported as not yet on the page and does not fail the check, so closing a run never
turns it red; the page catches up when it is regenerated. The command is described with the rest
of [`sprint_report.py`](../.claude/skills/sdlc-studio/reference-scripts-domain.md#sprint_reportpy).
