#!/usr/bin/env bash
# Run the push boundary gate on the gate host this clone configures (US1075, CR0635).
#
#   remote-gate.sh push --commit <sha> [--boundary push|release]
#       The local side, run by .githooks/pre-push when `git config sdlc.gateHost` names a host.
#       Sends exactly <sha>, with this clone's remote-tracking refs and tags, to a bare repository
#       on the host kept for this clone alone, then judges it there. Exits:
#         0  the host's gate passed          1  the host's gate refused
#         3  the connection failed            4  the host did not reach the gate (its setup, or
#         2  this script could not start         the preflight on its interpreter, refused)
#       Only 0 and 1 are a gate run whose duration the pre-push hook records.
#
#   remote-gate.sh push --commit <sha> --suite scripts|tools|all
#       The same, but the host runs the commit's own `tools/run-suite.sh <suite>` in place of the
#       gate (US1078): what tools/run-suite.sh sends when this clone names a host. 0 green, 1 red.
#
#   remote-gate.sh push --commit <sha> --release
#       The same, but the host runs the commit's own `gate.py --release --full`, the pre-tag gate with its
#       verify lane (US1114), so the release gate stops occupying this machine. 0 passed, 1 refused,
#       3 and 4 as above. Only on 0 is <sha>, in full, recorded green here through
#       `release_cut.py record-green --elsewhere`, which `tag-check` reads; a refusal or a failed connection
#       leaves sdlc-studio/.local/release-gate-green.json as it was, and 2 also means the green
#       could not be recorded. Four settings a local `gate.py --release` or its verifiers read
#       from this shell go with it: SDLC_VERIFY_TIMEOUT, SDLC_VERIFY_BATCH_TIMEOUT and SDLC_VERIFY_WORKERS, each
#       refused by name before anything connects unless it is a positive integer, and
#       SDLC_STUDIO_BOUNDARY_SUITE, so a `boundary_only` verifier gets the verdict it gets here.
#       One unset here is unset there, whatever the host's gate-env.sh sets.
#       The host's lock holds every other run there for as long as this one runs. The host's
#       preflight refuses with 4, before the gate starts, naming each missing release prerequisite
#       (Python 3.10, pdftotext: `gate_prereqs.py check --release`).
#
#   remote-gate.sh staged --test <module> [--test <module>]...
#       What the commit-msg hook runs when this clone names a host: the host runs only the named
#       test modules, through the tree's own `gate.py --run-tests`, against exactly the tree this
#       clone's index stages - the index GIT_INDEX_FILE names when it is set, as it is under
#       `git commit`. The tree is written from a copy of that index and wrapped as a commit on
#       HEAD that no ref here points at, so this clone's HEAD, index, working tree and refs are
#       left as they were, and neither an unstaged edit nor an untracked file goes with it. It is
#       sent and run as a push is, under the host's lock, but waits at most STAGED_LOCK_WAIT
#       seconds for that lock where a push waits as long as it takes: a commit is not held behind
#       a push's gate. Exits: 0 the selection passed, 1 it failed, whatever its own exit (its
#       output is relayed); 3 and 4 as above, and 5 when another run held the host's lock past
#       that wait, none of them a verdict on the tests; and 2 when it could not start, as when
#       the call names no module, or a module that may not travel: one starting with '-' or '/',
#       or holding anything but letters, digits, '.', '_', '-', '/' and ':'.
#
#   remote-gate.sh doctor
#       Whether the configured host can judge a push: git on its ssh PATH, Node and npm, and every
#       Python distribution on this clone's one prerequisite list (`requirements-dev.txt`, read by
#       tools/gate_prereqs.py) on the interpreter the gate would run. Exit 0 ready, 1 not, 3 when
#       the host could not be reached. `tools/enable-hooks.sh` runs it when a host is configured.
#
#   remote-gate.sh remote --clone <id> --commit <sha> --run <token>
#                         (--boundary <b> [--suite <s>] [--test <module>]...
#                          | --release [--carry NAME=VALUE]...)
#       The host side. Never installed on the host: `push` streams it from the PUSHED COMMIT's own
#       copy of this file, so the host always runs the version being judged.
#
# The host needs git on the PATH an ssh command sees, because the commit is received and checked
# out before anything else runs. Configuration, all in this clone's git config:
#   sdlc.gateHost     the host, as ssh names it (unset: the gate runs locally)
#   sdlc.gateSsh      the transport (default: ssh with BatchMode, a connect bound and a keepalive;
#                     a transport of your own carries its own bounds)
#   sdlc.gateCloneId  this clone's key on the host, written on first use
# A host may hold `~/sdlc-gate/gate-env.sh`, sourced before the gate runs, to put the Python and
# Node the gate needs on PATH. `SDLC_GATE_LOCAL=1` makes the pre-push hook run the gate locally instead.
#
# Runs on one host are serialised by a lock there, each in a directory of its own (US1076). The
# connection's stdin is held open for the whole run, so a push that goes away - interrupted,
# terminated, or its connection dropped - reaches the host as end-of-file, and the host stops the
# run's gate and removes its tree.
#
# The local side is written against bash builtins, git and python3 only: the hook's test fixtures
# run it on a PATH that holds nothing else.
set -uo pipefail

GATE_DIR="sdlc-gate"
# The longest one connection waits to be made, in seconds: every ssh this script runs carries it,
# so a host that drops packets silently fails a call (exit 3) after this, not after the kernel's
# own connect timeout of about two minutes.
CONNECT_TIMEOUT=10
# A connection that dies mid-run is given up after interval x count seconds of silence: a
# push's gate may run for a long while, so it keeps a patient 60 x 10; a commit's selection
# (`staged`) gives up after 15 x 4 = 60 seconds, then the caller runs the selection here.
PUSH_ALIVE_INTERVAL=60
PUSH_ALIVE_COUNT=10
STAGED_ALIVE_INTERVAL=15
STAGED_ALIVE_COUNT=4
default_ssh() {
  echo "ssh -o BatchMode=yes -o ConnectTimeout=$CONNECT_TIMEOUT -o ServerAliveInterval=$1 -o ServerAliveCountMax=$2"
}
DEFAULT_SSH="$(default_ssh "$PUSH_ALIVE_INTERVAL" "$PUSH_ALIVE_COUNT")"
TRANSPORT_FAILED=3
HOST_SETUP_FAILED=4
HOST_BUSY=5
# The most a commit's selection (`staged`) waits for the host's lock, in seconds, before it
# leaves with HOST_BUSY. A push, a suite and a release gate wait for as long as it takes.
STAGED_LOCK_WAIT=60
LOCK_TIMED_OUT=50     # flock's exit when that wait runs out: outside 64-78, the <sysexits.h>
                      # range flock reports its own failures in
SCRIPT_END="__REMOTE_GATE_SCRIPT_END__"
# The settings of a release gate's environment that travel to the host with it (US1114).
VERIFY_COUNTS=(SDLC_VERIFY_TIMEOUT SDLC_VERIFY_BATCH_TIMEOUT SDLC_VERIFY_WORKERS)
BOUNDARY_SWITCHES=(SDLC_STUDIO_BOUNDARY_SUITE)
staged=""             # set by `staged` alone: the one caller whose --test modules may go to a host

die() { echo "remote-gate: $1" >&2; exit "${2:-2}"; }

# carried_ok <name> <value>: whether this setting may travel to the host. A count must be a
# positive integer. A switch may be empty, which a gate reads as unset, and holds only letters,
# digits, '.', '-' and '_', so it cannot leave the quotes it travels in.
carried_ok() {
  case " ${VERIFY_COUNTS[*]} " in *" $1 "*) [[ $2 =~ ^[0-9]+$ && $2 =~ [1-9] ]]; return ;; esac
  case " ${BOUNDARY_SWITCHES[*]} " in *" $1 "*) [[ $2 =~ ^[A-Za-z0-9._-]*$ ]]; return ;; esac
  return 1
}

parse() {
  commit="" boundary="push" clone="" run="" suite="" release="" named="" carry=() tests=()
  while [ $# -gt 0 ]; do
    case "$1" in
      --commit) commit="${2:-}"; shift 2 ;;
      --boundary) boundary="${2:-}" named=1; shift 2 ;;
      --clone) clone="${2:-}"; shift 2 ;;
      --run) run="${2:-}"; shift 2 ;;
      --suite) suite="${2:-}"; shift 2 ;;
      --release) release=1; shift ;;
      --carry) carry+=("${2:-}"); shift 2 ;;
      --test) [ $# -ge 2 ] || die "--test needs a test module after it"; tests+=("$2"); shift 2 ;;
      *) die "unknown argument: $1" ;;
    esac
  done
  # A module travels inside single quotes on the host's command line, so it holds only what a
  # repository path or a pytest node id needs, and never starts with '-' or '/'.
  local module
  for module in "${tests[@]}"; do
    [[ $module =~ ^[A-Za-z0-9._][A-Za-z0-9._/:-]*$ ]] || die "--test needs a test module path, not '$module'"
  done
  case "$boundary" in push|release) ;; *) die "--boundary must be push or release, not '$boundary'" ;; esac
  case "$suite" in ""|scripts|tools|all) ;; *) die "--suite must be scripts, tools or all, not '$suite'" ;; esac
  [[ $commit =~ ^[0-9a-f]{7,64}$ ]] || die "--commit needs a commit id, not '$commit'"
  if [ -n "$release" ] && [ -n "$suite$named" ]; then
    die "--release runs gate.py --release --full, so it takes no --suite or --boundary"
  fi
  [ -z "$release" ] && [ "${#carry[@]}" -gt 0 ] && die "--carry goes only with --release"
  local setting
  for setting in "${carry[@]}"; do
    if [[ $setting != *=* ]] || ! carried_ok "${setting%%=*}" "${setting#*=}"; then
      die "--carry needs NAME=VALUE naming a setting the release gate reads, not '$setting'"
    fi
  done
}

transport_failed() {
  echo "remote-gate: the gate host $host could not judge commit $commit: $1." >&2
  # A selection's caller decides what runs in its place, so the staged mode says nothing of that.
  if [ "${#tests[@]}" -gt 0 ]; then
    echo "  Check that this clone reaches it: ssh $host true" >&2
    echo "  or run the selection on this machine: python3 .claude/skills/sdlc-studio/scripts/gate.py --run-tests ${tests[*]}" >&2
    exit "$TRANSPORT_FAILED"
  fi
  echo "  nothing ran locally in its place. Check that this clone reaches it: ssh $host true" >&2
  if [ -n "$suite" ]; then
    echo "  or run the suite on this machine: SDLC_GATE_LOCAL=1 tools/run-suite.sh $suite" >&2
  elif [ -n "$release" ]; then
    echo "  or run the release gate on this machine: python3 .claude/skills/sdlc-studio/scripts/gate.py --release --full" >&2
  else
    echo "  or run the gate on this machine for one push: SDLC_GATE_LOCAL=1 git push" >&2
  fi
  exit "$TRANSPORT_FAILED"
}

# The busy marker (US1369): while a push, suite or release gate runs here, this file in the
# clone's git common directory, which every worktree of the clone sees, holds this process's pid
# and start time as JSON, and `sprint lane land` waits on it before it starts its commit hooks. A
# commit's selection (`staged`) never writes it: a land's own hooks run one. It is removed on
# every exit, a failure or an interrupt included, but only while it still holds this pid, so a
# second gate's marker is left alone. Python does the write and the removal, being on the PATH
# this side runs on where `mv` and `rm` are not.
BUSY_MARKER="sdlc-gate-busy"
busy_marker() {
  python3 -c '
import json, os, subprocess, sys, tempfile, time
mode, pid = sys.argv[1], int(sys.argv[2])
common = subprocess.run(["git", "rev-parse", "--git-common-dir"], capture_output=True, text=True).stdout.strip()
path = os.path.join(os.path.abspath(common), sys.argv[3])
if mode == "set":
    fd, tmp = tempfile.mkstemp(dir=os.path.dirname(path), prefix=sys.argv[3] + ".")
    with os.fdopen(fd, "w") as out:
        json.dump({"pid": pid, "since": int(time.time())}, out)
    os.replace(tmp, path)
else:
    try:
        if json.load(open(path)).get("pid") == pid:
            os.remove(path)
    except (OSError, ValueError):
        pass
' "$1" "$$" "$BUSY_MARKER"
}

cmd_push() {
  parse "$@"
  [ "${#tests[@]}" -eq 0 ] || [ -n "$staged" ] \
    || die "--test goes with staged, which judges the staged tree: remote-gate.sh staged --test <module>"
  # The release gate's settings, judged before anything connects. One unset here is not sent.
  [ "${#carry[@]}" -eq 0 ] || die "--carry is the host side's: set the variable in this shell instead"
  local name
  if [ -n "$release" ]; then
    for name in "${VERIFY_COUNTS[@]}" "${BOUNDARY_SWITCHES[@]}"; do
      [[ -v $name ]] || continue
      if ! carried_ok "$name" "${!name}"; then
        case " ${VERIFY_COUNTS[*]} " in
          *" $name "*) die "$name must be a positive integer, not '${!name}': set a whole number above 0, or unset it for the gate's default" ;;
          *) die "$name may hold only letters, digits, '.', '-' and '_' to reach the host, not '${!name}'" ;;
        esac
      fi
      carry+=("$name=${!name}")
    done
  fi
  host="$(git config --get sdlc.gateHost || true)"
  [ -n "$host" ] || die "no gate host is configured: git config sdlc.gateHost <host>"
  [[ $host == -* ]] && die "sdlc.gateHost may not start with '-': '$host'"
  ssh_cmd="$(git config --get sdlc.gateSsh || true)"
  [ -n "$ssh_cmd" ] || { ssh_cmd="$DEFAULT_SSH"; [ -z "$staged" ] || ssh_cmd="$(default_ssh "$STAGED_ALIVE_INTERVAL" "$STAGED_ALIVE_COUNT")"; }
  commit="$(git rev-parse --verify -q "$commit^{commit}")" || die "no such commit in this clone: $commit"
  id="$(git config --get sdlc.gateCloneId || true)"
  if [ -z "$id" ]; then
    id="$(python3 -c 'import uuid; print(uuid.uuid4().hex[:16])')" || die "could not mint a clone id"
    git config sdlc.gateCloneId "$id" || die "could not record sdlc.gateCloneId"
  fi
  [[ $id =~ ^[A-Za-z0-9_-]+$ ]] || die "sdlc.gateCloneId may hold only letters, digits, '-' and '_': '$id'"
  run="$(python3 -c 'import uuid; print(uuid.uuid4().hex[:12])')" || die "could not mint a run id"
  local repo="$GATE_DIR/clones/$id.git"
  if [ -z "$staged" ]; then
    trap 'busy_marker clear' EXIT
    busy_marker set || die "could not write the gate's busy marker"
  fi

  # One bare repository per clone, so one clone's mirrored refs never narrow another's range,
  # prepared and listed in one call. The listing is what lets the send below DROP a tag or a
  # remote-tracking branch this clone has since deleted: without it the host's range and latest
  # tag follow everything this clone ever sent, not what it holds now.
  local host_refs rc
  host_refs="$($ssh_cmd -- "$host" "mkdir -p $GATE_DIR/clones && git init -q --bare $repo && git -C $repo for-each-ref --format='%(refname)' refs/remotes refs/tags" </dev/null)"
  rc=$?
  [ "$rc" -eq 255 ] && transport_failed "it could not be reached (the connection failed before the gate started)"
  if [ "$rc" -ne 0 ]; then
    echo "remote-gate: $host could not prepare this clone's repository (exit $rc): git must be on the PATH an ssh command sees there" >&2
    exit "$HOST_SETUP_FAILED"
  fi

  # Exactly the pushed commit, never HEAD or the working tree, under a ref of its own run so two
  # runs never fight over one, and with it this clone's remote-tracking refs and tags: without
  # them the host's pushed range widens to all of history and its latest-tag lookup fails.
  # `send-pack`, never `git push`, which would run this hook again.
  local refs=("$commit:refs/gate-runs/$run") ref
  local -A held=()
  while read -r ref; do
    [[ $ref == */HEAD ]] && continue
    refs+=("$ref:$ref")
    held[$ref]=1
  done < <(git for-each-ref --format='%(refname)' refs/remotes refs/tags)
  while read -r ref; do
    [ -n "$ref" ] && [ -z "${held[$ref]:-}" ] && refs+=(":$ref")
  done <<< "$host_refs"
  GIT_SSH_COMMAND="$ssh_cmd" git send-pack --force "$host:$repo" "${refs[@]}" >/dev/null 2>&1 \
    || transport_failed "the commit could not be sent (the connection failed before the gate started)"

  # The host side comes from the pushed commit's own copy of this file, and the connection's stdin
  # then stays open for the life of the run: a feeder writes the script and its end marker, then
  # waits for as long as this process lives. When this push goes away for any reason, the feeder
  # goes with it, the host reads end-of-file, and it stops the run.
  local script
  script="$(git show "$commit:tools/remote-gate.sh")" \
    || die "commit $commit carries no tools/remote-gate.sh, so its host side cannot run"
  local feed_fd feeder_pid ssh_pid=""
  exec {feed_fd}< <(REMOTE_GATE_SCRIPT="$script" REMOTE_GATE_END="$SCRIPT_END" exec python3 -c '
import os, sys, time
sys.stdout.write(os.environ["REMOTE_GATE_SCRIPT"] + "\n" + os.environ["REMOTE_GATE_END"] + "\n")
sys.stdout.flush()
parent = os.getppid()
while os.getppid() == parent:
    time.sleep(1)
')
  feeder_pid=$!
  trap 'kill "$feeder_pid" ${ssh_pid:+"$ssh_pid"} 2>/dev/null; exit 130' INT TERM HUP
  local job_args=" --boundary '$boundary'" setting
  [ -n "$suite" ] && job_args+=" --suite '$suite'"
  for setting in "${tests[@]}"; do job_args+=" --test '$setting'"; done
  if [ -n "$release" ]; then
    job_args=" --release"
    for setting in "${carry[@]}"; do job_args+=" --carry '$setting'"; done
  fi
  $ssh_cmd -- "$host" \
    "t=\$(mktemp) || exit 2; while IFS= read -r l; do [ \"\$l\" = $SCRIPT_END ] && break; printf '%s\n' \"\$l\"; done > \"\$t\"; bash \"\$t\" remote --clone '$id' --commit '$commit' --run '$run'$job_args; rc=\$?; rm -f \"\$t\"; exit \$rc" \
    <&"$feed_fd" 1>&2 &
  ssh_pid=$!
  exec {feed_fd}<&-
  wait "$ssh_pid"
  rc=$?
  kill "$feeder_pid" 2>/dev/null
  trap - INT TERM HUP
  [ "$rc" -eq 255 ] && transport_failed "the connection failed while it ran"
  local ran="the gate"
  [ -n "$suite" ] && ran="the $suite suite"
  [ -n "$release" ] && ran="the release gate"
  [ "${#tests[@]}" -gt 0 ] && ran="the selected test modules"
  if [ "$rc" -eq "$HOST_SETUP_FAILED" ]; then
    echo "remote-gate: $host did not run $ran for commit $commit - see the host's output above." >&2
  elif [ "$rc" -eq "$HOST_BUSY" ]; then
    echo "remote-gate: $host is busy: another run held its gate lock past ${STAGED_LOCK_WAIT}s, so $ran did not run there." >&2
  elif [ "$rc" -ne 0 ] && [ "${#tests[@]}" -gt 0 ]; then
    echo "remote-gate: the selected test modules were red on $host for the staged tree (commit $commit) - see the host's output above." >&2
  elif [ "$rc" -ne 0 ] && [ -n "$suite" ]; then
    echo "remote-gate: the $suite suite was red on $host for commit $commit - see the host's output above." >&2
  elif [ "$rc" -ne 0 ] && [ -n "$release" ]; then
    echo "remote-gate: $host's release gate refused commit $commit - see the host's output above. No green was recorded." >&2
    echo "  re-run it on the host: bash tools/remote-gate.sh push --commit $commit --release" >&2
  elif [ -n "$release" ]; then
    # Green only here, on the pass the host's exit reports, and for the commit it judged.
    local top
    if ! top="$(git rev-parse --show-toplevel)" \
        || ! python3 "$top/.claude/skills/sdlc-studio/scripts/release_cut.py" --root "$top" record-green --elsewhere --commit "$commit" 1>&2; then
      die "$host's release gate passed commit $commit, but its green could not be recorded here"
    fi
  elif [ "$rc" -ne 0 ]; then
    echo "remote-gate: $host refused commit $commit at the $boundary boundary - see the host's output above." >&2
    echo "  re-run it on the host: bash tools/remote-gate.sh push --commit $commit --boundary $boundary" >&2
  fi
  return "$rc"
}

cmd_staged() {
  local -a picked=()
  while [ $# -gt 0 ]; do
    case "$1" in
      --test) [ $# -ge 2 ] || die "--test needs a test module after it"; picked+=(--test "$2"); shift 2 ;;
      *) die "unknown argument: $1" ;;
    esac
  done
  [ "${#picked[@]}" -gt 0 ] || die "staged names no test module to run: pass --test <module> for each one selected"
  # The tree, written from a COPY of the index: a write-tree records its trees back into the index
  # it reads, which here is this clone's own, or under `git commit -a` or a commit of named paths
  # the lock file git commits from. Python makes, copies and removes the scratch file, because
  # this side runs on a PATH holding only git, bash and python3.
  local index tree sent
  local -a parent=()
  index="$(git rev-parse --git-path index)"       # the one GIT_INDEX_FILE names, when it is set
  tree="$(python3 -c '
import os, shutil, subprocess, sys, tempfile
fd, scratch = tempfile.mkstemp(prefix="remote-gate-index.")
os.close(fd)
try:
    shutil.copyfile(sys.argv[1], scratch)
    out = subprocess.run(["git", "write-tree"], env={**os.environ, "GIT_INDEX_FILE": scratch},
                         stdout=subprocess.PIPE, text=True)
finally:
    for path in (scratch, scratch + ".lock"):
        if os.path.exists(path):
            os.remove(path)
print(out.stdout.strip())
raise SystemExit(out.returncode)
' "$index")" || die "could not write the tree staged in $index"
  # A commit on HEAD (none, before the first commit) that no ref here points at, under an identity
  # of its own, so a clone with no identity configured can still send it.
  git rev-parse -q --verify HEAD >/dev/null && parent=(-p HEAD)
  sent="$(GIT_AUTHOR_NAME=remote-gate GIT_AUTHOR_EMAIL=remote-gate@localhost \
      GIT_COMMITTER_NAME=remote-gate GIT_COMMITTER_EMAIL=remote-gate@localhost \
      git commit-tree "$tree" "${parent[@]}" -m "remote-gate: the staged tree, judged on the gate host")" \
    || die "could not wrap the staged tree as a commit to send"
  staged=1
  cmd_push --commit "$sent" "${picked[@]}"
}

cmd_remote() {
  die() { echo "remote gate: $1" >&2; exit "$HOST_SETUP_FAILED"; }
  parse "$@"
  [[ $clone =~ ^[A-Za-z0-9_-]+$ ]] || die "--clone needs this clone's id, not '$clone'"
  [[ $run =~ ^[A-Za-z0-9]+$ ]] || die "--run needs this run's id, not '$run'"
  local base="$HOME/$GATE_DIR" here
  here="$(uname -n)"
  local repo="$base/clones/$clone.git" state="$base/local/$clone"
  # shellcheck disable=SC1091 # the host's own environment file, when it keeps one
  [ -f "$base/gate-env.sh" ] && . "$base/gate-env.sh"
  mkdir -p "$state" "$base/runs" "$base/node" || die "cannot create $base on $here"

  # This run's own directory, made before anything waits, so a second run of the same commit
  # never shares or removes the first one's tree.
  run_dir="$base/runs/$run"
  mkdir "$run_dir" || die "run $run already has a directory on $here"
  wt="$run_dir/tree" gate_pid="" lock_pid="" watch_pid="" tee_pid=""
  cleanup() {
    [ -n "$watch_pid" ] && kill "$watch_pid" 2>/dev/null
    [ -n "$lock_pid" ] && kill "$lock_pid" 2>/dev/null
    if [ -n "$gate_pid" ] && kill -0 "$gate_pid" 2>/dev/null; then
      kill -TERM -- "-$gate_pid" 2>/dev/null
      wait "$gate_pid" 2>/dev/null
    fi
    # A run stopped before its own bounded wait for the copy to the log ended: a process the gate
    # orphaned may still hold the pipe, so the tee is ended here, or it would hold the pusher's
    # channel open for that process's life. The pipe goes with the run's directory below.
    if [ -n "$tee_pid" ]; then
      kill "$tee_pid" 2>/dev/null
      wait "$tee_pid" 2>/dev/null
    fi
    cd "$base" || return
    [ -L "$wt/node_modules" ] && unlink "$wt/node_modules"
    [ -L "$wt/sdlc-studio/.local" ] && unlink "$wt/sdlc-studio/.local"
    rm -rf "$run_dir"
    git -C "$repo" worktree prune
    git -C "$repo" update-ref -d "refs/gate-runs/$run" 2>/dev/null
  }
  trap cleanup EXIT
  trap 'exit 130' INT TERM HUP

  # The pusher holds this connection's stdin open for the life of the run. End-of-file means it
  # has gone - interrupted, terminated or disconnected - so the run stops rather than finishing
  # for nobody. Its stdin is named explicitly, because a background job's is /dev/null otherwise,
  # and its stdout and stderr go nowhere, so it never holds the session open.
  python3 -c 'import os, signal, sys
sys.stdin.buffer.read()
os.kill(int(sys.argv[1]), signal.SIGTERM)' "$$" <&0 >/dev/null 2>&1 &
  watch_pid=$!

  # One run at a time on this host. A waiting run says so, and names the run it waits for. A
  # commit's selection waits at most STAGED_LOCK_WAIT seconds, then leaves with HOST_BUSY, which
  # its caller reads as no verdict; every other run waits for as long as the lock is held.
  exec 9>"$base/run.lock"
  if ! flock -n 9; then
    local -a bound=()
    local waits="waiting for"
    if [ "${#tests[@]}" -gt 0 ]; then
      bound=(-E "$LOCK_TIMED_OUT" -w "$STAGED_LOCK_WAIT") waits="waiting up to ${STAGED_LOCK_WAIT}s for"
    fi
    echo "remote gate: $waits the run holding $here's gate lock: $(cat "$base/run.holder" 2>/dev/null || echo unknown)"
    flock "${bound[@]}" 9 &
    lock_pid=$!
    wait "$lock_pid"
    local took=$?
    lock_pid=""
    if [ "$took" -eq "$LOCK_TIMED_OUT" ]; then
      echo "remote gate: $here is busy: the run above held its gate lock past ${STAGED_LOCK_WAIT}s, so the selection did not run here"
      exit "$HOST_BUSY"
    fi
    [ "$took" -eq 0 ] || die "could not take $here's gate lock"
  fi
  echo "run $run, commit $commit, clone $clone, since $(date -u +%Y-%m-%dT%H:%M:%SZ)" > "$base/run.holder"

  # node_modules, cached per package-lock: two suite modules refuse to collect without markdownlint.
  local node_dir=""
  if lock_json="$(git -C "$repo" show "$commit:package-lock.json" 2>/dev/null)" && [ -n "$lock_json" ]; then
    local lock_sum
    lock_sum="$(printf '%s' "$lock_json" | sha256sum | cut -c1-16)"
    node_dir="$base/node/$lock_sum"
    if [ ! -d "$node_dir/node_modules" ]; then
      mkdir -p "$node_dir" && git -C "$repo" show "$commit:package.json" > "$node_dir/package.json" \
        && printf '%s' "$lock_json" > "$node_dir/package-lock.json" \
        && (cd "$node_dir" && npm ci --silent --no-audit --no-fund) \
        || { rm -rf "$node_dir"; die "npm ci failed on $here for package-lock $lock_sum"; }
    fi
  fi

  git -C "$repo" -c core.hooksPath=/dev/null worktree add -q --detach "$wt" "$commit" \
    || die "cannot check out $commit on $here"
  [ -n "$node_dir" ] && ln -s "$node_dir/node_modules" "$wt/node_modules"
  mkdir -p "$wt/sdlc-studio" && ln -s "$state" "$wt/sdlc-studio/.local"
  cd "$wt" || die "cannot enter $wt"
  # What runs: the boundary gate, with --suite the commit's own run-suite.sh (US1078), or with
  # --release the commit's own release gate (US1114), its output all on the pusher's stderr.
  # A boundary run's whole output is kept in $state/boundary-last.log, outside the run's directory
  # that the cleanup removes, and truncated only by the next boundary run for this clone (BG1514).
  # The log the gate writes itself, boundary-suite-last.log, is the full suite's alone, so a lane
  # that is not the suite left a refusal naming a file nobody wrote.
  local keep_log="$state/boundary-last.log"
  local what="the $boundary boundary gate" job_log="at $keep_log"
  local doing="judging $commit at --boundary $boundary"
  local -a job=(python3 .claude/skills/sdlc-studio/scripts/gate.py --boundary "$boundary")
  if [ -n "$suite" ]; then
    what="the $suite suite" job_log="under $state/suite-logs, named above" keep_log=""
    doing="running the $suite suite on $commit"
    job=(bash tools/run-suite.sh "$suite")
    export SDLC_GATE_LOCAL=1          # the suite runs HERE: never sent on to a host of its own
  elif [ -n "$release" ]; then
    what="the release gate" job_log="" keep_log="" doing="judging $commit with gate.py --release --full"
    # --full always: the host keeps its .local between runs, so without it a later gate would run
    # only the criteria the changed files reach, and the green recorded for the tag would not say so.
    job=(python3 .claude/skills/sdlc-studio/scripts/gate.py --release --full)
  # With --test, a commit's selection: the named modules alone, as the commit hook runs them.
  elif [ "${#tests[@]}" -gt 0 ]; then
    what="the selected test modules" job_log="" keep_log=""
    doing="running ${#tests[@]} selected test module(s) on $commit"
    job=(python3 .claude/skills/sdlc-studio/scripts/gate.py --root . --run-tests "${tests[@]}")
    export SDLC_GATE_LOCAL=1          # the selection runs HERE: never sent on to a host of its own
  # The boundary gate runs inside the commit's green-run noise gate, as the pre-push hook runs it
  # locally: what a passing test printed under pytest's capture is held to CI's noise budget.
  elif [ -f tools/run-suite.sh ] && [[ "$(< tools/run-suite.sh)" == *"--noise-gate"* ]]; then
    job=(bash tools/run-suite.sh --noise-gate "${job[@]}")
  else
    echo "remote gate: commit $commit carries no green-run noise gate (tools/run-suite.sh --noise-gate), so what its passing tests print is not judged"
  fi
  echo "remote gate: $here $doing with $(python3 --version 2>&1), load $(cut -d' ' -f1-3 /proc/loadavg 2>/dev/null || echo unknown)"

  # US1005's preflight, on THIS host's interpreter: the one that will run the suite. Before the
  # release gate it also checks what that gate's criteria run, Python 3.10 and pdftotext (BG1220).
  local -a prereq_scope=(--refusing --host)
  [ -n "$release" ] && prereq_scope+=(--release)
  if [ -f tools/gate_prereqs.py ]; then
    if ! python3 tools/gate_prereqs.py check "${prereq_scope[@]}"; then
      echo "remote gate: refused before $what runs: $here lacks a prerequisite marked REFUSES above"
      exit "$HOST_SETUP_FAILED"
    fi
  fi

  # The gate in a session of its own, waited on rather than run in the foreground: a signal then
  # reaches this script at once, and the cleanup stops the gate's whole process group. A
  # background job of a shell without job control starts with SIGINT and SIGQUIT IGNORED, and every
  # process it starts inherits that, so a suite test that interrupts a hook it runs could not; the
  # gate is execed with both back at their defaults. SIGPIPE and SIGXFSZ go back too: the Python
  # that execs the gate ignores both at its own start, and an ignored signal survives exec.
  # A boundary gate or a suite runs its `boundary_only` tests. A commit's selection does not,
  # whatever the host's gate-env.sh sets, as the commit hook's own run leaves them to the push. The
  # release gate instead gets the four carried settings as the pusher has them, set or unset, so
  # it reads them as a local `gate.py --release` there would.
  if [ -n "$release" ]; then
    unset "${VERIFY_COUNTS[@]}" "${BOUNDARY_SWITCHES[@]}"
    local setting
    for setting in "${carry[@]}"; do export "${setting?}"; done
  elif [ "${#tests[@]}" -gt 0 ]; then
    unset SDLC_STUDIO_BOUNDARY_SUITE
  else
    export SDLC_STUDIO_BOUNDARY_SUITE=1
  fi
  local t0=$SECONDS rc
  local launcher='import os, signal, sys
for sig in (signal.SIGINT, signal.SIGQUIT, signal.SIGPIPE, signal.SIGXFSZ):
    signal.signal(sig, signal.SIG_DFL)
os.execvp(sys.argv[1], sys.argv[1:])'
  if [ -n "$keep_log" ]; then
    # The output goes through a named pipe to a tee that copies it to the kept log, so the pusher
    # still sees it as it is written and the log is whole whatever the gate prints.
    local out_fifo="$run_dir/gate-output"
    mkfifo "$out_fifo" || die "cannot make $out_fifo on $here"
    tee -- "$keep_log" < "$out_fifo" &
    tee_pid=$!
    setsid python3 -c "$launcher" "${job[@]}" > "$out_fifo" 2>&1 &
  else
    setsid python3 -c "$launcher" "${job[@]}" &
  fi
  gate_pid=$!
  wait "$gate_pid"
  rc=$?
  gate_pid=""
  if [ -n "$tee_pid" ]; then
    # The tee ends when the last writer closes the pipe; a process the gate orphaned may hold it
    # open, so the wait is bounded.
    local waited
    for waited in $(seq 50); do kill -0 "$tee_pid" 2>/dev/null || break; sleep 0.1; done
    kill "$tee_pid" 2>/dev/null
    wait "$tee_pid" 2>/dev/null
    tee_pid=""
  fi
  echo "remote gate: exit $rc after $((SECONDS - t0))s"
  [ "$rc" -ne 0 ] && [ -n "$job_log" ] && echo "remote gate: the full log is on $here $job_log"
  # A suite run, a selection or a release gate is green or red and nothing else: its own exit 4
  # (pytest's usage error) must not reach the pusher as 4, which there means this host's setup
  # refused before anything ran, nor its 255 as a dropped connection.
  { [ -n "$suite$release" ] || [ "${#tests[@]}" -gt 0 ]; } && [ "$rc" -ne 0 ] && rc=1
  exit "$rc"
}

cmd_doctor() {
  local host ssh_cmd file rc
  host="$(git config --get sdlc.gateHost || true)"
  [ -n "$host" ] || die "no gate host is configured: git config sdlc.gateHost <host>"
  [[ $host == -* ]] && die "sdlc.gateHost may not start with '-': '$host'"
  ssh_cmd="$(git config --get sdlc.gateSsh || true)"
  [ -n "$ssh_cmd" ] || ssh_cmd="$DEFAULT_SSH"
  for file in tools/remote-gate.sh tools/gate_prereqs.py requirements-dev.txt; do
    git cat-file -e "HEAD:$file" 2>/dev/null || die "HEAD carries no $file to check the host against"
  done
  echo "remote-gate doctor: checking $host (sdlc.gateHost) against this clone's prerequisite list" >&2
  # The checker and the one list travel with the doctor, from this clone's HEAD - the list a push
  # from here would be judged against - so the host needs nothing of this repository installed.
  # Judged by ssh's exit alone: an archive cut short by a connection that failed is not a fault.
  git archive --format=tar HEAD tools/remote-gate.sh tools/gate_prereqs.py requirements-dev.txt \
    | $ssh_cmd -- "$host" \
      "d=\$(mktemp -d) || exit 4; tar -x -C \"\$d\" || exit 4; cd \"\$d\" && bash tools/remote-gate.sh host-doctor </dev/null; rc=\$?; cd /; rm -rf \"\$d\"; exit \$rc" 1>&2
  rc=${PIPESTATUS[1]}
  if [ "$rc" -eq 255 ]; then
    echo "remote-gate doctor: $host could not be reached (the connection failed) - try: ssh $host true" >&2
    return "$TRANSPORT_FAILED"
  fi
  if [ "$rc" -eq 0 ]; then
    echo "remote-gate doctor: $host is ready to judge a push" >&2
    return 0
  fi
  echo "remote-gate doctor: $host is NOT ready to judge a push - fix what is named above" >&2
  return 1
}

cmd_host_doctor() {
  local here problems=0 tool
  here="$(uname -n)"
  # git first, on the PATH an ssh command sees: a push's commit is received before gate-env.sh runs.
  if ! command -v git >/dev/null 2>&1; then
    echo "  git is not on $here's ssh PATH - a push cannot be received; install git there"
    problems=1
  fi
  # shellcheck source=/dev/null # the host's own environment file, when it keeps one
  [ -f "$HOME/$GATE_DIR/gate-env.sh" ] && . "$HOME/$GATE_DIR/gate-env.sh"
  for tool in node npm; do
    command -v "$tool" >/dev/null 2>&1 || {
      echo "  $tool is not on $here's PATH - the gate's markdownlint is installed with npm ci; put it on the PATH, or in ~/$GATE_DIR/gate-env.sh"
      problems=1
    }
  done
  if ! command -v python3 >/dev/null 2>&1; then
    echo "  python3 is not on $here's PATH - the gate cannot run; put it on the PATH, or in ~/$GATE_DIR/gate-env.sh"
    exit 1
  fi
  # The one list, read by the one checker, less gh: the red-main read runs on the pusher. The
  # other tools are optional on a host (rg; markdownlint comes from npm ci), so they are notes.
  python3 - <<'PY' || problems=1
import sys
from pathlib import Path
sys.path.insert(0, "tools")
import gate_prereqs
tools = {tool[0] for tool in gate_prereqs.TOOLS}
gaps = gate_prereqs.gaps(Path("."), host=True)
notes = [g for g in gaps if g.split(" ", 1)[0] in tools]
missing = [g for g in gaps if g not in notes]
for line in missing:
    print(f"  {line}")
for line in notes:
    print(f"  note: {line}")
print(f"  {sys.executable} {sys.version.split()[0]}")
raise SystemExit(1 if missing else 0)
PY
  if [ "$problems" -eq 0 ]; then
    echo "remote gate doctor: $here has what a push needs"
  else
    echo "remote gate doctor: $here lacks what is named above"
  fi
  exit "$problems"
}

case "${1:-}" in
  push) shift; cmd_push "$@" ;;
  staged) shift; cmd_staged "$@" ;;
  doctor) shift; cmd_doctor "$@" ;;
  host-doctor) shift; cmd_host_doctor "$@" ;;
  remote) shift; cmd_remote "$@" ;;
  *) echo "usage: remote-gate.sh push --commit <sha> [--boundary push|release | --suite scripts|tools|all | --release] | staged --test <module> [--test <module>]... | doctor" >&2; exit 2 ;;
esac
