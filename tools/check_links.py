#!/usr/bin/env python3
"""Check that markdown links resolve - anchors AND relative file targets.

A skill-development CI tool (it lives in tools/, not in the runtime scripts/
directory). Five passes:

1. skill tree: every `{#anchor}` (on any line - the skill attaches anchors to
   non-heading lines too) plus implicit heading slugs are indexed, then every
   `path.md#anchor` reference is checked to point at a file and anchor that
   exist. Illustrative examples (e.g. `doc.md#section-name` in the documentation
   style guide) are allowlisted.
2. root docs (README, AGENTS, ...): their `.md` links must name a real file, and a
   `CHANGELOG.md#anchor` link there, under `docs/` or in the CHANGELOG itself must
   name a CHANGELOG heading.
3. workspace indexes (`sdlc-studio/**/_index.md`): an index row LINKS an
   artefact file, and that file must exist. Validating anchors alone let a row
   point at a deleted artefact and still pass.
4. workspace artefact BODIES (everything else under `sdlc-studio/`): a
   cross-reference inside an artefact - a test spec's Stories Covered table, a
   Traceability row, a bug's Affects link - must name a real file too.

5. skill help pages (`help/**/*.md`): a relative `.md` link must name a file, resolved from
   `help/` as a reader's click is. Only `help/` is read; the rest of the skill tree stays
   payload (see below).

`--staged` runs every pass over the tree the commit will record: the index, written
out to a temporary directory, rather than the working tree. A link or loading-guide
cell naming a file only the working tree holds is reported as untracked (a
CHANGELOG.md the commit lacks is still reported missing by the anchor check), and a
tracked file deleted only in the working tree still resolves, because the commit
carries it. The pre-commit hook
passes it; CI checks out the commit, so there the working tree is the commit.

Why pass 4 is scoped to the workspace and NOT to the skill tree: the skill tree
is PAYLOAD. Its templates and best-practice guides deliberately ship links that
resolve in a CONSUMING project rather than here (`../epics/EP{{epic_id}}-...md`,
`path/to/guide.md`, `../prd.md`) - 56 of them. Flagging those would make the
guard cry wolf on its own product, and a guard that cries wolf is one people
learn to ignore. The workspace, by contrast, is real artefacts whose links a
reader actually clicks on GitHub, so every one of them must resolve.

Usage:
    python3 tools/check_links.py [--root DIR] [--repo-root DIR]
                                 [--workspace DIR] [--allow TARGET ...]
                                 [--allow-body "SRC -> TARGET" ...] [--staged]

Exits non-zero when any real broken reference is found.
"""
from __future__ import annotations

import argparse
import os
import re
import subprocess
import sys
import tempfile
from collections.abc import Callable
from pathlib import Path

DEFAULT_ROOT = ".claude/skills/sdlc-studio"


def _load_link_refs():
    """The skill's shipped `lib/link_refs.py`, which owns the inbound-reference scan, the
    link rewrite and the code-blind line reader this guard shares with the runtime.

    The runtime's retitle and this guard must never disagree about which links are references
    or where a fenced block ends: a three-character toggle released a ````markdown block on its
    inner ```, and the documented example beneath it was then reported as a live broken
    reference. So the functions live once, in shipped code, and are imported here.

    The `lib` package is loaded BY PATH under a private name rather than by putting the skill's
    `scripts/` directory on `sys.path`: that directory holds dozens of modules with ordinary names
    (`config`, `status`, `plan`, `gate`), and prepending it would shadow them for every other
    module sharing this process. Loading the package, not the file, keeps the module's own
    `from . import sdlc_md` working."""
    import importlib  # noqa: PLC0415 - local: only this loader needs it
    import importlib.util  # noqa: PLC0415
    lib_dir = Path(__file__).resolve().parents[1] / DEFAULT_ROOT / "scripts" / "lib"
    spec = importlib.util.spec_from_file_location(
        "check_links_lib", lib_dir / "__init__.py", submodule_search_locations=[str(lib_dir)])
    assert spec and spec.loader
    pkg = importlib.util.module_from_spec(spec)
    sys.modules["check_links_lib"] = pkg
    spec.loader.exec_module(pkg)
    return importlib.import_module("check_links_lib.link_refs")


link_refs = _load_link_refs()
sdlc_md = link_refs.sdlc_md

# Illustrative link examples that are not real references.
DEFAULT_ALLOW = {"doc.md#section-name"}

# Body links (pass 4) that are deliberately unresolvable, keyed "<src> -> <target>" where
# <src> is the artefact's path relative to the workspace. Empty by default and meant to stay
# that way: a workspace artefact's links are navigation a reader clicks, so the honest remedy
# for a broken one is to fix the link, not to silence the guard. The hook exists only so a
# genuinely illustrative link (a bug report QUOTING the broken link it reports) can be named
# out loud rather than quietly weakening the pass's scope.
DEFAULT_BODY_ALLOW: set[str] = set()

_ID_RE = re.compile(r"\{#([\w-]+)\}")
_HEADING_RE = re.compile(r"^#{1,6}\s+(.*)")
_REF_RE = re.compile(r"([\w./-]+\.md)#([\w-]+)")
# Any markdown link to a `.md` file (anchored or not) - used by the root-docs file pass.
# The skill tree is NOT scanned this way, except for its `help/` pages (pass 5): its templates
# and doc examples carry many legitimate non-resolving bare links (`../prd.md`,
# `path/to/guide.md`), so only anchored intra-skill references are checked there. Root docs
# (README, AGENTS, ...) link to real files.
_LINK_RE = link_refs.LINK_RE
# The help pass also reads a link that carries a title, `](a.md "t")`, `](a.md 't')` or
# `](a.md (t))`, a title holding a backslash-escaped delimiter, and a target in angle
# brackets, `](<a.md> "t")`, which `_LINK_RE` skips, and a reference-style definition
# `[x]: a.md "t"`. An angle bracket is read only when it is closed.
_TITLED_LINK_RE = re.compile(
    r"\]\((?P<lt><)?(?P<target>[\w./-]+\.md)(?:#[\w-]+)?(?(lt)>)"
    r"(?:\s+(?:\"(?:[^\"\\]|\\.)*\"|'(?:[^'\\]|\\.)*'|\((?:[^)\\]|\\.)*\)))?\)")
_REF_DEF_RE = link_refs._REF_DEF_RE

# Repo-root docs that link into the skill (and each other) but sit outside the skill tree,
# so the skill-scoped scan never saw them.
ROOT_DOCS = ("README.md", "AGENTS.md", "CLAUDE.md", "CONTRIBUTING.md",
             "SECURITY.md", "SUPPORT.md", "INSTALL.md", "CHANGELOG.md")


FILE_MISSING = "[file missing]"
UNTRACKED = "[untracked: the commit does not carry it - stage it, or drop the link]"

#: How a pass tags a target the checked tree lacks, given the paths the link might mean.
Tagger = Callable[..., str]


def _file_missing(*_targets: Path) -> str:
    """The tag for a target the checked tree lacks, when that tree is the working tree."""
    return FILE_MISSING


def untracked_tagger(export: Path, worktree: Path) -> Tagger:
    """The tag for a target the exported index lacks: untracked when the working tree holds
    the same path, so the reader is told to stage it, and missing otherwise. A target that
    climbs out of the export is outside the repository, so it is missing."""
    def tag(*targets: Path) -> str:
        for target in targets:
            try:
                rel = Path(os.path.normpath(target)).relative_to(export)
            except ValueError:
                continue
            if (worktree / rel).exists():
                return UNTRACKED
        return FILE_MISSING
    return tag


def slug(text: str) -> str:
    """GitHub-style heading slug (after stripping any explicit {#id})."""
    text = _ID_RE.sub("", text).strip().lower()
    text = re.sub(r"[^\w\s-]", "", text)
    return re.sub(r"\s+", "-", text)


def index_anchors(root: Path) -> tuple[dict[str, set[str]], set[str]]:
    """Map each markdown file (relpath) to its anchors; return (anchors, files)."""
    anchors: dict[str, set[str]] = {}
    files: set[str] = set()
    for path in root.rglob("*.md"):
        rel = str(path.relative_to(root))
        files.add(rel)
        found: set[str] = set()
        for line in path.read_text(encoding="utf-8").splitlines():
            found.update(_ID_RE.findall(line))
            m = _HEADING_RE.match(line)
            if m:
                found.add(slug(m.group(1)))
        anchors[rel] = found
    return anchors, files


def _candidates(src: str, tgt: str) -> list[str]:
    """Root-relative paths a reference might mean: file-relative, then root-relative.

    The skill mixes conventions: a `help/x.md` file may link `../reference-y.md`
    (relative to itself) or `reference-y.md` (relative to the skill root). A
    reference resolves if either reading lands on a real file. Candidates that
    normalise above the root are dropped (out of skill scope, not our concern).
    """
    out: list[str] = []
    for cand in (os.path.normpath(os.path.join(os.path.dirname(src), tgt)),
                 os.path.normpath(tgt)):
        cand = cand.replace(os.sep, "/")
        if not cand.startswith("..") and cand not in out:
            out.append(cand)
    return out


def check(root: Path, allow: set[str], *, tag: Tagger = _file_missing) -> list[str]:
    """Return a list of human-readable broken-reference messages."""
    anchors, files = index_anchors(root)
    broken: list[str] = []
    seen: set[tuple[str, int, str, str]] = set()
    for path in root.rglob("*.md"):
        src = str(path.relative_to(root))
        for i, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            for tgt, anc in _REF_RE.findall(line):
                if f"{tgt}#{anc}" in allow or f"{os.path.normpath(tgt)}#{anc}" in allow:
                    continue
                key = (src, i, tgt, anc)
                if key in seen:
                    continue
                seen.add(key)
                cands = _candidates(src, tgt)
                if not cands:
                    continue  # resolves outside the skill root; out of scope
                existing = [c for c in cands if c in files]
                if not existing:
                    broken.append(f"{src}:{i} -> {tgt}#{anc} "
                                  f"{tag(*(root / c for c in cands))}")
                elif not any(anc in anchors[c] for c in existing):
                    broken.append(f"{src}:{i} -> {tgt}#{anc} [anchor missing]")
    return sorted(broken)


def check_index_links(workspace: Path, *, tag: Tagger = _file_missing) -> list[str]:
    """File-existence for the workspace indexes' row links (`sdlc-studio/**/_index.md`
    plus the `archive/` sub-indexes).

    The gap this closes: an index row is a link to an artefact file, and nothing checked
    that the file was there. The skill scan sees only the skill tree and the root-docs
    scan only the root docs, so a row pointing at a deleted artefact resolved nowhere and
    was reported by nobody - the index went on advertising an artefact that is not there.

    Every row link - live index or `archive/` sub-index - is resolved RELATIVE TO THE FILE
    IT SITS IN, which is what a reader's click does. An archived row therefore has to climb
    to the type directory (`../../x.md`), because archiving moves the ROW into
    `<type>/archive/<release>/` and leaves the FILE in `<type>/`. This pass once read an
    archived row against the type directory as well, which passed the wrong-depth bare
    filenames the archiver used to copy across verbatim - 361 rows that all 404ed. Returns
    [] when the workspace does not exist (a consuming repo need not have one).
    """
    broken: list[str] = []
    if not workspace.is_dir():
        return broken
    for path in sorted(workspace.rglob("*.md")):
        parts = path.relative_to(workspace).parts
        if path.name != "_index.md" and "archive" not in parts:
            continue  # artifact bodies are not index rows; only the indexes are checked
        for i, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            if not line.lstrip().startswith("|"):
                continue  # a row link, not the index's prose links
            for tgt in _LINK_RE.findall(line):
                if (path.parent / tgt).exists():
                    continue
                rel = path.relative_to(workspace.parent).as_posix()
                broken.append(f"{rel}:{i} -> {tgt} {tag(path.parent / tgt)}")
    return sorted(broken)


# A link in a fence or a code span is an example, not a reference: the shipped reader
# blanks them and keeps the line count, so a reported line number still points at the line.
_without_code = link_refs.without_code


def check_body_links(workspace: Path, allow: set[str], *,
                     tag: Tagger = _file_missing) -> list[str]:
    """File-existence for the relative `.md` links inside workspace artefact BODIES.

    The gap this closes: pass 3 reads index ROWS. An artefact's own cross-references - the
    Stories Covered table in a test spec, a Traceability row, an Affects link - were scanned
    by nobody, so an artefact could carry dead references indefinitely. TS0001 did: 13 links
    written `../../stories/...` from `test-specs/`, one level too deep, every one a 404.

    Scope: every `*.md` under the workspace EXCEPT `_index.md` and anything under an
    `archive/` directory - those are pass 3's rows, and double-reporting them would be noise.
    The skill tree is not touched at all (see the module docstring: it is payload).

    Each link is resolved RELATIVE TO THE FILE IT SITS IN, which is what a reader's click
    does. Anchors are ignored; only the file must exist. Returns [] when the workspace does
    not exist (a consuming repo need not have one).
    """
    broken: list[str] = []
    if not workspace.is_dir():
        return broken
    for path in sorted(workspace.rglob("*.md")):
        rel_parts = path.relative_to(workspace).parts
        if path.name == "_index.md" or "archive" in rel_parts:
            continue  # index rows and archived rows belong to check_index_links
        src = path.relative_to(workspace).as_posix()
        for i, line in enumerate(_without_code(path.read_text(encoding="utf-8")), 1):
            for tgt in _LINK_RE.findall(line):
                if f"{src} -> {tgt}" in allow:
                    continue
                if (path.parent / tgt).exists():
                    continue
                rel = path.relative_to(workspace.parent).as_posix()
                broken.append(f"{rel}:{i} -> {tgt} {tag(path.parent / tgt)}")
    return sorted(broken)


def check_help_page_links(root: Path, *, tag: Tagger = _file_missing) -> list[str]:
    """File-existence for the relative `.md` links on the skill's help pages (`help/**/*.md`).

    The skill tree is payload (see the module docstring), but a help page is not a template:
    it is read in place and its links are clicked from `help/`. The reference catalogue linked
    each reference by bare name, which resolves under `help/` to nothing, and no pass noticed.
    Each link is resolved relative to the page it sits in, anchors ignored, code spans and
    fences blanked as the sibling passes do. A link title (an escaped quote in it too), a
    target in angle brackets and a reference-style definition are read as well as the bare
    form, and a page under a subdirectory of `help/` is read.
    Only `help/` is read; templates and guides keep their placeholder links.
    """
    broken: list[str] = []
    help_dir = root / "help"
    if not help_dir.is_dir():
        return broken
    for path in sorted(help_dir.rglob("*.md")):
        rel = path.relative_to(root).as_posix()
        text = path.read_text(encoding="utf-8")
        raw_lines = text.splitlines()
        for i, line in enumerate(_without_code(text), 1):
            targets = [m.group("target") for m in _TITLED_LINK_RE.finditer(line)]
            # a definition is read from the raw line, unless a fence blanked the line
            definition = _REF_DEF_RE.match(raw_lines[i - 1]) if line else None
            if definition:
                targets.append(definition.group(2))
            for tgt in targets:
                if (path.parent / tgt).exists():
                    continue
                broken.append(f"{rel}:{i} -> {tgt} {tag(path.parent / tgt)}")
    return sorted(broken)


# The retitle's inbound-reference scan and rewrite, shipped so an installed skill has them.
inbound_references = link_refs.inbound_references
rewrite_inbound_links = link_refs.rewrite_inbound_links


def check_root_docs(repo_root: Path, *, tag: Tagger = _file_missing) -> list[str]:
    """File-existence for the repo-root docs' markdown links (README, AGENTS, CLAUDE, ...).
    These sit outside the skill tree, so the skill scan never saw them; a link is checked
    against the linking file's own directory (root-relative), anchors ignored (root docs
    rarely target a cross-file anchor).

    Code spans and fences are blanked first, exactly as `check_body_links` does and for
    exactly the reason its docstring gives: a link inside backticks is an EXAMPLE, not a
    reference. This pass read raw lines while its sibling stripped them, so the same text
    meant two different things depending on which directory it sat in - and a CHANGELOG
    entry could not describe the link form a guard had learned to accept without failing
    that guard on its own example."""
    broken: list[str] = []
    for name in ROOT_DOCS:
        path = repo_root / name
        if not path.exists():
            continue
        for i, line in enumerate(_without_code(path.read_text(encoding="utf-8")), 1):
            for tgt in _LINK_RE.findall(line):
                if not (path.parent / tgt).exists():
                    broken.append(f"{name}:{i} -> {tgt} {tag(path.parent / tgt)}")
    return sorted(broken)


#: A markdown link carrying an anchor, the path part optional (`(#x)` names the linking file).
_ANCHORED_LINK_RE = re.compile(r"\]\(([\w./-]*)#([\w-]+)\)")


def _heading_slugs(path: Path) -> set[str]:
    """The anchors GitHub renders for `path`'s headings, a repeated slug suffixed `-1`, `-2`."""
    seen: dict[str, int] = {}
    out: set[str] = set()
    for line in _without_code(path.read_text(encoding="utf-8")):
        m = _HEADING_RE.match(line)
        if not m:
            continue
        base = slug(m.group(1))
        n = seen.get(base, 0)
        seen[base] = n + 1
        out.add(base if n == 0 else f"{base}-{n}")
    return out


def check_changelog_anchors(repo_root: Path) -> list[str]:
    """Every `CHANGELOG.md#anchor` link in the root docs, `docs/` and the CHANGELOG itself must
    name a CHANGELOG heading. The root-docs pass checks the file only, so a release cut that
    renames a heading broke each link into it silently. Scoped to the CHANGELOG: other anchors in
    these documents are not measured here."""
    changelog = repo_root / "CHANGELOG.md"
    # No CHANGELOG is named at each link into it, never read as a clean pass over nothing.
    anchors = _heading_slugs(changelog) if changelog.is_file() else None
    docs = [repo_root / name for name in ROOT_DOCS]
    if (repo_root / "docs").is_dir():
        docs += sorted((repo_root / "docs").rglob("*.md"))
    broken: list[str] = []
    for path in docs:
        if not path.is_file():
            continue
        rel = path.relative_to(repo_root).as_posix()
        for i, line in enumerate(_without_code(path.read_text(encoding="utf-8")), 1):
            for tgt, anc in _ANCHORED_LINK_RE.findall(line):
                target = (path.parent / tgt).resolve() if tgt else path.resolve()
                if target != changelog.resolve():
                    continue
                if anchors is None:
                    broken.append(f"{rel}:{i} -> CHANGELOG.md#{anc} [file missing]")
                elif anc not in anchors:
                    broken.append(f"{rel}:{i} -> CHANGELOG.md#{anc} [anchor missing]")
    return broken


#: A cell whose content is a TEMPLATE rather than a path (`help/{type}.md`, `{domain}`).
_TEMPLATED = re.compile(r"\{[^}]*\}")
#: A cell that is a command to run, not a file to load.
_INVOCATION = re.compile(r"\b(python3|bash|npm|rg)\b")
#: A path-shaped token. The extension list is DELIBERATELY open: an allowlist of six suffixes
#: made every other one a silent exemption, so a cell naming `notes/x.txt` or `tools/x.toml`
#: fell through to `prose` and was never looked at. Any dotted suffix on a path-shaped token is
#: a path claim, and a claim is what this check exists to test.
_PATH_CELL = re.compile(r"^([A-Za-z0-9_./-]+\.[A-Za-z0-9]{1,8})(#[A-Za-z0-9_-]+)?$")
#: The script argument inside an invocation cell - the one token that names a file. The cell
#: keeps its `invocation` kind, because the shipped contract is that a command is classified OUT
#: as a command; what is new is that the file it names is still required to exist.
_INVOKED_PATH = re.compile(r"\b([A-Za-z0-9_./-]+\.(?:py|sh|js|ts))\b")


def loading_guide_cells(skill_root: Path) -> list[dict]:
    """Every Progressive Loading Guide cell that PRESENTS A PATH, classified.

    `{cell, path, anchor, kind}` where `kind` is `anchored`, `bare`, `templated`, `invocation` or
    `prose`. Only the first two name a resolvable file; the rest are classified OUT explicitly so
    an exemption is a decision on the page rather than a pattern that quietly matched nothing.

    The existing link passes match `[text](file.md#anchor)` forms, so they are blind to a BARE cell
    and to any non-`.md` path - which is how five cells shipped naming `modules/trd/c4-diagrams.md`
    when the tree holds `templates/modules/trd/c4-diagrams.md`. A remembered prefix the tree does
    not use is exactly the class this reads for.
    """
    skill = Path(skill_root)
    text = (skill / "SKILL.md").read_text(encoding="utf-8")
    # The HEADING, not the first mention of the phrase. `find` on the bare phrase matched a
    # sentence in the intro instead, so the block ended at the next heading and the sweep read
    # ZERO cells while reporting clean - a check that matches nothing is the failure this whole
    # story is about, reproduced in the checker for it.
    m = re.search(r"^#{2,3} .*Progressive Loading Guide.*$", text, re.M)
    if not m:
        raise ValueError("no Progressive Loading Guide HEADING in SKILL.md - the section was "
                         "renamed, and a check that matches nothing reports clean")
    block = text[m.end():]
    nxt = re.search(r"^#{2} ", block, re.M)
    if nxt:
        block = block[:nxt.start()]
    if not block.strip():
        raise ValueError("the Progressive Loading Guide section is empty - refusing to report "
                         "clean over nothing")
    out: list[dict] = []
    # Which columns hold LABELS rather than paths, decided per table from its own header. The
    # sweep skipped column 0 unconditionally on the premise that it is always a task or flag
    # label - true of the guide's first table, false of its second, which is headed
    # `| Path | Purpose |`. Six path cells sat in column 0 and were never examined, by a check
    # whose entire purpose is to examine them. Read the header instead of assuming it.
    label_cols: set[int] = {0}
    for line in block.splitlines():
        if not line.startswith("|") or re.match(r"^\|[\s:|-]+\|$", line):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        heads = [c.lower().strip("* ") for c in cells]
        if heads and heads[0] in ("path", "file", "read"):
            # A header row naming its first column as a path: nothing here is a label.
            label_cols = set()
            continue
        if heads and heads[0] in ("task", "flag", "when", "command", "goal", "type"):
            label_cols = {0}
            continue
        for i, cell in enumerate(cells):
            if i in label_cols:
                continue
            if not cell or cell == "-":
                continue
            bare = cell.strip("`").strip()
            if _TEMPLATED.search(bare):
                out.append({"cell": cell, "path": None, "anchor": None, "kind": "templated"})
                continue
            if _INVOCATION.search(bare):
                # The KIND is unchanged - a command is still classified out as a command, which
                # is the shipped contract. What is new is the script it names: a guide row
                # telling a reader to run something that is not on disk is the same broken
                # promise as one telling them to load a file that is not there.
                hit = _INVOKED_PATH.search(bare)
                out.append({"cell": cell, "path": hit.group(1) if hit else None,
                            "anchor": None, "kind": "invocation"})
                continue
            link = re.match(r"^\[[^\]]+\]\(([^)]+)\)$", bare)
            target = link.group(1) if link else bare
            m = _PATH_CELL.match(target)
            if not m:
                out.append({"cell": cell, "path": None, "anchor": None, "kind": "prose"})
                continue
            out.append({"cell": cell, "path": m.group(1), "anchor": m.group(2),
                        "kind": "anchored" if m.group(2) else "bare"})
    return out


def check_loading_guide(skill_root: Path, *, tag: Tagger = _file_missing) -> list[str]:
    """Every guide cell naming a path that is not on disk.

    NOT APPLICABLE when the root has no `SKILL.md` or no guide section - a consuming project need
    not have one, and this binary runs against theirs. `loading_guide_cells` still RAISES when asked
    directly, and `test_the_live_guide_has_a_heading` pins that THIS repository has the section, so
    a rename here reddens a test rather than quietly becoming not-applicable. That is the seam:
    absent-by-design is a no-op, absent-by-accident is a failure, and the two are told apart by who
    is asking rather than by guessing.
    """
    skill = Path(skill_root)
    if not (skill / "SKILL.md").is_file():
        return []
    if not re.search(r"^#{2,3} .*Progressive Loading Guide.*$",
                     (skill / "SKILL.md").read_text(encoding="utf-8"), re.M):
        return []
    errors = []
    for c in loading_guide_cells(skill):
        if not c["path"]:
            continue
        if not (skill / c["path"]).exists():
            if tag(skill / c["path"]) == UNTRACKED:
                errors.append(f"SKILL.md loading guide: {c['cell']} names {c['path']!r}, which "
                              f"is untracked: the commit does not carry it - stage it, or "
                              f"correct the cell")
                continue
            errors.append(f"SKILL.md loading guide: {c['cell']} names {c['path']!r}, which is not "
                          f"on disk - a reader told to load it gets nothing")
    return errors


def _run_passes(root: Path, repo_root: Path, workspace: Path, allow: set[str],
                body_allow: set[str], tag: Tagger = _file_missing) -> list[str]:
    """Every pass over one tree, a missing target named by `tag`."""
    return (check(root, allow, tag=tag) + check_loading_guide(root, tag=tag)
            + check_root_docs(repo_root, tag=tag) + check_changelog_anchors(repo_root)
            + check_index_links(workspace, tag=tag)
            + check_body_links(workspace, body_allow, tag=tag)
            + check_help_page_links(root, tag=tag))


class StagedError(Exception):
    """The index cannot be read, or a path to check lies outside the repository."""


def check_staged(root: Path, repo_root: Path, workspace: Path, allow: set[str],
                 body_allow: set[str]) -> list[str]:
    """Every pass over the tree the commit will record rather than the working tree.

    The index is written out to a temporary directory (`git checkout-index`, which reads the
    index git names in GIT_INDEX_FILE, so a hook judging `git commit -a` or a pathspec commit
    reads that commit's own index) and each path is checked at its place there. A target the
    index lacks but the working tree holds is tagged untracked. Raises StagedError when the
    current directory is not in a repository, a path lies outside it, or the export fails."""
    top = subprocess.run(["git", "rev-parse", "--show-toplevel"], capture_output=True,
                         text=True)
    if top.returncode != 0:
        raise StagedError("--staged reads the index of a git repository, and the current "
                          "directory is not in one")
    worktree = Path(top.stdout.strip()).resolve()
    with tempfile.TemporaryDirectory(prefix="check-links-staged-") as d:
        export = Path(d).resolve()
        mapped: list[Path] = []
        for path in (root, repo_root, workspace):
            try:
                mapped.append(export / path.resolve().relative_to(worktree))
            except ValueError:
                raise StagedError(f"--staged checks the tree the commit records; "
                                  f"{path.resolve()} is outside the repository at "
                                  f"{worktree}") from None
        out = subprocess.run(["git", "checkout-index", "--all", f"--prefix={export}/"],
                             capture_output=True, text=True)
        if out.returncode != 0:
            raise StagedError("the index could not be written out to check: "
                              + (out.stderr.strip() or f"git exited {out.returncode}"))
        return _run_passes(mapped[0], mapped[1], mapped[2], allow, body_allow,
                           untracked_tagger(export, worktree))


def main(argv: list[str] | None = None) -> int:
    """Parse arguments, run the check, and report."""
    p = argparse.ArgumentParser(
        prog="check_links.py",
        description="Verify intra-skill markdown anchor links resolve.",
    )
    p.add_argument("--root", default=DEFAULT_ROOT, help=f"Skill root (default: {DEFAULT_ROOT})")
    p.add_argument("--repo-root", dest="repo_root", default=None,
                   help="Repo root for the root-docs pass (default: inferred from --root)")
    p.add_argument("--workspace", default=None,
                   help="SDLC workspace whose index-row links are file-checked "
                        "(default: <repo-root>/sdlc-studio; skipped when absent)")
    p.add_argument("--allow", action="append", default=[],
                   help="Additional allowlisted `file.md#anchor` target (repeatable)")
    p.add_argument("--allow-body", dest="allow_body", action="append", default=[],
                   help="Allowlist a deliberately unresolvable body link, given as "
                        "\"<path-in-workspace> -> <target>\" (repeatable)")
    p.add_argument("--staged", action="store_true",
                   help="Check the tree the commit will record (the index), not the working "
                        "tree, naming a link to a file only the working tree holds as untracked "
                        "(the pre-commit hook passes it)")
    args = p.parse_args(argv)

    root = Path(args.root)
    if not root.exists():
        print(f"error: root does not exist: {root}", file=sys.stderr)
        return 2
    # The repo root is where the root docs live: given explicitly, or inferred by walking up
    # from the skill root past `.claude/skills/<name>` (three levels) when that shape holds.
    if args.repo_root is not None:
        repo_root = Path(args.repo_root)
    elif root.name == "sdlc-studio" and root.parent.name == "skills":
        repo_root = root.parents[2]
    else:
        repo_root = Path(".")
    workspace = Path(args.workspace) if args.workspace else repo_root / "sdlc-studio"
    allow = set(DEFAULT_ALLOW) | set(args.allow)
    body_allow = set(DEFAULT_BODY_ALLOW) | set(args.allow_body)
    if args.staged:
        try:
            broken = check_staged(root, repo_root, workspace, allow, body_allow)
        except StagedError as exc:
            print(f"error: {exc}", file=sys.stderr)
            return 2
    else:
        broken = _run_passes(root, repo_root, workspace, allow, body_allow)
    if broken:
        print(f"Broken markdown links ({len(broken)}):")
        for b in broken:
            print(f"  {b}")
        return 1
    print("All markdown links resolve (anchors, root docs, index rows, artefact bodies, help pages).")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        sys.exit(130)
    except Exception as exc:  # noqa: BLE001 - top-level guard
        print(f"error: {exc}", file=sys.stderr)
        sys.exit(1)
