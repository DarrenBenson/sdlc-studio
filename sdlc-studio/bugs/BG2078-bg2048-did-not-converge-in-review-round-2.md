# BG2078: BG2048 did not converge in review: round 2 REJECT findings

> **Status:** Fixed
> **Severity:** Low
> **Points:** 2
> **Affects:** .claude/skills/sdlc-studio/scripts/gate.py, .claude/skills/sdlc-studio/scripts/tests/test_gate.py, changelog.d/BG2078.md
> **Origin:** gap (BG2048)
> **Created:** 2026-12-17
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01MA0PHX - raised during the run, 2026-12-17T02:17:11Z

## Summary

BG2048 was rejected at round 2, the review cap, by eng-seat-BG2048-claude (engineering), so it was carried as a known issue rather than reviewed again. Filed at Low rather than the carry's default Medium: the release bar (`review.blocking_priority`) bars Medium, and Low is the most severe level it allows. The findings still open: BLOCKING: [new] AC5 is still only part met on a path in the unit's Reach: the empty-item under-read it names still holds and the repaired fragment says so ("The empty-item under-read (`1.` ending a quote) is still open", changelog.d/BG2048.md:3). By execution at fe653872c, `_fenced_lines("> 1.\n    Verified: yes\n")` is `set()` while markdown-it (commonmark) reads line 2 as code (fail-open). It reads the same at a1a3a2d145eb, so it is older than this diff, but gate.py is in the Reach, AC5 is this unit's criterion, and no other open bug carries the shape (a grep of sdlc-studio/bugs for the empty-item shape finds only BG2048). Fix it, or file it under its own id and amend AC5 to point there; [pre-existing] a further fail-open of the same family that AC5 does not name: `_fenced_lines("- >\n      Verified: yes\n")` (an empty quote opened on an item's own line) is `set()` at fe653872c and at a1a3a2d145eb, while markdown-it reads line 2 as code. It is filed nowhere, so file it with its origin; [gap] AC6 is still part met: dropping `heading` from the quote guard (gate.py, `and not (item or fence or rule or comment or heading)`) still survives every fenced, carve and currency test in test\_gate.py (27 tests, 210 subtests). The fragment calls it equivalent on a bounded shape search, which I did not re-run, so the claim stands UNVERIFIABLE; [gap] the thematic-break run's `{2,}` mutated to `{1,}` (gate.py:1386) still survives. It is fail-closed only

## Reach

- .claude/skills/sdlc-studio/scripts/gate.py
- `.claude/skills/sdlc-studio/scripts/tests/test_gate.py`
- changelog.d/BG2048.md

## Steps to Reproduce

1. Read the round 2 REJECT of BG2048 in the verdict ledger.

## Proposed Fix

Fix each finding above, then deliver BG2048 again in a later run.

## Acceptance Criteria

- [ ] **AC1 (invariant)** Every finding the round 2 REJECT of BG2048 raised is closed on every path listed under Reach, not only where the reviewer saw it; each finding is its own criterion below
  - **Verify:** manual - the independent review of the redelivery re-checks every finding on every Reach path
- [ ] **AC2** The round 2 REJECT finding no longer holds: BLOCKING: [new] AC5 is still only part met on a path in the unit's Reach: the empty-item under-read it names still holds and the repaired fragment says so ("The empty-item under-read (`1.` ending a quote) is still open", changelog.d/BG2048.md:3). By execution at fe653872c, `_fenced_lines("> 1.\n    Verified: yes\n")` is `set()` while markdown-it (commonmark) reads line 2 as code (fail-open). It reads the same at a1a3a2d145eb, so it is older than this diff, but gate.py is in the Reach, AC5 is this unit's criterion, and no other open bug carries the shape (a grep of sdlc-studio/bugs for the empty-item shape finds only BG2048). Fix it, or file it under its own id and amend AC5 to point there; [pre-existing] a further fail-open of the same family that AC5 does not name: `_fenced_lines("- >\n      Verified: yes\n")` (an empty quote opened on an item's own line) is `set()` at fe653872c and at a1a3a2d145eb, while markdown-it reads line 2 as code. It is filed nowhere, so file it with its origin; [gap] AC6 is still part met: dropping `heading` from the quote guard (gate.py, `and not (item or fence or rule or comment or heading)`) still survives every fenced, carve and currency test in test\_gate.py (27 tests, 210 subtests). The fragment calls it equivalent on a bounded shape search, which I did not re-run, so the claim stands UNVERIFIABLE; [gap] the thematic-break run's `{2,}` mutated to `{1,}` (gate.py:1386) still survives. It is fail-closed only
  - **Verify:** manual - the independent review of the redelivery re-checks this finding
- [ ] **AC3** BG2048 AC1 still passes: Every finding the round 2 REJECT of BG1971 raised is closed on every path listed under Reach, not only where the reviewer saw it; each finding is its own criterion below
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_gate.py::FencedLinesContainerTests
  - **Verified:** yes (2026-12-17)
- [ ] **AC4** BG2048 AC2 still passes: The round 2 REJECT finding no longer holds: BLOCKING: [new] the repair's `_UNFOLLOWED` alternative for an item "opening with another list marker" (gate.py:1387, `[ ]+(?:[-*+_>]/\d+[.)])` (one or more spaces, then a marker)) also matches a list item whose content opens with emphasis, such as `- **Given** x`, `* **AC1:** x`, `1. **Verify:** x`, `- *a*` and `- _a_`, so any text holding one loses the BG1971 fix entirely. AC1's own shape fails on input its Given allows: `_fenced_lines("text\n    ---\n    Verified: yes\n\n- **Verify:** pytest x\n")` is `{3}` at HEAD, `set()` at 749819f93 and markdown-it renders no code (the paragraph runs `text --- Verified: yes`), and `FencedLinesContainerTests._excused` returns False, so the carve-out refuses it again. `- **Given** x\n\ntext\n    # h\n    Verified: yes\n` is the same: `{5}` at HEAD, `set()` at 749819f93. Across this repo, 3,433 of 5,262 `sdlc-studio/**/*.md` artefacts hold an `_UNFOLLOWED` line, led by `- **Given**` (1,101) and `- **Verify:**` (1,028), which is the shape of every criterion line, so the over-read this bug exists to remove is back for about two-thirds of real artefacts. `git log -S_UNFOLLOWED` names only a01c1cf69. The regex comment (gate.py:1380-1385) and the fragment ("opening with another marker") both say the alternative covers a nested marker, not emphasis, so the code contradicts its own contract. Fix idea: make the nested-marker alternative require a real marker, i.e. `[-*+]` or `\d+[.)]` followed by whitespace or end of line, `>`, or a thematic-break run of one character, and pin `- **Verify:** x` beside the AC1 shape as a no-code case
  - **Verify:** manual - the independent review of the redelivery re-checks this finding
- [ ] **AC5** BG2048 AC3 still passes: The round 2 REJECT finding no longer holds: [gap] the docstring sentence "such a line counts however far it is indented, which reads more code rather than less" (gate.py:1543-1545) is FALSE as stated. Over 140,000 fuzz texts holding an `_UNFOLLOWED` line, about 80 per 70,000 read less code at HEAD than at the parent b95857b05: a look-alike counted by the switch ends the paragraph, so a later fence opener indented four columns becomes indented code and stops opening a fence. One example is `> \ttext\n     ---\n` (whitespace-padded) followed by three backticks, then `Verified: yes`, where lines 4-5 drop out. In the cases checked, CommonMark agrees with the smaller reading or the base ccaee9136 read the same, so this is wording, not a fail-open
  - **Verify:** manual - the independent review of the redelivery re-checks this finding
- [ ] **AC6** BG2048 AC4 still passes: The round 2 REJECT finding no longer holds: [gap] two branches of the repair survive mutation over correct code. (1) `heading = _ATX_HEADING.match(content) if shallow else None`, which drops `or unfollowed` from `heading` only, passes all 21 carve-out tests. A fuzz diff finds four texts where HEAD is right and the mutant excuses a code key, for example `- ***\n    # h\n     Verified: yes\n` (whitespace-padded) and `-     a\n     # h\n      Verified: yes\n` (both CommonMark code by hand: no paragraph is open, so nothing is lazy). (2) Removing the `*\t` (whitespace-padded) tab-after-marker alternative from `_UNFOLLOWED` also survives: the test's tab subtest `-\ta\n  # h\n    Verified: no\n       # h\n       Verified: {}` reads `{3, 4, 5}` with or without it (test\_gate.py:6353), so that subtest pins nothing
  - **Verify:** manual - the independent review of the redelivery re-checks this finding
- [ ] **AC7** BG2048 AC5 still passes: The round 2 REJECT finding no longer holds: [pre-existing] three fuzz shapes go from code at the parent b95857b05 to excused at HEAD while CommonMark reads code: `> q\n      # h\n` (whitespace-padded) followed by three backticks then `\n > - ***\n      Verified: yes`, an `><div>` / `2)` variant and a `-     a` / `> \t- ***` variant. Each reads the same at the base ccaee9136 as at HEAD. They are the `- ***` and empty-item under-reads the BG1927 fragment already discloses, which 749819's fence over-read had masked by accident
  - **Verify:** manual - the independent review of the redelivery re-checks this finding
- [ ] **AC8** BG2048 AC6 still passes: The round 2 REJECT finding no longer holds: [pre-existing] dropping `heading` from the quote guard (gate.py:1640), `rule` from the list-end test (gate.py:1644) or `not rule` from the item test (gate.py:1637) still survives the carve-out tests, as before this unit
  - **Verify:** manual - the independent review of the redelivery re-checks this finding
- [ ] **AC9** BG2048 AC7 still passes: BG1971 AC1 still passes: Given a paragraph followed by a line indented four columns reading `# h` or `---` and then an indented key line, when `_fenced_lines` reads it, then no line is code
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_gate.py::FencedLinesContainerTests::test_an_indented_heading_or_break_look_alike_lets_no_code_open
  - **Verified:** yes (2026-12-17)
- [ ] **AC10** BG2048 AC8 still passes: BG1971 AC2 still passes: Given a quoted heading, break or code line followed by a shallower lazy-looking line, when `_fenced_lines` reads it, then the result matches CommonMark, and removing `in_paragraph` from the lazy-continuation test fails a test
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_gate.py::FencedLinesContainerTests::test_the_lazy_guard_reads_only_a_paragraph_line
  - **Verified:** yes (2026-12-17)
- [ ] **AC11** BG2048 AC9 still passes: BG1971 AC3 still passes: Given the BG1927 changelog fragment, when read against the code, then it states only the nesting the reader handles
  - **Verify:** manual read changelog.d/BG1927.md against `_fenced_lines`: it claims no nesting shape the reader mishandles
- [ ] **AC12** The qa seat's round 2 finding on BG2048 no longer holds: the repair's item-content check (gate.py, `_fenced_lines`) also matches setext underline runs, so `- ===`, `- =`, `1. ==` or `text` then `- ===`, followed by a key indented four columns, reads as code where CommonMark reads none; only thematic-break runs may count, with `- ===` pinned as a no-code control. Fails on: fe653872c
  - **Verify:** manual - the independent review of the redelivery re-checks this finding

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-17 | sdlc-studio | Filed |
