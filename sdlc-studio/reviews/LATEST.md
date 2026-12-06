<!-- close-status:begin -->
> **RUN-01M93MJX closed goal-reached.** 1 unit(s) in the batch. **The run is SIGNED** - nothing is owed on this run.
> Stamped by `sprint close` - edit the prose below, not this block.
<!-- close-status:end -->

**v6.6.0 is RELEASED (2026-12-05, tag on 69e1cc747).** Three signed runs built it:

- **RUN-01M8SNP2**, run thirty (RPT0049, signed 2026-12-03, goal partial): 16 units, 51 points,
  $132.47 over three sessions, $2.60 a point against D0666's $3 target. The cost half of the goal
  was met. The report half was not, because the meter priced only the newest session (CR0762).
- **RUN-01M8XZ1C** (RPT0050, signed 2026-12-05, goal reached): BG1805, BG1807, BG1808, BG1809,
  BG1812 and BG1813 Fixed, at $5.04 a point.
- **RUN-01M93MJX** (RPT0051, signed 2026-12-05, goal reached): BG1814, the evidence pack that
  dropped every unit added mid-run, Fixed before the tag (D0691).

## What landed

- **Land and brief refusals that each cost an orchestrator turn** (CR0760).
- **A sprint costs less per point in any harness** (CR0761): a model tier per role that a
  project maps to its own ids, a fresh agent rather than a cold resume once the prompt cache is
  cold, an orchestrator handover at its context budget, and spend shown by role and by model.
- **Release pages that count what they list**: the 6.6.0 evidence pack lists all 23 units its
  signed reports delivered, and the 6.5.1 pack all 18 (BG1814).

## What is owed

- **Nothing for v6.6.0.** The release gate and CI were green on 69e1cc747, `tag-check` passed,
  release workflow 47573316163 published the tar.gz and zip with both sha256 sums verified, and
  the installed copy is forward-ported and in sync.
- **49 open bugs, all Low**, which meets D0560's bar; they are listed on `docs/known-issues.md`.
- **The [gap]s owed** on APPROVE rows are listed in RETRO0163, RETRO0164 and RETRO0165.
- **Next: v6.7 under D0693** (2026-12-06):
  - refined on 2026-12-06 and still to groom: CR0762 into EP0390 (US1376 to US1390, 41 points),
    CR0763 into EP0391 (US1391 to US1393, 10 points) and CR0761's AC5 into EP0392 (US1394,
    2 points);
  - already decomposed and still Draft: the persona learning loop (EP0287, 28 points), the
    small-change path (EP0286, 21 points), and CR0612, CR0617 and CR0628 (23 points);
  - about 125 points in all, more than one run. D0689 still puts CR0767 to CR0769 in the run
    after CR0762's.
  - The October stories were written against the 6.3 tree: re-check their `Affects` and
    criteria at grooming, before `sprint plan`.
- **Backlog triage under D0693:** CR0620 to CR0623 and CR0627 are Superseded and their 11 Draft
  stories Won't Implement; CR0625 is Complete; resolved `Depends on` entries are cleared; the
  live indexes are archived at v6.6.0.

## Learned the hard way

- Price a run handed over across sessions one session at a time, with `sprint cost --anatomy
  --transcripts` over a directory holding only that session's transcripts, then sum.
- A carried unit's re-review resumes the reviewer whose REJECT it carried, never a fresh one.
- Count a derived release record against its source before committing it. The 6.6.0 pack
  listed 15 of 22 units until it was counted (BG1814).
- Brief no unit before its `Depends on` are Done. US1375 was briefed with seven open, never
  spawned, and its stale lane marker misled the next session (CR0762).
- Read `file_finding.py`'s warnings rather than tailing them away. A filing's double space
  reached CI through the shell-hazard corpus scan (BG1804).
