#!/usr/bin/env python3
"""migrate - one command that reviews every artefact and upgrades where it safely can.

`project upgrade` refreshes conventions and the version; `migrate_v3 sizing` converts a
container's legacy Effort/Points to a T-shirt Size; `reconcile` finds an accepted item that was
never decomposed. Each is sound on its own, but an operator upgrading a project had to know to run
all three and read three reports. `migrate` is the ORCHESTRATOR: it runs the
existing pieces in order, adds the artefact-review sweep, and emits ONE report split into what it
upgraded DETERMINISTICALLY and what NEEDS A HUMAN.

The honesty rule (the estimator finding): it auto-applies only the deterministic, reversible set -
the version stamp, the config scaffold, a container's sizing conversion, and the removal of a
retired Definition of Done tag or `.config.yaml` key, line by line so every other byte stays. It never GUESSES a
judgement: a request's breakdown (`refine`), an Issue's triage (`triage`), a delivery unit's
re-size (there is no honest Effort->Points map) are REPORTED with the exact command, never done for
you. An AGENTS.md or CLAUDE.md line naming a retired key or verb is reported, never rewritten,
so is the `conformance.adopt_after` cutoff that would grandfather the units the conformance lane
fails, and the frozen review ledgers are reported as history and left as written. Dry-run by
default; `--apply` writes only the deterministic set.

Skill/consuming-project tool: it operates on the `sdlc-studio/` workspace under the root. Reuses
`project_upgrade`, `migrate_v3` and `reconcile`; pure stdlib.
"""
from __future__ import annotations

import argparse
import ast
import contextlib
import json
import os
import re
import shlex
import signal
import subprocess
import sys
import threading
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lib import outside_text, retired_surface, sdlc_md  # noqa: E402
import critic  # noqa: E402
import init  # noqa: E402
import project_upgrade  # noqa: E402
import migrate_v3  # noqa: E402

# Each needs-human bucket, its human label, and how to render the command that resolves it. The
# artefact-review sweep (US0155): every open item that cannot be upgraded deterministically is named
# here with the CEREMONY that turns it into current-shape work - never guessed.
_HUMAN = {
    "needs_refine": ("a request accepted but never decomposed",
                     lambda x: f"refine apply --request {x['id']} --epic-title \"...\" --story \"title|points\" ..."),
    "needs_triage": ("an Issue accepted but never triaged",
                     lambda x: f"triage apply --issue {x['id']} --bug \"title|points|severity\" ..."),
    "needs_resize": ("a delivery unit sized in legacy Effort (no honest Effort->Points map)",
                     lambda x: f"re-size {x['id']}: set its `Points` on the Fibonacci scale by judgement"),
    "needs_manual": ("convertible but malformed (no Status line to anchor a Size)",
                     lambda x: f"fix {x['id']}'s metadata (add a `> **Status:**` line), then re-run"),
}
_HUMAN_ORDER = ("needs_refine", "needs_triage", "needs_resize", "needs_manual")

#: The review ledgers nothing writes any more. History: reported, never edited.
FROZEN_LEDGERS = ("plan-review-verdicts.md", "signoff-record.md", "repair-record.md",
                  "critic-evidence.md", "sprint-review-record.md", "plan-rulings.md")
#: The two a historical licence still reads by date, and what a row dated on or after
#: `critic.REPAIR_VERB_RETIRED` no longer does.
_DATED_LEDGERS = {"repair-record.md": "no longer answer a REJECT",
                  "sprint-review-record.md": "no longer cover a unit"}
_TAG_RE = re.compile(r"[ \t]*" + sdlc_md.CHECK_TAG_RE.pattern)
_KEY_RE = re.compile(r"( *)([A-Za-z_][\w.-]*)[ \t]*:(?=\s|$)(.*)")
_DATE_RE = re.compile(r"\d{4}-\d{2}-\d{2}")


def _read_raw(path: Path) -> str | None:
    """A file's text with its line endings as written (a universal-newline read would turn a
    CRLF file LF on the way back), or None when it is absent or unreadable."""
    try:
        with open(path, encoding="utf-8", newline="") as fh:
            return fh.read()
    except (OSError, ValueError):
        return None


def _retired_tags(root: Path) -> tuple[list[dict], dict[Path, str]]:
    """Every retired `[check: <id>]` tag in the DoR/DoD, and each file's text without them. The
    criterion stays as a human-judged item; a line that held only the tag goes with it. The ids
    are `sdlc_md.RETIRED_CHECK_IDS`, read at call time."""
    found: list[dict] = []
    rewrites: dict[Path, str] = {}
    retired = sdlc_md.RETIRED_CHECK_IDS
    for name in ("definition-of-ready.md", "definition-of-done.md"):
        path = root / "sdlc-studio" / name
        text = _read_raw(path)
        out: list[str] = []
        for n, line in enumerate((text or "").splitlines(keepends=True), 1):
            ids = [m.group(1) for m in _TAG_RE.finditer(line) if m.group(1) in retired]
            if not ids:
                out.append(line)
                continue
            kept = _TAG_RE.sub(lambda m: "" if m.group(1) in retired else m.group(0), line)
            if kept.strip():
                out.append(kept)
            found += [{"source": "dod", "kind": "retired-check-tag", "file": name, "line": n,
                       "id": cid, "detail": f"{name}:{n}: [check: {cid}] removed, the criterion "
                                           f"kept as human-judged - {retired[cid]}"}
                      for cid in ids]
        if any(f["file"] == name for f in found):
            rewrites[path] = "".join(out)
    return found, rewrites


def _block_end(lines: list[str], i: int, indent: int) -> int:
    """The last line of the block the key at `i` opens: its deeper-indented children, or a list
    at its own indent. Comments and blank lines after the last child belong to what follows."""
    last = i
    for j in range(i + 1, len(lines)):
        body = lines[j].strip()
        if not body or body.startswith("#"):
            continue
        lead = len(lines[j]) - len(lines[j].lstrip(" "))
        if lead > indent or (lead == indent and body.startswith("-")):
            last = j
            continue
        break
    return last


def _drop(data, dotted: str) -> bool:
    """Delete one dotted key from parsed YAML, and a mapping it leaves empty. True if it was
    there."""
    head, _, rest = dotted.partition(".")
    if not isinstance(data, dict) or head not in data:
        return False
    if not rest:
        del data[head]
        return True
    dropped = _drop(data[head], rest)
    if dropped and not data[head]:
        del data[head]
    return dropped


def _retired_config(root: Path) -> tuple[list[dict], list[dict], dict[Path, str]]:
    """The retired `.config.yaml` keys (`sdlc_md.RETIRED_CONFIG_KEYS`), removed line by line:
    a key's own line and its block's children go, and a parent the removal leaves empty goes
    too (an empty block would read as null and mask the shipped defaults under it). Every other
    line is kept byte for byte, comments included; a comment block directly above a removed key
    is named, never removed. The result is re-parsed and must equal the original minus those
    keys, or nothing is written and the keys are handed to a human. Without PyYAML a present
    config raises `sdlc_md.PyYamlRequired` (US1297). Returns (removals, needs-human, rewrites)."""
    path = root / "sdlc-studio" / ".config.yaml"
    text = _read_raw(path)
    if not text:
        return [], [], {}
    retired = sdlc_md.RETIRED_CONFIG_KEYS
    lines = text.splitlines(keepends=True)
    keys: list[tuple[int, int, str, str]] = []   # (line index, indent, dotted, value on the line)
    stack: list[tuple[int, str]] = []
    for i, line in enumerate(lines):
        m = _KEY_RE.match(line)
        if not m or line.lstrip().startswith("#"):
            continue
        indent = len(m.group(1))
        while stack and stack[-1][0] >= indent:
            stack.pop()
        stack.append((indent, m.group(2)))
        keys.append((i, indent, ".".join(k for _, k in stack), m.group(3)))
    gone: set[int] = set()
    found: list[dict] = []
    for i, indent, dotted, _ in keys:
        if dotted not in retired or i in gone:
            continue
        end = _block_end(lines, i, indent)
        gone.update(range(i, end + 1))
        above = i
        while above > 0 and lines[above - 1].strip().startswith("#") and above - 1 not in gone:
            above -= 1
        comment = [above + 1, i] if above < i else None
        span = "" if not comment else (f"line {i}" if above + 1 == i else f"lines {above + 1}-{i}")
        found.append({"source": "config", "kind": "retired-config-key", "key": dotted,
                      "line": i + 1, "comment_above": comment,
                      "detail": f".config.yaml:{i + 1}: {dotted} removed"
                                f"{' with its block' if end > i else ''} - {retired[dotted]}"
                                + (f"; the comment above it ({span}) is kept for you to judge"
                                   if comment else "")})
    # PyYAML is required (D0505), and the check on every rewrite: a present config without it is
    # refused here as at every other read, before anything is written.
    yaml = sdlc_md.require_pyyaml(path)
    try:
        expected = yaml.safe_load(text) or {}
    except yaml.YAMLError:
        return [], [], {}              # an unparseable config is validate's report, not ours
    present = [key for key in retired if _drop(expected, key)]
    if not found and not present:
        return [], [], {}
    for i, indent, dotted, value in reversed(keys):   # children before their parents
        end = _block_end(lines, i, indent)
        content = [j for j in range(i + 1, end + 1)
                   if lines[j].strip() and not lines[j].strip().startswith("#")]
        if (i not in gone and value.split("#")[0].strip() == "" and content
                and all(j in gone for j in content)):
            gone.add(i)
            found.append({"source": "config", "kind": "emptied-block", "key": dotted,
                          "line": i + 1, "comment_above": None,
                          "detail": f".config.yaml:{i + 1}: {dotted} removed - the retired "
                                    f"keys were all it held"})
    new = "".join(line for i, line in enumerate(lines) if i not in gone)
    try:
        same = (yaml.safe_load(new) or {}) == expected
    except yaml.YAMLError:
        same = False
    if not same:
        return [], [{"kind": "retired-config-key", "command": None, "detail":
                     f".config.yaml: remove {', '.join(present)} by hand - its layout "
                     f"cannot be edited line by line without changing another setting"}], {}
    return found, [], {path: new}


def _retired_verbs() -> dict[str, str]:
    """`<script>.py <verb>` -> why, from each script's own `RETIRED_VERBS` registry - the shipped
    scanner's reading, `retired_surface.retired_verbs`, so the two never disagree."""
    return retired_surface.retired_verbs()


#: Root files the docs scan leaves to `_retired_mentions` above it, which reads them line by line.
_DOCS_SKIPPED = {"AGENTS.md", "CLAUDE.md"}
#: History names retired surface on purpose: a changelog or release notes at any depth, and
#: anything under a `releases/` folder.
_HISTORY_DOC = re.compile(r"(?i)^(?:changelog[^/]*|release[-_ ]?notes[^/]*)\.md$")


def _project_docs(root: Path) -> list[Path]:
    """The project's own markdown: the files git tracks when the project is a git work tree,
    else every `.md` under it, less `sdlc-studio/`, any installed skill copy, hidden folders,
    `node_modules`, history (`_HISTORY_DOC`, a `releases/` folder) and `_DOCS_SKIPPED`."""
    rels: list[str] = []
    if (root / ".git").exists():
        # Every `GIT_*` variable is dropped: a hook exports the ones that locate a repository,
        # `git -C` does not override them, and git would then list that repository's files.
        env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
        try:
            proc = subprocess.run(["git", "-C", str(root), "ls-files", "-z", "--", "*.md"],
                                  capture_output=True, text=True, check=False, timeout=60, env=env)
        except (OSError, subprocess.SubprocessError):
            proc = None
        if proc is not None and proc.returncode == 0:
            rels = [r for r in proc.stdout.split("\0") if r]
    if not rels:
        rels = [p.relative_to(root).as_posix() for p in root.rglob("*.md")]
    out = []
    for rel in sorted(set(rels)):
        parts = rel.split("/")
        if (parts[0] == "sdlc-studio" or parts[-1] in _DOCS_SKIPPED and len(parts) == 1
                or _HISTORY_DOC.match(parts[-1]) or "releases" in parts[:-1]
                or "node_modules" in parts or any(p.startswith(".") for p in parts[:-1])
                or "/skills/sdlc-studio/" in f"/{rel}"):
            continue
        out.append(root / rel)
    return out


def _retired_doc_mentions(root: Path) -> list[dict]:
    """Each line of the project's own docs (`_project_docs`) naming a retired surface in a
    clause that does not say it is retired, by the shipped scanner, one item per line naming
    every surface on it with what replaced it. Reported for a person, never rewritten: the
    words are the project's."""
    pats = retired_surface.surfaces()
    instead = retired_surface.replacements()
    out: list[dict] = []
    for path in _project_docs(root):
        text = sdlc_md.read_text_safe(path)
        if not text:
            continue
        rel = path.relative_to(root).as_posix()
        by_line: dict[int, list[str]] = {}
        for n, label, _line in retired_surface.live_mentions(text, pats):
            by_line.setdefault(n, []).append(label)
        for n, labels in sorted(by_line.items()):
            names = "; ".join(f"`{label}` ({instead[label]})" if instead.get(label)
                              else f"`{label}`" for label in labels)
            out.append({"kind": "retired-surface", "file": rel, "line": n, "surface": labels,
                        "detail": f"{rel}:{n} names the retired {names} - edit it by judgement "
                                  f"(migrate never rewrites a project's own docs)",
                        "command": None})
    return out


def _retired_mentions(root: Path) -> list[dict]:
    """Each AGENTS.md/CLAUDE.md line, and each DoR/DoD line, naming a retired config key or verb,
    for a human: the files are the project's own words, so the line is reported, never
    rewritten (a DoD loses only its retired tags, above)."""
    surfaces = [(key, re.compile(rf"(?<![\w.]){re.escape(key)}(?!\w)"), why)
                for key, why in sdlc_md.RETIRED_CONFIG_KEYS.items()]
    for label, why in _retired_verbs().items():
        script, verb = label.split(" ")
        surfaces.append((label, re.compile(rf"\b{re.escape(script[:-3])}(?:\.py)?\s+"
                                           rf"{re.escape(verb)}\b"), why))
    out: list[dict] = []
    for name in ("AGENTS.md", "CLAUDE.md", "sdlc-studio/definition-of-ready.md",
                 "sdlc-studio/definition-of-done.md"):
        path = root / name
        text = sdlc_md.read_text_safe(path) if path.is_file() else None
        for n, line in enumerate((text or "").splitlines(), 1):
            out += [{"kind": "retired-surface", "file": name, "line": n, "surface": label,
                     "detail": f"{name}:{n} names the retired `{label}` ({why}) - "
                               f"edit it by judgement",
                     "command": None}
                    for label, rx, why in surfaces if rx.search(line)]
    return out


def _late_rows(path: Path, cutoff: str) -> int:
    """Rows of a ledger whose own `Date` cell is on or after `cutoff`."""
    count = 0
    for table in sdlc_md.iter_tables(sdlc_md.read_text_safe(path) or ""):
        header = [c.strip().lower() for c in table["header"] or []]
        if "date" not in header:
            continue
        col = header.index("date")
        count += sum(1 for _, cells in table["rows"]
                     if col < len(cells) and _DATE_RE.fullmatch(cells[col][:10])
                     and cells[col][:10] >= cutoff)
    return count


def _frozen(root: Path) -> list[dict]:
    """Each frozen review ledger present, reported as history. For the two a licence reads by
    date, the rows dated on or after `critic.REPAIR_VERB_RETIRED` are counted, since the licence
    does not cover them."""
    cutoff = critic.REPAIR_VERB_RETIRED
    out: list[dict] = []
    for name in FROZEN_LEDGERS:
        path = root / "sdlc-studio" / "reviews" / name
        if not path.is_file():
            continue
        late = _late_rows(path, cutoff) if name in _DATED_LEDGERS else None
        detail = f"reviews/{name}: frozen history, left as written"
        if late:
            detail += f"; {late} row(s) dated on or after {cutoff} {_DATED_LEDGERS[name]}"
        out.append({"file": f"reviews/{name}", "late_rows": late, "detail": detail})
    return out


class _QuietCollection:
    """While on, every `pytest --collect-only` started from this process runs with pytest's cache
    off and writes its bytecode only under a private temporary directory, `PYTHONPYCACHEPREFIX`,
    which `off` removes. The collections share that bytecode, so one that imports a module an
    earlier one compiled reads it. With bytecode writes off, the guard before this, each compiled
    every module it imported that no earlier run had left bytecode for beside the source. `on`
    and `off` save and restore `PYTEST_ADDOPTS`, `PYTHONDONTWRITEBYTECODE` and
    `PYTHONPYCACHEPREFIX`. A guard turned on while another is on changes nothing, so the
    collections already running keep the directory they write to.

    The directory is named for the process that owns it, `sdlc-migrate-pyc-<pid>-...`. A kill
    that no handler sees (SIGKILL, or a timeout wrapper killed beside it) leaves the directory
    behind, so `on` first removes each such directory under the temporary directory whose
    owner is no longer running, and leaves a running owner's alone."""

    _KEYS = ("PYTEST_ADDOPTS", "PYTHONDONTWRITEBYTECODE", "PYTHONPYCACHEPREFIX")
    _active = False

    def __init__(self) -> None:
        self._saved: dict | None = None
        self._prefix: str | None = None

    def on(self) -> None:
        if _QuietCollection._active:
            return
        import tempfile  # noqa: PLC0415 - needed only here
        self._sweep_stale(Path(tempfile.gettempdir()))
        self._prefix = tempfile.mkdtemp(prefix=f"sdlc-migrate-pyc-{os.getpid()}-")
        self._saved = {k: os.environ.get(k) for k in self._KEYS}
        _QuietCollection._active = True
        opts = self._saved["PYTEST_ADDOPTS"] or ""
        os.environ["PYTEST_ADDOPTS"] = f"{opts} -p no:cacheprovider".strip()
        os.environ.pop("PYTHONDONTWRITEBYTECODE", None)
        os.environ["PYTHONPYCACHEPREFIX"] = self._prefix

    @staticmethod
    def _sweep_stale(tmp: Path) -> None:
        """Remove each `sdlc-migrate-pyc-<pid>-*` directory in `tmp` whose pid is not a
        running process. A name with no pid in it and a directory whose owner another user runs
        (the signal is refused, not absent) are left alone, and `rmtree` leaves a link or a plain
        file as it was."""
        import shutil  # noqa: PLC0415 - needed only here
        for path in sorted(tmp.glob("sdlc-migrate-pyc-*")):
            owner = re.match(r"sdlc-migrate-pyc-(\d+)-", path.name)
            if not owner:
                continue
            try:
                os.kill(int(owner.group(1)), 0)
            except ProcessLookupError:
                shutil.rmtree(path, ignore_errors=True)
            except (OverflowError, OSError):
                continue

    def seed(self, directories) -> None:
        """Copy the bytecode already beside the sources in each directory (its `__pycache__`)
        to where a collection under this guard looks for it, so a module an earlier run
        compiled there, a test module above all, is read rather than compiled again. Python
        and pytest both check a bytecode file against its source before using it."""
        if self._prefix is None:
            return
        import shutil  # noqa: PLC0415 - needed only here
        for directory in directories:
            cache = Path(directory) / "__pycache__"
            if not cache.is_dir():
                continue
            mirror = Path(self._prefix, *Path(os.path.abspath(directory)).parts[1:])
            try:
                mirror.mkdir(parents=True, exist_ok=True)
                for pyc in cache.glob("*.pyc"):
                    shutil.copyfile(pyc, mirror / pyc.name)
            except OSError:
                continue

    def off(self) -> None:
        if self._prefix is None:
            return
        import shutil  # noqa: PLC0415 - needed only here
        for key, value in (self._saved or {}).items():
            if value is None:
                os.environ.pop(key, None)
            else:
                os.environ[key] = value
        shutil.rmtree(self._prefix, ignore_errors=True)
        self._saved = self._prefix = None
        _QuietCollection._active = False

    def __enter__(self) -> "_QuietCollection":
        self.on()
        return self

    def __exit__(self, *_exc) -> None:
        self.off()


#: The most test-file collections `_CollectionPrimer` runs at once. Measured with the collection
#: server on this repository's 4-core, 8-thread workstation (2026-11-04, load 2 to 10): 4 at a
#: time took 55 to 104 s for the whole dry run on 227 to 394 s of CPU, and 8 took 55 to 103 s on
#: 329 to 416 s, so the eight bought no time and cost about a quarter more CPU, which a loaded
#: machine pays for in time.
_PRIME_WORKERS_CAP = 4


class _CollectionPrimer:
    """The conformance lane's test-file collections, run side by side and ahead of it.

    The lane resolves each stamped `pytest` selector on a Done story by collecting its test file
    with `verify_ac._collect_nodes`, one `pytest --collect-only` per distinct file and one after
    another, caching each file's node list. On this repository that was 268 files and most of a
    dry run's wall time. `start` reads the files off the Done stories and collects each for the
    same root, `min(cores, _PRIME_WORKERS_CAP)` at a time and under `_QuietCollection`: each
    worker thread asks its own `verify_ac.CollectionServer`, which answers as `_collect_nodes`
    would and fills its cache, or calls `_collect_nodes` where no server can start. While
    `serving`, the lane's call for a submitted file waits for that collection and then reads the
    cache, so the lane runs beside the collections and repeats none that returned. A file the
    primer did not submit, or whose collection raised, is collected by the lane itself. `wait`
    joins every collection, stops the servers and restores the environment."""

    def __init__(self, root: Path) -> None:
        self.root = root
        self._started = False
        self._pool = None
        self._futures: dict = {}
        self._verify_ac = None
        self._servers: list = []
        self._lock = threading.Lock()
        self._quiet = _QuietCollection()

    def _files(self, verify_ac) -> list[str]:
        """Each distinct test file the lane collects: named by the first Verify line of a
        criterion recorded `yes` whose runner `verify_ac` collects, on a story whose status is
        Done, in the order the lane reads them."""
        vocab = sdlc_md.status_vocab("story", self.root)
        files: dict[str, None] = {}
        for path in sdlc_md.artifact_files("story", self.root):
            text = sdlc_md.read_text_safe(path)
            status = sdlc_md.canonical_status(sdlc_md.extract_field(text, "Status"), vocab)
            if status != "Done":
                continue
            for block in verify_ac.criteria_blocks(text):
                line = block.verifier or ""
                if ((block.verified_state or "").strip().lower() != "yes" or not line.split()
                        or line.split(None, 1)[0].lower() not in verify_ac._COLLECTABLE):
                    continue
                if verify_ac.refusal(text, line, self.root):
                    continue
                test_file = verify_ac.selector_target_file(line, self.root)
                if test_file:
                    files.setdefault(test_file, None)
        return list(files)

    def start(self) -> None:
        """Submit the collections, once: a later call does nothing, and so does a first call
        that finds no file to collect."""
        if self._started:
            return
        self._started = True
        # The `verify_ac` the lane collects with is the one `conformance` imported, which is
        # not always the one `import verify_ac` finds here: a process that loaded the module
        # again under its name (a test runner can) holds two, each with its own cache.
        try:
            import conformance  # noqa: PLC0415 - the lane itself, needed only here
        except ImportError:
            return
        verify_ac = self._verify_ac = conformance.verify_ac
        if verify_ac is None:
            return
        from concurrent.futures import ThreadPoolExecutor  # noqa: PLC0415
        try:
            files = self._files(verify_ac)
        except _STEP_ERRORS:     # the lane reads the same stories, under the step guard
            return
        if not files:
            return
        self._quiet.on()
        self._quiet.seed(sorted({(self.root / f).parent for f in files}))
        self._pool = ThreadPoolExecutor(
            max_workers=max(1, min(os.cpu_count() or 1, _PRIME_WORKERS_CAP)))
        fresh, local = verify_ac._collect_nodes, threading.local()

        def collect(test_file: str):
            # Each worker thread asks its own server, started on its first file under the guard.
            if not hasattr(local, "server"):
                local.server = verify_ac.CollectionServer.start(self.root)
                if local.server is not None:
                    with self._lock:
                        self._servers.append(local.server)
            if local.server is None:
                return fresh(test_file, self.root)
            return local.server.collect(test_file)

        for test_file in files:
            self._futures[(test_file, str(self.root))] = self._pool.submit(collect, test_file)

    @contextlib.contextmanager
    def serving(self):
        """While open, the lane's `verify_ac._collect_nodes` waits for the submitted collection
        of the file it is asked for, then reads that answer. The lane's module is looked up as
        it opens (`conformance.verify_ac` as `sys.modules` holds it then), because it need not
        be the one `start` collected with: a module loaded again since, under the same name,
        has a cache of its own, so the answer is copied into it."""
        if not self._futures:
            yield
            return
        primed = self._verify_ac
        lane = getattr(sys.modules.get("conformance"), "verify_ac", None) or primed
        modules = {id(m): m for m in (primed, lane)}.values()
        originals = [(m, m._collect_nodes) for m in modules]

        def waiting_for(module, collect):
            def waiting(test_file, cwd=None):
                key = (test_file, str(cwd) if cwd else None)
                future = self._futures.get(key)
                if future is not None:
                    future.exception()  # wait; a raised collection is the lane's to redo
                    if key in primed._COLLECT_CACHE and key not in module._COLLECT_CACHE:
                        module._COLLECT_CACHE[key] = primed._COLLECT_CACHE[key]
                return collect(test_file, cwd)
            return waiting

        for module, collect in originals:
            module._collect_nodes = waiting_for(module, collect)
        try:
            yield
        finally:
            for module, collect in originals:
                module._collect_nodes = collect

    def wait(self, cancel: bool = False) -> None:
        """Join the collections (dropping the ones not yet begun when `cancel`), stop the servers,
        then restore the environment `start` changed."""
        if self._pool is not None:
            self._pool.shutdown(wait=True, cancel_futures=cancel)
            self._pool = None
        for server in self._servers:
            server.close()
        self._servers.clear()
        self._quiet.off()


def _conformance_cutoff(root: Path) -> list[dict]:
    """The `conformance.adopt_after` line that grandfathers every unit the conformance lane would
    fail, for a human: the cutoff is a judgement about the project's history, so it is named,
    never written. The lane itself decides which units fail, so a cutoff already covering them
    leaves nothing to name, and the one named (the highest failing id) is never below a failing
    unit. A failing v3 id is proposed as readily as a sequential one: the cutoff is then the
    highest failing v3 id, which also exempts every sequential id, but a v3 cutoff exempts by its
    timestamp bucket and, within its own bucket, only itself (`sdlc_md.cutoff_exempts`), so any
    failing unit it still leaves judged is named. A lane failing only on a repo-wide condition
    (a missing story index) is named with its count and fix and no line: no cutoff is the answer.

    The lane resolves a stamped pytest selector by running the project's `pytest --collect-only`,
    so the call runs under `_QuietCollection`: a migrate run, a dry one above all, leaves the
    project's bytes where they were."""
    import conformance  # noqa: PLC0415 - the lane is needed only here
    try:
        with _QuietCollection():
            result = conformance.detect_conformance(root)
    except ValueError as exc:        # a malformed existing cutoff: the lane refuses it, loudly
        return [{"kind": "conformance-cutoff", "lane": "conformance", "ids": [], "count": None,
                 "command": None,
                 "detail": f"the conformance lane cannot read this project ({exc}), so no "
                           f"`conformance.adopt_after` cutoff can be proposed - fix it, then "
                           f"re-run"}]
    units = result["units"]
    # The lane's own count, as the gate's conformance lane takes it: every non-conformant unit
    # plus each repo-wide failure, so an item's number is the one the gate then fails on.
    lane_count = result["summary"]["nonconformant"] + result["summary"].get("global_failures", 0)
    failing = [u for u in units if not u["conformant"]
               and (sdlc_md.id_number(u["id"]) is not None or sdlc_md.is_v3_id(u["id"]))]
    # Each repo-wide failure, with its fix: a cutoff is not what answers it.
    repo_wide = "; ".join(f"REPO-WIDE {g['stage']}: {g['reason']} (fix: {g['remedy']})"
                          for g in result.get("globals", []))
    if not failing:
        if not lane_count:
            return []
        return [{"kind": "conformance-cutoff", "lane": "conformance", "count": lane_count,
                 "ids": [], "approve_no_author": [], "other": [], "line": None, "command": None,
                 "detail": f"the conformance lane would fail on a repo-wide condition, not on any "
                           f"unit, so no cutoff is proposed: "
                           f"{repo_wide or 'see gate.py --only conformance'}"}]
    ids = [u["id"] for u in failing]
    v3 = [i for i in ids if sdlc_md.is_v3_id(i)]
    top = (max(v3, key=lambda i: i.split("-", 1)[1].upper()) if v3
           else max(ids, key=sdlc_md.id_number))
    line = f"conformance.adopt_after: {top}"
    cut = sdlc_md.parse_cutoff(top, allow_ulid=True)
    uncovered = [i for i in ids if not sdlc_md.cutoff_exempts(i, cut)]
    # Units whose ONLY unmet half is an APPROVE row that records no author (the ledger before its
    # Author column) are counted apart: recording the author answers them, a cutoff need not.
    # critic's own reader decides what the row says; the table is never re-parsed here.
    import critic  # noqa: PLC0415 - needed only here

    def approve_without_author(u: dict) -> bool:
        if u["missing"] != ["critiqued"] or u.get("critiqued_missing") != [conformance.HALF_VERDICT]:
            return False
        v = critic.verdict_for(root, u["id"])
        return (bool(v) and str(v.get("verdict") or "").upper() == critic.APPROVE
                and critic.same_identity(v.get("author") or "", ""))

    no_author = [u["id"] for u in failing if approve_without_author(u)]
    other = [u for u in failing if u["id"] not in no_author]
    # Each unit's missing stages, so a human can tell old history from a recent breakage.
    why = [f"{u['id']} ({conformance.missing_detail(u)})" for u in other]
    detail = f"the conformance lane would fail {len(ids)} unit(s): "
    if no_author:
        detail += (f"{len(no_author)} of them ({_named(no_author)}) with an APPROVE row that "
                   f"records no author and nothing else unmet - recording each row's author, or "
                   f"a reviewed `{critic.PRE_GATE}` author stamp, meets them without a cutoff")
        if other:
            detail += f"; the other {len(other)} ({_named(why)})"
    else:
        detail += _named(why)
    existing = sdlc_md.project_override(root, "conformance.adopt_after")
    if existing is None:
        detail += (f". To grandfather them as pre-adoption history, add `{line}` to "
                   f"sdlc-studio/.config.yaml (the `adopt_after` key under `conformance:`) once "
                   f"you have checked none of them is new work - every id at or below it is "
                   f"exempt")
    else:
        # Already set: these units come AFTER the project's own adoption point, so they are not
        # pre-adoption history, and the key is raised rather than added.
        detail += (f". The project already sets `conformance.adopt_after: {existing}` and these "
                   f"units come after it. To exempt them anyway, raise `conformance.adopt_after` "
                   f"from {existing} to {top} (`{line}`) in sdlc-studio/.config.yaml, only once "
                   f"you have checked none of them is work the gate should still judge - every "
                   f"id at or below it is exempt")
    if uncovered:
        detail += (f". {top} is a v3 id, which exempts only itself within its own timestamp "
                   f"bucket, so {_named(uncovered)} would still be judged after it")
    if repo_wide:
        detail += (f". The lane also fails on a repo-wide condition a cutoff does not answer: "
                   f"{repo_wide}")
    return [{"kind": "conformance-cutoff", "lane": "conformance", "count": lane_count, "ids": ids,
             "approve_no_author": no_author, "other": [u["id"] for u in other], "line": line,
             "command": None, "detail": detail}]


#: The gate lane `_engagement_floor_cutoff` speaks for, carried on its item.
_FLOOR_LANE = "engagement-floor"
_FLOOR_NAMED = 10


def _named(ids: list[str]) -> str:
    return ", ".join(ids[:_FLOOR_NAMED]) + (f" (+{len(ids) - _FLOOR_NAMED} more)"
                                            if len(ids) > _FLOOR_NAMED else "")


def _engagement_floor_cutoff(root: Path) -> list[dict]:
    """The `engagement_floor.adopt_after` line that grandfathers every shipped unit the
    engagement-floor lane would fail, for a human, as `_conformance_cutoff` does for its lane:
    named, never written. The lane's own `detect` decides which units fail, so a unit an existing
    cutoff or a waiver already exempts is never named, and the line (the highest failing id) is
    never below a failing unit. A cutoff that stops short is named as a raise from its value.

    Nothing is proposed in `judgement` mode, where the lane never blocks. A forward cutoff fails
    the lane as a config error, so the lane's own words are carried instead of a line. A numeric
    cutoff cannot reach a v3 id, so such a unit is kept out of the line and named with the
    per-unit remedies, beside what a v3 cutoff would do instead: on a schema v3 project reach it,
    but also exempt every sequential id and, within its own timestamp bucket, only itself
    (`sdlc_md.cutoff_exempts`); before schema v3 the lane refuses one."""
    import engagement_floor  # noqa: PLC0415 - the lane is needed only here

    def item(ids: list[str], line: str | None, detail: str, count: int | None) -> list[dict]:
        return [{"kind": "engagement-floor-cutoff", "lane": _FLOOR_LANE, "count": count,
                 "ids": ids, "line": line, "command": None, "detail": detail}]

    try:
        result = engagement_floor.detect(root)
    except ValueError as exc:        # a malformed existing cutoff: the lane refuses it, loudly
        return item([], None, f"the engagement-floor lane cannot read this project ({exc}), so "
                              f"no `engagement_floor.adopt_after` cutoff can be proposed - fix "
                              f"it, then re-run", None)
    s = result["summary"]
    if s["cutoff_forward"]:
        return item([], None, f"the engagement-floor lane fails on its cutoff: "
                              f"{engagement_floor.remedy_detail(result)}", 1)   # the lane's count
    if result["mode"] == "judgement":
        return []
    failing = [u["id"] for u in result["units"] if u["violation"]]
    if not failing:
        return []
    numbered = [i for i in failing if sdlc_md.id_number(i) is not None]
    unnumbered = [i for i in failing if sdlc_md.id_number(i) is None]
    detail = (f"the engagement-floor lane would fail {len(failing)} shipped unit(s) (no plan and "
              f"not shown small): {_named(failing)}.")
    line = None
    if numbered:
        line = f"engagement_floor.adopt_after: {max(numbered, key=sdlc_md.id_number)}"
        top = line.split(": ", 1)[1]
        verb = (f"raise `engagement_floor.adopt_after` from {s['cutoff']} to {top} (`{line}`) in"
                if s["cutoff"] is not None else f"add `{line}` to")
        detail += (f" To grandfather them as pre-adoption history, {verb} "
                   f"sdlc-studio/.config.yaml (the `adopt_after` key under `engagement_floor:`) "
                   f"once you have checked none of them is new work - every id at or below it "
                   f"is exempt.")
    if unnumbered:
        detail += (f" {len(unnumbered)} of them ({_named(unnumbered)}) carry a v3 id, which a "
                   f"numeric cutoff cannot reach. On a schema v3 project a v3 cutoff can, but it "
                   f"also exempts every sequential id, and within its own timestamp bucket only "
                   f"itself; before schema v3 the floor refuses one. Otherwise, "
                   f"{engagement_floor.REMEDY_ADD}; or {engagement_floor.REMEDY_WAIVER}.")
    return item(failing, line, detail, s["violations"])


#: The per-clone CI cache a pre-6.0 close read DORA from whenever it existed. Read here only, to
#: freeze the runs a signed page read onto its tracked record; nothing re-derives from it.
_CI_CACHE = "sdlc-studio/.local/ci-runs.json"


def _page_ci_runs(root: Path, start, end) -> dict:
    """The CI runs a page signed before 6.0 read inside its window: the per-clone cache's rows,
    as that close read them, or none where this clone holds no cache (the forge's answer then
    was never kept)."""
    import sprint_report as sr  # noqa: PLC0415 - needed only for a signed report
    try:
        rows = json.loads((root / _CI_CACHE).read_text(encoding="utf-8"))
    except FileNotFoundError:
        return {"source": "no forge", "runs": []}
    except (OSError, ValueError):
        rows = []                      # the old reader took an unreadable cache as no runs
    return {"source": _CI_CACHE,
            "runs": [r for r in (rows if isinstance(rows, list) else []) if isinstance(r, dict)
                     and sr._in_window(r.get("createdAt"), sr._at(start), sr._at(end))]}


def _signed_records(root: Path, apply: bool) -> tuple[list[dict], list[dict]]:
    """Each signed report whose run record lives only in this clone's `.local`, filed as the
    tracked record `sprint sign` now files (`run_state.file_tracked`), so the report checks in
    any clone. The inputs the page read that a clean clone lacks are frozen on it as a close now
    freezes them: the verdict rows its rounds count (`REVIEW_ROWS`, by the rule `check` reads a
    record that froze none with) and the CI runs inside its window (`CI_RUNS`, from the cache
    the page read). A field the record already holds is kept.

    Filed only when the page re-derives from that record, as a clean clone will read it, to the
    fingerprint it was signed at; otherwise the report is named for a human and nothing is filed,
    since a record filed then would move a signed page in every clone. A record already filed is
    never rewritten. Returns (deterministic, needs-human)."""
    import sprint_report as sr  # noqa: PLC0415 - needed only for a signed report
    from lib import run_state  # noqa: PLC0415
    det: list[dict] = []
    human: list[dict] = []
    try:
        live = run_state.read(root) or {}
    except run_state.RunStateError:
        live = {}
    for path in sorted(sr.report_dir(root).glob("RPT*.json")):
        try:
            page = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        if not isinstance(page, dict):
            continue
        rid, run_id = sdlc_md.norm_id(path.stem), page.get("run_id")
        if (not run_id or page.get("schema") != sr.SCHEMA
                or not (page.get("signature") or {}).get("principal")
                or run_state.tracked_path(root, run_id).exists()):
            continue
        rel = sr._rel(root, run_state.tracked_path(root, run_id))
        check = f"sprint_report.py check --report {rid}"
        state = live if live.get("run_id") == run_id else run_state.read_archived(root, run_id)
        if not state:
            human.append({"kind": "run-record", "id": rid, "command": check, "detail":
                          f"{rid} is signed, but no run record of {run_id} is tracked or in "
                          f"this clone's .local, so none can be filed here - run migrate in "
                          f"the clone that signed it"})
            continue
        signed_on = (state.get("signature") or {}).get("report")
        if signed_on and sdlc_md.norm_id(str(signed_on)) != rid:
            continue                   # the run was signed on another page; that one is filed
        window = (state.get("started_at"), sr._legacy_window_end(root, page, state))
        frozen = dict(state)
        if sr.REVIEW_ROWS not in frozen:
            frozen[sr.REVIEW_ROWS] = sr.counted_review_rows(root, state, window)
        if sr.CI_RUNS not in frozen:
            frozen[sr.CI_RUNS] = _page_ci_runs(root, *window)
        record = run_state.portable(frozen, root)
        try:
            verdict = sr.revalidate(root, rid, record=record)
        except sr.ReportError as exc:
            why = str(exc)
        else:
            moved = ", ".join(verdict["moved"]) or ", ".join(
                e["figure"] for e in verdict["edited"])
            why = ("" if verdict["valid"] else verdict.get("predates") or
                   f"re-derived from the record it would file, {rid} reads "
                   f"{verdict['fingerprint']}, not the {verdict['signed_fingerprint']} it was "
                   f"signed at ({moved})")
        if why:
            human.append({"kind": "run-record", "id": rid, "command": check,
                          "detail": f"{rid}: no record filed for {run_id} - {why}"})
            continue
        det.append({"source": "run-record", "id": rid, "run": run_id, "path": rel,
                    "detail": f"{rid}: files {run_id}'s sealed record at {rel}, its review rows "
                              f"and CI runs frozen as the page read them; it re-derives to "
                              f"{verdict['fingerprint']}", "applied": apply})
        if apply:
            run_state.file_tracked(root, record)
    return det, human


def _agent_cards(root: Path, apply: bool) -> tuple[list[dict], list[dict]]:
    """The project's subagent cards that are not the shipped ones, as `(deterministic, needs a
    human)`. A copy of an older shipped text, which nobody edited, is refreshed; so is a card
    `init` rendered for a selected harness, and a missing one of those is written. An edited or
    unreadable card is left as it is and named, and nothing is written through a symbolic link."""
    auto: list[dict] = []
    human: list[dict] = []

    def refresh(rel: str, what: str) -> None:
        auto.append({"source": "agent-cards", "path": rel, "detail": f"{rel}: {what}"})

    def leave(rel: str, why: str, command: str | None = None) -> None:
        human.append({"kind": "agent-card", "path": rel, "detail": f"{rel}: {why}",
                      "command": command})

    for card in init.definition_drift(root):
        rel, template = card["path"], Path(card["template"])
        diff = shlex.join(["diff", "-u", str(root / rel), str(template)])
        if card["error"]:
            leave(rel, f"could not be read ({card['error']}), so it was not compared with the "
                       "shipped card")
        elif card["linked"]:
            leave(rel, "differs from the shipped card and is reached through a symbolic link, so "
                       "it may be shared and is left as it is - update the file it leads to",
                  diff)
        elif card["edited"]:
            leave(rel, "differs from the shipped card and holds edits, so it is left as it is - "
                       "bring over what the shipped card adds", diff)
        elif why := apply and init._write_definition(root / rel, init._seeded(root, template)):
            leave(rel, f"is an older shipped card and could not be rewritten ({why})")
        else:
            refresh(rel, "an older shipped card nobody edited, refreshed to the current one")
    rendered = init.write_rendered_agents(root, dry_run=not apply, follow_links=False)
    for rel in rendered["refreshed"]:
        refresh(rel, "an older generated card nobody edited, refreshed to the current one")
    for rel in rendered["created"]:
        refresh(rel, "written for a harness `agents.harnesses` selects")
    for rel in rendered["kept"]:
        leave(rel, "differs from the generated card and holds edits, or cannot be read, so it is "
                   "left as it is - move it aside and run migrate again to see the current one")
    for rel in rendered["linked"]:
        leave(rel, "is missing or differs from the generated card, and is reached through a "
                   "symbolic link, so it may be shared and nothing was written - update the place "
                   "it leads to, keeping any edits there")
    for item in rendered["unwritable"]:
        leave(item["path"], f"could not be written ({item['reason']})")
    return auto, human


def _sweep_inputs(root: Path) -> list[Path]:
    """The files checked before the sweep starts, so each unreadable one is named by its path:
    `.config.yaml`, every pipeline artefact file (`sdlc_md.ARTIFACT_TYPES`) and each pipeline
    type's `_index.md`. It is not every file a step reads - a persona card, an instructions file
    and `.version` are read too, and a step meeting one it cannot read is named as a failed step
    (`_STEP_ERRORS`) instead. A file outside this set never stops the sweep here."""
    files = [root / "sdlc-studio" / ".config.yaml"]
    for type_, (rel, _prefix) in sdlc_md.ARTIFACT_TYPES.items():
        files += list(sdlc_md.artifact_files(type_, root))
        files.append(root / rel / "_index.md")
    return sorted({f for f in files if f.is_file()})


#: What a sweep step may raise on a file it reads: bytes that are not UTF-8, or a file that
#: cannot be opened. Nothing broader is caught: any other exception is a defect in the step and
#: surfaces as one.
_STEP_ERRORS = (UnicodeDecodeError, OSError)


def _undecodable_candidates(root: Path) -> list[str]:
    """Repo-relative paths, among the files a sweep step may read, that cannot be read as UTF-8
    text: `sdlc-studio/**/*.md` and `*.yaml` outside `.local/`, `sdlc-studio/.version`, and
    `AGENTS.md`, `CLAUDE.md` and `.version` at the root. A diagnostic, run once after a step has
    failed, so the item can name the file its error did not."""
    sd = root / "sdlc-studio"
    paths = [*sd.rglob("*.md"), *sd.rglob("*.yaml"), sd / ".version",
             root / "AGENTS.md", root / "CLAUDE.md", root / ".version"]
    out = []
    for path in sorted({p for p in paths
                        if p.is_file() and ".local" not in p.relative_to(root).parts}):
        try:
            path.read_text(encoding="utf-8")  # bare-read-ok: the scan IS the read
        except (UnicodeDecodeError, OSError):
            out.append(path.relative_to(root).as_posix())
    return out


class _Steps:
    """Runs the sweep's steps in order, each inside a guard against `_STEP_ERRORS`. A step that
    raises one is recorded as a `step-failed` needs-a-human item and its result is the default
    given; `writing` turns False from then on, so under `--apply` no later step writes. A step
    can fail part-way: what it wrote before the failure stays written, and is not rolled back
    or listed. The item names the undecodable files a scan finds, since the error does not."""

    def __init__(self, root: Path, apply: bool) -> None:
        self.root = root
        self.apply = apply
        self.failed: list[dict] = []
        self._files: list[str] | None = None

    @property
    def writing(self) -> bool:
        return self.apply and not self.failed

    def run(self, step: str, fn, default):
        try:
            return fn()
        except _STEP_ERRORS as exc:
            error = f"{type(exc).__name__}: {exc}"
            if self._files is None:
                self._files = _undecodable_candidates(self.root)
            found = (f"the files that cannot be read are {', '.join(self._files)}"
                     if self._files else
                     "no unreadable file was found among the workspace's markdown, YAML and "
                     "instructions files, so the step's error is all that is known")
            wrote = ("; anything the step wrote before it stopped stays written (see "
                     "`git status`), and no step after it wrote anything" if self.apply else "")
            self.failed.append({
                "kind": "step-failed", "step": step, "error": error, "files": list(self._files),
                "command": None,
                "detail": f"the {step} step stopped part-way on a file it reads ({error}); "
                          f"{found} - re-save them as UTF-8 text or make them readable, then "
                          f"run migrate again{wrote}"})
            return default


def _unreadable_files(root: Path) -> list[tuple[str, str]]:
    """`(repo-relative path, why)` for each of the sweep's inputs (`_sweep_inputs`) that cannot
    be read as UTF-8 text: `UnicodeDecodeError` for bytes that are not UTF-8, the OS error's
    name for a file that cannot be opened at all."""
    out = []
    for path in _sweep_inputs(root):
        try:
            path.read_text(encoding="utf-8")  # bare-read-ok: the probe IS the read
        except (UnicodeDecodeError, OSError) as exc:
            out.append((path.relative_to(root).as_posix(), type(exc).__name__))
    return out


def migrate(repo_root: Path | str, *, apply: bool = False, with_default_amigos: bool = False,
            today: str | None = None) -> dict:
    """Run the upgrade sweep. Returns
    `{applicable, applied, deterministic: [...], needs_human: [...], summary}`. `deterministic`
    lists what was (or would be) auto-applied - conventions/version from `project_upgrade` and
    sizing conversions from `migrate_v3`. `needs_human` lists every item that needs judgement, each
    with the exact command. `apply` performs only the deterministic set. A step that meets a file
    it cannot read is a `step-failed` item naming the step, and under `apply` no step after it
    writes."""
    root = Path(repo_root)
    if not (root / "sdlc-studio").is_dir():
        return {"applicable": False, "applied": apply, "deterministic": [], "needs_human": [],
                "frozen": [], "summary": {}}
    # A file the sweep reads that cannot be read as UTF-8 text stopped it with a traceback that
    # named neither the file nor anything else in the report. The config, the pipeline artefacts
    # and their indexes (`_sweep_inputs`) are checked first and each unreadable one is NAMED, and
    # then nothing is read past them or written - an upgrade applied over files its own readers
    # cannot read is not deterministic. Any other file a step cannot read is caught by the step
    # guard below and named as the step that failed.
    unreadable = _unreadable_files(root)
    if unreadable:
        needs = [{"kind": "unreadable", "path": rel, "command": None,
                  "detail": (f"{rel} could not be read as UTF-8 text ({why}) - re-save it as "
                             f"UTF-8" if why == "UnicodeDecodeError" else
                             f"{rel} could not be opened ({why}) - make it readable (its "
                             f"permissions, or remove it if it is not an artefact)")
                            + ", then run migrate again; nothing else was examined or written"}
                 for rel, why in unreadable]
        return {"applicable": True, "applied": False, "deterministic": [], "needs_human": needs,
                "terminal_sized": 0, "frozen": [],
                "summary": {"deterministic": 0, "needs_human": len(needs), "terminal_sized": 0,
                            "frozen": 0, "applied": False}}
    # A dry run writes nothing, so it reads the artefact corpus through `sdlc_md.corpus_cache`,
    # which walks each type once; --apply writes between its steps, so each step reads the disk.
    # The cache keys a walk by the root's absolute path and hands every caller the paths the
    # first walk built, so the root is made absolute first: a relative one handed relative paths
    # to a step that had made the root absolute itself, which `Path.relative_to` then refused.
    root = Path(os.path.abspath(root))
    # The conformance step's collections: a dry run starts them here, so they run while steps 1
    # to 6 do; under --apply step 7 starts them once the steps that write have run, so they
    # collect the tree the lane judges.
    primer = _CollectionPrimer(root)
    with contextlib.nullcontext() if apply else sdlc_md.corpus_cache():
        if not apply:
            primer.start()
        try:
            return _sweep(root, primer, apply=apply, with_default_amigos=with_default_amigos,
                          today=today)
        finally:
            primer.wait(cancel=True)


def _sweep(root: Path, primer: _CollectionPrimer, *, apply: bool, with_default_amigos: bool,
           today: str | None) -> dict:
    """`migrate`'s steps, run once its input check has passed."""
    # 1. conventions + version. Classify from `audit()` in BOTH modes - never from `apply()`'s
    # free-text action strings, which mix real changes with advisories and warnings (the team-offer
    # nudge, the BG0150 "version NOT stamped" warning, "SKIPPED" notes). Reporting an advisory as an
    # applied deterministic upgrade breaks the honest split this command exists for; using the one
    # `audit` classification keeps dry-run and apply agreeing on what is deterministic vs needs-human.
    # `audit` is honest about BG0150 (an unreadable install version -> a `manual` item, not `auto`),
    # so `auto` is a faithful preview of what apply will write.
    # Each step runs inside `steps`' guard: one that meets a file it cannot read is named as a
    # failed step rather than a traceback, and under --apply no step after it writes.
    steps = _Steps(root, apply)

    def conventions() -> dict:
        au = project_upgrade.audit(root)
        if steps.writing:
            project_upgrade.apply(root, with_reconcile=False, today=today,
                                  with_default_amigos=with_default_amigos)
        return au

    wrote_conventions = steps.writing
    au = steps.run("conventions", conventions, {"auto": [], "manual": []})

    # 2. retired review surfaces. The DoD tags and config keys are removed line by line; the
    # instructions lines and the frozen ledgers are only reported.
    def retired() -> tuple:
        tags, tag_rewrites = _retired_tags(root)
        cfg_keys, cfg_human, cfg_rewrites = _retired_config(root)
        mentions = _retired_mentions(root) + _retired_doc_mentions(root)   # read before the write
        if steps.writing:
            for path, text in {**tag_rewrites, **cfg_rewrites}.items():
                sdlc_md.atomic_write(path, text)
        return tags, cfg_keys, cfg_human, mentions

    wrote_retired = steps.writing
    tags, cfg_keys, cfg_human, mentions = steps.run("retired-surfaces", retired, ([], [], [], []))

    # 3. ids/sizing. Converts a container's legacy Effort/Points to a Size deterministically, and
    # reports the delivery units and undecomposed requests/issues it cannot convert safely.
    wrote_sizing = steps.writing
    sizing = steps.run("sizing", lambda: migrate_v3.migrate_sizing(root, dry_run=not steps.writing),
                       {"converted": []})

    # 4. the tracked run record of each report signed before records were tracked.
    wrote_records = steps.writing
    records, records_human = steps.run("signed-records",
                                       lambda: _signed_records(root, steps.writing), ([], []))

    # 5. the project's copies of the subagent cards.
    wrote_cards = steps.writing
    cards, cards_human = steps.run("agent-cards", lambda: _agent_cards(root, steps.writing),
                                   ([], []))

    # 6. aggregate into one report. Deterministic = the conventions auto-fixes, the retired tags
    # and keys removed, the sizing conversions, the run records and the agent cards; each item's `applied` is
    # whether its step ran in write mode (the mode, until a step failed). A step that failed
    # part-way lists no items at all, though it may have written before it stopped - its
    # step-failed item says so. The classification is identical either way.
    deterministic: list[dict] = []
    for a in au["auto"]:
        deterministic.append({"source": "conventions", "kind": a["kind"],
                              "detail": a["detail"], "applied": wrote_conventions})
    deterministic += [{**r, "applied": wrote_retired} for r in tags + cfg_keys]
    converted_ids = set()
    for c in sizing["converted"]:
        converted_ids.add(c["id"])
        deterministic.append({"source": "sizing", "id": c["id"],
                              "detail": f"{c['id']}: Size {c['size']} (from {c['from']})",
                              "applied": wrote_sizing})
    deterministic += [{**r, "applied": wrote_records} for r in records]
    deterministic += [{**c, "applied": wrote_cards} for c in cards]

    needs_human: list[dict] = []
    for m in au["manual"]:                       # conventions that need judgement (index drift, etc.)
        # The gate lane an item speaks for, and that lane's count, travel with it as the item
        # set them: a reader compares them with the gate's own output, never through a map.
        needs_human.append({"kind": m["kind"], "detail": m["detail"], "command": None,
                            **{k: m[k] for k in ("lane", "count") if k in m}})
    needs_human += cfg_human + mentions
    for bucket in _HUMAN_ORDER:                  # the artefact-review sweep, per ceremony
        label, cmd = _HUMAN[bucket]
        for item in sizing.get(bucket, []):
            # a container can be size-converted (deterministic) AND still need refining - two
            # orthogonal facts about one id. Note the overlap so the report does not read as "you
            # fixed it / you must fix it" about the same artefact.
            also = " (its Size was converted above; this is the separate decomposition)" \
                if item["id"] in converted_ids else ""
            needs_human.append({"kind": bucket.replace("_", "-"), "id": item["id"],
                                "detail": f"{item['id']} ({item['type']}): {label}{also}",
                                "command": cmd(item)})
    needs_human += records_human + cards_human
    # 7. the grandfathering cutoff, judged on the tree as it now stands: migrated under --apply,
    # as found on a dry run. The lane runs beside the collections `primer` submitted and reads
    # each from the cache once it has run.
    primer.start()
    with primer.serving():
        needs_human += steps.run("conformance-cutoff", lambda: _conformance_cutoff(root), [])
    primer.wait()
    needs_human += steps.run("engagement-floor-cutoff", lambda: _engagement_floor_cutoff(root), [])

    # Terminal legacy-sized units are NOT needs-human work: a Closed/Fixed unit is never planned,
    # so re-sizing it changes nothing. Report them as a single historical count, never as an action.
    terminal_sized = len(sizing.get("terminal_sized", []))

    frozen = steps.run("frozen", lambda: _frozen(root), [])
    needs_human += steps.failed
    return {"applicable": True, "applied": apply, "deterministic": deterministic,
            "needs_human": needs_human, "terminal_sized": terminal_sized, "frozen": frozen,
            "summary": {"deterministic": len(deterministic), "needs_human": len(needs_human),
                        "terminal_sized": terminal_sized, "frozen": len(frozen),
                        "applied": apply}}


def render(result: dict) -> str:
    if not result["applicable"]:
        return "migrate: no sdlc-studio/ under this root - not an sdlc-studio project."
    verb = "applied" if result["applied"] else "would apply"
    out = [f"migrate: {result['summary']['deterministic']} deterministic upgrade(s) {verb}, "
           f"{result['summary']['needs_human']} need(s) a human.", ""]
    if result["deterministic"]:
        out.append(f"## Deterministic ({verb})")
        for d in result["deterministic"]:
            out.append(f"  - [{d['source']}] {d['detail']}")
        out.append("")
    if result["needs_human"]:
        out.append("## Needs a human (reported, never guessed)")
        for h in result["needs_human"]:
            out.append(f"  - {h['detail']}")
            if h.get("command"):
                out.append(f"      -> {h['command']}")
        out.append("")
    if result.get("frozen"):
        out.append("## Frozen history (left as written)")
        out += [f"  - {f['detail']}" for f in result["frozen"]]
        out.append("")
    if result.get("terminal_sized"):
        out.append(f"{result['terminal_sized']} terminal unit(s) keep legacy sizing "
                   f"- historical, no action.")
        out.append("")
    if not result["applied"] and result["deterministic"]:
        out.append("Re-run with --apply to write the deterministic set (the needs-human items are "
                   "never auto-applied).")
    return "\n".join(out).rstrip("\n") + "\n"


def cmd_run(args: argparse.Namespace) -> int:
    result = migrate(args.root, apply=args.apply, with_default_amigos=args.with_default_amigos)
    if args.format == "json":
        print(json.dumps(result, indent=2))
    else:
        print(render(result), end="")
    return 0


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="migrate", description=__doc__)
    p.add_argument("--root", default=".", help="repo root")
    p.add_argument("--apply", action="store_true",
                   help="write the deterministic set (conventions, version, sizing conversions, unedited agent cards); "
                        "the needs-human items are always only reported")
    p.add_argument("--with-default-amigos", dest="with_default_amigos", action="store_true",
                   help="install the shipped default amigo cards for roles no seat covers "
                        "(passed through to project upgrade)")
    p.add_argument("--format", choices=("text", "json"), default="text")
    p.set_defaults(func=cmd_run)
    return p


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    # Resolve the root ONCE and write it back, so every verb below anchors on the tree the
    # run belongs to. The family default `.` means "work it out from here", not "the cwd
    # is the project": otherwise a run from a subdirectory acts on a stray tree and exits 0.
    args.root = str(sdlc_md.resolve_root(args))
    return args.func(args)


if __name__ == "__main__":
    # SIGTERM (a `timeout` running out, a cancelled job) unwinds as an exit, so the collection
    # guard still removes its bytecode directory: Python's default stops the process where it
    # stands and leaves the directory behind.
    signal.signal(signal.SIGTERM, lambda signum, _frame: sys.exit(128 + signum))
    raise SystemExit(outside_text.run(main, catch=False))
