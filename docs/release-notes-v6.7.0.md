# SDLC Studio v6.7.0

**SDLC Studio 6.7.0 is the current release: one command starts a session, a run's cost is
judged in US dollars, and the bug sweep leaves no open finding above Low.** An upgrading project
gets `/sdlc-studio start`, a blast-radius note in every lane and review brief, a dollar spend
ceiling beside the token one, a route for each non-blocking gap a story review finds, and the
fixes of four bug-sweep and feature runs. One config key is retired: `cost.baseline_per_point`.

Every entry is in [the CHANGELOG's 6.7.0 section](../CHANGELOG.md#670---2026-12-17). From 6.6.3,
the "Upgrading from 6.6.3" section below is the whole path; from an earlier release, start with
[the existing-users page](existing-users.md).

## Why this release

The 6.6.3 cut left 49 Low findings for the next planned sweep. Four signed runs since then worked
that backlog down and shipped the 6.7 features: RUN-01M9Y2N9 (RPT0064) swept the bugs, RUN-01M9ZQN0
(RPT0065) delivered the session-start digest, the lane brief changes and the dollar cost work,
RUN-01MA0PHX (RPT0066) brought the open bugs to 14, all Low, at its close, and RUN-01MA245S
(RPT0067) fixed the one Medium the release review then found, making the blast-radius note say
when its repo map is stale, and brought the specifications and help pages into line with the v6.7
commands. Findings filed by that review and since leave 19 open at the cut, all Low (below). The release record also lists RPT0062, the report of the 6.6.3
cut run, and RPT0063, the report of RUN-01M9WXY2 (BG2035's evidence-pack fix): both were signed
after the 6.6.3 cut was written.

## What changes for an upgrading project

- **One command starts a session (US1453, US1454, US1455).** `status.py start` (`/sdlc-studio start`)
  prints one digest: the owed items from `sdlc-studio/reviews/LATEST.md`, the dashboard, the hint
  line, the top five live lessons, a pointer to `reference-doctrine.md` and the drift count
  `reconcile.py detect` reports. A missing source is named as absent, never counted as 0. It is
  read-only apart from recording its last run in `sdlc-studio/.local/start-last-run.json`, and
  until it has run in a session, `status.py dashboard` names it under NEXT STEPS. The
  agent-instructions template's start-here list is now that one step.
- **The dashboard has its own command (US1449, US1450, US1451, US1452).** `status.py dashboard` prints the
  Visual Dashboard from the same census `status.py pillars --format json` returns, and
  `status.py dashboard --brief` prints the one-line summary `status.py --brief` prints.
- **Every lane and review brief opens with the sprint goal and carries the blast radius (US1457,
  US1458, BG2090).** `repo_map.py blast --unit <id>` prints a unit's callers, entry points,
  shipped docs and pinning tests as `path:line`, held to 300 tokens, and says when the repo map
  is older than the tree. The first line of `sprint lane brief` and of `critic.py brief` is
  `Sprint goal: <goal>`.
- **A builder can stop and ask (US1459, US1460).** A builder that finds a sibling of its unit's defect
  class outside the unit's Affects, without which a criterion would be false, returns QUESTION and
  writes `.sdlc-hand-in/<unit>-question.md`; `sprint lane land` holds the unit, with exit 2, until
  the question is answered. Builders and reviewers hand back in at most three lines, with the
  detail in a file (US1456).
- **Cost is judged in US dollars (US1396, US1397, US1398, US1399, US1462).** The run report
  leads its cost with dollars and dollars per point; `sprint close` judges the run's dollars per
  point against the median of the earlier signed runs' pages and says UNMEASURED with fewer than
  three; `sprint plan` prints its budget in dollars. A new dollar spend ceiling,
  `--appetite-spend-usd N` on `sprint plan` or `loop_guard.py budget`, or config
  `appetite.spend_usd`, is judged by the breaker, which warns at 75 and 95 per cent and stops at
  the ceiling. A model the price table does not price leaves spend unjudged and says why, never
  $0. The token appetite (`appetite.spend`) is judged as before and now names its unit as weighted
  input-equivalent tokens, not dollars.
- **A story review routes each non-blocking gap (US1463).** Every story review seat's brief
  carries a `--- GAP ROUTE ---` section: repair a `[gap]` inside the unit's own criteria in-round,
  record any other once on the verdict row, file a bug only for a defect a user would hit, and
  cite an open bug that already records it as `[pre-existing]`. The run report's Review yield
  states the bugs filed per judged unit and the gaps left recorded (US1464).
- **The evidence pack groups changes by risk class (US1251, US1252).** The release evidence pack
  lists its changes under high, then elevated, then standard, and the evidence annex describes
  the pack's headings.

## What else changed

- **The bug sweep.** The four runs fixed the review-currency carve-out reader in `gate.py`
  against a further set of CommonMark shapes (among them BG1971, BG1989, BG2000, BG2056, BG2057
  and BG2081),
  `critic.py record`'s reading of trailing origin tags, the close's dry run, the per-verifier
  ceiling of the release gate and of `sprint lane land` (900 s, from 300 s), the triage scaffold check for v3 ids, and the run report's and
  `sprint cost --anatomy`'s dollar figures. Each fix is one line in the CHANGELOG's Fixed list.
- **The specifications and help pages match the v6.7 commands (BG2091, BG2092).** The PRD, TRD
  and TSD, and the sprint, status, repo-map and start help pages, describe the commands as they
  ship.

## Upgrading from 6.6.3

Reinstall, then carry each project across:

```bash
curl -fsSL https://raw.githubusercontent.com/DarrenBenson/sdlc-studio/main/install.sh | bash
python3 "$CLAUDE_SKILL_DIR/scripts/migrate.py"            # dry run: lists what it would change, writes nothing
python3 "$CLAUDE_SKILL_DIR/scripts/migrate.py" --apply    # restamps sdlc-studio/.version and removes cost.baseline_per_point
```

**Breaking: `cost.baseline_per_point` is retired (BG2074).** No code read it: the close compares
the run's dollars per point with the median of earlier signed runs' pages and reads UNMEASURED
under three. A `.config.yaml` that still sets it is reported by `migrate`, and `migrate --apply`
removes it.

**New config key: `appetite.spend_usd`.** It sets a run's spend ceiling in US dollars; leave it
unset and the run has no dollar ceiling. `sprint plan --appetite-spend-usd N` stamps the ceiling
on the run, and a stamped ceiling, even an explicit 0 (unbounded), is not overridden by the
config. A re-plan over an open run is refused if it would raise the dollar ceiling, as it is for
tokens. No other config key is added or retired.

**Run `/sdlc-studio start` at the start of each session.** Re-render your agent-instructions file
from the template if you want its start-here list to name the one step.

**A builder that returns QUESTION holds its unit.** Answer the question file before `sprint lane
land` will land it.

## Known issues

Every open finding this release ships is listed by id on [the disclosure page](known-issues.md),
which `tools/known_issues.py write` generates from the bug corpus at the cut, together with the
count below, so the two cannot disagree. None is Medium or above.

**v6.7.0 discloses 19 open defects: 0 Medium, 19 Low.**

## Sources

Unit ids behind each passage, in this repository.

| Passage | Ids |
| --- | --- |
| Why this release | EP0416, RPT0062, RPT0063, RPT0064, RPT0065, RPT0066, RPT0067 |
| Session start and dashboard | US1449, US1450, US1451, US1452, US1453, US1454, US1455 |
| Goal and blast radius in briefs | US1457, US1458, BG2090 |
| QUESTION and the short hand-back | US1456, US1459, US1460 |
| Cost in US dollars | US1396, US1397, US1398, US1399, US1462 |
| Gap route and Review yield | US1463, US1464 |
| Evidence pack | US1251, US1252 |
| The retired key | BG2074 |
| Bug sweep | BG1971, BG1989, BG1998, BG2000, BG2056, BG2057, BG2081 |
| Specifications and help pages | BG2091, BG2092 |
