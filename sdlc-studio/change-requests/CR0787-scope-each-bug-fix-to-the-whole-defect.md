# CR-0787: Scope each bug fix to the whole defect and stop sweeps re-raising their own follow-ups

> **Status:** Complete
> **Decomposed-into:** EP0409
> **Created:** 2026-12-14
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Priority:** Medium
> **Type:** Feature

## Summary

Operator request (14/12/2026 08:20 UK): fix bugs without constantly re-raising them, and without gold plating. A trace of the 81 follow-ups the last three sweeps filed (batches of 35, 13 and 11 open findings) found about 50 were gaps in the sweep's own recent fixes, about 28 were older defects a reviewer spotted next to the code being fixed, and about 3 were true regressions plus 2 regression side items. Examples: BG1967 (BG1956 enforced the D0718 reopen rule for Done to Ready only, leaving Done to Draft, Planned, In Progress and Review open), BG1969 (BG1954 refused placeholder steps and fix on `artifact.py new` but not on `batch` or triage), and BG1970 (the BG1891 carve-out reader still excuses code after a list item's heading or a cross-container fence close). The re-raising comes from fixes drawn too narrowly, not from reviewers being too strict.

Proposed change:

1. Tighten each fix. Before building, a bug names every code path and entry point the defect reaches (for example `new` and `batch`, every transition out of a status) and its criteria cover all of them. Each criterion is pinned by a test or a recorded mutant kill. Docstrings, help pages and changelog fragments claim only what the code now does.
   A bug's criteria assert the invariant its Impact states, not only the instances the filer saw. BG1969 round 1 shows why: its criteria and test named the `{{steps}}` and `{{fix}}` tokens while its Impact said bulk-minted bugs fail validate, so a third placeholder, `{{symptom}}`, passed every criterion and the review rejected the unit; the criterion should have read "validate reports no placeholder on any minted bug".
2. Cap scope against gold plating. An older defect a reviewer finds beside a unit is filed to the backlog by severity and neither joins nor blocks the current unit or sweep. Only Medium or higher blocks a release.
3. Stop rule. A sweep closes once its own units pass review. New Low follow-ups wait for the next planned sweep rather than starting one at once; Medium and higher follow-ups go to the next run.
4. Measure. Each finding records its origin on filing (regression, gap in a recent fix, or pre-existing, with the unit or rough date) so the trend is visible; bug files carry no origin field today.
5. Shipped examples run. Every example command in SKILL.md, help/*.md and the shipped templates is extracted and run against the real tool in a scratch workspace (with `--dry-run` where the command offers one), and the check fails when one is refused or errors; an allow-list names examples that are deliberately illustrative or need an external service. It extends `command_audit.py`, whose `--check-tools` already proves each documented script's `--help` runs and whose `argparse_dests` already reads each script's flags, rather than adding a second checker. BG1969 round 2 is the case: making a bug's summary required left SKILL.md and help/bug.md teaching a command the tool refused, and only a reviewer found it.

Requirements it interacts with (engagement floor):

- The review rule that a review judges the unit's own diff: item 2 makes the routing of adjacent pre-existing findings explicit and consistent with it.
- The reviewer's [pre-existing] finding inside the unit's acceptance wording, which RETRO0172 says is filed at once: item 2 keeps filing it but stops it joining the current unit.
- The release bar (`tools/known_issues.py bar`, v6.5 bar: no open Critical, High or Medium at a tag): unchanged; item 2 restates it as the only blocking rule.
- The review cap and carry rules (critic.py round cap, D0713): unchanged; a capped unit still carries as today.
- `file_finding.py` and the bug template: item 4 adds an origin field, and item 1 adds a reach (paths covered) section to the bug template and its validation.
- Sprint close and the goal panel: item 3 adds no new gate; it changes which follow-ups a close leaves for the next planned run.

## Acceptance Criteria

_None yet: add them here, or on the stories `refine` decomposes this into._

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-14 | sdlc-studio | Created via `new` (deterministic) |
| 2026-12-14 | Claude (orchestrator) | Item 1 adds: a bug's criteria assert the invariant its Impact states (BG1969 round 1), at the operator's request |
| 2026-12-14 | Claude (orchestrator) | Item 5 adds: every shipped example command runs against the real tool, extending `command_audit.py` (BG1969 round 2), at the operator's request |
