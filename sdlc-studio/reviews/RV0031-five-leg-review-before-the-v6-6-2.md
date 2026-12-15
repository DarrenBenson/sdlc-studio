# RV-0031: Five-leg review before the v6.6.2 tag

> **Date:** 2026-12-14
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Review type:** Unified five-leg review (PRD, TRD, TSD, Persona, CODE) before the v6.6.2 tag
> **Project version:** 6.6.2 as cut (US1439), on main through aa52af685
> **Predecessor unified:** RV0030

## Scope

**v6.6.2 is ready to tag.** The delta since the v6.6.1 tag is 9af93535b..aa52af685: 443
commits and about 211 files outside sdlc-studio/. It holds the two backlog sweeps, the short
run RUN-01M9SYPR (BG1969, BG1970 and BG1973 Fixed on independent APPROVE, the release bar's
last Medium findings) and the v6.6.2 cut (US1439, Done on an independent APPROVE). Each leg
was a fresh read-only reviewer working in a detached worktree. No leg found anything at
Medium or above. The cut's QA seat and the CODE leg each ran the headline 6.6.2 behaviours
end to end in a scratch project, and every one held.

## Findings

### PRD (Product)

**PRD current: yes.** The cut's PRD edits (Version 6.6.2, Coverage note, Feature Inventory baseline, the evidence annex row at version 1.5, and three Version History rows) match the code. The 6.6.2 notes, the CHANGELOG [6.6.2] section and docs/known-issues.md are true where I checked them against the code and the corpus. Every bug the notes or CHANGELOG cite is Fixed except BG1971 and BG1974, and the notes say both ship open. The disclosure agrees with the corpus (9 open, 0 Medium) and the bar is met. Running the behaviour bore out each headline claim: Definition of Ready at Ready and at Done, the Done reopen needing `--force` and recording `Forced-override`, the bug-field refusal, the `init` persona standard and TSD coverage fill, `status --brief`, and `spend-correction`. The findings are all Low. The PRD has no row for three user-facing additions in the delta. Four CHANGELOG lines carry no unit id. One notes phrase is slightly broader than what the meter actually does. One PRD environment row went stale. Nothing in the shipped notes misleads a user about behaviour. All six RV0030 PRD findings were fixed in the 6.6.1 cut's repair, so none carries over.

| ID | Sev | Where | Finding | Disposition |
| --- | --- | --- | --- | --- |
| PRD-1 | Low | sdlc-studio/prd.md:15-17, :285 (Breakdown gate), §3 Feature Inventory | The delta's three most visible behaviour changes have no PRD row or criterion: the Definition of Ready asked by `transition.py` at Ready and at Done (BG1679, BG1912, BG1956); a Done story reopening only on `--force`, recorded in `Forced-override` (BG1967); and the new `sprint.py spend-correction record/show` ledger (US1438, EP0394, the CHANGELOG's only "Added" line). The PRD still describes the Definition of Ready only as `sprint plan`'s breakdown gate, and `grep -n "spend-correction\|Forced-override\|Definition of Ready" sdlc-studio/prd.md` returns nothing. The TRD does carry the ledger (trd.md:615). For context outside this leg: reference-decisions.md:362-365 also says the story DoR is read only by `sprint plan` grooming. | Follow-up: add a Breakdown gate/transition sentence for DoR-at-Ready/Done and the `--force` reopen, plus a Feature Inventory row for the spend-correction ledger. Not release-blocking. |
| PRD-2 | Low | CHANGELOG.md:143, :150, :151, :154 | Four [6.6.2] entries name no unit id, where every other line does: the Codex rollout-gone reading (BG1283), the Verify restamp (BG0984), `status.py --brief` (BG0977) and the reports index stamp (BG0946). Each bug moved Open to Fixed in the delta. The notes cite BG0977 and BG0946 inline but nowhere cite BG0984 or BG1283, so a reader cannot trace those two entries to a bug. | Follow-up: append the ids to the four fragments' lines. |
| PRD-3 | Low | docs/release-notes-v6.6.2.md:37, CHANGELOG.md:81 | The notes say the meter reads the live transcript "wherever the harness filed it". The fix (9451a29ad) searches the repository's own folder, plus another folder of the store only when its records work under the repository's root, and `SDLC_STUDIO_TRANSCRIPTS` still wins. A session filed elsewhere is not found. The notes' upgrade section does give the right remedy (point `SDLC_STUDIO_TRANSCRIPTS` at it), so a user is not left stuck. | Follow-up: "in the repository's folder or any folder of the store whose session works under the repository". |
| PRD-4 | Low | sdlc-studio/prd.md:691 | The `SDLC_STUDIO_TRANSCRIPTS` row gives the default as "Claude Code's per-project folder". Since BG1904 the meter with the variable unset also searches other folders of the store for a live session working under the repository. | Follow-up, with PRD-1. |

### TRD (Engineering)

**TRD current: yes.** The cut's edits are correct: the Version field and Coverage line read 6.6.2, Last Updated is 2026-12-14, the annex version 1.5 matches `reference-evidence-schema.md:44` and `sprint_report.EVIDENCE_SCHEMA_VERSION = "1.5"`, and the new committed-records row for `spend-corrections.jsonl` matches `lib/spend_corrections.py` (`LEDGER_REL`, append under `allocation_lock` through `atomic_write`, nothing written to the page or run record) and `sprint.py spend-correction {record,show}`. The gate lanes (`DEFAULT_CHECKS`, `ON_DEMAND_CHECKS`), the CI shard layout, the hooks, the status vocabulary and rule 5's `NOT_YET_MOVED` list are unchanged by the delta and still match. Three claims the delta's code made stale, all Low: none misleads a user of the shipped skill, since the TRD is not a release note and the behaviour itself is right.

| ID | Sev | Where | Finding | Disposition |
| --- | --- | --- | --- | --- |
| TRD-1 | Low | trd.md:1562-1564 (ADR-016 Decision) | Says of a re-review that "only the seat whose REJECT stands is briefed". Since BG1753 (37440e762), a top-risk unit's repair is briefed to every seat that judged the delivery before the REJECT, and an APPROVE given before the REJECT no longer counts (`critic.repair_seat`, critic.py:1100-1120; `lanes._record_and_brief` writes `<unit>-<seat>-seat.txt` for each). The ADR is true only below the top risk class. | Follow-up: amend ADR-016's sentence to scope it to units below the top class and name the two-seat repair rule; add a revision row |
| TRD-2 | Low | trd.md:917-921 (§10 cost model) | Says a reading that holds delegated agents' spend "is the whole figure". Since BG1738 and BG1919, a headless lane run's totals are added over every meter, a subagent-holding one included, because no reading holds a session the lane started (`run_state.delegated_split` docstring, run_state.py:3387-3390). | Follow-up: say a reading holding subagents is whole except for lane runs, whose totals are added over it |
| TRD-3 | Low | trd.md:662-688 (`.local` JSON state table) | The delta adds three `.local` writes the table does not list: `seat-parallel.jsonl` (`critic.mark_parallel`, critic.py:965, BG1665), `review-runs/<unit>/<session>.json` (`lanes.record_review`, lanes.py:2901, written by `sprint drive`, BG1696/BG1943) and the repair briefs `briefs/<unit>-<seat>-seat.txt` (`lanes.REPAIR_BRIEF`, BG1753), the last beside the briefs row at :685 that names only `-qa.txt` and `-qa.none`. `seat-holds.jsonl` (critic.py:922) was already missing before the delta. `test_lean_v61_review_residue.py` only checks row to writer, never writer to row, so nothing caught it. | Follow-up: add the rows; consider a reverse check from each `.local` constant in shipped code to a table row |
| TRD-4 | Low | trd.md:1794 (6.6.2 revision row) | Says 6.6.2's runs "fixed defects inside the existing design". US1438 added a feature, the spend-correction ledger and command, and BG1753 changed the review design ADR-016 records (TRD-1). The only row for either is BG1909's, which covers the §6 table row alone. | Follow-up: reword the row, or fold it into the TRD-1 to TRD-3 repair's row |

### TSD (QA)

**TSD current: yes.** The release checks pass at aa52af685: `tools/check_versions.py --strict`, `known_issues.py check` and `bar`, the v662, v661 and v66 cut modules, the notes-at-cut and hygiene modules, and every one of the 17 test modules the delta adds. The TSD's 6.6.2 header, Coverage line and US1439 row are right, and its new passages (three module conventions, the four-route census order, the `test-selection: reaches` header) match `gate.py` and `tools/test_census.py`. That resolves RV0030 TSD-3, and BG1873 resolves RV0030 TSD-2 (`test_scripts_executable.py:6` is now `# test-selection: sweep 0.1s`). All 17 new modules end with the `unittest.main()` guard. Five mutants against four new modules were all killed, so those modules assert what their docstrings say. Four Low gaps, none of which changes what ships. First, both the v662 and v661 cut modules will fail at the 6.7.0 cut, despite their docstrings claiming they stay true after later releases. Second, three new modules are not selected when their own subject changes, so the commit hook skips them until the push. Third, one module is credited in the census to the wrong script. Fourth, four TSD edits have no revision row.

| ID | Sev | Where | Finding | Disposition |
| --- | --- | --- | --- | --- |
| TSD-1 | Low | tools/tests/test_lean_release_cut_v662.py:298, test_lean_release_cut_v661.py:301 | The AC3 Coverage mutant hard-codes `('6.6.1', '6.7')` (v661: `('6.6.0', '6.7')`). The docstring says "Each stays true after later releases". The cut fixed the Baseline literal in v661 for the same reason but not this one. Evidence: I rewrote the three specs' Coverage to `v6.7.0 as cut, plus the 6.8 work` and ran `-k specs`: 6 failed, 2 passed (SUBFAILED prd/trd/tsd in both v661 and v662; v66 and v651 pass). The 6.7.0 cut's gate will fail on two old modules. | Follow-up bug: build the expected tuple from `cov.group(2)`, as the Baseline mutant now does |
| TSD-2 | Low | scripts/tests/test_lessons_close_ordered_item.py:23-25, test_lessons_placeholders.py:34-37 | Neither module has a census subject, and each loads `lessons.py` as `spec_from_file_location("lessons_close_ordered"/"lessons_placeholders_subject", ...)`. `_LOADER_NAME` in gate.py reads the spec name, so neither is reached. `gate.select_tests(".", ["…/scripts/lessons.py"])` selects 40 modules, and neither of these is among them. The placeholders module also checks the shipped `lessons/*.md`, which no doc commit selects. A lessons.py change commits without running the BG1860, BG1890, BG1011 or BG1884 tests; the push's full suite still runs them. The census credits both to lessons.py only by `reference`. | Follow-up: add `# test-census-subject: .claude/skills/sdlc-studio/scripts/lessons.py` (or name the spec `lessons`) |
| TSD-3 | Low | scripts/tests/test_report_waivers_in_force_used.py:1-20 | Fixes BG1008 in `sprint_report._waivers_in_force`, but it imports only `decisions` and the fixture `test_lean_report`, whose `sr` is the lazy `_AtTestTime` and so is not an import the selector sees. `select_tests` on sprint_report.py (105 modules) leaves it out, so only a decisions.py change selects it. The census places it under sprint_report.py by `affects`, but commits do not follow that route. The cause predates the delta: test_lean_report.py itself is not selected by a sprint_report.py change. A mutant reverting BG1008's two `answered` conditions fails 3 of its tests, so the module is sound but goes unselected. | Follow-up: add `# test-census-subject: .claude/skills/sdlc-studio/scripts/sprint_report.py` |
| TSD-4 | Low | scripts/tests/test_spend_correction.py | Imports its subjects (`sprint`, `sprint_report`, `lib/spend_corrections`), so commit selection is fine. `test_census.attribute` still returns `('…/scripts/ledger.py', 'reference')` because the text says "ledger" 28 times, meaning the spend ledger, not `ledger.py`. The cost report charges about 370 lines of tests to an unrelated script, which is the weak route the TSD's own conventions passage warns about. | Follow-up: census marker naming sprint.py or lib/spend_corrections.py |
| TSD-5 | Low | sdlc-studio/tsd.md:612-645, :859-872, revision table :914-918 | Four commits changed TSD prose in the delta (BG1874, BG1878 conventions and census order; BG1955 `reaches` header; BG1961 wording). The revision table gains only the US1439 cut row. | Fold into the next TSD touch, as BG1848's row did for earlier unrecorded changes |

### Persona

**Persona current: yes.** No persona card changed in the delta (the last commit to `sdlc-studio/personas.md` or `sdlc-studio/personas/` is fb8cdcad8, 2026-11-30), and nothing the delta shipped contradicts Abena Osei's card: the 6.6.2 notes speak to her End goals (harness-by-harness pricing and the corrected-spend ledger for goal 3, sign over later commits for goal 1), and the Upgrading section names exactly what changes for her teams' scripts and agent instructions (`--force`, `--summary/--steps/--fix`, Ready-to-Done refusal). `docs/known-issues.md` matches the open corpus exactly (9 Low), and each open bug I probed still reproduces. The gaps are all Low. Two APPROVEs in the delta carry a `[new]` or `[regression]` defect that was never filed: BG1970's (recorded in RUN-01M9SYPR, which has not closed) and BG0966's line-wrap miss. BG1977 discloses one item that was already fixed when it was filed. One persona-wording residue of RV0030 PERSONA-5 was never filed, and US1438 casts its Abena story as "a maintainer". Of RV0030's open follow-ups, PERSONA-4 was filed as BG1877, which is Fixed. PERSONA-5 was filed as BG1876, which is Fixed, apart from the US1362 residue in PERSONA-4 below. RV0029 PER-1 to PER-8 are unchanged by the delta and still stand.

| ID | Sev | Where | Finding | Disposition |
| --- | --- | --- | --- | --- |
| PERSONA-1 | Low | critic-verdicts.md, BG1970 APPROVE rows (qa seat and engineering seat, 2026-12-14, e9195814cf38); no bug in `sdlc-studio/bugs/` | The QA APPROVE records a `[regression]`: one deeply nested shape is still newly under-read and excused (fail-open on the review-currency carve-out). It also records a `[new]`: two fail-closed over-reads. Neither is filed (no BG1970 follow-up exists; BG1971 is BG1959's round-two residue). I confirmed one over-read at aa52af685: `gate._fenced_lines("text\n2) ## h\n       Verified: yes\n")` returns `[3]`, while markdown-it (commonmark) reads no code. I could not reconstruct the fail-open shape from its prose description (a 360-variant brute force against markdown-it found no under-read), so that one is unverified by me. Because it is unfiled, the notes' line that a key inside a code fence "is no longer excused" and their claim that every open finding is listed on the disclosure page both read slightly stronger than the record. | File one Low follow-up (the reviewer's exact shape is in `sdlc-studio/reviews/verdicts/BG1970/e9195814cf38-9a2a1edd.txt`), then re-run `known_issues.py write` so the page discloses 10, or record it as a noted follow-up at RUN-01M9SYPR's close |
| PERSONA-2 | Low | critic-verdicts.md:2838 (BG0966 APPROVE, 2026-12-10); review_prep.py:206 | The second `[new]` item says a persona display name wrapped across a line break or with doubled whitespace is not counted. BG1883 filed only the role-word item. The defect is still live at head: `re.escape("Ana Lee")` does not match `"Ana\nLee"` or `"Ana  Lee"` (probe run). Hard-wrapped prose is house style, so `persona_usage` can call a cited persona unused. | File as a Low bug (match the name on `\s+`) |
| PERSONA-3 | Low | BG1977 item (1) | It says no PRD Revision History row records annex 1.5, but the row was already there when the bug was filed: `git show 5083d3333:sdlc-studio/prd.md` has prd.md:900 "cites the annex at version 1.5" (added in 0a06f8399, an ancestor). Items (2) to (4) are still live: the EP0387 link to US1358 uses its old title, BG0646 AC1 still says "within 3 s", and BG1930 AC2 is still stamped 2026-12-13. | Strike item (1) from BG1977 when it is next worked. The disclosure row's wording slightly overstates it. |
| PERSONA-4 | Low | US1362:19-20; BG1876 APPROVE `[pre-existing]` | BG1876 fixed the "runs the skill's sprints" As-lines but left US1362's I-want and So-that lines, which cast Abena as the operator a running sprint waits on ("wait for me ... while I am away"). Her card gives that role to the team's engineer. The finding was neither filed nor carried. | Fold into a Low wording bug, or into BG1977 |
| PERSONA-5 | Low | US1438:14 | The story names Persona: Abena Osei (correct, because `sprint.py spend-correction` ships) but its As-line reads "a maintainer who signs sprint reports". The maintainer is Rowan, and Abena is a head of engineering who signs. | Reword the As-line to Abena's role when it is next touched |

### CODE (Engineering and QA)

**CODE current: yes.**

| ID | Sev | Where | Finding | Disposition |
| --- | --- | --- | --- | --- |
| CODE-1 | Low | CI, aa52af685 | The cut commit is not on `origin/main` (whose tip is a1c2fa62d) and has no CI run (`gh run list --commit aa52af685` returns nothing), so CI has not yet checked the tree being tagged. Same shape as RV0030 CODE-2 | Closed by the push of the closed run, with main CI green, before the tag |
| CODE-2 | Low | triage.py `_bug_fields` (new in delta) | `triage apply` mints each bug with scaffold sentences ("Not yet proposed: write it once the defect ... is reproduced."). `validate` reads these as real content, so a triaged bug can reach Fixed with a fix field that still says "Not yet proposed" and nothing flags it. Unlike `artifact.py new`, nothing checks that the scaffold was replaced | Follow-up: have validate (or the Fixed transition) warn on the triage scaffold lines. Not release-blocking |

## Verdict

**No finding at Medium or above.** All twenty findings are Low: wording in the specs and
notes, test-selection gaps, and three defects the delta's APPROVEs recorded but never filed
(PERSONA-1, PERSONA-2, CODE-2). None changes what ships. They are filed as Low follow-ups
after the tag, and the next disclosure page lists them. CODE-1 closes when the closed run
is pushed and main CI is green.

**v6.6.2 is ready to tag** once the push gate and CI pass on the closed run and
`gate.py --release` and `reconcile --verify` are green.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-14 | sdlc-studio | Created via `new` (deterministic) |
| 2026-12-14 | orchestrator | Five legs recorded |
