# RV-0029: Five-leg review before v6.6.1: PRD, TRD, TSD, Persona and CODE against main at 7a7809e0e

> **Date:** 2026-12-09
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Review type:** Unified five-leg review (PRD, TRD, TSD, Persona, CODE) before a release tag
> **Reviewer:** Claude Opus 5.5 (orchestrator), with one read-only reviewer per leg (Product Owner, Engineering, QA, Persona, and Engineering with QA for CODE)
> **Triggered by:** AGENTS.md's pre-release gate, before v6.6.1 is tagged; the operator asked for the full run and its review overnight
> **Project version:** 6.6.0, plus the 6.6.1 fix work on main through 7a7809e0e (CI run 48209241879 green)

## Scope

- **The five legs:** PRD (`sdlc-studio/prd.md`), TRD (`sdlc-studio/trd.md`), TSD (`sdlc-studio/tsd.md`), Persona (`sdlc-studio/personas/`, six persona cards and three seat cards) and CODE (`git diff v6.6.0..main` over the shipped scripts, tools and CI, 136 commits). No PVD (single-repo).
- **Each leg** was reviewed against the tree by a fresh read-only reviewer, which cited a document line and the code or command that confirms or contradicts it, and checked every finding against the open bugs and CRs.
- **The CODE leg** installed the skill into a fresh temp project with `install.sh --local` and ran init, artefact creation, plan, verify, review, close, dry run and sign end to end.
- **Checks run by the legs:** `validate.py check` (4551 checked, 0 errors, 244 known `[no-ac]` warnings on old Fixed bugs), `reconcile.py detect` (no drift), `check_versions.py --strict` (6.6.0 consistent), the PRD, TRD and TSD refresh tests, `persona_review.py owed` and `check`, and `gh run list` for CI history.
- **No auto-fixes were applied by the review.** The two Medium findings were fixed as units of RUN-01M9BZ3M (BG1848, BG1853).

## Findings

### PRD (Product Owner)

**PRD requirements satisfied: yes after BG1848 (no before it).** No code gap. The PRD did not describe the sign behaviour v6.6.1 ships (US1433 to US1436): sign's refusal of a run not ready, the readiness verdict at the head of the report, and the name-only sign; its Core Behaviours said the opposite. CRs: seven Proposed, none older than 14 days.

| ID | Sev | Where | Finding | Disposition |
| --- | --- | --- | --- | --- |
| PRD-1 | Medium | prd.md:327, :455-457, :69-70 | Sign's readiness refusal, verdict and name-only form missing; Core Behaviours contradicted them | Fixed, BG1848 |
| PRD-2 | Low | prd.md:4-5, :14, :222 | Version, Last Updated, Coverage note and baseline wait on the 6.6.1 cut | The cut story |
| PRD-3 | Low | prd.md:890 | BG1847's Changelog row stamped 6.6.1 before the cut | Fixed, BG1848 (reads 6.6.0) |
| PRD-4 | Low | prd.md:890, changelog.d/BG1844.md | Annex 1.3 documents `harness_wording` from BG1829's code, which ships without its own fragment by the BG1845 ruling | Tracked, BG1829, BG1835 |

### TRD (Engineering)

**TRD current: yes after BG1848 (no before it).** Architecture, components, ADR-001 to ADR-019 and section 13 match the tree; drift was confined to the 6.6.1 CI and sign work.

| ID | Sev | Where | Finding | Disposition |
| --- | --- | --- | --- | --- |
| TRD-1 | Medium | trd.md:247 | Test framework row said CI runs the suite under unittest; it runs under pytest in six shards | Fixed, BG1848 |
| TRD-2 | Low | trd.md:6, :1784 | Revision History missing US1426 and BG1844; Last Updated stale; no guard mirrors the PRD's changelog-row test | Rows fixed, BG1848; the guard is not filed (follow-up) |
| TRD-3 | Low | trd.md:652, :654, ADR-013 | Lifecycle rows omitted the readiness verdict and sign's refusal | Rows fixed, BG1848; ADR-013 consequence line not added |
| TRD-4 | Low | trd.md:171-196, :136 | Gate tier and tools row predate `--shard`, `tools/test-durations.json` and `tools/test_noise.py` | Open, follow-up |
| TRD-5 | Low | trd.md:289 | 18 of 74 shipped scripts lack the executable bit (BG1064 says 15 of 69) | Tracked, BG1064 |
| TRD-6 | Low | requirements-dev.txt:3, lint.yml:419, :450, :517, :538 | Comments still name the old `ci` job | Open, follow-up |

### TSD (QA)

**TSD current: yes after BG1848, with documentation drift left (Low).** The CI jobs table, lint chain, coverage gate (TOTAL 93% on the last green run against an 80% floor), framework versions, test tree and NFR gates match.

| ID | Sev | Where | Finding | Disposition |
| --- | --- | --- | --- | --- |
| TSD-1 | Medium | tsd.md:740 | The weekly `corpus-verify` gate, labelled blocking, has been red four weeks running (two new red criteria each week) and is acknowledged weekly | Tracked for the latest pair, BG1799; earlier pairs untracked; follow-up |
| TSD-2 | Medium | tsd.md:103-107, :235-238 | Unit coverage map names 2 indirectly tested modules; there are 14 | Open, follow-up |
| TSD-3 | Low | tsd.md:606, :795, :454, :725, :674 | Runner described as unittest | :606 and :795 fixed, BG1848, which also names where unittest still runs (round 2) and adds the not-ready refusal to :477; :674 left |
| TSD-4 | Low | tsd.md:5, :903 | Header and revision history stale | Fixed, BG1848 |
| TSD-5 | Low | tsd.md:4, :17 | 6.6.1 header bump outstanding | The cut story |
| TSD-6 | Low | BG1834, CR0773 AC4 | BG1834 open though BG1845 reverted US1429; CR0773 AC4 unreachable while US1429 stays reverted | Open, operator to rule |
| TSD-7 | Low | tsd.md:533-538 | Local coverage recipe writes data files into the tree | Open, follow-up |
| TSD-8 | Low | lint.yml:204 | bandit installed unpinned | Open, follow-up |

### Persona

**Personas current: no (nothing blocks v6.6.1).** PRD references all resolve; no stale, unused or duplicate persona.

| ID | Sev | Where | Finding | Disposition |
| --- | --- | --- | --- | --- |
| PER-1 | Medium | personas/, reviews/persona-reviews.md absent | No persona review has ever been recorded for any of the nine cards | Open, after the tag |
| PER-2 | Low | seven cards | No `## Evidence` section | Open |
| PER-3 | Medium | seats/product.md worked example | Names Maya as the shipped Primary; the registry names Abena since D0436 | BG1308 closed Won't Fix under D0613; reopening recommended, operator to rule |
| PER-4 | Low | graham-doyle-change-approver.md | Says EP0285 is still to land; it is Done | Partly tracked, CR0629, US1420 |
| PER-5 | Medium | critic-verdicts.md | Three APPROVEs carried `[new]` behaviour defects nobody filed | Filed: BG1850 (BG1817's), BG1849 (US1436's), BG1854 (US1435's) |
| PER-6 | Low | seat cards | Cards do not describe how seats were used (`[pre-existing]` tag, product seat's persona lens, Author cells) | Open |
| PER-7 | Low | US1422, US1425 | Persona field contradicts the interface rule | Open |
| PER-8 | Low | tooling | BG0966, BG1669, BG1670, BG1671 | Tracked |

### CODE (Engineering and QA)

**Code release-ready: yes after BG1853.** The fresh-consumer smoke test ran end to end; the new sign guards, readiness verdict, DRAFT mark and name-only sign all behaved as claimed.

| ID | Sev | Where | Finding | Disposition |
| --- | --- | --- | --- | --- |
| CODE-1 | Medium | sprint.py:7370, :9207 | The close called an expired row "reported not held", then sign refused on it | Fixed, BG1853 |
| CODE-2 | Low | sprint.py close_dry_run | Dry run predicts validate and reconcile refusals the real close does not make | Filed, BG1851 |
| CODE-3 | Process | CI | CI for 7a7809e0e had not finished | Green: run 48209241879, 9 minutes |
| CODE-4 | Low | sprint.py:7961 | Sign prints the dashless key on v3 projects | Filed, BG1852 |
| CODE-5 | Low | gate.py record_durations | BG1833 (dev-clone commits refused without a gate host) | Tracked, BG1833 |

## Verdict

**No finding at Medium or above stays open in the code or the specifications that ship:** the two Medium defects (BG1848, BG1853) were fixed and independently reviewed in RUN-01M9BZ3M; BG1848 needed a second round, since its first runner sentence overclaimed. The three unfiled `[new]` defects and two more from the CODE leg are filed Low (BG1849 to BG1852, BG1854) and ship disclosed.

**v6.6.1 is NOT ready to tag on this review alone.** `tools/known_issues.py bar` fails: D0560's bar of fewer than 50 open bugs is not met (54 open before this review, 59 with its five Low filings), so the tag waits on an operator ruling: fix or close enough bugs, or change the bar in a recorded decision. The persona, TSD-1 and TSD-2 Mediums are documentation and process findings, not defects in what ships, and are left for the operator to schedule.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-09 | sdlc-studio | Created via `new` (deterministic) |
