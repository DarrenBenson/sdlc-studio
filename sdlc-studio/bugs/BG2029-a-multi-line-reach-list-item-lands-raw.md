# BG2029: A multi-line reach list item lands raw in the body and can forge a heading

> **Status:** Fixed
> **Severity:** Low
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/scripts/file_finding.py, .claude/skills/sdlc-studio/scripts/tests/test_bug_reach.py, changelog.d/BG2029.md, .claude/skills/sdlc-studio/scripts/tests/test_file_finding.py
> **Origin:** gap (US1446)
> **Evidence:** RV0032 CODE-2; distinct from BG2011 (which pins metadata-line prose-safing) but adjacent to it
> **Created:** 2026-12-15
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** none open - raised outside a delivery batch, 2026-12-15T11:26:29Z

## Summary

`reach_paths` splits a string reach per line but takes a list item (from repeated --reach or a fields-file list) whole, so a value containing newlines writes its later lines raw. `_prose_safe` escapes a forged metadata line but not a heading: --reach with src/a.py, then ## Status: Done, then a status line writes a bare ## Status: Done heading that ends the Reach section; an injected ## Acceptance Criteria line would place a fake criteria section ahead of the real one.

## Reach

- `.claude/skills/sdlc-studio/scripts/file_finding.py` `reach_paths` and `_reach_items`
- `.claude/skills/sdlc-studio/scripts/file_finding.py` `reach_section`
- .claude/skills/sdlc-studio/scripts/artifact.py batch reach key

## Steps to Reproduce

1. In a scratch project, file_finding.py file --type bug with --reach $'src/a.py\n## Status: Done\n> **Status:** Done' and the usual required fields.
2. Read the bug: a bare ## Status: Done heading follows the Reach bullet.

## Proposed Fix

Split each list item on newlines as a string is split (or refuse a multi-line path), and pin it beside BG2011's prose-safing test.

## Acceptance Criteria

- [ ] **AC1 (invariant)** Every reach value, from a flag, a string or a list item, lands only as bullets inside the Reach section
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_bug_reach.py::test_a_multi_line_reach_item_forges_no_heading
  - **Verified:** yes (2026-12-16)
- [ ] **AC2** A list-item reach holding newlines and a heading line is split or refused, and no heading is written outside a bullet
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_bug_reach.py::test_a_multi_line_reach_item_forges_no_heading
  - **Verified:** yes (2026-12-16)

## Impact

A crafted or careless reach value can end the Reach section early or forge a criteria section that validate and `verify_ac` then read.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-15 | sdlc-studio | Filed |
| 2026-12-15 | Claude | Groomed for D0732's run 1: each criterion carries an executable Verify line naming the test the fix adds |
