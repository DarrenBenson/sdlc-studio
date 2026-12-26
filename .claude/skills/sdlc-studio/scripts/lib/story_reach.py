"""What can reach a story: the files its Verify lines run, and everything those load or read.

One rule outranks every saving: a story is left out of a changed-only verify only when its reach
is positively known and no changed file is in it. Whatever is not recognised answers "unknown",
and an unknown story runs. Python is read with `ast`; TypeScript and JavaScript by pattern, with
import edges read generously and anything that loads a file by a computed name read as unknown.
"""
from __future__ import annotations

import ast
import functools
import json
import os
import posixpath
import re
import shlex
import subprocess
import sys
from pathlib import Path

PY_EXT = (".py", ".pyi", ".pyx", ".so", ".pyd")
JS_EXT = (".ts", ".tsx", ".js", ".jsx", ".mjs", ".cjs", ".mts", ".cts", ".vue", ".svelte")
_SWAPPED = {".js": (".ts", ".tsx"), ".jsx": (".tsx",), ".mjs": (".mts",), ".cjs": (".cts",)}
_SKIP_DIRS = {"node_modules", "__pycache__", ".pytest_cache", ".git"}

#: A change to one of these can alter how any test is collected, built or resolved.
_REACHES_ALL = re.compile(
    r"(^|/)(\.?pytest\.ini|pyproject\.toml|setup\.(cfg|py)|tox\.ini|(site|user)customize\.py"
    r"|requirements[^/]*\.txt|Pipfile(\.lock)?|poetry\.lock|uv\.lock|[^/]*\.pth|package\.json"
    r"|package-lock\.json|npm-shrinkwrap\.json|yarn\.lock|pnpm-(lock|workspace)\.yaml|bun\.lockb?"
    r"|[tj]sconfig[^/]*\.json|(vite|vitest|jest|babel)\.(config|workspace)[^/]*|\.babelrc[^/]*"
    r"|\.swcrc|\.env[^/]*|\.npmrc|\.nvmrc|\.(python|node)-version)$"
    r"|(^|/)__mocks__/")
_PY_CONFIG = re.compile(r"(^|/)(\.?pytest\.ini|pyproject\.toml|setup\.(cfg|py)|tox\.ini)$")
_JS_CONFIG = re.compile(r"(^|/)((vite|vitest|jest)\.(config|workspace)[^/]*|babel\.config[^/]*"
                        r"|\.babelrc[^/]*)$")

# Python names that load or find a file by something other than an import statement.
_OPAQUE_MODULES = {"subprocess", "runpy", "pkgutil", "pty", "glob", "importlib.util",
                   "importlib.machinery", "pkg_resources", "imp", "sh",
                   "plumbum", "pexpect", "django", "pydoc", "code"}
_OPAQUE_ATTRS = {"glob", "rglob", "iglob", "iterdir", "cwd", "spec_from_file_location",
                 "SourceFileLoader", "module_from_spec", "entry_points", "run_path",
                 "run_module", "walk_packages", "iter_modules", "getfile", "getsourcefile",
                 "rootpath", "rootdir", "create_subprocess_exec", "create_subprocess_shell",
                 "__file__", "__path__", "__spec__", "meta_path", "path_hooks"}
_OPAQUE_CALLS = re.compile(
    r"^(os\.(system|popen|startfile|listdir|scandir|walk|fwalk|getcwd|getcwdb|chdir|(posix_)?spawn\w*"
    r"|exec\w+)|pytest\.main|exec|eval|compile)$")
_DOTTED = re.compile(r"[A-Za-z_]\w*(?:\.[A-Za-z_]\w*)+(?::[\w.]+)?")
_PATCHERS = {"patch", "setattr", "delattr", "import_module", "importorskip", "__import__"}

_JS_SPECIFIER = re.compile(
    r"""(?:\bfrom\s*|\bimport\s*\(?\s*|\brequire(?:\.resolve|Actual|Mock)?\s*\(\s*"""
    r"""|\b(?:vi|jest)\s*\.\s*(?:mock|doMock|unmock|importActual|importMock|requireActual|"""
    r"""requireMock|createMockFromModule)\s*(?:<[^>()]*>)?\(\s*(?:import\s*\(\s*)?)"""
    r"""(['"`])((?:(?!\$\{)[^'"`\n])+)\1""")
_JS_OPAQUE = re.compile(
    r"""\b(?:import|require)\s*\((?!\s*(?:'[^'\n]*'|"[^"\n]*"|`[^`$\n]*`)\s*[,)])"""
    r"""|['"](?:node:)?(?:child_process|worker_threads|vm|cluster)['"]|['"](?:execa|cross-spawn|shelljs|zx)['"]"""
    r"""|\b__(?:dirname|filename)\b|\bprocess\s*\.\s*(?:cwd|chdir)\b|\bimport\.meta\b(?!\.(?:env|vitest)\b)"""
    r"""|\b(?:readdir|readdirSync|opendir|opendirSync|globSync|glob|globby|createRequire)\b|['"]fast-glob['"]"""
    r"""|\brequire\s*\.\s*context\b|\beval\s*\(|\bnew\s+Function\b"""
    r"""|\b(?:from|import)\s*/[/*]""")     # a comment where the specifier should be
#: A runner setting that changes what an import means, or injects one that is not written.
_JS_REMAPS = re.compile(r"moduleNameMapper|modulePaths|moduleDirectories|AutoImport|unplugin"
                        r"|auto-import|preserveSymlinks|module-resolver|rootDirs|\bfind\s*:\s*/"
                        r"|moduleFileExtensions|mainFields|\bextensions\b")
_JS_SETUP = r"(?:setupFiles|setupFilesAfterEnv|globalSetup|globalTeardown)"
_JS_LITERAL = r"""(?:'[^'\n]*'|"[^"\n]*"|`[^`$\n]*`)"""
_JS_BUILT_SETUP = re.compile(
    rf"\b{_JS_SETUP}\b['\"]?(?!['\"]?\s*:\s*(?:{_JS_LITERAL}|\[(?:\s*{_JS_LITERAL}\s*,?)*\s*\]))")
_NODE_BUILTINS = set(
    "assert async_hooks buffer child_process cluster console constants crypto dgram "
    "diagnostics_channel dns domain events fs http http2 https inspector module net os path "
    "perf_hooks process punycode querystring readline repl stream string_decoder sys test timers "
    "tls trace_events tty url util v8 vm wasi worker_threads zlib".split())
_PLACEHOLDER = re.compile(r"\{[^{}]*\}|%(?:\(\w+\))?[-#0 +]*\d*(?:\.\d+)?[sdrif]")
#: A script line that puts a string together, and each run of text ending inside a string.
_JS_COMPOSES = re.compile(r"\+|\$\{|\.join\(|\.concat\(|\bformat\(")
_JS_PIECE = re.compile(r"""(?<=['"`}])[^'"`\n{}$]+(?=['"`]|\$\{)""")
_STRING = r"""('(?:\\.|[^'\\\n])*'|"(?:\\.|[^"\\\n])*"|`(?:\\.|[^`\\])*`)"""
#: An alias value that names one path beside its config, its literal written as L.
_ALIAS_VALUES = {"path.resolve(__dirname,L)", "path.join(__dirname,L)", "resolve(__dirname,L)",
                 "fileURLToPath(newURL(L,import.meta.url))", "newURL(L,import.meta.url).pathname"}
_MAY_NOT_RUN_JS = re.compile(r"skip|todo|\.only\b|\b(?:xit|xtest|xdescribe|fit|fdescribe)\b"
                             r"|runIf|\.fails\b", re.I)


def _norm(path: str) -> str:
    return posixpath.normpath(str(path).replace(os.sep, "/"))


def _ancestors(rel: str):
    """The folders above `rel`, nearest first, ending with the root as ''."""
    while rel:
        rel = posixpath.dirname(rel)
        yield rel


def _strip_jsonc(text: str) -> str:
    keep = lambda m: m.group(1) or ""  # noqa: E731
    text = re.sub(r'("(?:\\.|[^"\\])*")|//[^\n]*|/\*.*?\*/', keep, text, flags=re.S)
    return re.sub(r'("(?:\\.|[^"\\])*")|,(?=\s*[\]}])', keep, text)


def _items(text: str, start: int) -> list[str] | None:
    """The top-level items of the `{...}` or `[...]` opening at `start`, or None when it does
    not close."""
    depth, items, last = 0, [], start + 1
    for found in re.compile(_STRING + r"|[\[\](){},]").finditer(text, start):
        mark, at = found.group(0), found.start()
        if mark in ("{", "[", "("):
            depth += 1
        elif mark in ("}", "]", ")"):
            depth -= 1
        if depth == 0 or depth == 1 and mark == ",":
            items.append(text[last:at].strip())
            last = at + 1
        if depth == 0:
            return [i for i in items if i]
    return None


def _entry(item: str) -> tuple[str, str] | None:
    """`(key, value)` of an object's `key: value` item whose key is written out, else None."""
    found = re.match(r"""(?:'([^'\n]*)'|"([^"\n]*)"|([\w$]+))\s*:\s*(.+)\Z""", item, re.S)
    return (found[1] or found[2] or found[3] or "", found[4]) if found else None


def _alias_target(value: str) -> str | None:
    """The literal path an alias value names, or None for any form not read."""
    literals = re.findall(_STRING, value)
    if len(literals) != 1 or "${" in literals[0]:
        return None
    form = re.sub(r"\s|,(?=\s*\))", "", value.replace(literals[0], "L"))
    return literals[0][1:-1] if form in _ALIAS_VALUES else None


def alias_entries(body: str) -> list[tuple[str, str | None]] | None:
    """`(key, literal target or None)` for every alias a config's text gives, or None when
    which imports it aliases cannot be told: a built object, a spread, a computed key, a find
    that is not a string."""
    body = re.sub(_STRING + r"|//[^\n]*|/\*.*?\*/", lambda m: m[1] or " ", body, flags=re.S)
    out: list[tuple[str, str | None]] = []
    for word in re.finditer(r"\balias\b", body):
        opening = re.compile(r"""['"]?\s*:\s*(?=[\[{])""").match(body, word.end())
        items = _items(body, opening.end()) if opening else None
        if items is None:
            return None
        for item in items:
            if body[opening.end()] == "{":
                pair = _entry(item)
            else:
                inner = _items(item, 0) if item.startswith("{") else None
                fields = dict(filter(None, map(_entry, inner or [])))
                find = re.fullmatch(_STRING, fields.get("find", ""))
                pair = (find[1][1:-1], fields.get("replacement", "")) if find else None
                if pair and set(fields) != {"find", "replacement"}:
                    pair = (pair[0], "")        # a custom resolver decides where it goes
            if pair is None:
                return None
            out.append((pair[0], _alias_target(pair[1])))
    return out


def pytest_words(tail: str) -> tuple[list[str], list[str], bool] | None:
    """`(files, -k expressions, -m given)` for a pytest line's tail whose options cannot change
    what is loaded or where it runs, or None for any other tail."""
    try:
        words = shlex.split(tail)
    except ValueError:
        return None
    files: list[str] = []
    ks: list[str] = []
    marked = False
    i = 0
    while i < len(words):
        w = words[i]
        i += 1
        if re.fullmatch(r"-[qvxs]+|--no-header|--tb=\w+"
                        r"|--maxfail=\d+|-r[a-zA-Z]+", w):
            continue
        if w in ("-k", "-m", "--tb", "--maxfail", "-r"):
            if i >= len(words):
                return None
            value = words[i]
            i += 1
        elif w[:2] in ("-k", "-m") and len(w) > 2:
            value = w[2:].lstrip("=")
        elif w.startswith("-") or re.search(r"[;&|<>$`*?]", w.split("::", 1)[0]):
            return None
        else:
            files.append(w)
            continue
        if w.startswith("-k"):
            ks.append(value)
        marked = marked or w.startswith("-m")
    return (files, ks, marked) if files else None


def node_line(line: str) -> tuple[str, list[str], str] | None:
    """`(runner, file filters, test name)` for a vitest or jest line naming both, read with the
    parsers the batch uses, or None."""
    import verify_ac  # noqa: PLC0415 - verify_ac imports this module's caller, not the reverse
    found = verify_ac.node_runner_words(line)
    if found is None:
        return None
    try:
        named = verify_ac._node_runner_args(*found)
    except ValueError:
        return None
    if named is None:
        return None
    rest, name = named
    files: list[str] = []
    i = 0
    while i < len(rest):
        w = rest[i]
        i += 1
        if w == "--run":
            continue
        if re.fullmatch(r"--reporter=[\w-]+", w):
            continue
        if w == "--reporter" and i < len(rest) and re.fullmatch(r"[\w-]+", rest[i]):
            i += 1
            continue
        if w.startswith("-") or re.fullmatch(r"[();<>|&]+", w) or re.search(r":\d+$", w):
            return None
        files.append(w.removeprefix("./"))
    return (found[0], files, name) if files and all(files) else None


def verifier_test_files(line: str, repo) -> list[str] | None:
    """The test files a Verify line runs, or None when that cannot be known."""
    return Project(repo).line_files(line)[0]


class Project:
    """One run's reading of a project: each file is read and parsed once."""

    def __init__(self, root, changed=(), declared=None):
        self.root = Path(root).resolve()
        self.changed = {_norm(p) for p in changed
                        if not str(p).startswith("sdlc-studio/.local/")
                        and not {"__pycache__", ".pytest_cache"} & set(str(p).split("/"))}
        self.declared = declared or (lambda _text: set())
        self._memo: dict = {}

    # -- the files there are -------------------------------------------------------------
    @functools.cached_property
    def files(self) -> set[str] | None:
        """Every tracked and untracked file, every changed path (so a deleted or renamed file
        still meets its importer), and each file seen through a symlinked folder. None when git
        cannot say."""
        listed = []
        for args in (("-s", "--recurse-submodules"), ("--others", "--exclude-standard")):
            try:
                out = subprocess.run(["git", "ls-files", "-z", *args], cwd=self.root,
                                     capture_output=True, text=True, timeout=60)
            except (OSError, subprocess.SubprocessError, UnicodeDecodeError):
                return None
            if out.returncode != 0:
                return None
            listed.append([row for row in out.stdout.split("\0") if row])
        links, found = [], set()
        for row in listed[0]:
            meta, _, path = row.partition("\t")
            found.add(path)
            if meta.startswith("120000"):
                links.append(path)
        found |= {p for p in listed[1] if not _SKIP_DIRS & set(p.split("/"))
                  and not p.startswith("sdlc-studio/.local/")}
        found |= self.changed
        # A changed folder is a submodule or a replaced directory: everything under it changed.
        for folder in list(self.changed):
            self.changed |= {f for f in found if f.startswith(folder + "/")}
        for link in links:
            try:
                target = _norm(posixpath.join(posixpath.dirname(link),
                                              os.readlink(self.root / link)))
            except OSError:
                continue
            for real in [f for f in found if f == target or f.startswith(target + "/")]:
                seen = link + real[len(target):]
                found.add(seen)
                if real in self.changed or link in self.changed:
                    self.changed |= {seen, link}
        return found

    @functools.cached_property
    def py_index(self) -> dict[str, set[str]]:
        """`{dotted name suffix: files}`, so an import resolves whatever `sys.path` holds."""
        index: dict[str, set[str]] = {}
        for path in self.files or ():
            stem, ext = posixpath.splitext(path)
            if ext not in PY_EXT:
                continue
            parts = stem.split("/")
            parts[-1] = parts[-1].split(".")[0]
            if parts[-1] == "__init__":
                parts.pop()
            for i in range(len(parts)):
                index.setdefault(".".join(parts[i:]), set()).add(path)
        return index

    @functools.cached_property
    def by_name(self) -> dict[str, list[str]]:
        out: dict[str, list[str]] = {}
        for path in self.files or ():
            out.setdefault(posixpath.basename(path).lower(), []).append(path)
        return out

    def text(self, rel: str) -> str | None:
        try:
            return (self.root / rel).read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            return None

    # -- Verify lines --------------------------------------------------------------------
    def line_files(self, line: str) -> tuple[list[str] | None, str]:
        """`(test files, "")`, or `(None, why)`."""
        head, _, tail = line.strip().partition(" ")
        if head.lower() == "pytest":
            words = pytest_words(tail)
            if words is None:
                return None, "a pytest line with no file, or an option that changes what loads"
            files = [_norm(w.split("::", 1)[0]) for w in words[0]]
            if any(not f.endswith(".py") or f.startswith(("/", "..")) or
                   not ((self.root / f).is_file() or f in self.changed) for f in files):
                return None, "a pytest line naming no test file in the project"
            return files, ""
        found = node_line(line)
        if found is None:
            return None, "a Verify line that names no test file (shell, another runner, a name only)"
        runner, filters, _ = found
        out: set[str] = set()
        for pattern in filters:
            try:
                rx = re.compile(re.escape(pattern) if runner == "vitest" else pattern, re.I)
            except re.error:
                return None, "a jest file pattern that cannot be read"
            hits = {p for p in self.files or () if p.endswith(JS_EXT)
                    and rx.search(f"{self.root.as_posix()}/{p}")}
            if not hits:
                return None, "a vitest or jest line whose file filter matches nothing"
            out |= hits
        return sorted(out), ""

    # -- the change ------------------------------------------------------------------------
    @functools.cached_property
    def everything(self) -> bool:
        return any(_REACHES_ALL.search(p) or p.startswith('"') for p in self.changed)

    @functools.cached_property
    def names(self) -> re.Pattern:
        """The stem, folder names and extension of every changed file, as whole words."""
        words, exts = set(), set()
        for path in self.changed:
            stem, ext = posixpath.splitext(posixpath.basename(path))
            words |= {stem.lower(), *path.lower().split("/")[:-1]}
            exts.add(ext.lower())
        alts = [rf"(?<!\w){re.escape(w)}(?!\w)" for w in sorted(words) if w]
        # An extension on its own is how a name gets built ("{stem}.json", "*.json").
        alts += [rf"(?<!\w){re.escape(e)}(?!\w)" for e in sorted(exts) if e]
        return re.compile("|".join(alts) or r"(?!)")

    @functools.cached_property
    def basenames(self) -> re.Pattern:
        alts = [re.escape(posixpath.basename(p).lower()) for p in sorted(self.changed)]
        return re.compile(rf"(?<!\w)(?:{'|'.join(alts)})(?!\w)" if alts else r"(?!)")

    @functools.cached_property
    def endings(self) -> tuple[tuple[str, ...], list[str]]:
        """`(changed extensions, names of the changed files that have none)`."""
        split = [posixpath.splitext(p.lower()) for p in self.changed]
        return (tuple({ext for _, ext in split if ext}),
                [posixpath.basename(stem) for stem, ext in split if not ext])

    def _built(self, pieces) -> bool:
        """Whether a piece of a file name, `(text, part of a composed string)`, can end up
        naming a changed file."""
        exts, bare = self.endings
        for text, composed in pieces:
            text = text.lower()
            ends = text.endswith(exts)
            if not ends and not bare:
                continue
            composed = composed or bool(_PLACEHOLDER.search(text))
            # The last word, read from the back: a search anchored at the end is quadratic.
            last = re.match(r"[\w.-]*", text[::-1]).group()[::-1]
            if ends and (composed or last not in self.by_name):
                return True                 # no file is called that, so it is a part of one
            first = re.match(r"[\w.-]*", text).group()
            if composed and any(last and n.startswith(last) or first and n.endswith(first)
                                for n in bare):
                return True
        return False

    def _named(self, literals: list[str], config: bool, pieces=()) -> bool:
        """Whether a string in a file names a changed file, directly, as a part of a composed
        name, or through a data file it names."""
        if not config and self._built(pieces):
            return True
        rx = self.basenames if config else self.names
        blob = "\n".join(literals).lower()
        if rx.search(blob):
            return True
        for word in set(re.findall(r"[\w.-]+\.\w+", blob)):
            for path in self.by_name.get(word, ()):
                key = ("data", path, config)
                if key not in self._memo:
                    data = None if path.endswith(PY_EXT + JS_EXT) or _REACHES_ALL.search(path) \
                        else self.text(path)
                    self._memo[key] = bool(data is not None and len(data) < 262144
                                           and rx.search(data.lower()))
                if self._memo[key]:
                    return True
        return False

    # -- one file ----------------------------------------------------------------------------
    def info(self, rel: str, config: bool = False) -> tuple[set[str], str, bool]:
        """`(files it loads, why its reach is unknown or "", whether it names a changed file)`."""
        key = (rel, config)
        if key not in self._memo:
            edges: set[str] = set()
            why, literals, pieces = "", [], []
            text = self.text(rel) if (self.root / rel).is_file() else ""
            if text is None:
                why = "a file that cannot be read"
            elif config:
                edges, why, literals, pieces = self._script(rel, self._config_text(rel), config)
            elif rel.endswith(".py"):
                edges, why, literals, pieces = self._python(rel, text)
            elif rel.endswith(JS_EXT):
                edges, why, literals, pieces = self._script(rel, text, config)
            elif rel.endswith((".css", ".scss", ".sass", ".less")):
                literals = [text]           # a style sheet's own imports are read by name
            self._memo[key] = (edges, why, self._named(literals, config, pieces))
        return self._memo[key]

    def _module(self, dotted: str) -> set[str]:
        return self.py_index.get(dotted, set())

    def _dotted(self, name: str) -> set[str]:
        parts = name.split(".")
        return set().union(*(self._module(".".join(parts[:i])) for i in range(1, len(parts) + 1)))

    def _ours(self, head: str) -> bool:
        return head not in sys.stdlib_module_names and any(
            posixpath.basename(f) == "__init__.py" for f in self._module(head))

    def _python(self, rel: str, text: str) -> tuple[set[str], str, list[str], list]:
        try:
            tree = ast.parse(text)
        except (SyntaxError, ValueError, RecursionError):
            return set(), "a Python file that does not parse", [], []
        edges: set[str] = set()
        why: list[str] = []
        aliases: dict[str, str] = {}
        nodes = list(ast.walk(tree))
        for node in nodes:
            if isinstance(node, ast.Import):
                for a in node.names:
                    aliases[a.asname or a.name.split(".")[0]] = (a.name if a.asname
                                                                 else a.name.split(".")[0])
                    edges |= self._dotted(a.name)
                    if a.name in _OPAQUE_MODULES or a.name.split(".")[0] in _OPAQUE_MODULES:
                        why.append(f"it imports {a.name}")
                    elif not self._module(a.name) and self._ours(a.name.split(".")[0]):
                        why.append(f"a project import that resolves to no file")
            elif isinstance(node, ast.ImportFrom):
                edges |= self._from(rel, node, aliases, why)

        def dotted_of(expr) -> str:
            if isinstance(expr, ast.Name):
                return aliases.get(expr.id, expr.id)
            if isinstance(expr, ast.Attribute):
                return f"{dotted_of(expr.value)}.{expr.attr}"
            return ""

        skip = self._path_setup(tree, nodes, dotted_of)
        called = {id(n.func) for n in nodes if isinstance(n, ast.Call)}
        specifiers: set[int] = set()
        for node in nodes:
            if isinstance(node, ast.Expr) and isinstance(node.value, ast.Constant):
                specifiers.add(id(node.value))          # a docstring names nothing that is read
            if isinstance(node, ast.Assign) and any(
                    isinstance(t, ast.Name) and t.id == "pytest_plugins" for t in node.targets):
                for sub in ast.walk(node.value):
                    if isinstance(sub, ast.Constant) and isinstance(sub.value, str):
                        edges |= self._dotted(sub.value)
                        specifiers.add(id(sub))
                    elif not isinstance(sub, (ast.List, ast.Tuple, ast.Load)):
                        why.append("pytest_plugins built without a literal")
            if isinstance(node, ast.Call):
                name = dotted_of(node.func)
                last = name.rsplit(".", 1)[-1]
                if _OPAQUE_CALLS.match(name):
                    why.append(f"it calls {name}")
                first = node.args[0] if node.args else None
                literal = first.value if isinstance(first, ast.Constant) \
                    and isinstance(first.value, str) else None
                if last in ("import_module", "__import__", "importorskip"):
                    if literal is None or literal.startswith("."):
                        why.append("an import by a computed name")
                    else:
                        edges |= self._dotted(literal)
                if last in _PATCHERS and literal and _DOTTED.fullmatch(literal) \
                        and self._dotted(literal):
                    specifiers.add(id(first))     # a module path, not a file read by name
            if isinstance(node, (ast.Name, ast.Attribute)) and id(node) not in skip:
                attr = node.id if isinstance(node, ast.Name) else node.attr
                full = dotted_of(node)
                if attr in ("exec", "eval", "__import__", "import_module") \
                        and id(node) not in called:
                    why.append(f"it passes {attr} on")     # called later, by a name unseen
                elif attr == "walk" and isinstance(node, ast.Attribute) and full != "ast.walk":
                    why.append("it lists a folder")
                elif attr in _OPAQUE_ATTRS and (isinstance(node, ast.Attribute)
                                                or attr.startswith("__") or full != attr):
                    why.append(f"it uses {attr}")
                elif full != attr and _OPAQUE_CALLS.match(full):
                    why.append(f"it uses {full}")
        composed: set[int] = set()
        for node in nodes:              # parents come first, so one pass reaches every child
            if id(node) in composed or isinstance(node, ast.JoinedStr) \
                    or isinstance(node, (ast.BinOp, ast.AugAssign)) \
                    and isinstance(node.op, (ast.Add, ast.Mod)) \
                    or isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) \
                    and node.func.attr in ("format", "join"):
                composed.update(map(id, ast.iter_child_nodes(node)))
        literals: list[str] = []
        pieces: list[tuple[str, bool]] = []
        for node in nodes:
            if isinstance(node, ast.Constant) and isinstance(node.value, (str, bytes)) \
                    and id(node) not in skip:
                value = node.value if isinstance(node.value, str) \
                    else node.value.decode("utf-8", "replace")
                if _DOTTED.fullmatch(value):
                    name = value.split(":")[0]
                    edges |= self._dotted(name)
                if id(node) not in specifiers:
                    literals.append(value)
                    pieces.append((value, id(node) in composed))
        return self._with_packages(edges), (why[0] if why else ""), literals, pieces

    def _from(self, rel: str, node: ast.ImportFrom, aliases: dict, why: list) -> set[str]:
        module = node.module or ""
        names = [a.name for a in node.names]
        if node.level:
            base = rel
            for _ in range(node.level):
                base = posixpath.dirname(base)
            stem = posixpath.join(base, *module.split(".")) if module else base

            def files(path: str) -> set[str]:
                return {f for f in (*(path + e for e in PY_EXT),
                                    posixpath.join(path, "__init__.py")) if f in self.files}

            own = files(stem)
            found = own | set().union(*(files(posixpath.join(stem, n)) for n in names))
            if not found or self._missing(own, names,
                                          lambda n: files(posixpath.join(stem, n))):
                why.append("a relative import that resolves to no file")
            folder = stem
        else:
            for a in node.names:
                aliases[a.asname or a.name] = f"{module}.{a.name}"
                full = f"{module}.{a.name}"
                if module in _OPAQUE_MODULES or full in _OPAQUE_MODULES \
                        or module.split(".")[0] in _OPAQUE_MODULES:
                    why.append(f"it imports {module}")
            own = self._module(module)
            found = self._dotted(module).union(
                *(self._module(f"{module}.{n}") for n in names))
            if self._ours(module.split(".")[0]) \
                    and (not own and not all(self._module(f"{module}.{n}") for n in names)
                         or self._missing(own, names, lambda n: self._module(f"{module}.{n}"))):
                why.append("a project import that resolves to no file")
            folder = None
        if "*" in names:
            if module == "os":
                why.append("it imports * from os")
            folders = {posixpath.dirname(f) for f in own
                       if posixpath.basename(f) == "__init__.py"} | ({folder} if folder else set())
            found |= {f for f in self.files if f.endswith(PY_EXT)
                      and posixpath.dirname(f) in folders}
        return found

    def _missing(self, own: set[str], names: list[str], submodule) -> bool:
        """Whether a name imported from a package is neither a module in it nor written in its
        `__init__`: something generated, that no change to a file here would name."""
        inits = [f for f in own if posixpath.basename(f) == "__init__.py"]
        if not inits or len(inits) != len(own):
            return False
        text = "\n".join(self.text(f) or "" for f in inits)
        return any(n != "*" and not submodule(n)
                   and not re.search(rf"\b{re.escape(n)}\b|import \*|__getattr__", text)
                   for n in names)

    @staticmethod
    def _path_setup(tree, nodes: list, dotted_of) -> set[int]:
        """The nodes that only put a folder on `sys.path`, which suffix resolution covers: the
        arguments of `sys.path.insert/append/extend`, and the assignments that feed only those."""
        inside: set[int] = set()
        for node in nodes:
            if isinstance(node, ast.Call) and dotted_of(node.func) in (
                    "sys.path.insert", "sys.path.append", "sys.path.extend"):
                inside |= {id(sub) for arg in node.args for sub in ast.walk(arg)}
            elif isinstance(node, ast.Compare) and any(
                    dotted_of(c) == "sys.path" for c in node.comparators):
                inside |= {id(sub) for sub in ast.walk(node)}
        assigns: dict[str, list] = {}
        for node in tree.body:
            if isinstance(node, ast.Assign) and len(node.targets) == 1 \
                    and isinstance(node.targets[0], ast.Name):
                assigns.setdefault(node.targets[0].id, []).append(node.value)
        used = lambda value: {s.id for s in ast.walk(value) if isinstance(s, ast.Name)}  # noqa: E731
        paths: set[str] = set()
        for name, values in assigns.items():
            if any("__file__" in used(v) or used(v) & paths for v in values):
                paths.add(name)
        while True:
            fed = {id(s) for n in paths for v in assigns[n] for s in ast.walk(v)}
            bad = {n for n in paths if any(
                isinstance(s, ast.Name) and s.id == n and isinstance(s.ctx, ast.Load)
                and id(s) not in inside and id(s) not in fed for s in nodes)
                or not any(isinstance(s, ast.Name) and s.id == n
                           and (id(s) in inside or id(s) in fed) for s in nodes)}
            if not bad:
                return inside | fed
            paths -= bad

    def _with_packages(self, edges: set[str]) -> set[str]:
        out = set(edges)
        for path in edges:
            out |= {p for d in _ancestors(path)
                    if (p := posixpath.join(d, "__init__.py")) in self.files}
        return out

    # -- TypeScript and JavaScript ------------------------------------------------------------
    def _candidates(self, base: str) -> set[str]:
        base = _norm(base)
        stem, ext = posixpath.splitext(base)
        tries = [base, *(base + e for e in (*JS_EXT, ".json", ".d.ts")),
                 *(posixpath.join(base, "index" + e) for e in JS_EXT),
                 posixpath.join(base, "package.json"),
                 *(stem + e for e in _SWAPPED.get(ext, ()))]
        return {t for t in tries if t in self.files}

    def _suffixed(self, literal: str, folder: bool = True) -> set[str]:
        """The files a config's literal can mean, wherever its root setting points."""
        tail = _norm(literal.replace("<rootDir>", "").lstrip("./"))
        stem, ext = posixpath.splitext(tail)
        tries = {tail, *(tail + e for e in JS_EXT), *(stem + e for e in _SWAPPED.get(ext, ())),
                 *(f"{tail}/index{e}" for e in JS_EXT if folder)}
        return {p for t in tries for p in self.by_name.get(posixpath.basename(t).lower(), ())
                if (p == t or p.endswith("/" + t)) and not _JS_CONFIG.search(p)}

    @functools.cached_property
    def js_setup(self) -> tuple[list[str], str, list[tuple[str, str | None]]]:
        """`(config files, why no script's reach is knowable, (alias key, target path or None))`.
        A file a config imports is read as config too, so what it names is followed."""
        why, aliases = "", []
        configs = [p for p in sorted(self.files) if _JS_CONFIG.search(p)
                   or posixpath.basename(p) == "package.json" and self._json(p).get("jest")]
        for path in configs:            # grows as imports are found
            body = self._config_text(path)
            for match in _JS_SPECIFIER.finditer(body):
                spec = match.group(2)
                if spec.startswith("."):
                    near = self._candidates(posixpath.join(posixpath.dirname(path), spec))
                    configs.extend(sorted(near - set(configs)))
            if any(re.search(rf"['\"`]{re.escape(name)}(?:/[^'\"`]*)?['\"`]", body)
                   for name in self.packages - {self._json("package.json").get("name")}):
                why = f"{path} takes settings from a package in this repository"
            if _JS_REMAPS.search(body) or _JS_BUILT_SETUP.search(body):
                why = f"{path} remaps imports or builds its setup files"
            entries = alias_entries(body)
            if entries is None:
                why = f"{path} builds an alias without a literal"
            aliases.extend((key, target if target is None else
                            _norm(posixpath.join(posixpath.dirname(path), target)))
                           for key, target in entries or ())
        return configs, why, aliases

    def _config_text(self, rel: str) -> str:
        if posixpath.basename(rel) == "package.json":
            jest = self._json(rel).get("jest")
            return json.dumps(jest) if jest else ""
        return self.text(rel) or ""

    def _json(self, rel: str) -> dict:
        key = ("json", rel)
        if key not in self._memo:
            try:
                data = json.loads(_strip_jsonc(self.text(rel) or ""))
            except ValueError:
                data = {}
            self._memo[key] = data if isinstance(data, dict) else {}
        return self._memo[key]

    @functools.cached_property
    def ts_paths(self) -> list[tuple[str, str, list[str]]]:
        """`(pattern, folder its targets are relative to, targets)` from every tsconfig."""
        out = []

        def read(rel: str, seen: set) -> tuple[str | None, dict | None, str]:
            data = self._json(rel)
            here = posixpath.dirname(rel)
            base, paths, origin = None, None, here
            parents = data.get("extends") or []
            for parent in [parents] if isinstance(parents, str) else parents:
                if not str(parent).startswith("."):
                    continue
                for cand in (parent, parent + ".json"):
                    full = _norm(posixpath.join(here, cand))
                    if full in self.files and full not in seen:
                        b, p, o = read(full, seen | {full})
                        base, paths, origin = b or base, p or paths, o if p else origin
            options = data.get("compilerOptions") or {}
            if "baseUrl" in options:
                base = _norm(posixpath.join(here, options["baseUrl"]))
            if "paths" in options:
                paths, origin = options["paths"], here
            return base, paths, origin

        for name, found in self.by_name.items():
            if re.fullmatch(r"[tj]sconfig.*\.json", name):
                for rel in found:
                    base, paths, origin = read(rel, {rel})
                    for pattern, targets in (paths or {}).items():
                        if pattern != "*":
                            out.append((pattern, base if base is not None else origin, targets))
        return out

    @functools.cached_property
    def packages(self) -> set[str]:
        """The names of the packages this repository holds itself."""
        return {name for p in self.by_name.get("package.json", ())
                if isinstance(name := self._json(p).get("name"), str)}

    def _specifier(self, spec: str, rel: str) -> tuple[set[str], str]:
        spec = spec.split("?", 1)[0]
        if spec in (".", "..") or spec.startswith(("./", "../")):
            found = self._candidates(posixpath.join(posixpath.dirname(rel), spec))
            if any(posixpath.basename(f) == "package.json" for f in found):
                return found, "an import of a folder whose package.json says which file"
            return found, "" if found else "a relative import that resolves to no file"
        keys = [(key, target) for key, target in self.js_setup[2]
                if spec == key or spec.startswith(key.rstrip("/") + "/")]
        if spec.startswith("/") and not keys:
            found = self._suffixed(spec)
            return found, "" if found else "a root-relative import that resolves to no file"
        parts = spec.split("/")
        package = "/".join(parts[:2]) if spec.startswith("@") else parts[0]
        found: set[str] = set()
        for key, target in keys:        # the runner's alias is the authority
            hits = set() if target is None else self._candidates(
                posixpath.join(target, spec[len(key):].lstrip("/")))
            if not hits or any(posixpath.basename(f) == "package.json" for f in hits):
                return set(), "an import through a runner alias that is not a literal path"
            found |= hits
        matched = False
        for pattern, base, targets in self.ts_paths:
            head, star, tail = pattern.partition("*")
            if star and spec.startswith(head) and spec.endswith(tail):
                middle = spec[len(head):len(spec) - len(tail)]
            elif spec == pattern:
                middle = ""
            else:
                continue
            matched = True
            for target in targets:
                found |= self._candidates(posixpath.join(base, target.replace("*", middle)))
        if matched or keys:
            return found, "" if found else "a tsconfig path that resolves to no file"
        if spec.startswith("node:") or parts[0] in _NODE_BUILTINS or package == "vitest" \
                or package == "@jest/globals":
            return set(), ""
        if package not in self.packages:
            for folder in _ancestors(rel):
                manifest = posixpath.join(folder, "package.json")
                if manifest in self.files:
                    data = self._json(manifest)
                    for kind in ("dependencies", "devDependencies", "peerDependencies",
                                 "optionalDependencies"):
                        version = (data.get(kind) or {}).get(package)
                        if isinstance(version, str) and not re.search(r"[:/]", version):
                            return set(), ""
                    break
        return set(), "an import that is neither a file nor a registry dependency"

    def _script(self, rel: str, text: str, config: bool) -> tuple[set[str], str, list[str], list]:
        edges: set[str] = set()
        why = "" if config else self.js_setup[1]
        if not config and (found := _JS_OPAQUE.search(text)):
            why = why or f"it uses {found.group(0).strip(chr(34) + chr(39))[:30]}"
        specs = list(_JS_SPECIFIER.finditer(text))
        for match in specs:
            spec = match.group(2)
            if config:
                if spec.startswith("."):
                    edges |= self._candidates(posixpath.join(posixpath.dirname(rel), spec))
                continue
            found, problem = self._specifier(spec, rel)
            edges |= found
            why = why or problem
        rest = text
        for match in reversed(specs):
            rest = rest[:match.start(2)] + rest[match.end(2):]
        literals = re.findall(r"`([^`]*)`", rest)
        for line in rest.splitlines():
            quotes = [m.start() for m in re.finditer(r"""['"`]""", line)]
            if len(quotes) > 1:
                literals.append(line[quotes[0] + 1:quotes[-1]])
        pieces = [(piece, bool(_JS_COMPOSES.search(line)))
                  for line in re.sub(r"\+[ \t]*\n\s*|\n\s*\+", "+", rest).splitlines()
                  for piece in _JS_PIECE.findall(line)]
        if config:
            # A folder is read as its index only where a setup key names it: an alias names
            # folders too, and an import through one is resolved where it is written.
            for value in re.findall(r"""['"`]([^'"`\n]+)['"`]""", text):
                if "/" in value or value.endswith(JS_EXT):
                    edges |= self._suffixed(value, folder=False)
            for block in re.findall(rf"\b{_JS_SETUP}\b['\"]?\s*:\s*(\[[^\]]*\]|[^,}}\n]*)", text):
                for value in re.findall(r"""['"`]([^'"`\n]+)['"`]""", block):
                    edges |= self._suffixed(value)
        return edges, why, literals, pieces

    # -- one test file and one story ------------------------------------------------------------
    @functools.cached_property
    def py_config_roots(self) -> tuple[set[str], str]:
        edges: set[str] = set()
        why = ""
        for path in sorted(self.files):
            if path.endswith(".pth"):
                why = f"{path} changes where imports resolve"
            if not _PY_CONFIG.search(path):
                continue
            text = self.text(path) or ""
            section = re.search(r"(?ms)^\[(?:tool\.setuptools\.package-dir|options\.package_dir)\]"
                                r"(.*?)(?=^\[|\Z)", text)
            if (re.search(r"(?m)--doctest|^\s*sources\s*=|\.sources\]|\bforce-include\b"
                          r"|package[-_]dir\s*=\s*\{[^}]*?\w['\"]?\s*[=:]", text)
                    or section and re.search(r"(?m)^\s*['\"]?\w", section.group(1))
                    or re.search(r"(?m)^\s*package_dir\s*=\s*\n(\s+\w+\s*=)", text)):
                why = f"{path} remaps imports or runs doctests"
            plugins = re.findall(r"=\s*['\"]?([A-Za-z_]\w*)", text) if "pytest11" in text else []
            for name in (*re.findall(r"-p[ =]?([A-Za-z_][\w.]*)", text), *_DOTTED.findall(text),
                         *plugins):
                edges |= self._dotted(name.split(":")[0])
        return edges, why

    def reach(self, test_file: str) -> tuple[bool, str]:
        """`(a changed file is in what this test can load or read, why that is unknown)`."""
        key = ("reach", test_file)
        if key not in self._memo:
            self._memo[key] = self._reach(test_file)
        return self._memo[key]

    def _reach(self, test_file: str) -> tuple[bool, str]:
        roots: set[str] = {test_file}
        configs: list[str] = []
        folders = list(_ancestors(test_file))
        stem = posixpath.splitext(posixpath.basename(test_file))[0]
        why = ""
        if test_file.endswith(".py"):
            roots |= {posixpath.join(d, n) for d in folders
                      for n in ("conftest.py", "__init__.py")} & self.files
            edges, why = self.py_config_roots
            roots |= edges
        else:
            configs = self.js_setup[0]
        # A snapshot, or a data folder, a plugin finds by the test's own name.
        for path in self.changed:
            parts = path.split("/")
            if stem in parts[:-1] or posixpath.splitext(parts[-1])[0] == stem \
                    and "__snapshots__" in parts:
                return True, ""
        text = self.text(test_file) or ""
        if self.declared(text) & self.changed:
            return True, ""
        todo = [(r, False) for r in roots] + [(c, True) for c in configs]
        seen = set(todo)
        while todo:
            rel, config = todo.pop()
            edges, problem, named = self.info(rel, config)
            if rel in self.changed or named:
                return True, ""
            why = why or problem
            for edge in edges:
                item = (edge, edge in configs)
                if item not in seen:
                    seen.add(item)
                    todo.append(item)
        return False, why

    def story(self, lines: list[str], uncovered: bool, also: set[str]) -> tuple[bool, str]:
        """`(run it, why its reach is unknown)` for a story with these executable Verify lines.
        `uncovered` says a criterion has no Verify line; `also` holds test files another
        selection has already reached."""
        if self.files is None:
            return True, "git could not list the project's files"
        if uncovered:
            return True, "a criterion with no Verify line"
        if not lines:
            return True, "no executable Verify line"
        why = ""
        files: list[str] = []
        for line in lines:
            found, problem = self.line_files(line)
            why = why or problem
            files.extend(found or ())
        if self.everything or any(f in also or f in self.changed for f in files):
            return True, ""
        for test_file in dict.fromkeys(files):
            hit, problem = self.reach(test_file)
            if hit:
                return True, ""
            why = why or problem
        return bool(why), why

    def test_named(self, files: list[str], name: str) -> bool:
        """Whether a vitest or jest test whose title holds `name` is in `files`, and none of
        them shows a skip, a todo, an only or a conditional skip."""
        texts = [self.text(f) for f in files]
        if any(t is None or _MAY_NOT_RUN_JS.search(t) for t in texts):
            return False
        titles = re.compile(r"""\b(?:it|test|describe)(?:\.each\([^)]*\))?\s*\(\s*(['"`])"""
                            r"""((?:\\.|(?!\1).)*)\1""")
        return any(name in m.group(2) for t in texts for m in titles.finditer(t))
