# The sprint toolchain, by step

`reference-scripts.md` is the catalogue: it is ordered by script and answers "what does X do".
Nobody planning a sprint has that question. The question at each step is **"what is the next
thing, and which command performs it"** - and answering that from memory is where hand-rolling
comes from. Every entry below therefore names the step, the one command, and **the hand-rolled
shape it replaces**, so the entry is findable from the wrong instinct as well as the right one.

Read this at plan time. `sprint plan` prints it.

## 0. A small change, outside a run

A fix that fits one production file needs no run. The rows run in order; `reference-sprint.md`
(`#small-change`) says what the path keeps, what it skips and what rules a change out.

| Do | Command | Instead of |
| --- | --- | --- |
| File the bug (a story: `artifact.py new`) | `file_finding.py file --fields-file <doc>` | writing the bug file by hand |
| Triage a bug filed at `inbox`, as a schema 3 project files it: `start` refuses it untriaged | `transition.py set <id> Open --triaged-by "<name>; <human, persona or agent>; <version>" --triage-severity <severity>` | editing the Status line, or triaging your own finding |
| Ask whether it fits the path | `small_change.py check --unit <id>` | judging the size by eye |
| Take the path and record the base commit | `small_change.py start --unit <id>` | noting `git rev-parse HEAD` yourself |
| Run the criterion before the fix: it must fail | `verify_ac.py run --id <id>` | claiming the test fails without it |
| Run the criterion after the fix: it must pass | `verify_ac.py run --id <id>` | claiming the fix works |
| Show the criterion fails at the base | `verify_ac.py revert-check --unit <id> --base <base>` | reverting the file by hand with `git checkout` |
| Brief an independent reviewer at the derived tier | `critic.py brief --unit <id> --seat <seat>` | writing the review prompt yourself |
| Record the verdict | `critic.py record --unit <id> --from-verdict <verdict> --brief <fingerprint> --tier <tier> --reviewer "<holder> (<role>)" --author "<holder> (<role>)"` | retyping the reviewer's reply |
| Close it: the transition holds the review and the path's limits | `transition.py set <id> <status>` | editing the Status line |

`revert-check` rewrites the unit's production files in the working tree while it runs, then
restores them: edit and commit nothing until it returns.

`<status>` is Fixed for a bug and Done for a story.

## 1. Orient

| Do | Command | Instead of |
| --- | --- | --- |
| Read what the last run left owed | `cat sdlc-studio/reviews/LATEST.md` | guessing from git log |
| Pipeline state and next step | `status.py` | counting artefacts by hand |
| How much is left, in points | `status.py points` | writing a census script on the spot |
| Cross-project lessons | `lessons.py summary` | recalling them after the decision |

## 2. Groom and plan

| Do | Command | Instead of |
| --- | --- | --- |
| Turn a CR/RFC into deliverable units | `refine.py apply --request <id> --breakdown <file>` | hand-creating epics and stories |
| Check a batch is plannable | `sprint.py breakdown --stories Ready --bugs Open` | reading each file for `Affects` and `Points` |
| Ask whether a unit's tests CAN FAIL (opt-in; no gate reads it) | `mutation.py run --story <id> --test "<suite>"` | assuming a test nobody saw red would catch a break |
| Review the sprint goal with the seats | `sprint.py goal-review record --goal ... --seat ...` | asserting the goal is achievable |
| Open the run | `sprint.py plan --worklist <file> --write --sprint-goal ...` | picking units by eye |

## 3. Deliver a unit

| Do | Command | Instead of |
| --- | --- | --- |
| Build a unit | `sprint.py lane brief --units <id>`, handed to a fresh agent; a harness without subagents starts a fresh session per unit from the same brief | building it in the orchestrating context |
| Review a builder's approach | for a unit `review.solution_review` names, once its builder hands back the approach note: `critic.py approach brief --unit <id> --seat <role> --note <path>` (`--seat persona` for the unit's stakeholder persona), handed to a fresh agent of a seat that did not build it; with `review.solution_review.panel` set, `critic.py approach panel --unit <id> --note <path>` names one such brief and one reply file per seat, each to its own agent, then `critic.py approach record --unit <id> --verdict go` (or `--verdict changes --changes <file>`) `--note <path> --reviewer "<holder> (<role>)" --author "<holder> (<role>)"`; the unit's code review then goes to a fresh context that has not read the note | letting the builder write code before its approach is agreed |
| Wait for the builder | its completion notification | polling its output or sleeping |
| Accept its return | `sprint.py lane return --units <id>` | reading the builder's diff or transcript into the orchestrating context |
| Land a builder's staged worktree | `sprint.py lane land --worktree <path> --units <id>`: commits through the hooks, rebases, fast-forwards, removes the worktree, records each self-check and writes each QA brief; it refuses, before anything moves, a unit `review.solution_review` names that has no agreed approach (no approach note in the worktree's hand-in, or no GO recorded against the note as it stands) | committing, rebasing and briefing by hand, or paying the hook's minutes in an agent's context |
| Dispatch the reviewers | `sprint.py lane review --units <id> <id> ...`: reads only, but for cutting again a saved brief older than the project's first outside text, and prints one dispatch for each reviewer. At most three units go to a reviewer, each of at most 3 points, with one brief and one verdict file for each unit. A larger unit is dispatched alone, as is one with no Points, which is named as unsized; each dispatch names every author the reviewer must not be, and a high-risk unit still takes a second independent seat | a reviewer spawned for every unit, or a hand-grouped batch |
| Finish a reviewed unit | `sprint.py lane accept --unit <id> --verdict <file> --reviewer "<holder> (<role>)"`: records the verdict against the brief the reviewer answered (the saved QA brief, or the one a verdict file's `BRIEF:` line names, refusing a line that names none of the unit's), keeping the reviewer's value and giving it the briefed seat's `(<role>)` group, and refusing a value that names no seat the unit was briefed for or that reads as the unit's author; on an APPROVE runs the criteria, moves the unit to Done or Fixed and returns its lane | four hand-run commands, or a script reading the fingerprint and tier out of the brief's footer |
| Repair a refused landing or a REJECT | `sprint.py lane brief --units <id> --repair`: the unit's brief with the landing's refusal from its `commit.log` and the unanswered REJECT's ISSUES and BLOCKING quoted verbatim; it recreates the worktree `lane land` removed, at the same path, on its branch at the landed commit, so the builder that built the unit can be resumed there, and says why when it cannot (no land record, or the path occupied, which is never overwritten); otherwise it is handed to a fresh repair agent. The orchestrator does not edit the code or run its tests in its own context, and a unit with nothing to repair is refused | fixing it in the orchestrating context, or retelling the refusal or the findings to a repair agent |
| Hand over at a wave boundary (every lane of the wave accepted, none in flight) | `sprint.py handoff [--agent <unit>=<agent id>] [--issue <text>]`: writes the run's resume brief to `sdlc-studio/.local/resume-brief.md` | running the next wave, or the close, in the session that built the last one |
| Start the next wave, or the close, in a fresh session | `sprint.py resume`: prints the resume brief and the next action the tree yields now, naming the brief's own stale when the two differ | rebuilding the run's state from a transcript or by hand |

`lane return` runs a unit's criteria where a record says its work is staged, and its report says
where: in the worktree of its `lane run`, the one whose hand-in files name the unit, or the one put
back for its repair where no other unit was built in it; asked from inside the unit's own worktree,
there; otherwise, as after the landing, at the root. Another worktree that stages its files may be
another lane's, so it is named and not used: `--worktree <path>` says it is the unit's.
| Allocate an id | `next_id.py allocate --type <type>` | reading `_index.md` for the highest |
| Create an artefact | `artifact.py new --type <t> --fields-file <doc>` | writing the markdown by hand |
| Run the criteria | `verify_ac.py run --id <id>` | claiming they pass |
| Run a suite | `tools/run-suite.sh all` | `npm test \| tail`, which reports tail's exit code |
| Confirm the suite verdict | `tools/run-suite.sh --check` | trusting a remembered green |
| Mutation-check a guard | `mutation.py run --story <id> --test <cmd>` | a hand-rolled mutate/restore loop |
| Run the self-check's mutants | `mutation.py run --edits EDITS.json --scope <id> --report REPORT.json`, then `critic.py self-check record --unit <id> --author <you> --claims CLAIMS.json --mutants-from REPORT.json`, which keeps the whole list for the brief to replay | applying and restoring each chosen mutant by hand |
| Change status | `transition.py set <id> <status>` | editing the Status line |

## 4. Review a unit

| Do | Command | Instead of |
| --- | --- | --- |
| Brief a seat | `critic.py brief --unit <id> --seat engineering\|product\|qa` | writing the review prompt yourself |
| Resolve a refine or triage panel | `persona_resolve.py panel --ceremony refine\|triage` | choosing seats by judgement |
| Record the verdict | `critic.py record --unit <id> --from-verdict <file> --brief <fingerprint> --tier <tier> --reviewer "<holder> (<role>)" --author "<holder> (<role>)"`, as the brief's footer prints it, reading the file the brief named for the reviewer and naming the seat briefed and the seat `lane brief --seat` recorded as the builder | a verdict left in a transcript or retyped from the reviewer's reply; it records with or without `--brief`, and `critic.py brief` remains the way to brief the seat |
| Answer a REJECT once its findings are fixed | `critic.py brief --unit <id> --seat <seat> --rejoinder`, which quotes the seat's unanswered REJECT from the ledger, then the rejecting reviewer's round 2 through `critic.py record`: an APPROVE answers it, a REJECT at the cap carries the unit to a bug | a hand drop, a ruling or a different reviewer's APPROVE, none of which answers it |
| Find library-only verifiers | `verify_ac.py lane-check` | discovering it in review |

## 5. Close

| Do | Command | Instead of |
| --- | --- | --- |
| See every refusal at once | `sprint.py close --dry-run` | fixing one blocker per attempt |
| Scaffold the retro | `artifact.py new --type retro` | hand-mirroring the template |
| Check the retro is complete | `retro.py validate --id <id>` | reading it over |
| Record estimate versus actual | `retro.py accuracy --id <id> --write` | leaving the cost unmeasured |
| Lift the retro's lessons | `retro.py extract --id <id>` | letting a lesson die in one document |
| Refresh what the next sprint reads | `lessons.py summary` | a digest that no longer matches the log |
| Say where a closed unit's work went | `transition.py annotate --id <id> --field "Closed with findings in"` | leaving the reader to hunt the retro |
| Close (PREPARE) | `sprint.py close --retro <id>` | transitioning units by hand |
| Sign the prepared run (SEAL) | `sprint.py sign --report <RPTxxxx> --principal <who>` | `close --apply-signoff`, which is refused |
| End a run that will not reach its goal | `sprint.py stop --reason <why>` | abandoning it and opening a fresh one |
| Hand over what is left | the signed report's `Known issues handed over`; `sprint.py plan --worklist <RPTxxxx>` plans it | prose about what is left |
| Discharge the close-owed ledger | `gate.py --require-retro <id>` | an advisory nobody clears |
| Re-baseline what a retro accounts for | `close_owed.py baseline --note <why>` | a ledger that never returns to zero |
| Take the backlog census | `status.py points` | counting artefacts by hand |
| Mirror to the installed copy | `bash tools/forward-port.sh --yes` | `install.sh`, which clobbers the tree |

## 6. Release

| Do | Command | Instead of |
| --- | --- | --- |
| Compose the changelog section | `release_cut.py changelog-cut --version <v>` | hand-merging fragments |
| Stamp the commit the gate passed on | `release_cut.py record-green --commit <sha>` | tagging on a green nobody recorded |
| Refuse a tag the gate never covered | `release_cut.py tag-check --commit <sha>` | tagging on memory |
| Publish the release and its artefacts | your project's release automation, triggered by the tag | a hand-uploaded artefact, which is the step that gets skipped |

Make the publish step something the tag triggers, not a line somebody runs. Where a project offers
a verified install, the checksum a user verifies against is published by that step, so a release
that skips it leaves the documented verification broken while everything else looks fine. Two
releases shipped that way here before it was automated - one with no artefacts attached, one with
no release entry at all - and both were somebody meaning to and not doing it. The second case is
the quieter one: `skill-update` asks the forge for the LATEST RELEASE, so until the release entry
exists, every installed copy still reports the previous version and prompts nobody to upgrade. A
tag without a release is, to the update mechanism, unreleased.

## In-flight: changing a run that is already open

| Do | Command | Instead of |
| --- | --- | --- |
| Trade units | `sprint.py batch swap --out <ids> --in <ids> --reason <why>` | a drop that happens to sit beside an add |
| Pull a unit from the batch | `sprint.py batch drop <id> --reason <why>` | `Deferred`, which leaves it gated |
| Add an epic's stories as one priced set | `sprint.py batch add-epic --epic <id> --status Ready` | adding them one at a time |
| Raise the ceiling on the record | `sprint.py appetite resize --units <n> --reason <why>` | overrunning silently |

Review each unit as it lands, not at the close, and record its verdict with `critic.py record`.
A unit reviewed where it was built makes a finding delivery work in the batch that caused it; the same finding found at the close is close
overhead, and by then the repair means reopening work believed finished.

## When a command is missing

If a step here has no command, that is a finding, not an invitation to hand-roll it. File it
(`file_finding.py file --type cr --fields-file <doc>`) and say what you had to do instead.
