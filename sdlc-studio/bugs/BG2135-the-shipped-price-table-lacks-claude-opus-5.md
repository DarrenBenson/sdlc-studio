# BG2135: The shipped price table lacks Claude Opus 5.6 and Claude Sonnet 5.6, so a run on either has no dollar cost

> **Status:** Fixed
> **Created:** 2026-12-22
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Affects:** .claude/skills/sdlc-studio/templates/model-prices.json, .claude/skills/sdlc-studio/scripts/tests/test_prices_anthropic_2026_11.py, changelog.d/BG2135.md
> **Origin:** gap (BG1796)
> **Severity:** Low
> **Points:** 1

## Summary

`templates/model-prices.json` has no entry for `claude-opus-5-6` or `claude-sonnet-5-6`, both listed since 2026-12-21, so every token a run spends on either is reported as not priced. Anthropic's Model pricing table, read 2026-12-22, lists Opus 5.6 at $4 input, $20 output, $5 five-minute and $8 one-hour cache writes and $0.20 cache read a million tokens, and Sonnet 5.6 at $2, $10, $2.50, $4 and $0.10, and bills the full context window of both at one rate. GitHub's Copilot price page lists both models, but its CLI reference names no CLI id for either, so by the table's own rule they stay out of `copilot_token_billing`.

## Reach

- .claude/skills/sdlc-studio/templates/model-prices.json

## Steps to Reproduce

1. Write a fixture transcript whose one usage record is `claude-opus-5-6`.
2. Price it with `prices.load` and the run meter.
3. It reads not priced and names the model.

## Proposed Fix

Add `claude-opus-5-6` and `claude-sonnet-5-6` to `models` at the list's rates, each dated 2026-12-22 and sourced to the page, with the note that the full context window bills at one rate.

## Acceptance Criteria

- [ ] **AC1 (invariant)** Every Claude model Anthropic's price list names in the 5.6 release is priced at the list's own rates, never reported as not priced: `claude-opus-5-6` at $4 input, $20 output, $5 and $8 cache writes and $0.20 cache read, `claude-sonnet-5-6` at $2, $10, $2.50, $4 and $0.10, each dated 2026-12-22 and sourced to the page, with no long-context rate
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_prices_anthropic_2026_11.py::AnthropicPricesTests::test_opus_and_sonnet_5_6_are_priced_at_the_list
  - **Verified:** yes (2026-12-22)
- [ ] **AC2** The run meter prices a session holding one record of each model at those rates, with nothing listed as unpriced. Fails on: a table with no entry for either
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_prices_anthropic_2026_11.py::AnthropicPricesTests::test_a_session_on_opus_and_sonnet_5_6_is_priced
  - **Verified:** yes (2026-12-22)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-22 | sdlc-studio | Created via `new` (deterministic) |
