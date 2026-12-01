<!-- close-status:begin -->
> **RUN-01M8P5VR closed, awaiting signature (goal verdict: achieved).** 18 unit(s) in the batch. **The run signature is OWED and is the operator's** - `sprint sign` seals the batch in one signature.
> Stamped by `sprint close` - edit the prose below, not this block.
<!-- close-status:end -->

**RUN-01M8B7DJ, run twenty-eight, is SIGNED (2026-11-28).** It is the last of the thirteen runs
that built 6.5 (sixteen to twenty-eight): 33 units and 101 points, all Done or Fixed on
independent approvals, for $681.72 ($6.75 a point) against a $616.02 forecast. It cut v6.5.0
(US1330, f2440fd9b) with 48 open bugs, all Low, which meets D0560's bar of fewer than 50 and
none at Medium or above. The orchestrator signed over RPT0047 as the operator's delegate under
D0545.

> Goal: "v6.5.0 is ready to tag with spend limits, delegated-signature evidence and a
> person-owned PRD, its pages matching the code." Judged **achieved**.

## What landed

- **The v6.5.0 cut** (US1330): versions, the CHANGELOG section, install pins and the specs'
  baseline, with the notes, help pages and PRD, TRD and TSD describing the widened release
  (US1341, US1342, US1343).
- **The solution review** (EP0385, US1344 to US1348): a unit of 3 points or more writes an
  approach note that its panel judges before any code, and `lane land` refuses one without an
  agreed approach.
- **One persona per agent** (EP0386, US1349 to US1353, D0648): a brief carries one identity,
  each panel seat records its own rounds, and every seat's spend counts against the unit.
- **Spend limits and effort** (US1332, US1333, US1336): a run stops on spend as well as minutes
  and units, the plan stamps the spend appetite, and effort can be set per kind of unit.
- **Cache spend** (US1334, US1335, US1337, US1338): each role's cache-read share is set against
  its last five signed runs, a fall of more than 10 points needs a retro cause, and cache writes
  split into growth and re-writes.
- **Release records and delegation** (US1233 to US1235, US1294, US1295): the cut writes a
  committed record of each release, change failure rate is derived from those records, and a
  delegated signature names its decision.
- **The person owns the PRD and the PVD** (US1339, US1340).
- **Bugs fixed in their own unit:** BG1764, BG1765, BG1768, BG1772 and BG1773 in the batch, and
  BG1777 to BG1785 and BG1788, filed and fixed during the run. BG1789 (the evidence pack's
  Verify-line code span), BG1790 (a nested rehearsal run that timed out and turned CI red),
  BG1791 (the release boundary's module-alone lane handed the noise gate's pytest plugin to the
  modules it runs under unittest, and refused the tag push), BG1792 (two watchdog tests killed
  the lane before its watchdog was armed) and BG1794 (a provenance test read a decoy's two-letter
  id out of a random temporary path and turned CI red) were filed and fixed after the sign,
  before the tag, as BG1506 was for 6.4.0.

## What is owed

- **Nothing for the release itself: v6.5.0 is tagged and published** (2026-11-29, on 288f0820f,
  under D0639). `gate.py --release` was green and recorded, CI was green and `tag-check` passed
  there. The tag push's release boundary was green, and the release workflow published the tar.gz
  and zip with their checksums. The site deploy is the operator's.
- **Handed over, none stop-ship:** BG1786 and BG1787 (Low). CR0758 joins v6.5.1 as US1362
  (D0664), and RFC0069 is Accepted (D0663).
- **Next: the v6.5.1 fast follow, in a fresh session** (D0658 to D0666). EP0387 holds eleven
  units and 34 points: US1354 to US1359, US1361, US1362, BG1795, BG1796 and the cut US1360,
  planned with `sprint plan --worklist` in four waves. They build RFC0070's options A, C and D
  (D0659), the builder's one-hour prompt cache (D0663), the irreversible-action change (D0664)
  and the meter and price-table fixes (D0660). The orchestrator plans, builds, signs with
  `sprint sign --delegated --decision D0661` and tags v6.5.1 once D0639's readiness holds, never
  with `--no-verify`. Expected cost: $5.20 to $5.90 a point, against run 28's $6.75 (D0665).
- **Then v6.6, back to $3 a point** (D0666): fewer orchestrator turns first, starting from why
  CR0672's `sprint drive` went unused, with regressions caught per 100 units no lower than in
  runs 21 to 26.
- **The 49 open Lows** are triaged to v6.6 and listed by id on `docs/known-issues.md`: the 48
  at the cut and BG1793, the watchdog-arming window BG1792's review found in `lib/lanes.py`.

## Learned the hard way

- The release cut folds its own fragment, so its commit carries `Changelog: none - <why>` from
  the start (LC-037); once `changelog.d/` is gone the fragment check is off (BG1787).
- Rehearse a cut through the gate host (LC-036): it judges the staged tree as a commit of its
  own, and a test that reads git history sees that commit.
- A `test-census-subject` header naming CHANGELOG.md made a CHANGELOG-only commit select tests,
  and the push boundary refused it on US0220's skip test (BG1788).
- Lint a generated release page before its commit: the 6.5.0 evidence pack nested a Verify
  line's own code span inside its wrapper, and tag-check refuses a hand-edited pack (BG1789).
- The tag push runs a third gate, the release boundary (the full suite and every module alone
  under unittest), which neither the push gate nor `gate.py --release` runs. Rehearse it on the
  candidate before the tag with `bash tools/remote-gate.sh push --commit <sha> --boundary
  release`. Its first run refused v6.5.0 on BG1791, the cause BG1514 had read as load at 6.4.0.
- A shell Verify line that runs this suite's pytest ran its test a second time, nested, inside
  the release-verify check, and a 100-second rehearsal timed out there on a loaded CI runner
  (BG1790). The check now asks such a line only whether it still selects a test.
- A test that asserts a short id is absent from output that prints a temporary path fails at
  random when the path happens to contain it (BG1794, CI run 46224468480). Assert on the words
  that would name it. `gate.py --red-run` files the bug itself only when the failed test is given
  as a path node id.
- Commit a close's paperwork before closing again, since the close refuses an uncommitted change
  to a file a batch unit declares. Then sign, and commit any other paperwork after the sign,
  because the sign hashes the working tree.
