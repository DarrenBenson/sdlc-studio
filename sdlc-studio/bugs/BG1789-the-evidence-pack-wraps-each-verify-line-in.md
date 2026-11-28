# BG1789: The evidence pack wraps each Verify line in single backticks, so a Verify line that holds a code span breaks the pack's markdown

> **Status:** Fixed
> **Severity:** Low
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/scripts/evidence_pack.py, .claude/skills/sdlc-studio/scripts/tests/test_evidence_pack_build.py, changelog.d/BG1789.md
> **Evidence:** The v6.5.0 release-pages commit (2026-11-28, about 16:20Z) was refused at pre-commit: `FAIL markdown`, `sdlc-studio/reports/evidence-pack-6.5.0.md:643:246 error MD038/no-space-in-code Spaces inside code span elements`, with the context ending at the backtick that opens the inner span.
> **Created:** 2026-11-28
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** none open - raised outside a delivery batch, 2026-11-28T16:18:10Z

## Summary

`evidence_pack.py` `_entry` renders each passed criterion's Verify line after the word Verify inside one backtick on each side. A Verify line whose own text carries a code span, such as US1299 AC3's manual line, which ends in the span `python3 -m pip install pyyaml`, then nests backticks: the outer span closes at the inner one, the rest renders as loose text, and markdownlint refuses the line (MD038). The 6.5.0 pack written over RPT0035 to RPT0047 at 9b0eb1f83 fails markdownlint on that one line, so the commit that carries it is refused at pre-commit's markdown lane. The pack cannot be edited by hand, because `release_cut.py tag-check` rebuilds it from the records and refuses one that differs.

## Steps to Reproduce

1. At 9b0eb1f83, run `python3 .claude/skills/sdlc-studio/scripts/release_cut.py evidence-pack --version 6.5.0 --reports RPT0035,RPT0036,RPT0037,RPT0038,RPT0039,RPT0040,RPT0041,RPT0042,RPT0043,RPT0044,RPT0045,RPT0046,RPT0047`.
2. Run `node_modules/.bin/markdownlint sdlc-studio/reports/evidence-pack-6.5.0.md`.
3. It reports `643:246 error MD038/no-space-in-code` on US1299's AC3 line.

## Proposed Fix

Wrap each Verify line in a backtick fence one longer than the longest backtick run inside it, with one space of padding on each side when the text begins or ends with a backtick, as CommonMark specifies. A Verify line with no backtick keeps its single-backtick span, so every other line of the 6.4.0 and 6.5.0 packs renders byte for byte as before.

## Acceptance Criteria

- [ ] **AC1** A passed criterion whose Verify line holds a backtick code span renders in the pack as one code span, fenced by a backtick run longer than any inside it and padded with a space where the text begins or ends with a backtick, so the line reads back as the Verify text whole.
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_evidence_pack_build.py
  - **Verified:** yes (2026-11-28)
- [ ] **AC2** A Verify line with no backtick still renders in single backticks, so a pack whose Verify lines hold none rebuilds byte for byte as before.
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_evidence_pack_build.py::UnitEntryTests::test_entry_has_change_criteria_and_independent_reviewer
  - **Verified:** yes (2026-11-28)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-11-28 | sdlc-studio | Filed |
