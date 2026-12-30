"""The `security-scan` gate lane: the security scanners a project names, run over its files.

`gate.scanners` maps a name to a command and `gate.scanner_timeout_seconds` bounds each run of
one, both read from the project's own config. A command is split as a shell would split it and run
with no shell, from the root; a `{files}` word stands for the files in scope, one argument each.

A scanner that did not run is never a pass, and neither is a file list git could not give. What a
scanner prints may hold the secret it found, so it is never printed: it is kept under
`sdlc-studio/.local/scanners/`, a folder that ignores itself, readable by its owner only.
"""
from __future__ import annotations

import contextlib
import hashlib
import math
import os
import re
import shlex
import shutil
import signal
import stat
import subprocess
from pathlib import Path

from lib import sdlc_md

LANE = "security-scan"
KEY = "gate.scanners"
TIMEOUT_KEY = "gate.scanner_timeout_seconds"
DEFAULT_TIMEOUT = 300
LOG_DIR = "sdlc-studio/.local/scanners"
FILES = "{files}"

#: The scopes a run asks for: a commit's, a push's, or every tracked file.
PLAIN, PUSH, ALL = "plain", "push", "all"

#: The most bytes of file names on one command line; Windows allows far fewer characters.
ARG_LIMIT = 30_000 if os.name == "nt" else 100_000
_NAMED = 5      # file names listed in the lane's detail before the rest are counted


def _setting(root: str) -> object:
    return sdlc_md.project_override(root, KEY, None)


def unreadable(root: str) -> bool:
    """Whether the settings file cannot be read or parsed and may name scanners: its raw text
    has a `scanners` key, or cannot be had at all. Read as unset, its scanners would pass."""
    path = Path(root) / "sdlc-studio" / ".config.yaml"
    if not path.exists() or not sdlc_md.config_unparseable(path):
        return False
    try:
        raw = path.read_bytes().decode("utf-8-sig", "replace")
    except OSError:
        return True
    return re.search(r"""(^|[{,])[ \t]*["']?scanners["']?[ \t]*:""", raw, re.M) is not None


def configured(root: str) -> bool:
    """Whether the project set `gate.scanners` to anything at all, a mistake included, or has a
    settings file that may set it and cannot be read."""
    if unreadable(root):
        return True
    value = _setting(root)
    return value is not None and value != {}


def timeout_seconds(root: str) -> float:
    """The ceiling on each run of a scanner; a value that is no positive number is the default."""
    raw = sdlc_md.project_override(root, TIMEOUT_KEY, None)
    try:
        value = DEFAULT_TIMEOUT if isinstance(raw, bool) else float(raw)
    except (TypeError, ValueError, OverflowError):
        return DEFAULT_TIMEOUT
    return value if math.isfinite(value) and value > 0 else DEFAULT_TIMEOUT


def commands(value: object) -> tuple[list[tuple[str, list[str]]], list[str]]:
    """`([(name, words)], [what is wrong])` for a configured `gate.scanners`."""
    if not isinstance(value, dict):
        return [], [f"{KEY} is not a mapping of scanner names to commands"]
    found, wrong = [], []
    for name, command in value.items():
        if not isinstance(name, str) or not name.strip():
            wrong.append(f"{KEY} holds a name that is not a non-empty string")
            continue
        shown = sdlc_md.shown(name)
        if not isinstance(command, str) or not command.strip():
            wrong.append(f"{shown}: NOT RUN: its command is not a non-empty string")
            continue
        try:
            words = shlex.split(command)
        except ValueError as exc:
            wrong.append(f"{shown}: NOT RUN: its command cannot be split ({exc})")
            continue
        if not words or not words[0]:
            wrong.append(f"{shown}: NOT RUN: its command names no program")
        elif FILES in words[0] or any(FILES in w and w != FILES for w in words):
            wrong.append(f"{shown}: NOT RUN: {FILES} must be a word of its own, after the program")
        else:
            found.append((name, words))
    return found, wrong


# --- which files ------------------------------------------------------------------------------

def _git(root: Path, *args: str) -> list[str] | None:
    """The NUL-separated names `git <args>` prints from `root`, or None when git cannot answer."""
    env = None
    if not (root / ".git").exists():
        # below the top, a hook's GIT_DIR alone makes git take the root for the whole tree
        env = {k: v for k, v in os.environ.items() if k != "GIT_DIR"}
    try:
        done = subprocess.run(["git", *args], cwd=str(root), env=env, stdin=subprocess.DEVNULL,
                              capture_output=True, timeout=60)
    except (OSError, subprocess.SubprocessError):
        return None
    if done.returncode != 0:
        return None
    return list(dict.fromkeys(os.fsdecode(n) for n in done.stdout.split(b"\0") if n))


def _diff(root: Path, *args: str) -> list[str] | None:
    return _git(root, "diff", "--name-only", "--no-renames", "--relative", "-z", *args)


def _regular(path: Path) -> bool:
    """A file of its own: not a folder (a submodule), a link or a missing path."""
    try:
        return stat.S_ISREG(path.lstat().st_mode)
    except OSError:
        return False


def _present(root: Path, names: list[str]) -> list[str]:
    return [n for n in names if _regular(root / n)]


def _tree_changes(root: Path) -> list[str] | None:
    """What the working tree changes against HEAD, with its untracked files."""
    changed = _diff(root, "HEAD")
    others = _git(root, "ls-files", "-z", "--others", "--exclude-standard")
    if changed is None or others is None:
        return None
    return list(dict.fromkeys(changed + others))


def _listed(names: list[str]) -> str:
    shown = ", ".join(sdlc_md.shown(n.encode("utf-8", "backslashreplace").decode("utf-8"))
                      for n in names[:_NAMED])
    return shown + (f" (+{len(names) - _NAMED} more)" if len(names) > _NAMED else "")


class Scope:
    """The files a run reads: `files` (None where git cannot list them), `label` saying which
    they are, `missing` (files git holds that are not files on disk, so unread) and `differs`
    (staged, changed again on disk); `outside` counts those a sparse checkout leaves out."""

    def __init__(self, files: list[str] | None, label: str,
                 missing: list[str] | None = None, differs: list[str] | None = None,
                 outside: int = 0) -> None:
        self.files, self.label = files, label
        self.missing, self.differs = missing or [], differs or []
        self.outside = outside


def _index(root: Path) -> tuple[list[str], set[str]] | None:
    """`(every path git tracks, those it holds as a regular file)`, or None."""
    entries = _git(root, "ls-files", "-s", "-z")
    if entries is None:
        return None
    pairs = [entry.split("\t", 1) for entry in entries]
    return ([name for _, name in pairs],
            {name for info, name in pairs if info.startswith("100")})


def _unread(root: Path, names: list[str], regular: set[str]) -> tuple[list[str], int]:
    """Of the `names` git holds as regular files and are not regular files on disk: those that
    should be, and how many a sparse checkout leaves out (absent and marked skip-worktree)."""
    gone = [n for n in names if n in regular and not _regular(root / n)]
    tagged = (_git(root, "ls-files", "-t", "-z") or []) if gone else []
    skipped = {entry[2:] for entry in tagged if entry.startswith("S ")}
    sparse = {n for n in gone if n in skipped and not os.path.lexists(root / n)}
    return [n for n in gone if n not in sparse], len(sparse)


def _tracked(root: Path, why: str = "", strict: bool = False) -> Scope:
    """Every tracked file. `strict` (a push or a release) counts one gone from disk as unread."""
    index = _index(root)
    listed = None if index is None else list(dict.fromkeys(index[0]))
    if not listed:
        return Scope(None, "git could not list the files" if listed is None
                     else "git lists no tracked file under the root")
    files = _present(root, [n for n in listed if n in index[1]])
    missing, outside = _unread(root, listed, index[1])
    return Scope(files, f"{why}{len(files)} tracked file(s)", missing if strict else None,
                 outside=outside)


def _staged_scope(root: Path) -> Scope | None:
    """The staged files; None when nothing at all is staged."""
    anything = _git(root, "diff", "--cached", "--name-only", "--no-renames", "-z")
    if anything is None:
        return _tracked(root, "git could not say what is staged: ")
    if not anything:
        return None
    kept = _diff(root, "--cached", "--diff-filter=d")
    index = _index(root)
    if kept is None or index is None:
        return _tracked(root, "git could not say what is staged: ")
    # one a sparse checkout leaves out is missing too: this commit changes it and nothing read it
    missing = [n for n in kept if n in index[1] and not _regular(root / n)]
    files = _present(root, [n for n in kept if n in index[1]])
    unstaged = set(_diff(root) or [])
    if not kept:
        every = _diff(root, "--cached")
        return Scope([], "staged deletions only, nothing to scan" if every
                     else "nothing staged under this root, nothing to scan")
    return Scope(files, f"{len(files)} staged file(s)", missing,
                 [n for n in files if n in unstaged])


def scope_of(root: Path, scope: str) -> Scope:
    """The files a `scope` run reads. An unanswered probe widens to every tracked file."""
    if scope == PLAIN:
        staged = _staged_scope(root)
        if staged is not None:
            return staged
        changed = _tree_changes(root)
        if changed is None:
            return _tracked(root, "git could not say what changed: ")
        files = _present(root, changed)
        if files:
            return Scope(files, f"{len(files)} file(s) changed in the working tree")
    if scope == PUSH:
        # `-c` lists what a merge changed against every parent, such as a resolved conflict
        pushed = _git(root, "-c", "log.showRoot=true", "log", "--no-show-signature", "-c", "--format=", "--name-only",
                      "--no-renames", "--relative", "-z", "HEAD", "--not", "--remotes")
        changed = _tree_changes(root)
        index = _index(root)
        if pushed is None or changed is None or index is None:
            return _tracked(root, "git could not say what is pushed: ", strict=True)
        named = list(dict.fromkeys(pushed + changed))
        files = _present(root, named)
        if pushed and files:
            missing, outside = _unread(root, named, index[1])
            return Scope(files, f"{len(files)} file(s) changed by the commits to push "
                                "or by this tree", missing, outside=outside)
    return _tracked(root, strict=scope != PLAIN)


# --- running ----------------------------------------------------------------------------------

def parts(files: list[str], limit: int) -> list[list[str]]:
    """`files` as arguments, in runs of at most `limit` bytes; a lone longer one runs alone."""
    out: list[list[str]] = []
    size = 0
    for name in files:
        arg = f"./{name}" if name.startswith("-") else name
        cost = len(subprocess.list2cmdline([arg]) if os.name == "nt" else os.fsencode(arg)) + 1
        if not out or size + cost > limit:
            out.append([])
            size = 0
        out[-1].append(arg)
        size += cost
    return out


def _program(word: str, root: Path) -> str | None:
    """`word` resolved to an executable, relative paths and PATH entries against `root`."""
    if "/" in word or os.sep in word:
        return shutil.which(str(root / word))
    path = os.environ.get("PATH", os.defpath)
    return shutil.which(word, path=os.pathsep.join(
        str(root / entry) for entry in path.split(os.pathsep)))


def _private(path: Path) -> int:
    """A descriptor on a new file at `path` only its owner can read. Whatever stood there, a
    link included, is removed and never written through."""
    path.unlink(missing_ok=True)
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_NOFOLLOW", 0), 0o600)
    if hasattr(os, "fchmod"):
        os.fchmod(fd, 0o600)
    return fd


def log_folder(root: Path) -> tuple[Path | None, str]:
    """`(folder, "")` once it is ready to hold output, else `(None, why)`. The last run's logs
    go first, and no log may be written until the folder's own `.gitignore` is in place."""
    folder = root / LOG_DIR
    try:
        if folder.is_symlink():
            return None, f"{LOG_DIR} is a link"
        folder.mkdir(parents=True, exist_ok=True)
        os.chmod(folder, 0o700)
        for old in folder.glob("*.log"):
            with contextlib.suppress(OSError):
                old.unlink()
        ignore = folder / ".gitignore"
        if not (_regular(ignore) and ignore.read_bytes().strip() == b"*"):
            with open(_private(ignore), "w", encoding="utf-8") as handle:
                handle.write("*\n")
    except OSError as exc:
        return None, f"{LOG_DIR} cannot be made ready: {exc.strerror or exc}"
    return folder, ""


def _log_name(name: str, taken: set[str]) -> str:
    safe = re.sub(r"[^A-Za-z0-9._-]", "_", name)[:60]
    if safe != name or safe.lower() in taken:
        safe += "-" + hashlib.sha256(name.encode("utf-8", "surrogatepass")).hexdigest()[:8]
    taken.add(safe.lower())
    return safe + ".log"


def _ending(code: int) -> str:
    if code > 0:
        return f"exit {code}: findings, or it did not finish"
    try:
        named = signal.Signals(-code).name
    except ValueError:
        named = str(-code)
    return f"DID NOT FINISH: ended by signal {named}"


def _run_once(argv: list[str], root: Path, sink: int, limit: float) -> str:
    """Run one command line; "" on exit 0, else how it ended. Its own process group, so a
    timeout ends what it started too, and output to a file, so nothing it leaves can hang us."""
    from lib import lanes  # noqa: PLC0415 - the group helpers, only a configured scanner needs them
    try:
        proc = subprocess.Popen(argv, cwd=str(root), stdin=subprocess.DEVNULL, stdout=sink,
                                stderr=subprocess.STDOUT, start_new_session=True)
    except (OSError, ValueError) as exc:
        return f"NOT RUN: it could not be started ({getattr(exc, 'strerror', None) or exc})"
    with lanes._reaping(proc):
        try:
            code = proc.wait(timeout=limit)
        except subprocess.TimeoutExpired:
            return f"DID NOT FINISH: passed the {limit:g} s timeout"
        finally:
            lanes._kill_group(proc)   # on every way out, what it left running ends with it
    return _ending(code) if code else ""


def _scan(words: list[str], root: Path, files: list[str] | None, log: Path | None,
          limit: float) -> tuple[list[str], str]:
    """`(how each bad run ended, why the output was not kept)` for one scanner."""
    program = _program(words[0], root)
    if program is None:
        return [f"NOT RUN: {sdlc_md.shown(words[0])} is not installed or not executable"], ""
    batches: list[list[str]] = [[]]
    if files is not None:
        batches = parts(files, ARG_LIMIT // words.count(FILES))
    sink, unkept = subprocess.DEVNULL, ""
    if log is not None:
        try:
            sink = _private(log)
        except OSError as exc:
            unkept = f"{LOG_DIR}/{log.name} cannot be written: {exc.strerror or exc}"
    bad = []
    try:
        for batch in batches:
            argv = [program]
            for word in words[1:]:
                argv.extend(batch if word == FILES else [word])
            if ended := _run_once(argv, root, sink, limit):
                bad.append(ended)
    finally:
        if sink != subprocess.DEVNULL:
            os.close(sink)
    if not bad and log is not None:
        with contextlib.suppress(OSError):
            log.unlink()
    runs = f" (of {len(batches)} runs)" if bad and len(batches) > 1 else ""
    return [f"{ended}{runs}" for ended in dict.fromkeys(bad)], unkept


def lane(root: str, scope: str = PLAIN) -> dict:
    """Run every configured scanner over the files `scope` names and report each one."""
    if not configured(root):
        return {"count": 0, "blocking": True, "detail": f"no scanner is configured (`{KEY}`)"}
    rootp = Path(root).resolve()
    if unreadable(root):
        log_folder(rootp)     # the last run's output goes, as on any run
        return {"count": 1, "blocking": True, "detail": "NOT RUN: the settings file "
                "sdlc-studio/.config.yaml cannot be read, so its scanners are not known"}
    found, wrong = commands(_setting(root))
    folder, unkept = log_folder(rootp)
    files = scope_of(rootp, scope) if any(FILES in words for _, words in found) else None
    limit = timeout_seconds(root)
    failed, clean, notes, taken = list(wrong), [], [], set()
    if files is not None and files.missing:
        failed.append(f"NOT SCANNED, missing or no longer a file on disk: {_listed(files.missing)}")
    for name, words in found:
        shown = sdlc_md.shown(name)
        reads = FILES in words
        if reads and files.files is None:
            failed.append(f"{shown}: NOT RUN: {files.label}")
            continue
        if reads and not files.files:
            clean.append(f"{shown}: not run, {files.label}")
            continue
        log = folder / _log_name(name, taken) if folder else None
        bad, why = _scan(words, rootp, files.files if reads else None, log, limit)
        read = f"{len(files.files)} file(s)" if reads else "ran as written"
        if bad and all(ended.startswith("NOT RUN") for ended in bad):
            read = "read nothing"
        unkept = unkept or why
        if not bad:
            clean.append(f"{shown}: exit 0 ({read})")
            continue
        kept = f", output in {LOG_DIR}/{log.name}" if log and log.exists() else ""
        failed.append(f"{shown}: {', '.join(bad)} ({read}{kept})")
    if files is not None and files.files:
        notes.append(f"scope: {files.label}")
        if files.differs:
            notes.append("read from disk, which differs from what is staged: "
                         f"{_listed(files.differs)}")
    if files is not None and files.outside:
        notes.append(f"{files.outside} file(s) outside the sparse checkout not read")
    if unkept:
        notes.append(f"output not kept: {unkept}")
    return {"count": len(failed), "blocking": True, "detail": "; ".join(failed + clean + notes)}
