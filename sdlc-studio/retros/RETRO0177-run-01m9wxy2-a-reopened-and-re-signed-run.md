# RETRO-0177: RUN-01M9WXY2: a reopened and re-signed run ships in the evidence pack

> **Date:** 2026-12-15
> **Run:** RUN-01M9WXY2
> **Batch:** BG2035

## Keep

- Running the release's own evidence pack before the push rather than after the tag. It refused RPT0061 because CR0787's run had been reopened and signed again, which no test had covered, and the defect was fixed in a one-unit run before anything was pushed.
- An adversarial review of a change to an integrity check. The qa seat built histories that try to slip a rewritten signature past the seal, found the round-one rule wrong for the usual order (re-close committed before the re-signing) and pinned it in round two.

## Stop

- Stop testing a reopen route only on the shape the motivating case happened to have. RPT0061's reopen and re-signing shared one commit, so round one passed the real repository while the common shape, a re-close committed before the signature, still failed.

## Try

- [new: a supported state change is tested through every consumer] When a command such as `sprint.py reopen` changes a record another tool verifies, the change ships with a test in that verifying tool for each commit order the command allows. BG2035 shipped without one and its first fix failed the most common order.

## Cost

- One unit, two delivery rounds: the round-one fix sealed at the first commit carrying the reopen, the repair seals at the first signature after it. Two `_seal` mutants that differ only on a history whose reopen count falls survive, recorded as a review gap.

## Known issues carried

| id | ruling | ruled by | date |
| --- | --- | --- | --- |
