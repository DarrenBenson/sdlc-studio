"""BG1610: a commit stopped at lane land's bound leaves no hook, or child of one, running.

`sprint lane land` commits through the repository's hooks under `lanes.COMMIT_TIMEOUT`. On the
bound only git was killed, so the commit-msg hook it ran, and whatever that hook started, were
reparented and ran on, loading the host while the land said they were stopped. Each case runs
`sprint.py lane land` as its own process, `lanes.COMMIT_TIMEOUT` shrunk in it, on
`test_lane_land`'s throwaway repository with a commit-msg hook stub that starts a long-lived
child and waits on it, then checks after that process exits that neither is left running.
"""
# test-census-subject: .claude/skills/sdlc-studio/scripts/lib/lanes.py
from __future__ import annotations

import ast
import contextlib
import io
import os
import signal
import subprocess
import sys
import threading
import time
import unittest
import unittest.mock
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_lane_land as base  # noqa: E402 - the lane fixture every landing case shares

from lib import drive  # noqa: E402

A = base.A
#: the bound the land runs under, in seconds: well past git's own start, well short of the child
BOUND = 3
#: a commit-msg hook that records its pid, starts a child that would run 300 s, and waits on it;
#: each pid is written under a temporary name and renamed into place, so is never seen empty
HOOK = """#!/bin/sh
echo $$ > "{dir}/hook.pid.tmp" && mv "{dir}/hook.pid.tmp" "{dir}/hook.pid"
sleep 300 &
echo $! > "{dir}/child.pid.tmp" && mv "{dir}/child.pid.tmp" "{dir}/child.pid"
wait
"""
#: `sprint.py` run as a command, with the commit's bound shrunk in its own process
LAND = ("import runpy, sys\n"
        "sys.path.insert(0, sys.argv[1])\n"
        "from lib import lanes\n"
        f"lanes.COMMIT_TIMEOUT = {BOUND}\n"
        "sys.argv = [sys.argv[2], *sys.argv[3:]]\n"
        "runpy.run_path(sys.argv[0], run_name='__main__')\n")
#: how long WATCHED holds back each `announce`, in seconds: the command does not start until the
#: group id has been handed to the watchdog, so a kill in that time leaves nothing running
HOLD = 0.5
#: a prelude that wraps `lanes._watchdog` in the process it starts, the watchdog itself real:
#: each `arm.announce()` (run in the new process, before it executes the command) waits HOLD
#: seconds, hands the group id over through the real `announce`, and only then writes it to
#: `armed.<pgid>`, which `_pid` reads, in the directory `sys.argv[2]` named when the prelude ran
#: (kept, as the code after it may rewrite `sys.argv`); `sys.argv[1]` is the scripts directory
WATCHED = ("import contextlib, os, sys, time\n"
           "sys.path.insert(0, sys.argv[1])\n"
           "from lib import lanes\n"
           "real, marks = lanes._watchdog, sys.argv[2]\n"
           "@contextlib.contextmanager\n"
           "def watched(*args, **kwargs):\n"
           "    with real(*args, **kwargs) as arm:\n"
           "        named = arm.announce\n"
           "        def announce():\n"
           f"            time.sleep({HOLD})\n"
           "            named()\n"
           "            with open(os.path.join(marks, f'armed.{os.getpid()}'), 'w') as out:\n"
           "                out.write(f'{os.getpid()}\\n')\n"
           "        arm.announce = announce\n"
           "        yield arm\n"
           "lanes._watchdog = watched\n")
#: `sprint.py` run as a command under WATCHED: `sys.argv[3]` is the script, the rest its arguments
WATCHED_SPRINT = WATCHED + ("import runpy\n"
                            "sys.argv = [sys.argv[3], *sys.argv[4:]]\n"
                            "runpy.run_path(sys.argv[0], run_name='__main__')\n")


#: a prelude that makes the lane's own process die in the window between the command's start and
#: the watchdog being handed its group: `Popen` for a command run through `sh` records the
#: command's pid (its group id) in `window.pgid` in the directory `sys.argv[2]` and kills this
#: process outright once it has returned; the watchdog's own `Popen` is untouched
WINDOW = ("import os, signal, subprocess, sys\n"
          "sys.path.insert(0, sys.argv[1])\n"
          "from lib import lanes\n"
          "marks, real = sys.argv[2], subprocess.Popen\n"
          "class Dying(real):\n"
          "    def __init__(self, cmd, *args, **kwargs):\n"
          "        super().__init__(cmd, *args, **kwargs)\n"
          "        if cmd[0] == 'sh':\n"
          "            with open(os.path.join(marks, 'window.pgid'), 'w') as out:\n"
          "                out.write(f'{self.pid}\\n')\n"
          "            os.kill(os.getpid(), signal.SIGKILL)\n"
          "subprocess.Popen = Dying\n")
#: the command the window case runs: it ignores SIGTERM and starts a child that would run 300 s
WINDOW_CMD = "trap '' TERM; echo $$ > \"{dir}/hook.pid\"; sleep 300 & wait"
#: a prelude that interrupts the lane's process at one moment, named in `sys.argv[4]`, once a
#: command run through `sh` runs: before its `Popen` has returned, by Ctrl-C ("start", and "hurried",
#: where the wait for the watchdog runs out at once, as it does for a long grace), by an exit
#: ("exit") or by an error ("error"); or in its wait, by what a Ctrl-C raises, with a second as the lane sets out
#: to end the group ("twice"), or with a lane that takes the group for ended ("ended")
PRESSED = ("import os, signal, subprocess, sys, time\n"
           "sys.path.insert(0, sys.argv[1])\n"
           "from lib import lanes\n"
           "marks, when, real = sys.argv[2], sys.argv[4], subprocess.Popen\n"
           "def stop(*_a):\n"
           "    raise KeyboardInterrupt\n"
           "class Pressed(real):\n"
           "    def __init__(self, cmd, *args, **kwargs):\n"
           "        super().__init__(cmd, *args, **kwargs)\n"
           "        if cmd[0] != 'sh':\n"
           "            return\n"
           "        while not os.path.exists(os.path.join(marks, 'hook.pid')):\n"
           "            time.sleep(0.01)\n"
           "        if when in ('start', 'hurried'):\n"
           "            os.kill(os.getpid(), signal.SIGINT)\n"
           "            time.sleep(60)\n"
           "        if when in ('exit', 'error'):\n"
           "            raise SystemExit(7) if when == 'exit' else ValueError('stopped')\n"
           "    def communicate(self, *args, **kwargs):\n"
           "        return stop() if self.args[0] == 'sh' else super().communicate(*args, **kwargs)\n"
           "    def wait(self, timeout=None):\n"
           "        if timeout == 10 and when == 'hurried':\n"
           "            raise subprocess.TimeoutExpired(self.args, timeout)\n"
           "        return super().wait(timeout)\n"
           "subprocess.Popen = Pressed\n"
           "if when in ('twice', 'ended'):\n"
           "    lanes._kill_group = stop if when == 'twice' else lambda *a: False\n")
#: the two ways the lane runs a command, each ending in the call that starts it
WINDOW_PATHS = {
    "_bounded": "lanes._bounded(['sh', '-c', sys.argv[3]], 600, 0.2)\n",
    "_run_in_group": ("lanes._run_in_group(['sh', '-c', sys.argv[3]], 600, "
                      "__import__('pathlib').Path(marks), dict(os.environ))\n"),
}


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


def _sigkill(pid: int) -> None:
    with contextlib.suppress(OSError):
        os.kill(pid, signal.SIGKILL)


def _outlives(pid: int, seconds: float = 2.0) -> bool:
    """Whether `pid` still runs `seconds` from now: a killed process is reaped by whoever
    inherits it a moment after the kill, so the wait is polled."""
    deadline = time.monotonic() + seconds
    while _running(pid):
        if time.monotonic() > deadline:
            return True
        time.sleep(0.02)
    return False


def _sigkill_group(pgid: int) -> None:
    with contextlib.suppress(OSError):
        os.killpg(pgid, signal.SIGKILL)


def _group_outlives(pgid: int, seconds: float) -> bool:
    """Whether the process group `pgid` still has a live member `seconds` from now; polled,
    since the members of a killed group are reaped a moment after the kill."""
    deadline = time.monotonic() + seconds
    while True:
        try:
            os.killpg(pgid, 0)
        except ProcessLookupError:
            return False
        if time.monotonic() > deadline:
            return True
        time.sleep(0.02)


def _read_pid(path: Path) -> int | None:
    """The pid `path` holds, or None while it is missing or holds no integer yet."""
    try:
        return int(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


class _Clock:
    """Stands in for the `time` module a wait loop reads. `sleep` moves `now` on without
    sleeping and a read of `monotonic()` leaves it where it is, so a case reads how long a wait
    ran on this clock, never on the wall, and a busy machine cannot fail it. A `sleep` that
    carries `now` past `limit` raises, and so does any read after the `max_reads`th: a wait
    loop that never gives up ends the case instead of hanging it, whether it sleeps between
    its reads or polls `monotonic()` without sleeping."""

    #: the reads of `monotonic()` a wait may make before the clock ends it
    max_reads = 10_000

    def __init__(self, limit: float = 60) -> None:
        self.now, self.limit, self.reads = 0.0, limit, 0

    def monotonic(self) -> float:
        self.reads += 1
        if self.reads > self.max_reads:
            raise AssertionError(
                f"the wait read the test's clock more than {self.max_reads} times")
        return self.now

    def sleep(self, seconds: float) -> None:
        self.now += seconds
        if self.now > self.limit:
            raise AssertionError(f"the wait ran past {self.limit} s on the test's clock")


class _CtrlCTimer:
    """Presses Ctrl-C (SIGINT to this process, through `kill`) once `started()` holds, polling
    it for at most `deadline` seconds. It presses nothing if the wait runs out or `stop()` comes
    first, and `stop()` takes the same lock as the press, so no SIGINT follows a stop."""

    def __init__(self, started, deadline: float = 30, kill=os.kill) -> None:
        self.started, self.deadline, self._kill = started, deadline, kill
        self._stopped, self._lock = threading.Event(), threading.Lock()
        self.thread = threading.Thread(target=self._run, daemon=True)

    def start(self) -> _CtrlCTimer:
        self.thread.start()
        return self

    def _run(self) -> None:
        end = time.monotonic() + self.deadline
        while not self._stopped.is_set() and time.monotonic() < end:
            if self.started():
                with self._lock:
                    if not self._stopped.is_set():
                        self._kill(os.getpid(), signal.SIGINT)
                return
            self._stopped.wait(0.01)

    def stop(self) -> None:
        """End the wait, then join the thread for no less than its own deadline; a thread
        still alive after that fails the case rather than outliving it."""
        with self._lock:
            self._stopped.set()
        self.thread.join(self.deadline)
        if self.thread.is_alive():
            raise AssertionError("the Ctrl-C timer outlived its test")


def _ctrl_c_timer_sites(source: str) -> list[tuple[int, str, str | None, bool]]:
    """Each `_CtrlCTimer` in `source` built to press a real Ctrl-C (no `kill`, or `os.kill`), as
    (line, enclosing function, name it is bound to, whether a `finally` in that function calls
    `<name>.stop()`). A timer joined any other way, or never bound to a name, is not stopped:
    `stop()` alone joins for the timer's own deadline and fails the case if it outlives it."""
    sites: list[tuple[int, str, str | None, bool]] = []
    seen: set[int] = set()
    for func in ast.walk(ast.parse(source)):
        if not isinstance(func, (ast.FunctionDef, ast.AsyncFunctionDef)):
            continue
        stopped = {call.func.value.id for node in ast.walk(func) if isinstance(node, ast.Try)
                   for stmt in node.finalbody for call in ast.walk(stmt)
                   if isinstance(call, ast.Call) and isinstance(call.func, ast.Attribute)
                   and call.func.attr == "stop" and isinstance(call.func.value, ast.Name)}
        bound = {id(call): assign.targets[0].id for assign in ast.walk(func)
                 if isinstance(assign, ast.Assign) and len(assign.targets) == 1
                 and isinstance(assign.targets[0], ast.Name)
                 for call in ast.walk(assign.value)}
        for call in ast.walk(func):
            if not (isinstance(call, ast.Call) and isinstance(call.func, ast.Name)
                    and call.func.id == "_CtrlCTimer") or id(call) in seen:
                continue
            seen.add(id(call))
            kill = [kw.value for kw in call.keywords if kw.arg == "kill"] + call.args[2:3]
            if kill and ast.unparse(kill[0]) != "os.kill":
                continue  # a stand-in `kill`: this timer never sends a real SIGINT
            name = bound.get(id(call))
            sites.append((call.lineno, func.name, name, name in stopped))
    return sites


class CommitTimeoutSettingTests(base._LaneFixture):
    """US1381: `sprint.commit_timeout_s` bounds every commit a lane makes."""

    def _set(self, value: str) -> None:
        path = self.root / "sdlc-studio" / ".config.yaml"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(f"sprint:\n  commit_timeout_s: {value}\n", encoding="utf-8")

    def _sleeping_hook(self, name: str) -> None:
        hook = self.log.parent / "hooks" / name
        hook.write_text("#!/bin/sh\nsleep 30\n", encoding="utf-8")
        hook.chmod(0o755)

    def _bound(self) -> tuple[float, str]:
        err = io.StringIO()
        with contextlib.redirect_stderr(err):
            return base.lanes.commit_timeout(self.root), err.getvalue()

    def _waits(self) -> list[int]:
        """The timeouts drive gives the two landings it waits on: the walk's and the step's."""
        seen: list[int] = []

        def stub(root, script, *args, timeout=None, **_kw):
            seen.append(timeout)
            return subprocess.CompletedProcess([script, *args], 1, "", "stubbed")

        unit_wt = self.root / base.lanes.RUN_WORKTREES / f"lane-{A.lower()}"
        message = unit_wt / base.lanes.HAND_IN / base.lanes.COMMIT_MSG
        message.parent.mkdir(parents=True, exist_ok=True)
        message.write_text("x\n", encoding="utf-8")
        walker = drive._Wave(self.root, "claude", None, None, [A])
        with unittest.mock.patch.object(drive, "run_script", stub), \
                unittest.mock.patch.object(drive.lanes, "record_agent", lambda *a, **k: None), \
                unittest.mock.patch.object(drive, "_handed_in", lambda wt: [A]), \
                contextlib.redirect_stdout(io.StringIO()), \
                contextlib.redirect_stderr(io.StringIO()):
            for wait in (lambda: drive._walk_steps(walker, A),
                         lambda: drive._after_builder(self.root, "a1", self.wt,
                                                      {"batch": [A]}, {})):
                with self.assertRaises(drive._Stop):
                    wait()
        return seen

    def test_every_commit_a_lane_makes_reads_the_setting(self) -> None:
        self.assertEqual((1800, ""), self._bound(), "unset is not 1800")
        self.assertEqual([2400, 2400], self._waits())
        for value in ("soon", "0", "-5", "true", ".inf", "[5]"):
            with self.subTest(value=value):
                self._set(value)
                bound, warned = self._bound()
                self.assertEqual(1800, bound)
                self.assertIn("warning: sprint.commit_timeout_s is", warned)
                self.assertIn("using 1800", warned)
        self._set("2")
        self.assertEqual((2, ""), self._bound())
        self.assertEqual([602, 602], self._waits(), "a wait on a landing keeps its own number")
        # drive's paperwork commit, stopped at the setting
        self._sleeping_hook("pre-commit")
        note = self.root / "sdlc-studio" / "note.md"
        note.write_text("x\n", encoding="utf-8")
        head = base._git(self.root, "rev-parse", "HEAD")
        with unittest.mock.patch.dict(os.environ, self._env(), clear=True):
            done, _paths = drive.paperwork(self.root, A)
        self.assertEqual(124, done.returncode, done.stderr)
        self.assertIn("ran past 2s", done.stderr)
        self.assertIn("sprint.commit_timeout_s", done.stderr)
        self.assertEqual(head, base._git(self.root, "rev-parse", "HEAD"))
        # lane land's commit
        self._stage("src/a.py", "A = 2\n")
        self._hand_in()
        landed = self._land(A)
        out = landed.stdout + landed.stderr
        self.assertEqual(1, landed.returncode, out)
        self.assertIn("the commit's hooks ran past 2s and were stopped", out)
        self.assertIn("`sprint.commit_timeout_s`", out)
        self.assertEqual(head, base._git(self.root, "rev-parse", "HEAD"))


class LandCommitTimeoutKillsHooksTests(base._LaneFixture):

    def setUp(self) -> None:
        super().setUp()
        self.dir = self.log.parent
        hook = self.dir / "hooks" / "commit-msg"
        hook.write_text(HOOK.format(dir=self.dir), encoding="utf-8")
        hook.chmod(0o755)

    def _pid(self, name: str, seconds: float = 30) -> int:
        """The pid in the file `name`, waited for under `seconds` until it holds one: read
        sooner, the file can be missing, or empty if its writer creates it before writing."""
        path = self.dir / name
        deadline = time.monotonic() + seconds
        while (pid := _read_pid(path)) is None:
            if time.monotonic() > deadline:
                raise AssertionError(f"timed out waiting for a pid in {name}")
            time.sleep(0.01)
        self.addCleanup(_sigkill, pid)  # a case that fails leaves nothing of the hook behind
        return pid

    def _land_bounded(self) -> subprocess.CompletedProcess:
        return subprocess.run(
            [sys.executable, "-B", "-c", LAND, str(base.SCRIPTS), str(base.SPRINT), "lane",
             "land", "--worktree", str(self.wt), "--units", A, "--root", str(self.root)],
            capture_output=True, text=True, timeout=120, cwd=str(self.root),
            env=self._env(), check=False)

    def test_the_bound_stops_the_hook_and_its_child_and_commits_nothing(self) -> None:
        """MUTANT: the commit run with `subprocess.run(..., timeout=...)` again, or `Popen`
        with no session of its own (only git is killed; the hook and its child run on)."""
        main_before = base._git(self.root, "rev-parse", "HEAD")
        self._stage("src/a.py", "A = 2\n")
        self._hand_in()
        r = self._land_bounded()
        out = r.stdout + r.stderr
        self.assertEqual(1, r.returncode, out)
        self.assertIn(f"the commit's hooks ran past {BOUND}s and were stopped, so nothing was "
                      f"committed and main is as it was", out)
        # positive control: the hook ran, and started its child, before the bound fired
        hook, child = self._pid("hook.pid"), self._pid("child.pid")
        self.assertFalse(_outlives(hook), "the commit-msg hook outlived the land")
        self.assertFalse(_outlives(child), "the hook's child outlived the land")
        self.assertEqual(main_before, base._git(self.root, "rev-parse", "HEAD"))
        self.assertTrue(self.wt.is_dir(), "the worktree was removed after the bound fired")
        self.assertEqual("src/a.py", base._git(self.wt, "diff", "--cached", "--name-only"))
        gitdir = Path(base._git(self.wt, "rev-parse", "--absolute-git-dir"))
        self.assertFalse((gitdir / "index.lock").exists(), "the stopped commit left index.lock")

    def test_a_ctrl_c_during_the_commit_stops_its_group_and_propagates(self) -> None:
        """MUTANT: only a timeout ends the group (`except subprocess.TimeoutExpired` in
        `_bounded`), so a Ctrl-C leaves the child running, out of reach in its own session."""
        script = f'sleep 300 & echo $! > "{self.dir}/child.pid"; wait'
        # `verify_ac`, once imported here, handles SIGINT and holds back every later verifier on a
        # worker thread, so a pool test that ran next in this process was interrupted.
        self.addCleanup(signal.signal, signal.SIGINT,
                        signal.signal(signal.SIGINT, signal.default_int_handler))
        timer = _CtrlCTimer((self.dir / "child.pid").exists).start()
        try:
            with self.assertRaises(KeyboardInterrupt):
                base.lanes._bounded(["sh", "-c", script], 120, stdout=subprocess.PIPE,
                                    stderr=subprocess.STDOUT)
        finally:
            timer.stop()
        self.assertFalse(_outlives(self._pid("child.pid")), "the child outlived the Ctrl-C")

    def test_the_ctrl_c_timer_never_fires_after_its_test_ends(self) -> None:
        """MUTANT: the timer presses Ctrl-C once its wait ends whether or not the child
        started, ignores its stop, or is joined for less than its own deadline (the old
        `timer.join(10)` against a 30 s wait), so its SIGINT lands in a later test."""
        pressed: list[int] = []

        def record(pid: int, sig: int) -> None:  # stands in for os.kill: never a real SIGINT
            pressed.append(sig)

        # a child that never starts: the wait runs out and nothing is pressed
        expired = _CtrlCTimer(lambda: False, deadline=0.2, kill=record).start()
        expired.thread.join(5)
        self.assertFalse(expired.thread.is_alive(), "the timer outlived its own deadline")
        self.assertEqual([], pressed, "the timer pressed Ctrl-C for a child that never started")
        # a stop ends a 30 s wait long before its deadline
        lingering = _CtrlCTimer(lambda: False, deadline=30, kill=record).start()
        lingering._stopped.set()
        lingering.thread.join(5)
        self.assertFalse(lingering.thread.is_alive(), "the timer's wait ignored its stop")
        # the test ends first: the stop ends the wait and nothing is pressed after it
        started = threading.Event()
        waiting = _CtrlCTimer(started.is_set, deadline=30, kill=record).start()
        joins: list[float | None] = []
        join = waiting.thread.join
        waiting.thread.join = lambda timeout=None: (joins.append(timeout), join(timeout))[1]
        waiting.stop()  # fails the case if the thread outlives its join
        self.assertFalse(waiting.thread.is_alive(), "the timer outlived its test's stop")
        started.set()
        time.sleep(0.05)
        self.assertEqual([], pressed, "the timer pressed Ctrl-C after its test had ended")
        self.assertEqual(1, len(joins), "the stop did not join the timer")
        self.assertGreaterEqual(joins[0], waiting.deadline,
                                "the stop joins the timer for less than its own deadline")
        # a stop that lands between the poll seeing the child and the press: nothing is pressed
        racing = _CtrlCTimer(lambda: racing._stopped.set() or True, deadline=30, kill=record)
        racing.start().thread.join(5)
        self.assertEqual([], pressed, "the timer pressed Ctrl-C after a stop it raced")
        # positive control: a child that starts before the stop is pressed exactly once
        fired = _CtrlCTimer(lambda: True, deadline=30, kill=record).start()
        fired.thread.join(5)
        self.assertEqual([signal.SIGINT], pressed)

    def test_a_land_stopped_while_the_hook_runs_leaves_neither_running(self) -> None:
        """MUTANT: `_bounded` runs the commit with no watchdog: none is handed the hook's group,
        so the wait for `armed.<pgid>` times out. `lane land` stopped as a group (a `timeout`
        around it, a harness ending the command) dies by the SIGTERM, and the commit's own
        session kept its hook and the hook's child out of that group's reach. The hook starts
        only after its group has been handed to the watchdog (WATCHED holds that back HOLD seconds),
        so the land is stopped with the watchdog holding the hook's group."""
        self._stage("src/a.py", "A = 2\n")
        self._hand_in()
        land = subprocess.Popen(
            [sys.executable, "-B", "-c", WATCHED_SPRINT, str(base.SCRIPTS), str(self.dir),
             str(base.SPRINT), "lane", "land", "--worktree", str(self.wt), "--units", A,
             "--root", str(self.root)], cwd=str(self.root), env=self._env(),
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
        self.addCleanup(_sigkill, land.pid)
        deadline = time.monotonic() + 60
        while not (self.dir / "child.pid").exists() and time.monotonic() < deadline:
            time.sleep(0.02)
        hook, child = self._pid("hook.pid"), self._pid("child.pid")
        self._pid(f"armed.{os.getpgid(hook)}")
        os.killpg(land.pid, signal.SIGTERM)
        self.assertEqual(-signal.SIGTERM, land.wait(30), "the land outlived its own stop")
        self.assertFalse(_outlives(hook, 5.0), "the commit-msg hook outlived the stopped land")
        self.assertFalse(_outlives(child, 5.0), "the hook's child outlived the stopped land")

    def test_the_bound_gives_the_group_kill_grace_before_the_sigkill(self) -> None:
        """MUTANT: `_bounded` ends the group with no grace (SIGKILL straight after the SIGTERM).
        The hook stops on the SIGTERM in half a second, inside KILL_GRACE, so only a group
        given that grace lets it finish."""
        (self.dir / "hooks" / "commit-msg").write_text(
            "#!/bin/sh\n"
            f"trap 'sleep 0.5; echo stopped > \"{self.dir}/hook.stopped\"; exit 1' TERM\n"
            + HOOK.format(dir=self.dir).split("\n", 1)[1], encoding="utf-8")
        self._stage("src/a.py", "A = 2\n")
        self._hand_in()
        r = self._land_bounded()
        self.assertEqual(1, r.returncode, r.stdout + r.stderr)
        self.assertIn(f"the commit's hooks ran past {BOUND}s and were stopped", r.stderr)
        self.assertFalse(_outlives(self._pid("hook.pid")), "the hook outlived the land")
        self.assertTrue((self.dir / "hook.stopped").is_file(),
                        "the hook was killed before the grace let it stop")

    def test_the_watchdog_gives_the_group_the_bound_s_own_grace(self) -> None:
        """MUTANT: the watchdog is started with KILL_GRACE whatever grace `_bounded` was handed.
        This process killed outright while the command runs, once the watchdog holds the
        command's group id, the watchdog's SIGTERM leaves a member three seconds to stop, more
        than KILL_GRACE and less than the grace given."""
        marker = self.dir / "stopped"
        script = (f"trap 'sleep 3; echo stopped > \"{marker}\"; exit 0' TERM; "
                  f"echo $$ > \"{self.dir}/hook.pid\"; sleep 300 & wait")
        runner = WATCHED + "lanes._bounded(['sh', '-c', sys.argv[3]], 600, 6)\n"
        held = subprocess.Popen([sys.executable, "-B", "-c", runner, str(base.SCRIPTS),
                                 str(self.dir), script], env=self._env())
        self.addCleanup(_sigkill, held.pid)
        deadline = time.monotonic() + 30
        while not (self.dir / "hook.pid").exists() and time.monotonic() < deadline:
            time.sleep(0.02)
        hook = self._pid("hook.pid")
        self._pid(f"armed.{os.getpgid(hook)}")
        held.kill()
        held.wait(10)
        self.assertFalse(_outlives(hook, 10.0), "the watchdog left the command running")
        self.assertTrue(marker.is_file(), "the watchdog killed the group before its grace")

    def test_a_lane_killed_as_its_command_starts_leaves_no_member_of_the_group(self) -> None:
        """MUTANT: the command is let run the moment it is started, before the watchdog holds
        its group id (the hold on the start is removed): the lane's process, killed in the
        window after `Popen` returns, leaves the watchdog reading end-of-file with no group id,
        and the command, which ignores SIGTERM, and its child run on. Each of the two paths
        that run a command is killed there. The wait for the group to empty is polled to a
        bound a loaded machine does not reach, and the group is killed at cleanup."""
        for path, call in WINDOW_PATHS.items():
            with self.subTest(path=path):
                work = self.dir / path
                work.mkdir()
                runner = WINDOW + call
                lane = subprocess.run(
                    [sys.executable, "-B", "-c", runner, str(base.SCRIPTS), str(work),
                     WINDOW_CMD.format(dir=work)], env=self._env(), timeout=60, check=False,
                    stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                self.assertEqual(-signal.SIGKILL, lane.returncode, "the lane was not killed")
                pgid = _read_pid(work / "window.pgid")
                self.assertIsNotNone(pgid, "the lane was killed before it started the command")
                self.addCleanup(_sigkill_group, pgid)
                self.assertFalse(_group_outlives(pgid, 30.0),
                                 f"{path}: a member of the command's group outlived the lane")

    def test_a_ctrl_c_as_the_command_starts_leaves_no_member_of_the_group(self) -> None:
        """BG2222. An interruption before the lane holds the command, or as it sets out to end its
        group, leaves the group to the watchdog. MUTANTS: the interruption stands the watchdog
        down; only a Ctrl-C is one; the watchdog is killed when the wait for it runs out. The
        command ignores SIGTERM, so the watchdog has to see its grace out. Controls: once the lane
        says the group is ended, and on an error, which `Popen` raises only for a command that
        never ran, the watchdog is stood down and touches nothing."""
        for path, call in WINDOW_PATHS.items():
            for when, status, left in (("start", -signal.SIGINT, False), ("exit", 7, False),
                                       ("hurried", -signal.SIGINT, False),
                                       ("twice", -signal.SIGINT, False),
                                       ("ended", -signal.SIGINT, True), ("error", 1, True)):
                with self.subTest(path=path, when=when):
                    work = self.dir / f"{path}-{when}"
                    work.mkdir()
                    command = (f"trap '' TERM; echo $$ > {work}/hook.tmp; "
                               f"mv {work}/hook.tmp {work}/hook.pid; sleep 300 & wait")
                    try:
                        with open(work / "said", "w+", encoding="utf-8") as said:
                            lane = subprocess.run(
                                [sys.executable, "-B", "-c", PRESSED + call, str(base.SCRIPTS),
                                 str(work), command, when], env=self._env(), timeout=60,
                                check=False, stdout=subprocess.DEVNULL, stderr=said)
                            said.seek(0)
                            self.assertEqual(status, lane.returncode, said.read())
                        pgid = _read_pid(work / "hook.pid")
                        self.assertIsNotNone(pgid, "the command never ran")
                        self.assertEqual(left, _group_outlives(pgid, 3.0 if left else 30.0),
                                         f"{path}, {when}: whether the command's group ran on")
                    finally:
                        if pgid := _read_pid(work / "hook.pid"):
                            _sigkill_group(pgid)

    def test_a_hook_that_ends_in_time_still_commits(self) -> None:
        """Positive control for the bound: a hook that returns well inside it lands the lane."""
        (self.dir / "hooks" / "commit-msg").write_text("#!/bin/sh\nexit 0\n", encoding="utf-8")
        self._stage("src/a.py", "A = 2\n")
        self._hand_in()
        r = self._land_bounded()
        self.assertEqual(0, r.returncode, r.stdout + r.stderr)
        self.assertEqual(f"feat({A}): a is two", base._git(self.root, "log", "-1", "--format=%s"))

    def _throwaway(self) -> subprocess.Popen:
        """A process whose pid a pid file can hold: killed and reaped at cleanup."""
        proc = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(60)"])
        self.addCleanup(proc.wait)
        self.addCleanup(proc.kill)
        return proc

    def test_pid_waits_for_a_pid_file_its_writer_has_not_filled(self) -> None:
        """MUTANT: `_pid` reads the file the moment it is called. `echo $$ > file` caught
        between creating the file and writing to it leaves it empty (ValueError); a writer not
        yet started leaves it missing (OSError). Here the pid lands 0.3 s after the read begins."""
        path = self.dir / "hook.pid"
        for created in (True, False):
            with self.subTest(created=created):
                path.unlink(missing_ok=True)
                if created:
                    path.write_text("", encoding="utf-8")
                proc = self._throwaway()
                timer = threading.Timer(0.3, path.write_text, (f"{proc.pid}\n",),
                                        {"encoding": "utf-8"})
                timer.start()
                self.addCleanup(timer.cancel)
                self.assertEqual(proc.pid, self._pid("hook.pid"))

    def test_pid_gives_up_at_its_bound(self) -> None:
        """MUTANT: `_pid` ignores the bound it is handed, gives up before it, reads without
        waiting (it returns None, not the timeout), or polls without sleeping between its reads
        (the clock's ceiling on reads then ends it under another message): a pid file that
        never fills fails the case by name once the bound has passed and before one second
        has, both read on `_Clock`, so the case bounds no duration the wall clock measured."""
        (self.dir / "hook.pid").write_text("", encoding="utf-8")
        clock = _Clock()
        with unittest.mock.patch.object(sys.modules[__name__], "time", clock), \
                self.assertRaisesRegex(AssertionError, "timed out waiting for a pid in hook.pid"):
            self._pid("hook.pid", 0.2)
        self.assertGreaterEqual(clock.now, 0.2, "the wait gave up before its bound")
        self.assertLess(clock.now, 1, "the wait ignored its bound")

    def test_the_clock_ends_a_wait_that_never_gives_up(self) -> None:
        """MUTANT: `_Clock.sleep` never raises at its limit. A wait that keeps sleeping, its
        bound past the limit, then times out on its own bound, where the clock must end it at
        the limit: without that, a sleeping loop that never gives up runs on until the ceiling
        on reads stops it, or hangs the case if it reads no clock."""
        (self.dir / "hook.pid").write_text("", encoding="utf-8")
        clock = _Clock(limit=1)
        with unittest.mock.patch.object(sys.modules[__name__], "time", clock), \
                self.assertRaisesRegex(AssertionError, "the wait ran past 1 s on the test's clock"):
            self._pid("hook.pid", 10)
        self.assertLess(clock.now, 2, "the clock ran on past its limit")

    def test_the_clock_ends_a_busy_wait_that_never_sleeps(self) -> None:
        """MUTANT: `_Clock.monotonic` counts no reads, raises at its ceiling rather than past
        it, carries a ceiling other than 10,000, or moves `now` on. A wait that polls
        `monotonic()` without sleeping never moves the clock on, so neither its own bound nor the clock's limit can
        end it, and only the ceiling on reads does. This one stops itself at 100,000 reads, so
        a clock that never ends it fails the case rather than hanging it."""
        clock = _Clock()
        with self.assertRaisesRegex(AssertionError,
                                    "the wait read the test's clock more than 10000 times"):
            for read in range(1, 100_001):  # a busy wait: it reads the clock and never sleeps
                clock.monotonic()
        self.assertEqual(read, 10_001, "the clock did not end the wait at its ceiling")
        self.assertEqual(clock.now, 0, "a read moved the clock on")

    def test_the_hook_moves_its_pid_files_into_place(self) -> None:
        """MUTANT: the hook writes a pid file in place, `echo $$ > file` creating it empty
        before the write. Pid files already there read-only cannot be written in place, though
        a rename over them lands, and no temporary name is left behind."""
        if os.geteuid() == 0:
            self.skipTest("root writes a read-only file in place")
        work, fake = self.dir / "atomic", self.dir / "atomic-bin"
        work.mkdir()
        fake.mkdir()
        (fake / "sleep").write_text("#!/bin/sh\nexit 0\n", encoding="utf-8")
        (fake / "sleep").chmod(0o755)
        for name in ("hook.pid", "child.pid"):
            (work / name).write_text("old", encoding="utf-8")
            (work / name).chmod(0o444)
        hook = self.dir / "atomic-hook"
        hook.write_text(HOOK.format(dir=work), encoding="utf-8")
        hook.chmod(0o755)
        env = {**os.environ, "PATH": f"{fake}{os.pathsep}{os.environ.get('PATH', '')}"}
        proc = subprocess.Popen([str(hook)], env=env, stdin=subprocess.DEVNULL,
                                stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        out, _ = proc.communicate(timeout=60)
        self.assertEqual(0, proc.returncode, out)
        self.assertEqual(proc.pid, _read_pid(work / "hook.pid"), out)
        self.assertNotIn(_read_pid(work / "child.pid"), (None, proc.pid), out)
        self.assertEqual(["child.pid", "hook.pid"], sorted(p.name for p in work.iterdir()))


class CtrlCTimerTests(unittest.TestCase):

    def _assert_stopped(self, source: str, name: str) -> None:
        """Fail at the first real Ctrl-C timer in `source` not stopped in a `finally`, naming
        its file, line and test."""
        for line, func, bound, stopped in _ctrl_c_timer_sites(source):
            self.assertTrue(stopped, f"{name}:{line} {func}: the Ctrl-C timer "
                                     f"{bound or '(unbound)'} is not stopped with .stop() in a "
                                     f"finally, so its SIGINT can outlive the test")

    def test_the_ctrl_c_test_stops_its_timer(self) -> None:
        """BG2001. MUTANT: the Ctrl-C test's `timer.stop()` is replaced by a bounded join
        (`timer.thread.join(10)`, shorter than the timer's 30 s wait), moved out of its `finally`,
        or dropped, so its SIGINT can land in a later test; `stop()` is only pinned on the
        helper by `test_the_ctrl_c_timer_never_fires_after_its_test_ends`."""
        path = Path(__file__)
        source = path.read_text(encoding="utf-8")
        # positive control: the Ctrl-C test's own timer is found, so the check is not vacuous
        sites = _ctrl_c_timer_sites(source)
        self.assertIn("test_a_ctrl_c_during_the_commit_stops_its_group_and_propagates",
                      [func for _, func, _, _ in sites], sites)
        self._assert_stopped(source, path.name)
        # negative controls: the bug's own bounded join, and a stop moved out of its `finally`,
        # each refused through the same assertion, naming the Ctrl-C test's call site
        old = "        finally:\n            timer.stop()\n"
        self.assertEqual(1, source.count(old), "the Ctrl-C test's call site moved")
        for new in ("        finally:\n            timer.thread.join(10)\n",
                    "            timer.stop()\n        finally:\n            pass\n"):
            with self.assertRaisesRegex(AssertionError, rf"{path.name}:\d+ "
                                        "test_a_ctrl_c_during_the_commit_stops_its_group"):
                self._assert_stopped(source.replace(old, new), path.name)
        # a timer given `os.kill` by name presses a real Ctrl-C; one given a stand-in does not
        built = ("def case():\n    real = _CtrlCTimer(f, kill=os.kill).start()\n"
                 "    fake = _CtrlCTimer(f, kill=record).start()\n")
        self.assertEqual([(2, "case", "real", False)], _ctrl_c_timer_sites(built))

if __name__ == "__main__":
    unittest.main()
