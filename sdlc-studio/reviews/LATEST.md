<!-- close-status:begin -->
> **RUN-01M8SNP2 closed, awaiting signature (goal verdict: partial).** 16 unit(s) in the batch. **The run signature is OWED and is the operator's** - `sprint sign` seals the batch in one signature.
> Stamped by `sprint close` - edit the prose below, not this block.
<!-- close-status:end -->

**RUN-01M8P5VR, run twenty-nine, is SIGNED (2026-12-01).** It built v6.5.1, the fast follow to
6.5.0. It delivered 18 units and 54 points, all Done or Fixed on independent approvals, for
$307.63 ($5.70 a point, 1.94M priced tokens a point) against run 28's $6.75. It cut v6.5.1
(US1360, e854569ca, repaired in 8264e4734) with 49 open bugs, all Low, which meets D0560's bar.
The orchestrator signed over RPT0048 as the operator's delegate under D0661.

> Goal: "v6.5.1 is ready to tag and cuts what users pay per point, measured by a meter that
> counts every agent." Judged **achieved**.

## What landed

- **Review back at v6.4's level by default** (D0670, CR0759):
  - a [gap]-only APPROVE moves the unit with its gaps owed, and the gap hold is opt-in (US1363);
  - a brief replays the author's mutants only when `review.mutant_replay` is on (US1365);
  - this repository reviews at the shipped level, with a second seat only for `gate.py` and
    `.githooks` (US1364, D0672).
- **What a review blocks** (RFC0070):
  - the [gap] tag (US1354);
  - the seat cards (US1356);
  - the gap hold, now opt-in (US1355);
  - the light re-review of a repair (US1357);
  - the second seat at round one only (US1358);
  - the review-spend report (US1359).
- **Builders keep their prompt cache for an hour** (US1361, RFC0069).
- **The meter counts Workflow agents** (BG1795) and prices every current model (BG1796).
- **An irreversible action waits on its own** while the rest of the run continues (US1362,
  CR0758; D0675 supersedes D0290).
- **Bugs fixed in their own unit:**
  - the approach note the harness removed (BG1797);
  - a double transcript return (BG1786);
  - the frozen-notes test in a copy without the tag (BG1798);
  - a second release record naming every earlier report (BG1800).

## What is owed

- **Nothing for the release itself: v6.5.1 is tagged and published** (2026-12-01, on e74c5939c,
  under D0661):
  - `gate.py --release` was green and recorded there;
  - CI was green and `tag-check` passed;
  - the release boundary was rehearsed green, then passed again on the tag push;
  - the release workflow (run 46626900482) published the tar.gz and zip, each sha256-checked
    after download;
  - the installed copy is forward-ported and in sync.

  The site deploy belongs to the other session (D0662).
- **Handed over, none stop-ship:** BG1799 (Low, the weekly corpus-verify timeout) and CR0760
  (High, land and brief refusals that each cost an orchestrator turn). The [gap]s owed on
  US1360, US1363, US1364, US1365, BG1786, BG1798 and BG1800 are listed in RETRO0162.
- **Next: v6.6, back to $3 a point** (D0666). Start with fewer orchestrator turns: this run's
  orchestrator spent 26% of the cost at 244k of context a call. Take CR0760's refusals as the
  first evidence.
- **The 49 open Lows** are triaged to v6.6 and listed by id on `docs/known-issues.md`.

## Learned the hard way

- A builder's rehearsal runs the modules `gate.py --suite-decision --staged` selects. The cut's
  rehearsal ran only the modules its builder named, and the land was refused on
  `test_harness_neutral_docs.py`.
- When a light re-review answers a full REJECT, commit the REJECT's row before the APPROVE. The
  pre-commit conformance lane counts the re-review only once that row is in history, so drive's
  combined paperwork commit is refused (US1360, 5161ffebd; CR0760).
- Accept every Medium before the cut writes its known-issues page. It discloses what is open at
  the moment it runs.
- Never tell a builder to use bare `git stash`: every worktree shares the stash stack.
- Heed `file_finding.py`'s space-before-punctuation warning. A filed step text turned the push
  gate red through `test_shell_hazard_rate.py`.
- Don't land while the push gate holds the gate host: the commit hooks stop at 1800 s.
- A retro edit after the close changes the tree the sign binds, so close again before signing.
