#!/usr/bin/env python3
"""Write a release notes file's links as full addresses pinned to the tag being published.

The notes are written from `docs/`, so their links are relative to it. GitHub reads a relative
link in a release body from the repository root, so published as they stand they lead nowhere.
The release workflow runs this over the notes before it publishes them.

Each relative link becomes `https://github.com/<repo>/blob/<tag>/<path>` (`tree` for a folder,
`raw` for an image). The path must exist in the tagged tree, and a `#heading` must be one the
tagged file has; otherwise nothing is written and the exit status is 1. Links with a scheme, and
text inside code spans and fenced blocks, are left as they are.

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

_FENCE = re.compile(r"(?m)^[ \t]*(`{3,}|~{3,})[^\n]*$")
_SPAN = re.compile(r"(?<!`)(`+)(?!`)(?:(?!\n[ \t]*\n).)+?(?<!`)\1(?!`)", re.S)
_TARGETS = (
    re.compile(r"\]\(\s*(<[^<>\n]*>|(?:[^()\s]|\([^()\s]*\))*)"
               r"(?:\s+(?:\"[^\"]*\"|'[^']*'|\([^()]*\)))?\s*\)"),       # inline link or image
    re.compile(r"(?m)^ {0,3}\[(?!\^)[^\]\n]+\]:[ \t]*(<[^<>\n]*>|\S+)"),   # reference definition
    re.compile(r"(?:href|src)\s*=\s*\"([^\"\n]*)\""),                       # raw HTML
    re.compile(r"(?:href|src)\s*=\s*'([^'\n]*)'"),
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


def anchors(markdown: str) -> set[str]:
    """The anchors GitHub gives a markdown file: each heading's slug, numbered where it repeats,
    and any `<a id>` or `<a name>`."""
    prose = _without_fences(markdown)
    found = set(re.findall(r"<a\s+(?:id|name)\s*=\s*[\"']([^\"']+)[\"']", prose))
    seen: dict[str, int] = {}
    for heading in re.findall(r"(?m)^ {0,3}#{1,6}[ \t]+(.*?)[ \t]*#*[ \t]*$", prose):
        heading = re.sub(r"!?\[([^\]]*)\]\([^)]*\)", r"\1", heading)
        slug = re.sub(r"[^\w\- ]", "", heading.strip().lower()).replace(" ", "-")
        count = seen.get(slug, 0)
        seen[slug] = count + 1
        found.add(f"{slug}-{count}" if count else slug)
    return found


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
    return text, problems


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
