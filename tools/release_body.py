#!/usr/bin/env python3
"""Write a release notes file's links as full addresses pinned to the tag being published.

The notes are written from `docs/`, so their links are relative to it. GitHub reads a relative
link in a release body from the repository root, so published as they stand they lead nowhere.
The release workflow runs this over the notes before it publishes them.

Each relative link becomes `https://github.com/<repo>/blob/<tag>/<path>` (`tree` for a folder,
`raw` for an image). The path must exist in the tagged tree, and a `#heading` must be one the
tagged file has; otherwise nothing is written and the exit status is 1. Links with a scheme, and
text inside code spans and fenced blocks, are left as they are.

The rewrite is then checked by broader patterns than its own. Anything in the result that could
still be a relative link stops it the same way, naming the line. Only a closed fenced block and a
backtick span on one line are read as code by that check, so it can stop text that is no link.

Usage:
    python3 tools/release_body.py --tag v1.2.3 --notes docs/release-notes-v1.2.3.md \
        --repo owner/name [--out FILE]
"""
from __future__ import annotations

import argparse
import posixpath
import re
import subprocess
import sys
from pathlib import Path
from urllib.parse import unquote

_FENCE = re.compile(r"(?m)^[ \t]*(`{3,}(?![^\n]*`)|~{3,})[^\n]*$")
_SPAN = re.compile(r"(?<!`)(`+)(?!`)(?:(?!\n[ \t]*\n).)+?(?<!`)\1(?!`)", re.S)
_TARGETS = (
    re.compile(r"\]\(\s*(<[^<>\n]*>|(?:[^()\s]|\([^()\s]*\))*)"
               r"(?:\s+(?:\"(?:\\.|[^\"\\])*\"|'(?:\\.|[^'\\])*'|\([^()]*\)))?\s*\)"),  # inline
    re.compile(r"(?m)^(?: {0,3}(?:>|(?:[-*+]|\d{1,9}[.)])[ \t]))*[ \t]{0,3}"
               r"\[(?!\^)[^\]\n]+\]:[ \t]*(<[^<>\n]*>|\S+)"),             # reference definition
    re.compile(r"(?i)(?:href|src)\s*=\s*\"([^\"\n]*)\""),                  # raw HTML
    re.compile(r"(?i)(?:href|src)\s*=\s*'([^'\n]*)'"),
    re.compile(r"(?i)<[a-z][^<>\n]*?[\s/](?:href|src)\s*=\s*([^\s\"'=<>`]+)"),
)
_FULL = re.compile(r"[a-zA-Z][a-zA-Z0-9+.-]*:|//")
_IMAGES = (".png", ".jpg", ".jpeg", ".gif", ".svg", ".webp")


def _blank(text: str) -> str:
    return re.sub(r"[^\n]", " ", text)


def _without_fences(text: str) -> str:
    """`text` with every fenced block blanked, offsets unchanged."""
    out, fence = [], None
    for line in text.splitlines(keepends=True):
        mark = _FENCE.match(line.rstrip("\r\n"))
        if fence is None and mark:
            fence = mark.group(1)
            out.append(_blank(line))
        elif fence is not None:
            if mark and mark.group(1).startswith(fence) and line.strip() == mark.group(1):
                fence = None
            out.append(_blank(line))
        else:
            out.append(line)
    return "".join(out)


# The final check. It shares no link pattern with the rewrite above, so a link the rewrite cannot
# see is not thereby hidden from the check. Its targets are read ahead and never consumed, so one
# cannot hide the next.
_SKIP = r"(?:[ \t\r]|\n(?:[ \t]*>)*)*"     # spaces, a line break and a quoted line's `>`
_LEFT = (
    re.compile(r"\](?:\(|:)" + _SKIP + r"<?(?=(?P<to>\S*))"),
    re.compile(r"(?i)(?<![a-z])(?P<name>href|src|srcset|poster|longdesc|background)" + _SKIP + "="
               + _SKIP + r"(?=\"(?P<double>[^\"]*)\"|'(?P<single>[^']*)'|(?P<to>[^\s\"'>]*))"),
)
_OPEN = re.compile(r"( {0,3})(`{3,}(?=[^`]*$)|~{3,}).*")
_BURIED = re.compile(r"(?:\t| {4}|[ \t]*(?:(?:>|[-*+]|\d{1,9}[.)])[ \t]*)+)[ \t]*(?:```|~~~)")
_TAIL = re.compile(r"\]\(\s*(?:<[^<>`]*>|(?:\\.|[^()\s\\`]|\([^()\s`]*\))*)"
                   r"(?:\s+(?:\"(?:\\.|[^\"\\`])*\"|'(?:\\.|[^'\\`])*'|\([^()\\`]*\)))?\s*\)")
#: HTML that runs past a blank line, inside which a fence or a backtick is not markdown.
_HTML_RUNS = (("<!--", "-->"), ("<pre", "</pre>"), ("<script", "</script>"),
              ("<style", "</style>"), ("<textarea", "</textarea>"), ("<?", "?>"),
              ("<![cdata[", "]]>"))


def _spans(line: str) -> tuple[list[tuple[int, int]], int | None]:
    """The simple backtick spans of one line, and where the line stops being simple enough to
    read them (None when it never does): an escaped or unpaired backtick, HTML, a link tail
    holding a backtick, or a span reaching over a table's cells."""
    spans, at = [], 0
    while at < len(line):
        if line[at] == "\\":
            if line[at + 1:at + 2] == "`":
                return spans, at
            at += 2
        elif line[at] == "`":
            run = len(line[at:]) - len(line[at:].lstrip("`"))
            close = re.compile(rf"(?<!`)`{{{run}}}(?!`)").search(line, at + run)
            if not close:
                return spans, at
            inside = line[at + run:close.start()]
            if inside.endswith("\\") or re.search(r"(?<!\\)\|", inside):
                return [], at
            spans.append((at, close.end()))
            at = close.end()
        elif re.match(r"<[A-Za-z/!?]", line[at:]):
            return spans, at
        elif line.startswith("](", at):
            tail = _TAIL.match(line, at)
            if not tail:
                return spans, at
            at = tail.end()
        else:
            at += 1
    return spans, None


def _without_code(text: str) -> str:
    """`text` with only what is unambiguously code blanked, offsets unchanged: a closed fenced
    block, and a simple backtick span on one line. In doubt the text is left to be checked."""
    lines = [part for part in re.split(r"(?<=\n)", text) if part]
    out, at = [], 0
    fences_trusted, doubtful, html, closer = True, False, False, None
    while at < len(lines):
        line = lines[at]
        body = line.rstrip("\r\n")
        if not body.strip():
            doubtful = html = False
        elif closer:
            fences_trusted = fences_trusted and not re.search(r"```|~~~", body)
            if closer in body.lower():
                closer, doubtful = None, True
        else:
            html = html or re.match(r"[ \t>*+-]*<", body) is not None
            mark = _OPEN.fullmatch(body)
            if mark and fences_trusted and not html:
                end = _closing(lines, at, mark)
                if end is not None:
                    out.extend(_blank(part) for part in lines[at:end + 1])
                    at, doubtful = end + 1, False
                    continue
            if mark or _BURIED.match(body) or (html and re.search(r"```|~~~", body)):
                fences_trusted = False
            spans, stop = _spans(body)
            if not doubtful:
                for start, end in spans:
                    line = line[:start] + " " * (end - start) + line[end:]
            doubtful = doubtful or stop is not None
            seen = line.lower()     # the spans are blanked, so a marker inside one is not read
            for opening, ending in _HTML_RUNS:
                found = seen.find(opening)
                if found >= 0 and ending not in seen[found + len(opening):]:
                    closer = ending
                    break
        out.append(line)
        at += 1
    return "".join(out)


def _closing(lines: list[str], at: int, mark: re.Match) -> int | None:
    """The line closing the fence `mark` opens at `at`, or None when it is not closed, or a line
    inside is indented less than the opening, which would end a list item and the fence with it."""
    indent, fence = len(mark.group(1)), mark.group(2)
    end = re.compile(rf" {{{indent},3}}{fence[0]}{{{len(fence)},}}[ \t]*")
    for number in range(at + 1, len(lines)):
        body = lines[number].rstrip("\r\n")
        if end.fullmatch(body):
            return number
        if body.strip() and len(body) - len(body.lstrip(" ")) < indent:
            return None
    return None


def left_relative(text: str) -> list[str]:
    """Each line of `text` holding something that could still be a relative link."""
    text = re.sub(r"\r\n?", "\n", text)      # a lone return ends a line in markdown too
    prose = _without_code(text)
    numbers = set()
    for rx in _LEFT:
        for match in rx.finditer(prose):
            found = match.groupdict()
            target = next((found[k] for k in ("to", "double", "single")
                           if found.get(k) is not None), "")
            targets = target.split(",") if (found.get("name") or "").lower() == "srcset" \
                else [target]
            if not all(_FULL.match(t.strip()) for t in targets):
                numbers.add(prose.count("\n", 0, match.start()))
    lines = text.split("\n")
    return [f"line {n + 1} may still hold a relative link: {lines[n].strip()}"
            for n in sorted(numbers)]


def anchors(markdown: str) -> set[str]:
    """The anchors GitHub gives a markdown file: each heading's slug, numbered where it repeats,
    and any `<a id>` or `<a name>`."""
    prose = _without_comments(_without_fences(markdown))
    found = set(re.findall(r"<a\s+(?:id|name)\s*=\s*[\"']([^\"']+)[\"']", prose))
    seen: dict[str, int] = {}
    for heading in _headings(prose):
        slug = re.sub(r"[^\w\- ]", "", _rendered(heading).strip().lower()).replace(" ", "-")
        count = seen.get(slug, 0)
        seen[slug] = count + 1
        found.add(f"{slug}-{count}" if count else slug)
    return found


def _without_comments(prose: str) -> str:
    """`prose` without its HTML comments; a `<!--` inside a code span opens none. One in a `#`
    heading leaves a mark no slug keeps, so the space after it still counts, as on GitHub."""
    def gone(m: re.Match) -> str:
        if m.group(1):
            return m.group(1)
        line = prose[prose.rfind("\n", 0, m.start()) + 1:m.start()]
        return "\0" if re.match(r" {0,3}#{1,6}[ \t]", line) else _blank(m.group(0))
    return re.sub(r"(?ms)(`[^`\n]*`)|<!--.*?-->|^ {0,3}<!--.*\Z", gone, prose)


def _headings(prose: str) -> list[str]:
    """The text of each heading in order, written with `#` or underlined with `=` or `-`."""
    headings, para, block = [], [], False
    for line in prose.splitlines():
        atx = re.match(r" {0,3}#{1,6}[ \t]+(.*?)(?:[ \t]+#+)?[ \t]*$", line)
        if atx:
            headings.append(atx.group(1))
            para, block = [], False
        elif not line.strip():
            para, block = [], False
        elif para and re.fullmatch(r" {0,3}(?:=+|-+)[ \t]*", line):
            headings.append("\n".join(para))
            para = []
        elif not para and re.match(r" {4}|\t| {0,3}(?:[>|<]|(?:[-*+]|\d{1,9}[.)])[ \t])", line):
            block = True     # a list, quote, table, HTML or indented code: no underline heads it
        elif not block:
            para.append(line.strip())
    return headings


def _rendered(heading: str) -> str:
    """A heading's text as GitHub renders it, for its slug: a link's label, no HTML tag and no
    `_emphasis_` marks, with a code span's text as written."""
    parts = re.split(r"(`[^`]*`)", re.sub(r"!?\[([^\]]*)\]\([^)]*\)", r"\1", heading))
    for n in range(0, len(parts), 2):
        text = re.sub(r"<[A-Za-z/][^<>]*>", "", parts[n])
        parts[n] = re.sub(r"(?<![^\W_])(?<!\\)(_{1,3})(?=[^\s_])(.+?)(?<=[^\s_])\1(?![^\W_])",
                          r"\2", text)
    return "".join(parts)


def _git(root: Path, *args: str) -> str | None:
    r = subprocess.run(["git", "-C", str(root), *args], capture_output=True, text=True,
                       encoding="utf-8", errors="replace", check=False)
    return r.stdout if r.returncode == 0 else None


def pinned(target: str, *, notes: str, tag: str, repo: str, root: Path) -> str:
    """The full address for the relative `target` of a link in the file `notes`.

    Raises ValueError where the tagged tree lacks the file, or the file lacks the heading."""
    path, hashed, anchor = target.partition("#")
    if not path:
        path = notes if hashed else ""
    elif path.startswith("/"):
        path = path.lstrip("/") or "."
    else:
        path = posixpath.join(posixpath.dirname(notes), path)
    if not path:
        raise ValueError("a link names no target")
    path = posixpath.normpath(path)
    real = "" if path == "." else unquote(path)
    kind = None
    if not real.startswith(".."):
        kind = (_git(root, "cat-file", "-t", f"{tag}:{real}") or "").strip() or None
    if kind is None:
        raise ValueError(f"{target}: {tag} holds no {real or path}")
    if anchor:
        if kind == "blob" and real.lower().endswith(".md"):
            has = unquote(anchor) in anchors(_git(root, "show", f"{tag}:{real}") or "")
        else:
            has = kind == "blob" and re.fullmatch(r"L\d+(-L\d+)?", anchor) is not None
        if not has:
            raise ValueError(f"{target}: {real} at {tag} has no heading #{anchor}")
    view = "tree" if kind == "tree" else "raw" if real.lower().endswith(_IMAGES) else "blob"
    shown = "" if path == "." else f"/{path}"
    return f"https://github.com/{repo}/{view}/{tag}{shown}{hashed}{anchor}"


def rewrite(text: str, *, notes: str, tag: str, repo: str, root: Path) -> tuple[str, list[str]]:
    """`text` with each relative link pinned to `tag`, and what stops it being published."""
    prose = _SPAN.sub(lambda m: _blank(m.group(0)), _without_fences(text))
    spans, problems = {}, []
    for rx in _TARGETS:
        for match in rx.finditer(prose):
            start, end = match.span(1)
            if start < end and text[start] == "<" and text[end - 1] == ">":
                start, end = start + 1, end - 1
            target = text[start:end]
            if _FULL.match(target):
                continue
            try:
                spans[(start, end)] = pinned(target, notes=notes, tag=tag, repo=repo, root=root)
            except ValueError as err:
                problems.append(str(err))
    for (start, end), address in sorted(spans.items(), reverse=True):
        text = text[:start] + address + text[end:]
    return text, problems + left_relative(text)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--tag", required=True, help="the tag being published")
    parser.add_argument("--notes", required=True, help="the notes file, from the repository root")
    parser.add_argument("--repo", required=True, help="owner/name on GitHub")
    parser.add_argument("--root", default=".", help="the repository (default: here)")
    parser.add_argument("--out", help="write here instead of standard output")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    root = Path(args.root)
    text = (root / args.notes).read_text(encoding="utf-8")
    body, problems = rewrite(text, notes=Path(args.notes).as_posix(), tag=args.tag,
                             repo=args.repo, root=root)
    if problems:
        for problem in problems:
            print(f"release notes link: {problem}", file=sys.stderr)
        return 1
    if args.out:
        Path(args.out).write_text(body, encoding="utf-8")
    else:
        sys.stdout.write(body)
    return 0


if __name__ == "__main__":
    sys.exit(main())
