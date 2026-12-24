#!/usr/bin/env python3
"""Take a small fix outside a run: `start` moves the unit and records its base commit, and `check`
says whether the change still fits the path, naming every reason it does not.

`start --unit ID` takes an Open or In Progress story or bug that carries an executable criterion,
moves it to In Progress through `transition.transition`, and records the commit the change is
measured against as one field, `> **Small-change:** <sha>`, written through `transition.annotate`.
That one field is both the marker that the unit took the path and its base. The base is HEAD,
unless an earlier `start` already recorded one (a re-run keeps it) or `--base REF` names an
ancestor of HEAD. Before it records HEAD it runs the unit's executable criteria without stamping
(`verify_ac.verify_story`, dry run): if every one passes, HEAD already holds the change and a
revert-check would revert nothing, so `start` refuses and names `--base <ref>`. A criterion whose
test does not exist yet, or that cannot run, does not pass, so test-first work is unaffected. A
change request is refused until `refine.py apply` has made units of it.

`check --unit ID` is read-only. It runs the one predicate `start` runs, `disqualifiers`, and prints
every reason the unit does not fit, in one pass; the reasons are the `DISQUALIFIERS` table below.
The production-file count reuses `verify_ac.revert_targets`, counting a declared path that does not
exist yet as production. Globs are matched by `spec_guard`'s rule, the one `review.spec_paths`
uses. For a unit that already carries a base, the diff since the base (committed, uncommitted and
untracked, outside `sdlc-studio/`) is also read, so a change that grew past its declaration stops
qualifying. A committed file is left out only when every commit since the base that touched it names
other units and not this one, in its subject or a `Refs:` trailer (`_others_only`).

`code_state` is the content and mode of a unit's declared files. A verdict row (`critic.py`) and a recorded
criteria run (`verify_ac.py`) keep it for a unit on the path, and `moved_since` compares the kept
one with the files as they stand, so the terminal transition can tell whether the code moved. The
row keeps a digest of the unit's criteria beside it (`criteria_token`), for the same comparison.
"""
from __future__ import annotations

import argparse
import hashlib
import os
import posixpath
import re
import subprocess
import sys
from pathlib import Path
from urllib.parse import quote, unquote_to_bytes

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lib import run_state, sdlc_md  # noqa: E402
import config  # noqa: E402
import engagement_floor  # noqa: E402
import spec_guard  # noqa: E402
import transition  # noqa: E402
import verify_ac  # noqa: E402

#: The metadata field that is both the marker that a unit took the path and its base commit.
FIELD = "Small-change"

#: Every reason a unit does not fit the path: key -> the sentence printed, with its fields.
DISQUALIFIERS: dict[str, str] = {
    "production-files": "it declares {count} production files ({files}); the limit is {limit}",
    "protected-path": "{path} matches the protected glob {glob} (small_change.protected)",
    "spec-path": "{path} matches the spec glob {glob} (review.spec_paths)",
    "production-runtime": "the story sets `Affects production runtime` to {value}",
    "run-holds-unit": "run {run} holds {unit} in its batch",
    "run-shares-file": "run {run} holds {other}, which also declares {files}",
    "run-awaiting-signature": "run {run} awaits signature of its report {report}",
    "run-unreadable": "the run record cannot be read ({error})",
    "outgrew-declaration": "the change no longer qualifies: {files} changed since the base "
                           "and the unit's Affects does not name it",
}

_RUNTIME_RE = re.compile(r"^\s*(?:>\s*)?\*\*Affects production runtime:\*\*\s*(\S+)",
                         re.IGNORECASE | re.MULTILINE)
_TRUE = {"yes", "true", "y"}


class Refusal(Exception):
    """A refusal that has written nothing; its message is what the operator reads."""


def _git(root: Path, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(["git", "-C", str(root), *args], capture_output=True, text=True)


def _rev(root: Path, ref: str) -> str:
    out = _git(root, "rev-parse", "--verify", "--quiet", f"{ref}^{{commit}}")
    return out.stdout.strip() if out.returncode == 0 else ""


def _declared(text: str, strict: bool = True) -> list[str]:
    """The unit's declared paths, read once: normalised, deduplicated, in declared order, so
    every comparison below (globs, the file count, the run-share and outgrown checks) sees
    `src/b.py`, `./src/b.py`, `src//b.py` and `src/x/../b.py` as one file. With `strict`, a path
    that climbs out of the repository or is absolute is a refusal, never a pass."""
    seen: dict[str, None] = {}
    for raw in sdlc_md.affects_files(text):
        path = _norm(raw)
        if posixpath.isabs(path) or path == ".." or path.startswith("../"):
            if strict:
                raise Refusal(f"the unit declares {raw}, a path outside the repository: the "
                              f"small-change path covers files inside it")
            continue
        seen.setdefault(path)
    return list(seen)


def _reason(key: str, **fields) -> tuple[str, str]:
    return key, DISQUALIFIERS[key].format(**fields)


def _protected_globs(root: Path) -> list[str]:
    """`small_change.protected`: a list of globs, or one string read as one glob. Any other
    value is refused naming the key, never read as an empty list."""
    raw = config.get(root, "small_change.protected", [])
    if raw is None:
        return []
    if isinstance(raw, str):
        return [raw]
    if isinstance(raw, list) and all(isinstance(g, str) for g in raw):
        return list(raw)
    raise Refusal("small_change.protected must be a glob or a list of globs, "
                  f"got {raw!r}")


def _max_files(root: Path) -> int:
    raw = config.get(root, "small_change.max_production_files", 1)
    if isinstance(raw, bool) or not isinstance(raw, int) or raw < 0:
        raise Refusal("small_change.max_production_files must be a whole number of files "
                      f"(0 or more), got {raw!r}")
    return raw


def _glob_hits(path: str, globs: list[str]) -> str | None:
    for glob in globs:
        if spec_guard._matches(path, [glob]):
            return glob
    return None


def _norm(path: str) -> str:
    """One spelling of a repository path, so `./src/a.py` and `src/a.py` compare equal."""
    return posixpath.normpath(path.strip().strip("`").replace("\\", "/"))


def _git_names(root: Path, *args: str) -> list[str]:
    """NUL-separated names from a git command; a failed command is a refusal naming git's own
    words, never an empty answer."""
    out = _git_bytes(root, *args)
    return [n.decode("utf-8", "surrogateescape") for n in out.split(b"\0") if n]


def _git_bytes(root: Path, *args: str) -> bytes:
    done = subprocess.run(["git", "-C", str(root), *args], capture_output=True)
    if done.returncode != 0:
        why = done.stderr.decode("utf-8", "replace").strip() or f"exit {done.returncode}"
        raise Refusal(f"git {' '.join(args[:2])} failed ({why}): the change cannot be "
                      f"measured, so it is not read as fitting")
    return done.stdout


def _names_only_others(message: str, uid: str) -> bool:
    """Does a commit message (subject on its first line) name a story or bug in its subject or a
    `Refs:` trailer, and never `uid`? Ids are read in every spelling a link field holds. A
    message naming only a request or an epic names no unit, so it answers no."""
    read = [message.split("\n", 1)[0], *engagement_floor._REFS_LINE_RE.findall(message)]
    named = {sdlc_md.norm_id(m.group(0)) for text in read
             for m in sdlc_md.LINK_ID_SEARCH_RE.finditer(text)}
    units = {i for i in named if i.startswith(("US", "BG"))}
    return bool(units) and sdlc_md.norm_id(uid) not in units


_LOG_HEAD = re.compile(r"\n*\x1e([0-9a-f]{40,64})")


def _others_only(root: Path, base: str, uid: str) -> set[str]:
    """The files every commit since `base` that touched them gives to other units: each commit
    names another unit and not `uid` (`_names_only_others`), and none is a merge. Empty when git
    cannot read the log, so nothing is left out on an unreadable one."""
    span = f"{base}..HEAD"
    try:
        records = _git_names(root, "log", "--no-show-signature", "-z", "--format=%H%n%P%n%s%n%b", span)
        listed = _git_names(root, "log", "--no-show-signature", "-z", "-m", "--no-renames", "--name-only",
                            "--format=%x1e%H", span)
    except Refusal:
        return set()
    others = set()
    for record in records:
        sha, parents, message = (record.split("\n", 2) + ["", ""])[:3]
        if len(parents.split()) < 2 and _names_only_others(message, uid):
            others.add(sha)
    theirs: dict[str, bool] = {}
    sha = ""
    for token in listed:
        head = _LOG_HEAD.fullmatch(token.rstrip("\n"))
        if head:
            sha = head.group(1)
            continue
        name = _norm(token.lstrip("\n"))
        theirs[name] = theirs.get(name, True) and sha in others
    return {name for name, only in theirs.items() if only}


def _since_base(root: Path, base: str, uid: str) -> list[str]:
    """Files changed since `base`, normalised: committed and uncommitted edits to tracked files
    (a rename counts as the old name gone and the new one added) and untracked files that are
    not ignored. A committed file only other units' commits touched (`_others_only`) is left
    out, unless it also has an uncommitted change. A base that is not a commit in this clone is
    a refusal."""
    if _git(root, "cat-file", "-e", f"{base}^{{commit}}").returncode != 0:
        raise Refusal(f"the recorded base {base} is not a commit in this clone, so the change "
                      f"cannot be measured against it (fetch it, or `start --base <ref>`)")
    changed = {_norm(n) for n in _git_names(root, "diff", "--name-only", "-z", "--no-renames",
                                            base)}
    if changed:
        changed -= _others_only(root, base, uid)
    for args in (("diff", "--name-only", "-z", "--no-renames", "HEAD"),
                 ("diff", "--cached", "--name-only", "-z", "--no-renames", "HEAD"),
                 ("ls-files", "-z", "--others", "--exclude-standard")):
        changed |= {_norm(n) for n in _git_names(root, *args)}
    return sorted(changed)


#: What `code_state` says of a file that is not there.
ABSENT = "-"
#: The `Source` token of a verdict row holding one file of the code it judged:
#: `code:<path, percent-encoded>=<working tree>[,<index or HEAD, where different>]`, each a git
#: blob id cut to `_BLOB` digits, a `.` and git's file mode (`100755`), or `ABSENT`.
CODE = "code"
_BLOB = 12
#: The `Source` token of a verdict row holding the criteria it judged (`criteria_token`).
CRITERIA = "criteria"


def code_state(root, text: str, also=()) -> dict[str, list[str]]:
    """The content of each file the unit's text declares, and of each path in `also`: path to
    `[working tree, index, HEAD]`, git blob ids cut short, each with git's file mode after
    a `.`, or `ABSENT`. A declared directory or
    git pathspec stands for the tracked and unignored files it matches. Paths under
    `sdlc-studio/` are left out: recording a review and closing a unit write there. Raises
    `Refusal` where git cannot answer. The working tree's mode is the one git would
    commit (`_file_mode`)."""
    root = Path(root)
    scope = [p for p in _declared(text, strict=False)
             if p != "sdlc-studio" and not p.startswith("sdlc-studio/")]
    names = {p for p in [*scope, *also] if not (root / p).is_dir() or (root / p).is_symlink()}
    if scope:
        for args in (("ls-files", "-z", "--cached", "--others", "--exclude-standard"),
                     ("diff", "--cached", "--name-only", "-z", "--no-renames", "--relative",
                      "HEAD")):
            names |= {_norm(n) for n in _git_names(root, *args, "--", *scope)}
    names = sorted(names)
    if not names:
        return {}
    index = _blobs(_git_names(root, "--literal-pathspecs", "ls-files", "-s", "-z", "--", *names),
                   1)
    head = _blobs(_git_names(root, "ls-tree", "-r", "-z", "HEAD", "--", *names), 2)
    trusted = _git(root, "config", "--type=bool", "--get", "core.fileMode").stdout.strip()
    out = {}
    for name in names:
        staged, blob = index.get(name, ABSENT), _file_blob(root, name)
        if blob != ABSENT:
            blob += f".{_file_mode(root / name, staged, trusted != 'false')}"
        out[name] = [blob, staged, head.get(name, ABSENT)]
    return out


def _file_mode(path: Path, staged: str, trusted: bool) -> str:
    """The mode git would commit a file with: read from the file, or, where `core.fileMode` is
    false (not `trusted`), the index's, `100644` for a file the index does not hold."""
    if path.is_symlink():
        return "120000"
    if not trusted:
        return staged.partition(".")[2] or "100644"
    return "100755" if path.stat().st_mode & 0o100 else "100644"


def holds_modes(kept: dict[str, list[str]]) -> bool:
    """Does every file in `kept` carry its mode? A record written before modes were kept does
    not, so it cannot say whether one changed."""
    return all(blob == ABSENT or "." in blob for blobs in kept.values() for blob in blobs)


def _blobs(rows: list[str], column: int) -> dict[str, str]:
    """`<fields>\\t<path>` rows of `ls-files -s` or `ls-tree` as path to `<blob id>.<mode>`."""
    split = (row.partition("\t") for row in rows)
    return {_norm(path): f"{fields.split()[column][:_BLOB]}.{fields.split()[0]}"
            for fields, _tab, path in split}


def _file_blob(root: Path, name: str) -> str:
    """The blob id git would store for the file as it stands, through its own filters; a
    symbolic link is its target's name, as git keeps it."""
    path = root / name
    if path.is_symlink():
        done = subprocess.run(["git", "-C", str(root), "hash-object", "--stdin"],
                              input=os.fsencode(os.readlink(path)), capture_output=True)
        if done.returncode != 0:
            raise Refusal(f"git could not read the link {name}")
        return done.stdout.decode().strip()[:_BLOB]
    if not path.is_file():
        return ABSENT
    return _git_bytes(root, "hash-object", "--", name).decode().strip()[:_BLOB]


def code_tokens(root, text: str) -> list[str]:
    """`code_state` as the `Source` tokens of a verdict row (`CODE`), one per file; [] for a unit
    that did not take the path, or where git cannot answer."""
    if not transition.carries_small_change(text):
        return []
    try:
        state = code_state(root, text)
    except (Refusal, OSError):
        return []
    # `_` and `~` too, which `quote` leaves: a ledger cell writes a backslash before a bare `_`
    return [f"{CODE}:{quote(os.fsencode(name)).replace('_', '%5F').replace('~', '%7E')}="
            f"{','.join(dict.fromkeys(blobs))}" for name, blobs in state.items()]


def criteria_token(text: str) -> str:
    """The unit's criteria as one `Source` token of a verdict row (`CRITERIA`): a digest of the
    criteria as a review brief shows them, of every line under a criteria heading, and of each
    criterion as the runner reads it, so nothing any of the three reads can change unseen."""
    import critic  # noqa: PLC0415 - call time: it imports this module
    read = [(b.ac_id, b.title, b.verifier, b.extra_verifiers)
            for b in verify_ac.criteria_blocks(text)]
    kept = _promised(critic._brief_criteria(text), inside=True), _promised(text), read
    digest = hashlib.sha256(repr(kept).encode("utf-8", "surrogatepass")).hexdigest()
    return f"{CRITERIA}:{digest[:_BLOB]}"


def _promised(text: str, inside: bool = False) -> list[str]:
    """The lines under the criteria headings of `text`, and those above the first `## ` heading
    when `inside`, less what closing and running write: a `Verified:` line, an `Evidence:` bullet
    with the text under it, a tick and a blank line."""
    lines, fence, evidence = [], None, None
    for line in text.splitlines():
        fence, fenced = sdlc_md.fence_step(line.lstrip(), fence)
        fenced = fenced or fence is not None
        # opened as `has_criteria_section` finds one, ended as the brief and the runner end it
        opens = not fenced and verify_ac._SECTION_RE.match(line)
        if opens or (not fenced and line.startswith("## ")):
            inside = bool(opens)
        if not inside or not line.strip():
            continue
        indent = len(line) - len(line.lstrip())
        if evidence is not None and indent > evidence:
            continue
        evidence = None
        if not fenced:
            if verify_ac._EVIDENCE_RE.match(line):
                evidence = indent
                continue
            if verify_ac._VERIFIED_ANY_RE.match(line):
                continue
            line = re.sub(r"^(\s*[-*] )\[[ xX]\]", r"\1[ ]", line)
        lines.append(line.rstrip())
    return lines


def recorded_criteria(source: str) -> str:
    """The `criteria_token` a verdict row's `Source` cell holds, or empty. The last one, which
    `critic.py record` writes after whatever source it was given."""
    return next((t for t in reversed(str(source or "").split())
                 if t.startswith(f"{CRITERIA}:")), "")


def recorded_code(source: str) -> dict[str, list[str]]:
    """The code a verdict row's `Source` cell says was judged: path to its blob ids, the working
    tree's first; {} for a row holding none."""
    out = {}
    for token in str(source or "").split():
        name, _, value = token.partition(":")
        path, eq, blobs = value.rpartition("=")
        if name == CODE and eq:
            out[os.fsdecode(unquote_to_bytes(path))] = blobs.split(",")
    return out


def moved_since(root, text: str, kept: dict[str, list[str]], tree_only: bool = False) -> list[str]:
    """The files whose content or mode is not what `kept` holds, by name: every file the unit declares
    now and every file in `kept`. The working tree must hold the first kept id, and the index and
    HEAD one of the kept ids, so committing the very content that was judged moves nothing. A
    file `kept` does not name was absent then. `tree_only` compares the working tree alone."""
    moved = []
    for name, (tree, *rest) in code_state(root, text, also=kept).items():
        was = kept.get(name) or [ABSENT]
        if tree != was[0] or (not tree_only and any(blob not in was for blob in rest)):
            moved.append(name)
    return moved


def _is_production(path: str) -> bool:
    return not (verify_ac._is_markdown(path) or verify_ac.is_test_path(path)
                or path.startswith("sdlc-studio/"))


def disqualifiers(root, unit_id: str, text: str,
                  base: str | None = None) -> list[tuple[str, str]]:
    """Every reason `unit_id` (whose file reads `text`) does not fit the small-change path, as
    (key, sentence) rows in `DISQUALIFIERS` order. Empty when it fits. Reads only; `start` and
    `check` both call it, so the two verbs cannot hold different predicates. `base` is the commit
    the change is measured against; by default the unit's recorded `Small-change`. Raises
    `Refusal` where the answer cannot be read (a malformed setting, an unreadable diff)."""
    root = Path(root)
    out: list[tuple[str, str]] = []
    declared = _declared(text)
    targets = verify_ac.revert_targets(root, text)
    production = list(dict.fromkeys(
        _norm(p) for p in targets["production"] + targets["unresolvable"]))
    limit = _max_files(root)
    if len(production) > limit:
        out.append(_reason("production-files", count=len(production),
                           files=", ".join(production), limit=limit))
    protected = [_norm(g) for g in _protected_globs(root)]
    spec_globs = [_norm(g) for g in spec_guard.spec_paths(root)]
    for path in declared:
        glob = _glob_hits(path, protected)
        if glob:
            out.append(_reason("protected-path", path=path, glob=glob))
    for path in declared:
        glob = _glob_hits(path, spec_globs)
        if glob:
            out.append(_reason("spec-path", path=path, glob=glob))
    runtime = _RUNTIME_RE.search(text)
    if runtime and runtime.group(1).strip("`*.,").lower() in _TRUE:
        out.append(_reason("production-runtime", value=runtime.group(1).strip("`*.,")))
    out.extend(_run_reasons(root, unit_id, set(declared)))
    base = (base or sdlc_md.extract_field(text, FIELD) or "").strip()
    if base:
        named = set(declared)
        outgrown = [p for p in _since_base(root, base, unit_id) if _is_production(p) and p not in named]
        if outgrown:
            out.append(_reason("outgrew-declaration", files=", ".join(outgrown)))
    return out


def _run_reasons(root: Path, unit_id: str, declared: set[str]) -> list[tuple[str, str]]:
    out: list[tuple[str, str]] = []
    try:
        state = run_state.read(root)
        waiting = run_state.awaiting_signature(root)
    except run_state.RunStateError as exc:
        return [_reason("run-unreadable", error=exc)]
    if state.get("outcome") == run_state.RUNNING:
        run = state.get("run_id") or "the open run"
        if run_state.batch_holds(state, unit_id):
            out.append(_reason("run-holds-unit", run=run, unit=sdlc_md.norm_id(unit_id)))
        for other in state.get("batch") or []:
            if sdlc_md.norm_id(other) == sdlc_md.norm_id(unit_id):
                continue
            found = sdlc_md.find_by_id(root, other)
            if not found:
                continue
            shared = sorted(declared & set(_declared(sdlc_md.read_text_safe(found[0]),
                                                     strict=False)))
            if shared:
                out.append(_reason("run-shares-file", run=run, other=sdlc_md.norm_id(other),
                                   files=", ".join(shared)))
    for rec in waiting:
        out.append(_reason("run-awaiting-signature", run=rec.get("run_id") or "?",
                           report=rec.get("report")))
    return out


def _protected_note(root: Path) -> str:
    return ("" if _protected_globs(root)
            else "no protected surfaces are configured (small_change.protected is empty)")


def _load(root: Path, unit: str):
    found = sdlc_md.find_by_id(root, unit)
    if not found:
        raise Refusal(f"{unit}: no artefact with that id")
    path, type_ = found
    return path, type_, sdlc_md.read_text_safe(path)


def _refusals_of_kind(type_: str, unit: str) -> None:
    if type_ == "cr":
        raise Refusal(f"{unit} is a change request: refine it into units first with "
                      f"`refine.py apply`, then start one of them")
    if type_ not in ("story", "bug"):
        raise Refusal(f"{unit} is a {type_}: only a story or a bug takes the small-change path")


def _executable(text: str) -> list:
    return [b for b in verify_ac.criteria_blocks(text)
            if (b.verifier or "").strip() and not verify_ac._is_manual(b.verifier)]


def _unit_refusals(root: Path, unit: str, type_: str, text: str,
                   checking: bool = False) -> None:
    """The refusals of the unit itself, shared by `start` and `check` so the two verbs cannot
    differ: not a story or bug, already finished, no executable criterion. One exception, in
    `check` only: a unit that already carries a `Small-change` base may be finished, because
    the terminal step re-runs `check` on a unit it is about to close or has closed, and
    refusing it as finished would be wrong. `start` refuses a finished unit whatever it carries."""
    _refusals_of_kind(type_, unit)
    vocab = sdlc_md.status_vocab(type_, root)
    canon = sdlc_md.canonical_status(sdlc_md.extract_field(text, "Status"), vocab)
    started = bool((sdlc_md.extract_field(text, FIELD) or "").strip())
    if sdlc_md.is_terminal_status(type_, canon or "") and not (started and checking):
        raise Refusal(f"{unit} is {canon}: a finished unit does not start again")
    if not _executable(text):
        raise Refusal(f"{unit} has no executable criterion: the small-change path keeps one, "
                      f"because the terminal transition refuses a unit with only manual criteria")


def _base_from_ref(root: Path, ref: str) -> str:
    sha = _rev(root, ref)
    if not sha:
        raise Refusal(f"--base {ref} does not resolve to a commit here")
    if _git(root, "merge-base", "--is-ancestor", sha, "HEAD").returncode != 0:
        raise Refusal(f"--base {ref} is not an ancestor of HEAD")
    return sha


def _already_passing(path: Path, root: Path, timeout: int) -> bool:
    """Do all of the unit's executable criteria pass in the working tree? Verify's own dry run:
    nothing is stamped and no report is written."""
    rep = verify_ac.verify_story(path, True, timeout, root)
    return rep.failed == 0 and rep.verified > 0


def _uncommitted(root: Path, declared: list[str]) -> list[str]:
    """Declared files with a change HEAD does not hold: edited, deleted or untracked."""
    named = {_norm(d) for d in declared}
    changed = _git_names(root, "diff", "--name-only", "-z", "--no-renames", "HEAD")
    changed += _git_names(root, "ls-files", "-z", "--others", "--exclude-standard")
    return sorted({_norm(c) for c in changed} & named)


def start(root, unit: str, base: str | None = None, timeout: int | None = None) -> dict:
    """Start `unit` on the small-change path. Returns {unit, base, moved, kept}. Raises `Refusal`,
    having written nothing, when the unit does not fit; the status move runs its own gates first
    as a dry run so a refusal there writes nothing either.

    The base is settled first (`--base`, else the one already recorded, else HEAD) and the
    predicate is measured against it, so `--base` replaces an old base without the old base's
    diff in the way, and a first `--base` whose diff does not fit is refused, not recorded."""
    root = Path(root)
    path, type_, text = _load(root, unit)
    uid = sdlc_md.norm_id(unit)
    _unit_refusals(root, uid, type_, text)
    if _git(root, "rev-parse", "--git-dir").returncode != 0 or not _rev(root, "HEAD"):
        raise Refusal("start needs a git tree with at least one commit to record a base from")
    vocab = sdlc_md.status_vocab(type_, root)
    canon = sdlc_md.canonical_status(sdlc_md.extract_field(text, "Status"), vocab)
    recorded = (sdlc_md.extract_field(text, FIELD) or "").strip()
    head = _rev(root, "HEAD")
    sha = _base_from_ref(root, base) if base else (recorded or head)
    reasons = disqualifiers(root, uid, text, base=sha)
    if reasons:
        raise Refusal("\n".join(f"not eligible: [{k}] {s}" for k, s in reasons))
    if not base and not recorded:
        if _already_passing(path, root, verify_ac._run_timeout(timeout)):
            dirty = _uncommitted(root, _declared(text))
            if dirty:
                raise Refusal(
                    f"every executable criterion of {uid} passes in the working tree, but the "
                    f"fix is not committed yet ({', '.join(dirty)}): HEAD does not hold it. "
                    f"Start from HEAD with `--base HEAD`, or from an earlier commit with "
                    f"`--base <ref>`")
            raise Refusal(
                f"every executable criterion of {uid} already passes at HEAD, so HEAD holds the "
                f"change and a revert-check would revert nothing: name the commit before the fix "
                f"with `--base <ref>`")
    moved = canon != "In Progress"
    if moved:
        transition.transition(root, uid, "In Progress", dry_run=True)
        transition.transition(root, uid, "In Progress")
    if sha != recorded:
        transition.annotate(root, uid, FIELD, sha)
    return {"unit": uid, "base": sha, "moved": moved, "kept": bool(recorded) and sha == recorded}


def cmd_start(args: argparse.Namespace) -> int:
    try:
        res = start(args.root, args.unit, args.base, args.timeout)
        note = _protected_note(Path(args.root))
    except (Refusal, ValueError) as exc:
        print(f"start refused: {exc}", file=sys.stderr)
        return 1
    uid, sha = res["unit"], res["base"]
    print(f"{uid} {'started' if res['moved'] else 'is already In Progress'}; "
          f"base {sha}{' (kept)' if res['kept'] else ''}")
    if note:
        print(note)
    print("Next:\n"
          f"  python3 scripts/small_change.py check --unit {uid}\n"
          f"  python3 scripts/verify_ac.py run --id {uid}\n"
          f"  python3 scripts/verify_ac.py revert-check --unit {uid} --base {sha}\n"
          f"  python3 scripts/transition.py set {uid} <Fixed or Done>")
    return 0


def cmd_check(args: argparse.Namespace) -> int:
    """Read-only. Refuses what `start` refuses (a kind, a finished unit, no executable
    criterion) and prints every disqualifier. Exception: a unit already started may be finished."""
    root = Path(args.root)
    uid = sdlc_md.norm_id(args.unit)
    try:
        _path, type_, text = _load(root, args.unit)
        _unit_refusals(root, uid, type_, text, checking=True)
        reasons = disqualifiers(root, uid, text)
        note = _protected_note(root)
    except Refusal as exc:
        print(f"check refused: {exc}", file=sys.stderr)
        return 1
    for key, sentence in reasons:
        print(f"not eligible: [{key}] {sentence}")
    if note:
        print(note)
    if not reasons:
        print(f"{uid} fits the small-change path")
    return 1 if reasons else 0


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Take a small fix outside a run, with its base "
                                            "commit recorded.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("start", help="move a story or bug to In Progress and record its base "
                                     "commit as `Small-change`")
    s.add_argument("--unit", required=True, help="the story or bug to start")
    s.add_argument("--base", metavar="REF",
                   help="the commit the change is measured against: an ancestor of HEAD; "
                        "required when the fix is already committed")
    s.add_argument("--timeout", type=int, default=None,
                   help="seconds each criterion may run in the dry run (default: verify_ac's)")
    s.add_argument("--root", default=".")
    s.set_defaults(func=cmd_start)
    c = sub.add_parser("check", help="say whether a unit fits the small-change path, naming "
                                     "every reason it does not")
    c.add_argument("--unit", required=True, help="the story or bug to check")
    c.add_argument("--root", default=".")
    c.set_defaults(func=cmd_check)
    sdlc_md.add_global_root(p)
    return p


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    args.root = str(sdlc_md.resolve_root(args))
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
