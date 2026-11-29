# BG1796: The shipped price table lacks Claude Fable 5.2 and Mythos 5.2, and Haiku 5.5's price for prompts over 100,000 tokens

> **Status:** Open
> **Severity:** Low
> **Points:** 2
> **Affects:** .claude/skills/sdlc-studio/templates/model-prices.json, .claude/skills/sdlc-studio/scripts/lib/prices.py, .claude/skills/sdlc-studio/scripts/lib/run_state.py, .claude/skills/sdlc-studio/scripts/tests/test_prices_anthropic_2026_11.py, changelog.d/, .claude/skills/sdlc-studio/scripts/tests/test_prices.py, .claude/skills/sdlc-studio/scripts/tests/test_run_state.py
> **Escaped:** yes
> **Shipped-in:** v6.5.0
> **Evidence:** `https://platform.claude.com/docs/en/about-claude/pricing` read 2026-11-29; run 28's open stamp `by_model` lists claude-fable-5-2 and claude-haiku-5-5
> **Created:** 2026-11-29
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** none open - raised outside a delivery batch, 2026-11-29T11:52:41Z

## Summary

`templates/model-prices.json` (effective 2026-11-06) carries no entry for `claude-fable-5-2` or `claude-mythos-5-2`, so a run on Anthropic's most capable widely released model reads its dollars as not priced. `claude-haiku-5-5` carries no long-context block, though the price list bills a request whose prompt is over 100,000 tokens at $0.50 input, $2.50 output, $0.625 and $1.00 cache writes and $0.05 cache read, five times the base rate, so such a request is priced at the base rate and reads five times short. The list read on 2026-11-29 prices Fable 5.2 and Mythos 5.2 at $8 input, $40 output, $10 and $16 cache writes and $0.20 cache read; the Opus 5.5 and Sonnet 5.5 rows match it. This repository's session holds Fable 5.2 spend from before run 28 (780,655 output tokens) that no figure priced.

## Steps to Reproduce

1. Read a fixture transcript whose one usage record is `claude-fable-5-2`, then one whose record is `claude-haiku-5-5` with a 150,000-token prompt.
2. Price each with `prices.load` and the run meter.
3. The first reads not priced; the second is priced at $0.10 a million input, not $0.50.

## Proposed Fix

Add `claude-fable-5-2` and `claude-mythos-5-2` at the list's rates and a `long_context` block on `claude-haiku-5-5` for prompts over 100,000 tokens, each dated and sourced. Price the Claude meter's records per request where a model carries a long-context block, since a per-model total cannot tell a long request from a short one. Test each new row against the list and a 150,000-token Haiku request at the long rate.

## Root Cause

_Not yet written: why this defect got through the review of the unit that shipped it, and what would have caught it._

## Acceptance Criteria

- [ ] **AC1** The behaviour described is corrected: `templates/model-prices.json` (effective 2026-11-06) carries no entry for `claude-fable-5-2` or `claude-mythos-5-2`, so a run on Anthropic's most capable...
- [ ] **AC2** The proposed fix lands, pinned by a test: Add `claude-fable-5-2` and `claude-mythos-5-2` at the list's rates and a `long_context` block on `claude-haiku-5-5` for prompts over 100,000 tokens, each dated...

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-11-29 | sdlc-studio | Filed |
