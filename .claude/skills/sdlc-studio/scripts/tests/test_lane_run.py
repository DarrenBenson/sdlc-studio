"""US1126: `sprint lane run` runs a lane's brief headless in any supported CLI, in the lane's own
worktree, and `lane return` prices the lane from the usage that session printed.

Every case drives `sprint.py lane run` through its entry point against a throwaway repository.
A fake CLI on PATH stands in for each harness (`claude`, `cursor-agent`, `codex`, `copilot`,
`opencode`): it logs its argv and working directory, optionally stages a file, prints that
harness's captured headless output (US1125's fixtures, `fixtures/harness_usage/`) or nothing,
and exits with the status the case asks for. No real CLI is ever called.
"""
# test-census-subject: .claude/skills/sdlc-studio/scripts/lib/lanes.py
from __future__ import annotations

import contextlib
import io
import json
import os
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import time
import unittest
import unittest.mock
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gitutil  # noqa: E402
import loader  # noqa: E402

SCRIPTS = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(SCRIPTS))
from lib import harness_usage, lanes, prices  # noqa: E402

sprint = loader.load_script("sprint")
FIXTURES = Path(__file__).resolve().parent / "fixtures" / "harness_usage"
TEMPLATE = SCRIPTS.parent / "reference-agent-prompt-template.md"
HELP = SCRIPTS.parent / "help" / "sprint.md"
REPO = SCRIPTS.parents[3]
UNIT = "US0101"
#: The operator's PATH as this module found it, which no case runs under.
OPERATOR_PATH = os.environ.get("PATH", "")

#: Each harness: its binary, the fixture it prints, the headless flags its command must carry and
#: the model flag. Typed here from the CLIs' own help and the 2026-11-06 captures, never read
#: from the code under test.
HARNESSES = {
    "claude": ("claude", "claude.json", ["-p", "--output-format", "json"], "--model"),
    "cursor": ("cursor-agent", "cursor.json", ["-p", "--output-format", "json"], "--model"),
    "codex": ("codex", "codex.jsonl", ["exec", "--json"], "-m"),
    "copilot": ("copilot", "copilot.jsonl", ["-p", "--output-format", "json"], "--model"),
    "opencode": ("opencode", "opencode.jsonl", ["run", "--format", "json"], "-m"),
}
#: The claude capture's one call, typed from `fixtures/harness_usage/claude.json`.
CLAUDE = {"session": "4052faf6-ae92-4245-a560-c2c9534b3cec", "model": "claude-haiku-5-5",
          "input": 2, "output": 35, "cache_read": 11382, "cache_write_1h": 17126}
#: The capture's haiku share as the delegated record books it, and its list price per million
#: tokens typed from `templates/model-prices.json`: 0.10 input, 0.50 output, 0.20 one-hour write,
#: 0.01 cache read.
HAIKU_PARTS = {"input": 2, "output": 35, "cache_write_5m": 0, "cache_write_1h": 17126,
               "cache_read": 11382}
HAIKU_USD = (2 * 0.10 + 35 * 0.50 + 17126 * 0.20 + 11382 * 0.01) / 1e6

FAKE = r'''#!{python}
import json, os, subprocess, sys, time
# the caller's repository variables never reach a `git add` the fake runs, as in the test's own
# calls through `gitutil`: a hook's `GIT_INDEX_FILE` must not name the index the fake stages into
GENV = {{k: v for k, v in os.environ.items() if k not in {locating!r}}}
LATE = ("import os, subprocess, sys, time; "
        "ENVV = {{k: v for k, v in os.environ.items() if k not in {locating!r}}}; "
        "time.sleep(float(sys.argv[2])); "
        "open(sys.argv[1], 'w').write('LATE = 1'); "
        "subprocess.run(['git', 'add', '--', sys.argv[1]], check=True, env=ENVV)")
# a child that answers SIGTERM by creating its marker 0.3 s later and writing TERM into it
# 0.2 s after that, then exits: the marker exists, empty, before it holds TERM
TRAP = ("import signal, sys, time\n"
        "def term(*_):\n"
        "    time.sleep(0.3)\n"
        "    with open(sys.argv[1], 'w') as fh:\n"
        "        time.sleep(0.2)\n"
        "        fh.write('TERM')\n"
        "    sys.exit(0)\n"
        "signal.signal(signal.SIGTERM, term)\n"
        "open(sys.argv[1] + '.ready', 'w').close()\n"
        "time.sleep(60)\n")
name = os.path.basename(sys.argv[0])
with open(os.path.join(os.environ["FAKE_LOG"], name + ".json"), "w") as fh:
    json.dump({{"argv": sys.argv[1:], "cwd": os.getcwd(), "pid": os.getpid()}}, fh)
stage = os.environ.get("FAKE_STAGE")
if stage:
    with open(stage, "w") as fh:
        fh.write("LANE = 1\n")
    subprocess.run(["git", "add", "--", stage], check=True, env=GENV)
late = os.environ.get("FAKE_LATE")
if late:
    # a child that writes and stages `late` 4 s after it starts, while this CLI waits on it
    child = subprocess.Popen([sys.executable, "-c", LATE, late,
                              os.environ.get("FAKE_LATE_SLEEP", "4")])
    with open(os.path.join(os.environ["FAKE_LOG"], "late.pid"), "w") as fh:
        fh.write(str(child.pid))
    if os.environ.get("FAKE_SIGNAL"):
        os.kill(os.getppid(), int(os.environ["FAKE_SIGNAL"]))
    child.wait()
orphan = os.environ.get("FAKE_ORPHAN")
if orphan:
    # the same late child, left running with its output closed while this CLI exits
    child = subprocess.Popen([sys.executable, "-c", LATE, orphan, "4"],
                             stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    with open(os.path.join(os.environ["FAKE_LOG"], "late.pid"), "w") as fh:
        fh.write(str(child.pid))
trap = os.environ.get("FAKE_TRAP")
if trap:
    child = subprocess.Popen([sys.executable, "-c", TRAP, trap])
    while not os.path.exists(trap + ".ready"):
        time.sleep(0.01)
    child.wait()
out = os.environ.get("FAKE_OUT_" + name.replace("-", "_").upper())
if out and os.environ.get("FAKE_MODE") != "silent":
    sys.stdout.write(open(out).read())
sys.exit(int(os.environ.get("FAKE_EXIT", "0")))
'''


def _fake_source() -> str:
    return FAKE.format(python=sys.executable, locating=gitutil.REPO_LOCATING_GIT_VARS)


def _write(root: Path, rel: str, body: str) -> None:
    path = root / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(body, encoding="utf-8")


def _git(cwd: Path, *args: str) -> str:
    return gitutil.git(list(args), cwd, text=True).stdout.strip()


def _rs():
    return sys.modules["lib.run_state"]


def _running(pid: int) -> bool:
    """Whether `pid` is a live process, a zombie counting as dead."""
    stat = Path(f"/proc/{pid}/stat")
    if Path("/proc/self/stat").exists():
        try:
            return stat.read_text().rsplit(")", 1)[1].split()[0] != "Z"
        except OSError:
            return False
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    return True


def _confined_path(fake_bin: Path) -> str:
    """The PATH every case runs under: the fake bin, then only the directories git and this
    Python live in and the system default (`os.defpath`), never the operator's PATH. Fails,
    naming it, when a binary `lane run` can start resolves anywhere but the fake bin, so a
    missing fake stops the case in setUp before a real harness CLI can run."""
    dirs = [str(fake_bin)]
    for d in (os.path.dirname(shutil.which("git") or ""), os.path.dirname(sys.executable),
              *os.defpath.split(os.pathsep)):
        if d and d not in dirs:
            dirs.append(d)
    path = os.pathsep.join(dirs)
    for binary in lanes.BINARIES.values():
        found = shutil.which(binary, path=path)
        if found != str(fake_bin / binary):
            raise AssertionError(f"no fake {binary} in {fake_bin}: {found or 'nothing'} would "
                                 f"run in its place")
    return path


def _sigkill(pid: int) -> None:
    """Kill `pid` if it still runs, so a case that fails leaves no process behind."""
    with contextlib.suppress(OSError):
        os.kill(pid, signal.SIGKILL)


def _outlives(pid: int, seconds: float = 1.0) -> bool:
    """Whether `pid` is still running `seconds` from now, polled: a killed process is reaped by
    whoever inherits it, a moment after the kill. Well inside the late child's 4 s, so a child
    that was never killed is still running when the wait ends."""
    deadline = time.monotonic() + seconds
    while _running(pid):
        if time.monotonic() > deadline:
            return True
        time.sleep(0.02)
    return False


class _LaneCase(unittest.TestCase):
    """The throwaway repository, the fake CLIs and the confined environment every case uses."""

    def setUp(self) -> None:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        base = Path(tmp.name).resolve()
        self.root, self.bin, self.log = base / "repo", base / "bin", base / "log"
        self.bin.mkdir()
        self.log.mkdir()
        _write(self.root, "src/a.py", "A = 1\n")
        _write(self.root, ".gitignore", "sdlc-studio/.local/\n.claude/worktrees/\n")
        _write(self.root, f"sdlc-studio/stories/{UNIT}-lane.md",
               f"# {UNIT}: lane\n\n> **Status:** Ready\n> **Points:** 2\n> **Epic:** EP0001\n"
               f"> **Affects:** src/a.py\n\n## Acceptance Criteria\n\n### AC1: it holds\n\n"
               "- **Verify:** file src/a.py\n")
        gitutil.git(["init", "-q", "-b", "main"], self.root)
        gitutil.git(["add", "-A"], self.root)
        gitutil.git(["commit", "-q", "-m", "chore: the fixture"], self.root)
        env = {"FAKE_LOG": str(self.log),
               # no real harness state is ever read or written
               "HOME": str(base / "home"), "XDG_DATA_HOME": str(base / "xdg"),
               # an orchestrator transcript the lane must never be priced from
               _rs().TRANSCRIPTS_ENV: str(base / "transcripts")}
        for binary, fixture, _flags, _model in HARNESSES.values():
            path = self.bin / binary
            path.write_text(_fake_source(), encoding="utf-8")
            path.chmod(0o755)
            env["FAKE_OUT_" + binary.replace("-", "_").upper()] = str(FIXTURES / fixture)
        env["PATH"] = _confined_path(self.bin)
        patch = unittest.mock.patch.dict(os.environ, env)
        patch.start()
        self.addCleanup(patch.stop)
        for k in ("FAKE_MODE", "FAKE_EXIT", "FAKE_STAGE", "FAKE_LATE", "FAKE_SIGNAL",
                  "FAKE_LATE_SLEEP", "FAKE_ORPHAN", "FAKE_TRAP"):
            os.environ.pop(k, None)
        _write(base / "transcripts", "orchestrator.jsonl", json.dumps(
            {"type": "assistant", "cwd": str(self.root), "message": {
                "id": "msg_orch", "model": "claude-opus-5-5", "role": "assistant",
                "usage": {"input_tokens": 900_000, "output_tokens": 90_000}}}) + "\n")

    # -- driving the command --------------------------------------------------------------
    def _lane(self, *argv: str) -> tuple[int, str]:
        out = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
            rc = sprint.main(["lane", *argv, "--root", str(self.root)])
        return rc, out.getvalue()

    def _run(self, harness: str, *extra: str) -> tuple[int, str]:
        return self._lane("run", "--harness", harness, "--units", UNIT, *extra)

    def _called(self, binary: str) -> dict:
        return json.loads((self.log / f"{binary}.json").read_text(encoding="utf-8"))

    def _records(self) -> list[Path]:
        return sorted((self.root / lanes.RUN_RECORDS / UNIT).glob("*.json"))

    def _record(self) -> dict:
        """The latest session's lane record."""
        return json.loads(self._records()[-1].read_text("utf-8"))

    def _worktree(self, name: str = "wt-lane") -> Path:
        wt = self.root.parent / name
        gitutil.git(["worktree", "add", "-q", "-b", f"lane-{name}", str(wt), "main"], self.root)
        return wt.resolve()

    def _open_run(self) -> None:
        _rs().open_run(self.root, batch=[UNIT], goal="g")

    def _delegated(self) -> list[dict]:
        return [r for r in _rs().read(self.root).get(_rs().DELEGATED) or []
                if r.get("unit") == UNIT]


class LaneRunTests(_LaneCase):

    # -- AC1 --------------------------------------------------------------------------------
    def test_each_harness_runs_its_headless_command_in_the_worktree(self) -> None:
        """AC1. MUTANTS: the CLI run with `cwd` the root rather than the worktree (the logged cwd
        is the root); the brief left off the argv or split across words (no one argument
        carries it); `--model` dropped, or passed when none was given; a harness's headless
        flags missing (the CLI would start interactive); the timeout not handed to the run
        (the spy sees none); the worktree not created when none is named (no lane worktree)."""
        spy = unittest.mock.patch.object(lanes, "_run_in_group", wraps=lanes._run_in_group)
        for harness, (binary, _fixture, flags, model_flag) in HARNESSES.items():
            with self.subTest(harness=harness), spy as run:
                rc, out = self._run(harness, "--model", f"m-{harness}", "--timeout", "77")
                self.assertEqual(0, rc, out)
                called = self._called(binary)
                wt = Path(called["cwd"]).resolve()
                self.assertNotEqual(self.root.resolve(), wt, "the CLI ran in the main tree")
                self.assertEqual(self.root.resolve(), Path(_git(wt, "rev-parse",
                                                                "--git-common-dir")).resolve()
                                 .parent, "the CLI ran outside a worktree of the root")
                self.assertEqual(str(wt), self._record()["worktree"])
                argv = called["argv"]
                for flag in flags:
                    self.assertIn(flag, argv)
                if harness in ("codex", "opencode"):
                    self.assertEqual(flags[0], argv[0], "the subcommand comes first")
                briefs = [a for a in argv if f"Unit: {UNIT}" in a]
                self.assertEqual(1, len(briefs), argv)
                self.assertIn("Acceptance criteria", briefs[0])
                self.assertEqual(f"m-{harness}", argv[argv.index(model_flag) + 1])
                timeouts = [c.kwargs.get("timeout") for c in run.call_args_list
                            if c.args and c.args[0] and Path(c.args[0][0]).name == binary]
                self.assertEqual([77], timeouts)
        rc, out = self._run("opencode")
        self.assertEqual(0, rc, out)
        self.assertNotIn("-m", self._called("opencode")["argv"])
        self.assertNotIn("--model", self._called("opencode")["argv"])

    # -- AC2 --------------------------------------------------------------------------------
    def test_the_lane_is_priced_from_the_recorded_usage(self) -> None:
        """AC2. MUTANTS: the return pricing the orchestrator's transcript (900k input) rather than
        the lane record; the record keeping the raw output rather than the normalised usage
        (no `cache_read` count); the session id or model left off the record; the one-hour
        cache write booked as a five-minute write (the priced figure moves); a record from
        another run priced into this one."""
        self._open_run()
        rc, out = self._run("claude")
        self.assertEqual(0, rc, out)
        rec = self._record()
        self.assertEqual(CLAUDE["session"], rec["session_id"])
        self.assertEqual(CLAUDE["model"], rec["usage_model"])
        self.assertTrue(rec["metered"])
        for k in ("input", "output", "cache_read", "cache_write_1h"):
            self.assertEqual(CLAUDE[k], rec["usage"][k], k)
        self.assertEqual(CLAUDE["cache_write_1h"], rec["usage"]["cache_write"])
        rc, out = self._lane("return", "--units", UNIT)
        self.assertEqual(0, rc, out)
        [got] = self._delegated()
        parts = {"input": 2, "output": 35, "cache_write_5m": 0, "cache_write_1h": 17126,
                 "cache_read": 11382}
        self.assertEqual(parts, got["components"])
        # D0390's weights, typed here: 2 + 5 x 35 + 2.0 x 17126 + 0.1 x 11382
        self.assertEqual(round(2 + 175 + 34252 + 1138.2), got["priced"])
        self.assertEqual(2 + 35 + 17126, got["tokens"])
        [path] = self._records()
        self.assertEqual(str(path), got["transcript"])
        self.assertIn(f"read from {path.name}", out)
        # the capture's own costUSD, 0.00355672, from the shipped price table
        self.assertIn("lane run cost: US$0.0036 (claude-haiku-5-5)", out)
        # a record another run wrote is not this run's lane
        rec["run_id"] = "RUN-OTHER"
        path.write_text(json.dumps(rec), "utf-8")
        _rs().update(self.root, **{_rs().DELEGATED: []})
        rc, out = self._lane("return", "--units", UNIT)
        self.assertEqual(0, rc, out)
        self.assertEqual([], self._delegated())
        self.assertIn("another run", out)

    def test_every_session_of_a_lane_is_priced_once(self) -> None:
        """AC2, a repair's session. MUTANTS: one lane record per unit, overwritten by each run (the
        builder's 17,163 tokens read [19163]); the record's source keyed per unit rather than per
        session (the second return supersedes the first); `lane return` pricing only the latest
        session; a session's record or output deleted by the next run (one file left); a second
        return of the same sessions adding them again (four records)."""
        self._open_run()
        self.assertEqual((0, 0), (self._run("claude")[0],
                                  self._lane("return", "--units", UNIT)[0]))
        second = json.loads((FIXTURES / "claude.json").read_text("utf-8"))
        second["session_id"] = "second-session"
        for usage in (second["usage"], second["usage"]["iterations"][0]):
            usage["input_tokens"] += 2000
        second["modelUsage"]["claude-haiku-5-5"]["inputTokens"] += 2000
        _write(self.log, "second.json", json.dumps(second))
        with unittest.mock.patch.dict(os.environ,
                                      {"FAKE_OUT_CLAUDE": str(self.log / "second.json")}):
            rc, out = self._run("claude")
        self.assertEqual(0, rc, out)
        self.assertEqual("second-session", self._record()["session_id"])
        records = self._records()
        self.assertEqual(2, len(records), records)
        self.assertEqual(2, len(list(records[0].parent.glob("*.out"))))
        self.assertEqual(CLAUDE["session"],
                         json.loads(records[0].read_text("utf-8"))["session_id"])
        # the repair returned after its builder was, then both returned at once, twice over
        for fresh in (False, True, False):
            if fresh:
                _rs().update(self.root, **{_rs().DELEGATED: []})
            rc, out = self._lane("return", "--units", UNIT)
            self.assertEqual(0, rc, out)
            got = self._delegated()
            self.assertEqual([17_163, 19_163], sorted(r["tokens"] for r in got))
            self.assertEqual(sorted(map(str, records)), sorted(r["transcript"] for r in got))
        self.assertIn("19,163 tokens", out)
        self.assertIn("17,163 tokens", out)

    # -- BG1252: a session's per-model split --------------------------------------------------
    def _unit_usd(self) -> float | None:
        """The unit's dollars as the page prices them: its delegated split, by `run_state.usd`."""
        totals = _rs().unit_agent_totals(_rs().read(self.root))[UNIT]
        return _rs().usd(totals[_rs().BY_MODEL], prices.load(self.root))["usd"]

    def test_a_two_model_session_is_priced_per_model(self) -> None:
        """BG1252 AC2. The claude capture with claude-opus-5-5 beside its haiku: 1,000 input,
        2,000 output and a 500-token five-minute write, so haiku still carries the most tokens.
        MUTANTS: the lane record keeping no `by_model`, or `run_reading` carrying none, so the
        whole session is booked under haiku (US$0.0047, not US$0.0501); one model's counts booked
        under the other; the one-hour write booked as a five-minute write; the split's models
        summed into one; a split that does not sum to the session priced anyway; the
        reference still saying a session is priced at its largest model."""
        doc = json.loads((FIXTURES / "claude.json").read_text("utf-8"))
        haiku = doc["modelUsage"]["claude-haiku-5-5"]
        doc["modelUsage"]["claude-opus-5-5"] = dict(
            haiku, inputTokens=1000, outputTokens=2000, thinkingTokens=0,
            cacheReadInputTokens=0, cacheCreationInputTokens=500,
            cacheCreationEphemeral1hInputTokens=0)
        _write(self.log, "two-model.json", json.dumps(doc))
        self._open_run()
        with unittest.mock.patch.dict(os.environ,
                                      {"FAKE_OUT_CLAUDE": str(self.log / "two-model.json")}):
            rc, out = self._run("claude")
        self.assertEqual(0, rc, out)
        self.assertEqual("claude-haiku-5-5", self._record()["usage_model"])
        rc, out = self._lane("return", "--units", UNIT)
        self.assertEqual(0, rc, out)
        [got] = self._delegated()
        opus = {"input": 1000, "output": 2000, "cache_write_5m": 500, "cache_write_1h": 0,
                "cache_read": 0}
        self.assertEqual({"claude-haiku-5-5": HAIKU_PARTS, "claude-opus-5-5": opus},
                         got[_rs().BY_MODEL])
        self.assertEqual({k: HAIKU_PARTS[k] + opus[k] for k in opus}, got["components"])
        # opus at its own rate, per million: 4.00 input, 20.00 output, 5.00 five-minute write
        self.assertAlmostEqual(HAIKU_USD + (1000 * 4.00 + 2000 * 20.00 + 500 * 5.00) / 1e6,
                               self._unit_usd(), places=10)
        section = (SCRIPTS.parent / "reference-sprint.md").read_text("utf-8").split(
            "### Dollar cost {#dollar-cost}", 1)[1].split("\n## ", 1)[0]
        self.assertNotIn("most tokens", section)
        self.assertIn("each model at its own rate", " ".join(section.split()))
        # a split that does not sum to the session's own usage is refused, never priced
        [path] = self._records()
        rec = json.loads(path.read_text("utf-8"))
        rec["by_model"]["claude-opus-5-5"]["output"] += 1
        path.write_text(json.dumps(rec), "utf-8")
        _rs().update(self.root, **{_rs().DELEGATED: []})
        rc, out = self._lane("return", "--units", UNIT)
        self.assertEqual(0, rc, out)
        self.assertEqual([], self._delegated())
        self.assertIn("does not sum to the session's usage", out)

    def test_a_record_without_a_split_prices_at_its_one_model(self) -> None:
        """BG1252 AC3. A single-model session, then the same lane record as one written before the
        split (`by_model` null, then absent), each returned in turn: every return books the
        session under its one named model at the capture's own US$0.0036. MUTANTS: a record
        without a split read as unreadable or unpriced (no delegated record, no dollars); one
        booked under no model, so the page prices none of it; the one-model fallback dropped
        from `record_delegated_tokens`."""
        self._open_run()
        rc, out = self._run("claude")
        self.assertEqual(0, rc, out)
        [path] = self._records()
        self.assertEqual({CLAUDE["model"]}, set(self._record()["by_model"]))
        for shape in ("split", "null", "absent"):
            with self.subTest(record=shape):
                rec = json.loads(path.read_text("utf-8"))
                if shape == "null":
                    rec["by_model"] = None
                elif shape == "absent":
                    rec.pop("by_model", None)
                path.write_text(json.dumps(rec), "utf-8")
                rc, out = self._lane("return", "--units", UNIT)
                self.assertEqual(0, rc, out)
                [got] = self._delegated()
                self.assertEqual({CLAUDE["model"]: HAIKU_PARTS}, got[_rs().BY_MODEL])
                self.assertAlmostEqual(HAIKU_USD, self._unit_usd(), places=10)
                self.assertIn("lane run cost: US$0.0036 (claude-haiku-5-5)", out)

    def test_a_staged_path_holding_a_space_is_recorded_once(self) -> None:
        """MUTANT: the staged listing split on whitespace, recording `src/lane` and `notes.py`.
        Control: a path with no space is recorded as before, and an empty index records none."""
        self._open_run()
        wt = self._worktree("wt-space")
        real = lanes._run_in_group

        def stage(cmd, *a, **kw):
            if Path(cmd[0]).name == "codex":
                for rel in ("src/lane notes.py", "src/plain.py"):
                    _write(wt, rel, "LANE = 1\n")
                    gitutil.git(["add", "--", rel], wt)
            return real(cmd, *a, **kw)

        with unittest.mock.patch.object(lanes, "_run_in_group", side_effect=stage):
            rc, out = self._run("codex", "--worktree", str(wt))
        self.assertEqual(0, rc, out)
        self.assertEqual(["src/lane notes.py", "src/plain.py"], sorted(self._record()["staged"]))
        self.assertIn('staged: "src/lane notes.py, src/plain.py"', out)
        quiet = self._worktree("wt-none")
        rc, out = self._run("codex", "--worktree", str(quiet))
        self.assertEqual(0, rc, out)
        self.assertEqual([], self._record()["staged"])
        self.assertIn("staged: nothing", out)

    # -- AC3 --------------------------------------------------------------------------------
    def test_a_failed_or_silent_cli_leaves_the_lane_unmetered(self) -> None:
        """AC3. MUTANTS: a non-zero exit priced as a metered run; a silent CLI recorded with zero
        counts rather than none; the timeout raising out of the command (no record); the
        worktree removed or its index reset after a failed run (the staged file is gone); the
        return recording a zero-token delegated record for an unmetered lane."""
        self._open_run()
        cases = (("fail", {"FAKE_EXIT": "3"}, harness_usage.NONZERO_EXIT, 1),
                 ("silent", {"FAKE_MODE": "silent"}, harness_usage.NO_USAGE, 0),
                 ("timeout", {}, lanes.TIMED_OUT, 1))
        for name, env, kind, code in cases:
            with self.subTest(case=name):
                wt = self._worktree(f"wt-{name}")
                staged = wt / "src" / "lane.py"
                env = dict(env, FAKE_STAGE=str(staged))
                real = lanes._run_in_group

                def hang(cmd, *a, wt=wt, real=real, **kw):
                    if Path(cmd[0]).name == "codex":
                        _write(wt, "src/lane.py", "LANE = 1\n")
                        gitutil.git(["add", "--", "src/lane.py"], wt)
                        raise subprocess.TimeoutExpired(cmd, kw.get("timeout"))
                    return real(cmd, *a, **kw)

                hook = (unittest.mock.patch.object(lanes, "_run_in_group", side_effect=hang)
                        if name == "timeout" else contextlib.nullcontext())
                with unittest.mock.patch.dict(os.environ, env), hook:
                    rc, out = self._run("codex", "--worktree", str(wt))
                self.assertEqual(code, rc, out)
                rec = self._record()
                self.assertFalse(rec["metered"])
                self.assertEqual(kind, rec["unmetered"])
                self.assertTrue(rec["reason"])
                self.assertIn(rec["reason"], out)
                self.assertEqual({}, {k: v for k, v in rec["usage"].items() if v is not None})
                self.assertEqual(["src/lane.py"], rec["staged"])
                self.assertEqual("src/lane.py", _git(wt, "diff", "--cached", "--name-only"))
                rc, out = self._lane("return", "--units", UNIT)
                self.assertEqual(0, rc, out)
                self.assertEqual([], self._delegated())
                self.assertIn("unmetered", out)
                self.assertIn(rec["reason"], out)

    def test_a_callers_git_index_is_never_written_by_a_lane_or_its_fake_cli(self) -> None:
        """BG1256 AC1. A caller's `GIT_INDEX_FILE`, as a git hook sets it, must not be the index
        a lane or its fake CLI stages into. Run in the failed-CLI case, where the fake stages
        `src/lane.py` itself, in the timeout case, where the test stages it, and with the fake run
        by hand, where nothing between it and the caller's environment scrubs it, staging itself
        and through the late child it starts; the scratch index
        is a copy of the worktree's own, so a write into it changes its bytes. The staged file
        reaching the worktree's real index is the positive control: the cases did stage.
        MUTANTS: the fake's `git add` run on the inherited environment (the scratch index gains
        `src/lane.py`); the timeout hook's stage run on the inherited environment; the fake's `git add`
        run with no `env`."""
        self._open_run()
        for name, env in (("fail", {"FAKE_EXIT": "3"}), ("timeout", {}), ("direct", {}),
                          ("direct-late", {})):
            with self.subTest(case=name):
                wt = self._worktree(f"wt-idx-{name}")
                index = Path(_git(wt, "rev-parse", "--absolute-git-dir")) / "index"
                scratch = self.root.parent / f"scratch-index-{name}"
                shutil.copyfile(index, scratch)
                before = scratch.read_bytes()
                staged = wt / "src" / ("late.py" if name == "direct-late" else "lane.py")
                real = lanes._run_in_group

                def hang(cmd, *a, wt=wt, real=real, **kw):
                    if Path(cmd[0]).name == "codex" and not os.environ.get("FAKE_STAGE"):
                        _write(wt, "src/lane.py", "LANE = 1\n")
                        gitutil.git(["add", "--", "src/lane.py"], wt)
                        raise subprocess.TimeoutExpired(cmd, kw.get("timeout"))
                    return real(cmd, *a, **kw)

                env = dict(env, GIT_INDEX_FILE=str(scratch))
                if name == "direct-late":
                    # the child the fake starts stages the file itself, 0 s after it starts
                    env.update(FAKE_LATE=str(staged), FAKE_LATE_SLEEP="0")
                elif name != "timeout":
                    env["FAKE_STAGE"] = str(staged)
                hook = (unittest.mock.patch.object(lanes, "_run_in_group", side_effect=hang)
                        if name == "timeout" else contextlib.nullcontext())
                with unittest.mock.patch.dict(os.environ, env), hook:
                    if name.startswith("direct"):
                        # the lane scrubs the caller's repository variables from its child's
                        # environment, so only the fake run by hand shows what its own `git add`
                        # does with them
                        subprocess.run([str(self.bin / "codex")], cwd=str(wt), check=False,
                                       env=dict(os.environ), capture_output=True)
                    else:
                        self._run("codex", "--worktree", str(wt))
                self.assertEqual(before, scratch.read_bytes(),
                                 "the caller's index was written by the lane or its fake CLI")
                self.assertEqual(f"src/{staged.name}",
                                 _git(wt, "diff", "--cached", "--name-only"))

    # -- AC4 --------------------------------------------------------------------------------
    def test_the_template_names_lane_run_for_a_harness_without_subagents(self) -> None:
        """AC4. MUTANTS: the template naming only the subagent route (no paragraph names
        `lane run`); the paragraph dropping the one-fresh-session-per-lane rule; a harness
        dropped from the supported set it names."""
        paras = TEMPLATE.read_text(encoding="utf-8").split("\n\n")
        [para] = [p for p in paras if "without subagents" in p and "lane run" in p]
        self.assertRegex(para, r"sprint(\.py)? lane run --harness")
        self.assertRegex(para, r"one fresh session per lane")
        for harness in HARNESSES:
            self.assertIn(f"`{harness}`", para)

    # -- AC5 --------------------------------------------------------------------------------
    def test_claude_lane_starts_lean(self) -> None:
        """AC5. MUTANTS: `--strict-mcp-config` dropped (a bare `--tools` allowlist loads every MCP
        tool in full); `--disable-slash-commands` dropped; `--tools` naming no tool set; the
        first-call context read from the session total rather than the first call (the second
        iteration below moves it); the first-call context left off the record."""
        out_file = self.root.parent / "claude-two-calls.json"
        doc = json.loads((FIXTURES / "claude.json").read_text(encoding="utf-8"))
        second = {"input_tokens": 50, "output_tokens": 9, "cache_read_input_tokens": 28_000,
                  "cache_creation_input_tokens": 400}
        doc["usage"]["iterations"].append(second)
        for key, extra in second.items():  # the session total holds both calls
            doc["usage"][key] += extra
        self.assertNotEqual(2 + 17126 + 11382, sum(doc["usage"][k] for k in (
            "input_tokens", "cache_creation_input_tokens", "cache_read_input_tokens")),
            "premise: the session total differs from the first call")
        out_file.write_text(json.dumps(doc), encoding="utf-8")
        with unittest.mock.patch.dict(os.environ, {"FAKE_OUT_CLAUDE": str(out_file)}):
            rc, out = self._run("claude")
        self.assertEqual(0, rc, out)
        argv = self._called("claude")["argv"]
        tools = argv[argv.index("--tools") + 1]
        self.assertEqual({"Bash", "Read", "Edit", "Write", "Glob", "Grep"},
                         set(re.split(r"[ ,]+", tools)))
        self.assertIn("--strict-mcp-config", argv)
        self.assertIn("--disable-slash-commands", argv)
        self.assertEqual(2 + 17126 + 11382, self._record()["first_call_context"])
        self.assertIn(f"first-call context: {2 + 17126 + 11382:,} tokens", out)
        for harness in HARNESSES:
            argv = lanes.headless_command(harness, "brief", None, self.root)
            if "--tools" in argv:
                self.assertIn("--strict-mcp-config", argv, harness)

    # -- BG1245 -----------------------------------------------------------------------------
    def test_a_timed_out_lane_s_children_are_killed(self) -> None:
        """BG1245 AC1. MUTANTS: the CLI started in no session of its own, or no `killpg` on
        `TimeoutExpired` (the late child outlives the return and stages `src/late.py`); the
        staged set read while the group still runs (it differs from the index); no reaper for a
        signal while the lane runs (a SIGTERM to `sprint.py` leaves the late child running in
        the session it no longer shares)."""
        wt = self._worktree()
        env = {"FAKE_STAGE": str(wt / "src" / "lane.py"), "FAKE_LATE": str(wt / "src" / "late.py")}
        with unittest.mock.patch.dict(os.environ, env):
            rc, out = self._run("codex", "--worktree", str(wt), "--timeout", "2")
        self.assertEqual(1, rc, out)
        pid = int((self.log / "late.pid").read_text(encoding="utf-8"))
        self.assertFalse(_outlives(pid), "the CLI's child outlived the timeout")
        self.assertFalse((wt / "src" / "late.py").exists(), "a write landed after the return")
        rec = self._record()
        self.assertEqual(lanes.TIMED_OUT, rec["unmetered"])
        self.assertEqual(["src/lane.py"], rec["staged"])
        self.assertEqual(rec["staged"], _git(wt, "diff", "--cached", "--name-only").split())
        # a SIGTERM to `sprint.py` mid-lane kills the lane's group before it ends the command
        (self.log / "late.pid").unlink()
        wt = self._worktree("wt-signal")
        env = gitutil.git_env(FAKE_LATE=str(wt / "src" / "late.py"),
                              FAKE_SIGNAL=str(int(signal.SIGTERM)))
        done = subprocess.run(
            [sys.executable, str(SCRIPTS / "sprint.py"), "lane", "run", "--harness", "codex",
             "--units", UNIT, "--worktree", str(wt), "--timeout", "60", "--root", str(self.root)],
            env=env, capture_output=True, text=True, timeout=60, check=False)
        self.assertEqual(-signal.SIGTERM, done.returncode, done.stdout + done.stderr)
        pid = int((self.log / "late.pid").read_text(encoding="utf-8"))
        self.assertFalse(_outlives(pid), "the lane's child outlived a SIGTERM to sprint.py")
        self.assertFalse((wt / "src" / "late.py").exists())

    def test_a_refused_or_repeated_lane_run_leaves_no_stale_state(self) -> None:
        """BG1245 AC2. MUTANTS: the in-flight marker taken before `lanes.run`'s refusals pass
        (the refused run leaves the unit in flight, or its span opened); the marker and span not
        taken at all once they pass (the positive controls); `_lane_worktree` always passing
        `-b` (the second run exits 2 on the branch that exists); the branch deleted and made
        again from HEAD rather than reused (the lane's own commit is gone)."""
        self._open_run()
        in_flight = lambda: [r["unit"] for r in _rs().lanes_in_flight(self.root)]  # noqa: E731
        spans = lambda: _rs().read(self.root).get(_rs().UNIT_ACTUALS) or {}  # noqa: E731
        rc, out = self._run("codex", "--worktree", "/nonexistent")
        self.assertEqual(2, rc, out)
        self.assertNotIn(UNIT, in_flight())
        self.assertNotIn(UNIT, spans())
        rc, out = self._run("codex")
        self.assertEqual(0, rc, out)
        self.assertIn(UNIT, in_flight())
        self.assertIn(UNIT, spans())
        wt = Path(self._record()["worktree"])
        self.assertEqual(f"lane-{UNIT.lower()}", _git(wt, "symbolic-ref", "--short", "HEAD"))
        _write(wt, "src/b.py", "B = 1\n")
        gitutil.git(["add", "--", "src/b.py"], wt)
        gitutil.git(["commit", "-q", "-m", "chore: the lane's own work"], wt)
        kept = _git(wt, "rev-parse", "HEAD")
        gitutil.git(["worktree", "remove", str(wt)], self.root)
        self.assertFalse(wt.exists())
        rc, out = self._run("codex")
        self.assertEqual(0, rc, out)
        self.assertEqual(str(wt), self._record()["worktree"])
        self.assertEqual(f"lane-{UNIT.lower()}", _git(wt, "symbolic-ref", "--short", "HEAD"))
        self.assertEqual(kept, _git(wt, "rev-parse", "HEAD"))

    def test_each_builder_can_write_and_a_zero_reading_is_not_priced(self) -> None:
        """BG1245 AC3. MUTANTS: codex `--sandbox workspace-write` dropped, or its `--add-dir`
        dropped or naming other than the repository's git directory (the builder cannot stage
        from a worktree); copilot `--allow-all-tools` dropped; cursor `--force` dropped (each
        CLI asks before it writes, and headless nobody answers); the `tokens <= 0` guard in
        `run_reading` replaced by `if False:` (a zero reading priced)."""
        wt = self._worktree()
        common = Path(_git(self.root, "rev-parse", "--path-format=absolute",
                           "--git-common-dir")).resolve()
        writes = {"codex": {"--sandbox": "workspace-write", "--add-dir": str(common)},
                  "copilot": {"--allow-all-tools": None}, "cursor": {"--force": None}}
        for harness, flags in writes.items():
            with self.subTest(harness=harness):
                rc, out = self._run(harness, "--worktree", str(wt))
                self.assertEqual(0, rc, out)
                argv = self._called(HARNESSES[harness][0])["argv"]
                for flag, value in flags.items():
                    self.assertIn(flag, argv)
                    if value is not None:
                        got = argv[argv.index(flag) + 1]
                        self.assertEqual(value, str(Path(got).resolve()) if flag == "--add-dir"
                                         else got)
        self._open_run()
        rc, out = self._run("claude", "--worktree", str(wt))
        self.assertEqual(0, rc, out)
        path = self._records()[-1]
        rec = json.loads(path.read_text(encoding="utf-8"))
        reading, why = lanes.run_reading(path, UNIT, rec["run_id"])
        self.assertEqual(2 + 35 + 17126, reading["tokens"], why)  # the positive control
        rec["usage"].update(input=0, output=0, cache_write=0, cache_write_1h=0, cache_read=500)
        path.write_text(json.dumps(rec), encoding="utf-8")
        reading, why = lanes.run_reading(path, UNIT, rec["run_id"])
        self.assertIsNone(reading)
        self.assertIn("no input, output or cache write", why)
        rc, out = self._lane("return", "--units", UNIT)
        self.assertEqual(0, rc, out)
        self.assertEqual([], self._delegated())
        self.assertIn("no input, output or cache write", out)

    def test_the_unmetered_warning_names_its_session_record(self) -> None:
        """BG1245 AC4. MUTANTS: the unmetered warning naming only the unit (no session's record
        in it); the warning naming the metered session's record; the help or US1126's fragment
        naming the default worktree other than as it is created, lowercased."""
        self._open_run()
        self.assertEqual(0, self._run("claude")[0])
        with unittest.mock.patch.dict(os.environ, {"FAKE_MODE": "silent"}):
            self.assertEqual(0, self._run("claude")[0])
        metered, silent = self._records()
        rc, out = self._lane("return", "--units", UNIT)
        self.assertEqual(0, rc, out)
        [warning] = [ln for ln in out.splitlines() if ln.startswith("WARNING") and "unmetered" in ln]
        self.assertIn(str(silent), warning)
        self.assertNotIn(str(metered), warning)
        self.assertEqual([str(metered)], [r["transcript"] for r in self._delegated()])
        created = Path(self._record()["worktree"]).name
        self.assertEqual(f"lane-{UNIT.lower()}", created)
        # the fragment is collated into CHANGELOG.md, and deleted, at a release
        fragment = REPO / "changelog.d" / "US1126.md"
        for doc in (HELP, fragment if fragment.exists() else REPO / "CHANGELOG.md"):
            self.assertIn(f"`{created}`", " ".join(doc.read_text(encoding="utf-8").split()), doc)

    # -- a repair runs through the lane runner ----------------------------------------------
    #: The REJECT's finding, quoted into the repair brief from the ledger cell.
    FINDING = "the refusal path has no pin"
    #: The repair section's opening line, as `lane_repair_text` writes it.
    REPAIR_HEAD = f"--- REPAIR: what this repair of {UNIT} answers, quoted verbatim ---"
    #: A refused landing's commit output, quoted into the repair brief byte for byte.
    REFUSAL = "pre-commit: lane conformance refused the commit\n"

    def _reject(self) -> None:
        import critic  # noqa: PLC0415 - a sibling script, on the path
        with contextlib.redirect_stderr(io.StringIO()):
            critic.record_verdict(self.root, UNIT, "REJECT", "qa-seat", "eng-seat",
                                  issues=self.FINDING)

    def _land_record(self, wt: Path, completed: list[str], commit: str | None,
                     log: str) -> None:
        """A land record naming `wt` as the worktree that built the unit, and the landing's kept
        hand-in with its commit output `log`, newer than any before it."""
        landed = self.root / lanes.LANDED
        _write(landed, lanes.LAND_RECORD.format(name=wt.name), json.dumps({
            "units": [UNIT], "worktrees": [wt.name], "paths": [str(wt)],
            "branches": [f"lane-{wt.name}"], "commit": commit, "completed": completed,
            "owners": {UNIT: wt.name}}))
        _write(landed / wt.name, f"{UNIT}-claims.json", "[]\n")
        _write(landed / wt.name, "commit.log", log)

    def _landed_and_removed(self) -> tuple[Path, str]:
        """The unit built in a worktree, committed and landed, and the worktree and its branch
        removed as `lane land` removes them: the worktree's path and the landed commit."""
        wt = self._worktree("wt-kept")
        _write(wt, "src/a.py", "A = 2\n")
        gitutil.git(["add", "-A"], wt)
        gitutil.git(["commit", "-q", "-m", f"fix({UNIT}): the build"], wt)
        sha = _git(wt, "rev-parse", "HEAD")
        gitutil.git(["merge", "-q", "--ff-only", sha], self.root)
        gitutil.git(["worktree", "remove", str(wt)], self.root)
        gitutil.git(["branch", "-q", "-D", "lane-wt-kept"], self.root)
        self._land_record(wt, ["commit", "remove"], sha,
                          f"[main {sha[:9]}] fix({UNIT}): the build\n")
        return wt, sha

    def _briefed(self, *extra: str) -> tuple[int, str, str, list[str]]:
        """A claude lane run of the unit: its exit, output, the one brief argument the CLI was
        handed, and every text `lane_brief_text` rendered for it."""
        asked: list[dict] = []
        real = sprint.lane_brief_text
        with unittest.mock.patch.object(sprint, "lane_brief_text",
                                        lambda b: asked.append(b) or real(b)):
            rc, out = self._run("claude", *extra)
        # rendered here, on its own, each is as `lane brief` would print it
        seen = [real(b) for b in asked]
        if rc:
            return rc, out, "", seen
        [brief] = [a for a in self._called("claude")["argv"] if f"Unit: {UNIT}" in a]
        return rc, out, brief, seen

    def test_a_repair_run_writes_a_lane_run_record_like_a_build(self) -> None:
        """AC1. A build, then a repair of the REJECT it drew, each run through `lane run`: the
        repair's record carries exactly the build's fields, metered the same way, with `repair`
        true where the build's is false, and `lane return` prices both sessions. MUTANTS: the
        record's `repair` field dropped (the key sets match but no field marks the repair) or
        always false; the repair passed to the runner as false; the repair run with no record
        written."""
        self._open_run()
        self.assertEqual(0, self._run("claude")[0])
        self._reject()
        rc, out = self._run("claude")
        self.assertEqual(0, rc, out)
        paths = self._records()
        self.assertEqual(2, len(paths), out)
        build, repair = (json.loads(p.read_text("utf-8")) for p in paths)
        self.assertEqual(sorted(build), sorted(repair))
        self.assertIs(False, build["repair"])
        self.assertIs(True, repair["repair"])
        for rec in (build, repair):
            self.assertTrue(rec["metered"], rec)
            self.assertEqual(CLAUDE["session"], rec["session_id"])
            self.assertEqual(CLAUDE["output"], rec["usage"]["output"])
        self.assertIn("repair lane ran", out)
        rc, out = self._lane("return", "--units", UNIT)
        self.assertEqual(0, rc, out)
        self.assertEqual(sorted(str(p) for p in paths),
                         sorted(r["transcript"] for r in self._delegated()))

    def test_lane_run_on_a_rejected_unit_renders_the_repair_brief_in_the_kept_worktree(
            self) -> None:
        """AC2. A landed unit with an unanswered REJECT: `lane run` renders the repair section
        after the unit's brief, quoting the finding, and runs the CLI in the worktree that built
        the unit, recreated at the landed commit on its branch. MUTANTS: the brief passed
        without the repair section (`lane_brief_text` alone); the CLI run in the lane's default
        worktree rather than the kept one; the kept worktree left unrecreated."""
        wt, sha = self._landed_and_removed()
        self._reject()
        asked = []
        real = sprint.lane_repair_text
        with unittest.mock.patch.object(sprint, "lane_repair_text",
                                        lambda *a: asked.append(a) or real(*a)):
            rc, out, brief, seen = self._briefed()
        rendered = [real(*a) for a in asked]
        self.assertEqual(0, rc, out)
        self.assertEqual(1, len(rendered), out)
        self.assertIn(rendered[0], brief)
        self.assertIn(self.REPAIR_HEAD, brief)
        self.assertIn(self.FINDING, brief)
        self.assertNotEqual(seen[-1], brief)
        self.assertEqual(wt, Path(self._called("claude")["cwd"]).resolve())
        self.assertEqual(str(wt), self._record()["worktree"])
        self.assertEqual(sha, _git(wt, "rev-parse", "HEAD"))
        self.assertEqual("lane-wt-kept", _git(wt, "branch", "--show-current"))
        self.assertIn(f"recreated the worktree {wt}", brief)

    def test_lane_run_after_a_reject_does_not_send_the_first_build_brief(self) -> None:
        """AC3, the recorded steps: a unit landed in the open run is refused a fresh build until
        a REJECT is recorded; then `lane run --units <unit>` hands the builder the repair brief,
        never the first-build brief alone. MUTANTS: the repair scope not read (the first-build
        brief is sent); the brief rendered as the build brief and the repair printed only to
        the operator."""
        self._open_run()
        self._landed_and_removed()
        rc, out = self._run("claude")
        self.assertEqual(2, rc, out)
        self.assertIn("already landed in this run", out)
        self._reject()
        rc, out, brief, seen = self._briefed()
        self.assertEqual(0, rc, out)
        self.assertEqual(1, len(seen))
        self.assertNotEqual(seen[0], brief, "the builder received the first-build brief")
        self.assertTrue(brief.startswith(seen[0]))
        self.assertIn(self.REPAIR_HEAD, brief)
        self.assertIn(self.FINDING, brief)
        self.assertIs(True, self._record()["repair"])

    def test_an_occupied_kept_path_is_never_taken_for_the_kept_worktree(self) -> None:
        """AC2. Where the landing removed the worktree and something else now stands at its
        path, a worktree of the root on another branch or a plain directory, the restore leaves
        it alone and the repair runs in the lane's own worktree, saying no kept worktree is
        found, never in the occupant. MUTANTS: the kept path handed back whenever a directory
        stands there; the branch not compared; a plain directory taken for a worktree."""
        wt, _sha = self._landed_and_removed()
        self._reject()
        gitutil.git(["worktree", "add", "-q", "-b", "someone-else", str(wt), "main"], self.root)
        for occupant in ("another branch", "a plain directory"):
            with self.subTest(occupant=occupant):
                if occupant == "a plain directory":
                    gitutil.git(["worktree", "remove", "--force", str(wt)], self.root)
                    wt.mkdir()
                rc, out, brief, _seen = self._briefed()
                self.assertEqual(0, rc, out)
                cwd = Path(self._called("claude")["cwd"]).resolve()
                self.assertNotEqual(wt, cwd)
                self.assertEqual(f"lane-{UNIT.lower()}", cwd.name)
                self.assertEqual(str(cwd), self._record()["worktree"])
                self.assertIn("is occupied", brief)
                self.assertIn("no kept worktree is found", brief)
                self.assertIs(True, self._record()["repair"])
        if wt.is_dir():
            wt.rmdir()

    def test_lane_run_after_a_refused_landing_runs_the_repair_brief(self) -> None:
        """AC4. A unit whose landing the commit hook refused runs on the repair brief, quoting
        the refusal, in the worktree the refused landing left; a unit with neither a REJECT nor
        a refused landing gets the build brief exactly, in the lane's own worktree, recorded as
        a build (positive control). MUTANTS: only a REJECT read as a repair (the refusal is
        built from the first-build brief); the refused landing's worktree passed over for the
        default one; every run marked a repair, or the control handed a repair section."""
        rc, out, brief, seen = self._briefed()
        self.assertEqual(0, rc, out)
        self.assertEqual(seen, [brief])
        self.assertNotIn("--- REPAIR:", brief)
        self.assertEqual(f"lane-{UNIT.lower()}",
                         Path(self._called("claude")["cwd"]).name)
        self.assertIs(False, self._record()["repair"])
        wt = self._worktree("wt-refused")
        self._land_record(wt, [], None, self.REFUSAL)
        rc, out, brief, seen = self._briefed()
        self.assertEqual(0, rc, out)
        self.assertNotEqual(seen[-1], brief)
        self.assertIn(self.REPAIR_HEAD, brief)
        self.assertIn("The landing's refusal", brief)
        self.assertIn(self.REFUSAL, brief)
        self.assertNotIn("The REJECT this repair answers", brief)
        self.assertEqual(wt, Path(self._called("claude")["cwd"]).resolve())
        self.assertIs(True, self._record()["repair"])


class LaneTimeoutTermsFirstTests(_LaneCase):
    """BG1262 AC1: a timed-out lane's group is sent SIGTERM, given its grace, then SIGKILL. A
    timed-out `git add` loop leaving no `index.lock` is `test_lane_timeout_index_lock`'s, run
    there repeatedly in fresh worktrees."""

    def test_a_child_that_traps_sigterm_writes_its_marker_before_the_kill(self) -> None:
        """MUTANTS: SIGKILL with no SIGTERM first (the trap never runs, no marker); the grace
        skipped, `deadline = time.monotonic() - 1` (the SIGKILL lands inside the trap's 0.3 s,
        no marker)."""
        wt = self._worktree()
        marker = self.log / "term"
        with unittest.mock.patch.dict(os.environ, {"FAKE_TRAP": str(marker)}):
            rc, out = self._run("codex", "--worktree", str(wt), "--timeout", "1")
        self.assertEqual(1, rc, out)
        self.assertEqual(lanes.TIMED_OUT, self._record()["unmetered"])
        self.assertTrue((self.log / "term.ready").exists(), "the trapping child never started")
        self.assertEqual("TERM", marker.read_text() if marker.exists() else None,
                         "the child was killed before its SIGTERM trap could write")


class LaneLeftoverChildTests(_LaneCase):
    """BG1262 AC2: a child the CLI leaves running is killed before the staged set is read."""

    def test_a_finished_cli_s_background_child_stages_nothing_after_the_record(self) -> None:
        """MUTANT: no kill of the group once the CLI exits (the child outlives the record and
        stages `src/late.py` 4 s later)."""
        wt = self._worktree()
        env = {"FAKE_STAGE": str(wt / "src" / "lane.py"),
               "FAKE_ORPHAN": str(wt / "src" / "late.py")}
        with unittest.mock.patch.dict(os.environ, env):
            rc, out = self._run("codex", "--worktree", str(wt))
        self.assertEqual(0, rc, out)
        pid = int((self.log / "late.pid").read_text(encoding="utf-8"))
        self.addCleanup(_sigkill, pid)
        self.assertFalse(_outlives(pid), "the CLI's background child outlived the record")
        self.assertEqual(["src/lane.py"], self._record()["staged"])
        self.assertEqual(["src/lane.py"], _git(wt, "diff", "--cached", "--name-only").split())
        self.assertFalse((wt / "src" / "late.py").exists(), "a write landed after the record")


class LaneExecFailureTests(_LaneCase):
    """BG1262 AC3: a CLI that cannot be executed is refused, and no case reaches a real CLI."""

    def test_a_cli_that_cannot_exec_is_refused_and_leaves_no_lane_in_flight(self) -> None:
        """MUTANTS: the exec failure left uncaught (a traceback, the unit in flight); the
        marker taken before the CLI starts; the marker never taken (the positive control)."""
        self._open_run()
        in_flight = lambda: [r["unit"] for r in _rs().lanes_in_flight(self.root)]  # noqa: E731
        cli = self.bin / "codex"
        cli.write_text("#!/nonexistent/interpreter\n", encoding="utf-8")
        wt = self._worktree()
        rc, out = self._run("codex", "--worktree", str(wt))
        self.assertEqual(2, rc, out)
        self.assertIn(str(cli), out)
        self.assertNotIn("Traceback", out)
        self.assertNotIn(UNIT, in_flight())
        cli.write_text(_fake_source(), encoding="utf-8")
        rc, out = self._run("codex", "--worktree", str(wt))
        self.assertEqual(0, rc, out)
        self.assertIn(UNIT, in_flight())

    def test_every_case_runs_under_the_fake_bin_and_system_directories_only(self) -> None:
        """MUTANTS: the operator's PATH appended (its directory reaches the case); a missing
        fake let through setUp (the operator's binary would run)."""
        entries = os.environ["PATH"].split(os.pathsep)
        self.assertEqual(str(self.bin), entries[0])
        system = {os.path.dirname(shutil.which("git", path=OPERATOR_PATH) or ""),
                  os.path.dirname(sys.executable), *os.defpath.split(os.pathsep)}
        self.assertLessEqual(set(entries[1:]), system)
        operator = self.log / "operator-bin"
        operator.mkdir()
        (operator / "codex").write_text("#!/bin/sh\nexit 0\n", encoding="utf-8")
        (operator / "codex").chmod(0o755)
        with unittest.mock.patch.dict(os.environ, {"PATH": f"{operator}{os.pathsep}"
                                                           f"{OPERATOR_PATH}"}):
            self.assertNotIn(str(operator), _confined_path(self.bin).split(os.pathsep))
            (self.bin / "codex").unlink()
            with self.assertRaisesRegex(AssertionError, "no fake codex"):
                _confined_path(self.bin)


class LaneDiesWithItsCallerTests(_LaneCase):
    """BG1261 AC1: a hard kill of `sprint.py` takes its running lane with it."""

    def _spawn(self, wt: Path, **fake: str) -> subprocess.Popen:
        """`sprint.py lane run` in a session of its own, its CLI's child staging `src/late.py`
        3 s after it starts, or the CLI run as `fake` sets it."""
        env = gitutil.git_env(**(fake or {"FAKE_LATE": str(wt / "src" / "late.py"),
                                          "FAKE_LATE_SLEEP": "3"}))
        return subprocess.Popen(
            [sys.executable, str(SCRIPTS / "sprint.py"), "lane", "run", "--harness", "codex",
             "--units", UNIT, "--worktree", str(wt), "--timeout", "60", "--root", str(self.root)],
            env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
            start_new_session=True)

    def _late_pid(self, caller: subprocess.Popen) -> int:
        late = self.log / "late.pid"
        deadline = time.monotonic() + 30
        while time.monotonic() < deadline:
            with contextlib.suppress(OSError, ValueError):
                return int(late.read_text(encoding="utf-8"))
            self.assertIsNone(caller.poll(), "sprint.py ended before its lane started")
            time.sleep(0.02)
        self.fail("the lane's CLI never started its child")

    def test_a_hard_killed_caller_takes_its_lane_with_it(self) -> None:
        """MUTANT: no watchdog (the CLI and its child run on after `sprint.py` dies, and the
        child stages `src/late.py`)."""
        wt = self._worktree()
        caller = self._spawn(wt)
        child = self._late_pid(caller)
        cli = self._called("codex")["pid"]
        for pid in (cli, child):
            self.addCleanup(_sigkill, pid)
        os.killpg(caller.pid, signal.SIGKILL)
        caller.communicate(timeout=30)
        self.assertEqual(-signal.SIGKILL, caller.returncode)
        self.assertFalse(_outlives(cli, lanes.KILL_GRACE), "the CLI outlived sprint.py")
        self.assertFalse(_outlives(child, lanes.KILL_GRACE), "the CLI's child outlived sprint.py")
        self.assertFalse((wt / "src" / "late.py").exists(), "the lane wrote after sprint.py died")
        self.assertEqual("", _git(wt, "diff", "--cached", "--name-only"))

    def test_the_watchdog_sends_sigterm_and_waits_its_grace(self) -> None:
        """MUTANT: the watchdog's grace skipped, or SIGKILL with no SIGTERM first (the child's
        SIGTERM trap never writes its marker)."""
        wt = self._worktree()
        marker = self.log / "term"
        caller = self._spawn(wt, FAKE_TRAP=str(marker))
        deadline = time.monotonic() + 30
        while not (self.log / "term.ready").exists():
            self.assertLess(time.monotonic(), deadline, "the trapping child never started")
            self.assertIsNone(caller.poll(), "sprint.py ended before its lane started")
            time.sleep(0.02)
        cli = self._called("codex")["pid"]
        self.addCleanup(_sigkill, cli)
        os.killpg(caller.pid, signal.SIGKILL)
        caller.communicate(timeout=30)
        # wait for TERM in the marker, not for the marker: the trap creates it before writing
        deadline = time.monotonic() + lanes.KILL_GRACE + 1
        while (marker.read_text() if marker.exists() else None) != "TERM" \
                and time.monotonic() < deadline:
            time.sleep(0.02)
        self.assertEqual("TERM", marker.read_text() if marker.exists() else None,
                         "the watchdog killed the child before its SIGTERM trap could write")
        self.assertFalse(_outlives(cli, lanes.KILL_GRACE), "the CLI outlived sprint.py")

    def test_a_caller_that_lives_lets_the_same_cli_stage(self) -> None:
        """The control: with `sprint.py` alive the same CLI finishes and stages its file."""
        wt = self._worktree()
        caller = self._spawn(wt)
        out, err = caller.communicate(timeout=60)
        self.assertEqual(0, caller.returncode, out + err)
        self.assertEqual(["src/late.py"], self._record()["staged"])
        self.assertEqual("src/late.py", _git(wt, "diff", "--cached", "--name-only"))


class WatchdogDeathTests(unittest.TestCase):
    """A lane's CLI is never killed by SIGPIPE before it executes: a watchdog that has died is
    no reason for the command to fail, and a platform without `os.killpg` has no watchdog."""

    def setUp(self) -> None:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.cwd = Path(tmp.name).resolve()
        self.env = gitutil.git_env()
        self.started: list[subprocess.Popen] = []
        started, real = self.started, subprocess.Popen

        class _Recording(real):
            def __init__(self, *args, **kwargs):
                super().__init__(*args, **kwargs)
                started.append(self)

        patch = unittest.mock.patch.object(lanes.subprocess, "Popen", _Recording)
        patch.start()
        self.addCleanup(patch.stop)

    def _watchdogs(self) -> list[subprocess.Popen]:
        return [p for p in self.started if "-c" in p.args and lanes._WATCHDOG in p.args]

    def _run(self, on_start) -> subprocess.CompletedProcess:
        return lanes._run_in_group([sys.executable, "-c", "print('ran')"], 30, self.cwd,
                                   self.env, on_start=on_start)

    def test_a_dead_watchdog_never_kills_the_child_with_sigpipe(self) -> None:
        """MUTANTS: `announce` writing the pipe with SIGPIPE at its default (rc -13, the
        command never runs); the SIGPIPE disposition left ignored for the command."""
        real = lanes._watchdog

        @contextlib.contextmanager
        def dead(grace=None):
            with real(grace) as arm:
                dog = self._watchdogs()[0]
                dog.kill()
                dog.wait()
                yield arm

        called: list[int] = []
        with unittest.mock.patch.object(lanes, "_watchdog", dead):
            try:
                done = self._run(lambda: called.append(1))
            except lanes.LandError:
                self.assertEqual([], called, "on_start ran before the refusal")
                return
        self.assertEqual(0, done.returncode, done.stderr)
        self.assertEqual("ran\n", done.stdout)
        self.assertEqual([1], called)

    @unittest.skipUnless(Path("/proc/self/status").exists(), "needs /proc")
    def test_a_command_run_after_a_dead_watchdog_gets_the_default_sigpipe(self) -> None:
        """The command's own SIGPIPE disposition is the default, whether or not the watchdog
        was alive when it was named."""
        real = lanes._watchdog

        @contextlib.contextmanager
        def dead(grace=None):
            with real(grace) as arm:
                dog = self._watchdogs()[0]
                dog.kill()
                dog.wait()
                yield arm

        with unittest.mock.patch.object(lanes, "_watchdog", dead):
            done = lanes._run_in_group(["cat", "/proc/self/status"], 30, self.cwd, self.env)
        ignored = int(re.search(r"SigIgn:\s*([0-9a-f]+)", done.stdout).group(1), 16)
        self.assertEqual(0, ignored & (1 << (signal.SIGPIPE - 1)), done.stdout)

    def test_no_killpg_runs_without_a_watchdog(self) -> None:
        """MUTANT: a watchdog started where `os.killpg` is missing (one is recorded)."""
        killpg = os.killpg
        del os.killpg
        self.addCleanup(setattr, os, "killpg", killpg)
        called: list[int] = []
        done = self._run(lambda: called.append(1))
        self.assertEqual(0, done.returncode, done.stderr)
        self.assertEqual("ran\n", done.stdout)
        self.assertEqual([1], called)
        self.assertEqual([], self._watchdogs())


class LastReviewGapTests(unittest.TestCase):
    """A behaviour no test held (BG2226)."""

    @unittest.skipUnless(hasattr(os, "killpg") and Path("/proc").is_dir(), "needs killpg, /proc")
    def test_a_command_that_ends_normally_ends_its_arm(self) -> None:
        """An interrupt after a bounded command has ended, before `_bounded` returns, leaves what
        the command left running alone: the watchdog was told it is done. MUTANT: `arm.ended()`
        dropped at the normal end, so the watchdog ends the group."""
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        noted = Path(tmp.name) / "pid"

        class _Interrupted(subprocess.Popen):
            def __exit__(self, *exc):
                super().__exit__(*exc)
                raise KeyboardInterrupt

        with unittest.mock.patch.object(lanes.subprocess, "Popen", _Interrupted):
            with self.assertRaises(KeyboardInterrupt):
                lanes._bounded(["sh", "-c", f"sleep 30 >/dev/null 2>&1 & echo $! > {noted}"],  # noqa: SLF001
                               30, grace=0.2)
        pid = int(noted.read_text(encoding="utf-8"))
        state = Path(f"/proc/{pid}/stat")
        alive = state.is_file() and state.read_text().rsplit(")", 1)[1].split()[0] != "Z"
        if alive:
            self.addCleanup(os.kill, pid, signal.SIGKILL)
        self.assertTrue(alive, "the watchdog ended a command that had ended normally")


class HeadlessEffortTests(_LaneCase):
    """BG1539 AC2: a headless lane's record holds exactly the effort its command carried."""

    def _stamp(self, effort: str) -> None:
        """The plan `sprint plan --write` writes, its row for the unit stamped with `effort`."""
        _write(self.root, "sdlc-studio/.local/sprint-plan.json", json.dumps(
            {"batch": [{"id": UNIT, "points": 2,
                        "effort": {"builder": effort, "reviewer": "high"}}]}))

    def _fresh_run(self, harness: str) -> tuple[int, str, dict]:
        """Run `harness` with no earlier lane record left, so the one record is this run's."""
        shutil.rmtree(self.root / lanes.RUN_RECORDS, ignore_errors=True)
        rc, out = self._run(harness)
        return rc, out, (self._record() if self._records() else {})

    def test_the_lane_row_records_the_effort_the_command_carried(self) -> None:
        """MUTANTS: the record copies the plan's stamp whatever the command carried, as the
        report read it; an effort flag passed to a harness no flag table names; a harness the
        table names given the flag but a record saying none; the run's "effort: not applied"
        line left out, or printed for a lane whose command carried the effort or asked for
        none."""
        self._stamp("low")
        for harness, (binary, _fixture, _flags, _model) in HARNESSES.items():
            with self.subTest(harness=harness):
                rc, out, record = self._fresh_run(harness)
                self.assertEqual(0, rc, out)
                argv = [a for a in self._called(binary)["argv"] if f"Unit: {UNIT}" not in a]
                carried = [a for a in argv if "effort" in a.lower() or a == "low"]
                self.assertEqual([], carried, f"{harness} was passed an effort flag: {argv}")
                self.assertIsNone(record["effort"], record)
                self.assertEqual("low", record["effort_stamped"])
                self.assertIn(harness, record["effort_reason"])
                self.assertIn("no effort flag", record["effort_reason"])
                self.assertIn(f"\n  effort: not applied - {record['effort_reason']}\n", out)
        # the flag and the record together: a harness the table names carries both
        with unittest.mock.patch.dict(lanes.HEADLESS_EFFORT_FLAGS, {"claude": "--effort"}):
            rc, out, record = self._fresh_run("claude")
        self.assertEqual(0, rc, out)
        argv = self._called("claude")["argv"]
        self.assertEqual("low", argv[argv.index("--effort") + 1])
        self.assertEqual(("low", "low", None), tuple(record[k] for k in (
            "effort", "effort_stamped", "effort_reason")))
        self.assertNotIn("effort:", out)
        # inherit, the session's own effort, asks the command for nothing to carry
        self._stamp("inherit")
        rc, out, record = self._fresh_run("claude")
        self.assertEqual(0, rc, out)
        self.assertNotIn("--effort", self._called("claude")["argv"])
        self.assertEqual((None, "inherit", None), tuple(record[k] for k in (
            "effort", "effort_stamped", "effort_reason")))
        self.assertNotIn("effort:", out)


if __name__ == "__main__":
    unittest.main()
