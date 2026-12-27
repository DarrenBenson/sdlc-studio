"""What can reach a story: the files its Verify lines run, and everything those load or name.

One rule outranks every saving: a story is left out of a changed-only verify only when a rule here
shows the change cannot reach it. A changed file is source, which is followed; documentation, which
reaches a test that names a document; or anything else, which reaches every story. A test's own
reach is its imports and every project file, module or folder a string names, to any depth, in
Python (read with `ast`) and TypeScript or JavaScript (read by pattern). Whatever is not
recognised is unknown, and an unknown story runs.
"""
from __future__ import annotations

import ast
import configparser
import functools
import json
import os
import posixpath
import re
import shlex
import subprocess
import sys
from collections import deque
from dataclasses import dataclass, field
from pathlib import Path

PY_EXT = (".py", ".pyi", ".pyx", ".so", ".pyd")
JS_EXT = (".ts", ".tsx", ".js", ".jsx", ".mjs", ".cjs", ".mts", ".cts", ".vue", ".svelte")
#: A changed file with one of these is followed through what loads it.
SOURCE_EXT = (".py", ".pyi", *JS_EXT[:8])
DOC_EXT = (".md", ".rst", ".adoc")
_SWAPPED = {".js": (".ts", ".tsx"), ".jsx": (".tsx",), ".mjs": (".mts",), ".cjs": (".cts",)}
_SKIP_DIRS = {"node_modules", "__pycache__", ".pytest_cache", ".git"}

#: Source that configures a tool or is loaded with no import: a change reaches every test.
_CONFIG_SOURCE = re.compile(r"[^/]\.(config|setup|workspace|preset)\.[cm]?[jt]sx?$|(^|/)\.[\w-]+rc\.[cm]?js$"
                            r"|(^|/)jest-preset\.[cm]?js$|(^|/)__mocks__/"
                            r"|(^|/)(setup|noxfile|(site|user)customize)\.py$")
_TEST_FILE = re.compile(r"(^|/)(test_[^/]*|[^/]*_test|conftest)\.py$|\.(test|spec)\.[cm]?[jt]sx?$")
_DOCUMENT = re.compile(r"(?i)([^/]+|docs?/.+)\.(md|rst|adoc)$|sdlc-studio/(?!\.config\.yaml$).+")
_PY_CONFIG = re.compile(r"(^|/)(\.?pytest\.(ini|toml)|pyproject\.toml|setup\.(cfg|py)|tox\.ini)$")
_JS_CONFIG = re.compile(r"(^|/)((vite|vitest|jest)\.(config|workspace)[^/]*|babel\.config[^/]*"
                        r"|\.babelrc[^/]*)$")
#: Configuration vite or vitest finds by its name, whatever the runner's own file says.
_FOUND_CONFIG = re.compile(r"(^|/)((postcss|tailwind|svelte|uno|windi)\.config\.[cm]?[jt]s|\.postcssrc[^/]*)$")
#: Files whose own words are settings, not something a test that reads them goes on to load.
_MANIFEST = re.compile(r"(^|/)(package(-lock)?\.json|[tj]sconfig[^/]*\.json|pyproject\.toml|[^/]*\.lock"
                       r"|pnpm-lock\.yaml)$|\.(css|scss|sass|less|png|jpe?g|gif|webp|ico|pdf|woff2?|zip|gz)$")
_INSTALLED_SKILL = re.compile(r"^(?:.*/)?skills/sdlc-studio[^/]*/")

# Python modules that load or find files, or a project's code, by something other than an import.
_OPAQUE_MODULES = set(
    "subprocess runpy pkgutil pty glob importlib.util importlib.machinery importlib.resources "
    "importlib_resources pkg_resources imp sh plumbum pexpect pydoc code codeop timeit doctest "
    "cProfile profile trace zipimport modulefinder "
    "django streamlit celery scrapy airflow alembic hydra dynaconf pytest_bdd approvaltests vcr "
    "flask.cli flask_migrate kedro dagster dash luigi prefect behave locust invoke fabric nox sphinx "
    "mkdocs testbook papermill nbclient nbconvert stevedore pluginbase yapsy pyramid venusian "
    "masonite sanic robot tox pip setuptools posix nt compileall git pygit2 dulwich mypy pylint "
    "flake8 ruff black griffe jedi rope coverage importlinter grimp astroid setuptools_scm".split())
_OPAQUE_ATTRS = {"glob", "rglob", "iglob", "iterdir", "cwd", "spec_from_file_location",
                 "SourceFileLoader", "module_from_spec", "entry_points", "run_path",
                 "run_module", "walk_packages", "iter_modules", "getfile", "getsourcefile",
                 "rootpath", "rootdir", "create_subprocess_exec", "create_subprocess_shell",
                 "__file__", "__path__", "__spec__", "__loader__", "meta_path", "path_hooks",
                 "discover", "curdir", "pardir", "co_filename", "inipath", "invocation_params",
                 "load_setuptools_entrypoints", "addsitedir"}
_OPAQUE_CALLS = re.compile(
    r"^(os\.(system|popen|startfile|listdir|scandir|walk|fwalk|getcwd|getcwdb|chdir|(posix_)?spawn\w*"
    r"|exec\w+)|inspect\.(stack|getabsfile)|pytest\.main|exec|eval|compile)$")
#: What a string may not say without the file being unknown: a loader, or the folder it runs in.
_OPAQUE_STRINGS = {"import_module", "__import__", "exec", "eval", "PWD", "OLDPWD",
                   *(a for a in _OPAQUE_ATTRS if a.startswith("__"))}
_DOTTED = re.compile(r"(?<![\w./-])[A-Za-z_]\w*(?:\.[A-Za-z_]\w*)+(?![\w/-])")
#: Calls whose first argument names the module or object to load.
_BY_NAME = re.compile(r"(?:import_(?:module|string|object|class|name|attr|from_string|by_path|path)"
                      r"|importorskip|__import__|load_(?:module|class|object|string)"
                      r"|loadTestsFromNames?|from_pyfile|from_object|resolve_name)$")
#: Calls to which "." is text, not a folder.
_TEXT_CALLS = set("split rsplit partition rpartition strip lstrip rstrip replace startswith endswith count "
                  "find rfind index rindex join print write append sub".split())
#: Calls that take a name and load nothing by it.
_NAMES_ONLY = re.compile(r"(?:^|\.)get_?logger$|^importlib[._]metadata\.(version|distribution|requires"
                         r"|metadata)$", re.I)
_BUILTIN_FIXTURES = set(
    "request tmp_path tmp_path_factory tmpdir tmpdir_factory capsys capsysbinary capfd capfdbinary "
    "capteesys caplog monkeypatch recwarn record_property record_testsuite_property "
    "record_xml_attribute cache doctest_namespace pytestconfig subtests "
    "mocker class_mocker module_mocker package_mocker session_mocker faker benchmark freezer "
    "requests_mock httpx_mock anyio_backend event_loop".split())
#: Import names whose distribution is called something else.
_DISTRIBUTIONS = {
    "yaml": "pyyaml", "pil": "pillow", "cv2": "opencv-python opencv-python-headless",
    "sklearn": "scikit-learn", "skimage": "scikit-image", "bs4": "beautifulsoup4",
    "dateutil": "python-dateutil", "dotenv": "python-dotenv", "jwt": "pyjwt", "attr": "attrs",
    "google": "protobuf", "jose": "python-jose", "magic": "python-magic", "docx": "python-docx",
    "pptx": "python-pptx", "multipart": "python-multipart", "slugify": "python-slugify",
    "serial": "pyserial", "usb": "pyusb", "git": "gitpython", "github": "pygithub",
    "openssl": "pyopenssl", "crypto": "pycryptodome", "nacl": "pynacl", "zmq": "pyzmq",
    "mysqldb": "mysqlclient", "psycopg2": "psycopg2-binary", "fitz": "pymupdf",
    "levenshtein": "python-levenshtein", "markdown_it": "markdown-it-py", "ruamel": "ruamel-yaml",
    "win32api": "pywin32", "dns": "dnspython", "socks": "pysocks", "mpl_toolkits": "matplotlib",
    "pytest_mock": "pytest-mock", "typing_extensions": "typing-extensions"}

_PLAIN = r"""(?:'(?:\\.|[^'\\\n])*'|"(?:\\.|[^"\\\n])*"|`(?:\\.|[^`\\$])*`)"""
_GENERIC = r"(?:<(?:[^<>]|<(?:[^<>]|<[^<>]*>)*>)*>\s*)?"
#: The vitest and jest calls that load the module their first argument names. The first group is
#: named by that word alone, the second only on `vi` or `jest`. Both patterns below are built from
#: this list, so a loader added here is followed and, with a computed name, is unknown.
_JS_LOADERS = ("importActual importMock requireActual requireMock createMockFromModule "
               "genMockFromModule unstable_mockModule unstable_unmockModule doMock doUnmock "
               "dontMock deepUnmock setMock").split()
_JS_MOCKS = "mock unmock".split()
_JS_LOADER = (rf"(?:\b(?:vi|jest)\s*\??\.\s*(?:{'|'.join(_JS_MOCKS)})\b|\b(?:{'|'.join(_JS_LOADERS)})\b)"
              rf"\s*{_GENERIC}")
_JS_SPECIFIER = re.compile(
    rf"""(?:\bfrom\s*|\bimport\s*\(?\s*|\brequire(?:\s*\.\s*resolve)?\s*\(\s*"""
    rf"""|{_JS_LOADER}\(\s*(?:import\s*\(\s*)?)"""
    r"""(['"`])((?:(?!\$\{)[^'"`\n])+)\1""")
_JS_OPAQUE = re.compile(
    rf"""(?:\b(?:import|require(?:\s*\.\s*resolve)?)\s*|{_JS_LOADER})\(\s*"""
    rf"""(?!{_PLAIN}\s*[,)]|import\s*\(\s*{_PLAIN}\s*\))"""
    rf"""|\b(?:{'|'.join(_JS_LOADERS)})\b(?!\s*[<(])|\brequire\b(?!\s*[.(:\w])|=\s*(?:vi|jest)\b(?![ \t]*[.\w])"""
    r"""|\bvi\s+as\b|\b(?:vi|jest)\s*\["""
    r"""|['"](?:node:)?(?:child_process|worker_threads|vm|cluster|module)['"]|\bnew\s+(?:Shared)?Worker\b"""
    r"""|\b__(?:dirname|filename)\b|\b(?:chdir|PWD|INIT_CWD|dlopen)\b|\bprocess\s*\.\s*binding\b|\bimport\.meta\b(?!\.(?:env|vitest)\b)"""
    r"""|\b(?:readdir|readdirSync|opendir|opendirSync|globSync|glob|globby|createRequire)\b"""
    r"""|\brequire\s*\.\s*(?:context|extensions)\b|\beval\s*\(|\bnew\s+Function\b"""
    r"""|\(\s*(?:vi|jest)\s*[,)]"""
    r"""|(?<!split)(?<!join)(?<!includes)(?<!indexOf)(?<!IndexOf)(?<!sWith)(?<!replace)(?<!push)\(\s*\[?\s*(['"`])\.\1"""
    # a comment where the specifier should be: comments, then what a specifier starts with
    r"""|\b(?:from|import)\s*(?:(?:/\*(?:(?!\*/)[\s\S])*\*/|//[^\n]*\n)\s*)+(?=['"`(])""")
#: The process's working folder: asked of `process`, called, or taken from it by name. A field or a
#: type that is only named `cwd` is none of these.
_JS_CWD = re.compile(
    r"""\bprocess\s*(?:\?\.|\.)\s*cwd\b|\bprocess\s*(?:\?\.\s*)?\[\s*['"`]cwd|\bcwd\s*(?:\?\.\s*)?\("""
    r"""|\{[^{}]*\bcwd\b[^{}]*\}\s*(?:=\s*(?:process\b|require\s*\(\s*['"](?:node:)?process['"])"""
    r"""|from\s*['"](?:node:)?process['"])""")
_JS_PATH_MODULE = re.compile(r"""['"](?:node:)?path(?:/posix|/win32)?['"]""")
#: `resolve` under a name that no longer says where it came from: imported or destructured, or
#: `path.resolve` handed on without being called.
_JS_TAKEN_RESOLVE = re.compile(
    r"""\bimport\s[^;'"]*?\bresolve\b[^;'"]*?\bfrom\b|\b(?:const|let|var)\s*\{[^{}]*\bresolve\b[^{}]*\}\s*="""
    r"""|\(\s*\{[^{}]*\bresolve\b[^{}]*\}\s*[:)]""")


def _working_folder(text: str) -> str:
    """The first use in a script that reads the folder it runs in, or "". `resolve()` with nothing
    to resolve answers that folder when it is `path`'s: `path.resolve()`, any `x.resolve()` but
    `Promise.resolve()` in a file that imports `path`, and a bare `resolve()` where `resolve` was
    imported or destructured from anything. The `resolve()` of a `new Promise` executor is not one of
    these."""
    if found := _JS_CWD.search(text):
        return found.group(0)
    paths = _JS_PATH_MODULE.search(text) is not None
    if found := re.search(r"\bpath\s*\??\.\s*(?:(?:posix|win32)\s*\.\s*)?resolve\b(?!\s*\(\s*[^\s)])", text):
        return found.group(0)
    if paths:
        if found := re.search(r"\bresolve\s+as\s+\w+", text):
            return found.group(0)
        for found in re.finditer(r"([\w$)\]]+)\s*\??\.\s*resolve\s*\(\s*\)", text):
            if found.group(1) != "Promise":
                return found.group(0)
    bare = re.search(r"(?<![\w$.])resolve\s*(?:\?\.\s*)?\(\s*\)", text)
    return bare.group(0) if bare and _JS_TAKEN_RESOLVE.search(text) else ""
#: Packages that run a program, or load a project's files by a convention of their own.
_JS_UNSEEN = re.compile(
    r"(?:execa|cross-spawn|shelljs|zx|fast-glob|glob|globby|tinyglobby|fdir|jiti|tsx|ts-node|esm|proxyquire"
    r"|mock-require|rewire|import-(?:fresh|from|local)|resolve(?:-from)?|require-(?:all|dir|directory)"
    r"|next|nuxt|@nuxt/.*|@remix-run/.*|@sveltejs/kit|astro|gatsby|esbuild|vite|vitest/(?:node|config)"
    r"|webpack|@?rspack.*|rollup|parcel|@parcel/.*|tsup|unbuild|bun|typescript|ts-morph|@babel/core"
    r"|@swc/core|@storybook/.*|storybook.*|playwright.*|@playwright/.*|puppeteer.*|cypress|jest|@jest/core"
    r"|jest-cli|cosmiconfig|lilconfig|c12|unconfig|bundle-require|importx|simple-git|isomorphic-git|madge"
    r"|dependency-cruiser|readdirp|chokidar|klaw.*|recursive-readdir|@graphql-tools/.*|@fastify/autoload|awilix|typeorm|knex|umzug|sequelize.*|mocha|eslint)(?:/.*)?")
#: A runner setting that changes what an import means, or injects one that is not written.
_JS_REMAPS = re.compile(r"moduleNameMapper|modulePaths|moduleDirectories|AutoImport|unplugin"
                        r"|auto-import|preserveSymlinks|module-resolver|rootDirs|\bfind\s*:\s*/"
                        r"|moduleFileExtensions|mainFields|\bextensions\b"
                        r"|\b(?:readdir|opendir|glob)(?:Sync)?\s*\(|\bglobby\b|['\"](?:node:)?fs(?:/promises)?['\"]"
                        r"|\b(?:resolveId|resolver|haste)\b|\brunner['\"]?\s*:|\b(?:load|transform)\s*[(,}]"
                        r"|\b(?:load|transform)['\"]?\s*:(?!\s*\{)|\btransform['\"]?\s*:\s*\{[^}]*['\"](?:\.|<rootDir>)")
#: Runner settings that choose which files or tests run.
_JS_SELECTS = re.compile(
    r"\b(?:include|exclude|testMatch|testRegex|\w*IgnorePatterns|roots?|rootDir|dir|projects|workspace"
    r"|testNamePattern|onlyChanged|shard|bail|passWithNoTests|preset|process|extends|mergeConfig|if)\b"
    r"|\.\.\.|=>|\bfunction\b|\?")
_PY_SELECTS = re.compile(r"--(?:ignore|deselect|last-failed|lf)\b|norecursedirs|python_(?:classes|functions)"
                         r"|(?<![\w-])-[km]\b")
_JS_SETUP = r"(?:setupFiles|setupFilesAfterEnv|globalSetup|globalTeardown)"
_JS_BUILT_SETUP = re.compile(
    rf"\b{_JS_SETUP}\b['\"]?(?!['\"]?\s*:\s*(?:{_PLAIN}|\[(?:\s*{_PLAIN}\s*,?)*\s*\]))")
_NODE_BUILTINS = set(
    "assert async_hooks buffer child_process cluster console constants crypto dgram "
    "diagnostics_channel dns domain events fs http http2 https inspector module net os path "
    "perf_hooks process punycode querystring readline repl stream string_decoder sys test timers "
    "tls trace_events tty url util v8 vm wasi worker_threads zlib".split())
_PLACEHOLDER = re.compile(r"\{[\w.\[\]]*(?:![rsa])?(?::[^{}\s\"'/]*)?\}|%(?:\(\w+\))?[-#0 +]*\d*(?:\.\d+)?[sdrif]|\*+")
_JS_COMPOSES = re.compile(r"\+|\.join\(|\.concat\(|\bformat\(|\.replace\(")
_STRING = r"""('(?:\\.|[^'\\\n])*'|"(?:\\.|[^"\\\n])*"|`(?:\\.|[^`\\])*`)"""
#: An alias value that names one path beside its config, its literal written as L.
_ALIAS_VALUES = {"path.resolve(__dirname,L)", "path.join(__dirname,L)", "resolve(__dirname,L)",
                 "fileURLToPath(newURL(L,import.meta.url))", "newURL(L,import.meta.url).pathname"}
_MAY_NOT_RUN_JS = re.compile(r"skip|todo|\.only\b|\b(?:xit|xtest|xdescribe|fit|fdescribe)\b"
                             r"|runIf|\.(?:fails|failing)\b", re.I)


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


#: What a `shell` line may be made of here: space, `&&`, output thrown away or merged, quoted text
#: the shell expands nothing in, the brackets of a test, `!`, and a word with nothing to expand.
_SHELL_PART = re.compile(
    r"""(?P<gap>\s+)|(?P<and>&&)|(?P<away>(?<=\s)(?:2>&1|>\s*/dev/null)(?![^\s&]))"""
    r"""|'(?P<single>[^'\n]*)'|"(?P<double>(?:\\.|[^"\\`$\n]|\$(?="))*)\""""
    r"""|(?P<word>(?<![^\s&])(?:\[|\]|!)(?![^\s&])|[^\s'"`$\\&|;<>()*?\[\]{}~#!]+)""")


def shell_commands(line: str) -> list[tuple[str, list[str]]] | None:
    """`[(kind, files), ...]` for a `shell` line made only of commands whose files are all written
    out, joined by `&&`: `vitest run <file>...` (through `npx`, `npx --no-install` or
    `node_modules/.bin`) with no option; `grep`, or `! grep`, with flags that read only the files
    it is given; and `test` or `[ ]` with `-f`, `-s`, `-e` or `-r`. The kind is "vitest" or
    "read". None for anything else: a variable, a substitution, a pipe, `;`, `||`, `cd`, an
    environment prefix or a glob."""
    head, _, tail = line.strip().partition(" ")
    if head.lower() != "shell":
        return None
    groups: list[list[str]] = [[]]
    at, open_word, tail = 0, False, f" {tail.strip()}"
    while at < len(tail):
        found = _SHELL_PART.match(tail, at)
        if not found:
            return None
        at, kind = found.end(), found.lastgroup
        if kind in ("gap", "and", "away"):
            open_word = False
            if kind == "and":
                groups.append([])
            continue
        value = found.group(kind)
        if kind == "double":
            value = re.sub(r'\\(["\\$`])', r"\1", value)
        if open_word:
            groups[-1][-1] += value
        else:
            groups[-1].append(value)
        open_word = True
    commands = [_command(words) for words in groups]
    return None if None in commands else commands


def _command(words: list[str]) -> tuple[str, list[str]] | None:
    """One command of `shell_commands`, or None."""
    for start in (["npx", "vitest", "run"], ["npx", "--no-install", "vitest", "run"],
                  ["node_modules/.bin/vitest", "run"], ["./node_modules/.bin/vitest", "run"]):
        if words[:len(start)] == start:
            files = words[len(start):]
            if files and all(f and not f.startswith("-") and not re.search(r":\d+$", f) for f in files):
                return "vitest", files
            return None
    if len(words) == 3 and words[0] == "test" or len(words) == 4 and words[0] == "[" and words[3] == "]":
        return ("read", [words[2]]) if words[1] in ("-f", "-s", "-e", "-r") else None
    if words[:1] == ["!"]:
        words = words[1:]
    if words[:1] != ["grep"]:
        return None
    operands: list[str] = []
    patterns, i, options = 0, 1, True
    while i < len(words):
        word = words[i]
        i += 1
        if options and word == "--":
            options = False
        elif options and word == "-e" and i < len(words):
            patterns, i = patterns + 1, i + 1
        elif options and len(word) > 1 and word.startswith("-"):
            if not re.fullmatch(r"-[acEFGHhiLlnoPqsvwx]+", word):
                return None
        else:
            operands.append(word)
    files = operands if patterns else operands[1:]
    return ("read", files) if files and "-" not in files else None


def whole_file(line: str) -> str | None:
    """The test file of a `shell` line that only runs that one file under vitest, else None."""
    commands = shell_commands(line)
    if commands is None or len(commands) != 1 or commands[0][0] != "vitest" or len(commands[0][1]) != 1:
        return None
    file = commands[0][1][0].removeprefix("./")
    return file if re.search(r"\.(test|spec)\.[cm]?[jt]sx?$", file) else None


def named_line(line: str, root) -> str:
    """A name-only `vitest "<name>"` line as `vitest <file> -t "<name>"`, where exactly one test
    file vitest could run writes a full title (its `describe` titles, then the test's, joined by a
    space, or by ` > ` as vitest 5 joins them) holding the name. Any other line comes back as it is, and so does this one with no such
    file, with more than one, or where another file could hold the name in a title it computes.
    That is a file with a computed title (`.each`, a `${}` template, a variable) whose text holds
    the name, as a table of case names does, or whose fixed words fit it (`_could_hold`), and a
    file not told apart for certain whose text holds it. A test whose name comes from another
    module, or is computed with few fixed words, is not seen. A file that imports
    `@playwright/test` is not vitest's."""
    head, _, tail = line.strip().partition(" ")
    if head.lower() != "vitest":
        return line
    try:
        import verify_ac  # noqa: PLC0415 - verify_ac imports this module's caller, not the reverse
        if verify_ac._node_runner_args("vitest", tail) is not None:
            return line
    except ValueError:
        return line
    name = tail.strip().strip("\"'")        # the name as `_build_command` reads it
    if not name or name.startswith("-"):
        return line
    here = Path(root).resolve()
    holds, could = [], False
    for rel in _test_files(str(here)):
        read = _titles_of(here / rel)
        if read is None:
            continue
        literal, computed, text, sure = read
        if any(name in title for title in literal):
            holds.append(rel)
        elif computed:
            could = could or name in text or any(_could_hold(t, name.replace(" > ", " ")) for t in computed)
        elif not sure:                  # its titles may have been misread
            could = could or name in text
    if len(holds) != 1 or could or holds[0].startswith("-"):
        return line
    return f"vitest {shlex.quote(holds[0])} -t {shlex.quote(name)}"


@functools.lru_cache(maxsize=16)
def _test_files(root: str) -> tuple[str, ...]:
    """The files under `root` that vitest might collect, by name and folder, listed once in a
    process."""
    return tuple(sorted(f for f in Project(root).files or ()
                        if re.search(r"\.(test|spec)\.[cm]?[jt]sx?$", f)
                        and not re.search(r"(^|/)(\.[^/]+|dist|cypress|node_modules)/", f)))


#: `{path: (mtime, size, reading)}`: hundreds of lines ask the same hundred files.
_TITLES: dict[str, tuple] = {}


def _titles_of(path: Path) -> tuple[list[str], list[list], str, bool] | None:
    """`(literal full titles, computed ones, the text without its comments, whether the script
    could be told apart for certain)` for a test file. None for a file that cannot be read or is
    Playwright's."""
    try:
        stat = path.stat()
        key = (stat.st_mtime_ns, stat.st_size)
        if (held := _TITLES.get(str(path))) and held[0] == key:
            return held[1]
        text = path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        return None
    reading = None
    if not re.search(r"['\"]@playwright/test['\"]", text):
        sure = js_scan(text)
        scanned = sure or js_scan(text, lenient=True)
        literal: list[str] = []
        computed: list[list] = []
        for call in _title_calls(scanned[0], scanned[1], text)[0] if scanned else ():
            full: list = []
            for part in (*call[3], *([call[4]] if call[0] != "describe" else [])):
                full += ([" "] if full else []) + part
            if None in full:
                computed.append(full)
            elif call[0] != "describe":      # joined by a space, and as vitest 5 joins them
                titles = ["".join(part) for part in (*call[3], call[4])]
                literal += [" ".join(titles), " > ".join(titles)]
        reading = (literal, computed, scanned[3] if sure else text, sure is not None)
    _TITLES[str(path)] = (key, reading)
    return reading


def _could_hold(title: list, name: str) -> bool:
    """Whether a computed title, its computed parts None, could hold `name` by way of its fixed
    words: the name stands in one run of them, or the runs with three letters or more that stand in
    the name, or meet one of its ends in four characters or more across a computed part, make up a
    third of it."""
    runs: list[tuple[str, bool, bool]] = []     # (fixed text, computed before, computed after)
    text, before = "", False
    for part in [*title, False]:
        if part:
            text += part
            continue
        if text:
            runs.append((text, before, part is None))
        text, before = "", part is None
    covered = 0
    for run, computed_before, computed_after in runs:
        words = run.strip()
        if len(re.findall(r"\w", words)) < 3:
            continue
        if name in run:
            return True
        met = [n for n in range(4, len(run) + 1) if computed_before and name.endswith(run[:n])
               or computed_after and name.startswith(run[-n:])]
        covered += len(words) if words in name else max(met, default=0)
    return 3 * covered >= len(name)


def _title(text: str, at: int, strings: dict, each: bool) -> list:
    """The title argument opening at `at`, as its fixed texts with None where it is computed."""
    quoted = re.compile(r"\(\s*(['\"`])").match(text, at)
    if not quoted:
        return [None]
    held = strings.get(quoted.end())
    if held is None:
        return [None]
    value, composed = held
    end = quoted.end() + len(value) + 1
    if composed:        # a template with `${}` in it
        whole = re.compile(r"`((?:\\.|\$\{(?:[^{}]|\{[^{}]*\})*\}|\$(?!\{)|[^`\\$])*)`").match(text, quoted.start(1))
        if not whole:
            return [None]
        value, end = whole[1], whole.end()
    pieces = re.split(r"(\$\{(?:[^{}]|\{[^{}]*\})*\}" + (r"|%[sdifjo#$%]|\$[\w.#]+" if each else "") + ")", value)
    parts = [None if i % 2 else re.sub(r"\\(['\"`\\])", r"\1", p) for i, p in enumerate(pieces) if p or i % 2]
    if text[end:].lstrip()[:1] == "+":
        parts.append(None)
    return parts


def _title_calls(code: str, strings: list, text: str) -> tuple[list[tuple], str]:
    """`(calls, level)` for a script `js_scan` read: each `it`, `test` or `describe` call as
    `(name, its `.each` and other modifiers, whether no test's own body holds it, the titles of the
    `describe`s round it, its own title, at, plain)`, each title as `_title` gives it, and the code outside
    every test's body. A call ends with where its bracket is and the titles of the bare, literal
    `describe`s round it, which are all `_plain_tests` counts."""
    values = {at: (value, composed) for at, value, composed in strings}
    calls: list[tuple] = []
    level: list[str] = []               # the code no test's own body holds
    stack: list[tuple] = []             # (what each open bracket is, its title, that title literal)
    opened: list[int] = []              # where each open bracket is
    closed: dict[int, int] = {}         # a closing bracket to its opening one
    for at, char in enumerate(code):
        open_ = all(entry[0] for entry in stack)
        if open_:
            level.append(char)
        if char in "([{":
            opened.append(at)
            kind, told, literal = "", None, None
            before = code[max(0, at - 200):at].rstrip()
            start = max(0, at - 200)
            call = re.search(r"(?<![\w$.])(it|test|describe)((?:\.\w+)*)$", before) if char == "(" else None
            if char == "(" and not call and before[-1:] in (")", "`"):    # `it.each(table)(title, ...)`
                if before[-1] == ")":
                    head = code[:closed.get(start + len(before) - 1, 0)].rstrip()
                else:
                    head = code[:code.rfind("`", 0, start + len(before) - 1)].rstrip()
                call = re.search(r"(?<![\w$.])(it|test|describe)((?:\.\w+)*\.(?:each|for|skipIf|runIf|prop))$",
                                 head[-200:])
            elif call and re.search(r"\.(each|for|skipIf|runIf|prop)$", call[2]):
                call = None             # the table or condition, not the title
            if call:
                title = _title(text, at, values, bool(re.search(r"\.(each|for)", call[2])))
                calls.append((call[1], call[2], open_, tuple(s for _, s, _ in stack if s is not None), title,
                              at, tuple(s for _, _, s in stack if s is not None)))
                if call[1] == "describe":
                    told = title
                    quoted = re.compile(r"\(\s*['\"`]").match(code, at)
                    if not call[2] and quoted and not values.get(quoted.end(), ("", True))[1]:
                        kind, literal = "describe", values[quoted.end()][0]
            if char == "{" and stack and stack[-1][0] == "describe" \
                    and re.search(r"=>$|\bfunction\b[^{}]*\)$", before):
                kind = "body"
            stack.append((kind, told, literal))
        elif char in ")]}" and stack:
            stack.pop()
            closed[at] = opened.pop()
    return calls, "".join(level)


def verifier_test_files(line: str, repo) -> list[str] | None:
    """The test files a Verify line runs, or None when that cannot be known."""
    return Project(repo).line_files(line)[0]


def js_scan(text: str, lenient: bool = False) -> tuple[str, list[tuple[int, str, bool]], str, str] | None:
    """`(code, strings, comments, bare)` for a script, or None when it cannot be told apart.
    `bare` is the script with its comments blanked and `code` with what quotes hold blanked too,
    both keeping every position; a string is `(position, text, whether a template puts more
    beside it)`; `comments` is all their text. `lenient`, for reading titles only, reads on where
    that cannot be told: a `/` it cannot place, and a quote with no end (JSX text), are read as
    themselves."""
    code, bare, strings, comments = list(text), list(text), [], []
    templates: list[int] = []       # the braces open inside each `${` that is open
    i, prev, word = 0, "", ""

    def blank(start: int, end: int) -> None:
        code[start:end] = [c if c == "\n" else " " for c in text[start:end]]

    while i < len(text):
        c, start = text[i], i
        if text.startswith(("//", "/*"), i):
            i = text.find("\n" if text[i + 1] == "/" else "*/", i)
            if i < 0 and text[start + 1] == "*":
                return None
            i = len(text) if i < 0 else i if text[start + 1] == "/" else i + 2
            comments.append(text[start:i])
            blank(start, i)
            bare[start:i] = code[start:i]
        elif c in "'\"":
            found = re.compile(_STRING).match(text, i)
            if not found:
                if not lenient:
                    return None
                i += 1
                continue
            i = found.end()
            strings.append((start + 1, text[start + 1:i - 1], False))
            blank(start + 1, i - 1)
            prev, word = "a", ""
        elif c == "`" or c == "}" and templates and not templates[-1]:
            i = re.compile(r"(?:\\[\s\S]|\$(?!\{)|[^`\\$])*").match(text, i + 1).end()
            if i >= len(text):
                return None
            closes = text[i] == "`"
            strings.append((start + 1, text[start + 1:i], c == "}" or not closes))
            blank(start + 1, i)
            if c == "}" and closes:
                templates.pop()
            elif c == "`" and not closes:
                templates.append(0)
            i += 1 if closes else 2
            prev, word = ("a", "") if closes else ("(", "")
        elif c == "/" and (not prev or prev in "(,=:[!&|?{;+-*%~^" or text[:i].rstrip()[-2:] == "=>"
                           or word in ("return", "typeof", "case", "in", "of", "delete", "void", "throw",
                                       "new", "else", "do", "yield", "await")):
            found = re.compile(r"/(?:\\.|\[(?:\\.|[^\]\\\n])*\]|[^/\\\[\n])+/[a-z]*").match(text, i)
            if not found:
                if not lenient:
                    return None
                prev, word, i = c, "", i + 1
                continue
            i = found.end()
            blank(start, i)
            prev, word = "a", ""
        elif c == "/" and prev in "})" and not (lenient and text[i + 1:i + 2] in (" ", ">")):
            return None             # a regex after a block, or a division: it cannot be told
        elif found := re.compile(r"[\w$]+").match(text, i):
            i, prev, word = found.end(), "a", found.group()
        else:
            if templates and c in "{}":
                templates[-1] += 1 if c == "{" else -1
            if not c.isspace():
                prev, word = c, ""
            i += 1
    return None if templates else ("".join(code), strings, "\n".join(comments), "".join(bare))


@dataclass
class Reading:
    """What one file loads and names, and what it leaves unknown."""
    edges: set[str] = field(default_factory=set)    # what it imports
    named: set[str] = field(default_factory=set)    # what a string in it names as a path or module
    #: What a bare word in it may name. The word is as likely to be just a word, so the fixtures
    #: asked for there do not count, but the change and what it leaves unknown do.
    words: set[str] = field(default_factory=set)
    skill: set[str] = field(default_factory=set)    # the installed skill's files a name also fits
    why: str = ""
    text: str = ""                                  # its strings, for what names a document
    wants: set[str] = field(default_factory=set)    # the fixtures it asks for
    gives: set[str] = field(default_factory=set)    # the fixtures and parameters it defines

    def unknown(self, why: str) -> None:
        self.why = self.why or why


class Project:
    """One run's reading of a project: each file is read and parsed once."""

    def __init__(self, root, changed=(), declared=None):
        self.root = Path(root).resolve()
        self.changed = {_norm(p) for p in changed
                        if not str(p).startswith("sdlc-studio/.local/")
                        and not {"__pycache__", ".pytest_cache"} & set(str(p).split("/"))}
        self.census = declared or (lambda _text: set())
        self._memo: dict = {}
        self._linked: dict[str, set[str]] = {}

    # -- the files there are -------------------------------------------------------------
    @functools.cached_property
    def files(self) -> set[str] | None:
        """Every tracked and untracked file, every changed path (so a deleted or renamed file
        still meets its importer), and each file seen through a symlinked folder. None when git
        cannot say."""
        listed = []
        for args in (("-s", "--recurse-submodules"), ("--others", "--exclude-standard")):
            rows = self._git("ls-files", "-z", *args)
            if rows is None:
                return None
            listed.append(rows)
        links, found = [], set()
        for row in listed[0]:
            meta, _, path = row.partition("\t")
            found.add(path)
            if meta.startswith("120000"):
                links.append(path)
        found |= {p for p in listed[1] if not _SKIP_DIRS & set(p.split("/"))
                  and not p.startswith("sdlc-studio/.local/")}
        found |= self.changed
        for link in links:
            try:
                target = _norm(posixpath.join(posixpath.dirname(link),
                                              os.readlink(self.root / link)))
            except OSError:
                continue
            for real in [f for f in found if f == target or f.startswith(target + "/")]:
                seen = link + real[len(target):]
                found.add(seen)
                if real in self.changed:
                    self.changed.add(seen)
                    self._linked.setdefault(real, set()).add(seen)
        return found

    def _git(self, *args: str) -> list[str] | None:
        try:
            out = subprocess.run(["git", *args], cwd=self.root, capture_output=True, text=True,
                                 timeout=60)
        except (OSError, subprocess.SubprocessError, UnicodeDecodeError):
            return None
        return [row for row in out.stdout.split("\0") if row] if out.returncode == 0 else None

    @functools.cached_property
    def ignored(self) -> set[str]:
        """The dotted names of the Python files git ignores, whose changes nobody would see."""
        found: list[str] = []
        for row in self._git("ls-files", "-z", "--others", "--ignored", "--exclude-standard",
                             "--directory") or ():
            top = row.rstrip("/")
            if row.endswith("/"):
                if posixpath.basename(top).startswith(".") or (self.root / top / "pyvenv.cfg").exists() \
                        or posixpath.basename(top) in _SKIP_DIRS | {"build", "dist", "site"}:
                    continue
                found += [p.relative_to(self.root).as_posix() for p in (self.root / top).rglob("*.py")]
            elif row.endswith(".py"):
                found.append(row)
        return set(self._dotted_index(found))

    @staticmethod
    def _dotted_index(paths) -> dict[str, set[str]]:
        """`{dotted name suffix: files}`, so an import resolves whatever `sys.path` holds."""
        index: dict[str, set[str]] = {}
        for path in paths:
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
    def py_index(self) -> dict[str, set[str]]:
        return self._dotted_index(self.files or ())

    @functools.cached_property
    def by_name(self) -> dict[str, list[str]]:
        out: dict[str, list[str]] = {}
        for path in self.files or ():
            out.setdefault(posixpath.basename(path).lower(), []).append(path)
        return out

    @functools.cached_property
    def by_stem(self) -> dict[str, list[str]]:
        """The source files under the name each has without its extension; an index file under its
        folder's name too."""
        out: dict[str, list[str]] = {}
        for path in self.source:
            stem = posixpath.basename(path).split(".")[0].lower()
            out.setdefault(stem, []).append(path)
            if stem in ("index", "__init__"):
                out.setdefault(posixpath.basename(posixpath.dirname(path)).lower(), []).append(path)
        return out

    @functools.cached_property
    def endings(self) -> dict[str, set[str]]:
        """The files under every ending of their names, for a name put together from parts."""
        return self._pieces(self.by_name, ends_only=True)

    @functools.cached_property
    def pieces(self) -> dict[str, set[str]]:
        """The source files under every start and ending of the name each has."""
        return self._pieces(self.by_stem)

    @staticmethod
    def _pieces(names: dict[str, list[str]], ends_only: bool = False) -> dict[str, set[str]]:
        out: dict[str, set[str]] = {}
        for name, paths in names.items():
            for i in range(len(name)):
                for piece in {name[i:], "" if ends_only else name[:i + 1]} - {""}:
                    out.setdefault(piece, set()).update(paths)
        return out

    @functools.cached_property
    def source(self) -> list[str]:
        return sorted(f for f in self.files or () if f.endswith(SOURCE_EXT + JS_EXT))

    @functools.cached_property
    def folders(self) -> dict[str, dict[str, set[str]]]:
        """`{last name: {folder: the files anywhere under it}}`, documents apart."""
        out: dict[str, dict[str, set[str]]] = {}
        for path in self.files:
            for folder in _ancestors(path):
                if folder and not _DOCUMENT.fullmatch(path):
                    out.setdefault(posixpath.basename(folder).lower(), {}).setdefault(
                        folder, set()).add(path)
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
            if any(not f.endswith(".py") or f not in self.files for f in files):
                return None, "a pytest line naming no test file in the project"
            return files, ""
        found = node_line(line)
        if found is None:
            return None, "a Verify line that names no test file (shell, another runner, a name only)"
        runner, filters, _ = found
        return self._filtered(runner, filters)

    def _filtered(self, runner: str, filters: list[str]) -> tuple[list[str] | None, str]:
        """The files a runner's file filters select, or `(None, why)`."""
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

    def line_reach(self, line: str) -> tuple[list[str] | None, set[str], str]:
        """`(test files a line runs, plain files it reads, "")`, or `(None, set(), why)`, for a
        story's scope. Wider than `line_files`, which CI reuse also asks: a name-only vitest line is
        read as `named_line` rewrites it, and so is a `shell` line `shell_commands` can read."""
        line = named_line(line, self.root)
        files, why = self.line_files(line)
        if files is not None:
            return files, set(), ""
        commands = shell_commands(line)
        if commands is None:
            return None, set(), why
        tests: list[str] = []
        reads: set[str] = set()
        for kind, words in commands:
            if kind == "vitest":
                found, problem = self._filtered(kind, [w.removeprefix("./") for w in words])
                if found is None:
                    return None, set(), problem
                tests.extend(found)
                continue
            for word in words:
                named = _norm(word)
                try:        # a link's words are its target's, which a change names
                    real = (self.root / named).resolve().relative_to(self.root).as_posix()
                except (OSError, ValueError):
                    real = ""
                if named not in self.files or real not in self.files:
                    return None, set(), "a shell line reading a file that is not in the project"
                reads |= {named, real}
        return tests, reads, ""

    # -- the change ------------------------------------------------------------------------
    @functools.cached_property
    def everything(self) -> str:
        """Why the change reaches every story, or "" when it can be followed."""
        for path in sorted(self.changed):
            here = self.root / path
            if path.endswith(SOURCE_EXT) and not here.is_symlink() and not here.is_dir():
                if _CONFIG_SOURCE.search(path):
                    return f"{path} changed, which sets up a tool or a runner"
                if self._shadows(path):
                    return f"{path} changed, which stands in for a library module"
                if not _TEST_FILE.search(path) and not self._loaded(path):
                    return f"{path} changed, and nothing in the project imports or names it"
            elif here.is_symlink() or here.is_dir() or not _DOCUMENT.fullmatch(path) \
                    or _PY_CONFIG.search(path):
                return f"{path} changed, which is neither source nor documentation"
        return ""

    def _shadows(self, path: str) -> bool:
        """Whether a Python file sits where a library's own imports would find it."""
        folder, name = posixpath.split(path)
        if name == "__init__.py":
            folder, name = posixpath.split(folder)
        name = name.split(".")[0]
        return path.endswith(".py") and posixpath.join(folder, "__init__.py") not in self.files \
            and (name in sys.stdlib_module_names or name != "conftest" and self._installed(name, ()))

    def _loaded(self, path: str) -> bool:
        """Whether some other file here imports `path` or names it, as a path or a module."""
        twins = {path} | self._linked.get(path, set()) | {
            real for real, seen in self._linked.items() if path in seen}
        settings = [(c, True) for c in self.js_setup[0]]
        found = self.py_config.edges | self.py_config.named
        folder = posixpath.basename(posixpath.dirname(path))
        words = {posixpath.basename(path).split(".")[0], folder} - {""}
        for rel in self.source:
            if rel not in twins and (raw := self.text(rel)) and ("import *" in raw
                                                               or any(w in raw for w in words)):
                settings.append((rel, False))
        for item in settings:
            if found & twins:
                return True
            reading = self.info(*item)
            found = reading.edges | reading.named
        return bool(found & twins)

    @functools.cached_property
    def documents(self) -> re.Pattern | None:
        """What a string says to name a changed document: any document, a docs folder, or the
        name of a changed one. None when no document changed."""
        docs = [p for p in self.changed if not p.endswith(SOURCE_EXT)]
        if not docs:
            return None
        stems = {posixpath.splitext(posixpath.basename(p))[0].lower() for p in docs}
        return re.compile(r"\.(?:md|rst|adoc)(?!\w)|(?<![\w.])(?:docs?|sdlc-studio)(?![\w.])"
                          + "".join(rf"|(?<!\w){re.escape(s)}(?!\w)" for s in sorted(stems) if s))

    # -- one file ----------------------------------------------------------------------------
    def info(self, rel: str, config: bool = False) -> Reading:
        key = (rel, config)
        if key not in self._memo:
            out = self._memo[key] = Reading()
            if not (self.root / rel).is_file() or _MANIFEST.search(rel) and not config:
                pass
            elif not rel.endswith(SOURCE_EXT + JS_EXT) and not config:
                self._data(rel, out)
            elif (text := self._config_text(rel) if config else self.text(rel)) is None:
                out.unknown("a file that cannot be read")
            elif config:
                self._settings(rel, text, out)
            elif rel.endswith(PY_EXT):
                self._python(rel, text, out)
            else:
                self._script(rel, text, out)
        return self._memo[key]

    def _data(self, rel: str, out: Reading) -> None:
        """A data file a test names: each path, module or word in it is read as a string is, since
        what loads it can go on to load them."""
        if rel.endswith(PY_EXT):
            return out.unknown("a compiled module")
        if rel.lower().endswith(DOC_EXT):
            return None                 # only that it is named counts
        text = self.text(rel)
        if text is None or len(text) > 8 << 20 or rel.endswith((".pkl", ".pickle", ".joblib")):
            return out.unknown("a data file that is not plain text")
        for token in set(re.findall(r"[\w@$./\\*-]+", text)):
            self._string(token.strip("."), False, rel, out)

    def _string(self, value: str, composed: bool, rel: str, out: Reading) -> None:
        """Add to `out` every project file, module and folder the string `value` can name.
        `composed` says it is a part of a longer one."""
        value = re.sub(r"(?i)\bhttps?://\S*", " ", value).replace("\\", "/")
        out.text += value.lower() + "\n"
        parts = _PLACEHOLDER.split(value)
        composed = composed or len(parts) > 1
        for part in parts:
            if part.strip():
                self._paths(part, composed, rel, out)
                self._modules(part, composed, rel, out)

    def _unseen(self, path: str, rel: str) -> bool:
        """Whether `path` is on this disk, beside `rel` or from the root, and not in git."""
        spots = {_norm(posixpath.join(base, path.lstrip("/"))) for base in ("", posixpath.dirname(rel))}
        return any(not p.startswith("..") and p not in self.files and (self.root / p).is_file() for p in spots)

    def _paths(self, part: str, composed: bool, rel: str, out: Reading) -> None:
        low = part.lower()
        if re.fullmatch(r"\s*(\.\.?/)+(\.\.)?\s*|\s*\.\.\s*", part):
            out.unknown("a path built from the folder it runs in")
        for found in re.finditer(r"\.(\w+)(?!\w)", low):
            ext = "." + found[1]
            if ext not in self.extensions or ext in DOC_EXT:
                continue
            whole = low[:found.end()]
            last = whole.rsplit("/", 1)[-1]
            word = re.split(r"[\s'\"`,;:=<>|]", last)[-1]
            hits = self.by_name.get(last) or self.by_name.get(word) or ()
            if hits and not composed:
                tail = re.split(r"[\s'\"`,;=<>|]", whole)[-1] if hits is not self.by_name.get(last) \
                    else whole
                tail = _norm(tail).lstrip("./")
                out.named |= {h for h in hits if f"/{h.lower()}".endswith("/" + tail)} or set(hits)
            elif word == ext and ext in SOURCE_EXT:
                out.unknown("the name of a source file put together as it runs")
            elif self._unseen(re.split(r"[\s'\"`,;=<>|]", part[:found.end()])[-1], rel):
                out.unknown("a file git ignores")
            else:
                out.named |= self.endings.get(word, set())
        for token in re.split(r"[\s'\"`,;:=<>|]+", low):
            if "/" not in token:
                continue
            path = _norm(token).strip("/").lstrip("./")
            if not path:
                continue
            stem = posixpath.basename(path)
            out.named |= {p for p in self.by_stem.get(stem, ())
                          if f"/{posixpath.splitext(p.lower())[0]}".endswith(
                              (f"/{path}", f"/{path}/index", f"/{path}/__init__"))}
            # `/users` is as likely a web address as a folder; `src/users` and `./users` are not.
            sure = "/" in path or not token.startswith("/")
            for folder in {path, posixpath.dirname(path)} if composed else {path}:
                self._folder(folder, sure, out)

    def _folder(self, path: str, sure: bool, out: Reading) -> None:
        for folder, inside in self.folders.get(posixpath.basename(path), {}).items() if path else ():
            if f"/{folder.lower()}".endswith("/" + path) and not _INSTALLED_SKILL.match(folder + "/"):
                (out.named if sure else out.words).update(inside)

    def _modules(self, part: str, composed: bool, rel: str, out: Reading) -> None:
        for name in _DOTTED.findall(part):
            out.named |= self._mine(self._dotted(name), rel, out, named=True)
            self._folder(name.lower().replace(".", "/"), True, out)
        for name in re.findall(r"\b(?:import|from)\s+(\w+)", part):
            out.words |= self._mine(self._module(name), rel, out, named=True)
        bare = part.strip(" .:/")
        names = [bare] if re.fullmatch(r"[\w-]+", bare) else re.split(r"\s*[,;:|]\s*", bare) \
            if re.fullmatch(r"\w+(?:\s*[,;:|]\s*\w+)+", bare) else []
        for name in names:
            out.words |= self._mine(self._module(name), rel, out, named=True)
            self._folder(name.lower(), False, out)
            if composed and len(name) > 2:
                out.words |= self.pieces.get(name.lower(), set())

    def _mine(self, found: set[str], rel: str, out: Reading, named: bool = False) -> set[str]:
        """`found` without the files of the skill installed here, which are kept apart in `out`:
        `import config` in a project means the project's own, and a word never means the skill's.
        A file that is the only one an import fits stays, and the skill's own files see theirs."""
        skill = {f for f in found if _INSTALLED_SKILL.match(f)}
        if not skill or skill == found and not named:
            return found
        if _INSTALLED_SKILL.match(rel):
            return skill
        out.skill |= skill
        return found - skill

    @functools.cached_property
    def extensions(self) -> set[str]:
        return {posixpath.splitext(name)[1] for name in self.by_name} | set(SOURCE_EXT)

    def _module(self, dotted: str) -> set[str]:
        return self.py_index.get(dotted, set())

    def _dotted(self, name: str) -> set[str]:
        parts = name.split(".")
        return set().union(*(self._module(".".join(parts[:i])) for i in range(1, len(parts) + 1)))

    # -- Python --------------------------------------------------------------------------------
    @functools.cached_property
    def dependencies(self) -> set[str]:
        """The distributions the project's own files declare, their names normalised. One it
        takes from a folder here is left out: it is source, not a library."""
        out: set[str] = set()

        def add(line) -> None:
            found = re.match(r"\s*([A-Za-z0-9][\w.-]*)\s*(?:\[[^\]]*\])?\s*(?:$|[=<>!~;,#(]|@(?!\s*(?:file:|\.|/)))",
                             str(line))
            if found:
                out.add(_dist(found[1]))

        def walk(data, inside: bool) -> None:
            for key, value in data.items() if isinstance(data, dict) else ():
                deps = inside or bool(re.search(r"dependenc|requires$|^(dev-)?packages$", str(key)))
                if isinstance(value, list) and deps:
                    for row in value:
                        add(row) if isinstance(row, str) else None
                elif isinstance(value, dict) and not (deps and {"version", "path", "git", "workspace",
                                                                "url", "extras"} & set(value)):
                    walk(value, deps and key != "sources")
                elif deps and not (isinstance(value, dict) and {"path", "workspace"} & set(value)):
                    add(key)

        for path in sorted(self.files or ()):
            name = posixpath.basename(path)
            if name == "pyproject.toml" or name == "Pipfile":
                data = _toml(self.text(path) or "")
                walk(data, False)
                own = (data.get("tool") or {}).get("uv", {}).get("sources", {})
                out -= {_dist(k) for k, v in own.items() if isinstance(v, dict) and {"path", "workspace"} & set(v)}
                out -= {_dist(str((data.get(t) or {}).get("name", ""))) for t in ("project",)}
            elif name == "setup.cfg":
                parser = configparser.RawConfigParser(strict=False)
                try:
                    parser.read_string(self.text(path) or "")
                except configparser.Error:
                    continue
                for section in parser.sections():
                    for key, value in parser.items(section):
                        if key.endswith("_requires") or key in ("install_requires", "tests_require") \
                                or section == "options.extras_require":
                            for line in value.splitlines():
                                add(line)
            elif name == "setup.py":
                try:
                    tree = ast.parse(self.text(path) or "")
                except (SyntaxError, ValueError):
                    continue
                for node in ast.walk(tree):
                    if isinstance(node, ast.keyword) and re.search("require", node.arg or "") or \
                            isinstance(node, ast.Assign) and re.search("(?i)requir", ast.unparse(node.targets[0])):
                        for sub in ast.walk(node.value):
                            add(sub.value) if isinstance(sub, ast.Constant) else None
            elif re.fullmatch(r"environment[^/]*\.ya?ml", name):
                for line in (self.text(path) or "").splitlines():
                    if found := re.match(r"\s+-\s+['\"]?([^'\"\s].*)", line):
                        add(found[1])
            elif name.endswith(".in") and name != "MANIFEST.in" or re.search(r"requirements[^/]*(/[^/]*)?\.txt$", path):
                for line in (self.text(path) or "").splitlines():
                    add(line)
        return out

    def _installed(self, module: str, names) -> bool:
        """Whether an import is of a distribution the project declares."""
        parts = module.split(".")
        tries = {_dist("-".join(parts[:i])) for i in range(1, len(parts) + 1)}
        tries |= {_dist(f"{module}-{n}") for n in names}
        tries |= set(_DISTRIBUTIONS.get(parts[0].lower(), "").split())
        return bool(self.dependencies and (tries & self.dependencies
                                           or {_dist(d) for d in _distributions().get(parts[0], ())}
                                           & self.dependencies))

    def _imports(self, module: str, names, rel: str, out: Reading) -> set[str]:
        """The files `import module` or `from module import names` can load. One that is neither
        a file here, the standard library nor a declared dependency is unknown."""
        top = module.split(".")[0]
        full = [module, *(f"{module}.{n}" for n in names)]
        if any(".".join(f.split(".")[:i]) in _OPAQUE_MODULES for f in full
               for i in range(1, f.count(".") + 2)):
            out.unknown(f"it imports {module}")
        own = self._module(module)
        subs = {n: self._module(f"{module}.{n}") for n in names if n != "*"}
        known = top in sys.stdlib_module_names or top in ("pytest", "_pytest") \
            or self._installed(module, names)
        if set(full) & self.ignored:
            out.unknown("an import of a file git ignores")
        elif not known and (not own and not (subs and all(subs.values())) or self._missing(own, subs)):
            out.unknown(f"an import that is neither a project file nor a declared dependency ({module})")
        return self._mine(self._dotted(module).union(*subs.values()), rel, out)

    def _missing(self, own: set[str], subs: dict[str, set[str]]) -> bool:
        """Whether a name imported from a package is neither a module in it nor written in its
        `__init__`: something generated, that no change to a file here would name."""
        inits = [f for f in own if posixpath.basename(f) == "__init__.py"]
        if not inits or len(inits) != len(own):
            return False
        text = "\n".join(self.text(f) or "" for f in inits)
        return any(not found and not re.search(rf"\b{re.escape(n)}\b|import \*|__getattr__", text)
                   for n, found in subs.items())

    def _from(self, rel: str, node: ast.ImportFrom, out: Reading) -> set[str]:
        module = node.module or ""
        names = [a.name for a in node.names]
        if node.level:
            base = rel
            for _ in range(node.level):
                base = posixpath.dirname(base)
            folder = posixpath.join(base, *module.split(".")) if module else base

            def files(path: str) -> set[str]:
                return {f for f in (*(path + e for e in PY_EXT),
                                    posixpath.join(path, "__init__.py")) if f in self.files}

            own = files(folder)
            subs = {n: files(posixpath.join(folder, n)) for n in names if n != "*"}
            found = own.union(*subs.values())
            if not found or self._missing(own, subs):
                out.unknown("a relative import that resolves to no file")
        else:
            folder, own = None, self._module(module)
            found = self._imports(module, names, rel, out)
        if "*" in names:
            if module == "os":
                out.unknown("it imports * from os")
            folders = {posixpath.dirname(f) for f in own
                       if posixpath.basename(f) == "__init__.py"} | ({folder} if folder else set())
            found |= {f for f in self.files if f.endswith(PY_EXT)
                      and posixpath.dirname(f) in folders}
        return found

    def _python(self, rel: str, text: str, out: Reading) -> None:
        try:
            tree = ast.parse(text)
        except (SyntaxError, ValueError, RecursionError):
            return out.unknown("a Python file that does not parse")
        aliases: dict[str, str] = {}
        nodes = list(ast.walk(tree))
        for node in nodes:
            if isinstance(node, ast.Import):
                for a in node.names:
                    aliases[a.asname or a.name.split(".")[0]] = a.name if a.asname else a.name.split(".")[0]
                    out.edges |= self._imports(a.name, (), rel, out)
            elif isinstance(node, ast.ImportFrom):
                aliases.update({a.asname or a.name: f"{node.module or ''}.{a.name}" for a in node.names
                                if not node.level})
                out.edges |= self._from(rel, node, out)

        def dotted_of(expr) -> str:
            if isinstance(expr, ast.Name):
                return aliases.get(expr.id, expr.id)
            if isinstance(expr, ast.Attribute):
                return f"{dotted_of(expr.value)}.{expr.attr}"
            return ""

        classes = {n.name for n in nodes if isinstance(n, ast.ClassDef)}
        setup = self._path_setup(tree, nodes, dotted_of)
        called = {id(n.func) for n in nodes if isinstance(n, ast.Call)}
        plain: set[int] = set(setup)        # the strings that name nothing that is loaded
        composed: set[int] = set()
        for node in nodes:                  # parents come first, so one pass reaches every child
            if isinstance(node, ast.Expr) and isinstance(node.value, ast.Constant):
                plain.add(id(node.value))   # a docstring
            elif isinstance(node, ast.Subscript) and isinstance(node.ctx, ast.Load):
                plain.add(id(node.slice))   # an index and what a comparison holds go nowhere
            elif isinstance(node, ast.Compare):
                plain.update(id(s) for side in (node.left, *node.comparators)
                             for s in (side, *getattr(side, "elts", ())))
            elif isinstance(node, ast.keyword) and node.arg in ("prog", "help", "description"):
                plain.add(id(node.value))
            elif isinstance(node, ast.BinOp) and (whole := _joined(node)):
                self._string(whole, False, rel, out)
            elif isinstance(node, ast.Call):
                self._call(node, dotted_of(node.func), aliases, classes, plain, rel, out)
            elif isinstance(node, (ast.Assign, ast.AnnAssign, ast.AugAssign)):
                targets = node.targets if isinstance(node, ast.Assign) else [node.target]
                named = {t.id for t in targets if isinstance(t, ast.Name)}
                if "__all__" in named and node.value:
                    plain.update(map(id, ast.walk(node.value)))
                if "pytest_plugins" in named and node.value:
                    self._plugins(node.value, rel, out)
            if isinstance(node, ast.Subscript) and dotted_of(node.value) == "sys.path" and id(node) not in setup:
                out.unknown("a path taken from sys.path")
            if isinstance(node, ast.Name) and node.id == "pytest_plugins" and isinstance(node.ctx, ast.Load):
                out.unknown("pytest_plugins built without a literal")
            if isinstance(node, (ast.Name, ast.Attribute)) and id(node) not in setup:
                self._attribute(node, dotted_of(node), id(node) in called, out)
            if id(node) in composed or isinstance(node, ast.JoinedStr) \
                    or isinstance(node, (ast.BinOp, ast.AugAssign)) \
                    and isinstance(node.op, (ast.Add, ast.Mod)) \
                    or isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) \
                    and node.func.attr in ("format", "join", "replace"):
                composed.update(map(id, ast.iter_child_nodes(node)))
        for node in nodes:
            if isinstance(node, ast.Constant) and isinstance(node.value, (str, bytes)):
                value = node.value if isinstance(node.value, str) \
                    else node.value.decode("utf-8", "replace")
                if value in _OPAQUE_STRINGS:
                    out.unknown(f"it names {value} in a string")
                if id(node) not in plain:
                    self._string(value, id(node) in composed, rel, out)
                elif id(node) in setup:
                    out.text += value.lower() + "\n"
        self._fixtures(tree, nodes, rel, dotted_of, out)
        out.edges = self._with_packages(out.edges)
        out.named = self._with_packages(out.named)
        out.words = self._with_packages(out.words)

    def _plugins(self, value, rel: str, out: Reading) -> None:
        for sub in ast.walk(value):
            if isinstance(sub, ast.Constant) and isinstance(sub.value, str):
                out.edges |= self._imports(sub.value, (), rel, out)
            elif not isinstance(sub, (ast.List, ast.Tuple, ast.Load)):
                out.unknown("pytest_plugins built without a literal")

    def _call(self, node: ast.Call, name: str, aliases: dict, classes: set, plain: set, rel: str,
              out: Reading) -> None:
        last = name.rsplit(".", 1)[-1]
        if _OPAQUE_CALLS.match(name):
            out.unknown(f"it calls {name}")
        first = node.args[0] if node.args else None
        if first is None and node.keywords and _BY_NAME.search(last):
            first = node.keywords[0].value
        literal = first.value if isinstance(first, ast.Constant) and isinstance(first.value, str) else None
        if _NAMES_ONLY.search(name) or last == "parametrize":
            plain.add(id(first))
        elif last not in _TEXT_CALLS and any(
                isinstance(s, ast.Constant) and s.value == "." for a in node.args
                for s in (a, *getattr(a, "elts", ()))) or literal == "" and re.search(r"[Pp]ath$", last) \
                or first is None and last in ("Path", "PurePath"):
            out.unknown("a path built from the folder it runs in")
        elif _BY_NAME.search(last) and first is not None:
            known = last == "from_object" and isinstance(first, (ast.Name, ast.Attribute)) \
                and dotted_head(first) in classes | set(aliases)
            if literal is None and not known and not (
                    last == "loadTestsFromNames" and isinstance(first, (ast.List, ast.Tuple))
                    and all(isinstance(e, ast.Constant) for e in first.elts)):
                out.unknown("an import by a computed name")
            elif literal is not None and last != "from_pyfile":
                if literal.startswith("."):
                    out.unknown("an import by a computed name")
                elif last in ("import_module", "__import__", "importorskip"):
                    out.edges |= self._imports(literal, (), rel, out)
                    plain.add(id(first))
                else:
                    out.named |= self._mine(self._dotted(literal.replace(":", ".")), rel, out)
        elif last == "getattr" and isinstance(first, ast.Name) and len(node.args) > 1 \
                and aliases.get(first.id) in ("os", "sys", "importlib", "builtins"):
            wanted = getattr(node.args[1], "value", None)
            if not isinstance(wanted, str) or wanted in _OPAQUE_ATTRS \
                    or _OPAQUE_CALLS.match(f"{aliases[first.id]}.{wanted}"):
                out.unknown("a system call by a computed name")
        elif last == "from_envvar":
            out.unknown("settings named by the environment")

    def _attribute(self, node, full: str, called: bool, out: Reading) -> None:
        attr = node.id if isinstance(node, ast.Name) else node.attr
        if attr in ("exec", "eval", "__import__", "import_module") and not called:
            out.unknown(f"it passes {attr} on")     # called later, by a name unseen
        elif attr == "walk" and isinstance(node, ast.Attribute) and full != "ast.walk":
            out.unknown("it lists a folder")
        elif attr in _OPAQUE_ATTRS and (isinstance(node, ast.Attribute)
                                        or attr.startswith("__") or full != attr):
            out.unknown(f"it uses {attr}")
        elif full != attr and _OPAQUE_CALLS.match(full):
            out.unknown(f"it uses {full}")

    def _fixtures(self, tree, nodes: list, rel: str, dotted_of, out: Reading) -> None:
        """The fixtures the tests and fixtures of a file ask for, and the names it defines."""
        def last(expr) -> str:
            return dotted_of(expr.func if isinstance(expr, ast.Call) else expr)

        def defs(body, case: bool, method: bool):
            for node in body:
                if isinstance(node, ast.ClassDef):
                    yield from defs(node.body, any(last(b).endswith("TestCase") for b in node.bases), True)
                elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    yield node, case, method and not any(last(d) == "staticmethod" for d in node.decorator_list)
                else:
                    for part in ("body", "orelse", "handlers", "finalbody"):
                        yield from defs(getattr(node, part, ()), case, method)

        for node in nodes:
            if isinstance(node, ast.Call) and node.args:
                name, first = last(node).rsplit(".", 1)[-1], node.args[0]
                strings = [s.value for s in (first, *getattr(first, "elts", ()))
                           if isinstance(s, ast.Constant) and isinstance(s.value, str)]
                if name == "parametrize":
                    out.gives.update(w for s in strings for w in re.findall(r"\w+", s))
                elif name == "usefixtures":
                    out.wants.update(s.value if isinstance(s, ast.Constant) else "(computed)" for s in node.args)
                elif name == "getfixturevalue":
                    out.wants.update(strings or ["(computed)"])
        for node in tree.body:
            if isinstance(node, ast.Assign) and any(isinstance(s, ast.Call) and "fixture" in last(s)
                                                    for s in ast.walk(node.value)):
                out.gives.update(t.id for t in node.targets if isinstance(t, ast.Name))
        for node, case, method in defs(tree.body, False, False):
            marks = node.decorator_list
            fixture = next((d for d in marks if last(d).endswith("fixture")), None)
            if fixture is not None:
                given = [k.value for k in getattr(fixture, "keywords", ()) if k.arg == "name"]
                out.gives.add(given[0].value if given and isinstance(given[0], ast.Constant) else node.name)
            elif case or not (node.name.startswith("test") and "test" in rel.lower()):
                continue
            params = [a.arg for a in (*node.args.posonlyargs, *node.args.args)]
            params = params[:len(params) - len(node.args.defaults)][1 if method else 0:]
            for mark in marks:
                name = last(mark)
                if re.search(r"(^|\.)patch(\.object)?$", name) and isinstance(mark, ast.Call):
                    own = 2 if name.endswith("object") else 1
                    if len(mark.args) <= own and not any(k.arg == "new" for k in mark.keywords):
                        params = params[1:]
                elif name.endswith("given") and isinstance(mark, ast.Call):
                    params = params[:len(params) - len(mark.args)]
                    params = [p for p in params if p not in {k.arg for k in mark.keywords}]
            params += [a.arg for a, d in zip(node.args.kwonlyargs, node.args.kw_defaults) if d is None]
            out.wants.update(params)
            if "request" in params and not self._plain_request(node):
                out.unknown("a fixture that reads the test asking for it")

    @staticmethod
    def _plain_request(node) -> bool:
        """Whether every use of `request` reads only what is written where it is used."""
        fine = 0
        for sub in ast.walk(node):
            if isinstance(sub, ast.Attribute) and isinstance(sub.value, ast.Name) and sub.value.id == "request":
                fine += sub.attr in ("param", "addfinalizer", "getfixturevalue")
            elif isinstance(sub, ast.Attribute) and sub.attr == "getoption" \
                    and ast.unparse(sub.value) == "request.config":
                fine += 1
        return fine == sum(isinstance(s, ast.Name) and s.id == "request" for s in ast.walk(node))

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

    @functools.cached_property
    def py_config(self) -> Reading:
        """What the configuration makes every Python test load."""
        out = Reading()
        for path in sorted(self.files):
            if path.endswith(".pth"):
                out.unknown(f"{path} changes where imports resolve")
            name = posixpath.basename(path)
            if not _PY_CONFIG.search(path) and name != "conftest.py" and not name.startswith(".env"):
                continue
            text = self.text(path) or ""
            if re.search(r"DJANGO_SETTINGS_MODULE|DJANGO_CONFIGURATION|--d[sc]\b", text):
                out.unknown(f"{path} names Django settings, which load the whole project")
            if not _PY_CONFIG.search(path):
                continue
            section = re.search(r"(?ms)^\[(?:tool\.setuptools\.package-dir|options\.package_dir)\]"
                                r"(.*?)(?=^\[|\Z)", text)
            if (re.search(r"(?m)--doctest|^\s*sources\s*=|\.sources\]|\bforce-include\b"
                          r"|package[-_]dir\s*=\s*\{[^}]*?\w['\"]?\s*[=:]", text)
                    or section and re.search(r"(?m)^\s*['\"]?\w", section.group(1))
                    or re.search(r"(?m)^\s*package_dir\s*=\s*\n(\s+\w+\s*=)", text)):
                out.unknown(f"{path} remaps imports or runs doctests")
            if "pytest11" in text:
                for name in re.findall(r"=\s*['\"]?([A-Za-z_][\w.]*)", text):
                    out.edges |= self._dotted(name)
            runner = self._runner_section(path, text)
            for names in re.findall(r"(?m)^\s*python_functions\s*=\s*(.*)$", runner):
                if re.search(r"(?<!\w)(?!test)[A-Za-z]\w*", names):
                    out.unknown(f"{path} gives tests names of its own")
            for names in re.findall(r"(?m)^\s*usefixtures\s*=\s*(\[[^\]]*\]|.*)", runner):
                out.wants.update(re.findall(r"\w+", names))
            out.text += "\n".join(re.findall(r"(?m)^\s*pythonpath\s*=\s*(.*)$", runner)).lower()
            for word in re.findall(r"[\w./]+", re.sub(r"(?<![\w-])-p\s*=?", " ", runner)):
                if word.endswith(".py"):
                    self._paths(word, False, "", out)
                out.edges |= self._mine(self._dotted(word), "", out, named=True)
        out.edges = self._with_packages(out.edges)
        if "pytest-django" in self.dependencies:
            out.unknown("pytest-django loads the whole project")
        return out

    @staticmethod
    def _runner_section(path: str, text: str) -> str:
        """The part of a configuration file that pytest reads."""
        if posixpath.basename(path).lstrip(".").startswith("pytest."):
            return text
        return "\n".join(re.findall(r"(?ms)^\[(?:tool[.:])?pytest[^\]\n]*\]\s*$(.*?)(?=^\[|\Z)", text))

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
        unread = self._unread_vite(configs)
        configs = [p for p in configs if p not in unread]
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
        for path in sorted(p for p in self.files if re.search(r"postcss(\.config\.|rc\.)[cm]?[jt]s$", p)):
            if _JS_OPAQUE.search(self.text(path) or "") or _working_folder(self.text(path) or ""):
                why = why or f"{path} loads its plugins by more than a literal path"
        return configs, why, aliases

    def _unread_vite(self, configs: list[str]) -> set[str]:
        """The `vite.config` files in folders that vitest, run from the root, does not read. A nested
        one is dropped only when the root has a vitest or vite configuration, no workspace file
        exists, every `projects` or `workspace` there is a list of objects, none sets a `root` or
        names a `vite.config`, and no file imports the nested one. Otherwise all are read."""
        nested = {p for p in configs if "/" in p and posixpath.basename(p).startswith("vite.config.")}
        roots = [p for p in configs if re.fullmatch(r"vite(st)?\.config\.[cm]?[jt]s", p)]
        if not nested or not roots or any(re.search(r"(^|/)vitest\.workspace", p) for p in self.files):
            return set()
        for path in roots:
            body = self._config_text(path)
            if "vite.config" in body or re.search(r"\broot\b", body):
                return set()
            for found in re.finditer(r"\b(?:projects|workspace)\b['\"]?", body):
                listed = re.compile(r"\s*:\s*(?=\[)").match(body, found.end())
                items = _items(body, listed.end()) if listed else None
                if items is None or not all(i.strip().startswith("{") for i in items if i.strip()):
                    return set()
        for path in self.source:
            text = self.text(path) or ""
            if "vite.config" in text:
                for match in _JS_SPECIFIER.finditer(text):
                    nested -= self._candidates(posixpath.join(posixpath.dirname(path), match.group(2)))
        return nested

    @functools.cached_property
    def style_loads(self) -> set[str]:
        """What the configuration files that vite or vitest finds by name load, such as the plugins
        of `postcss.config.js`. Those files also name folders to scan, so only a relative path to
        one file counts."""
        out: set[str] = set()
        for path in sorted(p for p in self.files or () if _FOUND_CONFIG.search(p)):
            for value in re.findall(r"""['"`](\.\.?/[^'"`\n]+)['"`]""", self.text(path) or ""):
                out |= self._candidates(posixpath.join(posixpath.dirname(path), value))
        return out

    def _config_text(self, rel: str) -> str:
        """A runner configuration's text, without the sections that load nothing for a test: what
        coverage measures and what a build bundles."""
        if posixpath.basename(rel) == "package.json":
            jest = self._json(rel).get("jest")
            text = json.dumps(jest) if jest else ""
        else:
            text = self.text(rel) or ""
            if scanned := js_scan(text):      # a comment sets nothing up
                text = scanned[3]
        for found in reversed(list(re.finditer(r"\b(?:coverage|build|collectCoverageFrom)['\"]?\s*:\s*(?=[\[{])",
                                               text))):
            if (inner := _items(text, found.end())) is not None:
                end = found.end()
                for item in inner:
                    end = text.index(item, end) + len(item)
                text = text[:found.end() + 1] + re.sub(r"[^\]}]", "", text[end:end + 1]) + text[end:]
        return text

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

    def _script(self, rel: str, text: str, out: Reading) -> None:
        out.unknown(self.js_setup[1])
        scanned = js_scan(text)
        if scanned and not rel.endswith(("x", ".vue", ".svelte")):
            # Only comments go; a page of markup is read with them, since its text can look like one.
            text = scanned[3]
        if found := _JS_OPAQUE.search(text):
            out.unknown(f"it uses {found.group(0).strip(chr(34) + chr(39))[:30]}")
        if folder := _working_folder(text):
            out.unknown(f"it uses {folder[:30]}")
        for spec in re.findall(r"@(?:jest|vitest)-environment\s+(\S+)", self.text(rel) or ""):
            if spec not in ("node", "jsdom", "happy-dom", "edge-runtime"):
                out.unknown("a test environment of its own")
        inside = set()
        for match in _JS_SPECIFIER.finditer(text):
            inside.add(match.start(2))
            spec = match.group(2)
            if _JS_UNSEEN.fullmatch(spec):
                out.unknown(f"it imports {spec}")
            found, problem = self._specifier(spec, rel)
            out.edges |= found
            out.unknown(problem)
        out.edges |= set().union(*(self._specifier(s, rel)[0]
                                   for s in re.findall(r"<script[^>]*\bsrc\s*=\s*['\"]([^'\"]+)", text)))
        if scanned:
            code = scanned[0]
            for at, value, composed in scanned[1]:
                if at not in inside:
                    line = code[code.rfind("\n", 0, at) + 1:(code.find("\n", at) + 1 or len(code) + 1) - 1]
                    beside = code[:at - 1].rstrip()[-1:] == "+" or code[at + len(value) + 1:].lstrip()[:1] == "+"
                    self._string(value, composed or beside or bool(_JS_COMPOSES.search(line)), rel, out)
        else:                               # every word that could be one, whatever quotes it
            specifiers = {m.group(2) for m in _JS_SPECIFIER.finditer(text)}
            for value in set(re.findall(r"[\w@$./*-]*[./][\w@$./*-]*|(?<=['\"`])\w+(?=['\"`])", text)):
                if value not in specifiers:
                    self._string(value, False, rel, out)

    def _settings(self, rel: str, text: str, out: Reading) -> None:
        """A runner configuration, whose own imports are read as configuration too."""
        for match in _JS_SPECIFIER.finditer(text):
            if match.group(2).startswith("."):
                out.edges |= self._candidates(posixpath.join(posixpath.dirname(rel), match.group(2)))
        # A folder is read as its index only where a setup key names it: an alias names
        # folders too, and an import through one is resolved where it is written.
        for value in re.findall(r"""['"`]([^'"`\n]+)['"`]""", text):
            if "/" in value or value.endswith(JS_EXT):
                out.named |= self._suffixed(value, folder=False)
        for block in re.findall(rf"\b{_JS_SETUP}\b['\"]?\s*:\s*(\[[^\]]*\]|[^,}}\n]*)", text):
            for value in re.findall(r"""['"`]([^'"`\n]+)['"`]""", block):
                out.named |= self._suffixed(value)

    def _text_of(self, rel: str) -> str:
        """The strings of a file already read, `rel` "" for the pytest configuration."""
        return self.py_config.text if not rel else self.info(rel, False).text

    def _names_document(self, rel: str) -> str:
        """The words in `rel` that name a changed document, or ""."""
        key = ("documents", rel)
        if key not in self._memo:
            found = self.documents and self.documents.search(self._text_of(rel))
            self._memo[key] = found.group(0) if found else ""
        return self._memo[key]

    # -- one test file and one story ------------------------------------------------------------
    def reach(self, test_file: str) -> tuple[bool, str]:
        """`(the change reaches this test, why)`, or `(False, why that is not known or "")`."""
        key = ("reach", test_file)
        if key not in self._memo:
            self._memo[key] = self._reach(test_file)
        return self._memo[key]

    def _reach(self, test_file: str) -> tuple[bool, str]:
        configs: list[str] = []
        first = Reading()
        if test_file.endswith(".py"):
            first.edges = {test_file} | {posixpath.join(d, n) for d in _ancestors(test_file)
                                         for n in ("conftest.py", "__init__.py")} & self.files
        else:
            configs = self.js_setup[0]
            first.edges = {test_file} | {f for f in self.source if "__mocks__/" in f} | self.style_loads
        if self.census(self.text(test_file) or "") & self.changed:
            return True, f"{test_file} declares a changed file as its subject"
        why, wants, gives, skill, texts = "", set(), set(), set(), []
        sure: set[tuple[str, bool]] = set()     # what is met by more than a bare word
        met: set[tuple[str, bool]] = set()      # and all that is met: `(file, read as config)`
        todo: deque = deque()

        def go(files, loose: bool, by: str = "", rel: str = "") -> None:
            """Put what is new of `files` on the walk; `rel` is the file whose string names them."""
            for file in files:
                item = (file, file in configs)
                if item not in (met if loose else sure):
                    met.add(item)
                    if not loose:
                        sure.add(item)
                    todo.append((item, loose, by or (f"a string in {rel} names {file}" if rel else "")))

        def add(reading: Reading, rel: str, loose: bool, by: str) -> None:
            nonlocal why
            texts.append(rel)
            why = why or reading.why
            if not loose:
                wants.update(reading.wants)
                skill.update(reading.skill)
            gives.update(reading.gives)
            go(reading.edges, loose, by)
            go(reading.named, loose, by, rel)
            go(reading.words, True, by, rel)

        go([*first.edges, *configs], False)
        if test_file.endswith(".py"):
            add(self.py_config, "", False, "")
        spare = 60          # files more to look at, for a better reason, once the story runs anyway
        while todo and spare:
            item, loose, by = todo.popleft()
            if item[0] in self.changed:
                return True, by
            add(self.info(*item), item[0], loose, by)
            spare -= bool(why)
            if not todo and skill and any("skills" in t or "sdlc-studio" in t for t in map(self._text_of, texts)):
                go(skill, False)
                skill.clear()
        for rel in texts:
            if named := self._names_document(rel):
                return True, f"a string in {rel or 'the pytest configuration'} names documentation ({named})"
        if missing := sorted(wants - gives - _BUILTIN_FIXTURES):
            why = why or f"a fixture from a plugin that cannot be read ({missing[0]})"
        return False, why

    def story(self, lines: list[str], uncovered: bool, also: set[str]) -> tuple[bool, str, bool]:
        """`(run it, why, the change is known to reach it)` for a story with these executable
        Verify lines. `uncovered` says a criterion has no Verify line; `also` holds test files
        another selection has already reached. `why` is "" where the reach needs no telling: a
        changed test, or a changed file its imports lead to."""
        if self.files is None:
            return True, "git could not list the project's files", False
        if self.everything:
            return True, self.everything, True
        if uncovered:
            return True, "a criterion with no Verify line", False
        if not lines:
            return True, "no executable Verify line", False
        why = ""
        files: list[str] = []
        reads: set[str] = set()
        for line in lines:
            found, plain, problem = self.line_reach(line)
            why = why or problem
            files.extend(found or ())
            reads |= plain
        if reads & self.changed or any(f in also or f in self.changed for f in files):
            return True, "", True
        for test_file in dict.fromkeys(files):
            hit, reason = self.reach(test_file)
            if hit:
                return True, reason, True
            why = why or reason
        return bool(why), why, False

    # -- a CI job's word ---------------------------------------------------------------------
    def pytest_narrowed(self, files: list[str]) -> bool:
        """Whether a pytest configuration over one of `files` leaves tests out of a run."""
        return any(_PY_CONFIG.search(path) and _PY_SELECTS.search(self._runner_section(path, self.text(path) or ""))
                   for folder in {d for f in files for d in _ancestors(f)}
                   for path in self.files if posixpath.dirname(path) == folder)

    def test_named(self, files: list[str], name: str) -> bool:
        """Whether a green run of `files` ran a vitest or jest test whose full title holds `name`.
        Only a test written plainly counts: `it` or `test` with a literal title, under nothing but
        `describe`, in a file with no skip, no condition round its tests and no title of that name
        in a comment, which the runner collects by its defaults. Anything else answers False."""
        if self.js_setup[1] or any(_JS_SELECTS.search(self._config_text(c)) for c in self.js_setup[0]):
            return False
        titles: list[str] = []
        for file in files:
            text = self.text(file)
            if text is None or not re.search(r"\.(test|spec)\.[cm]?[jt]sx?$", file) \
                    or re.search(r"(^|/)(\.[^/]+|dist|cypress|node_modules)/", file) \
                    or _MAY_NOT_RUN_JS.search(text) or (found := _plain_tests(text, name)) is None:
                return False
            titles += found
        return any(name in title for title in titles)


def _plain_tests(text: str, name: str) -> list[str] | None:
    """The full titles of the tests in a script that are written plainly, or None when a condition
    stands round them, `it` is not the runner's own or a comment holds `name`."""
    scanned = js_scan(text)
    if scanned is None or name in scanned[2]:
        return None
    code, strings = scanned[0], {at: value for at, value, composed in scanned[1] if not composed}
    runner = r"\b(?:it|test|describe)\b"
    for names, source in re.findall(r"\bimport\s+([^;'\"]*?)\s*from\s*['\"]([^'\"\n]+)", text):
        if re.search(runner, names) and (source not in ("vitest", "@jest/globals")
                                         or re.search(rf"\bas\s+{runner}", names)):
            return None
    if re.search(rf"\b(?:const|let|var|function|class)\s*[{{\[]?[^=;()\n]*{runner}|{runner}\s*=(?![=>])", code):
        return None
    titles: list[str] = []
    calls, level = _title_calls(code, scanned[1], text)
    quoted = {at: value for at, value, composed in scanned[1] if not composed}
    for kind, modifiers, open_, _, _, at, described in calls:
        quote = re.compile(r"\(\s*['\"`]").match(code, at)
        title = quoted.get(quote.end()) if quote else None
        if kind != "describe" and open_ and not modifiers and title is not None:
            titles.append(" ".join([*(t for t in described if t), title]))
    if re.search(r"\b(?:return|throw|if|else|for|while|switch|try|do|exit)\b|&&|\|\||\?(?!\.)", level):
        return None
    return titles


def dotted_head(expr) -> str:
    """The first name of `a.b.c`."""
    while isinstance(expr, ast.Attribute):
        expr = expr.value
    return expr.id if isinstance(expr, ast.Name) else ""


def _joined(node) -> str:
    """The text two or more literals added together spell, or ""."""
    if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Add):
        left, right = _joined(node.left), _joined(node.right)
        return left and right and left + right
    return node.value if isinstance(node, ast.Constant) and isinstance(node.value, str) else ""


def _dist(name: str) -> str:
    return re.sub(r"[-_.]+", "-", name).lower()


@functools.lru_cache(maxsize=1)
def _distributions() -> dict[str, list[str]]:
    """`{import name: distributions}` of what is installed beside this interpreter."""
    from importlib import metadata  # noqa: PLC0415 - read once, only when a name needs it
    try:
        return dict(metadata.packages_distributions())
    except Exception:  # noqa: BLE001 - a broken installation names nothing
        return {}


def _toml(text: str) -> dict:
    """A TOML file's data; {} where it does not parse or this Python cannot read one."""
    try:
        import tomllib  # noqa: PLC0415 - in the standard library from 3.11
    except ImportError:
        return {}
    try:
        return tomllib.loads(text)
    except tomllib.TOMLDecodeError:
        return {}
