# RV-0032: Five-leg review before the v6.6.3 tag

> **Date:** 2026-12-15
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Review type:** Unified five-leg review (PRD, TRD, TSD, Persona, CODE) before the v6.6.3 tag
> **Project version:** 6.6.3 as cut (US1447), on main through 77a10a3b6
> **Predecessor unified:** RV0031

## Scope

**v6.6.3 is ready to tag.** The delta since the v6.6.2 tag is v6.6.2..77a10a3b6, 52 commits.
It holds CR0787's run RUN-01M9T50K (US1440 to US1446, BG2002, BG2003 and BG2010), reopened
for BG2012 to BG2014, and the cut run RUN-01M9WQJZ (BG2015, BG2017, BG2018, BG2019, BG2021
and the cut US1447). The five legs ran against 7b6f98cf1, before the land and before the
reopened run's fixes. They found two Mediums (PERSONA-1, TSD-1), both fixed before the land
as BG2013 and BG2014 and confirmed by a delta leg run at 97b10571f. Each leg, the delta leg
included, was a fresh read-only reviewer working in a detached worktree. The five merge
clashes BG2012 repaired were known to every leg and not re-reported.

## Findings

### PRD (Product)

**PRD current: no.** The ten `changelog.d/` fragments are true against the code: every behaviour they claim that could be driven from a scratch project ran as described, and the shipped examples in `reference-bug.md` and `help/bug.md` run clean. The PRD, though, moved by one Environment Variables row (PATH, BG2002) while the delta ships five user-facing capabilities with no Feature Inventory row, and one row now understates `sprint plan --worklist`. The help pages and `--help` text are right, so every finding is Low.

| ID | Sev | Where | Finding | Disposition |
| --- | --- | --- | --- | --- |
| PRD-1 | Low | sdlc-studio/prd.md §3 Feature Inventory (Bug tracking, Validate, Command-surface audit rows) | No row or sentence covers reach, invariant and origin on filed bugs (US1446, US1441), the `bug-reach`, `bug-invariant` and `bug-origin` validate errors, the origin count, reach-scoped review (US1442, BG2010) or `command_audit.py examples` (US1444). | Fixed in the cut run as BG2015 |
| PRD-2 | Low | sdlc-studio/prd.md:299 (Handoff guide row), :60-74 (core loop) | The row says `sprint plan --worklist RPTxxxx` plans the remaining work, but since US1443 it plans only Medium and higher items and needs `--include-low` for the rest; the core loop omits the next-run versus backlog split. | Fixed in the cut run as BG2015 |
| PRD-3 | Low | changelog.d/BG2002.md, BG2003.md, BG2010.md, US1440.md, US1441.md, US1443.md, US1444.md, US1445.md, US1446.md | Nine of the ten fragments name no unit id, and the compose adds none, so nine [Unreleased] lines cannot be traced to their unit (the class of RV0031 PRD-2). | Filed as BG2016, closed as a duplicate of BG1983 (widened) |
| PRD-4 | Low | .claude/skills/sdlc-studio/help/sprint.md:147-149 | The stop-rule paragraph says `sprint lane accept` moves a unit covered by an all-pre-existing REJECT once its criteria pass, but a top-risk-class bug also waits for its second seat (BG2010). | Fixed in the cut run as BG2017 |

### TRD (Engineering)

**TRD current: no.** `sdlc-studio/trd.md` is untouched by the delta and nothing it states was made false: the delta adds no tracked record or `.local` file, no network path and no gate lane, and the annex constant still matched. Every TRD-holding test passes at 7b6f98cf1. Three things the delta built have no place in it. All Low: the TRD is a rebuild blueprint, not a release note.

| ID | Sev | Where | Finding | Disposition |
| --- | --- | --- | --- | --- |
| TRD-1 | Low | trd.md:521-553 (§6 Acceptance criteria), §6 Data Models | A bug's new `## Reach` section, `AC1 (invariant)` criterion and `Origin: regression\|gap\|pre-existing (<source>)` line, their writers and the three validate rules are absent from the TRD. | Fixed as BG2018 |
| TRD-2 | Low | trd.md:646-660 (§6 run lifecycle, `plan` and `close` rows) | The stop rule's handover from close to the next plan (Medium and higher to the next run, Low to the backlog, `--include-low`) is not carried, and `--worklist` itself is absent from the TRD. | Fixed as BG2018 |
| TRD-3 | Low | trd.md:1530-1577 (ADR-016 Decision) | ADR-016 does not record the D0725 extension: Reach-scoped briefs and a REJECT holding only `[pre-existing]` findings passing its seat as an APPROVE does, so its "lane accept" path is no longer the only one. | Fixed as BG2019 |

### TSD (QA)

**TSD current: no.** `sdlc-studio/tsd.md` has no commit in the delta, so nothing it says is false, but it records none of the delta's test-level additions. The delta's tests are sound: the 7 new and 6 changed modules pass (846 passed, 5 skipped), every new criterion's `Verify:` names a real test, and 14 of 15 mutants were killed. One defect was new and Medium: the filer's new warnings leaked into passing tests and failed the green-run noise gate.

| ID | Sev | Where | Finding | Disposition |
| --- | --- | --- | --- | --- |
| TSD-1 | Medium | file_finding.py (derived reach and origin warnings); test_file_finding.py, test_artifact.py, test_bug_reach.py, test_finding_origin.py; tools/test-noise-baseline.json | A passing full run printed 131 diagnostic lines against the recorded total of 104, so the push hook and CI's shard judge would hold the gate red after BG2012 landed; the four modules printed 54 lines against a budget of 35. | Fixed before the tag as BG2014 (warnings captured in the tests; noise 103 against the unchanged total of 104) |
| TSD-2 | Low | scripts/tests/test_command_examples.py:3-19 | It declares 17 `# test-census-subject:` lines but `gate._CENSUS_SUBJECT` takes only the first, so a commit that breaks a shipped example on a help page does not run US1444's AC2 test until the push. | Filed as BG2020, closed as a duplicate of BG1987 (widened) |
| TSD-3 | Low | scripts/tests/test_cr0787_docs.py:1-25; test_bug_reach.py:170 | Both read shipped pages but carry no census or `reaches` header, so an edit to those pages selects only the sweeps at commit (the shape of RV0031 TSD-2 and TSD-4). | Filed as BG2020, closed as a duplicate of BG1987 (widened) |
| TSD-4 | Low | file_finding.py `resolve_origin(..., strict=True)` | A mutant disabling the strict branch survived: no caller passes `strict=True`, so the branch is dead and its promised refusal untested. | Already filed as BG2005 |
| TSD-5 | Low | sdlc-studio/tsd.md:763-769, :186-280, :756-761, revision table | The TSD says nothing of the reach, invariant and origin rule or the `command_audit.py examples` audit, has no revision row for either, and its Medium SLA no longer matches the stop rule. | Fixed as BG2021 |

### Persona

**Persona current: no.** No persona card changed, and all seven stories (US1440 to US1446) rightly name Abena Osei. The run serves her End goal 4 through the Origin line, and a filer who omits reach, invariant or origin gets a derived value and a warning rather than a refusal. One Medium harmed her teams on upgrade: the new rule was keyed to a calendar date and ignored `conformance.adopt_after`. Every `[new]` or `[regression]` item in the run's final APPROVEs is filed.

| ID | Sev | Where | Finding | Disposition |
| --- | --- | --- | --- | --- |
| PERSONA-1 | Medium | `.claude/skills/sdlc-studio/scripts/validate.py:397-399`, `:623-639` (`BUG_REACH_RULE_START`, `_under_reach_rule`) | The rule applied by the bug's `Created` date against a fixed date from this repository's history; a complete bug filed with the v6.6.2 skill went from `errors=0` to `errors=3` and `gate: FAIL` after upgrade, and `conformance.adopt_after` did not exempt it. | Fixed before the tag as BG2013 (judges a bug by its shape, honours `conformance.adopt_after`); the delta leg re-ran the repro clean |
| PERSONA-2 | Low | scripts/sprint_report.py (`findings_by_origin`); RPT0061 page and JSON | US1441's AC3 says the run report counts findings by origin, but only the on-demand operator summary does; the signed page and annex carry none. | BG2022 |
| PERSONA-3 | Low | critic.py `only_pre_existing`, `seat_passed`; scripts/sprint_report.py | A unit passed on an all-`[pre-existing]` REJECT shows in the signed report as delivered, with no note that it passed on a REJECT (found by reading, not run). | BG2023 |
| PERSONA-4 | Low | RPT0061 "Delivered to plan" rows for BG2003 and BG2010 | The signed report reads "added - no reason recorded" for two added units whose cause is in the record. | BG2024 |
| PERSONA-5 | Low | critic-verdicts.md:3023 (US1444 final APPROVE), :3025 (BG2002 final APPROVE) | US1444's four `[gap]` items (extractor gaps such as unextracted `console` fences and unpinned `_SKILL_PREFIX_RE` branches) and BG2002's two `[gap]` items on the PATH row are unfiled. | BG2025 (US1444 extractor gaps) and BG2026 (BG2002 PATH row) |
| PERSONA-6 | Low (pre-existing) | US1440 to US1446 (As and So-that lines); scripts/refine.py:241 | Each As-line is a name, not a role, and each So-that is refine's fixed benefit string, so no story states which End goal it serves. | BG2027 |

### CODE (Engineering and QA)

**CODE current: yes.** The delta's code behaves as its stories state on every path probed: the 13 touched test modules pass (846 passed, 5 skipped), `command_audit.py examples` runs 108 shipped examples with 0 failures, and `validate.py check` on the repository reports 0 errors. Nothing at Medium or above.

| ID | Sev | Where | Finding | Disposition |
| --- | --- | --- | --- | --- |
| CODE-1 | Low | `file_finding.py` `cmd_file`; `artifact.py` `cmd_new` | `--reach`, `--invariant`, `--origin` and `--origin-source` are accepted on a non-bug type and silently dropped (or, in `artifact.py`, partly written). | BG2028 |
| CODE-2 | Low | `file_finding.reach_paths`, `reach_section` | A multi-line `--reach` list item is not split into paths, so an injected `## Status: Done` heading lands raw in the body and ends the Reach section. | BG2029 |
| CODE-3 | Low | `sprint.py` 1461, 6295, 15318; `refine.py` 1224 | `--include-low` exists only on `sprint plan`, so `breakdown` and `goal-review brief` describe a smaller batch than was planned, and `goal-review brief` dies with an uncaught `ValueError` on an all-Low report (verified with stubs). | BG2030 |
| CODE-4 | Low | `sprint.py` `_accept_outside_reach` | The route takes over on any `rc == 1` from `lanes.accept`, including `CarryFailed`, so an all-`[pre-existing]` cap REJECT whose carry failed is read as approved and the unit moved (found by reading, not run). | BG2031 |

### Delta (BG2012 to BG2014)

**Delta current: yes.** Run at 97b10571f against 7b6f98cf1. The three fixes close what they claim. BG2013: a bug filed with the v6.6.2 skill still validates clean after the upgrade (`errors=0`, `gate: PASS`), and `conformance.adopt_after` exempts a bug at or below the cutoff. BG2014: the full suite printed 103 diagnostic lines against `_total` 104, with the baseline untouched in the range. BG2012: the annex lists `handover_split` and `issue_handover` at version 1.6, and the specs and tests agree; the full suite has 0 failures. Three Lows remain, none blocking the tag.

| ID | Sev | Where | Finding | Disposition |
| --- | --- | --- | --- | --- |
| DELTA-1 | Low | `.claude/skills/sdlc-studio/scripts/validate.py:631-660` (`written_under_reach_rule`, `_under_reach_rule`) | Keying on shape means a bug hand-edited to drop both markers escapes all three rules with no record; every writer produces the markers, so only a hand edit or an outside writer gets through. | BG2032 |
| DELTA-2 | Low | `tools/test-noise-baseline.json` (`_total` 104) | At 103 against 104, one more leaked line turns the gate red, and the new modules have no explicit zero entries. | BG2033 |
| DELTA-3 | Low | `changelog.d/BG2014.md` against commit 67569a9d9's message | The changelog says three tests capture a note on purpose, the commit message says two; the code shows three. | No change (history; the changelog is right) |

## Verdict

**No open finding at Medium or above.** The two Mediums (PERSONA-1, TSD-1) were fixed before
the tag as BG2013 and BG2014 and confirmed by the delta leg. The other 23 findings are Low:
seven fixed in the cut run as BG2015, BG2017, BG2018, BG2019 and BG2021; three folded as
duplicates into BG1983 and BG1987; one already filed as BG2005; one needing no change; and
the remaining eleven filed as BG2022 to BG2033 for the next planned sweep. The release bar
holds at 49 open, all Low.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-15 | sdlc-studio | Created via `new` (deterministic) |
| 2026-12-15 | orchestrator | Five legs and the delta leg recorded |
