# RETRO-0188: v6.8.0 is cut: every upgrading project gets the v6.8 fixes, notes and known issues

> **Date:** 2026-12-23
> **Run:** RUN-01MAGDKE
> **Batch:** US1485, BG2146, BG2157, BG2179, BG2180, BG2181, BG2182, BG2184, BG2185, BG2186, BG2187, BG2188

## Keep

- Asking the reviewer of the release notes to run the old version and the new one side by side. That is how the false "No breaking change" was found: a story stamped `external (github #12)` ran its shell checks on 6.7.0 and does not on 6.8.0.
- An independent review for each small fix, however small. Four of eleven one-point fixes were sent back in round 1 (BG2180, BG2182, BG2185, BG2187), each for a case its own tests did not hold.
- Holding what the notes promise in a test, and planting a fault for each promise. A surviving fault showed that the first test never read the plugin manifests.

## Stop

- Writing "No breaking change" from the list of what was meant to change. Read every entry of the changelog section for what an upgrading project would see, and only then write the sentence.
- Re-landing a lane with a merge that prefers its own side (`-X theirs`) once code has landed under it. It dropped a test of BG2180's without a word; the commit gate's stamp lane caught it.

## Try

- Before the notes go to review, run the commands of the upgrade section in a project left at the previous version, and list each one that now stops.
- [LC-068] Name in the cut story every page that makes a promise to an upgrading project, and pin the sentence itself on each, so that a correction to one is made to all.

## What this run's record covers

- **The five-leg review.** RV0034 stands for this release, and it predates the eleven small fixes of this run. Each of those fixes had its own independent review, as did the cut, and the release gate runs on the exact commit to be tagged.
- **The two bug counts.** RPT0073 was signed before BG2179 to BG2183 were filed. They came from BG2176's last review and other approvals of the run before this one. BG2184 to BG2189 came from this run's own reviews. The count here therefore differs from RPT0073's, and both are right for their dates.

## Cost

- **Scope:** twelve units, 14 points: the cut (3) and eleven one-point fixes. The dollar figure is in this run's report.
- **Cause:** the fixes cost far more than their points, since each had its own planted faults, its own independent review and a commit gate of 7 to 20 minutes, and four went to a second round. The cut needed two rounds.

## Known issues carried

| id | ruling | ruled by | date |
| --- | --- | --- | --- |
| BG2133 | not-stop-ship | Claude (orchestrator) | 2026-12-23 |
| BG2152 | not-stop-ship | Claude (orchestrator) | 2026-12-23 |
| BG2153 | not-stop-ship | Claude (orchestrator) | 2026-12-23 |
| BG2155 | not-stop-ship | Claude (orchestrator) | 2026-12-23 |
| BG2166 | not-stop-ship | Claude (orchestrator) | 2026-12-23 |
| BG2167 | not-stop-ship | Claude (orchestrator) | 2026-12-23 |
| BG2175 | not-stop-ship | Claude (orchestrator) | 2026-12-23 |
| BG2183 | not-stop-ship | Claude (orchestrator) | 2026-12-23 |
| BG2189 | not-stop-ship | Claude (orchestrator) | 2026-12-23 |
| LC-068 | deferred | Claude (orchestrator) | 2026-12-23 |
