# RETRO-0183: v6.8 run 1: every open bug fixed

> **Date:** 2026-12-20
> **Run:** RUN-01MA5K5R
> **Batch:** BG2082, BG2087, BG1989, BG2000, BG2049, BG2057, BG2080, BG2081, BG2083, BG2084, BG2085, BG2095, BG2096, BG2086, BG2094, BG2098, BG2089, BG2088, BG2097, BG2099

## Keep

- Fixing the shared cause first: BG2082's commonmark reader landed before the six bugs it explained, and each of those then closed against it on two independent seats, without a diff of its own.
- Independent reviewers who execute their findings: every REJECT this run (BG2082, BG2083, BG2084, BG2085, BG2087, BG2094, BG2095) named a reproduction, and every repair was judged against it.

## Stop

- Running three builders and a land at once on a 15 GB host: the container was killed twice (exit 137) under a load average of 93, and two hand-ins had to be recovered by hand from their worktrees.
- Writing briefs whose Affects misses the tests a behaviour change touches: five lands (BG2082, BG2084, BG2094, BG2095, BG2096) were refused or widened by hand because an older test pinned the old behaviour outside Affects.

## Try

- Cap concurrent lane work by host memory, not by unit count: one land at a time, and at most two agents beside it, on this host.
- Have `sprint plan` widen a bug's Affects to the test modules that import or pin the files it names, so a behaviour change does not first meet its old tests at the land.
- Keep a reviewer's scratch files in a private directory: two reviewers overwrote each other's mutant files in the shared scratchpad.

## Known issues carried

| id | ruling | ruled by | date |
| --- | --- | --- | --- |
| BG2087 | deferred | Claude (orchestrator) | 2026-12-20 |
| BG2100 | not-stop-ship | Claude (orchestrator) | 2026-12-20 |
