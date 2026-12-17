#!/usr/bin/env python3
"""SDLC Studio repo map: pure-Python source indexer and LEXICAL relevance ranker.

Build an index of symbols and imports across the repository, then query it
with a story description to produce a ranked file list for the Agent Prompt
Template. No ctags dependency.

Ranking is lexical: token overlap between the query and each file's declared
symbols, plus a flat import in-degree hub bonus. It is NOT a semantic call
graph, reference graph, or PageRank over identifiers (imports are matched by
basename, only Python is AST-parsed). For graph-based ranking, use Aider's
repo map / RepoMapper as a soft dependency. See reference-repo-map.md#repo-map-limits.

Subcommands:
  build  Walk the repo, extract symbols and imports, write the index.
  query  Rank files by relevance to a story or free-text query.
  stats  Print index size and top-10 hub files by in-degree.
  blast  Print a unit's blast-radius note: callers, entry points, docs, pinning tests.

Output: JSON at sdlc-studio/.local/repo-map.json
"""
from __future__ import annotations

import argparse
import ast
import json
import os
import re
import subprocess
import sys
import time
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterable

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lib import sdlc_md  # noqa: E402
import complexity  # noqa: E402  (sibling; per-function complexity for the map)
# The family root resolver, not a second path-joining idiom: `resolve_root` honours a root
# the caller named and discovers upward from the default `.`, `under_root` anchors a
# relative --out/--map on it. Build and query must not disagree about where the map lives.
import verify_ac  # noqa: E402  (sibling; reused via the module, per the monkeypatch rule)

#: Where `build` writes the map and `query`, `stats` and `blast` read it, under the root.
DEFAULT_MAP = "sdlc-studio/.local/repo-map.json"

# Languages are identified by extension. Each language provides a symbol
# extractor and an import extractor. Python uses the stdlib ast module;
# every other language uses regex. Regex extractors are intentionally
# shallow: they capture names and lines, not types.
SUPPORTED_EXTENSIONS = {
    ".py": "python",
    ".ts": "typescript",
    ".tsx": "typescript",
    ".js": "javascript",
    ".jsx": "javascript",
    ".mjs": "javascript",
    ".cjs": "javascript",
    ".go": "go",
    ".rs": "rust",
    ".java": "java",
    ".kt": "kotlin",
    ".cs": "csharp",
    ".rb": "ruby",
    ".php": "php",
    ".swift": "swift",
}

# Directories to skip by default. Users can extend via --ignore.
DEFAULT_IGNORES = {
    ".git",
    ".hg",
    ".svn",
    "node_modules",
    "__pycache__",
    ".pytest_cache",
    ".mypy_cache",
    ".ruff_cache",
    "dist",
    "build",
    "target",
    "out",
    ".next",
    ".nuxt",
    ".svelte-kit",
    "venv",
    ".venv",
    "env",
    ".env",
    ".tox",
    ".vscode",
    ".idea",
    "coverage",
    ".DS_Store",
}

# Regex patterns per language. Each returns an iterable of
# (name, kind, line_number) tuples for symbols, or strings for imports.
_TS_SYMBOL_RE = re.compile(
    r"^\s*(?:export\s+)?(?:default\s+)?"
    r"(?:(?:async\s+)?function\s+(?P<fn>[A-Za-z_$][\w$]*)"
    r"|class\s+(?P<cls>[A-Za-z_$][\w$]*)"
    r"|(?:const|let|var)\s+(?P<var>[A-Za-z_$][\w$]*)\s*="
    r"|interface\s+(?P<iface>[A-Za-z_$][\w$]*)"
    r"|type\s+(?P<ty>[A-Za-z_$][\w$]*)\s*=)",
    re.M,
)
_TS_IMPORT_RE = re.compile(
    r"""(?:import\s+[^"']*?from\s+['"]([^'"]+)['"]|require\(\s*['"]([^'"]+)['"]\s*\))""",
    re.M,
)

_GO_SYMBOL_RE = re.compile(
    r"^\s*(?:func\s+(?:\([^)]*\)\s+)?(?P<fn>[A-Za-z_][\w]*)"
    r"|type\s+(?P<ty>[A-Za-z_][\w]*)\s+(?:struct|interface)\b)",
    re.M,
)
_GO_IMPORT_RE = re.compile(r'^\s*(?:import\s+)?"([^"]+)"', re.M)

_RS_SYMBOL_RE = re.compile(
    r"^\s*(?:pub\s+)?(?:async\s+)?(?:fn\s+(?P<fn>[A-Za-z_][\w]*)"
    r"|struct\s+(?P<st>[A-Za-z_][\w]*)"
    r"|enum\s+(?P<en>[A-Za-z_][\w]*)"
    r"|trait\s+(?P<tr>[A-Za-z_][\w]*))",
    re.M,
)
_RS_IMPORT_RE = re.compile(r"^\s*use\s+([\w:]+)", re.M)

_JAVA_SYMBOL_RE = re.compile(
    r"^\s*(?:public|private|protected)?\s*(?:static\s+)?"
    r"(?:class|interface|enum|record)\s+(?P<cls>[A-Za-z_][\w]*)",
    re.M,
)
_JAVA_IMPORT_RE = re.compile(r"^\s*import\s+(?:static\s+)?([\w.]+)\s*;", re.M)

_CS_SYMBOL_RE = re.compile(
    r"^\s*(?:public|internal|private|protected)?\s*"
    r"(?:class|interface|struct|enum|record)\s+(?P<cls>[A-Za-z_][\w]*)",
    re.M,
)
_CS_IMPORT_RE = re.compile(r"^\s*using\s+([\w.]+)\s*;", re.M)

_RUBY_SYMBOL_RE = re.compile(
    r"^\s*(?:class|module|def)\s+(?P<name>[A-Za-z_][\w]*)",
    re.M,
)
_RUBY_IMPORT_RE = re.compile(r"^\s*require(?:_relative)?\s+['\"]([^'\"]+)['\"]", re.M)

_PHP_SYMBOL_RE = re.compile(
    r"^\s*(?:final|abstract)?\s*(?:class|interface|trait)\s+(?P<cls>[A-Za-z_][\w]*)"
    r"|\s*function\s+(?P<fn>[A-Za-z_][\w]*)",
    re.M,
)
_PHP_IMPORT_RE = re.compile(r"^\s*use\s+([\w\\\\]+)\s*;", re.M)

_SWIFT_SYMBOL_RE = re.compile(
    r"^\s*(?:public|private|internal|open)?\s*"
    r"(?:class|struct|enum|protocol|func)\s+(?P<name>[A-Za-z_][\w]*)",
    re.M,
)
_SWIFT_IMPORT_RE = re.compile(r"^\s*import\s+([\w.]+)", re.M)


@dataclass
class FileEntry:
    language: str
    symbols: list[dict] = field(default_factory=list)
    imports: list[str] = field(default_factory=list)
    in_degree: int = 0

    def to_dict(self) -> dict:
        """Serialise this entry to a plain dict for JSON output."""
        return {
            "language": self.language,
            "symbols": self.symbols,
            "imports": self.imports,
            "in_degree": self.in_degree,
        }


def parse_python(text: str) -> tuple[list[dict], list[str]]:
    """Extract symbols and imports from Python source via the ast module."""
    try:
        tree = ast.parse(text)
    except (SyntaxError, ValueError):
        # 3.10 raises ValueError, not SyntaxError, for source holding a null byte.
        return _parse_python_regex(text)

    symbols: list[dict] = []
    imports: list[str] = []

    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            symbols.append({"name": node.name, "kind": "function", "line": node.lineno,
                            "cognitive": complexity.cognitive_complexity(node),
                            "cyclomatic": complexity.cyclomatic_complexity(node)})
        elif isinstance(node, ast.ClassDef):
            symbols.append({"name": node.name, "kind": "class", "line": node.lineno})
        elif isinstance(node, ast.Import):
            for alias in node.names:
                imports.append(alias.name)
        elif isinstance(node, ast.ImportFrom):
            module = node.module or ""
            imports.append(module)
    return symbols, imports


def _parse_python_regex(text: str) -> tuple[list[dict], list[str]]:
    """Regex fallback when `ast.parse` rejects the source (incomplete files, null bytes)."""
    sym_re = re.compile(
        r"^(?:\s*)(?:async\s+)?(?:def|class)\s+([A-Za-z_][\w]*)",
        re.M,
    )
    imp_re = re.compile(r"^(?:from\s+(\S+)\s+import|import\s+(\S+))", re.M)
    symbols: list[dict] = []
    for m in sym_re.finditer(text):
        line = text[: m.start()].count("\n") + 1
        symbols.append({"name": m.group(1), "kind": "function", "line": line})
    imports: list[str] = []
    for m in imp_re.finditer(text):
        imports.append(m.group(1) or m.group(2) or "")
    return symbols, imports


def parse_with_regex(
    text: str, symbol_re: re.Pattern, import_re: re.Pattern
) -> tuple[list[dict], list[str]]:
    """Extract symbols and imports for non-Python languages via regex."""
    symbols: list[dict] = []
    for m in symbol_re.finditer(text):
        groups = m.groupdict()
        for kind_key, name in groups.items():
            if name:
                line = text[: m.start()].count("\n") + 1
                symbols.append({"name": name, "kind": kind_key, "line": line})
                break
    imports: list[str] = []
    for m in import_re.finditer(text):
        for g in m.groups():
            if g:
                imports.append(g)
                break
    return symbols, imports


LANGUAGE_PARSERS = {
    "python": parse_python,
    "typescript": lambda t: parse_with_regex(t, _TS_SYMBOL_RE, _TS_IMPORT_RE),
    "javascript": lambda t: parse_with_regex(t, _TS_SYMBOL_RE, _TS_IMPORT_RE),
    "go": lambda t: parse_with_regex(t, _GO_SYMBOL_RE, _GO_IMPORT_RE),
    "rust": lambda t: parse_with_regex(t, _RS_SYMBOL_RE, _RS_IMPORT_RE),
    "java": lambda t: parse_with_regex(t, _JAVA_SYMBOL_RE, _JAVA_IMPORT_RE),
    "kotlin": lambda t: parse_with_regex(t, _JAVA_SYMBOL_RE, _JAVA_IMPORT_RE),
    "csharp": lambda t: parse_with_regex(t, _CS_SYMBOL_RE, _CS_IMPORT_RE),
    "ruby": lambda t: parse_with_regex(t, _RUBY_SYMBOL_RE, _RUBY_IMPORT_RE),
    "php": lambda t: parse_with_regex(t, _PHP_SYMBOL_RE, _PHP_IMPORT_RE),
    "swift": lambda t: parse_with_regex(t, _SWIFT_SYMBOL_RE, _SWIFT_IMPORT_RE),
}


def walk_source_files(root: Path, ignores: set[str]) -> Iterable[Path]:
    """Yield source files under root, skipping ignored dirs.

    Hidden directories are pruned everywhere except at the repo root, so
    top-level dotdirs such as .claude/ are indexed while nested caches like
    src/.cache are not.
    """
    root_str = str(root)
    for dirpath, dirnames, filenames in os.walk(root):
        at_root = dirpath == root_str
        # Prune in-place so os.walk doesn't descend into ignored or (below the
        # root) hidden directories.
        dirnames[:] = [
            d for d in dirnames
            if d not in ignores and (at_root or not d.startswith("."))
        ]
        for name in filenames:
            ext = os.path.splitext(name)[1].lower()
            if ext in SUPPORTED_EXTENSIONS:
                yield Path(dirpath) / name


def build_index(root: Path, ignores: set[str]) -> dict[str, FileEntry]:
    """Parse every source file and build a path -> FileEntry map."""
    root = root.resolve()
    entries: dict[str, FileEntry] = {}
    for path in walk_source_files(root, ignores):
        rel = str(path.relative_to(root))
        ext = path.suffix.lower()
        language = SUPPORTED_EXTENSIONS[ext]
        try:
            text = path.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
        parser = LANGUAGE_PARSERS.get(language)
        if not parser:
            continue
        symbols, imports = parser(text)
        entries[rel] = FileEntry(
            language=language,
            symbols=symbols,
            imports=imports,
        )
    compute_in_degree(entries)
    return entries


def basename_index(paths: Iterable[str]) -> dict[str, list[str]]:
    """stem and filename -> the indexed paths carrying them, for import matching."""
    basenames: dict[str, list[str]] = {}
    for path in paths:
        name = os.path.basename(path)
        stem = os.path.splitext(name)[0]
        basenames.setdefault(stem, []).append(path)
        basenames.setdefault(name, []).append(path)
    return basenames


def import_candidates(imp: str, basenames: dict[str, list[str]]) -> list[str]:
    """The indexed paths an import statement may name.

    Deliberately crude - a regex indexer cannot do real module resolution - and ONE
    definition, because every reader of this graph (the hub score, the gate's test
    selection) must resolve an import the same way. Two rules become two answers, and
    a selection that resolved differently from the index it claims to read would narrow
    a test run on edges the index does not have.
    """
    imp_clean = imp.strip("\"'").rstrip(".")      # quotes, trailing dots
    if imp_clean.startswith("./"):
        imp_clean = imp_clean[2:]
    tail = os.path.basename(imp_clean)
    tail_stem = os.path.splitext(tail)[0]
    return basenames.get(tail_stem) or basenames.get(tail) or []


def dependents_index(imports_by_path: dict[str, list[str]]) -> dict[str, set[str]]:
    """path -> the set of indexed paths that import it (one hop).

    Takes a plain path -> imports mapping so it reads a built index and a serialised
    `repo-map.json` alike, and resolves through `import_candidates`, so the reverse graph
    is the same graph the in-degree score is computed from.
    """
    basenames = basename_index(imports_by_path)
    out: dict[str, set[str]] = {path: set() for path in imports_by_path}
    for importer, imports in imports_by_path.items():
        for imp in imports or []:
            for cand in import_candidates(imp, basenames):
                if cand != importer:
                    out.setdefault(cand, set()).add(importer)
    return out


def compute_in_degree(entries: dict[str, FileEntry]) -> None:
    """Set in_degree on each entry based on how many other files import it.

    Imports are resolved heuristically (see `import_candidates`): we match import
    substrings against file paths. This is intentionally crude because a regex indexer
    cannot do real module resolution; the point is to find hub files, not build a call
    graph.
    """
    if not entries:
        return
    basenames = basename_index(entries)
    for importer, entry in entries.items():
        for imp in entry.imports:
            for cand in import_candidates(imp, basenames):
                if cand != importer:
                    entries[cand].in_degree += 1


def _git_out(root: Path, *argv: str) -> str | None:
    """Stdout of `git -C root argv`, stripped, or None when git fails or the root is no checkout.
    The GIT_* variables a hook exports are dropped so the root's own checkout answers."""
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    try:
        proc = subprocess.run(["git", "-C", str(root), *argv], capture_output=True, text=True,
                              check=False, timeout=60, env=env)
    except (OSError, subprocess.SubprocessError, ValueError):
        return None
    return proc.stdout.strip() if proc.returncode == 0 else None


def write_index(entries: dict[str, FileEntry], out_path: Path, root: Path) -> None:
    """Serialise the index to JSON at out_path."""
    data = {
        "version": 1,
        "generated_at": sdlc_md.now_iso8601(),
        "commit": _git_out(root, "rev-parse", "HEAD"),
        "root": str(root.resolve()),
        "files": {path: entry.to_dict() for path, entry in entries.items()},
    }
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(data, indent=2), encoding="utf-8")


# -----------------------------------------------------------------------------
# Query
# -----------------------------------------------------------------------------

_CAMEL_RE = re.compile(r"([a-z0-9])([A-Z])")
_SNAKE_RE = re.compile(r"[_\-]")


def tokenise(text: str) -> set[str]:
    """Break a story or description into relevance tokens.

    Tokens are >=3 char lowercase words, plus CamelCase splits and
    snake_case splits. Stopwords removed to cut noise.
    """
    stop = {
        "the", "and", "for", "with", "that", "this", "from", "into", "when",
        "then", "given", "must", "should", "user", "users", "have", "has",
        "will", "can", "any", "all", "but", "not", "are", "was", "were",
        "new", "old", "been", "their", "its", "own", "use", "using", "via",
        "api", "ui", "page", "file", "class", "type", "function", "method",
        "ac", "story", "epic", "test", "tests",
    }
    words = re.findall(r"[A-Za-z][A-Za-z0-9_]{2,}", text)
    expanded: set[str] = set()
    for w in words:
        # Split CamelCase
        snake = _CAMEL_RE.sub(r"\1_\2", w).lower()
        for part in _SNAKE_RE.split(snake):
            if len(part) >= 3 and part not in stop:
                expanded.add(part)
    return expanded


def score_file(path: str, entry: FileEntry, tokens: set[str]) -> tuple[float, list[str]]:
    """Return (score, matched_tokens) for one file against a token set.

    Files with zero token matches always score 0 regardless of in_degree.
    This prevents hub files from polluting every query result.
    """
    score = 0.0
    matched: set[str] = set()

    path_tokens = tokenise(path)
    for t in tokens:
        if t in path_tokens:
            score += 2.0
            matched.add(t)

    for sym in entry.symbols:
        sym_tokens = tokenise(sym["name"])
        for t in tokens:
            if t in sym_tokens:
                score += 3.0
                matched.add(t)

    if not matched:
        return 0.0, []

    # Hub bonus only when the file was already matched on content
    score += entry.in_degree * 0.5

    return score, sorted(matched)


def query_index(map_path: Path, story_text: str, top_n: int) -> list[dict]:
    """Rank indexed files by relevance to story_text, top_n results."""
    data = sdlc_md.read_json(map_path, None)
    if data is None:
        raise ValueError(f"{map_path} is not valid JSON")
    entries = data.get("files", {})
    tokens = tokenise(story_text)
    if not tokens:
        return []

    scored: list[tuple[float, str, list[str], int]] = []
    for path, file_data in entries.items():
        entry = FileEntry(
            language=file_data.get("language", ""),
            symbols=file_data.get("symbols", []),
            imports=file_data.get("imports", []),
            in_degree=file_data.get("in_degree", 0),
        )
        score, matched = score_file(path, entry, tokens)
        if score > 0:
            scored.append((score, path, matched, entry.in_degree))

    scored.sort(key=lambda t: (-t[0], t[1]))
    top = scored[:top_n]
    return [
        {
            "path": path,
            "score": round(score, 2),
            "matched": matched,
            "in_degree": in_degree,
        }
        for score, path, matched, in_degree in top
    ]


# -----------------------------------------------------------------------------
# Blast radius note
# -----------------------------------------------------------------------------

#: The note's ceiling in tokens, counted the way every brief is (`resume_brief.estimate_tokens`).
BLAST_TOKEN_CAP = 300
#: The four groups, in the order the note prints them.
BLAST_GROUPS = ("Callers", "Entry points", "Shipped docs", "Pinning tests")

_MAIN_GUARD_RE = re.compile(r"""^if\s+__name__\s*==\s*["']__main__["']\s*:""")
_CENSUS_SUBJECT_RE = re.compile(r"^#\s*test-census-subject:\s*(\S+)\s*$")
_IMPORT_WORD_RE = re.compile(r"\b(?:import|from|require|use|include|using)\b")


class BlastRefused(Exception):
    """The note cannot be written: names the fault and its fix. The CLI exits 2 on it."""


def _is_test_path(path: str) -> bool:
    """A test file by name or folder: `test_x.py`, `x_test.py`, `x.test.ts`, or under `tests/`."""
    parts = path.split("/")
    name = parts[-1]
    stem = os.path.splitext(name)[0]
    return (name.startswith("test_") or stem.endswith("_test") or ".test." in name
            or ".spec." in name or any(p in ("tests", "test", "__tests__") for p in parts[:-1]))


def _read_lines(root: Path, rel: str) -> list[str]:
    try:
        text = (root / rel).read_text(encoding="utf-8", errors="ignore")
    except OSError:
        return []
    # Newlines only (\n, \r\n, \r), the lines ast counts: str.splitlines() also splits on
    # form feed, vertical tab and the Unicode separators, which shifts every later line.
    lines = re.split(r"\r\n|\r|\n", text)
    if lines and lines[-1] == "":
        lines.pop()
    return lines


def _python_import_line(lines: list[str], target: str, basenames: dict) -> int:
    """The ast line of the first Python import resolving to `target`; 0 when there is none."""
    try:
        tree = ast.parse("\n".join(lines))
    except (SyntaxError, ValueError):
        return 0
    found = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            names = [a.name for a in node.names]
        elif isinstance(node, ast.ImportFrom):
            names = [node.module or ""]
        else:
            continue
        if any(target in import_candidates(n, basenames) for n in names):
            found.append(node.lineno)
    return min(found, default=0)


# A Python source line that opens with an import statement at column 0, as the extractor
# that recorded the edge reads it: the only lines an unparseable file is scanned on, so an
# indented docstring usage line or a comment naming the module is never the import.
_PY_IMPORT_LINE_RE = re.compile(r"(?:import|from)\s")


def _import_line(lines: list[str], imports: list[str], target: str, basenames: dict,
                 path: str = "") -> int:
    """The 1-based line of the first import in `lines` that resolves to `target`, else 1.

    A Python file is read through the ast, so a docstring or comment naming the module
    beside an import word is never taken for the import. A Python file the ast cannot parse is
    scanned on lines opening `import` or `from` only; none found, the answer is 1."""
    py = path.endswith(".py")
    if py:
        line = _python_import_line(lines, target, basenames)
        if line:
            return line
    for imp in imports:
        if target not in import_candidates(imp, basenames):
            continue
        tail = os.path.splitext(os.path.basename(imp.strip("\"'").rstrip(".")))[0]
        word = re.compile(r"\b" + re.escape(tail) + r"\b") if tail else None
        if word is None:
            continue
        hits = [n for n, line in enumerate(lines, 1) if word.search(line)
                and not (py and not _PY_IMPORT_LINE_RE.match(line))]
        for n in hits:
            if _IMPORT_WORD_RE.search(lines[n - 1]):
                return n
        if hits:
            return hits[0]
    return 1


def _tracked_markdown(root: Path) -> list[str]:
    """Tracked `*.md` paths outside `sdlc-studio/`; the walk when the root is no checkout."""
    rels: list[str] = []
    if (root / ".git").exists():
        # A hook exports the GIT_* variables that locate a repository; `git -C` does not
        # override them, so they are dropped and the root's own checkout is the one listed.
        env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
        try:
            proc = subprocess.run(["git", "-C", str(root), "ls-files", "-z", "--", "*.md"],
                                  capture_output=True, text=True, check=False, timeout=60,
                                  env=env)
        except (OSError, subprocess.SubprocessError):
            proc = None
        if proc is not None and proc.returncode == 0:
            rels = [r for r in proc.stdout.split("\0") if r]
    else:
        for dirpath, dirnames, filenames in os.walk(root):
            dirnames[:] = [d for d in dirnames if not d.startswith(".") and d != "node_modules"]
            rels += [os.path.relpath(os.path.join(dirpath, f), root).replace(os.sep, "/")
                     for f in filenames if f.endswith(".md")]
    return sorted(r for r in set(rels) if r.split("/")[0] != "sdlc-studio")


def blast_entries(root: Path, files: dict, affects: list[str]) -> dict[str, list[tuple[str, int]]]:
    """Group -> sorted `(path, line)` entries for a unit that changes `affects`.

    `files` is the map's `files` table. Callers are the non-test files importing an Affects
    file, one hop, an Affects file never its own caller; entry points are the files with an
    `if __name__ == "__main__":` guard among the Affects files and everything that reaches
    them through imports; docs are tracked markdown outside `sdlc-studio/` naming an Affects
    file by its file name; pinning tests are the test files importing an Affects file or
    naming it in their `test-census-subject` line. One entry per file, at its first line."""
    imports_by_path = {p: list((e or {}).get("imports") or []) for p, e in files.items()}
    dependents = dependents_index(imports_by_path)
    basenames = basename_index(imports_by_path)
    declared = set(affects)
    callers: dict[str, int] = {}
    tests: dict[str, int] = {}
    reach: set[str] = set(declared)
    frontier = list(declared)
    while frontier:
        nxt: list[str] = []
        for target in frontier:
            for importer in dependents.get(target, ()):
                if importer not in reach and not _is_test_path(importer):
                    reach.add(importer)
                    nxt.append(importer)
        frontier = nxt
    for target in sorted(declared):
        for importer in sorted(dependents.get(target, ())):
            if importer in declared:
                continue
            line = _import_line(_read_lines(root, importer), imports_by_path[importer],
                                target, basenames, importer)
            bucket = tests if _is_test_path(importer) else callers
            if importer not in bucket or line < bucket[importer]:
                bucket[importer] = line
    subjects = {a.removeprefix("./") for a in declared}
    for path in files:
        if not _is_test_path(path) or path in declared:
            continue
        for n, text in enumerate(_read_lines(root, path)[:40], 1):
            m = _CENSUS_SUBJECT_RE.match(text.strip())
            if m and m.group(1).removeprefix("./") in subjects:
                if path not in tests or n < tests[path]:
                    tests[path] = n
                break
    entry_points: dict[str, int] = {}
    for path in sorted(reach):
        if path not in files or _is_test_path(path):
            continue
        for n, text in enumerate(_read_lines(root, path), 1):
            if _MAIN_GUARD_RE.match(text):
                entry_points[path] = n
                break
    names = {os.path.basename(a): re.compile(r"(?<![\w.-])" + re.escape(os.path.basename(a))
                                             + r"(?![\w-])") for a in declared}
    docs: dict[str, int] = {}
    for rel in _tracked_markdown(root):
        if rel in declared:
            continue
        for n, text in enumerate(_read_lines(root, rel), 1):
            if any(rx.search(text) for rx in names.values()):
                docs[rel] = n
                break
    return {
        "Callers": sorted(callers.items()),
        "Entry points": sorted(entry_points.items()),
        "Shipped docs": sorted(docs.items()),
        "Pinning tests": sorted(tests.items()),
    }


def _render_blast(unit: str, groups: dict[str, list[tuple[str, int]]], keep: dict[str, int],
                  stamp: str = "") -> str:
    lines = [f"Blast radius for {unit}"] + stamp.splitlines()
    for name in BLAST_GROUPS:
        entries = groups[name]
        lines.append(f"{name}:")
        if not entries:
            lines.append("  none found")
            continue
        lines += [f"  {path}:{line}" for path, line in entries[:keep[name]]]
        left = len(entries) - keep[name]
        if left > 0:
            lines.append(f"  and {left} more")
    return "\n".join(lines) + "\n"


def format_blast(unit: str, groups: dict[str, list[tuple[str, int]]], stamp: str = "") -> str:
    """The note: each group's first entries in path order, as many as fit 300 tokens, the
    rest counted as `and N more`; an empty group reads `none found`. Entries are added one
    group at a time in turn, so a long group cannot starve the others. The map `stamp`
    sits under the heading and counts against the same cap."""
    from lib import resume_brief  # noqa: PLC0415 - only the note needs the estimator
    keep = {name: 0 for name in BLAST_GROUPS}
    open_groups = [n for n in BLAST_GROUPS if groups[n]]
    while open_groups:
        for name in list(open_groups):
            if keep[name] >= len(groups[name]):
                open_groups.remove(name)
                continue
            keep[name] += 1
            if resume_brief.estimate_tokens(_render_blast(unit, groups, keep, stamp)) > BLAST_TOKEN_CAP:
                keep[name] -= 1
                open_groups.remove(name)
    return _render_blast(unit, groups, keep, stamp)


def _aware(stamp: str) -> datetime:
    """An ISO 8601 time as an aware datetime; a stamp with no offset is read as UTC, so a naive
    `generated_at` compares with git's offset time instead of raising TypeError."""
    when = datetime.fromisoformat(stamp.replace("Z", "+00:00"))
    return when if when.tzinfo else when.replace(tzinfo=timezone.utc)


def _imports_now(root: Path, rel: str) -> list[str] | None:
    """The imports `rel` holds on disk, read by the parser `build` uses; None for a file `build`
    would not index or cannot read."""
    language = SUPPORTED_EXTENSIONS.get(Path(rel).suffix.lower())
    parser = LANGUAGE_PARSERS.get(language) if language else None
    if parser is None:
        return None
    try:
        text = (root / rel).read_text(encoding="utf-8", errors="ignore")
    except OSError:
        return None
    return list(parser(text)[1])


def map_stamp(root: Path, data: dict, affects: list[str]) -> str:
    """The lines that date the map a note was read from, and say so when it is older
    than the tree. Stale means a commit after the map's own touched an Affects file, one of
    its importers, a file the map does not hold (a new importer cannot be named by the map), or
    a file the map holds whose imports now differ from the ones it recorded (an existing file
    that has started importing an Affects file).
    A map that records no commit is judged by HEAD's commit time against `generated_at`; where
    git cannot answer, the note says the age could not be checked."""
    gen = data.get("generated_at") or "unknown"
    commit = data.get("commit") if isinstance(data.get("commit"), str) else None
    lines = [f"Map: generated_at {gen}, commit {commit[:12] if commit else 'not recorded'}"]
    files = data["files"]
    head = _git_out(root, "rev-parse", "HEAD")
    stale: str | None = None
    if head is None:
        lines.append("Map age: not checked (no git checkout to compare); read the callers as"
                     " of the map's date.")
    elif commit == head:
        return "\n".join(lines) + "\n"
    else:
        changed = _git_out(root, "diff", "--name-only", "--no-renames", f"{commit}..{head}") \
            if commit else None
        if changed is not None:
            imports = {p: list((e or {}).get("imports") or []) for p, e in files.items()}
            near = set(affects)
            for a in affects:
                near |= dependents_index(imports).get(a, set())
            hit = sorted(c for c in changed.splitlines() if c in near or c not in files
                         or _imports_now(root, c) != imports.get(c))
            if hit:
                stale = f"{len(hit)} file(s) changed since the map's commit, e.g. {hit[0]}"
        else:
            when = _git_out(root, "log", "-1", "--format=%cI", "HEAD")
            try:
                newer = when is not None and _aware(when) > _aware(str(gen))
            except ValueError:
                newer = True
            if newer:
                stale = "HEAD is newer than the map and the map names no commit to diff from"
    if stale:
        lines.append(f"STALE MAP: the map is older than HEAD ({stale}). The caller set below may"
                     " omit newer importers and read `none found` for groups it cannot see:"
                     " run `repo_map.py build` and re-run `repo_map.py blast`.")
    return "\n".join(lines) + "\n"


def blast_note(root: Path | str, unit: str, map_path: Path | str | None = None) -> str:
    """The blast-radius note for `unit`, for a caller that briefs an agent (US1458) as well as
    the `blast` verb. It opens with the map's `generated_at` and commit, and says so when the map
    is older than the tree. Raises only `BlastRefused`: a missing or unreadable map (OSError and
    ValueError included), a unit the project holds no artefact for, or no Affects."""
    root = Path(root)
    try:
        return _blast_note(root, unit, map_path)
    except (OSError, ValueError) as exc:
        raise BlastRefused(f"the blast note could not be built: {exc}. Run `repo_map.py build`"
                           " to rewrite the map.") from exc


def _blast_note(root: Path, unit: str, map_path: Path | str | None) -> str:
    mp = verify_ac.under_root(root, str(map_path or DEFAULT_MAP))
    if not mp.exists():
        raise BlastRefused(f"repo map not found at {mp}. Run `repo_map.py build` first.")
    data = sdlc_md.read_json(mp, None)
    if not isinstance(data, dict) or not isinstance(data.get("files"), dict):
        raise BlastRefused(f"{mp} is not a repo map. Run `repo_map.py build` to rewrite it.")
    hit = sdlc_md.find_by_id(root, unit)
    if not hit:
        raise BlastRefused(f"no artefact {unit!r} under {root}: give the id of a story or bug.")
    affects = sdlc_md.affects_files(sdlc_md.read_text_safe(Path(hit[0])))
    if not affects:
        raise BlastRefused(f"{unit} declares no Affects: declare the files it changes first.")
    groups = blast_entries(root, data["files"], affects)
    return format_blast(unit, groups, map_stamp(root, data, affects))


def cmd_blast(args: argparse.Namespace) -> int:
    """Print the blast-radius note for a unit, or refuse with exit 2 and print no note."""
    try:
        note = blast_note(verify_ac.resolve_root(args), args.unit, args.map)
    except BlastRefused as e:
        print(f"error: {e}", file=sys.stderr)
        return 2
    sys.stdout.write(note)
    return 0


# -----------------------------------------------------------------------------
# CLI
# -----------------------------------------------------------------------------


def cmd_build(args: argparse.Namespace) -> int:
    """Walk the repo, build the index, and write it to disk."""
    root = verify_ac.resolve_root(args)
    if not root.exists():
        print(f"error: root does not exist: {root}", file=sys.stderr)
        return 2
    ignores = set(DEFAULT_IGNORES)
    for extra in args.ignore or []:
        ignores.add(extra)
    start = time.time()
    entries = build_index(root, ignores)
    elapsed = time.time() - start
    out = verify_ac.under_root(root, args.out)
    write_index(entries, out, root)
    # The resolved path, not the relative default: printing `sdlc-studio/.local/repo-map.json`
    # cannot show whether the map landed under the root or beside the cwd, which is exactly
    # what hid the misplaced write.
    print(
        f"indexed {len(entries)} files in {elapsed:.2f}s "
        f"-> {out}"
    )
    return 0


def cmd_query(args: argparse.Namespace) -> int:
    """Rank files against a story file or free-text query and print them."""
    map_path = verify_ac.under_root(verify_ac.resolve_root(args), args.map)
    if not map_path.exists():
        print(
            f"error: repo map not found at {map_path}. "
            f"Run `repo_map.py build` first.",
            file=sys.stderr,
        )
        return 2

    story_arg = args.story
    if not story_arg:
        print("error: --story is required", file=sys.stderr)
        return 2

    story_path = Path(story_arg)
    if story_path.exists():
        story_text = story_path.read_text(encoding="utf-8", errors="ignore")
    else:
        story_text = story_arg

    try:
        results = query_index(map_path, story_text, args.top)
    except ValueError as e:
        print(f"error: {e}", file=sys.stderr)
        return 2
    if args.format == "json":
        print(json.dumps(results, indent=2))
    else:
        if not results:
            print("no matches")
            return 0
        for r in results:
            matched = ", ".join(r["matched"][:5])
            print(
                f"{r['score']:>6.2f}  in={r['in_degree']:<3}  {r['path']}"
                + (f"  [{matched}]" if matched else "")
            )
    return 0


def cmd_stats(args: argparse.Namespace) -> int:
    """Print index size, language breakdown, and top hub files."""
    map_path = verify_ac.under_root(verify_ac.resolve_root(args), args.map)
    if not map_path.exists():
        print(f"error: repo map not found at {map_path}", file=sys.stderr)
        return 2
    data = sdlc_md.read_json(map_path, None)
    if data is None:
        print(f"error: {map_path} is not valid JSON", file=sys.stderr)
        return 2
    entries = data.get("files", {})
    if not entries:
        print("empty index")
        return 0

    langs: dict[str, int] = {}
    for e in entries.values():
        lang = e.get("language", "unknown")
        langs[lang] = langs.get(lang, 0) + 1

    top_hubs = sorted(
        entries.items(),
        key=lambda kv: kv[1].get("in_degree", 0),
        reverse=True,
    )[:10]

    print(f"generated_at: {data.get('generated_at')}")
    print(f"root:         {data.get('root')}")
    print(f"files:        {len(entries)}")
    print("by language:")
    for lang, n in sorted(langs.items(), key=lambda kv: -kv[1]):
        print(f"  {lang:<12} {n}")
    print("top hubs (by in_degree):")
    for path, info in top_hubs:
        in_deg = info.get("in_degree", 0)
        if in_deg == 0:
            break
        print(f"  {in_deg:>4}  {path}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    """Construct the argparse parser for build, query, stats, and blast."""
    p = argparse.ArgumentParser(
        prog="repo_map.py",
        description="Pure-Python repo indexer and relevance ranker.",
    )
    sub = p.add_subparsers(dest="cmd", required=True)

    b = sub.add_parser("build", help="Build the index.")
    b.add_argument("--root", default=".", help="Repo root to index (default: .)")
    b.add_argument(
        "--out",
        default="sdlc-studio/.local/repo-map.json",
        help="Output JSON path (default: sdlc-studio/.local/repo-map.json)",
    )
    b.add_argument(
        "--ignore",
        action="append",
        help="Additional directory name to ignore (repeatable)",
    )
    b.set_defaults(func=cmd_build)

    q = sub.add_parser("query", help="Rank files against a story or text.")
    q.add_argument("--story", required=True, help="Story file path or free-text query")
    q.add_argument(
        "--map",
        default="sdlc-studio/.local/repo-map.json",
        help="Repo map JSON path",
    )
    q.add_argument("--top", type=int, default=15, help="Number of results (default 15)")
    q.add_argument("--format", choices=("text", "plain", "json"), default="text",
                   help="output format: 'text' (default; 'plain' is a back-compat alias) or 'json'")
    q.set_defaults(func=cmd_query)

    s = sub.add_parser("stats", help="Print index stats.")
    s.add_argument(
        "--map",
        default="sdlc-studio/.local/repo-map.json",
        help="Repo map JSON path",
    )
    s.set_defaults(func=cmd_stats)

    bl = sub.add_parser("blast", help="Blast-radius note for a unit's Affects.")
    bl.add_argument("--unit", required=True, help="Story or bug id whose Affects to trace")
    bl.add_argument("--map", default=DEFAULT_MAP, help="Repo map JSON path")
    bl.set_defaults(func=cmd_blast)

    sdlc_md.add_global_root(p)
    return p


def main(argv: list[str] | None = None) -> int:
    """Parse arguments and dispatch to the chosen subcommand."""
    parser = build_parser()
    args = parser.parse_args(argv)
    # Resolve the root ONCE and write it back, so every verb below anchors on the tree the
    # run belongs to, not on the cwd the run happened to start in. Per-verb resolution is
    # left in place; this makes the anchor true of a verb that forgets to ask.
    args.root = str(verify_ac.resolve_root(args))
    return args.func(args)


if __name__ == "__main__":
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        sys.exit(130)
    except Exception as exc:  # noqa: BLE001 - top-level guard
        print(f"error: {exc}", file=sys.stderr)
        sys.exit(1)
