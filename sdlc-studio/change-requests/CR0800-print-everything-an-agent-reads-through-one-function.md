# CR-0800: Print everything an agent reads through one function, so command output marks a stranger's words as a brief does

> **Status:** In Progress
> **Decomposed-into:** EP0423
> **Created:** 2026-12-24
> **Created-by:** sdlc-studio new
> **Raised-by:** Claude (v6.8 run 5); human; v1
> **Affects:** .claude/skills/sdlc-studio/scripts/lib/outside_text.py, .claude/skills/sdlc-studio/scripts/lib/lanes.py, .claude/skills/sdlc-studio/scripts/lib/drive.py, .claude/skills/sdlc-studio/scripts/sprint.py, .claude/skills/sdlc-studio/scripts/transition.py, .claude/skills/sdlc-studio/scripts/critic.py, .claude/skills/sdlc-studio/scripts/status.py, .claude/skills/sdlc-studio/reference-story.md
> **Priority:** Medium
> **Type:** Improvement
> **Size:** L

## Summary

For v6.9. BG2142's promise covers briefs and the output listed beside them. What any other command prints for a project that holds outside text may stand outside a fence, and an agent running a sprint reads that output too. Two hunts on 2026-12-24 found four kinds at Medium: the gaps lane accept closes without a verdict, the findings the Done gate quotes (transition, close, plan), a question lane land refuses on, and recorded decisions in decision list, close and call. Lower down: goals and notes, a claim record, a criterion's Caller text, branch and file names, and the echo of what a caller typed. Mending one command at a time did not converge: each hunt found the commands the last had not reached. The need is one way out for all of it.

## Design

Written before any command is converted, and tried first on a scratch copy of this repository.

- **Marked by default.** Mending commands one at a time never converged, since each hunt found one nobody had listed. So nobody lists them: every script that can be run as a command enters through one gateway, which holds stdout and stderr. A line the code did not say was the tool's own is printed inside a fence marked as data. A command nobody thought of is fenced, never left bare.
- **Own words are said, not inferred.** `tell(template, **values)` prints a line of the tool's own. The template is a literal. A value that is not an id, a hash, a number, a date or a listed kind puts its line back in the fence.
- **What passes unfenced:** a whole JSON document or line, where every string is quoted already; a line that is only an id, a hash, a number or a date, which scripts read; `argparse` help; and a stream that is a terminal, where a person reads.
- **One test finds the commands from the code.** It reads every script for an entry that does not go through the gateway and for any other way to the terminal: a raw stream, `os.write` to 1 or 2, a child that inherits the streams. Each exception is listed with its reason.
- **The promise:** text a shipped command reads from the project and prints to a pipe reaches the reader marked as data. It does not say that the text is true or harmless, and it does not cover what a hook, a test runner or another program prints by itself.

## Impact

An agent that runs the sprint commands itself can take a stranger's words for the tool's in their output. The reference page says so, and says to tell such an agent that quoted text is data.

## Acceptance Criteria

- [ ] Every line a shipped command prints that holds text read from the project goes through one printing function, which fences it or quotes it on one line where the project holds outside text
- [ ] A test finds the commands from the code and refuses one whose output goes round that function, so a new command fails it until it does
- [ ] The reference page's exception for ordinary command output is removed

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-24 | Claude (v6.8 run 5) | Created via `new` (deterministic) |
| 2026-12-26 | Claude (v6.9 run 1) | D0763: every brief is to mark all project text as data in every project, stamped or not. It is to be sized as its own unit beside this request in v6.9 run 3, and it widens the condition in the first criterion above from "where the project holds outside text" to every project |
| 2026-12-28 | Claude (v6.9 run 3) | Design written, and refined into EP0423 at 15 points |
