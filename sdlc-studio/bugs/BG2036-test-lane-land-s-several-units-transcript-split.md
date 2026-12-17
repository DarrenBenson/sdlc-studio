# BG2036: `test_lane_land`'s several-units transcript split test flaked on CI: land exited 0 but priced no return

> **Status:** Fixed
> **Severity:** Low
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/scripts/tests/test_lane_land.py, .claude/skills/sdlc-studio/scripts/lib/lanes.py, changelog.d/BG2036.md
> **Origin:** pre-existing (2026-12-16)
> **Evidence:** `https://github.com/DarrenBenson/sdlc-studio/actions/runs/49681561385`
> **Created:** 2026-12-16
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01M9Y2N9 - raised during the run, 2026-12-16T02:52:52Z

## Summary

`LandPricesTheBuilderTests.test_a_lane_of_several_units_splits_its_one_transcript_by_points` failed in CI run 49681561385 (commit 509504953, skill-suite shard 2): the land exited 0 and committed, but no return record was priced for either unit and no priced line was printed, so recs was empty. A re-run of the same shard passed, and the test passes locally.

## Reach

- `test_lane_land.py` LandPricesTheBuilderTests fixture setup
- lib/lanes.py land-time pricing of a builder transcript

## Steps to Reproduce

Run the skill suite's shard 2 on CI under coverage; the test fails intermittently with 'AssertionError: 1 != 0' at test_lane_land.py:1625

## Proposed Fix

Find what the land's transcript pricing reads that differs between runs (transcript lookup, clock or parallel-worker state) and make the fixture deterministic

## Acceptance Criteria

- [ ] **AC1 (invariant)** A land test that prices a builder transcript passes or fails the same way on every run
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_land.py::LandPricesTheBuilderTests::test_a_lane_of_several_units_prices_its_transcript_the_same_on_every_run
  - **Verified:** yes (2026-12-17)
- [ ] **AC2** The behaviour described is corrected: `LandPricesTheBuilderTests.test_a_lane_of_several_units_splits_its_one_transcript_by_points` failed in CI run 49681561385 (commit 509504953, skill-suite shard...
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_land.py::LandPricesTheBuilderTests::test_a_lane_of_several_units_prices_its_transcript_the_same_on_every_run
  - **Verified:** yes (2026-12-17)
- [ ] **AC3** Following the recorded steps no longer reproduces the defect: Run the skill suite's shard 2 on CI under coverage; the test fails intermittently with 'AssertionError: 1 != 0' at `test_lane_land.py`:1625
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_land.py::LandPricesTheBuilderTests::test_a_lane_of_several_units_prices_its_transcript_the_same_on_every_run
  - **Verified:** yes (2026-12-17)
- [ ] **AC4** The proposed fix lands, pinned by a test: Find what the land's transcript pricing reads that differs between runs (transcript lookup, clock or parallel-worker state) and make the fixture deterministic
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_land.py::LandPricesTheBuilderTests::test_a_lane_of_several_units_prices_its_transcript_the_same_on_every_run
  - **Verified:** yes (2026-12-17)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-16 | sdlc-studio | Filed |
