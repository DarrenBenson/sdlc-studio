#!/usr/bin/env python3
"""Detect diagnostics that escaped to the console during a PASSING test run.

A green suite must say nothing. When a test feeds a tool a deliberately-bad fixture and
lets the tool's complaint reach the console, a fully green run prints lines that read like
failures - and that trains every reader, human and agent, to skim past `error`. Skimming
past `error` is the exact reflex that lets a real one through. A signal you cannot
distinguish from noise is not a signal.

The first version of this guard matched one shape: `ERROR` or `WARN` followed by an
absolute path. Measured against this repo's own suite it caught 0 of 283 leaked lines,
because the leaks are lowercase `error:`, `warning:`, `usage:`, and tool-prefixed
messages like `gh issue create failed:`. Matching one shape of a defect is not far off
matching none.

The hard part is not catching leaks, it is NOT catching the runner. unittest's own output
- progress dots, rules, `Ran N tests`, `OK`, `FAILED`, and a failure's own traceback and
`AssertionError` text - must never fire, or the gate cries wolf on every green run and
gets switched off. So the runner's vocabulary is excluded first, and detection is anchored
to the start of a line: prose that merely contains the word "error" is not a leak.
"""
from __future__ import annotations

import re

#: unittest's own output. Checked FIRST, so every entry here is a hole: whatever this
#: swallows is invisible to the gate for ever. Two earlier entries were exactly that -
#: `\s.*` excluded ANY indented line, and `\w*(?:Error|...)` had a `\w*` matching empty,
#: so indenting or capitalising a leak disarmed the check. Two real leaks in this repo's
#: own suite were invisible for the first reason alone.
#:
#: Entries are matched on SHAPE, never on a word: the runner's failure header is `NAME
#: (dotted.path)`, which no tool's prose looks like, whereas the bare word `ERROR:` is
#: something tools print constantly.
#:
#: There are deliberately no traceback entries. This check runs ONLY over a run that
#: already exited 0, and a passing run has no traceback to exclude. Excluding for a case
#: that cannot arise is how the two holes above got in.
_RUNNER = re.compile(
    r"""^(?:
          [.sFExX]*                                  # progress dots / status chars
        | -{3,} | ={3,}                              # the rules between blocks
        | Ran\ \d+\ tests?\b.*
        | OK(?:\ \(.*\))?
        | FAILED(?:\ \(.*\))?
        | (?:FAIL|ERROR):\ \S+\ \([\w.]+\)           # the runner naming a test, by shape
        | \w+(?:Error|Exception|Warning):\ .*        # an exception repr: \w+ is NOT optional
        )$""",
    re.VERBOSE)

#: A diagnostic a tool wrote. Anchored at column 0, because an escaped diagnostic is
#: printed at the start of a line while prose mentioning the word is not.
_LEAK = re.compile(
    r"""^(?:
          (?:ERROR|WARN|WARNING)\s+/     # the original shape: level then an absolute path
        | (?:error|warning|usage|note|fatal|refused):\s
        | [a-z][a-z0-9_.-]*:\s                 # any `tool: message` prefix, alarm word or not
                                               # - a PASSING suite is silent, so a tool
                                               # announcing itself at all is the leak; the
                                               # earlier form demanded an alarm word and so
                                               # missed `capacity: this batch does not fit`
        | (?:failed|could\ not|unable\ to)\s
        | .*\b(?:failed|refused|blocked|skipped):\s
        | issue\ \#\d+\ not\ found
        )""",
    re.VERBOSE | re.IGNORECASE)


def leaked_lines(text: str) -> list[str]:
    """The diagnostic lines in `text` that a green run should not have printed.

    unittest writes its progress dots without a newline, so an escaped print lands on the
    SAME line as them - `...........gh issue create failed: denied` is the usual shape, not
    a clean line. The dots are stripped before matching so the leak is judged on its own
    text, and a line that is nothing but dots falls away rather than counting as one.

    The runner check runs on the RAW line, before stripping: `FAILED (failures=2)` begins
    with a character that is also a progress marker, and stripping first would maim it.
    """
    out = []
    for line in text.splitlines():
        if not line.strip():
            continue
        if _RUNNER.match(line):
            continue
        # Leading progress dots AND leading whitespace are both stripped before matching.
        # An escaped print often lands mid-dots, and an indented one is still a leak -
        # excluding indented lines wholesale is what hid two real ones.
        stripped = line.lstrip(".").lstrip()
        if not stripped:
            continue
        if _RUNNER.match(stripped):   # a runner line that was merely indented
            continue
        if _LEAK.match(stripped):
            out.append(stripped)
    return out


def within_baseline(count: int, baseline: int | None) -> bool:
    """True when `count` does not exceed the grandfathered `baseline`.

    A ratchet, not an amnesty. Demanding zero before the gate may run at all is why this
    guard currently runs nowhere: the debt is 283 lines and no one pays that to switch a
    check on. Recording the count freezes it - the gate fails the moment a change adds a
    leak - and the number is visible in the repo rather than implied. With no baseline
    recorded, nothing is tolerated: a project adopting this clean must not inherit an
    allowance it never asked for.
    """
    if baseline is None:
        return count == 0
    return count <= baseline


TOTAL_KEY = "_total"


def read_budget(path) -> dict[str, int]:
    """The per-module leak budget: `{"_total": N, "<test module>": n, ...}`.

    A missing or unreadable file is refused LOUDLY (exit 2 with the path named), never read as
    "no budget" - a silent fall-back to any absolute number would re-admit the check this budget
    replaces the moment the file is mistyped or moved. Keys beginning with `_` other than
    `_total` may hold a string, so the file can carry its own explanation (`_note`)."""
    import json
    from pathlib import Path as _P
    fp = _P(path)
    try:
        raw = json.loads(fp.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        print(f"test-noise: the budget file {fp} cannot be read ({exc}) - REFUSED. There is no "
              f"fall-back: name the file, or record one with every module measured alone plus "
              f"`{TOTAL_KEY}` for the full run.", file=__import__("sys").stderr)
        raise SystemExit(2)
    problems = budget_shape_problems(raw)
    if problems:
        print(f"test-noise: {fp} is not a budget - REFUSED: {'; '.join(problems)}",
              file=__import__("sys").stderr)
        raise SystemExit(2)
    return {k: v for k, v in raw.items() if not (k.startswith("_") and k != TOTAL_KEY)}


def budget_shape_problems(raw) -> list[str]:
    """Why `raw` is not a budget, or an empty list: an object of non-negative integers carrying
    `_total`, where a `_`-prefixed key other than `_total` may hold a note string."""
    if not isinstance(raw, dict):
        return [f"expected an object, found {type(raw).__name__}"]
    out = []
    if TOTAL_KEY not in raw:
        out.append(f"no `{TOTAL_KEY}` entry")
    for k, v in raw.items():
        if k.startswith("_") and k != TOTAL_KEY:
            if not isinstance(v, str):
                out.append(f"`{k}` must be a note string")
        elif isinstance(v, bool) or not isinstance(v, int) or v < 0:
            out.append(f"`{k}` must be a non-negative integer, found {v!r}")
    return out


def budget_for(budget: dict[str, int], selection: list[str] | None) -> tuple[int, str]:
    """`(ceiling, how)` for a run: the SUM of the selected modules' entries, or `_total` for a
    full run.

    Attribution is by sum over the selection: one `unittest` process does not say which module
    printed a leaked line, so a per-module promise would be one the script cannot keep. The
    bound this leaves - a module's overrun masked by another's slack within the same selection
    - is stated here rather than hidden. A module with NO entry contributes ZERO, so a new or
    renamed module cannot arrive carrying a leak nobody recorded. `_total` is the measured
    full-run figure, separate from the sum: the entries need not add up to it - a module measured
    alone prints any import-time leak once (a couple of lines here), and an entry may be held at
    a state-independent figure where the module once printed this clone's state (BG0647, fixed) - and a
    selection of EVERY module is still held to the sum, not `_total`."""
    if selection is None:
        return budget[TOTAL_KEY], f"the recorded full-run total of {budget[TOTAL_KEY]}"
    parts, missing = [], []
    for mod in selection:
        if mod in budget:
            parts.append(f"{mod}={budget[mod]}")
        else:
            missing.append(mod)
    ceiling = sum(budget.get(m, 0) for m in selection)
    how = f"the summed budget of {ceiling} over {len(selection)} selected module(s) ({', '.join(parts) or 'none recorded'})"
    if missing:
        how += f"; no entry, contributing zero: {', '.join(missing)} - record an entry at zero or capture its leaks"
    return ceiling, how


def verdict(count: int, budget: dict[str, int], selection: list[str] | None) -> tuple[bool, int, str]:
    """`(ok, ceiling, how)`: the one rule both boundaries judge a green run by. A run that leaked
    `count` lines is within its budget when `count` does not exceed `budget_for(budget, selection)`.
    tools/skill-tests.sh (CI's unittest run) reaches it through `main`, and tools/run-suite.sh
    --noise-gate (the push's pytest run) through `judge_pytest_log`."""
    ceiling, how = budget_for(budget, selection)
    return count <= ceiling, ceiling, how


#: The pytest plugin the push's noise gate arms, written to a directory by `write_pytest_plugin`.
#: It disarms itself as it loads: the tests see the environment they see without it, so a pytest a
#: test starts is never armed and a fixture suite's output is never counted as this tree's.
PYTEST_PLUGIN_NAME = "sdlc_green_noise"
PYTEST_PLUGIN_SOURCE = r'''"""What each test printed while pytest captured it, for tools/run-suite.sh --noise-gate."""
import json
import os

_LOG = os.environ.pop("SDLC_GREEN_NOISE_LOG", "")
_HERE = os.path.dirname(os.path.abspath(__file__))
_kept = [p for p in os.environ.get("PYTEST_PLUGINS", "").split(",") if p.strip() not in ("", __name__)]
os.environ["PYTEST_PLUGINS"] = ",".join(_kept)
if not _kept:
    del os.environ["PYTEST_PLUGINS"]
_kept = [p for p in os.environ.get("PYTHONPATH", "").split(os.pathsep) if p and os.path.abspath(p) != _HERE]
os.environ["PYTHONPATH"] = os.pathsep.join(_kept)
if not _kept:
    del os.environ["PYTHONPATH"]
_root, _files, _printed, _given = "", set(), [], []


def pytest_configure(config):
    # What this run was given, a node id cut to its path: whether the runs between them were given
    # every module is what makes them a full run rather than a selection.
    global _root, _given
    _root = str(config.rootpath)
    here = str(config.invocation_params.dir)
    _given = [os.path.realpath(os.path.join(here, str(a).split("::", 1)[0])) for a in config.args]


def pytest_runtest_logreport(report):
    # Only this phase's own sections: a later phase's report repeats the earlier phases' output.
    path = os.path.realpath(os.path.join(_root, report.nodeid.split("::", 1)[0]))
    _files.add(path)
    own = (f"Captured stdout {report.when}", f"Captured stderr {report.when}")
    text = "".join(content for name, content in report.sections if name in own)
    if text:
        _printed.append({"file": path, "test": report.nodeid, "when": report.when, "text": text})


def pytest_sessionfinish(session, exitstatus):
    if not _LOG or hasattr(session.config, "workerinput"):
        return
    with open(_LOG, "a", encoding="utf-8") as fh:      # appended: the serial phase follows the parallel
        fh.write(json.dumps({"files": sorted(_files), "given": _given}) + "\n")
        for rec in _printed:
            fh.write(json.dumps(rec) + "\n")
'''


def write_pytest_plugin(directory) -> str:
    """Write the capture plugin into `directory` and return its path."""
    from pathlib import Path as _P
    path = _P(directory) / f"{PYTEST_PLUGIN_NAME}.py"
    path.write_text(PYTEST_PLUGIN_SOURCE, encoding="utf-8")
    return str(path)


def judge_pytest_log(log, root, budget_rel: str = "tools/test-noise-baseline.json") -> tuple[int, str]:
    """Judge what the capture plugin recorded in `log` for the project at `root`: `(exit code, report)`.

    A full run, one whose pytest runs were given every skill test module between them, answers to
    `_total` alone, as tools/skill-tests.sh's full run does; a selected run holds each module to its
    entry and the run to the sum over the selection. Only a module that leaked a line is counted."""
    import json
    import os
    from pathlib import Path as _P
    log, root = _P(log), _P(root)
    budget = read_budget(root / budget_rel)
    tests = os.path.realpath(root / ".claude" / "skills" / "sdlc-studio" / "scripts" / "tests") + os.sep
    ran, given, whole, leaks = set(), set(), False, {}
    for line in (log.read_text(encoding="utf-8").splitlines() if log.exists() else []):
        rec = json.loads(line)
        if "files" in rec:
            ran.update(f for f in rec["files"] if f.startswith(tests))
            for path in rec.get("given", []):
                if tests.startswith(path.rstrip(os.sep) + os.sep):
                    whole = True                # the tests directory itself, or one holding it
                elif path.startswith(tests):
                    p = _P(path)
                    given.update(q.stem for q in p.rglob("test_*.py")) if p.is_dir() else given.add(p.stem)
        elif rec["file"].startswith(tests):
            printed = leaked_lines(rec["text"])
            if printed:                         # a module that printed only prose leaked nothing
                leaks.setdefault(_P(rec["file"]).stem, []).extend(printed)
    if not ran and list(_P(tests).glob("test*.py")):
        return 1, (f"  [FAIL] green-run noise gate - no pytest run reported a test under {tests}, so "
                   f"there was nothing to judge and silence cannot be claimed")
    full = whole or {p.stem for p in _P(tests).glob("test_*.py")} <= given
    count = sum(map(len, leaks.values()))
    ok, ceiling, how = verdict(count, budget, None if full else sorted(given))
    # a selection also holds each module to its own entry, since this run knows who printed what
    over = {} if full else {m: ln for m, ln in sorted(leaks.items()) if len(ln) > budget.get(m, 0)}
    if not over and ok:
        return 0, (f"  [PASS] green-run noise gate - {count} diagnostic line(s) from {len(leaks)} skill test "
                   f"module(s), within {how} ({budget_rel})")
    scope = "full run" if full else f"run selected to {len(given)} module(s)"
    out = [f"  [FAIL] green-run noise gate - a PASSING {scope} printed {count} diagnostic line(s), "
           f"above its budget in {budget_rel}:"]
    for mod, lines in over.items():
        out.append(f"    {mod}: {len(lines)} diagnostic line(s), above its budget of {budget.get(mod, 0)}")
        out.extend(f"      {text}" for text in lines[:3])
    if not ok:
        ranked = sorted(leaks.items(), key=lambda kv: (-len(kv[1]), kv[0]))
        out.append(f"    the run: {count} diagnostic line(s), above {how}")
        out.append(f"    leaked by {len(ranked)} module(s): " + ", ".join(f"{m} {len(ln)}" for m, ln in ranked))
        for mod, lines in ranked[:3]:
            out.extend(f"      {mod}: {text}" for text in lines[:2])
    out.append("  fix: capture the output in the test (contextlib.redirect_stdout/redirect_stderr) and assert "
               "on it; lower an entry as leaks are captured, never raise one")
    return 1, "\n".join(out)


def judge_shard_logs(directory, shards: int, root, budget_rel: str = "tools/test-noise-baseline.json") -> tuple[int, str]:
    """Judge the records of a sharded run as one: `(exit code, report)`.

    Each shard's capture plugin wrote a `printed.jsonl` under `directory` (one per shard, in a
    folder of its own or beside the others) and judged nothing. The records are read together, so
    shards whose runs between them were given every skill test module are a full run held to
    `_total` alone: the verdict an unsharded run of the same tests gets, and a union over `_total`
    is refused though each shard alone is under it. Fewer records than `shards` is refused as
    unjudgeable, never judged as a selection: a missing shard's tests would read as silence."""
    from pathlib import Path as _P
    import tempfile
    logs = sorted(_P(directory).rglob("printed.jsonl")) if _P(directory).is_dir() else []
    if shards < 1 or len(logs) < shards:
        return 1, (f"  [FAIL] green-run noise gate - {len(logs)} shard record(s) under {directory} for "
                   f"{shards} shard(s), so the run cannot be judged whole and the missing shard's tests "
                   f"must not read as silence")
    with tempfile.TemporaryDirectory() as tmp:
        joined = _P(tmp) / "printed.jsonl"
        joined.write_text("".join(f.read_text(encoding="utf-8") for f in logs), encoding="utf-8")
        return judge_pytest_log(joined, root, budget_rel)


def budget_check(path) -> list[str]:
    """Shrink-only, against the committed version: an entry may only fall or vanish, `_total`
    may only fall, and a NEW entry may only be zero. Returns the refusals (empty means ok).

    Compared with `git -C <dir> show HEAD:./<name>`, where the previous state lives; a file
    with no committed version passes (its introduction), a directory that is not inside a work
    tree is REFUSED rather than read as "no committed version", because a run from an export
    would otherwise pass shrink-only unconditionally, and a committed version that is not a
    budget is refused by name. Read from the WORKING file, as every other working-tree lane is:
    a raise staged beside a lowered working copy passes this check and is caught at the next
    commit, the bound the repo-writes lane already states for the tree."""
    import os
    import subprocess
    from pathlib import Path as _P
    fp = _P(path).resolve()
    working = read_budget(fp)
    env = {**os.environ, "LC_ALL": "C"}   # the probe below is by exit code, never by localised text
    probe = subprocess.run(["git", "-C", str(fp.parent), "rev-parse", "--is-inside-work-tree"],
                           capture_output=True, text=True, check=False, env=env)
    if probe.returncode != 0 or probe.stdout.strip() != "true":
        return [f"{fp.parent} is not inside a git work tree, so shrink-only cannot be judged - REFUSED"]
    cp = subprocess.run(["git", "-C", str(fp.parent), "show", f"HEAD:./{fp.name}"],
                        capture_output=True, text=True, check=False, env=env)
    if cp.returncode != 0:
        return []   # no committed version: the file is being introduced
    import json
    try:
        committed = json.loads(cp.stdout)
    except ValueError as exc:
        return [f"the committed {fp.name} is not JSON ({exc}) - REFUSED rather than read as no committed version"]
    shape = budget_shape_problems(committed)
    if shape:
        return [f"the committed {fp.name} is not a budget ({'; '.join(shape)}) - REFUSED"]
    committed = {k: v for k, v in committed.items() if not (k.startswith("_") and k != TOTAL_KEY)}
    problems = []
    for key, value in working.items():
        was = committed.get(key)
        if was is None:
            if key != TOTAL_KEY and value > 0:
                problems.append(f"new entry {key}={value}: a new module is held to ZERO - capture its leaks or record 0")
        elif value > was:
            problems.append(f"{key} raised {was} -> {value}: the budget may only fall - capture the leak instead")
    return problems


def main(argv: list[str] | None = None) -> int:
    import argparse
    import sys
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--baseline", type=int, default=None,
                   help="the grandfathered leak count; absent means zero is required")
    p.add_argument("--budget", default=None,
                   help="the per-module budget file; with it the ceiling is the sum over --select, "
                        "or `_total` for a full run, and --baseline is ignored")
    p.add_argument("--select", nargs="*", default=None,
                   help="the test modules this run was selected to (basenames without .py); "
                        "absent with --budget means a full run held to `_total`")
    p.add_argument("--budget-check", default=None, metavar="FILE",
                   help="compare FILE with its committed version and exit non-zero if any entry "
                        "rose or a new entry is above zero; reads no run")
    p.add_argument("--pytest-plugin", default=None, metavar="DIR",
                   help="write the pytest capture plugin the push's noise gate arms into DIR and "
                        "print its module name; reads no run")
    p.add_argument("--judge-pytest", default=None, metavar="LOG",
                   help="judge the record the capture plugin wrote to LOG, for the project at --root")
    p.add_argument("--judge-shards", default=None, metavar="DIR",
                   help="judge the records of a sharded run under DIR (each shard's printed.jsonl) "
                        "as one full run; needs --shards")
    p.add_argument("--shards", type=int, default=0,
                   help="--judge-shards: how many shard records the run must have")
    p.add_argument("--root", default=".", help="the project --judge-pytest and --judge-shards judge")
    args = p.parse_args(argv)
    if args.pytest_plugin:
        write_pytest_plugin(args.pytest_plugin)
        print(PYTEST_PLUGIN_NAME)
        return 0
    if args.judge_shards:
        rc, report = judge_shard_logs(args.judge_shards, args.shards, args.root)
        print(report)
        return rc
    if args.judge_pytest:
        rc, report = judge_pytest_log(args.judge_pytest, args.root)
        print(report)
        return rc
    if args.budget_check:
        problems = budget_check(args.budget_check)
        for line in problems:
            print(f"test-noise budget-check: {line}", file=sys.stderr)
        return 1 if problems else 0
    text = sys.stdin.read()
    leaks = leaked_lines(text)
    if args.budget:
        ok, ceiling, how = verdict(len(leaks), read_budget(args.budget), args.select)
        if ok:
            if leaks:
                print(f"test-noise: {len(leaks)} leaked line(s), at or under {how} - declared "
                      f"debt, not a new leak", file=sys.stderr)
            return 0
        print(f"\ntest-noise: a PASSING run printed {len(leaks)} diagnostic line(s), above {how} "
              f"(recorded in {args.budget} - lower an entry as leaks are captured, never raise one):",
              file=sys.stderr)
        for line in leaks[:5]:
            print(f"  {line}", file=sys.stderr)
        print("\nfix: wrap the call in contextlib.redirect_stdout/redirect_stderr and assert on\n"
              "     the captured text. A green suite must say nothing, or a real error hides in\n"
              "     the noise.", file=sys.stderr)
        return 1
    if within_baseline(len(leaks), args.baseline):
        if leaks:
            print(f"test-noise: {len(leaks)} leaked line(s), at or under the recorded "
                  f"baseline of {args.baseline} - declared debt, not a new leak",
                  file=sys.stderr)
        return 0
    print(f"\ntest-noise: a PASSING run printed {len(leaks)} diagnostic line(s), above the "
          f"baseline of {args.baseline if args.baseline is not None else 0}:", file=sys.stderr)
    for line in leaks[:5]:
        print(f"  {line}", file=sys.stderr)
    print("\nfix: wrap the call in contextlib.redirect_stdout/redirect_stderr and assert on\n"
          "     the captured text. A green suite must say nothing, or a real error hides in\n"
          "     the noise.", file=sys.stderr)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
