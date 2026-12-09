# BG1848: The PRD, TRD and TSD do not describe what v6.6.1 ships: sign's readiness refusal, and the suite run under pytest in six CI shards

> **Status:** Fixed
> **Severity:** Medium
> **Points:** 2
> **Affects:** sdlc-studio/prd.md, sdlc-studio/trd.md, sdlc-studio/tsd.md
> **Created:** 2026-12-09
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01M9BZ3M - raised during the run, 2026-12-09T02:07:43Z

## Summary

The five-leg review before v6.6.1 found the three specifications behind the code. The PRD's 'Sprint report and sign' row (prd.md:327) lists sign's refusals without the not-ready refusal US1434 added, the readiness verdict US1433 put at the head of the report, or the signer's name alone (US1436), and its Core Behaviours (prd.md:455-457) still say a failed close step is 'not a refusal' before sign seals the report, the design CR0774 reversed (D0703). The TRD's Test framework row (trd.md:247) and the TSD's runner sentence (tsd.md:606) still say CI runs the skill suite under `python3 -m unittest`, though since US1263, US1423 and US1424 it runs under pytest through the push plan in six coverage shards, with unittest only in the weekly job and as the hook fallback. The TRD lifecycle rows for close and sign (trd.md:652, 654) omit the readiness verdict and the sign's refusal. The TRD and TSD revision histories name none of the post-6.6.0 changes to them (US1426, BG1844 on the TRD; US1263, US1423, US1424, US1425 on the TSD). None of US1433 to US1436, nor US1263, named these files in Affects.

## Steps to Reproduce

1. Read sdlc-studio/prd.md:327 and 455-457, and compare them with sprint.py's `_unready_refusal` and reference-sprint.md:226-227.
2. Read sdlc-studio/trd.md:247 and sdlc-studio/tsd.md:606, and compare them with .github/workflows/lint.yml:117.

## Proposed Fix

Add the readiness verdict, the not-ready refusal and the name-only sign to the PRD row and Core Behaviours, with a Changelog row; rewrite the TRD and TSD runner sentences to match lint.yml; add the readiness refusal to the TRD's close and sign lifecycle rows; add the missing revision rows.

## Acceptance Criteria

- [ ] **AC1** The PRD's Sprint report and sign row and its Core Behaviours name the readiness verdict, the not-ready refusal and the name-only sign, and no longer say a failed step is not a refusal before sign seals the report, with a Changelog row naming the stories
  - **Verify:** shell grep -q 'NOT READY TO SIGN' sdlc-studio/prd.md && ! grep -q 'not a refusal, and `sprint.py sign`' sdlc-studio/prd.md && python3 -m pytest -q tools/tests/test_lean_prd_refresh.py
  - **Verified:** yes (2026-12-09)
- [ ] **AC2** The TRD's Test framework row and the TSD's runner sentence say the suite runs under pytest in six CI shards, and neither says CI runs it under python3 -m unittest
  - **Verify:** shell ! grep -q 'run the skill suite under `python3 -m unittest`' sdlc-studio/trd.md && ! grep -q 'run the skill suite under `python3 -m unittest`' sdlc-studio/tsd.md && grep -q 'six CI shards' sdlc-studio/trd.md && grep -q 'six CI shards' sdlc-studio/tsd.md && ! grep -q 'unittest` runs the suite only\|runs it only in the weekly' sdlc-studio/trd.md sdlc-studio/tsd.md && grep -q 'npm run test:skill' sdlc-studio/trd.md && grep -q 'not ready to sign |' sdlc-studio/tsd.md
  - **Verified:** yes (2026-12-09)
- [ ] **AC3** The TRD's close and sign lifecycle rows name the readiness verdict and the sign's refusal of a run not ready
  - **Verify:** shell grep -n '^| sign |' sdlc-studio/trd.md | grep -q 'not ready' && grep -n '^| close |' sdlc-studio/trd.md | grep -q 'readiness'
  - **Verified:** yes (2026-12-09)
- [ ] **AC4** The TRD and TSD revision histories carry a row naming this change and the post-6.6.0 stories that changed them
  - **Verify:** shell grep -q 'BG1848' sdlc-studio/trd.md && grep -q 'BG1848' sdlc-studio/tsd.md
  - **Verified:** yes (2026-12-09)

## Impact

A reader of the PRD is told sign never refuses over an unanswered item, which is the opposite of what v6.6.1 does, and the TRD and TSD send a contributor to the wrong runner. The release bar holds no finding at Medium or above.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-09 | sdlc-studio | Filed |
