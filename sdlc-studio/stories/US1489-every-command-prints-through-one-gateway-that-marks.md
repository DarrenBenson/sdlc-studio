# US1489: Every command prints through one gateway that marks what it was not told is the tool's own

> **Status:** Ready
> **Risk-class:** high
> **Delivers:** CR0800
> **Created:** 2026-12-28
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Affects:** .claude/skills/sdlc-studio/scripts/lib/outside_text.py, .claude/skills/sdlc-studio/scripts/, .claude/skills/sdlc-studio/scripts/gate.py, .claude/skills/sdlc-studio/reference-story.md, .claude/skills/sdlc-studio/scripts/tests/test_output_gateway.py, changelog.d/US1489.md
> **Epic:** EP0423
> **Points:** 5
> **Persona:** Abena Osei

## User Story

**As a** head of engineering in an audited organisation
**I want** Every command prints through one gateway that marks what it was not told is the tool's own
**So that** Abena Osei's End goal 2 is served: Every specification and every change names an accountable person, not 'the agent' (CR0800 delivers it)

## Acceptance Criteria

### AC1: Every command goes through the gateway

- **Given** the shipped scripts as they stand in the tree
- **When** a test finds from the code every script that can be run as a command, and every place that could reach the terminal another way (a raw stream, `os.write` to 1 or 2, a child process that inherits the streams)
- **Then** each command is entered through the gateway and each such place is on a short list that gives its reason; a new script or a new such place fails the test until it is entered or listed
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_output_gateway.py::EveryCommandTests::test_no_command_goes_round_the_gateway

### AC2: What is not marked as the tool's own is data

- **Given** a command that prints a project's title, finding, file name or a child's output, on stdout or stderr, in a refusal or a traceback included
- **When** its output is read through a pipe
- **Then** the text stands inside a fence marked as data that nothing in it can close, hidden characters are escaped, and the two streams' fences never overlap when they are read as one
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_output_gateway.py::MarkingTests::test_unmarked_output_is_fenced_on_both_streams

### AC3: What a program reads is unchanged

- **Given** output that is one JSON document or JSON lines, and a line that is only an id, a hash, a number or a date
- **When** it is read through a pipe
- **Then** it is printed as before, with no fence, so a script that reads it still does
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_output_gateway.py::MarkingTests::test_json_and_bare_values_are_printed_as_they_were

### AC4: A person at a terminal sees no fence

- **Given** a stream that is a terminal
- **When** a command prints to it
- **Then** the output has no fence and hidden characters are still escaped
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_output_gateway.py::MarkingTests::test_a_terminal_gets_no_fence

### AC5: The page says what is marked

- **Given** the external text section of the story page
- **When** it is read
- **Then** the exception for ordinary command output is gone, and the page says what the gateway marks, what it leaves (JSON, bare values, a terminal, text a hook or another program prints) and that data inside a fence may still be wrong or hostile
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_output_gateway.py::PageTests::test_the_page_states_the_promise_and_its_limits

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-28 | sdlc-studio | Created via `new` (deterministic) |
| 2026-12-28 | Claude (v6.9 run 3) | Groomed for the run |
