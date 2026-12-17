<!--
Load when: /sdlc-studio start or /sdlc-studio start help
Dependencies: SKILL.md (always loaded first)
Related: status.md, hint.md, lessons.md, reconcile.md
-->

# /sdlc-studio start - Session-Start Digest

## You can just ask

| Just say... | Runs |
| --- | --- |
| "What is owed?" | `/sdlc-studio start` |
| "Catch me up" | `/sdlc-studio start` |

> **Deterministic helper.** Run `python3 "$CLAUDE_SKILL_DIR/scripts/status.py" start` and relay
> the printed text as it stands. It applies no drift fix, writes no lessons
> ranking and changes no tracked file; its one write is `sdlc-studio/.local/start-last-run.json` (session id and
> UTC time, untracked), so running it twice prints the same digest.

One digest, each part under its own heading and in this order:

| Heading | Source |
| --- | --- |
| Owed | the `## What is owed` section of `sdlc-studio/reviews/LATEST.md`, as written |
| Dashboard | the text `status.py dashboard` prints |
| Hint | the line `status.py hint` prints first |
| Recalled lessons | the top five live lessons `lessons.py rank --dry-run --limit 5` orders |
| Doctrine | a pointer to `reference-doctrine.md` in the skill |
| Drift | the item count `reconcile.py detect` reports |

A missing source is named, never left out: `no review digest at sdlc-studio/reviews/LATEST.md`.
A detect that fails prints `drift unreadable` with the reason, never 0. The command exits 0
either way.
