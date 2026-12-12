"""Inbound markdown references to a workspace artefact: finding them and repointing them.

A retitle renames an artefact's file, so every relative `.md` link that resolves to the old
filename must be found first and rewritten after. A link is an inline `[text](path.md)` or a
reference-style definition `[label]: path.md`, and it counts whether it sits in the SDLC
workspace or in a Markdown file directly in the project root, such as a README. Both halves live here, in the shipped
runtime, so an installed skill with no repository around it can rename an artefact without
leaving a link dangling. The skill's own source repository's link checker shares the
inline-link pattern and the code-blanking with these functions, so it agrees with the retitle
about inline links; it does not read reference-style definitions.

A reference-style definition counts after a blockquote or list marker, and not when it is
indented four or more columns, or when the padding after a list marker reaches five or more
columns, which makes it an indented code block. A tab counts to the next tab stop (every four
columns), as CommonMark reads it, so `- \t[x]: a.md` is a definition and `-\t  [x]: a.md` is
code. A target followed by a further
suffix (`old.md.bak`) and a definition with an empty label are not references.

A link inside a fenced block or an inline code span is an example, not a reference: the
finder skips it and the rewriter leaves it alone. Fences are read with `sdlc_md.fence_step`,
the CommonMark fence rule `lib/sdlc_md.py` owns.

Pure functions: this module reads the workspace and returns text; it writes nothing. Usage:

    from lib import link_refs
    refs = link_refs.inbound_references(repo_root, "CR0001-old-title.md")
    new_text, n = link_refs.rewrite_inbound_links(text, "CR0001-old-title.md", "CR0001-new.md")
"""
from __future__ import annotations

import re
from pathlib import Path

from . import sdlc_md

# Any markdown link to a `.md` file, anchored or not; group 1 is the target without its anchor.
LINK_RE = re.compile(r"\]\(([\w./-]+\.md)(?:#[\w-]+)?\)")

# The same link split into the parts a rewrite keeps: `](`, the target, the anchor, `)`.
_INBOUND_LINK_RE = re.compile(r"(\]\()([\w./-]+\.md)(#[\w-]+)?(\))")

# A container marker that may precede a definition on its line: a blockquote `>`, or a
# bullet or ordered list marker followed by a space or a tab. Its column decides the rest.
_CONTAINER = re.compile(r">|(?:[-+*]|\d{1,9}[.)])(?=[ \t])")

# The definition itself, once its containers and indentation are read: `[label]:` with a
# label that holds a non-space character, the target (optionally in angle brackets), its
# anchor. Groups: the label part before the target, the target, the anchor, `>` if any.
_REF_DEF_BODY_RE = re.compile(
    r"(\[(?=[ \t]*[^\]\s])[^\]]+\]:[ \t]*<?)([\w./-]+\.md)(#[\w-]+)?(>?)(?=\s|$)")


def _whitespace_end(line: str, pos: int, col: int) -> tuple[int, int]:
    """The position and column after the spaces and tabs at `pos`, a tab reaching the next
    multiple of four columns."""
    while pos < len(line) and line[pos] in " \t":
        col = col + 4 - col % 4 if line[pos] == "\t" else col + 1
        pos += 1
    return pos, col


def _ref_def(line: str) -> re.Match | None:
    """The reference-style definition on `line`, or None when the line holds none.

    Blockquote and list markers are read in turn, tracking the column each one's content
    starts at; the definition counts only when it is indented less than four columns past
    the innermost content column, so a line CommonMark reads as indented code is not one."""
    pos = col = content = 0
    while True:
        pos, col = _whitespace_end(line, pos, col)
        if col - content > 3:
            return None   # indented code
        marker = _CONTAINER.match(line, pos)
        if not marker:
            return _REF_DEF_BODY_RE.match(line, pos)
        col += marker.end() - pos
        pos = marker.end()
        if marker.group() == ">":
            # one column of the following space or tab belongs to the marker
            content = col + 1 if line[pos:pos + 1] in (" ", "\t") else col
            if line[pos:pos + 1] == " ":
                pos, col = pos + 1, col + 1
            continue
        _end, padded = _whitespace_end(line, pos, col)
        # padding of five or more columns: the content starts one column past the marker
        content = padded if padded - col <= 4 else col + 1


class _RefDefReader:
    """`_ref_def` in the shape of a compiled pattern's `match`, which is how the skill's own
    source repository's link checker reads a definition line (`_REF_DEF_RE.match(line)`)."""

    @staticmethod
    def match(line: str) -> re.Match | None:
        return _ref_def(line)


_REF_DEF_RE = _RefDefReader()

_SPAN_RE = re.compile(r"`[^`]*`")


def without_code(text: str) -> list[str]:
    """The document's lines with every fenced block and inline code span blanked out.

    A link inside backticks or a fence is an example, not a reference, so a document can
    quote a broken link without being reported for it. The line count is preserved, so a
    line number taken from the result still points at the line a reader opens."""
    out: list[str] = []
    fence = None
    for line in text.splitlines():
        fence, is_fence_line = sdlc_md.fence_step(line.lstrip(), fence)
        if is_fence_line or fence is not None:
            out.append("")
            continue
        out.append(_SPAN_RE.sub("", line))
    return out


def inbound_references(repo_root: Path | str, target_name: str,
                       workspace: Path | str | None = None) -> list[dict]:
    """Every markdown link across the SDLC workspace that resolves to the artefact file
    `target_name` (a bare filename, e.g. `CR0001-foo.md`), for a retitle to rewrite or name.

    Each item: {"path": abspath, "rel": path relative to the repo root, "line": 1-based,
    "target": the link's `.md` target, "immutable": bool}. `immutable` marks a reference the
    retitle must NOT rewrite - a row in an `archive/<release>/` sub-index, which archive.py
    alone owns; the caller refuses the retitle and names it rather than leaving it dangling.

    Two exclusions keep the scan to references a retitle is responsible for: the live
    `_index.md` of a type (the retitle updates the target's own row through reconcile, not
    here) and the target file itself. Fenced and inline-code links are ignored (they are
    examples, not references). Besides the workspace, the Markdown files directly in the repo
    root (a README) are scanned, never those in its other directories. Returns [] when neither
    holds a reference - a consuming repo need not have a workspace."""
    root = Path(repo_root)
    ws = Path(workspace) if workspace else root / "sdlc-studio"
    out: list[dict] = []
    paths = sorted(ws.rglob("*.md")) if ws.is_dir() else []
    paths += [p for p in sorted(root.glob("*.md")) if p not in paths]
    for path in paths:
        parts = path.relative_to(ws).parts if path.is_relative_to(ws) else ()
        in_archive = "archive" in parts
        if path.name == "_index.md" and not in_archive:
            continue  # the live index is reconcile's domain (the retitle syncs it there)
        if path.name == target_name:
            continue  # the artefact itself
        raw = path.read_text(encoding="utf-8")
        raw_lines = raw.splitlines()
        for i, line in enumerate(without_code(raw), 1):
            targets = LINK_RE.findall(line)
            # a definition is read from the raw line, unless a fence blanked the line
            definition = _ref_def(raw_lines[i - 1]) if line else None
            if definition:
                targets.append(definition.group(2))
            for tgt in targets:
                if Path(tgt).name == target_name:
                    out.append({"path": str(path),
                                "rel": path.relative_to(root).as_posix(),
                                "line": i, "target": tgt, "immutable": in_archive})
    return out


def rewrite_inbound_links(text: str, old_name: str, new_name: str) -> tuple[str, int]:
    """`text` with every markdown link whose target basename is `old_name` repointed to
    `new_name`, preserving each link's directory prefix and anchor. A reference-style
    definition (`[label]: path.md`) is repointed as an inline link is. Returns (new_text, n)
    where n counts the lines changed.

    Fenced blocks and inline-code spans are left untouched, so an example link that quotes
    the old filename survives a rename - the same code-blindness `inbound_references` uses to
    find them, so the finder and the rewriter agree about which references are real. Every
    line keeps its own terminator, so a CRLF file stays CRLF."""
    def repl(m: re.Match) -> str:
        inner = m.group(2)
        if Path(inner).name != old_name:
            return m.group(0)
        prefix = inner[: len(inner) - len(old_name)]
        return f"{m.group(1)}{prefix}{new_name}{m.group(3) or ''}{m.group(4)}"

    def _sub(seg: str) -> str:
        return _INBOUND_LINK_RE.sub(repl, seg)

    out: list[str] = []
    fence = None
    changed = 0
    for raw in text.splitlines(keepends=True):
        parts = raw.splitlines()
        line = parts[0] if parts else raw
        ending = raw[len(line):]   # the line's own terminator, kept as it was
        fence, is_fence_line = sdlc_md.fence_step(line.lstrip(), fence)
        if is_fence_line or fence is not None:
            out.append(raw)   # illustration: a rename never rewrites an example
            continue
        # a definition is read from the whole line, as the finder reads it
        definition = _ref_def(line)
        redone = (line[:definition.start()] + repl(definition) + line[definition.end():]
                  if definition else line)
        line_changed = redone != line
        line = redone
        # rewrite only the segments OUTSIDE inline code spans (odd `-split indices are code)
        segs = line.split("`")
        for k in range(0, len(segs), 2):
            new_seg = _sub(segs[k])
            if new_seg != segs[k]:
                segs[k] = new_seg
                line_changed = True
        out.append("`".join(segs) + ending)
        if line_changed:
            changed += 1
    return "".join(out), changed
