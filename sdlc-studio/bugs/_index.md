# Bug Index

**Last Updated:** 2026-12-11

## Summary

| Status | Count |
| --- | --- |
| Open | 6 |
| In Progress | 0 |
| Fixed | 1425 |
| Verified | 0 |
| Closed | 88 |
| Won't Fix | 332 |
| Superseded | 59 |
| **Total** | **1910** |

## All Bugs

| ID | Title | Status | Severity | Created | Updated |
| --- | --- | --- | --- | --- | --- |
| [BG0946](BG0946-reports-index-md-last-updated-is-not-restamped.md) | reports/_index.md Last Updated is not restamped when a report is filed | Fixed | Low | 2026-10-05 | 2026-10-05 |
| [BG0953](BG0953-full-template-story-and-tsd-ship-unrendered-config.md) | Full-template story and TSD ship unrendered {{config.story_quality.*}} placeholders | Fixed | Low | 2026-10-06 | 2026-10-06 |
| [BG0964](BG0964-help-refine-md-never-mentions-into-so-a.md) | help/refine.md never mentions `--into`, so a story added to an already-refined epic is made with `artifact.py new` and carries no Delivers link | Fixed | Low | 2026-10-07 | 2026-10-07 |
| [BG0966](BG0966-review-prep-persona-usage-calls-a-persona-unused.md) | review_prep persona_usage calls a persona unused unless its file's H1 appears verbatim in prd.md - stories, CRs and consult logs are never read | Fixed | Low | 2026-10-07 | 2026-10-07 |
| [BG0977](BG0977-help-status-md-documents-sdlc-studio-status-brief.md) | help/status.md documents '/sdlc-studio status --brief' but status.py has no --brief, so the documented one-line summary errors | Fixed | Low | 2026-10-07 | 2026-10-07 |
| [BG0984](BG0984-changing-a-criterion-s-verify-expression-keeps-the.md) | Changing a criterion's Verify expression keeps the old Verified date and evidence when the new one passes | Fixed | Low | 2026-10-07 | 2026-10-07 |
| [BG1008](BG1008-a-waiver-recorded-before-the-run-can-answer.md) | A waiver recorded before the run can answer a checklist row while the page's Waivers in force section says no gate stood down | Fixed | Low | 2026-10-09 | 2026-10-09 |
| [BG1011](BG1011-ll0056-ships-with-its-label-doubled-and-the.md) | LL0056 ships with its label doubled and the template's placeholder sections left in, and nothing refuses a lesson with an unfilled placeholder | Fixed | Low | 2026-10-09 | 2026-10-09 |
| [BG1018](BG1018-refine-apply-question-leaves-the-request-ending-on.md) | refine apply --question leaves the request ending on a blank line, which markdownlint refuses (MD012) | Fixed | Low | 2026-10-09 | 2026-10-09 |
| [BG1024](BG1024-verify-ac-s-grep-verb-takes-a-leading.md) | verify_ac's grep verb takes a leading flag as the pattern, so `grep -q -e X file` and `grep -E ... file` Verify lines fail | Fixed | Low | 2026-10-11 | 2026-10-11 |
| [BG1055](BG1055-a-retro-scaffolded-by-the-close-and-committed.md) | A retro scaffolded by the close and committed before the close re-runs turns the release-verify lane red | Won't Fix | Low | 2026-10-15 | 2026-10-15 |
| [BG1064](BG1064-15-of-69-shipped-scripts-are-tracked-without.md) | 15 of 69 shipped scripts are tracked without the executable bit the TRD's script contract requires, a regression of CR0064's fix | Fixed | Low | 2026-10-19 | 2026-10-19 |
| [BG1079](BG1079-a-unit-carried-at-the-review-cap-gets.md) | A unit carried at the review cap gets a criterion for every ISSUES item, including info rulings and pre-existing findings already filed | Fixed | Low | 2026-10-19 | 2026-10-19 |
| [BG1146](BG1146-lessons-py-revalidate-close-appends-its-status-bullet.md) | lessons.py revalidate --close appends its Status bullet straight after a paragraph, so the lessons log fails markdownlint MD032 | Fixed | Low | 2026-11-01 | 2026-11-01 |
| [BG1200](BG1200-mutation-changed-lines-reports-no-lines-when-git.md) | mutation.changed_lines reports no lines when git's color.ui or color.diff is always, because the +++ b/ header arrives wrapped in ANSI codes | Fixed | Low | 2026-11-04 | 2026-11-04 |
| [BG1276](BG1276-the-footprint-counter-splits-affects-on-every-comma.md) | The footprint counter splits Affects on every comma, so a path inside a bracketed note is dropped from the unit's file count | Fixed | Low | 2026-11-06 | 2026-11-06 |
| [BG1277](BG1277-the-close-s-closing-review-row-does-not.md) | The close's closing-review row does not credit a unit carried at the review cap whose carrying bug was fixed and approved in the same run | Fixed | Low | 2026-11-06 | 2026-11-06 |
| [BG1283](BG1283-one-old-codex-thread-whose-rollout-file-is.md) | One old Codex thread whose rollout file is gone makes every later Codex reading in that workspace unmetered, permanently | Fixed | Low | 2026-11-08 | 2026-11-08 |
| [BG1319](BG1319-five-copilot-model-ids-priced-from-the-shared.md) | Five Copilot model ids priced from the shared OpenAI entries stay token-priced under `pricing.copilot_billing: requests`, so a request-billed Copilot run on one of them is billed twice | Fixed | Low | 2026-11-09 | 2026-11-09 |
| [BG1365](BG1365-sprint-report-py-build-of-a-signed-run.md) | sprint_report.py build of a signed run ignores the time window saved on its signed page | Won't Fix | Low | 2026-11-12 | 2026-11-12 |
| [BG1435](BG1435-retitle-leaves-a-reference-style-link-definition-and.md) | retitle leaves a reference-style link definition and a link in the project-root README dangling, while its changelog says it finds every link to the renamed file | Fixed | Low | 2026-11-15 | 2026-11-15 |
| [BG1466](BG1466-a-signed-report-s-signoff-principal-and-signed.md) | A signed report's signoff principal and signed_at figures still read not yet signed, though the evidence schema says they hold who signed and when | Fixed | Low | 2026-11-15 | 2026-11-15 |
| [BG1467](BG1467-a-review-cap-carry-bug-copies-the-carried.md) | A review-cap carry bug copies the carried unit's Affects verbatim, so it declares the unit's changelog fragment, not its own | Fixed | Low | 2026-11-15 | 2026-11-15 |
| [BG1566](BG1566-the-generated-reference-catalogue-in-help-references-md.md) | The generated reference catalogue in help/references.md links all 58 references to paths that do not exist | Fixed | Low | 2026-11-17 | 2026-11-17 |
| [BG1572](BG1572-the-evidence-pack-crashes-with-a-traceback-on.md) | The evidence pack crashes with a traceback on a malformed report instead of refusing it by name | Fixed | Low | 2026-11-18 | 2026-11-18 |
| [BG1576](BG1576-the-skill-tests-lane-s-serial-only-collection.md) | The skill-tests lane's serial_only collection may read empty under an inherited -q, so serial tests could be skipped unseen | Won't Fix | Low | 2026-11-18 | 2026-11-18 |
| [BG1613](BG1613-ci-wait-timeout-minutes-has-no-reader-the.md) | ci.wait_timeout_minutes has no reader: the trunk guidance's wait fence hardcodes `timeout 30m`, so a project's override changes nothing | Fixed | Low | 2026-11-19 | 2026-11-19 |
| [BG1615](BG1615-mutation-py-run-edits-counts-an-edit-that.md) | mutation.py run --edits counts an edit that does not compile as killed and exits 0, and silently ignores --format and --max-mutations | Fixed | Low | 2026-11-19 | 2026-11-19 |
| [BG1642](BG1642-config-py-show-prints-a-runtimeerror-traceback-without.md) | config.py show prints a RuntimeError traceback without PyYAML instead of the one-line refusal | Fixed | Low | 2026-11-20 | 2026-11-20 |
| [BG1665](BG1665-critic-py-record-refuses-a-parallel-second-seat.md) | critic.py record refuses a parallel second seat's verdict once the first seat's REJECT is recorded, so its REJECT never reaches the ledger | Fixed | Low | 2026-11-20 | 2026-11-20 |
| [BG1669](BG1669-reference-scripts-review-md-does-not-describe-persona.md) | reference-scripts-review.md does not describe persona_review.py owed | Fixed | Low | 2026-11-20 | 2026-11-20 |
| [BG1670](BG1670-persona-review-remedy-names-a-brief-command-for.md) | persona_review.remedy names a brief command for a card held by a blocking rule, whose PASS persona_review.py record then refuses | Fixed | Low | 2026-11-20 | 2026-11-20 |
| [BG1671](BG1671-init-py-writes-no-personas-standard-so-a.md) | init.py writes no personas.standard, so a project created at the persona-standard release is switched to report mode by its first later project upgrade | Fixed | Low | 2026-11-20 | 2026-11-20 |
| [BG1679](BG1679-transition-py-moves-a-story-from-draft-to.md) | transition.py moves a story from Draft to Ready without checking its Definition of Ready, so Draft to Ready to Done skips the gate BG0954 adds | Fixed | Low | 2026-11-21 | 2026-11-21 |
| [BG1696](BG1696-sprint-drive-s-headless-review-passes-no-effort.md) | sprint drive's headless review passes no effort, while the sprint report says the reviewer ran at the plan's stamp | Fixed | Low | 2026-11-21 | 2026-11-21 |
| [BG1708](BG1708-verify-ac-py-ts-check-reports-two-test.md) | verify_ac.py ts-check reports two test ids pytest collects: a file under a dotted directory in importlib form, and a def whose decorator gives it a docstring with an example | Won't Fix | Low | 2026-11-22 | 2026-11-22 |
| [BG1722](BG1722-conformance-adopt-after-takes-a-schema-v3-cutoff.md) | `conformance.adopt_after` takes a schema v3 cutoff on a schema v2 project, so the conformance lane exempts every sequential unit | Fixed | Low | 2026-11-23 | 2026-11-23 |
| [BG1733](BG1733-transition-py-drops-a-status-decoration-such-as.md) | transition.py drops a status decoration such as '(partially superseded)' on every move | Fixed | Low | 2026-11-23 | 2026-11-23 |
| [BG1738](BG1738-a-run-whose-sessions-all-run-on-claude.md) | A run whose sessions all run on Claude and hold their subagents drops a claude -p lane run's delegated total | Fixed | Low | 2026-11-24 | 2026-11-24 |
| [BG1740](BG1740-reference-review-md-lists-the-optional-claim-surfaces.md) | reference-review.md lists the optional claim surfaces without the declared pages | Fixed | Low | 2026-11-24 | 2026-11-24 |
| [BG1741](BG1741-the-retro-judges-a-run-whole-from-another.md) | The retro judges a run whole from another harness's session when the closing session has no closing stamp, and drops a supplied delegated total | Fixed | Low | 2026-11-24 | 2026-11-24 |
| [BG1753](BG1753-a-high-risk-unit-goes-fixed-on-one.md) | A high-risk unit goes Fixed on one seat's round-two APPROVE after the second seat's REJECT | Open | Low | 2026-11-25 | 2026-11-25 |
| [BG1754](BG1754-a-story-moved-to-blocked-by-decision-defer.md) | A story moved to Blocked by decision defer --block stays Blocked after its last blocking decision is resolved | Fixed | Low | 2026-11-25 | 2026-11-25 |
| [BG1755](BG1755-the-prose-escaper-spans-a-bare-url-written.md) | The prose escaper spans a bare URL written straight against an author's code span so the two spans touch | Fixed | Low | 2026-11-25 | 2026-11-25 |
| [BG1756](BG1756-a-plan-refused-for-a-criteria-problem-other.md) | A plan refused for a criteria problem other than a missing Verify line names only the Affects and Points template | Fixed | Low | 2026-11-25 | 2026-11-25 |
| [BG1757](BG1757-a-commit-can-stage-a-review-ledger-row.md) | A commit can stage a review-ledger row whose ruling cites a decision the commit does not carry | Won't Fix | Low | 2026-11-25 | 2026-11-25 |
| [BG1787](BG1787-after-a-release-cut-folds-the-last-fragment.md) | After a release cut folds the last fragment, the changelog.d directory leaves the tree and the fragment check passes every commit until a fragment is written | Fixed | Low | 2026-11-28 | 2026-11-28 |
| [BG1793](BG1793-lib-lanes-py-bounded-arms-its-watchdog-only.md) | lib/lanes.py `_bounded` arms its watchdog only after Popen returns, so a lane process that dies between the two leaves the command it started running | Fixed | Low | 2026-11-29 | 2026-11-29 |
| [BG1799](BG1799-the-weekly-corpus-verify-run-reads-us0031-ac3.md) | The weekly corpus-verify run reads US0031 AC3 and US0284 AC4 red because `test_gate.py`'s GateRealWrapperTests took 554 s in the batch, past the 450 s per-verifier ceiling | Fixed | Low | 2026-12-01 | 2026-12-01 |
| [BG1815](BG1815-sprint-sign-refuses-every-run-closed-before-6.md) | sprint sign refuses every run closed before 6.6.0: the seal check re-derives the new `roles_models` figure onto a page filed without it | Fixed | High | 2026-12-06 | 2026-12-06 |
| [BG1816](BG1816-sprint-sign-stops-at-a-unit-the-close.md) | sprint sign stops at a unit the close carried as a ruled known issue, because the seal bar is judged over the whole batch before the carried rulings are read | Fixed | Medium | 2026-12-06 | 2026-12-06 |
| [BG1817](BG1817-the-review-currency-close-check-reads-reviews-latest.md) | The review-currency close check reads reviews/LATEST.md as current after a commit that changed only its close-status block, so a sign's stamp clears review debt no review paid | Fixed | Low | 2026-12-06 | 2026-12-06 |
| [BG1818](BG1818-reconcile-never-checks-an-epic-index-row-written.md) | reconcile never checks an epic-index row written with a ULID id, so the Stories cell stays 0 and detect reports no drift | Fixed | Low | 2026-12-06 | 2026-12-06 |
| [BG1819](BG1819-reconcile-never-derives-a-request-whose-recorded-children.md) | reconcile never derives a request whose recorded children are all resolved unless the project enforces the two-backlog workflow | Fixed | Low | 2026-12-06 | 2026-12-06 |
| [BG1820](BG1820-archive-py-archive-moves-nothing-in-a-project.md) | archive.py archive moves nothing in a project on ULID ids, while reconcile's advisory recommends it for the same rows | Fixed | Low | 2026-12-06 | 2026-12-06 |
| [BG1821](BG1821-reconcile-apply-writes-a-ulid-epic-row-s.md) | reconcile apply writes a ULID epic row's Deps cell in the normalised key spelling (EP01JQK3G1), not the id the project uses (EP-01JQK3G1) | Fixed | Low | 2026-12-07 | 2026-12-07 |
| [BG1822](BG1822-the-test-spec-index-template-has-no-id.md) | The test-spec index template has no ID column, so artifact new and reconcile apply cannot index a test spec | Fixed | Medium | 2026-12-07 | 2026-12-07 |
| [BG1823](BG1823-reconcile-apply-writes-the-dashless-normalised-key-as.md) | reconcile apply writes the dashless normalised key as a ULID row's displayed id, for every type but cr and rfc | Fixed | Medium | 2026-12-07 | 2026-12-07 |
| [BG1824](BG1824-reconcile-apply-adds-a-missing-index-row-with.md) | reconcile apply adds a missing index row with its title and epic cells left as -- | Fixed | Low | 2026-12-07 | 2026-12-07 |
| [BG1825](BG1825-artifact-batch-dry-run-previews-ulids-on-a.md) | artifact batch --dry-run previews ULIDs on a v3 project that the real run then does not create | Fixed | Low | 2026-12-07 | 2026-12-07 |
| [BG1826](BG1826-retro-accuracy-write-on-a-closed-run-replaces.md) | retro accuracy --write on a closed run replaces the retro's stated priced cost with 'not stated' | Fixed | Medium | 2026-12-07 | 2026-12-07 |
| [BG1827](BG1827-close-dry-run-refuses-on-outstanding-checklist-items.md) | close --dry-run refuses on outstanding checklist items that the real close carries as known issues, and the checklist says the close refuses | Fixed | Medium | 2026-12-07 | 2026-12-07 |
| [BG1828](BG1828-the-copilot-meter-counts-sub-agent-usage-but.md) | The Copilot meter counts sub-agent usage but says it does not, so a supplied delegated total is counted twice | Fixed | High | 2026-12-07 | 2026-12-07 |
| [BG1829](BG1829-a-copilot-run-s-report-names-claude-transcripts.md) | A Copilot run's report names Claude transcripts and offers a lane return --agent remedy that cannot work on Copilot | Fixed | Low | 2026-12-07 | 2026-12-07 |
| [BG1830](BG1830-the-sprint-report-shows-a-ulid-unit-s.md) | The sprint report shows a ULID unit's id in its normalised key spelling in the unit tables | Fixed | Low | 2026-12-07 | 2026-12-07 |
| [BG1831](BG1831-the-push-gate-is-red-on-main-two.md) | The push gate is red on main: two landed test modules put a class after the main guard and a new tools test is unattributed | Fixed | High | 2026-12-07 | 2026-12-07 |
| [BG1832](BG1832-ci-is-red-on-main-the-skill-suite.md) | CI is red on main: the skill suite under coverage writes its data files into the work tree, which real-tree tests copy and inspect | Fixed | High | 2026-12-07 | 2026-12-07 |
| [BG1833](BG1833-every-commit-in-a-clone-with-no-gate.md) | Every commit in a clone with no gate host is refused by repo-writes, because the unit-tests lane writes sdlc-studio/.local/suite-durations.json inside the guard's window | Fixed | Low | 2026-12-08 | 2026-12-08 |
| [BG1834](BG1834-us1429-did-not-converge-in-review-round-2.md) | US1429 did not converge in review: round 2 REJECT findings | Superseded | Low | 2026-12-08 | 2026-12-08 |
| [BG1835](BG1835-bg1829-did-not-converge-in-review-round-2.md) | BG1829 did not converge in review: round 2 REJECT findings | Fixed | Low | 2026-12-08 | 2026-12-08 |
| [BG1836](BG1836-artifact-py-new-dry-run-on-a-schema.md) | artifact.py new --dry-run on a schema v3 project previews a ULID id that the real run does not create | Fixed | Low | 2026-12-08 | 2026-12-08 |
| [BG1837](BG1837-the-retro-capture-adds-a-supplied-delegated-total.md) | The retro capture adds a supplied delegated total over a Claude reading that already holds the sub-agents when the run's stamps predate them | Fixed | Medium | 2026-12-08 | 2026-12-08 |
| [BG1838](BG1838-reconcile-apply-writes-a-v3-artefact-s-id.md) | reconcile apply writes a v3 artefact's id into an added row's Title cell, and the title projection never repairs it, because the heading pattern cannot match a ULID | Fixed | Medium | 2026-12-08 | 2026-12-08 |
| [BG1839](BG1839-artifact-py-new-type-workflow-appends-the-row.md) | artifact.py new --type workflow appends the row to the Completed Workflows table, so detect reports index-status-column on a fresh project | Fixed | Low | 2026-12-08 | 2026-12-08 |
| [BG1840](BG1840-reconcile-reports-a-held-deps-cell-on-every.md) | reconcile reports a held Deps cell on every apply when an epic depends on a ULID epic that has no file, because the derived spelling drops the dash | Fixed | Low | 2026-12-08 | 2026-12-08 |
| [BG1841](BG1841-a-linked-blocked-by-cell-derives-no-deps.md) | A linked Blocked By cell derives no Deps cell, because `epic_declared_deps` counts the id twice (link text and link target) | Fixed | Low | 2026-12-08 | 2026-12-08 |
| [BG1842](BG1842-a-test-spec-s-spec-cell-is-never.md) | A test-spec's Spec cell is never re-synced from its heading, by reconcile fields or by artifact retitle, because both look for a Title column | Fixed | Low | 2026-12-08 | 2026-12-08 |
| [BG1843](BG1843-reconcile-apply-writes-a-garbled-heading-into-the.md) | reconcile apply writes a garbled heading into the story index's Stories by Epic view when a story's Epic field is a markdown link | Fixed | Medium | 2026-12-08 | 2026-12-08 |
| [BG1844](BG1844-the-push-gate-is-red-on-main-two.md) | The push gate is red on main: two landed units added report envelope marks the evidence annex lacks, and the fresh-project loop now signs over a silent goal panel | Fixed | High | 2026-12-08 | 2026-12-08 |
| [BG1845](BG1845-us1429-s-unconverged-repo-records-change-sits-on.md) | US1429's unconverged `repo_records` change sits on main and would ship in v6.6.1, with its and BG1829's changelog fragments | Fixed | Medium | 2026-12-08 | 2026-12-08 |
| [BG1846](BG1846-reconcile-apply-leaves-an-added-story-row-s.md) | reconcile apply leaves an added story row's Epic cell empty when the story's Epic field holds a dashless or lowercase v3 epic id | Fixed | Low | 2026-12-09 | 2026-12-09 |
| [BG1847](BG1847-the-push-gate-is-red-bg1844-changed-the.md) | The push gate is red: BG1844 changed the PRD and its Changelog table names no row for BG1844 | Fixed | High | 2026-12-09 | 2026-12-09 |
| [BG1848](BG1848-the-prd-trd-and-tsd-do-not-describe.md) | The PRD, TRD and TSD do not describe what v6.6.1 ships: sign's readiness refusal, and the suite run under pytest in six CI shards | Fixed | Medium | 2026-12-09 | 2026-12-09 |
| [BG1849](BG1849-sprint-sign-refuses-a-person-s-name-that.md) | sprint sign refuses a person's name that starts RUN, RPT or RETRO and holds a digit, such as Runa2 | Fixed | Low | 2026-12-09 | 2026-12-09 |
| [BG1850](BG1850-sprint-close-review-currency-sees-less-staleness-than.md) | `sprint.close_review_currency` sees less staleness than the review-current gate, so a close can drop the lane's debt as self-caused | Fixed | Low | 2026-12-09 | 2026-12-09 |
| [BG1851](BG1851-close-dry-run-predicts-refusals-the-real-close.md) | close --dry-run predicts refusals the real close does not make: a whole-workspace validate and reconcile drift | Fixed | Low | 2026-12-09 | 2026-12-09 |
| [BG1852](BG1852-sprint-sign-prints-the-dashless-key-not-the.md) | sprint sign prints the dashless key, not the file's id, on a schema v3 project | Fixed | Low | 2026-12-09 | 2026-12-09 |
| [BG1853](BG1853-the-close-says-a-checklist-row-past-its.md) | The close says a checklist row past its window is reported not held, then sprint sign refuses the run on that row | Fixed | Medium | 2026-12-09 | 2026-12-09 |
| [BG1854](BG1854-a-re-close-s-pre-flight-and-close.md) | A re-close's pre-flight and close --dry-run read the previous attempt's goal panel | Fixed | Low | 2026-12-09 | 2026-12-09 |
| [BG1855](BG1855-bg1849-did-not-converge-in-review-round-2.md) | BG1849 did not converge in review: round 2 REJECT findings | Fixed | Low | 2026-12-09 | 2026-12-09 |
| [BG1856](BG1856-help-refine-md-says-the-done-epic-exception.md) | help/refine.md says the Done-epic exception holds for refine add --into, but only apply allows it | Fixed | Low | 2026-12-09 | 2026-12-09 |
| [BG1857](BG1857-mutation-changed-lines-reports-no-lines-when-the.md) | mutation `changed_lines` reports no lines when the repository sets diff.external | Fixed | Low | 2026-12-09 | 2026-12-09 |
| [BG1858](BG1858-scripts-hooks-close-guard-py-is-tracked-100644.md) | `scripts/hooks/close_guard.py` is tracked 100644 and the executable-bit test skips hooks/ | Fixed | Low | 2026-12-09 | 2026-12-09 |
| [BG1859](BG1859-file-finding-py-file-dry-run-on-a.md) | `file_finding.py` file --dry-run on a schema v3 project previews a ULID the real filing will not use | Fixed | Low | 2026-12-09 | 2026-12-09 |
| [BG1860](BG1860-lessons-close-still-breaks-md032-after-an-ordered.md) | lessons close still breaks MD032 after an ordered list item or an indented continuation line | Fixed | Low | 2026-12-09 | 2026-12-09 |
| [BG1861](BG1861-persona-review-remedy-for-a-card-held-by.md) | `persona_review` remedy for a card held by a blocking rule and a FAIL row ends on a check that passes while the FAIL still holds | Fixed | Low | 2026-12-09 | 2026-12-09 |
| [BG1862](BG1862-test-lean-lesson-lifecycle-py-defines-a-test.md) | `test_lean_lesson_lifecycle.py` defines a test class after its `__main__` guard, failing the repo hygiene test | Fixed | Low | 2026-12-09 | 2026-12-09 |
| [BG1863](BG1863-mutation-changed-lines-reports-the-wrong-line-numbers.md) | mutation `changed_lines` reports the wrong line numbers when a textconv diff driver is set | Fixed | Low | 2026-12-09 | 2026-12-09 |
| [BG1864](BG1864-lessons-propose-accept-dry-run-prints-the-v3.md) | lessons propose --accept --dry-run prints the v3 placeholder id but drops the minted-at-write note in text mode | Fixed | Low | 2026-12-09 | 2026-12-09 |
| [BG1865](BG1865-persona-review-remedy-for-a-rule-and-fail.md) | `persona_review` remedy for a rule-and-FAIL hold with no clear seat names no way out | Fixed | Low | 2026-12-09 | 2026-12-09 |
| [BG1866](BG1866-the-review-currency-lane-excuses-a-real-ac.md) | the review-currency lane excuses a real AC edit as close bookkeeping under color.ui=always or diff.external | Fixed | Medium | 2026-12-09 | 2026-12-09 |
| [BG1867](BG1867-the-review-currency-carve-out-still-excuses-an.md) | the review-currency carve-out still excuses an AC edit when a binary or -diff attribute covers the file | Fixed | Medium | 2026-12-09 | 2026-12-09 |
| [BG1868](BG1868-the-review-currency-carve-out-skips-a-changed.md) | the review-currency carve-out skips a changed line whose content starts with ++ or -- | Fixed | Low | 2026-12-09 | 2026-12-09 |
| [BG1869](BG1869-the-review-currency-carve-out-excuses-an-added.md) | the review-currency carve-out excuses an added line that merely mentions a close-owned field name | Fixed | Low | 2026-12-09 | 2026-12-09 |
| [BG1870](BG1870-the-sprint-report-s-markdown-twin-carries-a.md) | the sprint report's Markdown twin carries a bare double-underscore name, so the close's paperwork cannot be committed | Fixed | Medium | 2026-12-09 | 2026-12-09 |
| [BG1872](BG1872-the-report-twin-s-dunder-wrap-still-puts.md) | the report twin's dunder wrap still puts backticks inside a typed mailto or ftp autolink | Fixed | Low | 2026-12-10 | -- |
| [BG1873](BG1873-test-scripts-executable-py-sweeps-every-shipped-script.md) | `test_scripts_executable.py` sweeps every shipped script but names one arbitrary census subject and carries no sweep marker | Fixed | Low | 2026-12-10 | 2026-12-10 |
| [BG1874](BG1874-tsd-md-names-two-test-module-naming-conventions.md) | tsd.md names two test-module naming conventions when most modules follow a third | Fixed | Low | 2026-12-10 | 2026-12-10 |
| [BG1875](BG1875-file-finding-py-says-artifact-py-imports-its.md) | `file_finding.py` says artifact.py imports its v3 preview constants, but artifact.py keeps its own copies | Fixed | Low | 2026-12-10 | 2026-12-10 |
| [BG1876](BG1876-fourteen-stories-describe-abena-osei-as-running-the.md) | fourteen stories describe Abena Osei as running the skill's sprints, where her card says she reads the record and signs the runs | Fixed | Low | 2026-12-10 | 2026-12-10 |
| [BG1877](BG1877-the-evidence-pack-s-malformed-report-refusal-names.md) | the evidence pack's malformed-report refusal names the report and the raw exception text, not the field by name | Fixed | Low | 2026-12-10 | 2026-12-10 |
| [BG1878](BG1878-test-census-py-s-docstring-gives-its-attribution.md) | `test_census.py`'s docstring gives its attribution order as marker, affects, name, reference, but the code checks the name before the declaring unit | Fixed | Low | 2026-12-10 | 2026-12-10 |
| [BG1879](BG1879-the-evidence-pack-refuses-a-report-whose-sections.md) | the evidence pack refuses a report whose sections cannot be read with the raw exception text, naming no section or row | Fixed | Low | 2026-12-10 | 2026-12-10 |
| [BG1880](BG1880-init-py-seeds-the-tsd-from-its-template.md) | init.py seeds the TSD from its template with five {{config.coverage.*}} tokens left unrendered | Fixed | Low | 2026-12-10 | 2026-12-10 |
| [BG1881](BG1881-reconcile-s-stale-index-stamp-check-covers-the.md) | reconcile's stale-index-stamp check covers the report index only, though the retro and review indexes carry dated rows too | Fixed | Low | 2026-12-10 | 2026-12-10 |
| [BG1882](BG1882-meter-codex-reads-a-finished-run-whose-outcome.md) | `meter_codex` reads a finished run whose outcome still says running as open, so a new run inherits its skip set and reports NOT ATTRIBUTABLE | Fixed | Low | 2026-12-10 | 2026-12-10 |
| [BG1883](BG1883-persona-usage-counts-any-case-insensitive-mention-of.md) | `persona_usage` counts any case-insensitive mention of a role word as a reference, so a single-word persona is never reported unused | Fixed | Low | 2026-12-10 | 2026-12-10 |
| [BG1884](BG1884-lessons-add-global-refuses-any-lesson-whose-own.md) | lessons add --global refuses any lesson whose own text contains a literal double brace, and nothing documents it | Open | Low | 2026-12-10 | 2026-12-10 |
| [BG1885](BG1885-critic-s-carried-finding-filter-reads-a-crc32.md) | critic's carried-finding filter reads a CRC32, an id named in passing or a Fixed bug as a filing, so an unfiled pre-existing item loses its criterion | Open | Low | 2026-12-10 | 2026-12-10 |
| [BG1886](BG1886-a-lane-whose-watchdog-has-died-runs-its.md) | A lane whose watchdog has died runs its CLI into SIGPIPE before exec instead of refusing with a LandError | Fixed | Low | 2026-12-10 | 2026-12-10 |
| [BG1887](BG1887-the-sprint-report-runs-a-full-live-checklist.md) | The sprint report runs a full live checklist pass on every first derivation and unanchored render, and its waiver bounds are unpinned | Fixed | Low | 2026-12-10 | 2026-12-10 |
| [BG1888](BG1888-the-lane-run-return-and-the-run-state.md) | The lane-run return and the run state's dollar total still token-price a Copilot reading on a shared model id under request billing | Fixed | Low | 2026-12-10 | 2026-12-10 |
| [BG1889](BG1889-the-retitle-s-link-definition-rewriter-rewrites-a.md) | The retitle's link-definition rewriter rewrites a tab-indented code line and misses definitions inside blockquotes and lists | Fixed | Low | 2026-12-10 | 2026-12-10 |
| [BG1890](BG1890-lessons-revalidate-close-appends-a-dash-status-bullet.md) | lessons revalidate --close appends a dash Status bullet tight under a star or plus list item, which fails markdownlint MD004 and MD032 | Fixed | Low | 2026-12-10 | 2026-12-10 |
| [BG1891](BG1891-gate-py-s-review-currency-carve-out-excuses.md) | gate.py's review-currency carve-out excuses close-owned keys in code fences, list prose and inline fields, and its comment claims a writer that does not exist | Fixed | Low | 2026-12-10 | 2026-12-10 |
| [BG1892](BG1892-adding-a-companion-test-rebuilds-affects-without-its.md) | Adding a companion test rebuilds Affects without its notes, and the carry swap misses a ./changelog.d/<unit>.md entry | Fixed | Low | 2026-12-10 | 2026-12-10 |
| [BG1893](BG1893-find-data-header-files-a-workflow-row-in.md) | `find_data_header` files a workflow row in the wrong table when the status column is aliased through `conventions.status_column` | Fixed | Low | 2026-12-10 | 2026-12-10 |
| [BG1894](BG1894-a-verify-selector-write-guard-test-fails-when.md) | A Verify-selector write-guard test fails when pytest runs from the scripts directory because it passes . as the repository root | Fixed | Low | 2026-12-10 | 2026-12-10 |
| [BG1895](BG1895-reconcile-holds-an-epic-deps-cell-that-differs.md) | reconcile holds an epic Deps cell that differs from the derived value only in spelling, so a cell an older apply wrote dashless warns every run with no repair | Fixed | Low | 2026-12-10 | 2026-12-10 |
| [BG1896](BG1896-verify-ac-s-grep-verb-reads-as-the.md) | `verify_ac`'s grep verb reads -- as the pattern and an unknown flag such as -n as the pattern, so a criterion can pass by matching the flag text | Fixed | Low | 2026-12-10 | 2026-12-10 |
| [BG1897](BG1897-check-links-help-page-pass-skips-titled-and.md) | `check_links`' help-page pass skips titled and reference-style links and does not read help subdirectories | Fixed | Low | 2026-12-10 | 2026-12-10 |
| [BG1898](BG1898-reference-config-repo-writes-and-help-status-md.md) | reference-config, `repo_writes` and help/status.md name readers and commands their code does not | Fixed | Low | 2026-12-10 | 2026-12-10 |
| [BG1899](BG1899-four-run-a-fixes-leave-surviving-mutants-brief.md) | Four Run A fixes leave surviving mutants: `brief_line` fields, footprint agreement, the signer check and a borrowed criterion expression | Fixed | Low | 2026-12-10 | 2026-12-10 |
| [BG1900](BG1900-the-push-gate-is-red-on-main-the.md) | The push gate is red on main: the BG1319 repair's `harness_billing` mark is not in the evidence annex, and BG0984 added a bare report read | Fixed | High | 2026-12-10 | 2026-12-10 |
| [BG1901](BG1901-sprint-report-usd-harness-rule-holds-the-harness.md) | `sprint_report`: usd['`harness_rule`'] holds the harness-billing mark while the `harness_rule` parameter beside it is the older wording rule, and the BG1319 changelog omits that a mixed-harness run keeps the old pricing | Fixed | Low | 2026-12-11 | 2026-12-11 |
| [BG1902](BG1902-sprint-report-stamp-harness-the-legacy-baseline-the.md) | `sprint_report` `_stamp_harness`: the legacy baseline, the countless-stamp filter and the page's windowed stamps are unpinned (three surviving mutants) | Fixed | Low | 2026-12-11 | 2026-12-11 |
| [BG1903](BG1903-test-lean-docs-v65-is-red-on-main.md) | `test_lean_docs_v65` is red on main: its 6.4 project fixture now carries personas.standard: block, because BG1671 seeds it from the config template | Open | High | 2026-12-11 | 2026-12-11 |
| [BG1904](BG1904-the-token-meter-reads-a-frozen-transcript-from.md) | The token meter reads a frozen transcript from the repository's own project folder when the run is driven from a session started elsewhere, so every run's spend reads zero with no warning | Fixed | High | 2026-12-11 | 2026-12-11 |
| [BG1905](BG1905-bg1884-did-not-converge-in-review-round-2.md) | BG1884 did not converge in review: round 2 REJECT findings | Open | Low | 2026-12-11 | 2026-12-11 |
| [BG1906](BG1906-test-status-brief-py-defines-a-test-class.md) | `test_status_brief.py` defines a test class after its main guard, so main is red on the repo-hygiene guard check | Fixed | High | 2026-12-11 | 2026-12-11 |
| [BG1907](BG1907-run-state-py-hand-rolls-the-utc-stamp.md) | `run_state.py` hand-rolls the UTC stamp pattern, so main is red on the one-stamp-reader telemetry check | Fixed | High | 2026-12-11 | 2026-12-11 |
| [BG1908](BG1908-init-py-reads-a-config-key-the-census.md) | init.py reads a config key the census cannot resolve, so main is red on the config-keys-read check | Fixed | High | 2026-12-11 | 2026-12-11 |
| [BG1909](BG1909-the-trd-storage-table-does-not-list-the.md) | The TRD storage table does not list the spend-corrections ledger, so main is red on the committed-records check | Fixed | High | 2026-12-11 | 2026-12-11 |
| [BG1910](BG1910-bg1885-did-not-converge-in-review-round-2.md) | BG1885 did not converge in review: round 2 REJECT findings | Open | Low | 2026-12-11 | 2026-12-11 |
| [BG1911](BG1911-test-stamp-harness-branches-py-binds-another-module.md) | `test_stamp_harness_branches.py` binds another module's test class, so main is red on the double-run check | Fixed | High | 2026-12-11 | 2026-12-11 |

## Archived Releases

- **v6.6.0** (BG0944-BG1814, 822 archived) -> sdlc-studio/bugs/archive/v6.6.0/bug.md
- **v6.1** (BG0659-BG0943, 283 archived) -> sdlc-studio/bugs/archive/v6.1/bug.md
- **v5.1.0** (BG0350-BG0663, 181 archived) -> sdlc-studio/bugs/archive/v5.1.0/bug.md
- **v5.0.0** (BG0302-BG0498, 178 archived) -> sdlc-studio/bugs/archive/v5.0.0/bug.md
- **v3.4.0** (BG0001-BG0052, 52 archived) -> sdlc-studio/bugs/archive/v3.4.0/bug.md
