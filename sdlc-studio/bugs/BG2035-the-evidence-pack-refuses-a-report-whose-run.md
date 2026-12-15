# BG2035: The evidence pack refuses a report whose run was reopened and signed again

> **Status:** Fixed
> **Severity:** Medium
> **Points:** 2
> **Affects:** .claude/skills/sdlc-studio/scripts/evidence_pack.py, .claude/skills/sdlc-studio/scripts/tests/test_evidence_pack_build.py, CHANGELOG.md
> **Origin:** gap (BG1570)
> **Evidence:** `release_cut.py` evidence-pack --version 6.6.3 refusal at 4fa156143; RUN-01M9T50K.json reopened entry (report RPT0061, D0729)
> **Created:** 2026-12-15
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** none open - raised outside a delivery batch, 2026-12-15T13:08:17Z

## Summary

`evidence_pack._seal` takes the first commit in a run record's history that signs a report as its seal, and `_verified_signature` refuses any later signature that differs from it. sprint.py reopen is a supported route that reopens a closed run, records the reopen in the run record's reopened list with the report it reopened, and lets the run close and sign again over the same report id. A run reopened that way can never enter an evidence pack: RUN-01M9T50K was signed over RPT0061 at 218cafdd1, reopened under D0729 at 08:35 on 15 December and signed again at 10:44, and `release_cut.py` evidence-pack --version 6.6.3 refuses RPT0061 as a signature rewritten after it was sealed.

## Reach

- `.claude/skills/sdlc-studio/scripts/evidence_pack.py` `_seal`
- `.claude/skills/sdlc-studio/scripts/evidence_pack.py` `_verified_signature`
- .claude/skills/sdlc-studio/scripts/sprint.py `cmd_reopen` (the record it writes)

## Steps to Reproduce

1. git -C the sdlc-studio checkout at 4fa156143.
2. python3 .claude/skills/sdlc-studio/scripts/release_cut.py evidence-pack --version 6.6.3 --reports RPT0060,RPT0061,RPT0062
3. Refused: RPT0061's run record holds a signature that differs on decision, delegated, fingerprint, signed_at from the one sealed at 218cafdd1cd9.

## Proposed Fix

Read the seal as the first commit that signs the report after the run record's last recorded reopen of that report: count the reopened entries naming the report in the record at the revision built, and take the first commit whose record signs the report with the same count. A signature rewritten with no recorded reopen is still refused, as is one rewritten after the re-seal.

## Acceptance Criteria

- [ ] **AC1 (invariant)** A report's seal is the first signature after the run's last recorded reopen of it, and any other rewrite of a sealed signature is refused
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_evidence_pack_build.py::SealedSignatureTests
  - **Verified:** yes (2026-12-15)
- [ ] **AC2** `release_cut.py` evidence-pack accepts a report whose run record records a reopen naming it and signs it again after that reopen
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_evidence_pack_build.py::SealedSignatureTests::test_a_report_signed_again_after_a_recorded_reopen_builds
  - **Verified:** yes (2026-12-15)
- [ ] **AC3** A signature rewritten with no recorded reopen, or rewritten again after the post-reopen seal, is still refused
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_evidence_pack_build.py::SealedSignatureTests::test_a_rewrite_after_the_post_reopen_seal_refuses_the_pack
  - **Verified:** yes (2026-12-15)

## Impact

Any run reopened with the supported command can never ship in a release's evidence pack, so v6.6.3 cannot carry CR0787's signed run.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-15 | sdlc-studio | Filed |
