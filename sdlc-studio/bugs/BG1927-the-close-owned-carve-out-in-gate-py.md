# BG1927: The close-owned carve-out in `gate.py` excuses a key line in a four-space indented code block and reads a triple-backtick inline span as a fence

> **Status:** Fixed
> **Created:** 2026-12-11
> **Created-by:** sdlc-studio new
> **Raised-by:** Darren Benson; human; v1
> **Affects:** .claude/skills/sdlc-studio/scripts/gate.py, .claude/skills/sdlc-studio/scripts/tests/test_gate_close_owned_git_config.py, changelog.d/
> **Severity:** Low
> **Points:** 2

## Summary

Found by the BG1891 review and product seat as pre-existing gaps. `_CLOSE_OWNED_KEY` accepts any leading `[>\s]*`, so a `Status:` or `Verified:` line inside a four-space indented code block is still treated as a close-owned key and excused from review. `_FENCE_OPEN` reads a line that opens with a triple-backtick inline span (three backticks, text, three backticks, then prose) as a fence opener, so it flips fence parity for the rest of the file, which makes the `_fenced_lines` docstring ("every line") false for it. The borrowed-fixture test at `test_gate_close_owned_git_config.py` line 144 has no fixture of its own.

## Steps to Reproduce

1. Add a four-space indented block containing `Status: Done` to a reviewed artefact: the change is excused. 2. Start a line with an inline triple-backtick span: later lines are read as fenced.

## Proposed Fix

Refuse an indented-code key line (four or more columns outside a list or quote), require a fence opener to carry no closing run on its own line, correct the docstring, and give the fixture its own.

## Acceptance Criteria

- [ ] **AC1** A key line inside a four-space indented code block is not excused as close-owned
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_gate_close_owned_git_config.py::IndentedBlockTests::test_an_indented_code_block_key_is_not_close_owned
  - **Verified:** yes (2026-12-13)
- [ ] **AC2** A line opening with a triple-backtick inline span does not flip fence parity
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_gate_close_owned_git_config.py::FenceParityTests::test_an_inline_triple_backtick_span_is_not_a_fence
  - **Verified:** yes (2026-12-13)
- [ ] **AC3** The `_fenced_lines` docstring is true for both, and the test has its own fixture
  - **Verify:** manual read the `_fenced_lines` docstring in gate.py and the fixture in the test and confirm both are accurate

## Impact

Content in a code block can change without a review being owed, and a stray inline span hides later close-owned edits from the carve-out.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-11 | Darren Benson | Created via `new` (deterministic) |
