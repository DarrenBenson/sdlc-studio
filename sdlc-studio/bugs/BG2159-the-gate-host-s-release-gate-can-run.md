# BG2159: The gate host's release gate can run changed-only, and its green is recorded with no mode

> **Status:** Fixed
> **Severity:** Medium
> **Points:** 1
> **Affects:** tools/remote-gate.sh, tools/tests/test_remote_gate_release.py, changelog.d/BG2159.md
> **Origin:** regression (US1468)
> **Evidence:** found by the orchestrator while preparing the v6.8.0 release gate, by reading tools/remote-gate.sh against `release_cut.tag_check`
> **Created:** 2026-12-22
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01MAESWE - raised during the run, 2026-12-22T14:29:50Z

## Summary

`tools/remote-gate.sh push --release` runs `gate.py --release` on the gate host, whose `.local` state is kept between runs. Once a full verify is on record there, the next release gate is changed-only. The host's run record is not on this machine, so the green stamped here carries no verify mode, and `tag-check` accepts it where no local base exists. A tag could follow a gate that left criteria out.

## Reach

- tools/remote-gate.sh

## Steps to Reproduce

1. Run `tools/remote-gate.sh push --commit <sha> --release` green on a host with no record: a full verify, whose commit the host keeps as its base.
2. Commit, and run it again for the new commit: the host's verify is changed-only.
3. `release_cut.py tag-check` on the new commit does not name the mode.

## Proposed Fix

Run `gate.py --release --full` on the host: this route exists only to judge a commit before its tag.

## Acceptance Criteria

- [ ] **AC1 (invariant)** Every release gate run on the gate host verifies every criterion, a second one on a host that kept the first one's record included
  - **Verify:** pytest tools/tests/test_remote_gate_release.py::RemoteReleaseGateTests::test_every_release_gate_on_the_host_is_a_full_verify
  - **Verified:** yes (2026-12-22)
- [ ] **AC2** The gate judges exactly the commit named, and its refusals and faults exit as before
  - **Verify:** pytest tools/tests/test_remote_gate_release.py::RemoteReleaseGateTests::test_the_host_runs_the_commits_own_release_gate
  - **Verified:** yes (2026-12-22)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-22 | sdlc-studio | Filed |
| 2026-12-22 | Claude (v6.8 run 5) | Groomed for run 5: each criterion names its test |
