# BG1796: The shipped price table lacks Claude Fable 5.2 and Mythos 5.2, and Haiku 5.5's price for prompts over 100,000 tokens

> **Status:** Fixed
> **Severity:** Low
> **Points:** 2
> **Depends on:** BG1795
> **Affects:** .claude/skills/sdlc-studio/templates/model-prices.json, .claude/skills/sdlc-studio/scripts/lib/prices.py, .claude/skills/sdlc-studio/scripts/lib/run_state.py, .claude/skills/sdlc-studio/scripts/tests/test_prices_anthropic_2026_11.py, changelog.d/, .claude/skills/sdlc-studio/scripts/tests/test_prices.py, .claude/skills/sdlc-studio/scripts/tests/test_run_state.py, .claude/skills/sdlc-studio/scripts/tests/test_report_usd.py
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

Every Anthropic row came in with US1122 (3b5fcba94, 2026-11-06), copied from the pricing page as
read that day, before Fable 5.2 and Mythos 5.2 were listed. Haiku 5.5's over-100,000 rate was
noted then and set aside, because the Claude meter books a session total per model and a total
cannot be priced per prompt. BG1331 (fc48ced84, 2026-11-12) built request-by-request pricing for
Grok's long prompts in the Cursor and OpenCode readers only and left the Claude meter booking per
model. Nothing re-read the list before v6.5.0: `prices.stale` warns only after 90 days, so a
23-day-old table raised nothing, and a model missing from the table is reported as not priced
rather than refused. A check that every model a run's `by_model` names is in the table would
have caught it at the first run on Fable 5.2.

## Acceptance Criteria

### AC1: Fable 5.2 and Mythos 5.2 are priced at the list

- **Given** `templates/model-prices.json`
- **When** `prices.load` reads it and the run meter prices a fixture transcript whose one usage
  record is `claude-fable-5-2`
- **Then** `claude-fable-5-2` and `claude-mythos-5-2` each carry the list's rates read on
  2026-11-29 ($8 input, $40 output, $10 five-minute and $16 one-hour cache writes, $0.20 cache read
  a million tokens), re-checked against Anthropic's pricing page when built and dated with their
  source, and the fixture's record is priced, not reported unpriced
- **Fails on:** HEAD, which has no row for either model
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_prices_anthropic_2026_11.py::AnthropicPricesTests::test_fable_and_mythos_5_2_are_priced_at_the_list
- **Verified:** yes (2026-11-30)
- **Caller:** `sprint.py report`, which prices the run's dollars from the table

### AC2: a Haiku 5.5 request over 100,000 prompt tokens is priced at the long rate

- **Given** a fixture transcript with two `claude-haiku-5-5` records, one whose prompt (input plus
  cache writes plus cache read) is 150,000 tokens and one of 50,000
- **When** the run meter prices the session
- **Then** the first is priced at $0.50 input, $2.50 output, $0.625 and $1.00 cache writes and
  $0.05 cache read a million tokens, and the second at the base rate, each judged per request
  rather than from the model's total
- **Fails on:** HEAD, which prices both at the base rate
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_prices_anthropic_2026_11.py::AnthropicPricesTests::test_a_haiku_request_over_100k_prices_at_the_long_rate
- **Verified:** yes (2026-11-30)
- **Caller:** `sprint.py report`, which prices the run's dollars from the table

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-11-29 | sdlc-studio | Filed |
