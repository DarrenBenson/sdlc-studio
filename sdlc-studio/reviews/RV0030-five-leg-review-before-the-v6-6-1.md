# RV-0030: Five-leg review before the v6.6.1 tag

> **Date:** 2026-12-09
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Review type:** Unified five-leg review (PRD, TRD, TSD, Persona, CODE) before the v6.6.1 tag
> **Project version:** 6.6.1 as cut (US1437), on main through 5888b2b1b
> **Predecessor unified:** RV0029

## Scope

**v6.6.1 is ready to tag once the cut's repair lands.** The delta since RV0029's
base (7a7809e0e..5888b2b1b, 68 commits) is RUN-01M9CSD6: 22 bugs Fixed on independent
APPROVE and the v6.6.1 cut. Each leg was a fresh read-only reviewer. One Medium defect was
found (CODE-1, filed as BG1866 and fixed in the run before the tag); its two-seat reviews
found two more routes into the same carve-out, fixed as BG1867 and BG1868, and one narrow
Low carried as BG1869. Every other finding is
Low; the ones in the cut's own documents were folded into the cut's repair, which an
independent REJECT had already opened.

## Findings

### PRD (Product)

**PRD current: yes.** Six Low wording findings, all in the 6.6.1 notes and PRD rows the cut
wrote; every one was corrected in the cut's repair.

| ID | Sev | Where | Finding | Disposition |
| --- | --- | --- | --- | --- |
| PRD-1 | Low | prd.md:70-71, :457-459 | Sign seals once items are answered or waived, without saying the run is closed again | Fixed in the cut's repair |
| PRD-2 | Low | release-notes-v6.6.1.md:36 | Says any artefact id is refused as a signer; only report, run and retro ids are | Fixed in the cut's repair |
| PRD-3 | Low | release-notes-v6.6.1.md:14 | Says the push gate stayed green; BG1862 records it red during the run | Fixed in the cut's repair |
| PRD-4 | Low | release-notes-v6.6.1.md:15 | Reads as every schema v3 defect fixed; BG1840 and BG1852 ship open | Fixed in the cut's repair |
| PRD-5 | Low | CHANGELOG.md [6.6.1] | BG1857, BG1859 and BG1863 change behaviour but have no line | Fixed in the cut's repair |
| PRD-6 | Low | prd.md:335 | Evidence pack row omits the BG1572 malformed-report refusal | Fixed in the cut's repair |

### TRD (Engineering)

**TRD current: yes.** The 6.6.1 header, lifecycle rows and the executable-bit claim (now true,
resolving RV0029 TRD-5) match the code.

| ID | Sev | Where | Finding | Disposition |
| --- | --- | --- | --- | --- |
| TRD-1 | Low | trd.md:1380-1383, ADR-012 | Says a held card's refusal names one command; since BG1670, BG1861 and BG1865 it names the fix, the check and a brief or lift-one step | Fixed in the cut's repair |

RV0029's TRD-2 guard, TRD-3 ADR-013 line, TRD-4 and TRD-6 are unchanged by the delta and stay
open as follow-ups.

### TSD (QA)

**TSD current: yes.** The release checks pass: `check_versions --strict`, `known_issues check`
and `bar`, and the v661, v66 and hygiene tests. Every new test module ends with its guard.

| ID | Sev | Where | Finding | Disposition |
| --- | --- | --- | --- | --- |
| TSD-1 | Low | test_lean_release_cut_v661.py | No census subject, so no commit to the pages it checks selects it | Fixed in the cut's repair (subject `docs/known-issues.md`) |
| TSD-2 | Low | test_scripts_executable.py:6 | A whole-tree sweep with an arbitrary subject and no sweep marker, so a new script does not select it | Open, follow-up |
| TSD-3 | Low | tsd.md:854-860 | Names two module conventions; most modules follow a third | Open, follow-up (pre-existing) |

### Persona

**Personas current: yes for the delta.** No card changed; the notes speak to the shipped
Primary; no APPROVE carries an unfiled `[new]` defect.

| ID | Sev | Where | Finding | Disposition |
| --- | --- | --- | --- | --- |
| PERSONA-1 | Low | BG1855, known-issues.md | BG1855 open though BG1849's round 3 closed its AC1 | Fixed: BG1855 pinned its last gap and was approved |
| PERSONA-2 | Low | CHANGELOG.md [6.6.1] | The second-wave fixes have no line or Sources row | Fixed in the cut's repair |
| PERSONA-3 | Low | release-notes-v6.6.1.md:61-62 | Says the lessons-log lint refusals are gone; BG1860 still breaks after an ordered item | Fixed in the cut's repair (BG1860 named) |
| PERSONA-4 | Low | BG1572 AC3 | The refusal names the report's sections and the raw exception text, not a field by name | Open, follow-up (the exception text carries the field) |
| PERSONA-5 | Low | US1437 and 13 older stories | Abena is described as running sprints; her card says she reads and signs | Open, follow-up (pre-existing) |

RV0029's PER-1 to PER-8 stand unchanged.

### CODE (Engineering and QA)

**Code release-ready: yes after BG1866 to BG1868.** No crash or regression in the delta; the
fresh-consumer smoke test ran end to end on schema v2 and v3; every version home reads 6.6.1.

| ID | Sev | Where | Finding | Disposition |
| --- | --- | --- | --- | --- |
| CODE-1 | Medium | gate.py `_close_owned_change_only` | Under `color.ui=always`, `diff.external` or a textconv driver the review-currency carve-out reads no diff line and excuses an edited AC (fail-open; predates the delta) | Filed BG1866, fixed before the tag on two seats; the reviews found BG1867 (a binary attribute) and BG1868 (a line opening `++` or `--`), both fixed on two seats, and BG1869 (a field name mentioned in a line), carried at Low |
| CODE-2 | Low | CI | The cut commit had not been through CI when reviewed | Closed by the push after the run's close |
| CODE-3 | Low | file_finding.py:2689-2693 | The comment says artifact.py imports the v3 preview constants; it keeps its own copies | Open, follow-up |

## Verdict

**No finding at Medium or above stays open:** CODE-1 is BG1866, fixed with BG1867 and
BG1868 and each reviewed by two independent seats in RUN-01M9CSD6; BG1869 is carried at Low. The cut's own wording findings were corrected in its repair. The open
follow-ups are wording and test-selection gaps, none of which changes what ships.

**v6.6.1 is ready to tag** once the push gate and CI pass on the closed run and
`gate.py --release` and `reconcile --verify` are green.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-09 | sdlc-studio | Created via `new` (deterministic) |
| 2026-12-09 | orchestrator | Five legs recorded; CODE-1 dispositions updated for BG1867 to BG1869 |
