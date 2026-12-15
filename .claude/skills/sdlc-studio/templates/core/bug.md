<!--
Template: Bug Report (Streamlined)
File: sdlc-studio/bugs/BG{NNNN}-{slug}.md
Status values: See reference-outputs.md
Related: help/bug.md, reference-bug.md
-->
# BG{{bug_id}}: {{title}}

> **Status:** {{status}}
> **Severity:** {{severity}}
> **Priority:** {{priority}}
> **Points:** {{1|2|3|5|8|13|20 - job size of the fix, not its urgency; sizes the sprint plan}}
> **Estimated-by:** {{who made the size call - so the report can tell you your own hit rate}}
> **Delivered-by:** {{the model that delivered it - written at close, not at filing}}
> **Reporter:** {{reporter}}
> **Assignee:** {{assignee}}
> **Created:** {{created_date}}
> **Affects:** {{source files this fix touches, comma-separated}}
> **Origin:** {{regression|gap|pre-existing}} ({{the unit it came from, or a rough date for pre-existing}})

<!--
Points are a RELATIVE size on the modified Fibonacci scale (1, 2, 3, 5, 8, 13, 20) - not "how
long will this take" but "is this bigger than that one", sized against units already delivered.
The gaps widen deliberately: uncertainty grows with size, and it is much harder to argue a unit
is a 7 rather than an 8 than to choose between a 5 and an 8. A value off the scale is REFUSED,
never rounded - the scale IS the estimate. Above 8, split the unit: estimator consistency
collapses beyond it, so a bigger number is a triage failure, not a harder estimate.
-->

## Summary

{{summary}}

## Reach

<!--
Every code path and entry point the defect reaches, one per line - not only the one the filer
reproduced. A fix that restores one path leaves the rest of the reach broken.
-->

- {{reach_path}}

## Affected Area

- **Epic:** [EP{{epic_id}}: {{epic_title}}](../epics/EP{{epic_id}}-{{epic_slug}}.md)
- **Story:** [US{{story_id}}: {{story_title}}](../stories/US{{story_id}}-{{story_slug}}.md)
- **Component:** {{component}}

## Environment

- **Version:** {{version}}
- **Platform:** {{platform}}

---

## Steps to Reproduce

1. {{step_1}}
2. {{step_2}}
3. {{step_3}}

## Expected Behaviour

{{expected_behaviour}}

## Actual Behaviour

{{actual_behaviour}}

---

## Root Cause Analysis

> *Filled when investigating*

{{root_cause}}

## Proposed Fix

> *Proposed at filing; refined when fixing*

{{fix_description}}

### Files Modified

| File | Change |
| --- | --- |
| {{file_path}} | {{change_description}} |

### Tests Added

| Test | Description | File |
| --- | --- | --- |
| TC{{test_id}} | {{test_description}} | {{test_file}} |

---

## Acceptance Criteria

- [ ] **AC1 (invariant)** {{invariant - the rule the Impact states, worded to hold over every path in the Reach}}

## Verification

- [ ] Fix verified in development
- [ ] Regression tests pass
- [ ] No side effects observed
- [ ] The regression test was seen to **fail** against the unfixed code (re-introduce the bug → test red → restore), proving it actually pins the fix

**Verified by:** {{verifier}}
**Verification date:** {{verification_date}}

> **Watch the regression test fail** (above): a test added alongside a fix but never seen to fail may be asserting the wrong thing and would not catch the bug's return. Seeing it red against the unfixed code is the proof it pins the fix. See `reference-test-best-practices.md#mutation-check`.

---

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| {{created_date}} | {{reporter}} | Bug reported |
