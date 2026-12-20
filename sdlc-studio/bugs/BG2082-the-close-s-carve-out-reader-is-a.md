# BG2082: The close's carve-out reader is a hand-rolled CommonMark reader that does not converge: a fuzz still finds fail-open shapes

> **Status:** Fixed
> **Severity:** Low
> **Points:** 5
> **Affects:** .claude/skills/sdlc-studio/scripts/gate.py,.claude/skills/sdlc-studio/scripts/tests/test_gate.py, changelog.d/BG2082.md, .claude/skills/sdlc-studio/scripts/tests/test_gate_close_owned_git_config.py, .claude/skills/sdlc-studio/scripts/tests/test_issue_triage.py
> **Origin:** pre-existing (2026-12 (the carve-out since BG1927))
> **Evidence:** sdlc-studio/reviews/verdicts/BG2081/2d5deb34bd20-6c0c8b26.txt; verdicts/BG2080/52a6fc0ae097-e8349ac5.txt
> **Created:** 2026-12-17
> **Created-by:** sdlc-studio file
> **Raised-by:** Claude (run 3 close); agent; v1
> **Raised-in-batch:** RUN-01MA0PHX - raised during the run, 2026-12-17T11:53:12Z

## Summary

gate.py `_fenced_lines` decides which `Verified:` keys sit in code by re-implementing CommonMark's list, quote, fence, HTML and setext rules by hand. Run 3 repaired it shape by shape (BG1971, BG2000, BG2048, BG2049, BG2057, BG2080, BG2081) and each round's reviewer fuzz found new fail-open shapes. The BG2081 review's 605k-shape fuzz against markdown-it's commonmark preset found about 1,800 shapes that were already fail-open at 10952d481, and the BG2080 round-2 repair adds fail-closed under-reads (the shape `-   a`, then a line of two spaces and `+`, then a tab and `>>Verified: {}`: prose in markdown-it, read as code).

## Reach

- .claude/skills/sdlc-studio/scripts/gate.py
- .claude/skills/sdlc-studio/scripts/sprint.py

## Steps to Reproduce

Run the reviewers' differential: generate list/quote/fence/HTML shapes ending in a `Verified:` key, read each with markdown-it (commonmark preset) and with `gate._fenced_lines`, and count keys markdown-it reads as code that the gate excuses.

## Proposed Fix

Read the document with markdown-it-py's commonmark preset where it is installed and take the code-block line ranges from its token map. Where markdown-it-py is absent, the reader fails closed: it excuses no key the stdlib reader cannot place. The operator approved this approach; BG1989, BG2000, BG2049, BG2057, BG2080 and BG2081 close against this fix, so their shapes are pinned here.

## Acceptance Criteria

- [ ] **AC1 (invariant)** Every key the close excuses as sitting in code is one markdown-it-py's commonmark preset reads as code, whether markdown-it-py is installed or not.
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_gate.py::FencedLinesCommonMarkTests::test_every_excused_key_is_code_to_markdown_it
  - **Verified:** yes (2026-12-20)
- [ ] **AC2** The behaviour described is corrected: where markdown-it-py is installed, `_fenced_lines` reads the document with its commonmark preset and takes the code-block line ranges (the `fence`, `code_block` and `html_block` tokens the carve-out treats as code) from the tokens' `map`; the hand-rolled list, quote, fence, HTML and setext rules no longer decide which `Verified:` keys sit in code.
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_gate.py::FencedLinesCommonMarkTests::test_code_lines_come_from_the_markdown_it_token_map
  - **Verified:** yes (2026-12-20)
- [ ] **AC3** Following the recorded steps no longer reproduces the defect: a differential fuzz that generates list, quote, fence, HTML and setext shapes ending in a `Verified:` key and reads each with markdown-it (commonmark preset) and with `gate._fenced_lines` finds no fail-open shape (no key markdown-it reads as prose that the gate excuses as code).
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_gate.py::FencedLinesCommonMarkTests::test_differential_fuzz_against_markdown_it_finds_no_fail_open_shape
  - **Verified:** yes (2026-12-20)
- [ ] **AC4** The proposed fix lands, pinned by a test: where markdown-it-py is absent, the reader fails closed and excuses no key the stdlib reader cannot place, so an ambiguous shape is refused at the close, never excused; a plain fenced key it can place is still excused (positive control).
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_gate.py::FencedLinesCommonMarkTests::test_without_markdown_it_the_reader_excuses_no_key_it_cannot_place
  - **Verified:** yes (2026-12-20)
- [ ] **AC5** Every fail-open shape recorded by BG1989, BG2000, BG2049, BG2057, BG2080 and BG2081 (each bug's reproduction and the shapes its review verdicts name) is closed by this fix, with markdown-it-py installed and with it absent, so those six bugs close against it.
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_gate.py::FencedLinesCommonMarkTests::test_the_shapes_of_bg1989_bg2000_bg2049_bg2057_bg2080_bg2081_are_closed
  - **Verified:** yes (2026-12-20)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-17 | Claude (run 3 close) | Filed |
| 2026-12-18 | Claude (grooming) | Groomed: a Verify line under each criterion; criteria tightened from the bug body |
