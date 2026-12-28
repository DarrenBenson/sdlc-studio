"""The test budget `refine` and `sprint plan` print: each unit's tests by tier, what its check
is predicted to cost, and two warnings. All of it is advice: nothing here refuses anything, and
a fault in `budget` or `render` is said rather than raised.

A tier comes from the Verify line alone: its runner and the paths it names. A line the reader
cannot place is `other`.

A criterion is priced from recorded run times, and each price names its basis:

- recorded: its own time. Either every test its pytest selector names has one in
  `suite-durations.json` (written by `gate.py`'s test lanes), or `verify-report.json` holds a
  time for this very line, in `run_ms` or in a red criterion's `duration_ms`. Either is used
  only for a run `verify_ac.may_price` accepts.
- estimate: the median of the recorded times in the line's tier. Most are one test each.
- unpriced: neither. It is counted as not priced and adds nothing to the sum.

A `manual` line runs nothing, so it has no price.
"""
from __future__ import annotations

import json
import math
import posixpath
import re
import shlex
import statistics
from pathlib import Path

import verify_ac
from lib import outside_text, sdlc_md

TIERS = ("unit", "integration", "end-to-end", "other", "manual")
#: Where `verify_ac run` and `gate.py` leave their records, under the project root.
REPORT_REL = "sdlc-studio/.local/verify-report.json"
DURATIONS_REL = "sdlc-studio/.local/suite-durations.json"

#: A recorded figure above this is no time, and costs only its own entry.
_LONGEST = 10 ** 9
#: The most of a project's selector or spec names a warning quotes.
_QUOTE_LIMIT = 200
_PATH_RUNNERS = ("pytest", "vitest", "jest", "go")
_BROWSER_RUNNERS = ("playwright", "cypress")
_E2E_DIRS = {"e2e", "end-to-end", "end_to_end", "e2e_tests", "e2e-tests", "playwright", "cypress"}
_INTEGRATION_DIRS = {"integration", "integration_tests", "integration-tests"}
_E2E_NAME = re.compile(r"(^|[._-])e2e([._-]|$)")
_INTEGRATION_NAME = re.compile(r"\.(int|integration)\.(test|spec)\.|_integration_test\.go$")
_CODE_FILE = re.compile(r"\.(py|go|rs|rb|[cm]?[jt]sx?)$")
#: Flags that take the next word as their value, so that word is no path.
_VALUE_FLAGS = {
    "-k", "-m", "-p", "-c", "-o", "-n", "-t", "-g", "-j", "-run", "--run", "--testNamePattern",
    "--grep", "--grep-invert", "--project", "--config", "--deselect", "--ignore", "--rootdir",
    "--maxfail", "--timeout", "--browser", "--reporter", "--tb", "--workers", "--retries",
    "--shard", "--root", "--dir", "--environment", "--spec", "-count",
}
_FLAG_ALIASES = {"-g": "--grep", "--testNamePattern": "-t", "--run": "-run"}
#: Flags that change how a run prints or how hard it tries, and not which tests it runs.
_QUIET_FLAGS = {"-q", "-v", "-vv", "-s", "-x", "-rfEs", "--quiet", "--verbose", "--verbosity",
                "--tb", "--color", "--no-header", "--reporter", "--workers", "-j", "-n",
                "--retries", "--timeout", "--maxfail", "-count"}
#: Pytest flags under which a file's or a class's recorded total is still what the line runs.
_WHOLE_SELECTION = _QUIET_FLAGS - {"-x", "--maxfail"}
_PLACEHOLDER = re.compile(r"\{\{[^{}]*\}\}")
_OPERATOR = re.compile(r"[();<>|&]+")


# --- Reading one Verify line -----------------------------------------------------------------

def _shell_words(tail: str) -> list[str] | None:
    """The words of one plain command, or None for a pipe, a chain, a redirect or a bad quote."""
    lexer = shlex.shlex(tail, posix=True, punctuation_chars=True)
    lexer.whitespace_split = True
    try:
        words = list(lexer)
    except ValueError:
        return None
    return None if any(_OPERATOR.fullmatch(w) for w in words) else words


def _launched(words: list[str]) -> tuple[str, list[str]] | None:
    """`(runner, its arguments)` for a shell command that starts a test runner this reader
    knows, seen through `npx`, `pnpm`, `yarn`, `python -m`, `poetry run` and `uv run`."""
    for launcher in (("npx", "--no-install"), ("npx",), ("pnpm", "exec"), ("pnpm",), ("yarn",),
                     ("poetry", "run"), ("uv", "run"), ("python", "-m"), ("python3", "-m")):
        if tuple(words[:len(launcher)]) == launcher:
            words = words[len(launcher):]
            break
    if not words:
        return None
    runner, args = words[0].removeprefix("./").removeprefix("node_modules/.bin/"), words[1:]
    if runner in ("pytest", "jest"):
        return runner, args
    if runner == "vitest":
        return runner, args[1:] if args[:1] == ["run"] else args
    needs = {"go": "test", "playwright": "test", "cypress": "run"}.get(runner)
    if needs and args[:1] == [needs]:
        return runner, args[1:]
    return None


def read_line(verifier: str) -> dict | None:
    """The test run a Verify line starts, as `{"runner", "env", "paths", "options"}`, or None
    for a line that starts none this reader knows."""
    head, _, tail = verifier.strip().partition(" ")
    head, env = head.lower(), []
    if head == "shell":
        words = _shell_words(tail)
        while words and re.match(r"[A-Za-z_]\w*=", words[0]):
            env.append(words.pop(0))
        found = _launched(words) if words else None
        if found is None:
            return None
        runner, args = found
    elif head in _PATH_RUNNERS:
        runner = head
        try:
            args = shlex.split(tail)
        except ValueError:
            return None
        named = any(a in ("-t", "--testNamePattern") or a.startswith("--testNamePattern=")
                    for a in args)
        if runner in ("vitest", "jest") and args and not named:
            # the bare form: `verify_ac` reads the whole tail as a test name, never as a path
            return {"runner": runner, "env": env, "paths": [],
                    "options": [("-t", tail.strip().strip("\"'"))]}
    else:
        return None
    paths, options, i = [], [], 0
    while i < len(args):
        word = args[i]
        i += 1
        if not word.startswith("-") or word == "-":
            paths.append(_norm(word))
            continue
        flag, eq, value = word.partition("=")
        flag = _FLAG_ALIASES.get(flag, flag)
        if not eq and flag in _VALUE_FLAGS and i < len(args):
            value = args[i]
            i += 1
        if flag == "--spec":
            paths += [_norm(p) for p in value.split(",") if p]
        else:
            options.append((flag, value))
    return {"runner": runner, "env": env, "paths": paths, "options": options}


def _norm(word: str) -> str:
    """`word` with its path part written one way: `./a//b.py::T` reads as `a/b.py::T`."""
    path, sep, node = word.partition("::")
    return (posixpath.normpath(path) if path else path) + sep + node


def _path_tier(path: str, runner: str) -> str | None:
    *folders, name = path.partition("::")[0].lower().split("/")
    if runner == "go":
        folders.append(name)          # a Go target is a package folder
    if _E2E_DIRS.intersection(folders) or (_CODE_FILE.search(name) and _E2E_NAME.search(name)):
        return "end-to-end"
    if _INTEGRATION_DIRS.intersection(folders) or _INTEGRATION_NAME.search(name):
        return "integration"
    package = runner == "go" and ("/" in path or path.startswith(".")) and name != "..."
    if _CODE_FILE.search(name) or "unit" in folders or package:
        return "unit"
    return None


def tier_of(verifier: str) -> str:
    """One of `TIERS`, from the line alone."""
    if verify_ac._is_manual(verifier):
        return "manual"
    if verifier.strip().partition(" ")[0].lower() == "http":
        return "integration"
    run = read_line(verifier)
    if run is None:
        return "other"
    if run["runner"] in _BROWSER_RUNNERS:
        return "end-to-end"
    tiers = {_path_tier(p, run["runner"]) for p in run["paths"]}
    found = tiers.pop() if len(tiers) == 1 else None
    return found or "other"


def selector_key(verifier: str) -> str:
    """What a line runs, so that two spellings of one run are one key. A line that starts no
    known runner keeps `verify_ac.dup_group_key`, the duplicate-selector ratchet's identity."""
    run = read_line(verifier)
    if run is None:
        return verify_ac.dup_group_key(verifier)
    options = sorted({(f, v) for f, v in run["options"] if f not in _QUIET_FLAGS})
    return json.dumps([run["runner"], sorted(run["env"]), run["paths"], options])


def _specs(verifier: str) -> set[str]:
    """The end-to-end spec files a line names."""
    run = read_line(verifier)
    if run is None or tier_of(verifier) != "end-to-end":
        return set()
    out = set()
    for path in run["paths"]:
        path = re.sub(r"(:\d+)+$", "", path.partition("::")[0])
        if _CODE_FILE.search(path) or (run["runner"] == "go" and "/" in path):
            out.add(path)
    return out


# --- Recorded times --------------------------------------------------------------------------

def _seconds(value) -> float | None:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return None
    # compared before it is converted: an integer too large for a float raises on conversion
    return float(value) if 0 <= value <= _LONGEST else None


def _load(root: Path, rel: str, key: str, notes: list[str]) -> dict:
    """The `key` object of a record under `root`: empty when absent, and noted when unreadable."""
    path = root / rel
    if not path.exists():
        return {}
    try:
        # an integer of thousands of digits would otherwise fail the whole record's parse
        found = json.loads(path.read_text(encoding="utf-8"),
                           parse_int=lambda s: int(s) if len(s) < 20 else math.inf)[key]
        if isinstance(found, dict):
            return found
    except (OSError, ValueError, KeyError, TypeError, RecursionError):
        pass
    notes.append(f"{rel} could not be read, so no time in it is used")
    return {}


class Prices:
    """The recorded times of one project, each record read once."""

    def __init__(self, root: Path) -> None:
        self.notes: list[str] = []
        self.tests: dict[str, float] = {}       # a test, its class and its file
        self.runs: dict[tuple[str, str, str], float] = {}   # (unit file, criterion, line)
        pool: dict[str, list[float]] = {}
        nodes = _load(root, DURATIONS_REL, "tests", self.notes)
        for node, value in nodes.items():
            seconds = _seconds(value)
            if seconds is None:
                continue
            path, *parts = node.partition("[")[0].split("::")
            pool.setdefault(_path_tier(path, "pytest") or "other", []).append(seconds)
            keys = {"::".join([path, *parts[:n]]) for n in range(len(parts) + 1)} | {node}
            for key in keys:
                self.tests[key] = self.tests.get(key, 0.0) + seconds
        for stem, entry in _load(root, REPORT_REL, "stories", self.notes).items():
            if not isinstance(entry, dict):
                continue
            failures = entry.get("failures")
            for row in failures if isinstance(failures, list) else []:
                if isinstance(row, dict) and verify_ac.may_price(
                        row.get("exit_code"), row.get("kind"), row.get("vacuous"),
                        row.get("partly_skipped")):
                    self._keep(stem, row.get("ac"), row.get("verifier"), row.get("duration_ms"))
            times = entry.get("run_ms")     # written only for runs `may_price` accepted
            for ac, lines in times.items() if isinstance(times, dict) else []:
                for line, millis in lines.items() if isinstance(lines, dict) else []:
                    self._keep(stem, ac, line, millis)
        for (_, _, line), seconds in self.runs.items():
            pool.setdefault(tier_of(line), []).append(seconds)
        self.medians = {tier: statistics.median(times) for tier, times in pool.items()}

    def _keep(self, stem: str, ac, line, millis) -> None:
        millis = _seconds(millis)
        if millis and isinstance(ac, str) and isinstance(line, str):
            self.runs[(stem, ac, line)] = millis / 1000

    def _own(self, stem: str, ac: str, verifier: str) -> float | None:
        run = read_line(verifier)
        if (run and run["runner"] == "pytest" and run["paths"] and not run["env"]
                and all(f in _WHOLE_SELECTION for f, _ in run["options"])):
            times = [self.tests.get(p) for p in run["paths"]]
            if None not in times:
                return sum(times)
        return self.runs.get((stem, ac, verifier))

    def price(self, stem: str, ac: str, lines: list[str]) -> tuple[str, float | None]:
        """`(basis, seconds)` for one criterion, over the lines of it that run something."""
        basis, total = "recorded", 0.0
        for line in lines:
            seconds = self._own(stem, ac, line)
            if seconds is None:
                seconds, basis = self.medians.get(tier_of(line)), "estimate"
            if seconds is None:
                return "unpriced", None       # a part of a price is no price
            total += seconds
        return basis, total


# --- The budget ------------------------------------------------------------------------------

def _empty_cost() -> dict:
    return {"seconds": None, "recorded": {"criteria": 0, "seconds": 0.0},
            "estimate": {"criteria": 0, "seconds": 0.0}, "unpriced": 0}


def _add_price(cost: dict, basis: str, seconds: float | None) -> None:
    if basis == "unpriced":
        cost["unpriced"] += 1
        return
    cost[basis]["criteria"] += 1
    cost[basis]["seconds"] = round(cost[basis]["seconds"] + seconds, 3)
    cost["seconds"] = round((cost["seconds"] or 0.0) + seconds, 3)


def _read_unit(root: Path, unit: dict) -> dict:
    """One artefact read once: its criteria's authored Verify lines and whether it is open."""
    path = Path(unit["path"]) if unit.get("path") else None
    text = (sdlc_md.read_text_safe(path) or "") if path else ""
    kind = unit.get("type") or ("bug" if sdlc_md.norm_id(unit["id"]).startswith("BG") else "story")
    status = sdlc_md.canonical_status(sdlc_md.extract_field(text, "Status"),
                                      sdlc_md.status_vocab(kind, root))
    return {"id": unit["id"], "kind": kind, "stem": path.stem if path else "",
            "open": not sdlc_md.is_terminal_status(kind, status or ""),
            "criteria": _criteria_lines(text)}


def _criteria_lines(text: str) -> list[tuple[str, list[str]]]:
    """`(criterion, its authored Verify lines)`, a template's placeholder being none."""
    return [(b.ac_id, [v for v in b.verifiers
                       if v.strip() and not _PLACEHOLDER.fullmatch(v.strip())])
            for b in verify_ac.criteria_blocks(text)]


def _unit_row(unit: dict, prices: Prices) -> dict:
    tiers, cost, rows = dict.fromkeys(TIERS, 0), _empty_cost(), []
    for ac, lines in unit["criteria"]:
        for line in lines:
            tiers[tier_of(line)] += 1
        runs = [line for line in lines if not verify_ac._is_manual(line)]
        if not runs:
            continue
        basis, seconds = prices.price(unit["stem"], ac, runs)
        _add_price(cost, basis, seconds)
        rows.append({"ac": ac, "basis": basis,
                     "seconds": None if seconds is None else round(seconds, 3)})
    budgeted = any(lines for _, lines in unit["criteria"])
    return {"id": unit["id"], "budgeted": budgeted, "tiers": tiers, "cost": cost,
            "criteria": rows,
            "no_verify_line": sum(not lines for _, lines in unit["criteria"]) if budgeted else 0}


def _same_spec(one: str, other: str) -> bool:
    """One spec written two ways: `login.spec.ts` and `e2e/login.spec.ts`."""
    return one == other or one.endswith("/" + other) or other.endswith("/" + one)


def _spec_warnings(units: list[dict]) -> list[dict]:
    """Open stories where two or more criteria each have an end-to-end spec of their own: none
    of its specs is named by any other criterion."""
    out = []
    for unit in units:
        if unit["kind"] != "story" or not unit["open"]:
            continue
        per = [(ac, specs) for ac, lines in unit["criteria"]
               if (specs := set().union(*map(_specs, lines)))]
        alone = [(ac, specs) for i, (ac, specs) in enumerate(per)
                 if not any(_same_spec(x, y) for j, (_, others) in enumerate(per) if j != i
                            for x in specs for y in others)]
        if len(alone) > 1:
            out.append({"kind": "end-to-end-per-criterion", "unit": unit["id"],
                        "criteria": [ac for ac, _ in alone],
                        "specs": sorted(set().union(*(specs for _, specs in alone)))})
    return out


def _story_keys(root: Path) -> set[str]:
    """The `selector_key` of every line any story holds, whatever its status."""
    return {selector_key(line)
            for path in sdlc_md.artifact_files("story", root)
            for _, lines in _criteria_lines(sdlc_md.read_text_safe(path) or "")
            for line in lines if not verify_ac._is_manual(line)}


def _shared_warnings(root: Path, units: list[dict]) -> list[dict]:
    """Criteria of open units that run the same tests.

    A bug that runs a story's test is that story's fix proving itself, so where any story holds
    the line, listed or not and open or not, a bug is named only for sharing it between two
    criteria of its own. The stories are searched only where bugs alone would be warned of."""
    groups: dict[str, dict] = {}
    for unit in units:
        if not unit["open"] or unit["kind"] not in ("story", "bug"):
            continue
        for ac, lines in unit["criteria"]:
            for line in lines:
                if verify_ac._is_manual(line):
                    continue
                group = groups.setdefault(selector_key(line), {})
                group.setdefault((unit["id"], ac), (unit["kind"], line))
    out, held = [], None
    for key, group in groups.items():
        ids = [uid for uid, _ in group]
        story = any(kind == "story" for kind, _ in group.values())
        if not story and len(set(ids)) > 1:
            held = _story_keys(root) if held is None else held
            story = key in held
        named = [(uid, ac) for (uid, ac), (kind, _) in group.items()
                 if not story or kind == "story" or ids.count(uid) > 1]
        if len(named) > 1:
            out.append({"kind": "shared-selector",
                        "criteria": [f"{uid} {ac}" for uid, ac in named],
                        "verify": group[named[0]][1]})
    return out


def budget(root: Path | str, units: list[dict]) -> dict:
    """The figures for `units` (`{"id", "path", "type"?}`): a row a unit, the total and the
    warnings. A fault gives `{"error": ...}`, never an exception: this is advice."""
    try:
        root = Path(root)
        prices = Prices(root)
        read = [_read_unit(root, u) for u in units]
        rows = [_unit_row(u, prices) for u in read]
        total = {"units": len(rows), "not_budgeted": sum(not r["budgeted"] for r in rows),
                 "tiers": {t: sum(r["tiers"][t] for r in rows) for t in TIERS},
                 "cost": _empty_cost(),
                 "no_verify_line": sum(r["no_verify_line"] for r in rows)}
        for row in rows:
            for found in row["criteria"]:
                _add_price(total["cost"], found["basis"], found["seconds"])
        return {"units": rows, "total": total,
                "warnings": _spec_warnings(read) + _shared_warnings(root, read), "notes": prices.notes}
    except Exception as exc:  # noqa: BLE001 - advice never breaks the command that asks for it
        return {"error": type(exc).__name__}


def request_units(root: Path | str, request_id: str, minted: list[str]) -> list[dict]:
    """The stories `refine` budgets: each open story that already delivers `request_id`, and
    each story in `minted`."""
    root = Path(root)
    wanted = {sdlc_md.norm_id(i) for i in minted}
    request = sdlc_md.norm_id(request_id)
    out = []
    for path in sdlc_md.artifact_files("story", root):
        uid = sdlc_md.extract_record_id(path.stem)
        if not uid:
            continue
        if sdlc_md.norm_id(uid) not in wanted:
            text = sdlc_md.read_text_safe(path) or ""
            delivers = (sdlc_md.extract_field(text, "Delivers") or "").split(",")
            status = sdlc_md.canonical_status(sdlc_md.extract_field(text, "Status"),
                                              sdlc_md.status_vocab("story", root))
            if (request not in {sdlc_md.norm_id(d.strip()) for d in delivers}
                    or sdlc_md.is_terminal_status("story", status or "")):
                continue
        out.append({"id": uid, "path": str(path), "type": "story"})
    return sorted(out, key=lambda u: u["id"])


def for_refine(root: Path | str, result: dict) -> dict:
    """The budget for what one `refine` call returned. A dry run mints nothing, so each story
    it would mint is a row with no artefact."""
    try:
        dry = result.get("dry_run")
        units = request_units(root, result["request"], [] if dry else result["stories"])
        if dry:
            units += [{"id": f"new story {n}", "type": "story"}
                      for n in range(1, len(result["stories"]) + 1)]
    except Exception as exc:  # noqa: BLE001 - advice never breaks the command that asks for it
        return {"error": type(exc).__name__}
    return budget(root, units)


# --- Saying it -------------------------------------------------------------------------------

def _time(seconds: float) -> str:
    if seconds < 0.1:
        return "under 0.1s"
    return f"{seconds:.1f}s" if seconds < 60 else f"{int(seconds // 60)}m {seconds % 60:02.0f}s"


def _figures(row: dict) -> str:
    tests = ", ".join(f"{row['tiers'][t]} {t}" for t in TIERS)
    cost, parts = row["cost"], []
    if cost["recorded"]["criteria"]:
        parts.append(f"{cost['recorded']['criteria']} recorded "
                     f"({_time(cost['recorded']['seconds'])})")
    if cost["estimate"]["criteria"]:
        parts.append(f"{cost['estimate']['criteria']} estimated by tier median "
                     f"({_time(cost['estimate']['seconds'])})")
    if cost["unpriced"]:
        parts.append(f"{cost['unpriced']} not priced")
    if cost["seconds"] is not None:
        price = f"check cost {_time(cost['seconds'])} ({', '.join(parts)})"
    else:
        price = f"check cost unknown ({', '.join(parts)})" if parts else "no check to run"
    bare = row["no_verify_line"]
    return f"{tests}; {price}" + (f"; {bare} with no check named" if bare else "")


def _quoted(text: str) -> str:
    """A project's words within a warning: quoted on one line, and cut where very long."""
    if len(text) <= _QUOTE_LIMIT:
        return outside_text.inline(text)
    return f"{outside_text.inline(text[:_QUOTE_LIMIT])} (cut from {len(text)} characters)"


def _warning(found: dict) -> str:
    if found["kind"] == "shared-selector":
        return (f"  warning: {' and '.join(found['criteria'])} run the same tests: "
                f"{_quoted(found['verify'])}")
    names = found["criteria"]
    return (f"  warning: {found['unit']} {', '.join(names[:-1])} and {names[-1]} each have an "
            f"end-to-end spec of their own ({_quoted(', '.join(found['specs']))}): walk the whole "
            f"path in one spec, with a tag for each criterion")


def render(data: dict) -> str:
    """`data` from `budget` as text: a line a unit, the total, then a line a warning. The rows
    are ids and figures; the selectors and spec names a warning takes from the project are quoted
    within its own sentence."""
    try:
        if "error" in data:
            return f"test budget: not computed ({data['error']}); nothing is refused for it"
        lines = ["test budget (advice, a test is a Verify line, cost is per criterion):"]
        lines += [f"  {row['id']} tests: " + (_figures(row) if row["budgeted"] else "not yet budgeted")
                  for row in data["units"]]
        total = data["total"]
        owed = total["not_budgeted"]
        lines.append(f"  total of {total['units']} unit(s): {_figures(total)}"
                     + (f"; {owed} not yet budgeted" if owed else ""))
        lines += [f"  note: {note}" for note in data["notes"]]
        lines += map(_warning, data["warnings"])
        return "\n".join(lines)
    except Exception as exc:  # noqa: BLE001 - advice never breaks the command that asks for it
        return f"test budget: not printed ({type(exc).__name__}); nothing is refused for it"
