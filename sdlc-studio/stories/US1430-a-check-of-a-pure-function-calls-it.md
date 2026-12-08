# US1430: A check of a pure function calls it directly instead of running a whole close or sprint, in the slowest modules by measured duration

> **Status:** Done
> **Depends on:** US1426
> **Risk-class:** elevated
> **Delivers:** CR0773
> **Created:** 2026-12-06
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Affects:** .claude/skills/sdlc-studio/scripts/tests/test_lean_goal_note_ratio_spelling.py, .claude/skills/sdlc-studio/scripts/tests/test_sprint.py
> **Epic:** EP0403
> **Points:** 3
> **Persona:** Abena Osei

## User Story

**As a** Abena Osei
**I want** A check of a pure function calls it directly instead of running a whole close or sprint, in the slowest modules by measured duration
**So that** CR0773 is delivered by work that can be planned and checked

### Targets (measured by the design pass, 2026-12-06)

Timed with `pytest --durations` at a load average of about 20 on 8 cores; at a load of about 12 a
stubbed close took 1.3 to 2 s, so read the figures as relative. Each target keeps its node id,
since each is stamped by a `Verify:` line.

| Test | Measured | What it runs | What it checks |
| --- | --- | --- | --- |
| `test_lean_goal_note_ratio_spelling.py::GoalNoteRatioSpellingTests` (4 tests) | 80.7 s (33.4, 21.3, 17.9, 8.0) | 18 stubbed `sprint close` runs | which ratios `sprint._note_ratios(note, measures)` reads |
| `test_sprint.py::UnansweredUnitHoldsTheCloseTests::test_done_fixed_and_rung_end_units_do_not_hold_the_close` | 44.7 s | 2 stubbed closes, then 1 direct predicate call | which units `sprint.unanswered_units` answers |
| `test_sprint.py::CloseRetroScaffoldTests::test_a_goal_derived_h1_carries_no_trailing_punctuation` | 12.7 s | 4 scaffold-and-stop closes | what `sdlc_md.heading_title` strips |

A profile of the 44.7 s test put 29.1 of its 39.4 s in 104 calls of `config.load_config`, each
re-parsing `templates/config-defaults.yaml` with PyYAML; `unanswered_units` itself took 0.11 s
over 5 calls. A direct call of the predicate skips both.

**Judged not targets** (kept as they are): `UnansweredUnitHoldsTheCloseTests::test_close_and_stop_name_the_same_unanswered_set`
(65.9 s, the slowest measured), because it pins that two entry points read one predicate
(deletion rule 2); every test in `test_lean_close.py` (27 s for 13 tests at the lower load),
because each judges the close's own behaviour, not a pure function, so `test_lean_close.py` leaves
Affects; and `CloseRefusalTests::test_goal_verdict_flag_requires_note` (7.7 s), an argument
refusal that must go through `main`, whose cost is the close's work before it validates its flags.
The YAML re-parse above is shipped code and outside this story.

The spelling module is shared with US1427, which removes its `GoalNoteRatioNumericTests`
binding; this story builds on that.

## Acceptance Criteria

### AC1: The ratio spellings are read off the parser, with one close left for the wiring

- **Given** `GoalNoteRatioSpellingTests`, whose four tests run 18 stubbed closes to learn which ratios a note quotes
- **When** each test calls `sprint._note_ratios(note, ["Tokens", "Minutes"])` over a subTest table of the notes it closes over today (a measure ratio beside `10x faster`; 1.7 and 1.4 in x, X and the multiplication sign; the four punctuation and singular shapes; a ratio three and four words after the name), and one close is kept that names a ratio written 1.4 with the multiplication sign against the page's 1.7x
- **Then** each docstring MUTANT is killed by the direct calls (HEAD's every-`Nx` parser, lower-case only, X without the multiplication sign, 9ec3d18d's whitespace-and-bare-number parser, a window of `{0,1}` or `{0,10}`), applied with `mutation.py run --edits` and recorded in the hand-in's mutants file; the kept close still names `1.4×` and `1.7x` in its warning; and the module runs exactly one close. Fails on: a parser check paying for a close per spelling, or a conversion that stops catching a parser mutant
- **Verify:** shell test "$(grep -c '_close(' .claude/skills/sdlc-studio/scripts/tests/test_lean_goal_note_ratio_spelling.py)" -le 1 && python3 -m pytest -q -p no:cacheprovider .claude/skills/sdlc-studio/scripts/tests/test_lean_goal_note_ratio_spelling.py::GoalNoteRatioSpellingTests
- **Verified:** yes (2026-12-08)

### AC2: Answered units are judged by the predicate, not by two closes

- **Given** `test_done_fixed_and_rung_end_units_do_not_hold_the_close`, which runs two stubbed closes to learn that Done, Fixed and rung-end units are answered and a Ready unit on a delivery rung is not
- **When** both close runs are replaced by `sprint.unanswered_units(root, state, "RETRO0001")` over the same two harnesses, as the test's third block already calls it
- **Then** the first harness returns no unanswered unit and the second returns `US0103` alone, the design-rung block is unchanged, and the three docstring MUTANTs (hold every unit not approved, skipping the REJECT check; Ready hard-coded as answering whatever the rung; delivered-terminal read as Done) are each killed and recorded. The close's own reading of the predicate stays pinned by `test_an_in_progress_unit_holds_the_close_through_the_stop_ship_step` and `test_close_and_stop_name_the_same_unanswered_set`. Fails on: a predicate check paying for two closes
- **Verify:** shell awk '/def test_done_fixed_and_rung_end_units_do_not_hold_the_close/{f=1;next} f&&/^    def /{f=0} f&&/_ua_close\(/{n++} END{exit n>0}' .claude/skills/sdlc-studio/scripts/tests/test_sprint.py && python3 -m pytest -q -p no:cacheprovider .claude/skills/sdlc-studio/scripts/tests/test_sprint.py::UnansweredUnitHoldsTheCloseTests::test_done_fixed_and_rung_end_units_do_not_hold_the_close
- **Verified:** yes (2026-12-08)

### AC3: The heading helper is checked directly, with one scaffold left for the wiring

- **Given** `test_a_goal_derived_h1_carries_no_trailing_punctuation`, which scaffolds four retros through `sprint close` to learn what a goal-derived H1 ends with, and `sdlc_md.heading_title`, which no test calls directly
- **When** a new test checks `sdlc_md.heading_title` over the four goals (full stop, question mark, ellipsis, trailing spaces) and the other marks the old test asserts on (comma, semicolon, colon, exclamation mark, the ellipsis character), and the old test keeps one scaffold close (the full-stop goal) to pin that the scaffold goes through the helper
- **Then** the new test fails if any mark survives the helper, the old test fails if the scaffold stops calling the helper (its BG0179 docstring's case), and each is recorded as a killed mutant. Fails on: a string helper checked through four closes, or a scaffold that builds its own heading again
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint.py::CloseRetroScaffoldTests::test_the_heading_helper_strips_every_trailing_mark .claude/skills/sdlc-studio/scripts/tests/test_sprint.py::CloseRetroScaffoldTests::test_a_goal_derived_h1_carries_no_trailing_punctuation
- **Verified:** yes (2026-12-08)

### AC4: The commit states the measured cost before and after, with no test lost

- **Given** US1426's per-test durations at the parent commit for the three targets
- **When** the unit is committed
- **Then** the commit message states each target's duration before and after from the same source, and the collected count of the two modules before and after (unchanged but for the one new heading test); every node a `Verify:` line names still exists and passes; and `tools/test-noise-baseline.json` is unchanged. Fails on: a speed claim with no measured before and after, or a conversion that drops a test
- **Verify:** shell git diff --quiet HEAD -- tools/test-noise-baseline.json && python3 -m pytest -q -p no:cacheprovider .claude/skills/sdlc-studio/scripts/tests/test_lean_goal_note_ratio_spelling.py .claude/skills/sdlc-studio/scripts/tests/test_sprint.py::CloseRetroScaffoldTests::test_the_heading_helper_strips_every_trailing_mark
- **Verified:** yes (2026-12-08)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-06 | sdlc-studio | Created via `new` (deterministic) |
| 2026-12-06 | design pass | Groomed: 4 criteria over 3 measured targets (6 tests, about 138 s measured, 24 closes down to 2). Affects drops test_lean_close.py: none of its 13 tests checks a pure function, and the spelling module's one kept close uses its fixture unchanged. Points held at 3. |
