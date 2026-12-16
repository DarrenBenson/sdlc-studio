# BG1962: Unpinned mutants found by the sweep's reviews

> **Status:** Fixed
> **Severity:** Low
> **Points:** 3
> **Affects:** .claude/skills/sdlc-studio/scripts/tests/test_artifact.py,.claude/skills/sdlc-studio/scripts/tests/test_critic_record_past_the_cap.py,.claude/skills/sdlc-studio/scripts/tests/test_engagement_floor.py,.claude/skills/sdlc-studio/scripts/tests/test_evidence_pack_build.py,.claude/skills/sdlc-studio/scripts/tests/test_gate.py,.claude/skills/sdlc-studio/scripts/tests/test_lessons_close_ordered_item.py,.claude/skills/sdlc-studio/scripts/tests/test_lessons_placeholders.py,.claude/skills/sdlc-studio/scripts/tests/test_reconcile.py,.claude/skills/sdlc-studio/scripts/tests/test_retitle_reference_links.py,.claude/skills/sdlc-studio/scripts/tests/test_retitle_refs.py,.claude/skills/sdlc-studio/scripts/tests/test_run_state.py,.claude/skills/sdlc-studio/scripts/tests/test_sdlc_md.py,.claude/skills/sdlc-studio/scripts/tests/test_second_seat.py,.claude/skills/sdlc-studio/scripts/tests/test_sprint_report.py,.claude/skills/sdlc-studio/scripts/tests/test_transition.py,.claude/skills/sdlc-studio/scripts/tests/test_verify_ac_grep_flags.py,tools/tests/test_test_census.py,changelog.d/,sdlc-studio/bugs/BG1918-link-refs-container-handling-leaves-tab-after-marker.md,.claude/skills/sdlc-studio/reference-verify.md,.claude/skills/sdlc-studio/scripts/verify_ac.py
> **Created:** 2026-12-13
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01M9N1TC - raised during the run, 2026-12-13T09:22:16Z

## Summary

The reviews of the bug-sweep units found surviving or unpinned mutants that no filed bug covers. One criterion per unit, each closed by a mutation run that kills the named mutant or by a new pinned test. Units: BG1913, BG1925, BG1915, BG1914, BG1753, BG1923, BG1918, BG1929, BG1946, BG1939, BG1922, BG1931, BG1928, BG1905, BG1927, BG1944, BG1924.

## Steps to Reproduce

For each unit, run `python3 .claude/skills/sdlc-studio/scripts/mutation.py` over the named file and read the survivors; the mutant listed in its criterion survives.

## Proposed Fix

Add the missing assertion or test per criterion so the named mutant is killed; keep each test minimal.

## Acceptance Criteria

- [ ] **AC1** BG1913: artifact.py dry-run index prediction applies status aliases.
  - **Verify:** manual mutation.py run kills the BG1913 mutant named in this criterion
- [ ] **AC2** BG1925: `unmeasured_close_warning` closing sentence and the meter-raised except branch are asserted.
  - **Verify:** manual mutation.py run kills the BG1925 mutant named in this criterion
- [ ] **AC3** BG1915: WallClockSweepTests body is pinned (neutering found=[] is killed).
  - **Verify:** manual mutation.py run kills the BG1915 mutant named in this criterion
- [ ] **AC4** BG1914: whole-header alias match in `sdlc_md.py` ~1201 is pinned against the substring mutant.
  - **Verify:** manual mutation.py run kills the BG1914 mutant named in this criterion
- [ ] **AC5** BG1753: max-to-min cut-off in critic.py ~1111 is killed (add eng REJECT r1 / APPROVE r2 / qa REJECT r2 / APPROVE r3 row at `test_second_seat.py` ~766, fix the ~718 docstring), and stale repair-brief deletion (lanes.py ~903, ~934) plus the other seat's repair-brief failure path (lanes.py ~910-917) are tested.
  - **Verify:** manual mutation.py run kills the BG1753 mutant named in this criterion
- [ ] **AC6** BG1923: `evidence_pack._unreadable_place` distinguishes `"key" in sec` from `sec.get("key")` with a falsy-key case.
  - **Verify:** manual mutation.py run kills the BG1923 mutant named in this criterion
- [ ] **AC7** BG1918: `link_refs._ref_def` blockquote tab-consumption branch is pinned with a '>\t  ' code case, and the AC2 wording is corrected to the lookahead.
  - **Verify:** manual mutation.py run kills the BG1918 mutant named in this criterion
- [ ] **AC8** BG1929: `verify_ac`: the reflowed comment and docstring lines are pinned, and a bare '-' (stdin) after -e is named in tests and reference-verify.md.
  - **Verify:** manual mutation.py run kills the BG1929 mutant named in this criterion
- [ ] **AC9** BG1946: FootprintAgreementMutantTests gains a bracketed-comma case.
  - **Verify:** manual mutation.py run kills the BG1946 mutant named in this criterion
- [ ] **AC10** BG1939: transition.py ~619 date pattern word boundaries are pinned (leading and trailing \b mutants).
  - **Verify:** manual mutation.py run kills the BG1939 mutant named in this criterion
- [ ] **AC11** BG1922: lessons close: thematic-break {2,} against {1,}, trailing-blank, star-list-then-break marker mutants are killed and the real-markdownlint branch is exercised.
  - **Verify:** manual mutation.py run kills the BG1922 mutant named in this criterion
- [ ] **AC12** BG1931: `reconcile._same_dep_set` equality is pinned with a strict-subset held cell.
  - **Verify:** manual mutation.py run kills the BG1931 mutant named in this criterion
- [ ] **AC13** BG1928: `critic.round_refusal` standing-REJECT `fresh_admits` branch is pinned.
  - **Verify:** manual mutation.py run kills the BG1928 mutant named in this criterion
- [ ] **AC14** BG1905: lessons fence regex mutants not already pinned by BG1950 (confirm which survive; BG1950 pinned longer closer, indent cap, one-backtick opener, closer info string) are killed, closer trailing-space first.
  - **Verify:** manual mutation.py run kills the BG1905 mutant named in this criterion
- [ ] **AC15** BG1927: gate.py list-close conditions (depth < `list_depth`, fence, comment) in the non-blank list-close test are pinned.
  - **Verify:** manual mutation.py run kills the BG1927 mutant named in this criterion
- [ ] **AC16** BG1944: three blank lines before ValidateScopeLabelTests in `test_gate.py` are collapsed.
  - **Verify:** manual mutation.py run kills the BG1944 mutant named in this criterion
- [ ] **AC17** BG1924: fragment and docstring wording is narrowed to the fingerprint path or the code widened to match.
  - **Verify:** manual mutation.py run kills the BG1924 mutant named in this criterion

- [ ] **AC18** BG1884 round four: the greedy fence-body mutant (a fence closed on the last closing line below its opener rather than the first: the `while closer[close] < width` scan in `_code_spans`, lessons.py ~292, which BG1960 put in place of `_CODE_SPAN_RE`'s lazy `(?:.*?\n)??` body) is killed: a body with a bare placeholder between two closed fences is pinned as refused.
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_lessons_placeholders.py::EmptyFenceTests::test_a_placeholder_between_two_closed_fences_is_refused
  - **Verified:** yes (2026-12-14)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-13 | sdlc-studio | Filed |
| 2026-12-14 | orchestrator | AC18 added: the greedy fence-body mutant BG1884's round-four review found surviving |
| 2026-12-16 | sdlc-studio | BG1968: AC18 names the fence close scan in `_code_spans` that replaced `_CODE_SPAN_RE`; Affects adds test_retitle_refs.py, which pins BG1918 AC2 |
