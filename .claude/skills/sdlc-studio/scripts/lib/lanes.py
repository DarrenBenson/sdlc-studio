"""`sprint lane land`: land builders' staged lanes on the branch the root has checked out.

A builder works in its own git worktree, stages its unit's Affects and stops, leaving a commit
message and its self-check files at the hand-in path `sdlc-studio/.local/lane/`. Landing that
lane is then one command, so the minutes the commit hook takes are paid in no agent's context:

1. copy the hand-in files out of the worktree, to `sdlc-studio/.local/lane/landed/<worktree>/`
   under the root, since removing the worktree removes them, emptying that directory first so
   nothing an earlier landing of the same worktree name left there survives, and removing each
   unit's QA brief, so a brief found after the landing is one this landing wrote;
2. discard the unstaged edit `verify_ac.py run` leaves in each unit's own story or bug, which no
   commit of the Affects carries and the root's verify rewrites, put back what a builder's own
   `self-check record` left out of the index (the ledger and its mutants file), which step 6
   records on the root, and replay the staged change onto the root's branch, still staged, so the hooks judge
   it on the code it lands on; then commit it in the worktree through the repository's hooks,
   never a bypass. Any other unstaged edit or untracked file outside the hand-in path is
   refused, each named, before any commit and before any hook runs, and nothing is discarded;
3. rebase the worktree's branch onto the root's branch, aborting and naming the files on a
   conflict;
4. fast-forward the root's branch to it;
5. remove the worktree and delete its branch;
6. record each unit's self-check on the root with `critic.py self-check record`, under
   `--author` when given, else the building seat the unit's lane brief recorded, in its
   `<holder> (<role>)` form, else the worktree's directory name, then name the records it wrote
   that changed at the root (`LEFT_FOR_PAPERWORK`), for the paperwork commit to carry;
7. write each unit's QA brief with `critic.py brief --seat qa` to
   `sdlc-studio/.local/briefs/<unit>-qa.txt`, printing its review tier and fingerprint; a
   high-risk unit's repair is briefed first to the seat whose REJECT stands instead, saved at the
   same path, then to every other seat that judged the delivery before the repair, each saved at
   `<unit>-<seat>-seat.txt` and named on the unit's line (`critic.repair_seat`). A unit
   whose latest verdict is an unanswered REJECT has its brief open with a line naming that
   reviewer, to be resumed for round two, and the landing prints the line beside the path. A unit
   left with no brief has `<unit>-qa.none` beside it instead, naming this landing and why it
   wrote none;
8. from the agent `--agent` names, else from a worktree named `agent-<id>`, the harness's name
   for a builder agent's worktree (`--agent` is for a fresh agent working in a worktree made
   again under the first agent's name),
   record each unit's return priced from that agent's transcript through the `price` the
   caller hands in (`sprint lane land` hands in what `lane return --agent <id>` records), and
   name each unit it could not price.

Several worktrees named together land as one commit, so the hooks run once for them all. Each
unit belongs to the worktree whose hand-in carries its claims or mutants file, and keeps that
worktree's kept hand-in, self-check author and transcript. Each staged change is replayed onto
the root's branch in its own worktree, the later ones are added to the first's staged change,
and the first commits with its own subject, its scope naming every landed unit, the later
messages as body, and a `Refs:` trailer per unit. The later worktrees are brought to the landed
commit before they are removed. A file two of them stage with different content, a unit whose
hand-in is in none or several of them, a worktree named twice, and a worktree after the first
holding commits ahead of the root's branch, which landing only its staged change would leave
behind, are refused before anything moves; a change that will not apply beside the first's, or a commit
the hooks refuse, takes the added changes back out, so every worktree holds its own staged
change and nothing landed. The commit's output is kept in every worktree's kept hand-in, so a
refusal reaches each unit's repair brief.

Before step 1, each unit's self-check its hand-in carries is judged as step 6 would record it,
by the critic's own `check_self_check`, against the unit's Affects as the landing leaves them on
the root: the staged copy of whichever worktree of the landing changes them, the unit's own or
another's, and the root's where none does. One it would
refuse, a required surface missing above all, stops the landing with exit 2 and nothing moved:
the worktree, its staged change and the root's branch are as they were, so the builder repairs
the hand-in in place. A unit `review.solution_review` names is refused the same way, every
one named in one message, unless its worktree holds its approach note, read from
`.sdlc-hand-in/` at the worktree's top first and then from the hand-in, and its latest
solution review is a GO bound to the note's digest as it stands; each agreed unit's line is
printed once the markdown below passes. Each worktree's staged markdown is then linted, each file under the
markdownlint config nearest above it in the worktree (a dot-directory's page with none of its
own there under the one config that dot-directory tracks, as the commit hook lints `.claude/`),
and a lint failure stops the landing the same way, naming the file and the rule; a file no
config governs is not linted, and a linter that cannot be found is said, never read as a pass.

A failure in steps 2 to 4 stops the landing there and names the worktree to resume in. A hook
refusal leaves the staged change, the worktree and the root's branch as they were; a conflict
aborts the rebase and leaves the root's branch as it was. Re-running after a repair starts the
landing again: a branch with nothing staged but commits ahead is rebased and landed without a
second commit. After the fast-forward nothing stops: a worktree that cannot be removed unforced
is left in place, and a unit whose self-check or brief is refused is named while the others are
briefed.

Every landing keeps a land record, `landed/<worktree>.land.json` for the first worktree named:
its worktrees, their paths and branches, and units, the worktree each unit was built in
(`owners`) and the author its self-check was recorded under (`authors`), the steps of
`LAND_STEPS` it completed, the step it stopped at, the units it briefed and, once the root's
branch moved, the commit.
`--resume` runs only the steps the record does not name as completed: the hand-in it kept is
read, never emptied or copied again, a unit already briefed keeps its brief, and a worktree the
removal step took away is not looked for. A resume with no record, or with one whose landing
completed, is refused. A repair's `sprint lane brief` reads the record to recreate the worktree
the removal step took away (`restore_for_repair`), so the builder that built the unit can be
resumed where it worked.

Exit 2 is a refusal before anything was committed, 1 a landing that stopped part way or a unit
whose self-check or brief was not written, 0 a landed lane with every unit briefed, priced or
not.

`sprint lane accept` finishes the unit once its reviewer has answered that brief: it records the
verdict file with `critic.py record` against the brief's fingerprint and tier (a file whose
`BRIEF:` line names one a later `critic.py brief` issued, a second seat's or a rejoinder's,
against that brief's, and one naming no brief of the unit is refused), and on an APPROVE
runs `verify_ac.py run`, moves the unit with `transition.py set` and returns its lane with
`sprint.py lane return`, each through its own entry point. A unit in the top risk class takes
two independent seats: an APPROVE that leaves it without a second seat's is recorded and held
for that seat (`critic.hold_for_second_seat`), whose verdict shares its round, and the unit is
moved only on the APPROVE that completes the pair. An APPROVE holding a [gap] finding moves
the unit by default, listing each gap as owed; under `review.gap_hold: on` (`gap_hold_on`) it is
recorded and held, `Gap hold: open since <HEAD>` written on the unit, and `lane accept` with no
`--verdict` (`close_gaps`) moves it once a commit naming it and changing a declared file has
landed since and its criteria pass, with no review round. Under `review.author_self_check:
block` it refuses an APPROVE on a unit with no current self-check (`critic.self_check_gap`, the
check `critic.py brief` applies), as after a commit to its Affects that no `lane land` checked,
and records a REJECT, which moves nothing, with that gap named. Exit 2
is a refusal before anything was recorded, 1 a verdict recorded and the unit not moved (a REJECT,
an APPROVE held for a second seat, a red criterion or a refused transition) or a return that
exited non-zero, 0 a unit moved and its lane returned.

`sprint lane run` runs one lane's brief headless in a supported CLI (`headless_command`), in the
lane's worktree and under a timeout, and keeps one lane record per session under
`RUN_RECORDS/<unit>/`: the session id, model and usage `harness_usage.parse` normalised from what
the CLI printed, with each model's own counts where the CLI names its models, or the reason
the lane is unmetered. `run_readings` is what `lane return` prices the lane from, one reading per
session, so a repair's session adds to the builder's.
"""
from __future__ import annotations

import contextlib
import hashlib
import json
import os
import re
import shlex
import shutil
import signal
import subprocess
import sys
import threading
import time
import uuid
from datetime import datetime, timezone
from pathlib import Path

from lib import outside_text, sdlc_md
from lib.outside_text import say, trusted

HAND_IN = Path("sdlc-studio") / ".local" / "lane"
#: Where a worktree lane's approach-first builder keeps its approach note and HANDOFF.md: the
#: worktree's own top, untracked and not ignored, so `git status` reports it and a harness that
#: removes an unchanged worktree at hand-back keeps this one. The ignored HAND_IN alone
#: shows nothing. The landing reads the note here first, then under HAND_IN.
APPROACH_HAND_IN = Path(".sdlc-hand-in")
LANDED = HAND_IN / "landed"
BRIEFS = Path("sdlc-studio") / ".local" / "briefs"
#: beside a unit whose latest landing wrote no brief: that landing, and why it wrote none
NO_BRIEF = "{unit}-qa.none"
#: where a landing saves the brief of a seat it briefs again on a high-risk unit's repair, beside
#: the rejecting seat's at `<unit>-qa.txt`; the `-seat` keeps a qa seat's off that path
REPAIR_BRIEF = "{unit}-{seat}-seat.txt"
#: a builder agent's worktree as the harness names it, `agent-<id>`: the id names its transcript
AGENT_WORKTREE = re.compile(r"agent-([A-Za-z0-9_-]+)")
COMMIT_MSG = "commit-msg.txt"
#: kept beside each landing's directory under LANDED, never in it (the directory holds the
#: hand-in alone): how many delivery verdict rows the ledger held when the landing kept its
#: hand-in, so a verdict at that index or later was recorded after the landing
VERDICT_ROWS = "{name}.verdict-rows.json"
SCRIPTS = Path(__file__).resolve().parent.parent
CRITIC = SCRIPTS / "critic.py"
#: The commit runs the repository's hooks, which may run test suites: minutes, not seconds.
#: The default of `sprint.commit_timeout_s` (`commit_timeout`), and the bound of a `_script` step.
COMMIT_TIMEOUT = 1800
GIT_TIMEOUT = 120
#: A push gate on the gate host writes this file in the clone's git common directory, which every
#: worktree of the clone sees, for as long as it runs: JSON holding its `pid` and `since` (epoch
#: seconds). Any project's push gate may write it; the land reads it, so it names no gate script.
GATE_BUSY_MARKER = "sdlc-gate-busy"
#: The longest a land waits for a held gate host before its commit hooks, in seconds, and how
#: often it looks again; a marker older than GATE_MARKER_STALE seconds, or whose process is gone,
#: is a gate that died and holds nothing.
GATE_HOST_WAIT = 1500
GATE_POLL = 5
GATE_MARKER_STALE = 6 * 3600
#: The marker is written in this clone only, so a gate another clone (another machine) runs on the
#: host is seen by asking the host for its own lock, `~/sdlc-gate/run.lock`, which
#: tools/remote-gate.sh holds with flock(1) for every run there. The probe takes the lock without
#: waiting and lets it go at once, creates no lock file, prints `run.holder` and exits
#: GATE_HOST_HELD while another run holds it. Each probe is one connection bounded by
#: GATE_PROBE_TIMEOUT seconds, made every GATE_HOST_POLL seconds while the lock is held.
GATE_HOST_HELD = 75
#: The gate host's working directory under the remote home: tools/remote-gate.sh's `GATE_DIR`,
#: which a test reads from the script so the two spellings cannot drift apart.
GATE_DIR = "sdlc-gate"
GATE_HOST_PROBE = (f'f={GATE_DIR}/run.lock; [ -e "$f" ] || exit 0; '
                   f'flock -n -E {GATE_HOST_HELD} "$f" true; rc=$?; '
                   f'[ "$rc" -eq {GATE_HOST_HELD} ] && cat {GATE_DIR}/run.holder 2>/dev/null; '
                   'exit "$rc"')
GATE_SSH = "ssh -o BatchMode=yes -o ConnectTimeout=10"
GATE_PROBE_TIMEOUT = 30
GATE_HOST_POLL = 30
CRITIC_TIMEOUT = 600
#: Lines of a failed step's own output that are printed; the commit's whole output is kept.
TAIL = 40


class LandError(Exception):
    """A landing that stopped. `code` is the exit status: 2 before anything moved, else 1."""

    def __init__(self, message: str, code: int = 1) -> None:
        super().__init__(message)
        self.code = code


def _git(cwd: Path, *args: str, timeout: int = GIT_TIMEOUT) -> subprocess.CompletedProcess:
    return subprocess.run(["git", "-C", str(cwd), *args], capture_output=True, text=True,
                          timeout=timeout, check=False)


def commit_timeout(root: Path | str) -> float:
    """The seconds a commit a lane makes may run: `sprint.commit_timeout_s`, else
    `COMMIT_TIMEOUT`. A value that is not a positive number of seconds is named in a warning on
    stderr and `COMMIT_TIMEOUT` is used."""
    import config  # noqa: PLC0415 - sibling script; only a commit and its waits read it
    raw = config.get(root, "sprint.commit_timeout_s")
    if raw is None:
        return COMMIT_TIMEOUT
    value = _positive(raw)
    if value is None or not value <= threading.TIMEOUT_MAX:
        outside_text.tell(
            "warning: sprint.commit_timeout_s is {raw}, not a positive number of seconds; using "
            "{commit_timeout}",
            raw=repr(raw),
            commit_timeout=outside_text.trusted(COMMIT_TIMEOUT, "word"),
            to=sys.stderr)
        return COMMIT_TIMEOUT
    return int(value) if value.is_integer() else value


def _say(text: str, err: bool = False) -> None:
    """One step's line, flushed, so a piped reader sees stdout and stderr in the order run."""
    print(text, file=sys.stderr if err else sys.stdout, flush=True)


def _tell(template: str, /, *, err: bool = False, **values: object) -> None:
    """`_say` for a line of the tool's own, which is printed outside a fence (`outside_text.tell`)."""
    stream = sys.stderr if err else sys.stdout
    outside_text.tell(template, to=stream, **values)
    print(end="", file=stream, flush=True)     # a long step's lines are read as they come


def _tail(text: str) -> str:
    """The last lines of a step's output, less the fence lines of a sibling's."""
    return "\n".join(outside_text.unwrapped(text).strip().splitlines()[-TAIL:])


def _block(text: str) -> str:
    """The end of a step's output, on lines of its own, as data."""
    return outside_text.block(_tail(text))


def _inline(text: str) -> str:
    """The end of a step's output within a sentence."""
    return outside_text.inline(_tail(text))


def _after(text: str) -> str:
    """The end of a step's output, closing a sentence, in a block of its own."""
    return f":\n{_block(text)}"


def _top(path: Path, what: str) -> Path:
    top = _git(path, "rev-parse", "--show-toplevel")
    if top.returncode:
        raise LandError(outside_text.own(
                "{what} {path} is not a git checkout: {value}",
                what=what,
                path=path,
                value=top.stderr.strip()), 2)
    return Path(top.stdout.strip()).resolve()


def _common_dir(top: Path) -> Path:
    return (top / _git(top, "rev-parse", "--git-common-dir").stdout.strip()).resolve()


def _branch(top: Path, what: str) -> str:
    ref = _git(top, "symbolic-ref", "--quiet", "--short", "HEAD")
    if ref.returncode:
        raise LandError(outside_text.own(
                "{what} {top} has no branch checked out (a detached HEAD), so there is no branch "
                "to land",
                what=what,
                top=top), 2)
    return ref.stdout.strip()


def _resolve(root: Path, worktree: Path) -> tuple[Path, Path, str, str]:
    """(root top, worktree top, the worktree's branch, the root's branch), refusing a worktree
    that is not one of the root's own or that is the root checkout itself."""
    if not worktree.is_dir():
        raise LandError(outside_text.own("no worktree at {worktree}", worktree=worktree), 2)
    root_top, wt_top = _top(root, "the root"), _top(worktree, "the worktree")
    if wt_top == root_top:
        raise LandError(outside_text.own(
                "{wt_top} is the root checkout itself - name the builder's worktree",
                wt_top=wt_top), 2)
    if _common_dir(root_top) != _common_dir(wt_top):
        raise LandError(outside_text.own(
                "{wt_top} is not a worktree of {root_top}",
                wt_top=wt_top,
                root_top=root_top), 2)
    branch, target = _branch(wt_top, "the worktree"), _branch(root_top, "the root")
    if branch == target:
        raise LandError(outside_text.own(
                "the worktree and the root both have {target} checked out",
                target=target), 2)
    return root_top, wt_top, branch, target


def _bounded(cmd: list[str], timeout: float, grace: float | None = None,
             **popen) -> subprocess.CompletedProcess:
    """`cmd` run to its end as `subprocess.run(cmd, timeout=timeout, text=True, ...)` would run
    it, in a session of its own: past `timeout`, or on any exit that interrupts the wait (a
    Ctrl-C), its whole process group is ended (`_kill_group`: SIGTERM, up to `grace` seconds,
    KILL_GRACE when None, then SIGKILL) before `subprocess.TimeoutExpired` or the interruption
    propagates. `subprocess.run` kills only `cmd`, so what it had started, a commit's hooks and
    the suites they run, or the mutation runner a brief replays, ran on after the bound said it
    stopped. Its own session puts the group out of reach of a kill sent to this process's
    group, so a watchdog (`_watchdog`) ends it the same way, with the same grace, if this
    process dies while `cmd` runs (a `timeout` around `lane land`, a harness ending it). The
    new process names its own group to the watchdog before it executes `cmd`
    (`_watchdog`'s `arm.announce`), so no death of this process after `cmd` has started leaves
    the watchdog without the group, and an interruption that comes before `Popen` has returned,
    or before the group is ended here, leaves the watchdog to end it."""
    with _watchdog(grace) as arm:
        with subprocess.Popen(cmd, text=True, start_new_session=True,
                              preexec_fn=arm.announce, **popen) as proc:
            try:
                out, err = proc.communicate(timeout=timeout)
            except BaseException:
                _kill_group(proc, grace)
                arm.ended()
                raise
            arm.ended()
    return subprocess.CompletedProcess(proc.args, proc.returncode, out, err)


def _critic(root: Path, *args: str) -> subprocess.CompletedProcess:
    """`critic.py` through its own entry point, the command an operator would run by hand,
    bounded at CRITIC_TIMEOUT; a brief at critic's own BRIEF_TIMEOUT, which leaves the replay
    of the author's mutants in it room to end at its own bound, so a long replay is said in the
    brief rather than this bound killing the brief with it. Past its bound the brief's whole
    process group is sent SIGTERM and given critic's REPLAY_STOP_GRACE, the time critic gives
    the runner to stop, so the runner stops its tests and removes its scratch copy (`_bounded`)."""
    timeout, grace = CRITIC_TIMEOUT, None
    if args[:1] == ("brief",):
        import critic  # noqa: PLC0415 - sibling; its replay sets the brief's bound
        timeout, grace = critic.BRIEF_TIMEOUT, critic.REPLAY_STOP_GRACE
    return _bounded([sys.executable, str(CRITIC), *args, "--root", str(root)], timeout, grace,
                    cwd=str(root), stdout=subprocess.PIPE, stderr=subprocess.PIPE)


def _gate_busy(wt_top: Path) -> tuple[Path, dict | None] | None:
    """The busy marker of a project with an `sdlc.gateHost`, and what it says; None when the
    project names no host (no probe is made past that one config read) or the marker is absent.
    A marker that cannot be read as a pid and a start time comes back as {} (held by no live gate)."""
    if not _git(wt_top, "config", "--get", "sdlc.gateHost").stdout.strip():
        return None
    common = _git(wt_top, "rev-parse", "--git-common-dir").stdout.strip()
    if not common:
        return None
    marker = (wt_top / common) / GATE_BUSY_MARKER
    try:
        raw = json.loads(marker.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return (marker, {}) if marker.exists() else None
    return marker, raw if isinstance(raw, dict) else {}


def _gate_live(info: dict) -> bool:
    """Whether a marker's gate is still running: its process is there and it began within
    GATE_MARKER_STALE seconds."""
    pid, since = info.get("pid"), info.get("since")
    if not isinstance(pid, int) or isinstance(pid, bool) or pid <= 0:
        return False
    if not isinstance(since, (int, float)) or time.time() - since > GATE_MARKER_STALE:
        return False
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    except PermissionError:
        return True
    return True


def _host_lock(wt_top: Path, host: str) -> tuple[bool | None, str]:
    """Whether another run holds the gate host's own lock, asked of the host over `sdlc.gateSsh`
    (GATE_SSH when unset) with GATE_HOST_PROBE: (True, the holder it names) while held, (False,
    "") when free, and (None, why) when the host could not be asked or answered with anything
    else, so the caller says so rather than guessing."""
    ssh = _git(wt_top, "config", "--get", "sdlc.gateSsh").stdout.strip() or GATE_SSH
    try:
        done = _bounded([*shlex.split(ssh), "--", host, GATE_HOST_PROBE], GATE_PROBE_TIMEOUT,
                        stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                        stderr=subprocess.PIPE)
    except subprocess.TimeoutExpired:
        return None, f"no answer within {GATE_PROBE_TIMEOUT}s"
    except (OSError, ValueError) as err:
        return None, str(err)
    if done.returncode == 0:
        return False, ""
    if done.returncode == GATE_HOST_HELD:
        return True, (done.stdout or "").strip() or "unknown"
    return None, f"exit {done.returncode}"


def _await_marker(wt_top: Path, deadline: float) -> None:
    """This clone's busy marker: a live one is said and waited on until `deadline`, then a
    LandError naming the GATE_HOST_WAIT wait; a stale one is said and not waited on."""
    seen = _gate_busy(wt_top)
    if seen is None:
        return
    marker, info = seen
    if not _gate_live(info or {}):
        _tell(
            "the gate host's busy marker {marker} is stale (its gate is gone or older than "
            "{gate_marker_stale}s): not waiting on it",
            marker=marker,
            gate_marker_stale=outside_text.trusted(GATE_MARKER_STALE, "word"))
        return
    _tell(
        "the gate host is held by a push gate (pid {pid}, marker {marker}): waiting up to "
        "{gate_host_wait}s for it to finish before the commit's hooks start",
        pid=info['pid'],
        marker=marker,
        gate_host_wait=outside_text.trusted(GATE_HOST_WAIT, "word"))
    while time.monotonic() < deadline:
        time.sleep(GATE_POLL)
        seen = _gate_busy(wt_top)
        if seen is None or not _gate_live(seen[1] or {}):
            _tell("the push gate has finished: starting the commit's hooks")
            return
    raise LandError(outside_text.own(
            "a push gate still held the gate host after {gate_host_wait}s, so the commit's hooks "
            "were not started and nothing was committed. Re-run lane land when it finishes, or "
            "delete a leaked marker: {marker}",
            gate_host_wait=outside_text.trusted(GATE_HOST_WAIT, "word"),
            marker=marker))


def _await_host_lock(wt_top: Path, host: str, deadline: float, bound: float) -> None:
    """The gate host's own lock, which a run from any clone holds: a held one is said, naming
    its holder, and waited on until `deadline`, then a LandError naming the GATE_HOST_WAIT wait;
    a host that cannot be asked is said, with what the hooks may then do, before they start."""
    held, holder = _host_lock(wt_top, host)
    if held is None:
        _tell(
            "could not ask the gate host {host} whether its gate lock is held ({holder}): "
            "starting the commit's hooks, which run their selection on this machine if the host "
            "is busy or unreachable, under the {bound}s bound",
            host=host,
            holder=holder,
            bound=bound)
        return
    if not held:
        return
    _tell(
        "the gate host {host}'s gate lock is held by another run, from this clone or another "
        "({holder}): waiting up to {gate_host_wait}s in all for it to finish before the commit's "
        "hooks start, which would otherwise run their selection on this machine",
        host=host,
        holder=holder,
        gate_host_wait=outside_text.trusted(GATE_HOST_WAIT, "word"))
    while time.monotonic() < deadline:
        time.sleep(min(GATE_HOST_POLL, max(0.0, deadline - time.monotonic())))
        held, why = _host_lock(wt_top, host)
        if held is None:
            _tell(
                "could not ask the gate host {host} again ({why}): starting the commit's hooks, "
                "which run their selection on this machine if the host is still busy, under the "
                "{bound}s bound",
                host=host,
                why=why,
                bound=bound)
            return
        if not held:
            _tell(
                "the gate host {host}'s gate lock is free: starting the commit's hooks",
                host=host)
            return
    raise LandError(outside_text.own(
            "another run still held the gate host {host}'s gate lock ({holder}) after "
            "{gate_host_wait}s, so the commit's hooks were not started and nothing was "
            "committed. Re-run lane land when it finishes.",
            host=host,
            holder=holder,
            gate_host_wait=outside_text.trusted(GATE_HOST_WAIT, "word")))


def _await_gate_host(wt_top: Path, bound: float) -> None:
    """Before the commit's hooks, in a project with an `sdlc.gateHost` (no other is checked):
    wait up to GATE_HOST_WAIT seconds in all for this clone's busy marker (`_await_marker`) and
    then for the host's own lock (`_await_host_lock`), which a gate from another clone holds
    though this clone's marker is absent, then stop with a LandError naming that wait, rather
    than start hooks that would run beside that gate under the commit's `bound`."""
    host = _git(wt_top, "config", "--get", "sdlc.gateHost").stdout.strip()
    if not host:
        return
    deadline = time.monotonic() + GATE_HOST_WAIT
    _await_marker(wt_top, deadline)
    _await_host_lock(wt_top, host, deadline, bound)


def _commit(wt_top: Path, msg: Path, log: Path, target: str, where: str, bound: float) -> str:
    """Commit the staged change in `wt_top` through the hooks with the message at `msg`; the
    short sha, or a LandError carrying the hook's own output. `where` names the worktrees a
    refusal leaves to resume in. Past `bound` seconds the commit's whole process group, git, its
    hooks and what they started, is stopped before the LandError is raised (`_bounded`). A push
    gate holding the gate host is waited for first (`_await_gate_host`)."""
    _await_gate_host(wt_top, bound)
    try:
        done = _bounded(["git", "-C", str(wt_top), "commit", "-F", str(msg)], bound,
                        stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    except subprocess.TimeoutExpired:
        raise LandError(outside_text.own(
                "the commit's hooks ran past {bound}s and were stopped, so nothing was committed "
                "and {target} is as it was. Resume in {where}. The bound is "
                "`sprint.commit_timeout_s`; raise it where the commit's selection needs longer.",
                bound=bound,
                target=target,
                where=where)) from None
    log.write_text(done.stdout or "", encoding="utf-8")
    if done.returncode:
        raise LandError(outside_text.own(
                "the commit was refused (exit {returncode}). The staged change, the worktree and "
                "{target} are as they were. Resume in {where}, then re-run lane land; with "
                "--resume it reads the hand-in it kept rather than copying it again. The whole "
                "output is in {log}; its last lines:\n{value}",
                returncode=done.returncode,
                target=target,
                where=where,
                log=log,
                value=_block(done.stdout)))
    return _git(wt_top, "rev-parse", "--short", "HEAD").stdout.strip()


def _own_artefacts(wt_top: Path, units: list[str]) -> dict[str, str]:
    """Each unit's own story or bug in the worktree, as {its path from the worktree's top: the
    unit}; a unit with no file there, or one outside the worktree, has none."""
    out: dict[str, str] = {}
    for unit in units:
        hit = sdlc_md.find_by_id(wt_top, unit)
        try:
            rel = Path(hit[0]).resolve().relative_to(wt_top).as_posix() if hit else None
        except ValueError:
            rel = None
        if rel:
            out[rel] = unit
    return out


def _discard_own_artefacts(wt_top: Path, units: list[str]) -> None:
    """Drop the unstaged edit `verify_ac.py run` makes to each unit's own story or bug in the
    worktree, so it cannot stop the rebase. That file is outside the Affects the builder staged,
    so no commit of the lane carries it, and the root's own verify rewrites it after the
    landing. Only the unstaged part goes: what the builder staged of it is committed as staged,
    and an unstaged edit to any other file is refused before the commit (`_refuse_leftovers`)."""
    edited = set(_git(wt_top, "diff", "--name-only", "-z").stdout.split("\0"))
    for rel, unit in _own_artefacts(wt_top, units).items():
        if rel in edited and not _git(wt_top, "checkout", "--", rel).returncode:
            _tell(
                "discarded {rel}: the unstaged edit verify_ac leaves in {unit}'s own artefact, "
                "which the root's verify rewrites",
                rel=rel,
                unit=unit)


def _loose(wt_top: Path) -> dict[str, str]:
    """Each path in the worktree that no commit of the lane would carry, as {path: "unstaged"
    or "untracked"}: a change to a tracked file left out of the index, or a file git does not
    track and does not ignore, from `git status`. Each path is decoded from the filesystem
    encoding with its surrogate escapes (`os.fsdecode`), so a path that is not UTF-8 is named
    rather than stopping the land. A rename or copy, staged or made in the work tree, names its
    source after its target, and that source is never read as an entry of its own. Only a
    rename made in the work tree stands for its source's unstaged deletion, so only there is
    the source named too. A copy's source that changed in the work tree has an entry of its
    own, unless it was deleted there and git reports one of the paths added there as its
    rename, whose entry names it; and a staged rename stands for its source's deletion in the
    index, which the commit carries."""
    out: dict[str, str] = {}
    listing = _raw(wt_top, "status", "--porcelain=v1", "-z", "--untracked-files=all").stdout
    parts, n = [os.fsdecode(raw) for raw in listing.split(b"\0") if raw], 0
    while n < len(parts):
        entry, n = parts[n], n + 1
        index, tree, path = entry[0], entry[1], entry[3:]  # `XY <path>`, as git prints each
        if index in "RC" or tree in "RC":
            source, n = parts[n], n + 1
            if tree == "R":
                out[source] = "unstaged"
        if index == "?":
            out[path] = "untracked"
        elif tree != " ":
            out[path] = "unstaged"
    return out


def _record_writes(wt_top: Path, units: list[str]) -> list[str]:
    """The files `critic.py self-check record` writes for `units`, from the worktree's top: the
    self-check ledger and each unit's recorded mutants. The land records each self-check on the
    root from the hand-in, so a builder's own record of it in the worktree is redundant."""
    import critic  # noqa: PLC0415 - sibling; its own paths name what its record writes
    paths = [critic.self_checks_path(wt_top),
             *(critic.author_mutants_path(wt_top, unit) for unit in units)]
    return [path.relative_to(wt_top).as_posix() for path in paths]


def _name_record_changes(root_top: Path, units: list[str]) -> None:
    """Name the paths the self-check records just written on the root changed (the ledger, and a
    unit's kept mutant list written or removed), so `sprint drive step`'s paperwork commit, which
    carries every change under `sdlc-studio/`, carries them: a removed tracked list left
    unnamed is a deletion nobody made by hand, which the next commit's neutrality lane refuses.
    Only the paths `_record_writes` names are read, never another record under `reviews/`."""
    changed = [rel for rel in _record_writes(root_top, units)
               if _git(root_top, "status", "--porcelain", "--untracked-files=all", "--",
                       rel).stdout.strip()]
    if changed:
        _tell(
            "self-check records {left_for_paperwork}: {value}",
            left_for_paperwork=outside_text.trusted(LEFT_FOR_PAPERWORK, "word"),
            value=outside_text.inline(', '.join(changed)))


def _put_back_record(wt_top: Path, units: list[str], target: str) -> None:
    """Undo a builder's own `self-check record` in the worktree, left unstaged or untracked
    beside the staged change: the ledger is restored and a new mutants file removed, so neither
    stops the rebase or the worktree's removal. A part the builder staged is left as staged."""
    loose = _loose(wt_top)
    for rel in _record_writes(wt_top, units):
        how = loose.get(rel)
        if how == "unstaged":
            if _git(wt_top, "checkout", "--", rel).returncode:
                continue
        elif how == "untracked":
            (wt_top / rel).unlink(missing_ok=True)
        else:
            continue
        _tell(
            "put back {rel}: the builder's own self-check record, which the land records on "
            "{target} from the hand-in",
            rel=rel,
            target=target)


def _refuse_leftovers(lanes_: list[_Lane], code: int) -> None:
    """Refuse, before any commit, a worktree holding a change no commit of the lane carries: an
    unstaged edit or an untracked file outside the hand-in path and APPROACH_HAND_IN, naming
    each, or a staged path under APPROACH_HAND_IN, which is not ignored, so `git add -A` sweeps
    it in. Exempt are what the commit step clears itself, each unit's own artefact
    (`_discard_own_artefacts`) and the builder's own self-check record (`_put_back_record`).
    Nothing is discarded here: a leftover is the builder's to stage or remove."""
    hand_in = HAND_IN.as_posix() + "/"
    folder = APPROACH_HAND_IN.as_posix() + "/"
    for lane in lanes_:
        staged = [p for p in _paths(lane.top, "diff", "--cached", "--name-only", "-z")
                  if p.startswith(folder)]
        if staged:
            raise LandError(outside_text.own(
                    "{top} has staged {value}: {folder} holds the lane's approach note and "
                    "HANDOFF.md, never a commit. Nothing was committed and no hook ran: unstage "
                    "them with `git reset -q -- {folder}`, then land again",
                    top=lane.top,
                    value=outside_text.inline(', '.join(sorted(staged))),
                    folder=folder), code)
        exempt = {*_own_artefacts(lane.top, lane.units), *_record_writes(lane.top, lane.units)}
        left = {path: how for path, how in _loose(lane.top).items()
                if path not in exempt and not path.startswith((hand_in, folder))}
        if left:
            named = outside_text.inline(
                ", ".join(f"{path} ({how})" for path, how in sorted(left.items())))
            raise LandError(outside_text.own(
                    "{top} holds unstaged changes or untracked files no commit of the lane "
                    "carries: {named}. Nothing was committed and no hook ran: stage what the "
                    "unit's Affects declares, remove the rest, then land again",
                    top=lane.top,
                    named=named), code)


def _paths(top: Path, *args: str) -> list[str]:
    """The NUL-separated paths a `git -z` listing prints, each decoded as the filesystem names
    it (`os.fsdecode`), so a path that is not UTF-8 is named rather than stopping the land."""
    done = subprocess.run(["git", "-C", str(top), *args], capture_output=True,
                          timeout=GIT_TIMEOUT, check=False)
    return [os.fsdecode(raw) for raw in done.stdout.split(b"\0") if raw]


def _carry(wt_top: Path, target: str) -> bool:
    """Replay the staged change onto `target` before it is committed, leaving it staged, so the
    hooks judge it on the code it lands on, not the base the builder started from. The replay
    goes through a scratch commit that nothing lands: it is unwound to a staged change again,
    and the commit after it, the one the hooks judge, takes its place. A replay git refuses, a
    conflict above all (an unstaged edit the commit step does not clear itself is refused before
    it, `_refuse_leftovers`), is undone, leaving the staged change on its old base, and refused
    with its conflicting files named before the commit is made, so the commit's hooks never
    run: the rebase after the commit would refuse on the same conflict once they had. A
    generated page the replayed change carries is regenerated over the tree it now lands on
    (`_regenerate`). The builder's own commits are replayed as the rebase after the commit
    replays them: one that `target` already holds, or that its change leaves empty, is dropped,
    never kept as an empty commit. Whether a change is still staged: none is when `target`
    already holds it."""
    if not _git(wt_top, "merge-base", "--is-ancestor", target, "HEAD").returncode:
        return True
    head = _git(wt_top, "rev-parse", "HEAD").stdout.strip()
    tree = _git(wt_top, "write-tree").stdout.strip()
    # the scratch commit is told from a builder commit after the rebase by its author, which a
    # rebase keeps whatever a `prepare-commit-msg` hook it runs does to the message
    mark = f"lane-land-replay-{uuid.uuid4().hex}@lane-land.invalid"
    scratch = subprocess.run(
        ["git", "-C", str(wt_top), "commit-tree", tree, "-p", head, "-m",
         "lane land: the staged change, replayed"], capture_output=True, text=True,
        timeout=GIT_TIMEOUT, check=False,
        env={**os.environ, "GIT_AUTHOR_NAME": "lane land", "GIT_AUTHOR_EMAIL": mark},
    ).stdout.strip()
    if not scratch or _git(wt_top, "reset", "--soft", scratch).returncode:
        return True
    replay = _git(wt_top, "rebase", target)
    if replay.returncode:
        conflicts = _paths(wt_top, "diff", "--name-only", "--diff-filter=U", "-z")
        _git(wt_top, "rebase", "--abort")
        _git(wt_top, "reset", "--soft", head)
        named = outside_text.inline(", ".join(conflicts)) if conflicts else "none reported by git"
        # git's own hints say to continue a rebase this has just aborted, so they are dropped
        said = "\n".join(ln for ln in (replay.stdout + replay.stderr).splitlines()
                         if not ln.startswith("hint:"))
        raise LandError(outside_text.own(
                "rebasing the staged change onto {target}, to replay it before the commit, "
                "failed, so the rebase was undone: nothing was committed, so the commit's hooks "
                "never ran, and {target} is as it was. Conflicting files: {named}. The lane "
                "stays staged in {wt_top} on its old base: rebase it onto {target} there and "
                "resolve it, then re-run lane land.\n{value}",
                target=target,
                named=named,
                wt_top=wt_top,
                value=_block(said)))
    # the rebase drops the scratch commit when `target` holds its change, so it is taken back
    # out only when it is the commit the rebase ended on
    if _git(wt_top, "log", "-1", "--format=%ae", "HEAD").stdout.strip() == mark:
        _git(wt_top, "reset", "--soft", "HEAD~1")
    if _git(wt_top, "diff", "--cached", "--quiet").returncode == 0:
        _tell(
            "the staged change is already on {target}: nothing is left to commit",
            target=target)
        return False
    _tell("replayed the staged change onto {target} before the commit", target=target)
    _regenerate(wt_top)
    return True


#: The skill's directory in a checkout, and the generator of the pages under it.
SKILL_DIR = ".claude/skills/sdlc-studio/"
DOCGEN = SKILL_DIR + "scripts/docgen.py"
#: A generator run walks every script's parser: seconds in a large tree, bounded here.
DOCGEN_TIMEOUT = 600


def _generated_verbs(staged: list[str]) -> list[str]:
    """The `docgen.py` verbs that regenerate a page among the `staged` paths, in that order:
    `surface` for the command surface page, `references` for the reference index and
    `reading-guides` for any reference page at the top of the skill directory, the surface page
    among them. They are chosen by the generated page the lane staged, not by the sources the
    pre-commit hook's drift checks are chosen by (a script, a reference page or a `help/`
    file): a lane that staged a script and no surface page gets no `surface` run here."""
    verbs = []
    if SKILL_DIR + "reference-scripts-surface.md" in staged:
        verbs.append("surface")
    if SKILL_DIR + "help/references.md" in staged:
        verbs.append("references")
    if any(re.fullmatch(re.escape(SKILL_DIR) + r"reference-[^/]*\.md", path) for path in staged):
        verbs.append("reading-guides")
    return verbs


def _regenerate(wt_top: Path) -> None:
    """Each generated page the replayed change carries, regenerated over the tree it now lands
    on with the worktree's own `docgen.py` and staged again: a merge of two lanes' regenerated
    pages keeps both lanes' rows under one lane's count, which the hook's drift check refuses
    after its whole run. Only a page the lane staged is staged again; anything else a run
    rewrites is put back, so the commit carries no path the lane did not stage. Nothing is done
    where the worktree has no `docgen.py`, and a run that fails is said and left to the hook."""
    staged = _paths(wt_top, "diff", "--cached", "--name-only", "-z")
    verbs, docgen = _generated_verbs(staged), wt_top / DOCGEN
    if not verbs or not docgen.is_file():
        return
    for verb in verbs:
        try:
            done = _bounded([sys.executable, str(docgen), verb, "--root", str(wt_top)],
                            DOCGEN_TIMEOUT, cwd=str(wt_top), stdout=subprocess.PIPE,
                            stderr=subprocess.STDOUT)
        except subprocess.TimeoutExpired:
            _tell(
                "WARNING docgen.py {verb_} ran past {docgen_timeout}s and was stopped, so the "
                "replayed pages were not regenerated; the hook judges them",
                verb_=verb,
                docgen_timeout=outside_text.trusted(DOCGEN_TIMEOUT, "word"),
                err=True)
            break
        if done.returncode:
            _tell(
                "WARNING docgen.py {verb_} failed (exit {returncode}), so its page was not "
                "regenerated; the hook judges it: {value}",
                verb_=verb,
                returncode=done.returncode,
                value=_inline(done.stdout),
                err=True)
    rewritten = _paths(wt_top, "diff", "--name-only", "-z")
    if put_back := [p for p in rewritten if p not in staged]:
        _git(wt_top, "checkout", "--", *put_back)
    if again := [p for p in rewritten if p in staged]:
        _git(wt_top, "add", "--", *again)
        _tell(
            "regenerated {value} over the replayed change (docgen.py {value2})",
            value=outside_text.inline(', '.join(again)),
            value2=', '.join(verbs))


def _rebase(wt_top: Path, branch: str, target: str) -> None:
    rebased = _git(wt_top, "rebase", target)
    if not rebased.returncode:
        return
    conflicts = _paths(wt_top, "diff", "--name-only", "--diff-filter=U", "-z")
    _git(wt_top, "rebase", "--abort")
    named = outside_text.inline(", ".join(conflicts)) if conflicts else "none reported by git"
    # git's own hints say to continue a rebase this has just aborted, so they are dropped
    said = "\n".join(ln for ln in (rebased.stdout + rebased.stderr).splitlines()
                     if not ln.startswith("hint:"))
    raise LandError(outside_text.own(
            "rebasing {branch} onto {target} failed, so the rebase was aborted and {target} is "
            "as it was. Conflicting files: {named}. The lane stays committed on {branch}: "
            "resolve it in {wt_top}, then re-run lane land.\n{value}",
            branch=branch,
            target=target,
            named=named,
            wt_top=wt_top,
            value=_block(said)))


def _remove(root_top: Path, wt_top: Path, branch: str) -> str | None:
    """Remove the worktree and delete its branch; None, or why either was left in place. Never
    forced: a worktree holding a change no commit carries is reported, not deleted with it."""
    _git(root_top, "worktree", "unlock", str(wt_top))
    removed = _git(root_top, "worktree", "remove", str(wt_top))
    if removed.returncode:
        return (f"the worktree {wt_top} was left in place: {_inline(removed.stderr)}. Its branch "
                f"{branch} is kept with it.")
    deleted = _git(root_top, "branch", "-d", branch)
    if deleted.returncode:
        return f"the branch {branch} was left in place: {_inline(deleted.stderr)}"
    return None


def hand_in_names(unit: str) -> tuple[str, str]:
    """The claims and mutants file names `unit` hands in, keyed by `sdlc_md.norm_id`: the lane
    brief names them and the landing reads them through this one function, so both agree
    whichever spelling of the id `--units` was given (`US-01M6XQJF` and `US01M6XQJF` alike)."""
    key = sdlc_md.norm_id(unit)
    return f"{key}-claims.json", f"{key}-mutants.json"


def report_hand_in_name(unit: str) -> str:
    """The name `unit` hands the mutation runner's report in under, keyed as `hand_in_names`
    keys the other two: the lane brief points the runner's `--report` there and the landing
    records it through `--mutants-from`."""
    return f"{sdlc_md.norm_id(unit)}-mutation-edits.json"


def approach_note(lane_top: Path, unit: str) -> Path:
    """The approach note the landing judges for `unit` in the worktree `lane_top`: the one in
    APPROACH_HAND_IN when it is a file, else the legacy one under HAND_IN (a lane briefed before
    BG1797, or a note put back there by hand)."""
    name = approach_hand_in_name(unit)
    folder = lane_top / APPROACH_HAND_IN / name
    return folder if folder.is_file() else lane_top / HAND_IN / name


def approach_hand_in_name(unit: str) -> str:
    """The name `unit`'s approach note is handed in under, keyed as `hand_in_names` keys the
    claims and mutants files, so an id spelled with or without a schema-3 dash names one file.
    The lane brief names it for a unit `review.solution_review` names."""
    return f"{sdlc_md.norm_id(unit)}-approach.md"


def saved_brief_fingerprint(text: str) -> str:
    """The fingerprint of a saved QA brief as `critic.py brief` noted it, hashed by
    `critic.saved_brief_fingerprint` as `critic.py record --brief-file` hashes it."""
    import critic  # noqa: PLC0415 - sibling; only a brief reader needs it
    return critic.saved_brief_fingerprint(text)


def _reviewer_line(root_top: Path, unit: str) -> str | None:
    """The line telling the orchestrator which reviewer to resume for `unit`'s repair, or None
    when the unit has no unanswered REJECT (a first round) or the ledger cannot be read."""
    import critic  # noqa: PLC0415 - sibling; only a brief writer needs it
    try:
        row = critic.verdict_for(root_top, unit)
    except (OSError, ValueError):
        return None
    if not row or not str(row.get("verdict") or "").upper().startswith(critic.REJECT):
        return None
    if not str(row.get("reviewer") or "").strip():
        return None
    weaker = weaker_reviewer(root_top, unit)
    # one line, as `critic.REVIEWER_LINE` is read, so the ledger's cell is named, not quoted
    return outside_text.beside(lambda: say(
        "{line}the reviewer whose REJECT stands on {unit} (`critic.py show --unit {unit}` "
        "names them) - this repair answers that REJECT: resume that reviewer for round two "
        "rather than spawning a new reviewer, since a round-two verdict from any other "
        "reviewer is refused at record", line=say(critic.REVIEWER_LINE), unit=unit)
        + (say(". {warning}", warning=weaker_reviewer_line(unit, weaker)) if weaker else ""))


def weaker_reviewer(root: Path | str, unit: str) -> dict | None:
    """`{rejects, tier, model, reviewer}` where `unit`'s repair was raised above the review tier:
    its REJECTs moved it up a tier (`sprint._repair_route`) that is over the one
    `routing.roles.reviewer` names, each tier mapped to a model. None otherwise, and where
    `routing.roles` is refused or the review runs on the session's model."""
    import route  # noqa: PLC0415 - sibling; the tier order
    import sprint  # noqa: PLC0415 - sibling; it reads routing.roles and routes a repair
    try:
        setting = sprint.role_tiers(Path(root))
        moved = sprint._repair_route(Path(root), {"id": unit, "role_tiers": setting})  # noqa: SLF001
    except (sprint.RoleTierError, OSError, ValueError):
        return None
    reviewer = setting["roles"]["reviewer"]
    if not (moved and moved["model"] and reviewer["model"]
            and route.TIERS.index(reviewer["tier"]) < route.TIERS.index(moved["tier"])):
        return None
    return {"rejects": moved["rejects"], "tier": moved["tier"], "model": moved["model"],
            "reviewer": reviewer["tier"]}


def weaker_reviewer_line(unit: str, found: dict) -> str:
    """The sentence a review dispatch says of `weaker_reviewer`'s finding."""
    tier = trusted(found["tier"], "setting")
    return say("WARNING {unit}'s reviewer is a lower tier than its author: {rejects} REJECTs "
               "raised the repair to the {tier} tier and routing.roles.reviewer is the "
               "{reviewer} tier; the matching review tier is {tier} (model {model})",
               unit=unit, rejects=found["rejects"], tier=tier,
               reviewer=trusted(found["reviewer"], "setting"),
               model=trusted(found["model"], "setting"))


#: Where each agent finish, resume and fresh start is kept, one JSON object a line, so a later
#: brief can tell whether an agent's prompt cache is likely still warm.
AGENTS_LOG = Path("sdlc-studio") / ".local" / "agents.jsonl"
#: The roles `routing.cache_minutes` sets a cache lifetime for, each in minutes.
CACHE_ROLES = ("builder", "repair", "reviewer")
#: The lifetime for a role the shipped defaults do not name, or where they cannot be read, in
#: minutes; each named role's own default lives in `templates/config-defaults.yaml` alone.
DEFAULT_CACHE_MINUTES = 5.0
WARM, COLD, UNKNOWN = "warm", "cold", "unknown"


def _positive(raw) -> float | None:
    """`raw` as a positive number of minutes, or None (a bool, a mapping, text or <= 0)."""
    if isinstance(raw, bool):
        return None
    try:
        value = float(raw)
    except (TypeError, ValueError):
        return None
    return value if value > 0 else None


def cache_minutes(root: Path | str, role: str) -> float:
    """The cache lifetime in minutes for `role` (`routing.cache_minutes.<role>`). Where the key
    is unset, is not a mapping or is not a positive number, the role's shipped default from
    `templates/config-defaults.yaml` (builder 5, repair 60, reviewer 5), never another role's."""
    import config  # noqa: PLC0415 - sibling; only a resume decision reads settings

    def lifetime(where: Path) -> float | None:
        try:
            table = config.get(where, "routing.cache_minutes")
        except OSError:
            return None
        return _positive(table.get(role)) if isinstance(table, dict) else None

    # A directory with no project config reads the shipped defaults alone.
    return (lifetime(Path(root)) or lifetime(Path(config.DEFAULTS_PATH).parent)
            or DEFAULT_CACHE_MINUTES)


def record_agent(root: Path | str, unit: str, role: str, event: str, at: str | None = None,
                 **extra) -> bool:
    """Append one agent event for `unit` to `AGENTS_LOG`: `finish` (an agent of `role` ended),
    `resume` or `fresh` (the lane's choice for the next agent of that role), or `admitted` (an
    APPROVE recorded within a fresh start's run, `record_admitted`). Each carries the
    open run's id so a report counts one run's. Best effort, True when written: a log that
    cannot be written leaves the lane as it was, its warmth then UNKNOWN."""
    from lib import run_state  # noqa: PLC0415 - only an event writer reads the run
    root = Path(root)
    try:
        run_id = (run_state.read(root) or {}).get("run_id")
        row = {"unit": sdlc_md.norm_id(unit), "role": role, "event": event,
               "at": at or sdlc_md.now_iso8601(), "run_id": run_id, **extra}
        path = root / AGENTS_LOG
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, "a", encoding="utf-8") as fh:
            fh.write(json.dumps(row) + "\n")
        return True
    except (OSError, ValueError, TypeError, run_state.RunStateError):
        return False


def read_agents(root: Path | str) -> list[dict]:
    """Every event in `AGENTS_LOG`, oldest first; a line that is not an event is skipped."""
    try:
        text = (Path(root) / AGENTS_LOG).read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        return []
    rows = []
    for line in text.splitlines():
        try:
            row = json.loads(line)
        except ValueError:
            continue
        if isinstance(row, dict) and row.get("unit") and row.get("event"):
            rows.append(row)
    return rows


def cache_decision(root: Path | str, unit: str, finished: str, lifetime: str,
                   now: datetime | None = None) -> dict:
    """Whether the last `finished`-role agent of `unit` is within `lifetime`-role's cache
    lifetime: `{state, minutes, lifetime, at}`, state WARM, COLD, or UNKNOWN when no finish
    time was recorded or the one recorded cannot be read (minutes and at then None)."""
    uid = sdlc_md.norm_id(unit)
    limit = cache_minutes(root, lifetime)
    stamps = [r.get("at") for r in read_agents(root)
              if r["unit"] == uid and r.get("role") == finished and r["event"] == "finish"]
    done = sdlc_md.parse_iso8601(stamps[-1]) if stamps else None
    if done is None:
        return {"state": UNKNOWN, "minutes": None, "lifetime": limit, "at": None}
    minutes = ((now or datetime.now(timezone.utc)) - done).total_seconds() / 60
    return {"state": WARM if minutes <= limit else COLD, "minutes": minutes,
            "lifetime": limit, "at": stamps[-1]}


def resume_line(decision: dict, who: str) -> str:
    """The sentence telling the orchestrator to resume `who` or start a fresh agent, and why.
    Made with `outside_text.own`, so it is the tool's own only when `who` and the recorded time
    may stand outside a fence."""
    state = decision["state"]
    limit = outside_text.own("{lifetime:g}", lifetime=decision["lifetime"])
    if state == UNKNOWN:
        return outside_text.own(
            "Agent: resume {who} as before - its finish time was not recorded, so whether its "
            "prompt cache is still warm is UNKNOWN", who=who)
    ago = outside_text.own("finished {minutes:.0f} minute(s) ago, at {at}",
                           minutes=decision["minutes"], at=decision["at"])
    if state == WARM:
        return outside_text.own("Agent: resume {who} - {ago}, within the {limit}-minute cache "
                                "lifetime, so its cache is likely warm", who=who, ago=ago,
                                limit=limit)
    return outside_text.own(
        "Agent: start a FRESH agent, resuming nobody - {who} {ago}, past the {limit}-minute cache "
        "lifetime, so resuming it would rewrite its whole context cold. This brief is the "
        "handover: the unit's brief and the last verdict or refusal, quoted", who=who, ago=ago,
        limit=limit)


def agent_counts(root: Path | str, run_id: str | None = None) -> dict:
    """`{resumed, fresh}`: the resume and fresh-start events logged, for `run_id` when given."""
    rows = [r for r in read_agents(root) if run_id is None or r.get("run_id") == run_id]
    return {"resumed": sum(r["event"] == "resume" for r in rows),
            "fresh": sum(r["event"] == "fresh" for r in rows)}


def fresh_reviewer_for(root: Path | str, unit: str, rejected: dict) -> bool:
    """True when the lane briefed a fresh reviewer for `unit` to answer the REJECT `rejected`
    (a ledger row), the log's fresh start naming that REJECT's reviewer and date, so a reviewer
    of the seat that rejected answers it in the one agent's place. The start counts only within
    the run that briefed it (its `run_id` is the open run's), or, once that run has ended, when
    an `admitted` event for that REJECT carries that run's id (`record_admitted`, written by
    `critic.py record` for each earlier REJECT of another reviewer that the line admits the
    APPROVE for, up to the reviewer's own last row; a REJECT it did not log stays unanswered). A REJECT no fresh start names, or one a past
    run's names with no such event, is answered by its own reviewer alone. The line and the
    event name the REJECT by its reviewer and date, so a later REJECT by the same reviewer on
    the same date is not told apart from it."""
    from lib import run_state  # noqa: PLC0415 - only a re-check of a REJECT reads the run
    uid = sdlc_md.norm_id(unit)
    try:
        open_run = (run_state.read(Path(root)) or {}).get("run_id")
    except run_state.RunStateError:
        open_run = None
    rows = read_agents(root)

    def names(r: dict) -> bool:
        return (r["unit"] == uid and r.get("role") == "reviewer"
                and r.get("reject_reviewer") == rejected.get("reviewer")
                and r.get("reject_date") == rejected.get("date"))

    # an APPROVE recorded in the line's own run left an `admitted` event there (`record_admitted`),
    # which keeps it answering the REJECT once a later run opens
    admitted = {r.get("run_id") for r in rows if r["event"] == "admitted" and names(r)}
    return any(names(r) and r["event"] == "fresh" and r.get("run_id")
               and (r["run_id"] == open_run or r["run_id"] in admitted) for r in rows)


def record_admitted(root: Path | str, unit: str, rejected: dict) -> bool:
    """Log that an APPROVE answering the REJECT `rejected` through a fresh start was recorded in
    the open run, so `fresh_reviewer_for` still admits it after that run ends."""
    return record_agent(root, unit, "reviewer", "admitted",
                        reject_reviewer=rejected.get("reviewer"),
                        reject_date=rejected.get("date"))


#: The line a review brief says whose it is on.
_SEAT_RE = re.compile(r"^You are the (\S+) review seat", re.M)


def saved_briefs(root_top: Path, unit: str) -> list[Path]:
    """The review briefs a landing saved for `unit`, the `-qa.txt` one first, whichever way the
    batch and the file spell the id, and whatever the seat's role holds: an id has one hyphen at
    most, after its letters, so the rest of the name is the role."""
    qa = re.compile(r"(.+)-qa\.txt\Z")
    again = re.compile(re.escape(REPAIR_BRIEF).replace(r"\{unit\}", "([A-Za-z]+-?[^-]+)")
                       .replace(r"\{seat\}", ".+") + r"\Z")
    found = [(m, p) for p in sorted((root_top / BRIEFS).glob("*.txt"))
             if (m := qa.match(p.name) or again.match(p.name))]
    mine = [p for m, p in found if sdlc_md.norm_id(m[1]) == sdlc_md.norm_id(unit)]
    return sorted(mine, key=lambda p: not p.name.endswith("-qa.txt"))


def qa_brief(root_top: Path, unit: str) -> str:
    """The text of the `-qa.txt` brief saved for `unit`, however the id is spelled, or ""."""
    return next((sdlc_md.read_text_safe(p) or "" for p in saved_briefs(root_top, unit)
                 if p.name.endswith("-qa.txt")), "")


def fenced_brief(root_top: Path, unit: str, text: str) -> bool:
    """Whether `text`, a saved review brief of `unit`, was cut with the project's text fenced."""
    import critic  # noqa: PLC0415 - sibling; it notes each brief it cuts
    noted = critic._noted_row(  # noqa: SLF001 - the one reader of the notes
        root_top, sdlc_md.norm_id(unit), saved_brief_fingerprint(text))
    return bool((noted or {}).get("fenced"))


def answered(path: Path | None) -> bool:
    """Whether a verdict file holds a verdict, and not only the start of one."""
    import critic  # noqa: PLC0415 - sibling; the one reader of a verdict
    try:
        return bool(path) and bool(critic.parse_verdict_block(
            Path(path).read_text(encoding="utf-8", errors="replace"), strict=False)[0])
    except (OSError, ValueError):
        return False


def refence(root_top: Path, units: list[str]) -> list[str]:
    """Cut again each saved review brief of `units` that an earlier version wrote without fences,
    so none is handed to a reviewer with the project's text unfenced; the units
    whose brief was. A brief already answered is left, since nobody is handed it. One that
    cannot be cut again is dropped, and the unit left unbriefed (`_unbrief`) with why. The file
    keeps its time, by which the resume brief tells this lane's landing from an earlier one's."""
    from lib import drive  # noqa: PLC0415 - the one reader of a brief's verdict path
    done: list[str] = []
    for unit in units:
        for path in saved_briefs(root_top, unit):
            text = sdlc_md.read_text_safe(path) or ""
            seat = _SEAT_RE.search(text)
            if (not seat or fenced_brief(root_top, unit, text)
                    or answered(drive._verdict_file(text))):  # noqa: SLF001
                continue
            at = path.stat()
            try:
                cut = _critic(root_top, "brief", "--unit", unit, "--seat", seat[1])
                why = _tail(cut.stderr) if cut.returncode or not cut.stdout.strip() else ""
            except subprocess.TimeoutExpired as exc:
                why = f"`critic.py brief` was stopped at {exc.timeout:g}s"
            done.append(unit)
            if why:
                _unbrief(root_top, unit, f"the brief saved for {unit} has no fences, as an "
                                         f"earlier version wrote it, and was not cut again: "
                                         f"{why}")
                break
            line = _reviewer_line(root_top, unit) if path.name.endswith("-qa.txt") else None
            sdlc_md.atomic_write(path, f"{line}\n\n{cut.stdout}" if line else cut.stdout)
            os.utime(path, ns=(at.st_atime_ns, at.st_mtime_ns))
        if drive.recut_prompt(root_top, unit):
            done.append(unit)
    return list(dict.fromkeys(done))


def _building_seat(root_top: Path, unit: str) -> str | None:
    """The seat the unit's lane brief recorded as building it (`run_state.lane_seat`), in the
    `<holder> (<role>)` form `critic.seat_signature` gives; None when no brief recorded one."""
    import critic  # noqa: PLC0415 - sibling; its seat signature is the form a verdict carries
    from lib import run_state  # noqa: PLC0415 - only the self-check step reads the run
    role = run_state.lane_seat(root_top, unit)
    return critic.seat_signature(root_top, role) if role else None


def _tier_and_fingerprint(brief: subprocess.CompletedProcess) -> tuple[str, str]:
    """The review tier and the fingerprint of a brief `critic.py brief` has just printed, each
    UNKNOWN when it gave none. The fingerprint is worked out from the brief itself. The tier is
    the last line that names one of the tool's tiers: the command prints it after everything it
    says of the project, so a file name that holds such a line comes before it."""
    import critic  # noqa: PLC0415 - sibling; the list of tiers
    tiers = re.findall(rf"^review tier: ({'|'.join(critic.TIERS)})\b", brief.stderr, re.M)
    return tiers[-1] if tiers else "UNKNOWN", saved_brief_fingerprint(brief.stdout) or "UNKNOWN"


def _record_and_brief(root_top: Path, keep: Path, unit: str, author: str) -> tuple[bool, str]:
    """Record one unit's self-check on the root and write its review brief; (ok, the unit's
    line). The brief is the qa seat's, except on a high-risk unit's repair, which is briefed
    first to the seat whose REJECT stands, saved at `<unit>-qa.txt`, then to every other seat
    that judged the delivery before the repair (`critic.repair_seat`), each saved at
    `REPAIR_BRIEF` and named on the unit's line. A brief any of them cannot write leaves the
    unit unbriefed, since a repair judged by one seat alone is not the review it owes.
    A hand-in carrying the runner's report (`report_hand_in_name`) is recorded through
    `--mutants-from`, so its whole list is kept; its mutants file, when there is one beside it,
    through `--mutants` with it, so a mutant listed by hand is judged with the report's rows.
    One without the report is recorded through its mutants file alone."""
    claims, mutants = (keep / name for name in hand_in_names(unit))
    report = keep / report_hand_in_name(unit)
    missing = [p.name for p in (claims, mutants)
               if not p.is_file() and not (p == mutants and report.is_file())]
    if missing:
        nor = f" (nor the runner report {report.name})" if mutants.name in missing else ""
        return False, (f"{unit}: self-check NOT RECORDED and no brief written - the hand-in "
                       f"carries no {' or '.join(missing)}{nor}")
    given = [*(("--mutants-from", str(report)) if report.is_file() else ()),
             *(("--mutants", str(mutants)) if mutants.is_file() else ())]
    rec = _critic(root_top, "self-check", "record", "--unit", unit, "--claims", str(claims),
                  *given, "--author", author)
    if rec.returncode:
        return False, f"{unit}: self-check REFUSED and no brief written{_after(rec.stderr)}"
    import critic  # noqa: PLC0415 - sibling; it names the seat a repair is briefed to
    seat, others = critic.repair_seat(root_top, unit)
    seat = seat or "qa"
    label = "QA brief" if seat == "qa" else f"{seat} seat's brief"
    try:
        brief = _critic(root_top, "brief", "--unit", unit, "--seat", seat)
    except subprocess.TimeoutExpired as exc:
        return False, (f"{unit}: self-check recorded; {label} NOT WRITTEN - `critic.py brief` "
                       f"was stopped at {exc.timeout:g}s; write it with `critic.py brief "
                       f"--unit {unit} --seat {seat}`")
    if brief.returncode or not brief.stdout.strip():
        return False, f"{unit}: self-check recorded; {label} REFUSED{_after(brief.stderr)}"
    # the saved review brief keeps its `-qa.txt` path whichever seat it briefs: `lane accept`,
    # `sprint drive` and the resume brief read the brief a landing saved there
    rel = BRIEFS / f"{unit}-qa.txt"
    resume = _reviewer_line(root_top, unit)
    (root_top / rel).parent.mkdir(parents=True, exist_ok=True)
    sdlc_md.atomic_write(root_top / rel, f"{resume}\n\n{brief.stdout}" if resume else brief.stdout)
    (root_top / BRIEFS / NO_BRIEF.format(unit=unit)).unlink(missing_ok=True)
    tier, fp = _tier_and_fingerprint(brief)
    for old in (root_top / BRIEFS).glob(REPAIR_BRIEF.format(unit=unit, seat="*")):
        old.unlink(missing_ok=True)  # an earlier repair's, which judged an older diff
    line = outside_text.said("{unit}: self-check recorded; {label} {rel}, review tier: {tier}, fingerprint: "
                "{fp}", unit=unit, label=trusted(label, "word"), rel=trusted(rel, "place"),
                tier=trusted(tier, "word"), fp=trusted(fp, "word"))
    for row in others:
        other = critic.verdict_seat(root_top, row.get("reviewer") or "")
        again = BRIEFS / REPAIR_BRIEF.format(unit=unit, seat=other)
        try:
            done = _critic(root_top, "brief", "--unit", unit, "--seat", other)
        except subprocess.TimeoutExpired as exc:
            return False, (f"{line}; {other} seat's brief NOT WRITTEN - `critic.py brief` was "
                           f"stopped at {exc.timeout:g}s; write it with `critic.py brief --unit "
                           f"{unit} --seat {other}` and save it at {again}")
        if done.returncode or not done.stdout.strip():
            return False, f"{line}; {other} seat's brief REFUSED{_after(done.stderr)}"
        sdlc_md.atomic_write(root_top / again, done.stdout)
        tier, fp = _tier_and_fingerprint(done)
        line = outside_text.joined(line, "\n", outside_text.said(
            "  the {other} seat judged the delivery before the repair (round {round} {verdict}), "
            "so it is briefed again: {other} seat's brief {again}, review tier: {tier}, "
            "fingerprint: {fp}", other=trusted(other, "word"), round=row.get("round"),
            verdict=_listed_verdict(row), again=trusted(again, "place"),
            tier=trusted(tier, "word"), fp=trusted(fp, "word")))
    if resume:
        line = outside_text.joined(line, "\n", outside_text.said("  {resume}", resume=trusted(resume, "text")))
    return True, line


def _listed_verdict(row: dict) -> str:
    """The row's verdict, the tool's own word only where it is one the code lists."""
    import critic  # noqa: PLC0415 - sibling, as elsewhere in this module
    said = str(row.get("verdict") or "")
    return trusted(said, "word") if said in critic.VERDICTS else said


def _unbrief(root_top: Path, unit: str, why: str) -> None:
    """Leave `unit` with no QA brief nor any repair brief, and the note of the landing that
    wrote none."""
    for path in saved_briefs(root_top, unit):
        path.unlink(missing_ok=True)
    (root_top / BRIEFS).mkdir(parents=True, exist_ok=True)
    sdlc_md.atomic_write(root_top / BRIEFS / NO_BRIEF.format(unit=unit), why + "\n")


def _clear_in_flight(root_top: Path, units: list[str]) -> None:
    """A landed unit is no longer briefed-and-unreturned: clear its in-flight marker the way
    `lane return` does (`run_state.record_lane_return`). An unreadable run state is said, not
    raised, since the commit has landed and the marker is only a warning."""
    from lib import run_state  # noqa: PLC0415 - only a landing reads the run
    for unit in units:
        try:
            run_state.record_lane_return(root_top, unit)
        except (OSError, ValueError, run_state.RunStateError) as exc:
            _tell(
                "{unit}'s in-flight marker could not be cleared ({__name__}: {exc}); `lane "
                "brief` may still name it as never returned",
                unit=unit,
                __name__=type(exc).__name__,
                exc=exc,
                err=True)


def unit_worktrees(root_top: Path, unit: str, affects) -> tuple[list[dict], str | None]:
    """The linked worktrees of the root holding work that may be `unit`'s, and why that cannot be
    told where git cannot say. Each is `{path, named, changed, staged}`: `named` when its name or
    its hand-in files name the unit (its `lane run` worktree, or a builder's hand-in), else it is
    listed because a file it changed is one of the unit's `affects` and no hand-in names another
    unit. `changed` is what it holds uncommitted, staged or committed past the root's HEAD.
    `root_top` itself is left out."""
    uid = sdlc_md.norm_id(unit)
    listed = _git(root_top, "worktree", "list", "--porcelain")
    head = _git(root_top, "rev-parse", "HEAD")
    if listed.returncode or head.returncode:
        return [], f"git could not list the worktrees: {_inline(listed.stderr or head.stderr)}"
    found = []
    trees = [Path(line.removeprefix("worktree ")) for line in listed.stdout.splitlines()
             if line.startswith("worktree ")]
    for path in trees:
        if not path.is_dir() or path.resolve() == root_top.resolve():
            continue
        status = _git(path, "status", "--porcelain", "-z", "--no-renames", "-uall")
        ahead = _git(path, "diff", "--name-only", "-z", f"{head.stdout.strip()}...HEAD")
        if status.returncode or ahead.returncode:
            return [], f"git could not read the worktree {path}"
        entries = [e for e in status.stdout.split("\0") if e]
        changed = {e[3:] for e in entries} | {p for p in ahead.stdout.split("\0") if p}
        hand_in = path / HAND_IN
        handed = {sdlc_md.norm_id(p.name[:-len(end)])
                  for end in ("-claims.json", "-mutants.json", "-mutation-edits.json")
                  for p in (hand_in.glob(f"*{end}") if hand_in.is_dir() else [])}
        named = path.name == f"lane-{unit.lower()}" or uid in handed
        other = not named and (path.name.startswith("lane-") or bool(handed))
        if named or (not other and changed & set(affects)):
            found.append({"path": path, "named": named, "changed": sorted(changed),
                          "staged": any(e[0] not in " ?" for e in entries)})
    return found, None


def brief_mark(root: Path | str, unit: str) -> str:
    """The line every lane brief carries outside its fences: the unit and this repository, the latter
    as a digest of its main worktree's path, so that a brief printed in any of its worktrees
    carries the same and it can stand outside a fence. `_agent_started` reads it."""
    listed = _git(Path(root), "worktree", "list", "--porcelain")
    main = listed.stdout.partition("\n")[0].removeprefix("worktree ") \
        if not listed.returncode else ""
    at = hashlib.sha256(str(Path(main or root).resolve()).encode("utf-8")).hexdigest()[:12]
    return f"Lane brief: {sdlc_md.norm_id(unit)}, checkout {at}"


def _agent_started(root_top: Path, uid: str, since) -> bool | None:
    """Whether a subagent transcript written since `since` was briefed with `uid`'s lane brief:
    True or False, or None where no session transcript since then names both the unit and this
    repository, so the harness's store says nothing about this lane."""
    from lib import run_state  # noqa: PLC0415 - only a marker's judgement reads transcripts
    pinned = os.environ.get(run_state.TRANSCRIPTS_ENV)
    folders = [Path(pinned)] if pinned else run_state.store_folders(root_top)
    at = since.timestamp() if since else 0

    def read(path: Path) -> str:
        try:
            return path.read_text(encoding="utf-8", errors="replace") \
                if path.stat().st_mtime >= at else ""
        except OSError:
            return ""

    root = str(root_top.resolve())
    # the brief itself, the line an earlier release's brief carried, or a prompt file of drive's
    briefed = (brief_mark(root_top, uid), f"Unit: {uid} ({root}/")
    prompt = re.compile(rf"/{re.escape(uid)}-(?:build|repair-r\d+)\.txt")
    seen = False
    for folder in folders:
        for path in folder.glob(f"*/{run_state.SUBAGENTS_DIR}/**/agent-*.jsonl"):
            text = read(path)
            if any(m in text for m in briefed) or prompt.search(text) and root in text:
                return True
        seen = seen or any(uid in (text := read(p)) and root in text
                           for p in folder.glob("*.jsonl"))
    return False if seen else None


def marker_verdict(root: Path | str, unit: str, started_at=None,
                   home: bool = False) -> tuple[bool, str]:
    """Whether `unit`'s in-flight lane marker is stale, so `lane clear` may drop it, and the fact
    that says so. Stale: no worktree holds work that may be the unit's, and either the unit is at
    a terminal status or no subagent was briefed with it since `started_at`. Anything else,
    what cannot be told included, keeps the marker. `home` is a unit whose lane is the main
    checkout (`Isolation: home`), whose own uncommitted files are then read there."""
    root_top = Path(root).resolve()
    uid = sdlc_md.norm_id(unit)
    hit = sdlc_md.find_by_id(root_top, uid)
    text = sdlc_md.read_text_safe(hit[0]) if hit else ""
    status = ""
    if hit:
        raw = sdlc_md.extract_field(text, "Status") or ""
        status = sdlc_md.canonical_status(raw, sdlc_md.status_vocab(hit[1], root_top)) or ""
    finished = bool(hit) and sdlc_md.is_terminal_status(hit[1], status)
    affects = sdlc_md.affects_files(text)
    holding, blind = unit_worktrees(root_top, uid, affects)
    if blind:
        return False, f"whether a worktree holds its work cannot be told ({blind})"
    for tree in holding:
        if tree["changed"]:
            return False, (f"the worktree {tree['path']} holds staged or uncommitted work that "
                           f"may be its own")
    if finished:
        return True, f"{uid} is {status} and no worktree holds work for it"
    if any(tree["named"] for tree in holding):
        return False, (f"its worktree {holding[0]['path']} is in place, and whether the session "
                       f"in it is at work cannot be told")
    if home and affects:
        dirty = _git(root_top, "status", "--porcelain", "--", *affects)
        if dirty.returncode or dirty.stdout.strip():
            return False, "its lane is the main checkout, which holds uncommitted work in its files"
    started = _agent_started(root_top, uid,
                             sdlc_md.parse_iso8601(started_at) if started_at else None)
    if started is None:
        return False, "whether its agent ever started cannot be told: no session transcript names it"
    if started:
        return False, "a subagent was briefed with it, and the unit is not finished"
    return True, "no subagent was briefed with it since the marker, and no worktree holds its work"


def _remade(root_top: Path, name: str, top: Path, units: list[str]) -> float | None:
    """Where the worktree `name` at `top` is one a repair remade, the time of the landing that
    removed it: the newest land record of one of `units` built it at that path and removed it,
    or is an unfinished landing of the worktree so remade. None otherwise."""
    for unit in units:
        rec, blind = _newest_land_record(root_top, unit)
        if rec is None or blind:
            continue
        try:
            if Path(rec["paths"][_owner_index(rec, unit)]) != top:
                continue
            # a finished landing's `remade` was for that repair: the next one starts at its own
            if "remove" not in rec["completed"] and name in (rec.get("remade") or {}):
                return float(rec["remade"][name])
            if "remove" in rec["completed"]:
                where = _record_file(root_top, rec["worktrees"][0])
                return where.stat().st_mtime
        except (KeyError, IndexError, TypeError, ValueError, AttributeError, OSError):
            continue
    return None


def _repair_was_run(root_top: Path, top: Path, units: list[str], since: float) -> bool:
    """Whether `lane run` recorded a repair session of one of `units` in `top` since `since`."""
    for unit in units:
        for path in (root_top / RUN_RECORDS / sdlc_md.norm_id(unit)).glob("*.json"):
            try:
                rec = json.loads(path.read_text(encoding="utf-8"))
                if (rec.get("repair") and Path(rec.get("worktree") or "") == top
                        and path.stat().st_mtime >= since):
                    return True
            except (OSError, ValueError, AttributeError, TypeError):
                continue
    return False


def _price(root_top: Path, name: str, units: list[str], price,
           working: str | None = None, remade: bool = False) -> None:
    """Step 8: each unit's return priced from the transcript of the agent that worked in the
    worktree `name`: `working`, the id the landing was told (`--agent`), else the id in an
    `agent-<id>` name. `price(root, units, agent id)` answers each unit with (priced, what it
    said); a unit left unpriced is named, and the landing stands either way. With no id either
    way, on a worktree a repair `remade`, the agent's cost is said to have no role."""
    named = AGENT_WORKTREE.fullmatch(name)
    agent = working or (named.group(1) if named else None)
    if agent is None and remade:
        # each id marked on its own, so the command stays one line outside any fence
        ids = outside_text.joined(*(outside_text.own(" {unit}", unit=u) for u in units))
        _tell(
            "WARNING no agent is named for the worktree a repair of{units} remade, so the "
            "repair agent's cost has no role: name it with `sprint.py lane return --units"
            "{units} --agent <id>`", units=ids, err=True)
    if price is None or agent is None:
        return
    for unit, (priced, said) in price(root_top, units, agent).items():
        if priced:
            _tell(
                "{unit}'s return priced from agent-{agent}'s transcript: {said}",
                unit=unit,
                agent=agent,
                said=said)
        else:
            _tell("{unit}'s return UNPRICED: {said}", unit=unit, said=said, err=True)


#: A landing's steps, in order. Its land record names those it completed, and `--resume` runs
#: the rest, so no step a stopped landing finished is run twice.
#: how the land says it left a self-check record for the paperwork commit to carry
LEFT_FOR_PAPERWORK = "left for the paperwork commit"
LAND_STEPS = ("hand-in", "commit", "rebase", "fast-forward", "remove", "self-check", "price")
#: the land record under `LANDED`, named for the first worktree landed, beside its kept hand-in
LAND_RECORD = "{name}.land.json"
#: the one message a landing of several worktrees commits with, kept with the first's hand-in
LANDING_MSG = "landing-msg.txt"
_SUBJECT = re.compile(r"^(?P<head>[\w-]+)\((?P<scope>[^)]*)\)(?P<rest>!?: .*)$")
#: the trailers a landing's commit message gathers into its one trailer block: the ids it names
#: and the attribution lines a commit ends with. A last paragraph holding any other `Key: value`
#: line is body text, as `Note: keep this` is.
_TRAILER = re.compile(r"^(?:Refs|Mentions|Co-Authored-By|Claude-Session|Signed-off-by): \S", re.I)
#: the steps that work in a worktree, so a resume of any of them needs it in place
_IN_WORKTREE = ("commit", "rebase", "fast-forward")


class _Lane:
    """One worktree of a landing: its directory name, which names the kept hand-in and, for
    `agent-<id>`, the builder's transcript; where it is and its branch, both None once it is
    gone; the root's branch it lands on; and the units whose hand-in it carries."""

    def __init__(self, name: str, keep: Path, target: str, top: Path | None = None,
                 branch: str | None = None, units: list[str] | None = None) -> None:
        self.name, self.keep, self.target = name, keep, target
        self.top, self.branch = top, branch
        self.units = list(units or [])
        #: one line per unit whose solution review is agreed, printed once the markdown passes
        self.agreed: list[str] = []


def _raw(cwd: Path, *args: str, data: bytes | None = None) -> subprocess.CompletedProcess:
    """git with bytes in and out, for a patch whose files need not be text."""
    return subprocess.run(["git", "-C", str(cwd), *args], input=data, capture_output=True,
                          timeout=GIT_TIMEOUT, check=False)


def _said(done: subprocess.CompletedProcess) -> str:
    return _tail((done.stdout + done.stderr).decode("utf-8", "replace"))


def _has_staged(top: Path) -> bool:
    return _git(top, "diff", "--cached", "--quiet").returncode == 1


def _staged_blobs(top: Path) -> dict[str, str]:
    """Each path `top` stages and the blob it stages there (all zeros for a deletion)."""
    fields = _git(top, "diff", "--cached", "--no-renames", "--no-abbrev", "--raw",
                  "-z").stdout.split("\0")
    return {path: meta.split()[3] for meta, path in zip(fields[0::2], fields[1::2])
            if meta.startswith(":")}


def _refuse_overlap(lanes_: list[_Lane], code: int) -> dict[str, _Lane]:
    """Which worktree first stages each path, refusing a path two of them stage with different
    content: one commit cannot hold both. The same content staged twice is landed once."""
    first: dict[str, tuple[str, _Lane]] = {}
    for lane in lanes_:
        for path, blob in _staged_blobs(lane.top).items():
            held = first.setdefault(path, (blob, lane))
            if held[0] != blob:
                path = outside_text.inline(path)
                raise LandError(outside_text.own(
                        "{path} is staged with different content in {top} and {top2}, so the two "
                        "cannot land as one commit and nothing was landed. Reconcile {path} in "
                        "one of them, or land them one at a time.",
                        path=path,
                        top=held[1].top,
                        top2=lane.top), code)
    return {path: lane for path, (_, lane) in first.items()}


def _refuse_commits_ahead(lanes_: list[_Lane], code: int) -> None:
    """Refuse a worktree after the first that holds commits ahead of the root's branch: only
    its staged change is added to the first's commit, so its commits would not land."""
    for lane in lanes_[1:]:
        ahead = _git(lane.top, "rev-list", "--count", f"{lane.target}..HEAD").stdout.strip()
        if ahead != "0":
            raise LandError(outside_text.own(
                    "{top} holds {ahead} commit(s) on {branch} ahead of {target}: a landing of "
                    "several worktrees adds only a later worktree's staged change to the first's "
                    "commit, so those commits would not land. Name that worktree first, or land "
                    "it on its own. Nothing was landed.",
                    top=lane.top,
                    ahead=ahead,
                    branch=lane.branch,
                    target=lane.target), code)


def _paragraphs(text: str) -> list[list[str]]:
    out: list[list[str]] = [[]]
    for line in text.strip().splitlines():
        if line.strip():
            out[-1].append(line.rstrip())
        elif out[-1]:
            out.append([])
    return [para for para in out if para]


def _combined_message(lanes_: list[_Lane]) -> str:
    """The one message a landing of several worktrees commits with: the first worktree's
    subject, its scope naming every landed unit it did not; each message's body in the order the
    worktrees were named, the later ones led by their own subject; then the trailers they carry,
    once each, and a `Refs:` trailer for each landed unit that none of them refs. A message's last
    paragraph is its trailers only when every line is a `Refs:`, `Mentions:`, `Co-Authored-By:`,
    `Claude-Session:` or `Signed-off-by:` line; any other last paragraph stays in its body."""
    subject, body, trailers = "", [], []
    for n, lane in enumerate(lanes_):
        paras = _paragraphs((lane.keep / COMMIT_MSG).read_text(encoding="utf-8"))
        head, *rest = paras or [[""]]
        if rest and all(_TRAILER.match(line) for line in rest[-1]):
            trailers += [line for line in rest.pop() if line not in trailers]
        if n == 0:
            subject, rest = head[0], ([head[1:], *rest] if head[1:] else rest)
        else:
            rest = [head, *rest]
        body += rest
    units = [unit for lane in lanes_ for unit in lane.units]
    shape = _SUBJECT.match(subject)
    if shape:
        scope = [part.strip() for part in shape["scope"].split(",") if part.strip()]
        named = {sdlc_md.norm_id(part) for part in scope}
        scope += [unit for unit in units if sdlc_md.norm_id(unit) not in named]
        subject = f"{shape['head']}({', '.join(scope)}){shape['rest']}"
    refd = {sdlc_md.norm_id(line.split(":", 1)[1]) for line in trailers
            if line.lower().startswith("refs:")}
    trailers += [f"Refs: {unit}" for unit in units if sdlc_md.norm_id(unit) not in refd]
    paras = [subject, *("\n".join(para) for para in body), "\n".join(trailers)]
    return "\n\n".join(paras) + "\n"


def _unwind(top: Path, applied: list[bytes]) -> str | None:
    """Take the other worktrees' changes back out of `top`, newest first, so it holds only its
    own staged change again; None, or git's reason one could not be taken out."""
    for patch in reversed(applied):
        back = _raw(top, "apply", "--index", "-R", data=patch)
        if back.returncode:
            return _said(back)
    return None


def _commit_several(lanes_: list[_Lane], bound: float) -> None:
    """Commit the staged changes of several worktrees as one, in the first, through the hooks
    once: each is replayed onto the root's branch in its own worktree, the later ones' changes
    are added to the first's staged change, and the first commits with `_combined_message`. A
    change that does not apply, or a commit the hooks refuse, takes the added changes back out
    again, so every worktree holds its own staged change and nothing was committed. The
    commit's output is kept in every worktree's kept hand-in, where each unit's repair brief
    reads a refusal."""
    carrier, target = lanes_[0], lanes_[0].target
    # a resume runs no preflight, and a commit made since the landing stopped would be left behind
    _refuse_commits_ahead(lanes_, 1)
    for lane in lanes_:
        if _has_staged(lane.top):
            _carry(lane.top, target)
    owner = _refuse_overlap(lanes_, 1)
    where = ", ".join(str(lane.top) for lane in lanes_)
    patches = []
    for lane in lanes_[1:]:
        paths = sorted(path for path, first in owner.items() if first is lane)
        if not paths:
            continue
        patch = _raw(lane.top, "diff", "--cached", "--binary", "--no-renames", "--",
                     *paths).stdout
        fits = _raw(carrier.top, "apply", "--index", "--check", data=patch)
        if fits.returncode:
            raise LandError(outside_text.own(
                    "the change staged in {top} does not apply beside the one in {top2} on "
                    "{target}, so nothing was committed and {target} is as it was. Resume in "
                    "{where}, or land them one at a time:\n{value}",
                    top=lane.top,
                    top2=carrier.top,
                    target=target,
                    where=where,
                    value=_said(fits)))
        patches.append(patch)
    applied: list[bytes] = []
    for patch in patches:
        done = _raw(carrier.top, "apply", "--index", data=patch)
        if done.returncode:
            stuck = _unwind(carrier.top, applied)
            raise LandError(outside_text.own(
                    "adding a worktree's staged change to {top} failed, so nothing was committed "
                    "and {target} is as it was{value}. Resume in {where}:\n{value2}",
                    top=carrier.top,
                    target=target,
                    value=outside_text.own("; taking the others back out failed too: {stuck}", stuck=stuck) if stuck else "",
                    where=where,
                    value2=_said(done)))
        applied.append(patch)
    if not _has_staged(carrier.top):
        _tell(
            "the staged changes are already on {target}: nothing is left to commit",
            target=target)
        return
    msg, log = carrier.keep / LANDING_MSG, carrier.keep / "commit.log"
    sdlc_md.atomic_write(msg, _combined_message(lanes_))
    try:
        sha = _commit(carrier.top, msg, log, target, where, bound)
    except LandError as exc:
        stuck = _unwind(carrier.top, applied)
        if stuck:
            raise LandError(outside_text.own(
                    "{exc}\nTaking the other worktrees' changes back out of {top} failed, so it "
                    "still holds them: {stuck}",
                    exc=exc,
                    top=carrier.top,
                    stuck=stuck)) from None
        raise
    finally:
        for lane in lanes_[1:] if log.is_file() else []:
            lane.keep.mkdir(parents=True, exist_ok=True)
            shutil.copy2(log, lane.keep / "commit.log")
    _tell(
        "committed {sha} in {top} through the hooks, holding the staged changes of {where}",
        sha=sha,
        top=carrier.top,
        where=where)


def _record_file(root_top: Path, name: str) -> Path:
    return root_top / LANDED / LAND_RECORD.format(name=name)


def _save(root_top: Path, record: dict) -> None:
    """Write the land record, naming the first step not completed as the one it stopped at."""
    record["stopped_at"] = next((s for s in LAND_STEPS if s not in record["completed"]), None)
    sdlc_md.atomic_write(_record_file(root_top, record["worktrees"][0]),
                         json.dumps(record, indent=2) + "\n")


def _read_record(path: Path) -> dict | None:
    try:
        record = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    if isinstance(record, dict) and isinstance(record.get("completed"), list):
        return record
    return None


def _worktrees(root_top: Path) -> set[tuple[str, str]]:
    """Each worktree of the root's repository on a branch, as (its path, its branch)."""
    out, path = set(), None
    for line in _git(root_top, "worktree", "list", "--porcelain").stdout.splitlines():
        if line.startswith("worktree "):
            path = line.removeprefix("worktree ")
        elif line.startswith("branch refs/heads/") and path is not None:
            out.add((path, line.removeprefix("branch refs/heads/")))
    return out


def linked_checkout(root: Path | str) -> str | None:
    """`root`'s path where it is inside a linked worktree, else None."""
    found = _git(Path(root), "rev-parse", "--git-dir", "--git-common-dir")
    dirs = {(Path(root) / line).resolve() for line in found.stdout.splitlines()}
    return str(Path(root).resolve()) if not found.returncode and len(dirs) > 1 else None


def linked_worktree(root: Path | str, named: str) -> Path:
    """The project's directory in the linked worktree of the root's repository whose top
    directory is `named`, for a `lane return --worktree`: as far below that top as `root` is
    below its own. Anything else is a LandError of exit 2: a path git does not list
    as a linked worktree (the main one, or a directory inside one), the root checkout itself, a
    listed directory that is gone, or one now holding another repository or none."""
    root_top = _top(Path(root), "the root")
    listed = _git(root_top, "worktree", "list", "--porcelain").stdout.splitlines()
    trees = [Path(line.removeprefix("worktree ")).resolve()
             for line in listed if line.startswith("worktree ")]
    path = Path(named).resolve()
    if not (named.strip() and path in trees[1:] and path != root_top and path.is_dir()
            and _top(path, "the worktree") == path
            and _common_dir(path) == _common_dir(root_top)):
        raise LandError(outside_text.own(
                "--worktree {named} is not a linked worktree of {root_top} (see `git worktree "
                "list`), so nothing was run or recorded",
                named=repr(named),
                root_top=root_top), 2)
    return path / Path(root).resolve().relative_to(root_top)


def _newest_land_record(root_top: Path, unit: str) -> tuple[dict | None, list[str]]:
    """The newest land record naming `unit`, or None where none does, and the names of the
    records that cannot be read and are as new as it or newer (any at all where none names the
    unit), since one of them may be the unit's newest landing."""
    uid = sdlc_md.norm_id(unit)
    found, unread = [], []
    for f in (root_top / LANDED).glob(LAND_RECORD.format(name="*")):
        rec = _read_record(f)
        if rec is None:
            unread.append((f.stat().st_mtime, f.name))
        elif uid in {sdlc_md.norm_id(u) for u in rec.get("units") or []}:
            found.append((f.stat().st_mtime, f.name, rec))
    newest = max(found)[0] if found else None
    blind = sorted(name for at, name in unread if newest is None or at >= newest)
    return (max(found)[2] if found else None), blind


def _owner_index(rec: dict, unit: str) -> int:
    """The index, in a land record's per-worktree lists, of the worktree that built `unit`: its
    `owners` entry, or the first worktree where the record names no owner for it."""
    uid, names = sdlc_md.norm_id(unit), rec["worktrees"]
    owner = next((name for u, name in (rec.get("owners") or {}).items()
                  if sdlc_md.norm_id(u) == uid), None)
    return names.index(owner) if owner in names else 0


def repair_worktree(root: Path | str, unit: str) -> Path | None:
    """The worktree a repair of `unit` runs in: the one its newest land record says built it,
    once `restore_for_repair` has put it back or where a refused landing left it, or None where
    no readable land record names the unit, a newer record cannot be read, or the path is not a
    worktree of the root on the branch the record names for it. Whatever else occupies the path,
    a worktree on another branch or a plain directory, is never taken for the kept worktree. A
    record damaged past reading its paths reads as None, never raises."""
    root_top = _top(Path(root), "the root")
    rec, blind = _newest_land_record(root_top, unit)
    if rec is None or blind:
        return None
    try:
        at = _owner_index(rec, unit)
        path, branch = Path(rec["paths"][at]), (rec.get("branches") or [])[at]
    except (KeyError, IndexError, TypeError, ValueError, AttributeError):
        return None
    if not branch or (str(path), branch) not in _worktrees(root_top):
        return None
    return path.resolve()


def restore_for_repair(root: Path | str, unit: str) -> str:
    """Recreate, for a repair of `unit`, the worktree its landing removed: at the path it was
    built in, on the branch it was built on, at the landed commit, so the builder that built it
    can be resumed there. The record read is the newest land record naming the unit. Returns
    the line saying what was done, or why no worktree was recreated: a land record that cannot
    be read (not JSON, not UTF-8, or not a land record) is as new as any that names the unit,
    or newer, so it may be the unit's newest landing (each such record is named, and no older
    landing is recreated in its place); no land record names the unit; its landing did not
    remove the worktree or recorded no commit; the record names no branch (a landing recorded
    before branches were); the path is occupied; or git would not add the worktree there. A
    record that cannot be read and is older than the newest naming the unit is passed over,
    since it cannot be that landing. Nothing is overwritten: an occupied path is left as it
    is, and a branch that already exists is not moved. The same worktree already in place on
    its branch is said to be, so a second brief of the repair, or of another unit of the same
    lane, is not read as a failure. A worktree it recreates is given the unit's approach note
    the landing kept (`LANDED`/<worktree>/<unit>-approach.md), copied byte for byte into
    APPROACH_HAND_IN, where the lane brief names it, so the GO recorded against the note's
    digest still binds; a unit whose
    landing kept no note is given none."""
    root_top = _top(Path(root), "the root")
    none = f"no worktree was recreated for {unit}'s repair"
    rec, blind = _newest_land_record(root_top, unit)
    if blind:
        return (f"{none}: the land record(s) {', '.join(blind)} under {LANDED.as_posix()} "
                f"cannot be read, so the newest landing of {unit} is not known")
    if rec is None:
        return f"{none}: no land record under {LANDED.as_posix()} names it"
    names = rec["worktrees"]
    at = _owner_index(rec, unit)
    path, branches, commit = Path(rec["paths"][at]), rec.get("branches") or [], rec.get("commit")
    branch = branches[at] if branches else None
    if "remove" not in rec["completed"] or not commit:
        return f"{none}: its landing did not remove {path}, or recorded no landed commit"
    if not branch:
        return (f"{none}: its land record names no branch for {path} (a landing recorded "
                f"before branches were), so it is not recreated on a guessed one")
    if path.exists():
        if (str(path), branch) in _worktrees(root_top):
            return f"the worktree {path} is already in place on {branch}; it was not recreated"
        return f"{none}: {path} is occupied, and nothing there is overwritten"
    added = _git(root_top, "worktree", "add", "-q", "-b", branch, str(path), commit)
    if added.returncode:
        return f"{none}: git could not add {path} on {branch}: {_inline(added.stderr)}"
    line = (f"recreated the worktree {path} on {branch} at {commit[:12]}, the landed commit, so "
            f"the builder that built {unit} can be resumed there")
    name = approach_hand_in_name(unit)
    kept = root_top / LANDED / names[at] / name
    if kept.is_file():
        (path / APPROACH_HAND_IN).mkdir(parents=True, exist_ok=True)
        shutil.copyfile(kept, path / APPROACH_HAND_IN / name)
        line += (f"; restored the approach note {name} to {APPROACH_HAND_IN.as_posix()}, byte "
                 f"for byte, "
                 f"so its recorded GO still binds by digest")
    return line


def _landed_affects_in(root_top: Path, lanes_: list[_Lane], unit: str, scratch: Path) -> Path:
    """The checkout holding the copy of `unit`'s own file whose Affects the landing records
    the self-check against: the root, which step 6 reads once the landing is done, unless a
    worktree of the landing, the unit's own or another, carries a different Affects there (an
    edit to the line, or the file added or removed) than the copy it branched from. Then that
    worktree's staged copy, read from its index and never its checkout, is written under
    `scratch`, and `scratch` is that checkout; for a file the worktree removes the copy written
    is empty, which reads as no artefact (one needs its text), so `scratch` holds no artefact
    with the unit's id, as the root will not once it lands. A worktree holding no copy of the
    file is asked about the path the root's copy is at, and passed over when the root holds none
    either. A file whose Affects line two worktrees stage differently is refused as an overlap,
    and one a worktree and the root's branch both changed is a replay conflict, so nothing
    lands."""
    for lane in lanes_:
        top = lane.top
        hit = sdlc_md.find_by_id(top, unit)
        if not hit:
            top, hit = root_top, sdlc_md.find_by_id(root_top, unit)
        if not hit:
            continue
        rel = Path(hit[0]).relative_to(top).as_posix()
        base = _git(lane.top, "merge-base", lane.target, "HEAD").stdout.strip()
        staged, was = (_raw(lane.top, "show", f"{at}:{rel}") for at in ("", base))
        declared = [None if done.returncode else
                    sdlc_md.affects_files(done.stdout.decode("utf-8", "replace"))
                    for done in (staged, was)]
        if declared[0] == declared[1]:
            continue
        (scratch / rel).parent.mkdir(parents=True, exist_ok=True)
        (scratch / rel).write_bytes(staged.stdout)
        return scratch
    return root_top


def _self_check_refusal(root_top: Path, lanes_: list[_Lane], lane: _Lane,
                        unit: str) -> str | None:
    """The cause `critic.py self-check record` would refuse `unit`'s self-check for, as `lane`'s
    hand-in carries it, or None. The claims file, mutants file and runner report are read and
    judged as `_record_and_brief` hands them to the critic, by the critic's own readers and
    `check_self_check`, against the unit's Affects as the landing of `lanes_` leaves them on
    the root (`_landed_affects_in`). A hand-in missing the files a record needs (no claims file,
    or neither a mutants file nor a runner report) is not judged here: the self-check step names
    it once the lane has landed, as it always has."""
    import tempfile  # noqa: PLC0415 - only a lane carrying its own Affects edit needs one
    hand_in = lane.top / HAND_IN
    claims, mutants = (hand_in / name for name in hand_in_names(unit))
    report = hand_in / report_hand_in_name(unit)
    if not claims.is_file() or not (mutants.is_file() or report.is_file()):
        return None
    import critic  # noqa: PLC0415 - sibling; its own readers judge what it would record
    with tempfile.TemporaryDirectory(prefix="lane-land-affects-") as scratch:
        try:
            said = critic._entries(str(claims), "claims")  # noqa: SLF001
            by_hand = critic._entries(str(mutants), "mutants") if mutants.is_file() else []  # noqa: SLF001
            listed = critic.mutants_from_report(report, unit) if report.is_file() else []
            scope = _landed_affects_in(root_top, lanes_, unit, Path(scratch))
            critic.check_self_check(scope, unit, said, [*listed, *by_hand])
        except (OSError, ValueError) as exc:
            return str(exc)
    return None


def _refuse_self_checks(root_top: Path, lanes_: list[_Lane]) -> None:
    """Each unit's self-check judged before anything moves, so one the critic would refuse once
    the lane landed, a required surface missing above all, stops the landing while the builder's
    worktree still holds the change and the hand-in to repair."""
    for lane in lanes_:
        for unit in lane.units:
            if why := _self_check_refusal(root_top, lanes_, lane, unit):
                raise LandError(outside_text.own(
                        "{unit}'s self-check in {value} would be refused once landed: {why}. "
                        "Nothing was committed: correct the hand-in in the worktree and land "
                        "again",
                        unit=unit,
                        value=lane.top / HAND_IN,
                        why=why), 2)


def _refuse_unagreed_approaches(root_top: Path, lanes_: list[_Lane]) -> None:
    """Each unit `review.solution_review` names refused, before anything moves, unless its
    worktree holds its approach note (`approach_note`: APPROACH_HAND_IN first, then the
    hand-in) and its latest solution review is a GO recorded
    against the note's digest as it stands (`critic.approach_agreed`: only the digest is
    bound, not the path the verdict's row names). Every unit of every worktree is judged and
    one refusal names each one refused. With both settings at their defaults nothing is read; a
    setting of the wrong shape, or a unit the project holds no artefact for, is refused. Each
    agreed unit's line is kept on its lane for `_land` to print."""
    import critic  # noqa: PLC0415 - sibling; it owns the solution review's rule and ledger
    try:
        if critic.solution_review_settings(root_top) == (0, []):
            return
    except ValueError as exc:
        raise LandError(outside_text.own("{exc}. Nothing was landed.", exc=exc), 2) from None
    refused = []
    for lane in lanes_:
        for unit in lane.units:
            try:
                reason = critic.solution_review_reason(root_top, unit)
            except ValueError as exc:
                refused.append(f"{unit}: {exc}, so whether it takes a solution review is not "
                               f"known")
                continue
            if reason is None:
                continue
            note = approach_note(lane.top, unit)
            folder = lane.top / APPROACH_HAND_IN / note.name
            # with no note on disk, the command names the folder, where the brief puts it
            brief = (f"brief a seat on it with `critic.py approach brief --unit {unit} --seat "
                     f"<role> --note {note if note.is_file() else folder}`, have its verdict "
                     f"recorded with `critic.py approach record`, then land again")
            if not note.is_file():
                said = (f"{unit} ({reason}): its lane holds no approach note at {folder} (nor at "
                        f"the legacy {note}). Write "
                        f"it as `sprint.py lane brief --units {unit}` directs, {brief}.")
                kept = root_top / LANDED / lane.name / note.name
                if kept.is_file():
                    said += (f" A repair's recreated worktree holds no hand-in: if the approach "
                             f"is unchanged, copy {kept} back to {folder}; its digest is "
                             f"unchanged, so its GO still holds.")
                refused.append(said)
                continue
            ok, why = critic.approach_agreed(root_top, unit, note)
            if ok:
                lane.agreed.append(f"{unit} solution review agreed: {why}")
            else:
                refused.append(f"{unit} ({reason}): {why}. With the note at {note}, {brief}.")
    if refused:
        lines = "\n".join(f"- {line}" for line in refused)
        raise LandError(
            outside_text.own(
                    "{count} unit(s) take a solution review and have no agreed approach:\n{lines}\n"
                    "A GO holds only for the note's exact bytes: any edit, whitespace included, "
                    "voids it, so ask for a new solution review; the note's path is not "
                    "compared. Only `lane land` checks this: `sprint drive` and `lane run` have "
                    "no step that writes or reviews a note yet, so a unit the setting names "
                    "stops at their land step; take it through `lane brief`, its note, "
                    "`critic.py approach brief` and `critic.py approach record`, or leave "
                    "`review.solution_review.min_points` at 0 and `risk_classes` empty. A unit "
                    "committed in the orchestrator's own tree is not checked. Nothing was landed.",
                    count=len(refused),
                    lines=lines), 2)


def _question_fields(text: str) -> tuple[list[str], list[str], str | None]:
    """The `Sibling:` lines, the `Widen Affects:` paths and the `Answered-by:` id of a
    builder's question file (US1459's two fields, US1460's third), each field read after an
    optional list marker and star or underscore bold; the id None when the file names none."""
    siblings, paths, answered = [], [], None
    for line in text.splitlines():
        line = re.sub(r"^\s*(?:[-*+]\s+)?", "", line)
        key, _, value = line.partition(":")
        key = key.replace("*", "").strip().strip("_").strip()
        value = value.strip()
        if value.startswith(("**", "__")):
            value = value[2:].strip()
        value = value.strip("`").strip()
        if key == "Sibling" and value:
            siblings.append(value)
        elif key == "Widen Affects":
            value = re.sub(r"\s+\([^)]*\)\s*(?=,|$)", "", value)
            paths += [tok.strip().strip("`").strip() for tok in value.split(",") if tok.strip()]
        elif key == "Answered-by" and value:
            answered = value
    return siblings, paths, answered


def _reach_listed(text: str) -> list[str]:
    """The paths a bug's `## Reach` section lists, one per bullet, backticks stripped. The
    section is read by `validate._reach_body`, the one reader of it, so a heading inside a
    code fence opens no section and a bullet inside an HTML comment is no path; a bullet inside
    a fence within the section is sample text and is skipped too."""
    import validate  # noqa: PLC0415 - deferred sibling; the one reader of the Reach section
    body = validate._reach_body(text)
    paths, fenced = [], False
    for line in (body or "").splitlines():
        if re.match(r"^\s*(```|~~~)", line):
            fenced = not fenced
        elif not fenced and re.match(r"^\s*[-*+]\s+\S", line):
            item = re.sub(r"^\s*[-*+]\s+", "", line).strip()
            tick = re.match(r"`([^`]+)`", item)  # a backticked path, then any prose
            paths.append(tick.group(1).strip() if tick else item.split()[0].strip("`"))
    return paths


def _sibling_paths(siblings: list[str], paths: list[str]) -> list[str]:
    """The path of each `Sibling: <path>:<line> - <why>` line, its line number dropped; the
    `Widen Affects:` paths when the question names no sibling."""
    out = []
    for line in siblings:
        where = line.split(" - ", 1)[0].strip().replace("`", "").strip()
        out.append(re.sub(r":\d+(-\d+)?$", "", where))
    return out or paths


def _answering_bug_gap(root_top: Path, unit: str, answered: str,
                       siblings: list[str], paths: list[str]) -> str | None:
    """Why the id an `Answered-by:` names cannot answer `unit`'s question, or None when it can:
    it must be a bug the project holds, other than the unit, open, and its Affects or Reach
    must name every sibling path (`_sibling_paths`)."""
    own = sdlc_md.find_by_id(root_top, unit)
    if sdlc_md.norm_id(answered) == sdlc_md.norm_id(unit):
        return f"is {unit} itself, and a unit cannot answer its own question"
    hit = sdlc_md.find_by_id(root_top, answered)
    if not hit:
        return "is held by no artefact in the project"
    if own and hit[0] == own[0]:  # an alias or GH<n> that resolves to the unit's own file
        return f"is {unit} itself (by an alias), and a unit cannot answer its own question"
    if hit[1] != "bug":
        return "is not a bug"
    text = sdlc_md.read_text_safe(hit[0])
    status = (sdlc_md.extract_field(text, "Status") or "").strip()
    open_set = {s.lower() for s in sdlc_md.STATUS_VOCAB["bug"]
                if s not in sdlc_md.terminal_statuses("bug")}
    if status.lower() not in open_set:
        return f"is {status or 'of no status'}, not open"
    wanted = _sibling_paths(siblings, paths)
    if not wanted:
        return "cannot be judged, as the question names no sibling path"
    named = set(sdlc_md.affects_files(text)) | set(_reach_listed(text))
    unnamed = [path for path in wanted if path not in named]
    if unnamed:
        return f"is open, but neither its Affects nor its Reach names {', '.join(unnamed)}"
    return None


def _question_refusal(root_top: Path, unit: str, text: str) -> tuple[str | None, str | None]:
    """(refusal, answer) for one question file: the refusal names what still holds the unit,
    the answer says what released it; exactly one is set. `Answered-by:` answers it only with
    an open bug, other than the unit, whose Affects or Reach names the sibling path
    (`_answering_bug_gap`); any other id refuses and says why. Else a full widening of the
    unit's Affects at the root answers it and a partial one names the paths left."""
    siblings, paths, answered = _question_fields(text)
    found = sdlc_md.find_by_id(root_top, unit)
    held = set(sdlc_md.affects_files(sdlc_md.read_text_safe(found[0]))) if found else set()
    missing = [path for path in paths if path not in held]
    if answered:
        why = _answering_bug_gap(root_top, unit, answered, siblings, paths)
        if why is None:
            return None, f"the filed bug {answered} answered {unit}'s question"
        if not (paths and not missing):  # a full widening still answers a failed `Answered-by:`
            return (f"{unit}: its question names `Answered-by: {answered}`, which {why}; file "
                    f"the sibling as a bug with `file_finding.py`, its Affects or Reach naming "
                    f"the sibling path, and name that id", None)
    if paths and not missing:
        return None, f"the widening of {unit}'s Affects answered its question"
    seen = "".join(f"\n    Sibling: {line}" for line in siblings)
    return (f"{unit} has an unanswered QUESTION:{seen}\n    paths to widen: "
            f"{', '.join(missing or ['(the question names none)'])}\n    answer it by widening "
            f"{unit}'s Affects to hold them, or by filing the sibling as an open bug with "
            f"`file_finding.py`, its Affects or Reach naming the sibling path, and writing "
            f"`Answered-by: <bug id>` in the question file", None)


def clear_answered_questions(root_top: Path, top: Path, unit: str, question) -> list[str]:
    """Remove each question file of `unit` under the builder's `top` that is now answered
    (`_question_refusal`), and say so; an unanswered one is kept. `question` None reads
    nothing."""
    said = []
    for isolated in (False, True) if question is not None else ():
        file = top / question(unit, isolated)
        if not file.is_file():
            continue
        refusal, answer = _question_refusal(
            root_top, unit, file.read_text(encoding="utf-8", errors="replace"))
        if answer and not refusal:
            file.unlink()
            said.append(f"removed its answered question file {file.name} ({answer})")
    return said


def _refuse_unanswered_questions(root_top: Path, lanes_: list[_Lane], units: list[str],
                                 question) -> None:
    """Before anything else is read or moved, a unit whose worktree holds a question file
    (`question(unit, home_isolated)` is its path, from sprint.py) is refused until it is
    answered, staged change or none. One refusal names every unit held; an answered one's line
    is kept on its lane for `_land` to print, and its file travels with the hand-in to
    `LANDED`. `question` None reads nothing."""
    if question is None:
        return
    held = []
    for lane in lanes_:
        for unit in units:
            for isolated in (False, True):
                file = lane.top / question(unit, isolated)
                if not file.is_file():
                    continue
                refusal, answer = _question_refusal(
                    root_top, unit, file.read_text(encoding="utf-8", errors="replace"))
                if refusal:
                    held.append(refusal)
                elif answer:
                    lane.agreed.append(answer)
    if held:
        raise LandError(outside_text.own("{value}\nNothing was landed.", value="\n".join(held)), 2)


def _preflight(root: Path, worktrees: list[Path], units: list[str],
               question=None) -> list[_Lane]:
    """Each named worktree resolved, its units assigned, and every refusal made before anything
    moves: a worktree named twice, one with nothing to land, and for several, a unit whose
    hand-in is in none or more than one of them, a worktree after the first holding commits
    ahead of the root's branch, a unit `review.solution_review` names with no agreed approach
    (`_refuse_unagreed_approaches`), or a file two of them stage differently; then, for every
    one, a change left out of the index (`_refuse_leftovers`) and a unit whose handed-in
    self-check the critic would refuse (`_refuse_self_checks`)."""
    lanes_: list[_Lane] = []
    root_top = Path(root)
    for path in worktrees:
        root_top, top, branch, target = _resolve(root, path)
        for seen in lanes_:
            if seen.top == top:
                raise LandError(outside_text.own(
                        "the worktree {top} is named twice; name each builder's worktree once. "
                        "Nothing was landed.",
                        top=top), 2)
            if seen.name == top.name:
                raise LandError(outside_text.own(
                        "{top} and {top2} share the name {name}, under which each one's hand-in "
                        "is kept. Nothing was landed.",
                        top=seen.top,
                        top2=top,
                        name=top.name), 2)
        lanes_.append(_Lane(top.name, root_top / LANDED / top.name, target, top, branch))
    _refuse_unanswered_questions(root_top, lanes_, units, question)
    several = len(lanes_) > 1
    for lane in lanes_:
        if _has_staged(lane.top):
            msg = lane.top / HAND_IN / COMMIT_MSG
            if not msg.is_file() or not msg.read_text(encoding="utf-8").strip():
                raise LandError(outside_text.own(
                        "{top} holds a staged change but no commit message at {value}; nothing "
                        "was committed",
                        top=lane.top,
                        value=HAND_IN / COMMIT_MSG), 2)
        elif several:
            raise LandError(outside_text.own(
                    "{top} has nothing staged: a landing of several worktrees commits their "
                    "staged changes as one, so each must hold one. Land a branch already "
                    "committed on its own, or resume a stopped landing with --resume. Nothing "
                    "was landed.",
                    top=lane.top), 2)
        elif _git(lane.top, "rev-list", "--count",
                  f"{lane.target}..HEAD").stdout.strip() == "0":
            raise LandError(outside_text.own(
                    "{top} has nothing staged and no commit ahead of {target}: there is nothing "
                    "to land",
                    top=lane.top,
                    target=lane.target), 2)
    _refuse_commits_ahead(lanes_, 2)
    if not several:
        lanes_[0].units = list(units)
        _refuse_unagreed_approaches(root_top, lanes_)
        _refuse_leftovers(lanes_, 2)
        _refuse_self_checks(root_top, lanes_)
        return lanes_
    for unit in units:
        owners = [lane for lane in lanes_
                  if any((lane.top / HAND_IN / name).is_file()
                         for name in (*hand_in_names(unit), report_hand_in_name(unit)))]
        if len(owners) != 1:
            held = " and ".join(str(lane.top) for lane in owners) or "none of them"
            raise LandError(outside_text.own(
                    "{unit}'s hand-in is in {held}, so which worktree landed it is not known. "
                    "Nothing was landed.",
                    unit=unit,
                    held=held), 2)
        owners[0].units.append(unit)
    for lane in lanes_:
        if not lane.units:
            raise LandError(outside_text.own(
                    "{top} carries the hand-in of none of the units named ({value}). Nothing was "
                    "landed.",
                    top=lane.top,
                    value=', '.join(units)), 2)
    _refuse_unagreed_approaches(root_top, lanes_)
    _refuse_overlap(lanes_, 2)
    _refuse_leftovers(lanes_, 2)
    _refuse_self_checks(root_top, lanes_)
    return lanes_


def _keep_hand_ins(root_top: Path, lanes_: list[_Lane]) -> None:
    """Step 1: each worktree's hand-in copied to its own directory under `LANDED`, emptied
    first: a repair round reuses the worktree's name, and the self-check recorded later is read
    only from this landing's hand-in. APPROACH_HAND_IN is copied whole, at any depth, to
    `.sdlc-hand-in/` there, and each unit's judged note (`approach_note`) beside the hand-in,
    where a repair's `restore_for_repair` reads it."""
    for lane in lanes_:
        # spelt out from LANDED here, where it is written, as the TRD's `.local` row reads it
        lane.keep = keep = root_top / LANDED / lane.name
        if keep.is_dir():
            shutil.rmtree(keep)
        keep.mkdir(parents=True, exist_ok=True)
        hand_in = lane.top / HAND_IN
        for path in sorted(hand_in.glob("*")) if hand_in.is_dir() else []:
            if path.is_file():
                shutil.copy2(path, keep / path.name)
        if (lane.top / APPROACH_HAND_IN).is_dir():
            shutil.copytree(lane.top / APPROACH_HAND_IN, keep / APPROACH_HAND_IN)
        for unit in lane.units:
            if (note := approach_note(lane.top, unit)).is_file():
                shutil.copy2(note, keep / note.name)
        _keep_verdict_rows(root_top, keep)
        _tell("hand-in copied to {value}", value=keep.relative_to(root_top))


def verdict_rows_file(keep: Path) -> Path:
    """The `VERDICT_ROWS` file of the landing whose directory is `keep`, beside it."""
    return keep.parent / VERDICT_ROWS.format(name=keep.name)


def _keep_verdict_rows(root_top: Path, keep: Path) -> None:
    """Write the landing's `VERDICT_ROWS` file beside its directory `keep`: the count of
    delivery verdict rows the root's ledger holds now, before the landing commits. A ledger that
    cannot be read writes nothing, and the reader falls back to the verdict's date."""
    import critic  # noqa: PLC0415 - sibling; only a landing counts the ledger
    try:
        rows = len(critic.read_verdicts(root_top))
    except (OSError, ValueError):
        return
    sdlc_md.atomic_write(verdict_rows_file(keep), json.dumps({"rows": rows}) + "\n")


def _clear_approach_hand_in(lane: _Lane) -> str | None:
    """APPROACH_HAND_IN removed from the lane's worktree once every file in it, at any depth, has
    a byte-equal copy the landing kept, so the unforced worktree removal is not refused for it;
    None, or the first file without one, when the folder is left in place."""
    folder = lane.top / APPROACH_HAND_IN
    if not folder.is_dir():
        return None
    kept = lane.keep / APPROACH_HAND_IN
    for path in sorted(folder.rglob("*")):
        if path.is_dir():
            continue
        copy = kept / path.relative_to(folder)
        if not copy.is_file() or copy.read_bytes() != path.read_bytes():
            return path.relative_to(lane.top).as_posix()
    shutil.rmtree(folder)
    return None


def _remove_all(root_top: Path, lanes_: list[_Lane]) -> bool:
    """Step 5: every worktree still in place removed with its branch. A later worktree's staged
    change landed in the first's commit, so it is fast-forwarded first to the root's branch,
    which holds that change; one that cannot be is left in place."""
    ok = True
    for n, lane in enumerate(lanes_):
        if lane.top is None or not lane.top.exists():
            continue
        if n:
            follow = _git(lane.top, "merge", "--ff-only", "--quiet", lane.target)
            if follow.returncode:
                _tell(
                    "WARNING the worktree {top} was left in place: it could not be brought to "
                    "{target}, which holds its landed change: {value}",
                    top=lane.top,
                    target=lane.target,
                    value=_inline(follow.stdout + follow.stderr),
                    err=True)
                ok = False
                continue
        if differs := _clear_approach_hand_in(lane):
            ok = False
            _tell(
                "WARNING the worktree {top} was left in place: {differs} has no byte-equal copy "
                "under {keep}, so {value}/ was not cleared; keep what it holds, then remove the "
                "folder and the worktree",
                top=lane.top,
                differs=differs,
                keep=lane.keep,
                value=APPROACH_HAND_IN.as_posix(),
                err=True)
            continue
        left = _remove(root_top, lane.top, lane.branch)
        if left:
            ok = False
            _tell("WARNING {left}", left=left, err=True)
        else:
            _tell("removed the worktree {top} and the branch {branch}",
                  top=trusted(lane.top, "place"), branch=lane.branch)
    return ok


def _steps(root_top: Path, lanes_: list[_Lane], record: dict, author: str | None,
           price) -> int:
    """Run each step the record does not name as completed, in order, saving the record after
    each; a step that stops raises, the record naming it as the step to resume from."""
    carrier, target, failed = lanes_[0], lanes_[0].target, 0

    def commit() -> bool:
        for lane in lanes_:
            _discard_own_artefacts(lane.top, lane.units)
            _put_back_record(lane.top, lane.units, target)
        # a resume runs no preflight, and a leftover may have been made since it ran
        _refuse_leftovers(lanes_, 1)
        bound = commit_timeout(root_top)
        if len(lanes_) > 1:
            _commit_several(lanes_, bound)
        elif _has_staged(carrier.top):
            msg = carrier.keep / COMMIT_MSG
            if not msg.is_file() or not msg.read_text(encoding="utf-8").strip():
                raise LandError(outside_text.own(
                        "{top} holds a staged change but the kept hand-in {value} has no commit "
                        "message; nothing was committed",
                        top=carrier.top,
                        value=carrier.keep.relative_to(root_top)), 2)
            if _carry(carrier.top, target):
                sha = _commit(carrier.top, msg, carrier.keep / "commit.log", target,
                              str(carrier.top), bound)
                _tell("committed {sha} in {top} through the hooks", sha=sha,
                      top=trusted(carrier.top, "place"))
        return True

    def rebase() -> bool:
        _rebase(carrier.top, carrier.branch, target)
        _tell("rebased {branch} onto {target}", branch=carrier.branch,
              target=target)
        return True

    def fast_forward() -> bool:
        ff = _git(root_top, "merge", "--ff-only", carrier.branch)
        if ff.returncode:
            raise LandError(outside_text.own(
                    "{target} could not be fast-forwarded to {branch}, so {target} is as it was "
                    "and the lane stays on {branch} in {top}. Re-run lane land once that is "
                    "cleared:\n{value}",
                    target=target,
                    branch=carrier.branch,
                    top=carrier.top,
                    value=_block(ff.stdout + ff.stderr)))
        record["commit"] = _git(root_top, "rev-parse", "HEAD").stdout.strip()
        _clear_in_flight(root_top, [u for lane in lanes_ for u in lane.units])
        short = _git(root_top, "rev-parse", "--short", "HEAD").stdout.strip()
        _tell("{target} fast-forwarded to {short}", target=target, short=short)
        return True

    def self_check() -> bool:
        ok = True
        for lane in lanes_:
            for unit in lane.units:
                if unit in record["briefed"]:
                    continue
                # `--author`, else the building seat the unit's lane brief recorded, else the
                # worktree's name; kept per unit beside `owners`, the worktree that built it
                who = author or _building_seat(root_top, unit) or lane.name
                record.setdefault("authors", {})[unit] = who
                good, line = _record_and_brief(root_top, lane.keep, unit, who)
                if good:
                    record["briefed"].append(unit)
                else:
                    ok = False
                    _unbrief(root_top, unit, f"{record['landing']} wrote no brief: {line}")
                _say(line, err=not good)
        _name_record_changes(root_top, [u for lane in lanes_ for u in lane.units])
        return ok

    def priced() -> bool:
        for n, lane in enumerate(lanes_):
            since = (record.get("remade") or {}).get(lane.name)
            _price(root_top, lane.name, lane.units, price,
                   (record.get("agents") or {}).get(lane.name),
                   since is not None and not _repair_was_run(
                       root_top, Path(record["paths"][n]), lane.units, since))
        return True

    run = {"commit": commit, "rebase": rebase, "fast-forward": fast_forward,
           "remove": lambda: _remove_all(root_top, lanes_), "self-check": self_check,
           "price": priced}
    for step in LAND_STEPS:
        if step in record["completed"]:
            continue
        gone = [record["paths"][n] for n, lane in enumerate(lanes_) if lane.top is None]
        if step in _IN_WORKTREE and gone:
            raise LandError(outside_text.own(
                    "the landing's {step} step works in {value}, which is gone, so nothing was "
                    "resumed",
                    step=step,
                    value=', '.join(gone)), 2)
        try:
            done = run[step]()
        except LandError:
            _save(root_top, record)
            raise
        if done:
            record["completed"].append(step)
        else:
            failed += 1
        _save(root_top, record)
    return 1 if failed else 0


#: The config files markdownlint-cli reads from the folder it runs in, in its own order.
MARKDOWNLINT_CONFIGS = (".markdownlint.jsonc", ".markdownlint.json", ".markdownlint.yaml",
                        ".markdownlint.yml", ".markdownlintrc")


def _markdownlint(root_top: Path, top: Path) -> str | None:
    """The markdownlint a commit in `top` reaches: the worktree's own `node_modules`, the root
    checkout's (a worktree carries none of its own), then the PATH."""
    for base in (top, root_top):
        found = base / "node_modules" / ".bin" / "markdownlint"
        if found.is_file() and os.access(found, os.X_OK):
            return str(found)
    return shutil.which("markdownlint")


def _tracked_markdownlint_configs(top: Path) -> list[str]:
    """The markdownlint configs the worktree `top` tracks, as paths relative to it."""
    listed = _git(top, "ls-files", "-z", "--", *(f"*{n}" for n in MARKDOWNLINT_CONFIGS)).stdout
    return [r for r in listed.split("\0") if r and Path(r).name in MARKDOWNLINT_CONFIGS]


def _markdownlint_config(top: Path, rel: str, tracked: list[str] | None = None) -> Path | None:
    """The markdownlint config nearest above `rel` in the worktree `top`, or None when none
    governs it, so a project that lints no markdown has none linted here. markdownlint's glob
    never enters a dot-directory, so a hook lints one by naming its pages under a config it
    holds: a page in a dot-directory with no config of its own above it there takes the one
    config that dot-directory tracks, so `.claude/agents/` pages lint under the skill's
    `.claude/skills/sdlc-studio/.markdownlint.json` as the commit hook's payload lane does."""
    parts = Path(rel).parts
    dot = parts[0] if len(parts) > 1 and parts[0].startswith(".") else None
    inside = [t for t in tracked or [] if dot is not None and Path(t).parts[0] == dot]
    folder = (top / rel).parent
    while True:
        if folder == top and len(inside) == 1:
            return top / inside[0]
        for name in MARKDOWNLINT_CONFIGS:
            if (folder / name).is_file():
                return folder / name
        if folder == top or folder == folder.parent:
            return None
        folder = folder.parent


def _refuse_markdown(root_top: Path, lanes_: list[_Lane]) -> None:
    """Each worktree's staged markdown linted before anything moves, each file under its nearest
    config, so a hand-in the commit's markdown lane would refuse is refused here, naming the
    file and the rule, with exit 2. A linter past GIT_TIMEOUT is stopped, what it started with
    it, and refused the same way. A linter that cannot be found is said, and lands nothing
    less: the commit's own hooks still run."""
    for lane in lanes_:
        staged = _git(lane.top, "diff", "--cached", "--name-only", "-z", "--diff-filter=ACMR",
                      "--", "*.md").stdout.split("\0")
        groups: dict[Path, list[str]] = {}
        tracked = _tracked_markdownlint_configs(lane.top)
        for rel in (r for r in staged if r):
            if (config := _markdownlint_config(lane.top, rel, tracked)) is not None:
                groups.setdefault(config, []).append(rel)
        if not groups:
            continue
        lint = _markdownlint(root_top, lane.top)
        if lint is None:
            _tell(
                "WARNING markdownlint was not found, so the staged markdown in {top} was not "
                "linted before the commit: {value}",
                top=lane.top,
                value=outside_text.inline(', '.join(r for rels in groups.values() for r in rels)),
                err=True)
            continue
        failed = []
        for config, rels in groups.items():
            # bounded as every landing step is: past the bound the linter's whole process group
            # is stopped and the landing refused, before anything moved
            try:
                res = _bounded([lint, "--config", str(config), *rels], GIT_TIMEOUT,
                               cwd=str(lane.top), stdout=subprocess.PIPE,
                               stderr=subprocess.PIPE)
            except subprocess.TimeoutExpired:
                raise LandError(outside_text.own(
                        "markdownlint ran past {git_timeout}s over the staged markdown in {top} "
                        "and was stopped. Nothing was committed: re-run lane land, or lint the "
                        "pages by hand.",
                        git_timeout=outside_text.trusted(GIT_TIMEOUT, "word"),
                        top=lane.top), 2) from None
            if res.returncode:
                failed.append(_block(res.stdout + res.stderr))
        if failed:
            raise LandError(outside_text.own(
                    "the staged markdown in {top} fails markdownlint, which the commit's "
                    "markdown lane would refuse. Nothing was committed:\n{value}",
                    top=lane.top,
                    value="\n".join(failed)), 2)


def _land(root: Path, worktrees: list[Path], units: list[str], author: str | None,
          price=None, question=None, agent: str | None = None) -> int:
    lanes_ = _preflight(root, worktrees, units, question)
    root_top = _top(root, "the root")
    _refuse_markdown(root_top, lanes_)
    for line in (line for lane in lanes_ for line in lane.agreed):
        _say(line)
    _keep_hand_ins(root_top, lanes_)
    names = [lane.name for lane in lanes_]
    # read before this landing's record is saved over the one it asks
    remade = {lane.name: at for lane in lanes_
              if (at := _remade(root_top, lane.name, lane.top, lane.units)) is not None}
    record = {"worktrees": names, "paths": [str(lane.top) for lane in lanes_], "units": units,
              "branches": [lane.branch for lane in lanes_],
              "owners": {unit: lane.name for lane in lanes_ for unit in lane.units},
              "author": author, "commit": None, "briefed": [], "completed": ["hand-in"],
              **({"agents": {names[0]: agent}} if agent else {}),
              **({"remade": remade} if remade else {}),
              "landing": f"the landing of {', '.join(names)} begun "
                         f"{datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')}"}
    _save(root_top, record)
    # an earlier round's brief is not this landing's: lane accept would record a verdict on it
    for unit in units:
        _unbrief(root_top, unit, f"{record['landing']} wrote no brief: it stopped before it "
                                 f"briefed {unit}")
    return _steps(root_top, lanes_, record, author, price)


def _resume(root: Path, worktrees: list[Path], units: list[str], author: str | None,
            price=None, agent: str | None = None) -> int:
    """Resume the stopped landing of `worktrees` from the step its land record names: the
    hand-in it kept is read, never emptied or copied again, a unit it briefed keeps its brief,
    and a worktree a finished removal step took away is not looked for."""
    root_top = _top(root, "the root")
    target = _branch(root_top, "the root")
    names = [_top(path, "the worktree").name if path.is_dir() else path.name
             for path in worktrees]
    where = _record_file(root_top, names[0])
    record = _read_record(where)
    none = f"there is no stopped landing of {', '.join(names)} to resume"
    if record is None:
        raise LandError(outside_text.own(
                "{none}: no land record at {value}",
                none=none,
                value=where.relative_to(root_top)), 2)
    if all(step in record["completed"] for step in LAND_STEPS):
        raise LandError(outside_text.own(
                "{none}: its landing completed, at {value}",
                none=none,
                value=record.get('commit')), 2)
    # a record written before `land` spelled each unit as its artefact does keeps the spelling it
    # was given; it is read as the artefact's, so what the resume writes is named for it
    record["units"] = [sdlc_md.display_id(root_top, u) for u in record.get("units") or []]
    record["owners"] = {sdlc_md.display_id(root_top, u): owner
                        for u, owner in (record.get("owners") or {}).items()}
    record["briefed"] = [sdlc_md.display_id(root_top, u) for u in record.get("briefed") or []]
    if record.get("worktrees") != names or \
            sorted(sdlc_md.norm_id(u) for u in record["units"]) != \
            sorted(sdlc_md.norm_id(u) for u in units):
        raise LandError(outside_text.own(
                "the landing stopped at {value} was of {value2} for {value3}: resume it as it "
                "was begun",
                value=where.relative_to(root_top),
                value2=', '.join(record.get('worktrees') or []),
                value3=', '.join(record.get('units') or [])), 2)
    if agent:
        record["agents"] = {names[0]: agent}
    lanes_ = []
    for name, path in zip(names, worktrees):
        lane = _Lane(name, root_top / LANDED / name, target,
                     units=[u for u in record["units"] if record["owners"].get(u) == name])
        if path.is_dir():
            _, lane.top, lane.branch, _ = _resolve(root_top, path)
        lanes_.append(lane)
    _tell(
        "resuming the landing of {value} from its {stopped_at} step; already done: {value2}",
        value=', '.join(names),
        stopped_at=record['stopped_at'],
        value2=', '.join(record['completed']) or outside_text.own("nothing"))
    return _steps(root_top, lanes_, record, author or record.get("author"), price)


def land(root: Path | str, worktrees: list[Path | str] | Path | str | None, units: list[str],
         author: str | None = None, price=None, resume: bool = False, question=None,
         agent: str | None = None) -> int:
    """Land the lanes of one or several builders' worktrees as one commit, or with `resume`
    the landing of them that stopped; the exit status, with every step and refusal printed.
    `price` records each unit's priced return from the transcript of the agent that did the
    work (`_price`): `agent`, the id of the one working in the one worktree named, else the id
    in an `agent-<id>` worktree's name. `question` is `sprint.lane_question_path`: a unit whose worktree holds its
    question file is refused until answered (US1460)."""
    units = [sdlc_md.display_id(root, u.strip()) for u in units or [] if u and u.strip()]
    named = [worktrees] if isinstance(worktrees, (str, Path)) else list(worktrees or [])
    named = [Path(path) for path in named if str(path).strip()]
    try:
        if not named:
            raise LandError(outside_text.own("name the builder's worktree with --worktree"), 2)
        if not units:
            raise LandError(outside_text.own(
                    "name the lane's units with --units: each one's self-check is recorded and "
                    "its brief written, so none is assumed"), 2)
        agent = (agent or "").strip().removeprefix("agent-") or None
        if agent and len(named) > 1:
            raise LandError(outside_text.own(
                    "--agent names the one agent working in one worktree: land this worktree on "
                    "its own to name it"), 2)
        if agent and not re.fullmatch(r"[A-Za-z0-9_-]+", agent):
            raise LandError(outside_text.own(
                    "--agent {agent} is not an agent id (letters, digits, `_` and `-`)",
                    agent=repr(agent)), 2)
        if resume:
            return _resume(Path(root), named, units, author, price, agent)
        return _land(Path(root), named, units, author, price, question, agent)
    except LandError as exc:
        outside_text.refused(
            "sprint lane land",
            "sprint lane land: {exc}",
            exc=exc,
            to=sys.stderr)
        return exc.code


def _script(root: Path, script: str, *args: str,
            timeout: int = COMMIT_TIMEOUT) -> subprocess.CompletedProcess:
    """A sibling script through its own entry point, the command an operator would run by hand.
    A run past `timeout` is a LandError: what it did by then is unknown, so nothing follows. Past
    it the script's whole process group, what it started included, is stopped first (`_bounded`)."""
    try:
        return _bounded([sys.executable, str(SCRIPTS / script), *args, "--root", str(root)],
                        timeout, cwd=str(root), stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    except subprocess.TimeoutExpired:
        raise LandError(outside_text.own(
                "`{script} {value}` ran past {timeout}s and was stopped, so nothing after it ran",
                script=script,
                value=' '.join(args[:2]),
                timeout=timeout)) from None


def criteria_bound(root: Path | str, unit: str, timeout: float) -> float:
    """The outer limit of a command that runs `unit`'s criteria once, each Verify line under
    `timeout` seconds (US1378): every line's `timeout`, then `COMMIT_TIMEOUT` for the rest, so
    no line is stopped from outside before its own limit."""
    import verify_ac  # noqa: PLC0415 - sibling; the one reader of the Verify lines
    found = sdlc_md.find_by_id(Path(root), unit)
    text = (sdlc_md.read_text_safe(Path(found[0])) or "") if found else ""
    lines = sum(len(b.verifiers) for b in verify_ac.criteria_blocks(text) if b.verifier)
    return COMMIT_TIMEOUT + timeout * max(1, lines)


def recorded_verdict(root: Path | str, unit: str, verdict: Path, reviewer: str) -> dict | None:
    """The row of `unit`'s current delivery that records the verdict file `verdict`, the latest
    such, or None (US1378). A row bound to an issued file records it when its `Source` carries
    the hash of the file's bytes. A transcribed row records it when it holds the same verdict
    and the same findings and is `reviewer`'s identity."""
    import critic  # noqa: PLC0415 - sibling; it owns the ledger
    try:
        data = Path(verdict).read_bytes()
        said, issues = critic.parse_verdict_block(data.decode("utf-8"), strict=False)
    except (OSError, ValueError):
        return None
    digest = critic.source_cell(verdict, data).split()[0]
    try:  # the findings as the ledger's writer would store them, as `recorded_reject` reads them
        want = _cell_findings(critic._clean(critic._code_urls(issues)))  # noqa: SLF001
    except ValueError:      # a value the writer refuses is in no transcribed row
        want = None
    for row in reversed(critic.delivery_rounds(root, unit)):
        if bound := critic._source_tokens(row):  # noqa: SLF001
            if bound[0] == digest:
                return row
        elif (str(row.get("verdict") or "").upper() == said.upper()
              and critic.same_identity(row.get("reviewer") or "", reviewer)
              and _cell_findings(row.get("issues") or "") == want):
            return row
    return None


def _cell_findings(cell: str) -> tuple[list[str], list[str]]:
    """A ledger ISSUES cell's findings, and those of them marked `BLOCKING:`, as the ledger
    reads them back."""
    import critic  # noqa: PLC0415 - sibling; it owns the ledger
    items = critic.split_items(critic._unescape_outside_spans(cell))  # noqa: SLF001
    marked = [key for item in items if critic._BLOCKING_MARK.match(item)  # noqa: SLF001
              for key in critic._finding_keys(item)]  # noqa: SLF001
    return critic._finding_keys(cell), marked  # noqa: SLF001


def blocking_in(row: dict) -> list[str]:
    """The findings a ledger row marks `BLOCKING:`, each as the row holds it."""
    import critic  # noqa: PLC0415 - sibling
    return [item.strip() for item in critic.split_items(row.get("issues") or "")
            if critic._BLOCKING_MARK.match(item)]  # noqa: SLF001


def recorded_reject(root: Path | str, unit: str, verdict: Path | None, rnd: int) -> dict | None:
    """The REJECT the ledger already holds for round `rnd` of `unit`'s delivery, its latest, that
    stands for the reviewer's `verdict` file, or None.

    With a file: a row, whoever recorded it, whose findings and blocking findings are those of
    the cell `critic.py record` would write from the file, made by the ledger's own writer. So a
    finding the file holds and the row does not is never taken as recorded. With no file: the
    REJECT of the qa seat, the seat a drive review awaits, where it is that seat's latest row."""
    import critic  # noqa: PLC0415 - sibling; it owns the ledger
    from lib import run_state  # noqa: PLC0415 - the run's review base
    state = run_state.read(root) or {}
    # Counted from the run's REVIEW_BASE, as drive counted when it issued the review, whether or
    # not a carry has since taken the unit out of the batch: outside the batch the ledger counts
    # earlier runs' rows too. With no base this run has reviewed nothing, so no row is its own.
    if critic._review_base(state, sdlc_md.norm_id(unit)) is None:  # noqa: SLF001
        return None
    rows = critic.delivery_rounds(root, unit, state)
    if critic.rounds_spent(rows) != rnd:
        return None
    here = [r for r in rows if r["round"] == rnd
            and str(r.get("verdict") or "").upper() == critic.REJECT]
    if verdict is None:
        latest = next((r for r in reversed(rows)
                       if critic.verdict_seat(root, r.get("reviewer") or "") == "qa"), None)
        return latest if latest in here else None
    try:
        said, issues = critic.parse_verdict_block(Path(verdict).read_text(encoding="utf-8"))
        cell = critic._clean(critic._code_urls(issues))  # noqa: SLF001
    except (OSError, ValueError):
        return None
    if said != critic.REJECT:
        return None
    want = _cell_findings(cell)
    return next((r for r in reversed(here)
                 if _cell_findings(r.get("issues") or "") == want), None)


def _resumable(root: Path, unit: str, verdict: Path, reviewer: str, fp: str,
               tier: str) -> dict | None:
    """The recorded APPROVE this accept goes on from, or None when it is to be recorded: the row
    of this verdict (`recorded_verdict`), while no seat's REJECT stands after it and the
    Affects and criteria are those its brief was cut over (`critic.brief_changed`)."""
    import critic  # noqa: PLC0415 - sibling
    row = recorded_verdict(root, unit, verdict, reviewer)
    if not row or str(row.get("verdict") or "").upper() != critic.APPROVE:
        return None
    if not critic._source_tokens(row) and (  # noqa: SLF001 - transcribed: the same review only
            (row.get("brief"), str(row.get("tier") or "").split(" ")[0]) != (fp, tier)):
        return None
    if any(str(r.get("verdict") or "").upper() == critic.REJECT
           for r in _latest_by_seat(root, unit).values()):
        return None
    # one recorded before a REJECT answers an earlier round, though that seat has since approved
    rows = critic.delivery_rounds(root, unit)
    if any(str(r.get("verdict") or "").upper() == critic.REJECT
           for r in rows[rows.index(row) + 1:]):
        return None
    return None if critic.brief_changed(root, unit, fp, verdict) else row


def _brief_of(root: Path, unit: str, verdict: Path | None = None,
              said: str = "") -> tuple[str, str]:
    """The fingerprint and tier of the brief the verdict `said` (read from `verdict`) answers:
    by default the QA brief `lane land` wrote for `unit`, whose fingerprint is hashed from the
    saved text (less the reviewer line a repair's brief opens with) as `critic.py record
    --brief-file` hashes a first-round brief, and whose tier is
    the one `critic.py brief` noted beside that fingerprint when it printed the brief. A verdict
    opening with a `BRIEF:` line names the file a `critic.py brief` issued; the note of the brief
    that issued it for `unit` gives the fingerprint and tier instead, a second seat's
    (`--seat engineering`) or a rejoinder's (`--rejoinder`), since that brief, not the saved one,
    is what the reviewer read, and a header no note of the unit's names is refused. Without the
    header, a `verdict` at the path a rejoinder brief issued is matched by its path. A brief
    noted before the landing that saved the brief, whose note is the one that issued the file
    the saved brief names, may answer an earlier round, so it is refused; a brief noted at or
    after it, a re-brief of the same scope among them, answers this round. A saved brief that
    names no file, as one saved before verdict files does, is dated by the last note of its
    fingerprint, as it was then, so a re-brief of its scope is taken for its landing. One that
    names a file no note records cannot be dated, so a verdict its header or a rejoinder's path
    ties to a noted brief is refused, naming the brief to save again. Under
    `review.author_self_check: block` a verdict on a unit with no
    current self-check (`critic.self_check_gap`) is refused, except a REJECT, which moves nothing
    and goes to the record with a warning; under `report` that is a warning; `off` asks nothing."""
    import critic  # noqa: PLC0415 - sibling; only accept needs it
    rel = BRIEFS / f"{unit}-qa.txt"
    try:
        saved = (root / rel).read_text(encoding="utf-8")
        fp = saved_brief_fingerprint(saved)
    except OSError:
        try:
            why = (root / BRIEFS / NO_BRIEF.format(unit=unit)).read_text(encoding="utf-8")
        except OSError:
            why = ""
        if why.strip():
            why = why.strip() + ("\n" if why.rstrip().endswith("```") else ". ")
            raise LandError(outside_text.own(
                    "no QA brief at {rel}: {why}A verdict is recorded only against the brief of "
                    "the unit's latest landing, so nothing was recorded: land {unit} again with "
                    "its self-check handed in, and that landing writes the brief",
                    rel=rel,
                    why=why,
                    unit=unit), 2) from None
        raise LandError(outside_text.own(
                "no QA brief at {rel}: `sprint lane land` writes it when it lands the unit, and "
                "the verdict is recorded against that brief",
                rel=rel), 2) from None
    # a commit that reaches main with no `lane land` of the unit leaves the brief in place and
    # its text unchanged, so the unit is asked whether a recorded self-check still covers its
    # Affects: the check `critic.py brief` applies, refusing only under `block`
    try:
        mode = critic.author_self_check_mode(root)
    except ValueError as exc:
        raise LandError(str(exc), 2) from None
    gap = critic.self_check_gap(root, unit) if mode != "off" else None
    # A REJECT moves nothing and holds the findings the repair answers, so `block` records it
    # with the stale self-check named; only a verdict that could move the unit is refused. The
    # verdict is read for its form only, so a REJECT whose BLOCKING the record would refuse is
    # still a REJECT here and reaches that refusal, which names the fix.
    try:
        said_verdict = critic.parse_verdict_block(said, strict=False)[0]
        rejecting = str(said_verdict or "").upper() == critic.REJECT
    except ValueError:      # no readable verdict: judged as one that could move the unit
        rejecting = False
    if gap and mode == "block" and not rejecting:
        raise LandError(outside_text.own(
                "{gap}, so no self-check covers the diff {rel} would be the brief of, and "
                "nothing was recorded: land {unit} again with its self-check handed in, and that "
                "landing writes the brief (review.author_self_check: block)",
                gap=gap,
                rel=rel,
                unit=unit), 2)
    if gap:
        # printed before the record answers, so a REJECT is said to go to it, not to be recorded:
        # the record may still refuse its form
        _tell(
            "WARNING {unit}: {gap}, so no self-check covers the diff {rel} is the brief of{value}",
            unit=unit,
            gap=gap,
            rel=rel,
            value=outside_text.own("; a REJECT moves nothing, so it goes to `critic.py record` (review.author_self_check: block refuses an APPROVE)") if mode == "block" else outside_text.own(" (review.author_self_check: {mode}; `block` records a REJECT too and refuses an APPROVE)", mode=mode) if rejecting else outside_text.own(" (review.author_self_check: {mode}; `block` refuses the verdict)", mode=mode),
            err=True)
    uid, tier = sdlc_md.norm_id(unit), None
    try:
        notes = (root / critic.BRIEF_NOTES_REL).read_text(encoding="utf-8", errors="replace")
    except OSError:
        notes = ""
    # the brief text repeats from round to round, and a re-brief of the scope notes the same
    # fingerprint, so the landing that saved the brief is told by the file it issued, which the
    # saved brief names last; a brief noted before that note is refused. A saved brief naming
    # no file is dated by the last note of its fingerprint instead
    stem = critic._header_lines(said.replace("\r\n", "\n")).get("BRIEF")  # noqa: SLF001
    saved_stem = (re.findall(r"^BRIEF: (\S+)[ \t]*$", saved, re.M) or [None])[-1]
    landed_at, issued = None, None
    for n, line in enumerate(notes.splitlines()):
        try:
            row = json.loads(line)
        except ValueError:
            continue
        if not isinstance(row, dict) or row.get("unit") != uid:
            continue
        if row.get("fp") == fp:
            tier = row.get("tier") or tier
            if saved_stem is None:
                landed_at = n
        if verdict is None or not row.get("verdict_file"):
            continue
        if Path(str(row["verdict_file"])).stem == saved_stem:
            landed_at = n
        if stem:
            if Path(str(row["verdict_file"])).stem == stem:
                issued = (n, row)
        elif row.get("rejoinder") and Path(str(row["verdict_file"])).resolve() == verdict:
            issued = (n, row)
    if not fp or not tier:
        raise LandError(outside_text.own(
                "{rel} hashes to fingerprint {value}, and no note in {brief_notes_rel} records "
                "the review tier of a brief with that fingerprint, so the verdict would be "
                "recorded at no known depth. Re-run `critic.py brief --unit {unit} --seat "
                "{value2}` and save it there",
                rel=rel,
                value=fp or outside_text.own("NONE"),
                brief_notes_rel=outside_text.trusted(critic.BRIEF_NOTES_REL, "word"),
                unit=unit,
                value2=critic.repair_seat(root, unit)[0] or outside_text.own("qa")), 2)
    if stem and issued is None:
        raise LandError(outside_text.own(
                "{verdict} opens with BRIEF: {stem}, which names no brief noted for {uid} in "
                "{brief_notes_rel}, so the brief its reviewer answered is not known and nothing "
                "was recorded: record the verdict file a `critic.py brief --unit {unit}` issued",
                verdict=verdict,
                stem=stem,
                uid=uid,
                brief_notes_rel=outside_text.trusted(critic.BRIEF_NOTES_REL, "word"),
                unit=unit), 2)
    if issued is None:
        return fp, tier
    n, row = issued
    kind = "rejoinder brief" if row.get("rejoinder") else "brief"
    again = (f"brief the seat again with `critic.py brief --unit {unit} --seat "
             f"{row.get('seat') or 'qa'}{' --rejoinder' if row.get('rejoinder') else ''}` and "
             f"record the file that brief names")
    if landed_at is None:
        raise LandError(outside_text.own(
                "{rel} names the brief file {saved_stem}, which no note in {brief_notes_rel} "
                "records, so the landing that saved it cannot be placed before or after the "
                "brief that issued {verdict} and nothing was recorded: run `critic.py brief "
                "--unit {unit} --seat {value}` and save its output at {rel}, then {again}",
                rel=rel,
                saved_stem=saved_stem,
                brief_notes_rel=outside_text.trusted(critic.BRIEF_NOTES_REL, "word"),
                verdict=verdict,
                unit=unit,
                value=critic.repair_seat(root, unit)[0] or outside_text.own("qa"),
                again=again), 2)
    if n < landed_at:
        anchor = (f"the landing that saved {rel} (fingerprint {fp})" if saved_stem else
                  f"the last brief noted with {rel}'s fingerprint {fp}, taken as its landing "
                  f"since it names no file it issued")
        raise LandError(outside_text.own(
                "{verdict} was issued by a {kind} written before {anchor}, so it may answer an "
                "earlier round and nothing was recorded: {again}",
                verdict=verdict,
                kind=kind,
                anchor=anchor,
                again=again), 2)
    if not row.get("fp") or not row.get("tier"):
        raise LandError(outside_text.own(
                "the note in {brief_notes_rel} that issued {verdict} records no fingerprint or "
                "no tier, so nothing was recorded: {again}",
                brief_notes_rel=outside_text.trusted(critic.BRIEF_NOTES_REL, "word"),
                verdict=verdict,
                again=again), 2)
    return row["fp"], row["tier"]


def _blocking(verdict_text: str) -> list[str]:
    """The findings the verdict's BLOCKING section names, as `critic.py record` folds them."""
    import critic  # noqa: PLC0415 - sibling; only accept needs it
    try:
        _, issues = critic.parse_verdict_block(verdict_text)
    except ValueError:
        return []
    return [item.strip() for item in critic.split_items(issues)
            if re.match(r"\s*BLOCKING\s*:", item, re.I)]


def _return_argv(unit: str, target: str, rnd: str, timeout: int,
                 passthrough: list[str]) -> list[str]:
    """The `sprint.py` argv of the `lane return` an APPROVE's `lane accept` finishes with, the
    flags it was given included; the refusal of the move names the same one."""
    return ["lane", "return", "--units", unit, "--claimed",
            f"{target} on an independent APPROVE (round {rnd})", "--timeout", str(timeout),
            *passthrough]


def _accept(root: Path, unit: str, verdict: Path, reviewer: str, author: str | None,
            terminal: dict[str, str], timeout: int, passthrough: list[str],
            reviewer_model: str | None = None) -> int:
    import critic  # noqa: PLC0415 - sibling; only accept needs it
    found = sdlc_md.find_by_id(root, unit)
    if not found:
        raise LandError(outside_text.own("no artefact with id {unit}", unit=unit), 2)
    target = terminal.get(found[1])
    if not target:
        raise LandError(outside_text.own(
                "{unit} is a {value}: lane accept moves only a {value2}",
                unit=unit,
                value=found[1],
                value2=' or a '.join(sorted(terminal))), 2)
    # the brief and its note are named for the artefact's own spelling of the id, as the landing
    # that wrote them named them
    unit = sdlc_md.display_id(root, unit)
    try:
        said = verdict.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        raise LandError(outside_text.own("the verdict file cannot be read: {exc}", exc=exc), 2) from None
    fp, tier = _brief_of(root, unit, verdict, said)
    if done := _resumable(root, unit, verdict, reviewer, fp, tier):
        rnd = str(done["round"])
        _tell("{unit}: APPROVE recorded, round {rnd}, already, so nothing is recorded again",
              unit=unit, rnd=rnd)
        return _after_approve(root, unit, verdict, reviewer, rnd, fp, tier, target, timeout,
                              passthrough)
    if not author:
        # the author lane land recorded the unit's self-check under, the latest one
        uid = sdlc_md.norm_id(unit)
        author = next((row["author"] for row in reversed(critic.read_self_checks(root))
                       if sdlc_md.norm_id(row["unit"]) == uid
                       and row["author"].strip() not in ("", "-")), None)
    if not author:
        raise LandError(outside_text.own(
                "name --author: {unit} has no recorded self-check to name its author, and a "
                "verdict is recorded against the author it reviews",
                unit=unit), 2)
    models = []
    try:
        settings = critic._family_settings(root)
    except ValueError as exc:  # a misspelt family setting: reported as `critic.py record` reports it
        raise LandError(outside_text.own("{exc}\n{unit} was not moved", exc=exc, unit=unit), 2) from exc
    if settings != ("any", "off") and (
            built := builder_of(root, unit)[1]) and critic.model_family.ID_RE.fullmatch(built):
        # the builder's own record names its model, so a family setting can compare it
        models = ["--author-model", built]
    if reviewer_model:
        models += ["--reviewer-model", reviewer_model]
    rec = _script(root, "critic.py", "record", "--unit", unit, "--from-verdict", str(verdict),
                  "--reviewer", reviewer, "--author", author, "--brief", fp, "--tier", tier, *models, timeout=CRITIC_TIMEOUT)
    if rec.returncode:
        raise LandError(outside_text.own(
                "`critic.py record` exited {returncode}, so {unit} was not moved:\n{value}{value2}",
                returncode=rec.returncode,
                unit=unit,
                value=_block(rec.stderr + rec.stdout),
                value2=outside_text.own("\nrecord the verdict by hand with `critic.py record --author-model <id> --reviewer-model <id>`") if "--author-model" in rec.stderr else ""),
                        rec.returncode)
    row = re.search(r"^recorded \S+ (APPROVE|REJECT) \[delivery\](?: round (\d+))?",
                    rec.stdout, re.M)
    if not row:
        raise LandError(outside_text.own(
                "`critic.py record` printed no recorded row, so {unit} was not moved:\n{value}",
                unit=unit,
                value=_block(rec.stdout)))
    rnd = row.group(2) or "UNKNOWN"
    # A verdict can be recorded with a caveat (taken against an earlier scope, say). Nothing
    # later reads record's output, so every warning it printed is passed on here.
    for line in (rec.stderr + rec.stdout).splitlines():
        if re.search(r"(?i)\bwarn", line):
            _tell("  critic.py record: {value}", value=line.strip(), err=True)
    if row.group(1) == critic.REJECT:
        _tell("{unit}: REJECT recorded, round {rnd}; nothing was moved", unit=unit, rnd=rnd)
        found = _blocking(said)
        _tell(
            "{value}",
            value=outside_text.block("\n".join(f"  {item}" for item in found)) if found else outside_text.own("  no finding is marked BLOCKING"))
        carried = re.search(re.escape(critic.CARRIED_REASON) + r": (\S+)", rec.stdout)
        if carried:
            _tell(
                "  {unit} {carried_reason}: {value} carries it",
                unit=unit,
                carried_reason=outside_text.trusted(critic.CARRIED_REASON, "word"),
                value=carried.group(1))
        return 1
    _tell("{unit}: APPROVE recorded, round {rnd}, against brief {fp} at the {tier} tier",
          unit=unit, rnd=rnd, fp=fp, tier=trusted(tier, "word"))
    return _after_approve(root, unit, verdict, reviewer, rnd, fp, tier, target, timeout,
                          passthrough)


#: What `critic.second_seat_owed` says in the tool's own words. Anything else it adds is quoted
#: from the record.
_OWED = re.compile(r"only the (?:engineering|product|qa|no)(?: and (?:engineering|product|qa))? seat "
                   r"has approved|the (?:engineering|product|qa)(?:, (?:engineering|product|qa))* "
                   r"seat's REJECT stands")


def _after_approve(root: Path, unit: str, verdict: Path, reviewer: str, rnd: str, fp: str,
                   tier: str, target: str, timeout: int, passthrough: list[str]) -> int:
    """What follows a recorded APPROVE: the holds, then the criteria, the move and the return."""
    import critic  # noqa: PLC0415 - sibling; only accept needs it
    owed = critic.second_seat_owed(root, unit)
    if owed:
        # A high-risk unit takes two independent seats: hold this APPROVE so the second seat's
        # verdict shares its round, and move nothing until that seat approves too.
        try:
            critic.hold_for_second_seat(root, unit)
        except (OSError, ValueError) as exc:
            _tell(
                "  WARNING the APPROVE could not be held for the second seat ({exc}), so that "
                "seat's verdict takes a round of its own",
                exc=exc,
                err=True)
        # held at the cap, the second seat's REJECT is that round's and the cap's rules hold it
        cap = critic.review_ceiling(root)
        rejected = (f"its REJECT shares round {rnd}, the review cap of {cap}, so it opens no "
                    f"repair: the unit is carried, or a further round takes a ruling"
                    if rnd.isdigit() and int(rnd) >= cap else
                    f"its REJECT shares round {rnd} and opens the repair")
        if "review.cross_family: block" in owed:
            _tell("{unit}: NOT moved to {target}: its risk class is high and review.cross_family "
                  "is block, so a blocked APPROVE is no independent seat", unit=unit, target=trusted(target, "word"))
            _say(f"  ({owed})")
            return 1
        _tell("{unit}: NOT moved to {target}: its risk class is high, so it takes two "
              "independent seats and a second seat is owed ({owed}). Its APPROVE, accepted here, moves "
              "the unit; {rejected}", unit=unit, target=trusted(target, "word"),
              owed=trusted(owed, "word") if _OWED.fullmatch(owed) else owed,
              rejected=trusted(rejected, "text"))
        return 1
    import conformance  # noqa: PLC0415 - sibling; imports critic, so it is read late
    if conformance.depth_owed(root, unit):
        # The APPROVE is recorded, but conformance counts it for no review at the depth this
        # unit's band demands, so moving the unit would only fail every later commit's gate.
        try:
            critic.hold_for_depth(root, unit)
        except (OSError, ValueError) as exc:
            _tell(
                "  WARNING the APPROVE could not be held for depth ({exc}), so the full review "
                "takes a round of its own",
                exc=exc,
                err=True)
        _tell("{unit}: NOT moved to {target}: its APPROVE was taken at the {tier} tier and "
              "conformance demands the full tier for this unit. Run the full-tier brief, "
              "`critic.py brief --unit {unit} --seat <seat> --tier full`, and accept its "
              "verdict here: that review shares round {rnd} and is not refused by the review cap",
              unit=unit, target=trusted(target, "word"), tier=trusted(tier, "word"), rnd=rnd)
        return 1
    gaps = gaps_owed(root, unit)
    if gaps and gap_hold_on(root):
        # US1355, opted into: the builder fixes a [gap] inside the unit, so the APPROVE holds it
        # until a commit naming it lands; `close_gaps` then moves it with no further review round
        return _hold_gaps(root, unit, target, gaps, passthrough)
    if gaps:
        # US1363 (D0670), the default: the gaps are listed as owed and the unit moves on its
        # passing criteria, with no `Gap hold` field written
        _tell(
            "{unit}: {count} [gap] finding(s) owed, recorded on its APPROVE and not held "
            "(review.gap_hold is off):",
            unit=unit,
            count=len(gaps))
        _say(outside_text.block("\n".join(f"  [gap] {gap}" for gap in gaps)))
        _say_gap_route(root, unit)
    ran = _script(root, "verify_ac.py", "run", "--id", unit, "--timeout", str(timeout),
                  timeout=criteria_bound(root, unit, timeout))
    if ran.returncode:
        _tell("{unit}: NOT moved to {target}: `verify_ac.py run` exited {code}, so a criterion "
              "is not green:", unit=unit, target=trusted(target, "word"), code=ran.returncode, err=True)
        _say(_block(ran.stdout + ran.stderr), err=True)
        return 1
    _mark_manual(root, unit, verdict, reviewer, rnd, fp)
    return _move_and_return(root, unit, target, rnd, timeout, passthrough,
                            move=not at_terminal(root, unit))


def _mark_manual(root: Path, unit: str, verdict: Path, reviewer: str, rnd: str,
                 fp: str) -> None:
    """Write `Verified: yes` on each manual criterion of `unit` that carries no `Verified:` line,
    naming the APPROVE just recorded and its date (US1384). A line already there is left as
    written. Nothing is marked unless the unit's Affects are byte for byte what the brief `fp`
    was cut over, and its criteria those briefed (`critic.brief_changed`); the reason is said.
    A brief that noted no criteria marks, and says it cannot tell."""
    import critic  # noqa: PLC0415 - sibling; the brief's noted digest
    import verify_ac  # noqa: PLC0415 - sibling; the one reader and writer of these lines
    path = Path(sdlc_md.find_by_id(root, unit)[0])
    text = sdlc_md.read_text_safe(path) or ""
    owed = [b for b in verify_ac.criteria_blocks(text)
            if b.verified_state is None and b.verifier and verify_ac._is_manual(b.verifier)]  # noqa: SLF001
    if not owed:
        return
    ids = ", ".join(b.ac_id for b in owed)
    if older := critic.brief_changed(root, unit, fp, verdict):
        _tell(
            "  {unit}: manual criteria ({ids}) not marked, as the APPROVE is not shown to cover "
            "the diff as it stands: {older}",
            unit=unit,
            ids=ids,
            older=older)
        return
    if critic.criteria_unnoted(root, unit, fp, verdict):
        _tell(
            "  {unit}: whether its criteria are those briefed cannot be told ({ids}): that brief "
            "noted no digest of them",
            unit=unit,
            ids=ids)
    where = (verdict.relative_to(root).as_posix() if verdict.is_relative_to(root)
             else verdict.name)
    note = (f" - manual, on the APPROVE of {' '.join(reviewer.split())}, round {rnd}, "
            f"verdict {where}")
    today = f"**Verified:** yes ({sdlc_md.now_date()})"
    lines = verify_ac._lines_as_written(text)  # noqa: SLF001
    for block in sorted(owed, key=lambda b: b.heading_line, reverse=True):
        marked = verify_ac.update_verified(lines, block, "yes")
        first = next((n for n, (a, b) in enumerate(zip(marked, lines)) if a != b), len(lines))
        at = next(n for n in range(first, len(marked)) if today in marked[n])
        head, stamp, rest = marked[at].partition(today)
        marked[at] = head + stamp + note + rest
        lines = marked
    sdlc_md.atomic_write(path, verify_ac._joined(lines))  # noqa: SLF001
    _tell(
        "  {unit}: manual criteria ({ids}) marked Verified from the APPROVE",
        unit=unit,
        ids=ids)


def _move_and_return(root: Path, unit: str, target: str, rnd: str, timeout: int,
                     passthrough: list[str], move: bool = True) -> int:
    """Move a unit whose criteria are green to `target` (unless `move` is False, for one already
    there) and return its lane; the exit status. A refused move names the two commands that
    finish it by hand."""
    if move:
        moved = _script(root, "transition.py", "set", "--id", unit, "--status", target)
        if moved.returncode:
            _tell("{unit}: NOT moved to {target}: `transition.py set` exited {code}:", unit=unit,
                  target=trusted(target, "word"), code=moved.returncode, err=True)
            _say(_block(moved.stderr + moved.stdout), err=True)
            _tell("The verdict is recorded and the criteria are green: {finish}, as this command "
                  "would have", err=True, finish=trusted(
                      _finish_by_hand(unit, target, rnd, timeout, passthrough), "command"))
            return 1
        _tell("{unit}: moved to {target}", unit=unit, target=trusted(target, "word"))
    back = _script(root, "sprint.py", *_return_argv(unit, target, rnd, timeout, passthrough),
                   timeout=criteria_bound(root, unit, timeout))
    if back.stdout.strip():
        _say(outside_text.relayed(back.stdout.rstrip()))
    if back.stderr.strip():
        _say(outside_text.relayed(back.stderr.rstrip()), err=True)
    if back.returncode and re.search(rf"^{re.escape(unit)}: blocked \(claimed", back.stdout, re.M):
        _say_red_after_move(unit, target, back.stdout)
    return 1 if back.returncode else 0


def _say_red_after_move(unit: str, target: str, returned: str) -> None:
    """The line that ends an accept whose `lane return` found a criterion red after the move
    (US1416): the status holds, which criteria were red, and where that return recorded its
    run. The ids are read from the criterion lines the return fences: an output line it quotes
    opens with `|`, so it cannot be read as one."""
    red = ", ".join(re.findall(r"^\s*(AC\d[\w.]*): (?!passed\b|manual\b)[\w-]+ \(exit",
                               returned, re.M))
    _tell("{unit}: stays {target}: {red} went red after the move; the status holds and nothing "
          "is rolled back; the red run is recorded in sdlc-studio/.local/verify-report.json",
          unit=unit, target=trusted(target, "word"), red=trusted(red or "a criterion", "word"), err=True)


def accept(root: Path | str, unit: str | None, verdict: Path | str | None,
           reviewer: str | None, terminal: dict[str, str], author: str | None = None,
           timeout: int = 300, passthrough: list[str] | None = None,
           reviewer_model: str | None = None) -> int:
    """Record one unit's verdict and, on an APPROVE, verify, move and return it; the exit status.
    A high-risk unit's APPROVE that leaves it without a second seat's is held instead.
    `reviewer_model` is handed to the record, for a model no transcript names. `terminal` maps
    each type lane accept moves to its status; `passthrough` is the argv handed
    to `sprint.py lane return` as given."""
    try:
        for flag, value in (("--unit", unit), ("--verdict", verdict), ("--reviewer", reviewer)):
            if not value or not str(value).strip():
                raise LandError(outside_text.own(
                        "name {flag}: the verdict is recorded against the unit, from the "
                        "reviewer's returned block, under the reviewer's name",
                        flag=flag), 2)
        return _accept(Path(root).resolve(), str(unit).strip(), Path(verdict).resolve(),
                       str(reviewer).strip(), author, terminal, timeout, passthrough or [],
                       reviewer_model)
    except LandError as exc:
        outside_text.refused(
            "sprint lane accept",
            "sprint lane accept: {exc}",
            exc=exc,
            to=sys.stderr)
        return exc.code


# -- the gap hold (US1355) ------------------------------------------------------------------

#: The metadata field `lane accept` writes on a unit it holds for its [gap] findings:
#: `open since <sha>`, the root's HEAD at the hold, and `closed by <sha>`, the commit the close
#: moved it on. On the tracked artefact, so every clone holding the committed record reads it.
GAP_HOLD = "Gap hold"
GAP_OPEN, GAP_CLOSED = "open since", "closed by"
_GAP_VALUE = re.compile(r"^(open since|closed by) ([0-9a-f]{40})$")
_SHA = re.compile(r"[0-9a-f]{40}")
#: The `review.gap_hold` strings read as `off`, the default; YAML reads a bare `off` or `no` as
#: False and a bare `on` or `yes` as True.
_GAP_HOLD_OFF = ("", "off", "false", "no", "none")


def gap_hold_on(root: Path | str) -> bool:
    """Whether the project's `review.gap_hold` is `on`, which holds an APPROVE carrying a [gap]
    finding until a commit naming the unit lands (US1355). `off`, the default (D0670), moves the
    unit and lists its gaps as owed. Any other value reads as `on`, so a typo keeps the hold
    rather than dropping it silently."""
    raw = sdlc_md.project_override(root, "review.gap_hold", None)
    if raw is None or raw is False:
        return False
    return raw is True or str(raw).strip().lower() not in _GAP_HOLD_OFF


def _finish_by_hand(unit: str, target: str, rnd: str, timeout: int,
                    passthrough: list[str]) -> str:
    finish = _return_argv(unit, target, rnd, timeout, passthrough)
    return (f"once the move is possible, run `transition.py set --id {unit} --status {target}`, "
            f"then `sprint.py {shlex.join(finish)}` to clear its lane")


def gap_hold(root: Path | str, unit: str) -> tuple[str, str] | None:
    """`unit`'s `Gap hold` field as (`open since` or `closed by`, sha), or None when it has none
    or one of another shape."""
    found = sdlc_md.find_by_id(Path(root), unit)
    text = sdlc_md.read_text_safe(Path(found[0])) if found else ""
    m = _GAP_VALUE.match((sdlc_md.extract_field(text or "", GAP_HOLD) or "").strip())
    return (m.group(1), m.group(2)) if m else None


def at_terminal(root: Path | str, unit: str) -> bool:
    """Whether `unit`'s artefact is at a terminal status for its type."""
    found = sdlc_md.find_by_id(Path(root), unit)
    if not found:
        return False
    raw = sdlc_md.extract_field(sdlc_md.read_text_safe(Path(found[0])) or "", "Status") or ""
    status = sdlc_md.canonical_status(raw, sdlc_md.status_vocab(found[1], Path(root))) or raw.strip()
    return sdlc_md.is_terminal_status(found[1], status)


def _latest_by_seat(root: Path | str, unit: str) -> dict:
    """Each seat's latest verdict row in `unit`'s current delivery (`critic.delivery_rounds`),
    the reading `critic.second_seat_owed` makes."""
    import critic  # noqa: PLC0415 - sibling; it owns the ledger
    latest: dict = {}
    for row in critic.delivery_rounds(root, unit):
        latest[critic.verdict_seat(root, row.get("reviewer") or "")] = row
    return latest


def gaps_owed(root: Path | str, unit: str) -> list[str]:
    """The [gap] findings of each seat's latest verdict in `unit`'s current delivery, where that
    verdict is an APPROVE, as `critic.parse_findings` reads them. Other findings are not listed."""
    import critic  # noqa: PLC0415 - sibling; it owns the finding reader
    out: list[str] = []
    for row in _latest_by_seat(root, unit).values():
        if str(row.get("verdict") or "").upper() == critic.APPROVE:
            out += [f["text"] for f in critic.parse_findings(row.get("issues") or "")
                    if f.get("kind") == critic.KIND_GAP]
    return out


def gaps_unclosed(root: Path | str, unit: str) -> list[str]:
    """The [gap] findings `unit` still owes: none once its `Gap hold` reads `closed by`; those of
    `gaps_owed` while it reads `open since`, at any status and whatever `review.gap_hold` says,
    so a hand move does not carry them past the seal; with no field, none under the default
    `review.gap_hold: off`, whose gaps are listed as owed and hold nothing, and under `on` those
    of `gaps_owed` only short of its terminal status, so a unit moved before holds existed is
    not reopened."""
    hold = gap_hold(root, unit)
    if hold and hold[0] == GAP_CLOSED:
        return []
    if not hold and (at_terminal(root, unit) or not gap_hold_on(root)):
        return []
    return gaps_owed(root, unit)


def standing_reject(root: Path | str, unit: str) -> str:
    """Why a held unit may not move yet, or "": a seat whose latest verdict in the current
    delivery is a REJECT, or the reason `critic.second_seat_owed` gives."""
    import critic  # noqa: PLC0415 - sibling; it owns the ledger
    rejecting = sorted(seat for seat, row in _latest_by_seat(root, unit).items()
                       if str(row.get("verdict") or "").upper() == critic.REJECT)
    if rejecting:
        return f"the {', '.join(rejecting)} seat's REJECT stands"
    return critic.second_seat_owed(root, unit)


def gap_hold_said(text: str, unit: str) -> bool:
    """Whether `lane accept`'s output says it held `unit` for its [gap] findings."""
    return bool(re.search(rf"^{re.escape(unit)}: NOT moved to \S+: its APPROVE holds \d+ "
                          r"\[gap\] finding", text or "", re.M))


#: The route `lane accept` prints after a story's owed gaps (US1463), the rules the review brief's
#: GAP ROUTE section states.
GAP_ROUTE = ("Route for each gap: repair it in-round when it is inside the unit's criteria; "
             "otherwise leave it recorded on the APPROVE and do not file it; file a bug "
             "(`file_finding.py` with `--reach` and `--invariant`) only for a defect a user "
             "would hit")


def _say_gap_route(root: Path | str, unit: str) -> None:
    """Print `GAP_ROUTE` after a story's gap list; a bug's output is unchanged."""
    hit = sdlc_md.find_by_id(root, unit)
    if hit and hit[1] == "story":
        _tell("{route}", route=outside_text.own(GAP_ROUTE))


def _hold_gaps(root: Path, unit: str, target: str, gaps: list[str],
               passthrough: list[str]) -> int:
    """Write `open since <HEAD>` on the unit, list its gaps and the command that closes them."""
    head = _run_git(root, "rev-parse", "HEAD")
    sha = head.stdout.strip()
    if head.returncode or not _SHA.fullmatch(sha):
        _tell(
            "{unit}: NOT moved to {target}, and its gap hold was not written: git could not read "
            "HEAD ({value})",
            unit=unit,
            target=target,
            value=_inline(head.stderr) or outside_text.own("no output"),
            err=True)
        return 1
    put = _script(root, "transition.py", "annotate", "--id", unit, "--field", GAP_HOLD,
                  "--value", f"{GAP_OPEN} {sha}")
    if put.returncode:
        _tell(
            "{unit}: NOT moved to {target}, and its gap hold was not written: `transition.py "
            "annotate` exited {returncode}:\n{value}",
            unit=unit,
            target=target,
            returncode=put.returncode,
            value=_block(put.stderr + put.stdout),
            err=True)
        return 1
    _tell("{unit}: NOT moved to {target}: its APPROVE holds {n} [gap] finding(s), the builder's "
          "to fix inside the unit:", unit=unit, target=trusted(target, "word"), n=len(gaps))
    _say(outside_text.block("\n".join(f"  [gap] {gap}" for gap in gaps)))
    _say_gap_route(root, unit)
    close = shlex.join(["sprint.py", "lane", "accept", "--unit", unit, *passthrough])
    _tell("Once a commit naming {unit} that fixes them has landed, run:\n  {close}\nIt moves "
          "{unit} once its criteria pass, with no further review round", unit=unit,
          close=trusted(close, "command"))
    return 1


def _closing_commits(root: Path, unit: str, head: str) -> tuple[list[str], list[str]]:
    """The commits in `head..HEAD` that name `unit` (`verify_ac`'s reading: the subject or a
    `Refs:` line) and change a file its Affects declares, newest first, and those that name it
    and change none. Git failing is a LandError, never read as no commit."""
    import engagement_floor  # noqa: PLC0415 - sibling; the one Affects reader the hook shares
    import verify_ac  # noqa: PLC0415 - sibling; its reading of a unit's commits is the one kept
    try:
        named = verify_ac._unit_commit_shas(root, head, unit)  # noqa: SLF001
    except verify_ac.CoverageUnavailable as exc:
        raise LandError(outside_text.own(
                "{exc}, so whether a commit closes {unit}'s gaps is not known and nothing was "
                "moved",
                exc=exc,
                unit=unit), 1) from None
    log = _run_git(root, "-c", "core.quotePath=false", "log", "--no-renames", "--name-only",
                   "--format=%x00%H", f"{head}..HEAD")
    if log.returncode:
        raise LandError(outside_text.own(
                "git could not list {value}..HEAD ({value2}), so nothing was moved",
                value=head[:12],
                value2=_inline(log.stderr)), 1)
    found = sdlc_md.find_by_id(root, unit)
    keys = engagement_floor.declared_keys(root, sdlc_md.read_text_safe(Path(found[0])) or "")
    shas, bare = [], []
    for chunk in log.stdout.split("\0")[1:]:
        sha, *names = [ln.strip() for ln in chunk.splitlines() if ln.strip()] or [""]
        if sha not in named:
            continue
        covers = any(engagement_floor.declaration_covers(n, k) for n in names for k in keys)
        (shas if covers else bare).append(sha)
    return shas, bare


def close_gaps(root: Path | str, unit: str | None, terminal: dict[str, str], timeout: int = 300,
               passthrough: list[str] | None = None, unspecified=None) -> int:
    """`lane accept --unit` with no `--verdict`: move a unit held for its [gap] findings once a
    commit naming it has landed since the hold and its criteria pass, with no review round. It
    records no verdict and writes no brief; it writes `closed by <sha>` on the unit, moves it
    (a unit already terminal is not moved again) and returns its lane. `unspecified`, given,
    returns the unit's criteria with no Verify line. The exit status: 2 a refusal with nothing
    held to close, 1 a hold not yet closable, 0 moved and returned."""
    try:
        if not unit or not str(unit).strip():
            raise LandError(outside_text.own("name --unit: the unit whose gap hold is closed"), 2)
        return _close_gaps(Path(root).resolve(), str(unit).strip(), terminal, timeout,
                           passthrough or [], unspecified)
    except LandError as exc:
        outside_text.refused(
            "sprint lane accept",
            "sprint lane accept: {exc}",
            exc=exc,
            to=sys.stderr)
        return exc.code


def _close_gaps(root: Path, unit: str, terminal: dict[str, str], timeout: int,
                passthrough: list[str], unspecified) -> int:
    import critic  # noqa: PLC0415 - sibling; it owns the ledger
    found = sdlc_md.find_by_id(root, unit)
    if not found:
        raise LandError(outside_text.own("no artefact with id {unit}", unit=unit), 2)
    target = terminal.get(found[1])
    if not target:
        raise LandError(outside_text.own(
                "{unit} is a {value}: lane accept moves only a {value2}",
                unit=unit,
                value=found[1],
                value2=' or a '.join(sorted(terminal))), 2)
    unit = sdlc_md.display_id(root, unit)
    hold, done = gap_hold(root, unit), at_terminal(root, unit)
    rows = critic.delivery_rounds(root, unit)
    rnd = str((rows[-1].get("round") if rows else None) or "UNKNOWN")
    if hold and hold[0] == GAP_CLOSED:
        if done:
            raise LandError(outside_text.own(
                    "{unit}'s gap hold was closed by {value} and it is {target}: nothing was run",
                    unit=unit,
                    value=hold[1][:12],
                    target=target), 2)
        raise LandError(outside_text.own(
                "{unit}'s gap hold was closed by {value}, but {unit} is not {target} and nothing "
                "was run: {value2}",
                unit=unit,
                value=hold[1][:12],
                target=target,
                value2=_finish_by_hand(unit, target, rnd, timeout, passthrough)), 2)
    if done and not hold:
        raise LandError(outside_text.own(
                "{unit} is already {target} and holds no gap hold: nothing was run",
                unit=unit,
                target=target), 2)
    if hold and (why := standing_reject(root, unit)):
        raise LandError(outside_text.own(
                "{unit}: NOT moved to {target}: {why}, so its gap hold does not move it: the "
                "repair is reviewed and accepted with --verdict",
                unit=unit,
                target=target,
                why=why), 1)
    gaps = gaps_owed(root, unit)
    if not gaps:
        raise LandError(outside_text.own(
                "name --verdict: {unit}'s latest verdicts hold no [gap] finding, so nothing is "
                "held for `lane accept --unit` alone to close",
                unit=unit), 2)
    listed = "\n".join(f"  [gap] {g}" for g in gaps)
    if not hold:
        head = _run_git(root, "rev-parse", "HEAD").stdout.strip() or "unknown"
        still = standing_reject(root, unit)
        raise LandError(outside_text.own(
                "the ledger holds {count} [gap] finding(s) on {unit}'s latest APPROVE, but no "
                "`{gap_hold}` field anchors them, so the commit they are owed from is not known "
                "and nothing was run:\n{listed}\nAnchor them with `transition.py annotate --id "
                '{unit} --field "{gap_hold}" --value "{gap_open} <sha>"`, naming the commit they '
                "are owed from (HEAD is {head}){value}",
                count=len(gaps),
                unit=unit,
                gap_hold=outside_text.trusted(GAP_HOLD, "word"),
                listed=listed,
                gap_open=outside_text.trusted(GAP_OPEN, "word"),
                head=head,
                value=outside_text.own("; the close then still refuses while {still}", still=still) if still else ""), 2)
    if unspecified and (missing := unspecified()):
        raise LandError(outside_text.own(
                "{unit}'s {value} {value2} no Verify line, so its lane return would report it "
                "blocked; nothing was run. Give each one a Verify line, then run this again",
                unit=unit,
                value=', '.join(missing),
                value2=outside_text.own("has") if len(missing) == 1 else outside_text.own("have")), 2)
    shas, bare = _closing_commits(root, unit, hold[1])
    if not shas:
        said = [f"{unit}: NOT moved to {target}: {len(gaps)} [gap] finding(s) still owed:",
                listed, f"  no commit names {unit} since the hold ({hold[1][:12]}) and changes "
                        f"a file its Affects declares"]
        said += [f"  {sha[:12]} names {unit} but changes no file its Affects declares"
                 for sha in bare]
        _say("\n".join(said))
        _say_gap_route(root, unit)
        return 1
    import conformance  # noqa: PLC0415 - sibling; imports critic, so it is read late
    if conformance.depth_owed(root, unit):
        # The commit that closed the gaps can widen the unit's Affects into a band that demands
        # the full tier: the same question `lane accept --verdict` asks before it moves a unit.
        try:
            critic.hold_for_depth(root, unit)
        except (OSError, ValueError) as exc:
            _tell(
                "  WARNING the APPROVE could not be held for depth ({exc}), so the full review "
                "takes a round of its own",
                exc=exc,
                err=True)
        tier = (critic.verdict_for(root, unit) or {}).get("tier") or "light"
        _tell(
            "{unit}: NOT moved to {target}: its APPROVE was taken at the {tier} tier and "
            "conformance demands the full tier for this unit now. Run the full-tier brief, "
            "`critic.py brief --unit {unit} --seat <seat> --tier full`, and accept its verdict "
            "here: that review shares round {rnd} and is not refused by the review cap",
            unit=unit,
            target=target,
            tier=tier,
            rnd=rnd)
        return 1
    ran = _script(root, "verify_ac.py", "run", "--id", unit, "--timeout", str(timeout),
                  timeout=criteria_bound(root, unit, timeout))
    if ran.returncode:
        _tell("{unit}: NOT moved to {target}: `verify_ac.py run` exited {code}, so a criterion "
              "is not green:", unit=unit, target=trusted(target, "word"), code=ran.returncode, err=True)
        _say(_block(ran.stdout + ran.stderr), err=True)
        return 1
    put = _script(root, "transition.py", "annotate", "--id", unit, "--field", GAP_HOLD,
                  "--value", f"{GAP_CLOSED} {shas[0]}")
    if put.returncode:
        _tell("{unit}: NOT moved to {target}: `transition.py annotate` exited {code}:", unit=unit,
              target=trusted(target, "word"), code=put.returncode, err=True)
        _say(_block(put.stderr + put.stdout), err=True)
        return 1
    _tell("{unit}: its [gap] findings closed by {sha}, with no review round", unit=unit,
          sha=shas[0][:12])
    return _move_and_return(root, unit, target, rnd, timeout, passthrough, move=not done)


# -- sprint lane run ------------------------------------------------------------------------

#: Where `lane run` keeps a lane's records: one `<unit>/<session>.json` and the CLI's own stdout
#: `<unit>/<session>.out` per run, under the root because the worktree goes when the lane lands.
#: Never one file per unit: a repair run in a fresh session would overwrite its builder's record,
#: and the builder's priced cost with it.
RUN_RECORDS = Path("sdlc-studio") / ".local" / "lane-runs"
#: Where `lane run` creates a lane's worktree when none is named.
RUN_WORKTREES = Path("sdlc-studio") / ".local" / "worktrees"
#: A lane run's timeout in seconds when none is given.
RUN_TIMEOUT = 3600
#: The unmetered kind of a CLI stopped at its timeout; `harness_usage` names the other three.
TIMED_OUT = "timeout"
#: The provenance of a delegated record priced from the usage a lane's own CLI printed.
HARNESS_OUTPUT = "harness-output"
#: The tools a Claude Code lane starts with. Named with `--tools` only beside
#: `--strict-mcp-config` and `--disable-slash-commands`: a bare `--tools` allowlist loads every
#: configured MCP tool in full, and a first call measured at 113k tokens that way started at
#: 7.0k with all three (2026-11-06; 28.2k with none of them).
CLAUDE_LANE_TOOLS = ("Bash", "Read", "Edit", "Write", "Glob", "Grep")
#: Each harness's binary.
BINARIES = {"claude": "claude", "cursor": "cursor-agent", "codex": "codex",
            "copilot": "copilot", "opencode": "opencode"}
#: The harness whose own models belong to each family: the one a reviewer of that family is
#: dispatched to. A family with no harness here (google) is never named.
FAMILY_HARNESS = {"anthropic": "claude", "openai": "codex"}
_TIERS_LARGEST_FIRST = ("xlarge", "large", "medium", "small", "tiny")


def builder_of(root: Path | str, unit: str) -> tuple[str | None, str | None]:
    """`(harness, model)` of the latest lane run of `unit` that staged work (the model the CLI
    reported, else the one `lane run --model` named), as `run_readings` passes over a run that
    staged nothing; else the latest run whose record carries no `staged` key (or a null one),
    which is read as it was written before the key existed. A run whose record says
    `staged: []` built nothing and names no builder, so `(None, None)` when every run says so
    and with no record."""
    runs = []
    for path in (Path(root) / RUN_RECORDS / sdlc_md.norm_id(unit)).glob("*.json"):
        try:
            rec = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        if isinstance(rec, dict):
            runs.append((str(rec.get("started_at") or ""), path.name, rec))
    ordered = sorted(runs, key=lambda r: r[:2])
    built = [r for r in ordered if r[2].get("staged")]
    unkeyed = [r for r in ordered if r[2].get("staged") is None]
    pick = (built or unkeyed)[-1:]
    if not pick:
        return None, None
    rec = pick[0][2]
    return rec.get("harness") or None, rec.get("usage_model") or rec.get("model") or None


def reviewer_dispatch(root: Path | str, harness: str | None, builder_model: str | None,
                      quoted: bool = True) -> tuple[str | None, str]:
    """Where to dispatch a reviewer of a family other than the builder's: `(command, line)`.
    `command` is the `--harness H --model M` form `lane run` takes, naming a harness `BINARIES`
    knows and a model from `routing.models` (largest tier first) of another known family; None
    where none can be named, and `line` then says why. A model is never guessed or taken from
    a vendor's list: only the project's own declared models are named. `line` quotes the
    builder's model as its record words it unless `quoted` is False, as in a brief."""
    from lib import model_family  # noqa: PLC0415 - only a family-setting brief reads the table
    models = sdlc_md.project_override(root, "routing.models", None)
    models = models if isinstance(models, dict) else {}
    named = str(builder_model or "").strip()
    if not named or named == model_family.UNKNOWN:
        return None, ("no reviewer of a different family can be named: the builder's model is "
                      "not recorded, so its family reads unknown and is never guessed")
    mine = model_family.family(named)
    if not models:
        return None, (f"no reviewer of a different family can be named: the project declares no "
                      f"other model (routing.models is empty), so none is named and no vendor's "
                      f"model is used in its place")
    if mine == model_family.UNKNOWN:
        return None, (f"no reviewer of a different family can be named: the builder's model "
                      f"{f'{named} ' if quoted else ''}is not in the family table, so its family reads unknown")
    ranked = sorted((kv for kv in models.items() if kv[0] in _TIERS_LARGEST_FIRST),
                    key=lambda kv: _TIERS_LARGEST_FIRST.index(kv[0]))
    for _tier, value in ranked:
        other = str(value or "").strip()
        fam = model_family.family(other)
        if other and fam not in (mine, model_family.UNKNOWN) and fam in FAMILY_HARNESS:
            return (f"--harness {FAMILY_HARNESS[fam]} --model {other}",
                    f"give this brief to a fresh session of --harness {FAMILY_HARNESS[fam]} "
                    f"--model {other} ({fam}, where the builder's {named if quoted else 'model'} is {mine}); "
                    f"`sprint lane run` builds and does not review, so it is not how this "
                    f"reviewer is run")
    return None, (f"no reviewer of a different family can be named: routing.models declares no "
                  f"model of a family other than {mine} that a harness here runs")


#: The longest brief passed as one argument: Linux refuses a single argument over 128 KiB.
BRIEF_MAX_BYTES = 120_000
#: The normalised counts a lane record holds, each None where the run reported none.
USAGE_COUNTS = ("input", "cache_read", "cache_write", "cache_write_1h", "output", "reasoning")
#: Git's per-checkout variables, scrubbed from the lane's CLI and from the git `lane run` uses to
#: create the worktree and read what it staged, so a run made from inside a hook cannot point the
#: lane's git at the hook's checkout.
_GIT_ENV = ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE", "GIT_OBJECT_DIRECTORY",
            "GIT_COMMON_DIR", "GIT_PREFIX", "GIT_ALTERNATE_OBJECT_DIRECTORIES")


def _child_env() -> dict:
    """This process's environment less git's per-checkout variables and `CLAUDECODE`, which
    marks a session nested inside Claude Code."""
    drop = set(_GIT_ENV) | {"CLAUDECODE"}
    return {k: v for k, v in os.environ.items() if k not in drop}


def _run_git(cwd: Path, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(["git", "-C", str(cwd), *args], capture_output=True, text=True,
                          timeout=GIT_TIMEOUT, check=False, env=_child_env())


#: Each harness whose headless command takes a reasoning-effort flag, and the flag. None does in
#: the headless form `headless_command` builds, so a headless lane runs at its harness's own
#: default whatever effort `sprint plan` stamped, and its record says a stamp other than
#: `inherit`, which asks for nothing, was not applied.
HEADLESS_EFFORT_FLAGS: dict[str, str] = {}
#: The plan `sprint plan --write` stamps each unit's `effort: {builder, reviewer}` on.
PLAN = Path("sdlc-studio") / ".local" / "sprint-plan.json"
#: The stamp that asks for the session's own effort, so there is nothing for a command to carry.
EFFORT_INHERIT = "inherit"


def stamped_effort(root: Path, unit: str, role: str = "builder") -> str | None:
    """The `role` (builder, or reviewer) effort the plan stamped on `unit`'s row, or None where
    there is no plan, no row for the unit, no stamp on it, or a plan that cannot be read as
    UTF-8 JSON."""
    try:
        plan = json.loads((Path(root) / PLAN).read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, ValueError):
        return None
    rows = plan.get("batch") if isinstance(plan, dict) else None
    key = sdlc_md.norm_id(unit)
    for row in rows if isinstance(rows, list) else []:
        if isinstance(row, dict) and sdlc_md.norm_id(str(row.get("id") or "")) == key:
            effort = row.get("effort")
            value = effort.get(role) if isinstance(effort, dict) else None
            return value if isinstance(value, str) and value.strip() else None
    return None


def effort_carried(harness: str, effort: str | None) -> tuple[list[str], str | None, str | None]:
    """What a headless command carries of the stamped `effort`, from the one table
    `HEADLESS_EFFORT_FLAGS`, as (its flag arguments, the effort carried, why it was not): the
    command and the lane record are built from the same answer, so the record holds an effort
    exactly when the command carries its flag. No stamp, or `inherit`, asks for nothing."""
    if not effort or effort == EFFORT_INHERIT:
        return [], None, None
    flag = HEADLESS_EFFORT_FLAGS.get(harness)
    if flag:
        return [flag, effort], effort, None
    return [], None, (f"the {harness} lane command carries no effort flag, so the agent ran at "
                      f"the harness's own default and the stamped {effort} was not applied")


def headless_command(harness: str, brief: str, model: str | None, worktree: Path,
                     effort: str | None = None) -> list[str]:
    """The argv that runs `brief` headless in `harness` with its usage printed as JSON, in each
    CLI's own form (its `--help`, 2026-11-06). Codex's sandbox is widened to the repository's
    git directory, which a worktree keeps outside itself, so its builder can stage. `effort`, the
    plan's stamp, is carried only where `effort_carried` gives the harness a flag for it."""
    tools = ",".join(CLAUDE_LANE_TOOLS)
    if harness == "claude":
        cmd = ["claude", "-p", brief, "--output-format", "json", "--tools", tools,
               "--allowedTools", tools, "--strict-mcp-config", "--disable-slash-commands"]
    elif harness == "cursor":
        cmd = ["cursor-agent", "-p", "--output-format", "json", "--trust", "--force"]
    elif harness == "codex":
        cmd = ["codex", "exec", "--json", "--skip-git-repo-check", "--sandbox", "workspace-write"]
        common = _run_git(worktree, "rev-parse", "--path-format=absolute", "--git-common-dir")
        if common.returncode == 0 and common.stdout.strip():
            cmd += ["--add-dir", common.stdout.strip()]
    elif harness == "copilot":
        cmd = ["copilot", "-p", brief, "--output-format", "json", "-s", "--allow-all-tools"]
    elif harness == "opencode":
        cmd = ["opencode", "run", "--format", "json"]
    else:
        raise ValueError(outside_text.own(
                "unknown harness {harness}; expected one of {value}",
                harness=repr(harness),
                value=outside_text.trusted(', '.join(BINARIES), "word")))
    if model:
        cmd += ["-m" if harness in ("codex", "opencode") else "--model", model]
    cmd += effort_carried(harness, effort)[0]
    if harness in ("cursor", "codex", "opencode"):
        cmd.append(brief)
    return cmd


def _first_call_context(harness: str, stdout: str) -> tuple[int | None, str | None]:
    """The prompt of the session's first model call, and why it is None where it is: Claude
    Code's `usage.iterations[0]` (input, cache creation and cache read). That the first entry is
    the session's first call is observed on a one-call capture and assumed for longer ones. No
    other CLI's headless output is read for it."""
    if harness != "claude":
        return None, f"{harness}'s headless output is not read for a first-call context"
    try:
        first = (json.loads(stdout).get("usage") or {}).get("iterations")[0]
        return sum(int(first.get(k) or 0) for k in (
            "input_tokens", "cache_creation_input_tokens", "cache_read_input_tokens")), None
    except (ValueError, TypeError, AttributeError, IndexError):
        return None, "the output carries no usage.iterations entry"


#: The lock, in the git common dir, that one `git worktree add` at a time holds: two adds run
#: together against one repository can refuse one of them with a commondir error.
WORKTREE_LOCK = "sdlc-lane-worktree.lock"
#: Seconds a lane waits for that lock before it is refused.
WORKTREE_LOCK_WAIT = 120.0


@contextlib.contextmanager
def _worktree_lock(common: Path, timeout: float | None = None):
    """Hold the exclusive lock `WORKTREE_LOCK` in `common` for the block, waiting up to `timeout`
    seconds (`WORKTREE_LOCK_WAIT` when None) for another holder, in this process or another, and
    releasing it however the block ends. A holder that dies releases it with the process. Past
    the wait it is a LandError and the block does not run. A no-op where `flock` is unavailable
    (Windows)."""
    timeout = WORKTREE_LOCK_WAIT if timeout is None else timeout
    try:
        import fcntl  # noqa: PLC0415 - POSIX only
    except ImportError:
        yield
        return
    lock = common / WORKTREE_LOCK
    try:
        fh = open(lock, "a")  # noqa: SIM115 - closed in finally
    except OSError as exc:
        raise LandError(outside_text.own(
                "the lane worktree lock {lock} cannot be opened: {exc}",
                lock=lock,
                exc=exc), 2) from None
    try:
        deadline = time.monotonic() + timeout
        while True:
            try:
                fcntl.flock(fh.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
                break
            except BlockingIOError:
                if time.monotonic() > deadline:
                    raise LandError(outside_text.own(
                            "the lane worktree lock {lock} was still held after {timeout:g}s: "
                            "another lane is adding a worktree",
                            lock=lock,
                            timeout=timeout),
                                    2) from None
                time.sleep(0.02)
        try:
            yield
        finally:
            fcntl.flock(fh.fileno(), fcntl.LOCK_UN)
    finally:
        fh.close()


def _lane_worktree(root_top: Path, unit: str) -> Path:
    """The lane's worktree under `RUN_WORKTREES`, `lane-<unit>` with the id lowercased: reused
    when present, else checked out on the branch of that name where a lane whose worktree was
    removed without landing left one, else created on a new branch from the root's HEAD. The add
    is made holding `_worktree_lock`, so lanes started together add one at a time; a worktree
    already there is reused with no lock taken."""
    name = f"lane-{unit.lower()}"
    path = root_top / RUN_WORKTREES / name
    if path.is_dir():
        return path.resolve()
    found = _run_git(root_top, "rev-parse", "--git-common-dir")
    # with no common dir to lock in (not a repository), the add below says why it cannot be made
    held = (_worktree_lock((root_top / found.stdout.strip()).resolve())
            if not found.returncode else contextlib.nullcontext())
    with held:
        if path.is_dir():  # another lane for this unit added it while this one waited
            return path.resolve()
        if _run_git(root_top, "rev-parse", "--verify", "--quiet",
                    f"refs/heads/{name}").returncode:
            made = _run_git(root_top, "worktree", "add", "-q", "-b", name, str(path), "HEAD")
        else:
            made = _run_git(root_top, "worktree", "add", "-q", str(path), name)
    if made.returncode:
        raise LandError(outside_text.own(
                "the lane worktree {path} could not be created: {value}",
                path=path,
                value=_inline(made.stderr)), 2)
    return path.resolve()


#: Seconds a lane's process group is given to exit after SIGTERM before what is left of it is
#: sent SIGKILL.
KILL_GRACE = 2.0


def _kill_group(proc: subprocess.Popen, grace: float | None = None) -> bool:
    """End `proc`'s whole process group and reap `proc`: SIGTERM first, so a `git add` in it
    removes the `index.lock` it holds, then up to `grace` seconds (KILL_GRACE when None) for
    the group to empty, then SIGKILL to whatever is left; whether that SIGKILL was sent. The
    SIGKILL is sent from a `finally`, so an interruption of the wait (a Ctrl-C in the grace)
    still kills a member that ignores SIGTERM before it propagates. The group is the lane's own,
    led by `proc` (`start_new_session`). At a timeout `proc` is still unreaped when the SIGTERM
    is sent, so the group id is still the lane's; after `proc` has exited and been reaped the
    group lives on only in what it left running, and POSIX does not reuse a group's id while
    the group has a member. Where `os.killpg` does not exist, only `proc` is killed."""
    grace = KILL_GRACE if grace is None else grace
    if not hasattr(os, "killpg"):
        with contextlib.suppress(OSError):
            proc.kill()
        proc.wait()
        return False
    try:
        os.killpg(proc.pid, signal.SIGTERM)
    except OSError:
        proc.wait()
        return False
    emptied, killed = False, False
    try:
        deadline = time.monotonic() + grace
        while time.monotonic() < deadline:
            proc.poll()  # a leader left unreaped would hold its group open for the whole grace
            try:
                os.killpg(proc.pid, 0)
            except OSError:
                emptied = True
                break
            time.sleep(0.01)
    finally:
        if not emptied:
            with contextlib.suppress(OSError):
                os.killpg(proc.pid, signal.SIGKILL)
                killed = True
        proc.wait()
    return killed


def _lock_seen(lock: Path | None) -> tuple[int, int] | None:
    """The identity of the `index.lock` at `lock` (its inode and modification time), or None
    when there is none."""
    try:
        stat = lock.stat() if lock is not None else None
    except OSError:
        return None
    return (stat.st_ino, stat.st_mtime_ns) if stat is not None else None


def _clear_killed_lock(lock: Path | None, before: tuple[int, int] | None) -> None:
    """After the lane's group was sent SIGKILL, remove an `index.lock` that appeared in the
    lane's worktree while it ran: a `git add` killed holding it never removes it, and the commit
    `lane land` makes would refuse it. Every process of the group was sent SIGKILL, so none of
    them can finish the write the lock is held for; a lock that was there before the lane
    started (`before`) is someone else's and is left."""
    now = _lock_seen(lock)
    if now is None or now == before:
        return
    with contextlib.suppress(OSError):
        lock.unlink()
        _tell(
            "WARNING removed {lock}: a git command the lane ran was killed holding it",
            lock=lock,
            err=True)


#: The watchdog's program. It reads the lane's group id, then one byte more from a pipe whose
#: only writer is the process running the lane: a byte stands it down, and end-of-file, which
#: comes once that writer has died however it died, ends the group as `_kill_group` does.
_WATCHDOG = """\
import os, signal, sys, time
grace, got = float(sys.argv[1]), b""
while b"\\n" not in got:
    more = os.read(0, 64)
    if not more:
        sys.exit(0)
    got += more
pgid, rest = got.split(b"\\n", 1)
if not pgid or rest or os.read(0, 1):
    sys.exit(0)
pgid = int(pgid)
try:
    os.killpg(pgid, signal.SIGTERM)
except OSError:
    sys.exit(0)
deadline = time.monotonic() + grace
while time.monotonic() < deadline:
    try:
        os.killpg(pgid, 0)
    except OSError:
        sys.exit(0)
    time.sleep(0.01)
try:
    os.killpg(pgid, signal.SIGKILL)
except OSError:
    pass
"""


@contextlib.contextmanager
def _watchdog(grace: float | None = None):
    """A watchdog process, in a session of its own, that ends the lane's process group if this
    process dies while the lane runs, giving it `grace` seconds (KILL_GRACE when None) between
    the SIGTERM and the SIGKILL: the CLI's own session puts it out of reach of a kill sent
    to this process's group, and no handler runs for SIGKILL. Yields `arm(pgid)`, which names
    the group to the watchdog, and `arm.announce`, for a `Popen`'s `preexec_fn` (None where
    there is no watchdog), names the group from inside the new process, after its session has
    been made and before it executes the command, so the watchdog holds the group however soon
    this process dies once the command runs, and a watchdog that has died by then leaves the
    command running without one; leaving the block stands the watchdog down and reaps it.
    `arm.ended()` says that the caller is done with the command, its group ended where it had to
    be. An interruption (a Ctrl-C, an exit) before that does not stand the watchdog down: one can
    come after the command has started and before `Popen` has returned, or as the caller sets out to
    end the group. The watchdog then ends it, and is waited for up to 10 seconds and then left to
    finish. An error is no such interruption: `Popen` raises one only where the command never ran.
    Where `os.killpg` does not exist, no watchdog is started. A watchdog that cannot be started is a
    `LandError` (exit 2), raised before the CLI starts."""
    if not hasattr(os, "killpg"):
        def no_arm(pgid):
            return None
        no_arm.announce, no_arm.ended = None, lambda: None
        yield no_arm
        return
    read, write = os.pipe()
    try:
        dog = subprocess.Popen([sys.executable, "-I", "-c", _WATCHDOG,
                                str(KILL_GRACE if grace is None else grace)],
                               stdin=read, stdout=subprocess.DEVNULL,
                               stderr=subprocess.DEVNULL, start_new_session=True)
    except OSError as exc:
        os.close(write)
        raise LandError(outside_text.own(
                "the lane's watchdog could not be started ({value}), so no lane ran",
                value=exc.strerror or exc), 2) from exc
    finally:
        os.close(read)
    def arm(pgid):
        os.write(write, f"{pgid}\n".encode())

    def announce():
        # In the new process, before it executes. SIGPIPE is ignored only while the write runs
        # (an ignored signal survives exec), so a watchdog that has died leaves the command
        # running without one instead of killing it before it starts.
        signal.signal(signal.SIGPIPE, signal.SIG_IGN)
        try:
            with contextlib.suppress(OSError):
                arm(os.getpid())
        finally:
            signal.signal(signal.SIGPIPE, signal.SIG_DFL)

    arm.announce = announce
    done: list[bool] = []
    arm.ended = lambda: done.append(True)
    adrift = False
    try:
        yield arm
    except BaseException as exc:
        adrift = not done and not isinstance(exc, Exception)
        raise
    finally:
        if not adrift:
            with contextlib.suppress(OSError):
                os.write(write, b"\n")
        os.close(write)
        try:
            dog.wait(timeout=10)
        except subprocess.TimeoutExpired:
            if not adrift:
                dog.kill()
                dog.wait()


@contextlib.contextmanager
def _reaping(proc: subprocess.Popen):
    """While the lane's CLI runs, SIGTERM, SIGINT and SIGHUP first SIGKILL its group, which its
    own session puts out of reach of a signal sent to this process's group (a hangup, a cancel
    by process group), then do what they did before: the handler they replaced is called, or
    under the default disposition this process dies by the signal. The group is killed only
    while `proc` is unreaped, so it is the lane's. Only the main thread may set a handler; off
    it, and for a signal that is ignored or whose handler was not set from Python, nothing
    changes."""
    prior: dict = {}

    def reap(signum, frame):
        if proc.returncode is None:
            with contextlib.suppress(OSError):
                os.killpg(proc.pid, signal.SIGKILL)
        was = prior.get(signum, signal.SIG_DFL)
        if callable(was):
            return was(signum, frame)
        signal.signal(signum, signal.SIG_DFL)
        os.kill(os.getpid(), signum)
        return None

    if hasattr(os, "killpg") and threading.current_thread() is threading.main_thread():
        for name in ("SIGTERM", "SIGINT", "SIGHUP"):
            sig = getattr(signal, name, None)
            was = signal.getsignal(sig) if sig is not None else None
            if was is None or was == signal.SIG_IGN:
                continue
            signal.signal(sig, reap)
            prior[sig] = was
    try:
        yield
    finally:
        for sig, was in prior.items():
            signal.signal(sig, was)


def _run_in_group(cmd: list[str], timeout: int, cwd: Path, env: dict,
                  on_start=None) -> subprocess.CompletedProcess:
    """Run the lane's CLI in a session of its own and return what `subprocess.run(...,
    capture_output=True, text=True)` would; `on_start`, where given, is called once the CLI has
    started. Whatever the CLI left running in its process group when it exited is killed
    (`_kill_group`) before this returns, and on a timeout, or any exit that interrupts the wait,
    the whole group is killed and reaped before the exception propagates: `subprocess.run`
    kills only the CLI, so a child it started ran on and staged work in the worktree after the
    lane's record said what was staged. A group that had to be sent SIGKILL leaves no
    `index.lock` that appeared in the worktree while the CLI ran (`_clear_killed_lock`). A
    watchdog (`_watchdog`) ends the group the same way if this process dies while the CLI runs,
    and the CLI names its own group to the watchdog before it executes (`arm.announce`). A CLI
    that cannot be executed is a `LandError` (exit 2) naming its path, raised before
    `on_start` is called."""
    where = _run_git(cwd, "rev-parse", "--git-path", "index.lock")
    lock = (cwd / where.stdout.strip()) if not where.returncode and where.stdout.strip() else None
    before = _lock_seen(lock)
    with _watchdog() as arm:
        try:
            proc = subprocess.Popen(cmd, cwd=str(cwd), stdin=subprocess.DEVNULL,
                                    stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
                                    env=env, start_new_session=True, preexec_fn=arm.announce)
        except OSError as exc:
            why = exc.strerror or str(exc)
            if isinstance(exc, FileNotFoundError) and Path(cmd[0]).exists():
                why += "; the file exists, so the interpreter it names is missing"
            raise LandError(outside_text.own(
                    "the CLI {value} could not be executed ({why}), so no lane ran",
                    value=cmd[0],
                    why=why),
                            2) from exc
        with proc, _reaping(proc):
            try:
                if on_start is not None:
                    on_start()
                stdout, stderr = proc.communicate(timeout=timeout)
            except BaseException:
                killed = _kill_group(proc)
                arm.ended()
                if killed:
                    _clear_killed_lock(lock, before)
                raise
            killed = _kill_group(proc)
            arm.ended()
            if killed:
                _clear_killed_lock(lock, before)
    return subprocess.CompletedProcess(proc.args, proc.returncode, stdout, stderr)


def _text(raw) -> str:
    return raw.decode("utf-8", "replace") if isinstance(raw, bytes) else (raw or "")


def run(root: Path | str, unit: str, harness: str, brief: str, model: str | None = None,
        worktree: Path | str | None = None, timeout: int = RUN_TIMEOUT,
        run_id: str | None = None, on_start=None, question=None, repair: bool = False) -> int:
    """Run one lane's `brief` headless in `harness` in the lane's worktree; the exit status.

    Writes this session's lane record `RUN_RECORDS/<unit>/<session>.json` (the session id, model
    and usage normalised by `harness_usage.parse`, the first-call context, the files staged) and
    the CLI's stdout beside it, keeping every earlier session's record of the unit. A CLI that
    exits non-zero, runs past `timeout` or prints no usage is recorded unmetered with the reason,
    its worktree and staged work left as they are. The CLI runs in a session of its own, and
    once it exits, or at its timeout, what is left of its process group is sent SIGTERM and,
    after a grace, SIGKILL before the staged files are read, so nothing it started stages work
    after the record; a watchdog in a session of its own does the same if this process dies
    while the CLI runs, SIGKILL included. `on_start`, where given, is called once every refusal has passed and the
    CLI has started, so a CLI that cannot be executed is a refusal that calls no `on_start`.
    Exit 2 is a refusal before the CLI ran, 1 a CLI that exited non-zero or timed out, 0
    otherwise. `question` is `sprint.lane_question_path`: a question file an earlier lane left in
    the worktree that is now answered (a widening of the unit's Affects, or an open bug other than the unit whose Affects or Reach
    names the sibling path) is
    removed before the CLI starts, so the builder builds rather than reading it as its own
    question and staging nothing; an unanswered one is left. `repair` marks a run of the unit's
    repair brief: its record carries the same fields as a build's, with `repair` true where a
    build's is false, so a repair's cost is read and priced the way a build's is."""
    try:
        return _run(Path(root), unit, harness, brief, model, worktree, timeout, run_id,
                    on_start, question, repair=repair)
    except LandError as exc:
        outside_text.refused("sprint lane run", "sprint lane run: {exc}", exc=exc, to=sys.stderr)
        return exc.code


def _run(root: Path, unit: str, harness: str, brief: str, model: str | None,
         worktree: Path | str | None, timeout: int, run_id: str | None, on_start,
         question=None, repair: bool = False) -> int:
    from lib import harness_usage  # noqa: PLC0415 - only a lane run reads usage
    if harness not in BINARIES:
        raise LandError(outside_text.own(
                "unknown harness {harness}; expected one of {value}",
                harness=repr(harness),
                value=outside_text.trusted(', '.join(BINARIES), "word")), 2)
    binary = shutil.which(BINARIES[harness])
    if binary is None:
        raise LandError(outside_text.own(
                "{value} is not on PATH, so no {harness} lane can run",
                value=outside_text.trusted(BINARIES[harness], "word"),
                harness=harness), 2)
    if len(brief.encode("utf-8")) > BRIEF_MAX_BYTES:
        raise LandError(outside_text.own(
                "{unit}'s brief is over {brief_max_bytes:,} bytes, too long to pass as one "
                "argument",
                unit=unit,
                brief_max_bytes=outside_text.trusted(BRIEF_MAX_BYTES, "word")), 2)
    root_top = _top(root, "the root")
    wt = Path(worktree).resolve() if worktree else _lane_worktree(root_top, unit)
    _resolve(root_top, wt)
    for cleared in clear_answered_questions(root_top, wt, unit, question):
        _say(f"{unit}: {cleared}")
    stamp = stamped_effort(root_top, unit)
    _flag, carried, not_applied = effort_carried(harness, stamp)
    cmd = headless_command(harness, brief, model, wt, effort=stamp)
    cmd[0] = binary
    started = sdlc_md.now_iso8601()
    try:
        proc = _run_in_group(cmd, timeout=timeout, cwd=wt, env=_child_env(), on_start=on_start)
        stdout, stderr, code = proc.stdout, proc.stderr, proc.returncode
        usage = harness_usage.parse(harness, stdout, exit_code=code, model=model)
    except subprocess.TimeoutExpired as exc:
        stdout, stderr, code = _text(exc.stdout), _text(exc.stderr), None
        usage = harness_usage.Usage(harness, False, unmetered=TIMED_OUT,
                                    reason=f"the CLI ran past its {timeout}s timeout and was "
                                           f"stopped")
    first, first_why = _first_call_context(harness, stdout) if usage.metered else (None, None)
    staged = [p for p in _run_git(wt, "diff", "--cached", "--name-only", "-z").stdout.split("\0")
              if p]
    session = _session_key()
    out_path = root_top / RUN_RECORDS / unit / f"{session}.out"
    sdlc_md.atomic_write(out_path, stdout)
    record = {
        "unit": unit, "run_id": run_id, "repair": bool(repair), "harness": harness,
        "model": model, "effort": carried, "effort_stamped": stamp, "effort_reason": not_applied,
        "command": ["<brief>" if a == brief else a for a in cmd], "worktree": str(wt),
        "started_at": started, "ended_at": sdlc_md.now_iso8601(), "timeout": timeout,
        "exit_code": code, "metered": usage.metered, "unmetered": usage.unmetered,
        "reason": usage.reason, "session_id": usage.session_id, "usage_model": usage.model,
        "model_source": usage.model_source,
        "usage": {k: getattr(usage, k) for k in USAGE_COUNTS},
        "by_model": ({m: {k: c[k] for k in USAGE_COUNTS} for m, c in usage.by_model.items()}
                     if usage.by_model else None),
        "unreported": list(usage.unreported), "disagreements": list(usage.disagreements),
        "first_call_context": first, "first_call_reason": first_why, "staged": staged,
        "output": str(out_path)}
    rec_path = root_top / RUN_RECORDS / unit / f"{session}.json"
    sdlc_md.atomic_write(rec_path, json.dumps(record, indent=2) + "\n")
    _tell(
        "{unit}: {harness} {value}lane ran in {wt} (exit {value2})",
        unit=unit,
        harness=harness,
        value=outside_text.own("repair ") if repair else "",
        wt=wt,
        value2=outside_text.own("none") if code is None else code)
    if usage.metered:
        u = record["usage"]
        _tell(
            "  session {value}, model {value2}: {input:,} input, {cache_read:,} cache read, "
            "{cache_write:,} cache write, {output:,} output",
            value=usage.session_id or outside_text.own("not reported"),
            value2=usage.model or outside_text.own("not reported"),
            input=u['input'],
            cache_read=u['cache_read'],
            cache_write=u['cache_write'],
            output=u['output'])
        _tell(
            "{value}",
            value=outside_text.own("  first-call context: {first:,} tokens", first=first) if first is not None else outside_text.own("  first-call context: not available ({first_why})", first_why=first_why))
        for gap in usage.disagreements:
            _tell(
                "  WARNING the usage disagrees with the CLI's own total - {gap}",
                gap=gap,
                err=True)
    else:
        _tell(
            "WARNING {unit}'s lane is unmetered ({unmetered}): {reason}; its return records no "
            "priced cost",
            unit=unit,
            unmetered=usage.unmetered,
            reason=usage.reason,
            err=True)
        if stderr.strip():
            _say(_block(stderr), err=True)
    if not_applied:
        _tell("  effort: not applied - {not_applied}", not_applied=not_applied)
    _tell(
        "  staged: {value}",
        value=outside_text.inline(', '.join(staged)) if staged else outside_text.own("nothing"))
    _tell("  record: {record}", record=trusted(rec_path, "place"))
    _tell("  next: sprint.py lane land --worktree {wt} --units {unit}",
          wt=trusted(shlex.quote(str(wt)), "place"), unit=unit)
    return 1 if code != 0 else 0


def _session_key() -> str:
    """The name of one session's lane record: its start in UTC to the microsecond, so a unit's
    records sort in the order they ran, and a random suffix, so no two runs share one."""
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    return f"{stamp}-{uuid.uuid4().hex[:8]}"


def run_readings(root: Path | str, unit: str,
                 run_id: str | None) -> list[tuple[dict | None, str | None]]:
    """The readings `lane return` prices `unit` from: one `(reading, why)` per session a lane of
    the unit ran (`run_reading`), in the order they ran, and [] where it has no lane record. Each
    reading's `source` is its own session's record, so returning the unit again replaces each
    session's delegated record rather than adding it twice, and a second session adds to the
    first rather than replacing it. A session that staged nothing is passed over once a later
    session of the unit staged work: that later session built what lands, and the no-op before
    it is not the unit's build."""
    paths = sorted((Path(root) / RUN_RECORDS / unit).glob("*.json"))
    staged = [_staged_of(path) for path in paths]
    return [run_reading(path, unit, run_id) for n, path in enumerate(paths)
            if staged[n] is not False or not any(later is True for later in staged[n + 1:])]


def _staged_of(path: Path) -> bool | None:
    """Whether the lane record at `path` staged any work: None where it cannot be read or keeps
    no `staged` list, so an unreadable record is never passed over as a no-op."""
    try:
        staged = json.loads(path.read_text(encoding="utf-8")).get("staged")
    except (OSError, UnicodeDecodeError, ValueError, AttributeError):
        return None
    return bool(staged) if isinstance(staged, list) else None


#: `sprint drive`'s review records, one `<unit>/<session>.json` each, kept apart from the lane
#: records so a review is never read as a builder's session or priced as one.
REVIEW_RECORDS = Path("sdlc-studio") / ".local" / "review-runs"


def record_review(root: Path | str, unit: str, harness: str, stamped: str | None,
                  carried: str | None, run_id: str | None) -> Path:
    """Write the record of one headless review `sprint drive` ran for `unit` under
    `REVIEW_RECORDS`: the reviewer effort the plan `stamped` and the effort its command
    `carried` (None where it carried none). Its path."""
    path = Path(root) / REVIEW_RECORDS / unit / f"{_session_key()}.json"
    sdlc_md.atomic_write(path, json.dumps({
        "unit": unit, "run_id": run_id, "harness": harness, "effort": carried,
        "effort_stamped": stamped}, indent=2) + "\n")
    return path


def review_effort_not_applied(root: Path | str, run_id: str | None) -> dict[str, list[str]]:
    """Each unit `sprint drive` reviewed in `run_id` under a stamp other than `inherit` whose
    review command carried no effort flag, with the harnesses that ran it, as
    `effort_not_applied` reads the lane records. A review stamped `inherit`, or not stamped,
    asked for nothing to carry and is not counted, and so is another run's review, whatever it
    was stamped: only a record whose `run_id` is `run_id` marks its unit as asked."""
    asked = set()
    for path in (Path(root) / REVIEW_RECORDS).glob("*/*.json"):
        try:
            rec = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, UnicodeDecodeError, ValueError):
            continue
        if not isinstance(rec, dict) or rec.get("run_id") != run_id:
            continue
        stamp = rec.get("effort_stamped")
        if stamp and stamp != EFFORT_INHERIT:
            asked.add(sdlc_md.norm_id(str(rec.get("unit") or path.parent.name)))
    return {u: h for u, h in effort_not_applied(root, run_id, REVIEW_RECORDS).items()
            if u in asked}


def effort_not_applied(root: Path | str, run_id: str | None,
                       records: Path = RUN_RECORDS) -> dict[str, list[str]]:
    """Each unit a headless lane ran in `run_id` whose command carried no effort flag, with the
    harnesses that ran it so: a lane record of the run whose `effort` is empty. A record written
    before the field was kept carried none either, since no headless command took the flag
    then. A record that cannot be read as UTF-8 JSON, or is another run's, is passed over, and a
    run with no id counts none: a record naming no run is no run's. `records` names the
    directory read, the lane records by default."""
    out: dict[str, list[str]] = {}
    if not run_id:
        return out
    for path in sorted((Path(root) / records).glob("*/*.json")):
        try:
            rec = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, UnicodeDecodeError, ValueError):
            continue
        if not isinstance(rec, dict) or rec.get("run_id") != run_id or rec.get("effort"):
            continue
        harness = str(rec.get("harness") or "an unnamed harness")
        unit = sdlc_md.norm_id(str(rec.get("unit") or path.parent.name))
        if harness not in out.setdefault(unit, []):
            out[unit].append(harness)
    return out


def run_reading(path: Path, unit: str, run_id: str | None) -> tuple[dict | None, str | None]:
    """One session's reading from its lane record at `path`: its usage, as
    {"tokens", "components", "source", "harness", "model"}, with the session's per-model
    components under `run_state.BY_MODEL` where the record keeps a `by_model` split, or
    (None, why) where the record is unreadable, another run's or unmetered. A record with no
    split, one written before the split was kept among them, carries none, and
    `record_delegated_tokens` books it under the one model it names. A split that does not sum
    to the session's own usage is refused with the record, so the unit's dollars and its priced
    tokens are never read from two different counts."""
    from lib import run_state  # noqa: PLC0415 - only a lane return prices a reading
    try:
        rec = json.loads(path.read_text(encoding="utf-8"))
        if rec.get("run_id") != run_id:
            return None, (f"{unit}'s lane run record {path.name} was written under another run "
                          f"({rec.get('run_id') or 'none'}), so it is not priced into this one")
        if not rec.get("metered"):
            return None, (f"{unit}'s lane run recorded at {path} is unmetered "
                          f"({rec.get('unmetered')}): "
                          f"{rec.get('reason')}, so its return records no priced cost")
        parts = _components(rec["usage"])
        split = rec.get("by_model")
        by_model = {str(m): _components(c) for m, c in split.items()} if split else None
    except (OSError, ValueError, TypeError, KeyError, AttributeError) as exc:
        return None, (f"{unit}'s lane run record {path} cannot be read ({exc}), so its return "
                      f"records no priced cost")
    tokens = parts["input"] + parts["output"] + parts["cache_write_5m"] + parts["cache_write_1h"]
    if tokens <= 0:
        return None, (f"{unit}'s lane run reports no input, output or cache write, so its "
                      f"return records no priced cost")
    if by_model and any(sum(c[k] for c in by_model.values()) != v for k, v in parts.items()):
        return None, (f"{unit}'s lane run record {path} cannot be read (its per-model split "
                      f"does not sum to the session's usage), so its return records no priced "
                      f"cost")
    return {"tokens": tokens, "components": parts, "source": str(path),
            "harness": rec.get("harness"), "model": rec.get("usage_model"),
            **({run_state.BY_MODEL: by_model} if by_model else {})}, None


def _components(u) -> dict:
    """One usage's counts as the priced components: its cache write split into the five-minute
    and one-hour parts."""
    hour = u.get("cache_write_1h") or 0
    return {"input": int(u["input"]), "output": int(u["output"]),
            "cache_write_5m": int(u["cache_write"]) - hour, "cache_write_1h": hour,
            "cache_read": int(u["cache_read"])}
