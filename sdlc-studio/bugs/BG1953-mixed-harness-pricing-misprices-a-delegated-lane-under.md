# BG1953: Mixed-harness pricing misprices a delegated lane under `copilot_billing`: requests

> **Status:** Fixed
> **Severity:** Medium
> **Points:** 3
> **Affects:** .claude/skills/sdlc-studio/scripts/sprint_report.py,.claude/skills/sdlc-studio/scripts/lib/prices.py,.claude/skills/sdlc-studio/scripts/tests/test_report_pricing_snapshot.py,.claude/skills/sdlc-studio/scripts/tests/test_lane_priced.py,changelog.d/, .claude/skills/sdlc-studio/scripts/tests/test_sprint_report.py, .claude/skills/sdlc-studio/scripts/tests/test_prices.py
> **Created:** 2026-12-13
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01M9N1TC - raised during the run, 2026-12-13T09:21:35Z

## Summary

Two pre-existing pricing gaps in a run that mixes harnesses, found by the BG1941 review. (1) A Copilot session plus a Codex lane run under `pricing.copilot_billing: requests` still prices the requests at a token rate, because `_run_harness` returns None and `len(parts) > 1` counts sessions only (`sprint_report.py` ~4475, lib/prices.py ~147). (2) A delegated Copilot lane in a two-harness run is priced by the raw table instead of the request basis. No test pins either delegated shape.

## Steps to Reproduce

1. Set `pricing.copilot_billing: requests` in `sdlc-studio/.config.yaml`.
2. Build a run with a Copilot session and a Codex lane, then render the sprint report.
3. The Copilot requests are priced at a token rate.
4. Repeat with a delegated Copilot lane inside a two-harness run: it is priced by the raw table.

## Proposed Fix

Resolve the harness of each lane and session when more than one is present, and price Copilot requests on the configured basis whichever shape carries them. Pin both delegated shapes with a test.

## Acceptance Criteria

- [ ] **AC1** A Copilot session plus a Codex lane under `copilot_billing`: requests prices the Copilot requests per request, not per token.
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_report_pricing_snapshot.py::MixedHarnessDelegatedTests::test_copilot_session_with_codex_lane_prices_requests
  - **Verified:** yes (2026-12-14)
- [ ] **AC2** A delegated Copilot lane in a two-harness run is priced on the request basis, not by the raw table.
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_priced.py::MixedHarnessDelegatedTests::test_delegated_copilot_lane_uses_request_basis
  - **Verified:** yes (2026-12-14)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-13 | sdlc-studio | Filed |
