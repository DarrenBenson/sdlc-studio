# BG1917: `sdlc_md.atomic_write` writes through the platform's default newline, so Windows turns CRLF text into CR CR LF

> **Status:** Fixed
> **Created:** 2026-12-11
> **Created-by:** sdlc-studio new
> **Raised-by:** Darren Benson; human; v1
> **Affects:** .claude/skills/sdlc-studio/scripts/lib/sdlc_md.py, .claude/skills/sdlc-studio/scripts/tests/test_sdlc_md.py, changelog.d/
> **Severity:** Low
> **Points:** 1

## Summary

Found by the BG1889 builder. `atomic_write` opens the temporary file with `os.fdopen(fd, "w", encoding=encoding)` and no `newline` argument. On Windows the text layer translates every `\n` to `\r\n`, so text that already carries `\r\n` is written as `\r\r\n`. It also disagrees with `read_text`, which converts CRLF to LF on the way in.

## Steps to Reproduce

1. On Windows, `atomic_write(path, 'a\r\nb\r\n')`. 2. Read the bytes back: they hold `\r\r\n`.

## Proposed Fix

Open the temporary file with `newline=""` so the text is written byte for byte, and pin it with a test that writes CRLF and reads the bytes.

## Acceptance Criteria

- [ ] **AC1** `atomic_write` writes the given text byte for byte on every platform, CRLF included
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_sdlc_md.py::AtomicWriteNewlineTests::test_crlf_text_is_written_unchanged
  - **Verified:** yes (2026-12-12)
- [ ] **AC2** Text with no carriage returns is written byte for byte, with no carriage returns added
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_sdlc_md.py::AtomicWriteNewlineTests::test_lf_text_is_written_unchanged
  - **Verified:** yes (2026-12-12)

## Impact

A rewrite of a CRLF artefact on Windows corrupts its line endings and shows every line as changed in a diff.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-11 | Darren Benson | Created via `new` (deterministic) |
| 2026-12-12 | orchestrator | AC2 reworded to byte for byte with no carriage returns added, so it no longer contradicts AC1 on Windows (independent review ruling) |
