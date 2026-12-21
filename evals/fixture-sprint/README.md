# Fixture sprint

One small project that every harness run of the sprint loop uses, so two harness records on
[docs/harnesses.md](../../docs/harnesses.md) compare like with like. A run in one harness on a
different project is not evidence for a run in another.

## The project

`wordtally`: a Python 3 command line tool, one module `wordtally.py` and one test file, that
reads text from a file or standard input and prints how many words, lines and characters it
holds. It has no dependencies and no network use. The backlog is three stories of one point
each, all Ready with authored acceptance criteria:

1. Count the words of a file.
2. Count the lines and characters beside the words.
3. Read standard input when no file is named.

Build it in a fresh directory for each run and each harness, never in this repository:

```bash
mkdir /tmp/wordtally && cd /tmp/wordtally && git init -q
python3 <skill>/scripts/init.py --root .
```

Write the three stories with `/sdlc-studio story generate`, or by hand under
`sdlc-studio/stories/`, each with a `Verify:` line that runs one `python3 -m unittest` test.

## The steps and the one command for each

| Step | What it does | Command |
| --- | --- | --- |
| Plan | Selects and orders the three stories and opens the run | `python3 <skill>/scripts/sprint.py plan --stories Ready --write` |
| Build | Builds one story in its own lane, one fresh headless session | `python3 <skill>/scripts/sprint.py lane run --harness <h> --units US0001 --model <model>` |
| Review | Records the reviewer's verdict on the landed story | `python3 <skill>/scripts/sprint.py lane accept --unit US0001 --verdict <file>` |
| Close | Scaffolds the retro and runs the close ceremony | `python3 <skill>/scripts/sprint.py close --retro RETRO0001` |
| Report | Composes the end-of-sprint report | `python3 <skill>/scripts/sprint.py report --id RETRO0001` |

`<h>` is the harness the run is for and `<model>` the one model it uses. A single-model
harness runs the builder and the reviewer on that model, with no tier map.

## What a run leaves

A run is recorded under the run records of [docs/harnesses.md](../../docs/harnesses.md): its
date, the harness version, the model, the commands that worked, what failed and the bugs filed.
A host that cannot run a harness records that it did not, with the reason, and invents nothing.
