"""What can reach a story: a story is left out of a changed-only verify only when its reach is
known and no changed file is in it.

Run from the repo root:
    python3 -m pytest .claude/skills/sdlc-studio/scripts/tests/test_story_reach.py
"""
from __future__ import annotations

import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import gitutil  # noqa: E402
import loader  # noqa: E402
from lib import story_reach  # noqa: E402

loader.load_script("verify_ac")

CODE = {"pkg/__init__.py": "", "pkg/core.py": "X = 1\n", "pkg/other.py": "Y = 1\n",
        "pkg/front.py": "from pkg import core\n"}
CORE = ("pkg/core.py",)
PY = "pytest tests/test_a.py"
TEST = "def test_a():\n    pass\n"
JS = {"package.json": '{"devDependencies": {"vitest": "^3.0.0"}}', "src/a.ts": "export const a = 1\n",
      "src/b.ts": "export const b = 1\n", "src/mid.ts": "export * from './a'\n"}
VT = 'vitest tests/a.test.ts -t "x"'
IT = "import { it } from 'vitest'\n"
PATHS = '{"compilerOptions": {/* c */ "paths": {"@/*": ["./src/*"],}}}'


class _Reach(unittest.TestCase):
    def project(self, files: dict, links=()) -> Path:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        for rel, body in files.items():
            (root / rel).parent.mkdir(parents=True, exist_ok=True)
            (root / rel).write_text(body or "", encoding="utf-8")
        for link, target in links:
            os.symlink(target, root / link)
        gitutil.git(["init", "-q"], cwd=root)
        gitutil.git(["add", "-A"], cwd=root)
        return root

    def reached(self, files: dict, changed, line: str = PY, links=()) -> bool:
        """Whether the story with Verify line `line` runs after `changed` in a project holding
        `files`: each changed path is deleted when it was there and `files` maps it to None."""
        root = self.project(files, links)
        for rel, body in files.items():
            if body is None:
                (root / rel).unlink()
        return story_reach.Project(root, changed).story([line], False, set())[0]

    def py(self, test: str, changed=CORE, more: dict | None = None) -> bool:
        return self.reached({"tests/test_a.py": test, **CODE, **(more or {})}, changed)

    def js(self, test: str, changed=("src/a.ts",), more: dict | None = None, line: str = VT) -> bool:
        return self.reached({**JS, "tests/a.test.ts": IT + test, **(more or {})}, changed, line)


class ReachTests(_Reach):
    def test_a_change_behind_an_intermediate_module_is_reached(self) -> None:
        self.assertTrue(self.py("from pkg import front\n" + TEST))
        self.assertFalse(self.py("from pkg import other\n" + TEST), "positive control")
        self.assertTrue(self.js("import '../src/mid'\n"))
        self.assertFalse(self.js("import '../src/b'\n"), "positive control")

    def test_a_conftest_reaches_every_test_beneath_it(self) -> None:
        test = {"tests/unit/test_a.py": TEST, **CODE}
        line = "pytest tests/unit/test_a.py"
        for conftest in ("conftest.py", "tests/conftest.py", "tests/unit/conftest.py"):
            with self.subTest(conftest=conftest):
                self.assertTrue(self.reached({**test, conftest: ""}, [conftest], line))
                self.assertTrue(self.reached({**test, conftest: "from pkg import front\n"},
                                             CORE, line), "what it imports")
                self.assertTrue(self.reached({**test, conftest: None}, [conftest], line),
                                "a deleted conftest")
        self.assertFalse(self.reached({**test, "other/conftest.py": ""}, ["other/conftest.py"],
                                      line), "a conftest beside it reaches nothing")

    def test_each_python_way_to_a_module_is_followed(self) -> None:
        for name, test in {
                "alias": "import pkg.core as c\n",
                "patch target": "from unittest import mock\nP = mock.patch('pkg.core.X')\n",
                "literal import": "import importlib\nimportlib.import_module('pkg.core')\n",
                "plugin": "pytest_plugins = ['pkg.front']\n",
                "src layout": "import sys\nfrom pathlib import Path\n"
                              "sys.path.insert(0, str(Path(__file__).parent))\nimport core\n",
        }.items():
            with self.subTest(name):
                self.assertTrue(self.py(test + TEST))
        self.assertTrue(self.py("from pkg import X\n", more={"pkg/__init__.py":
                                                          "from .core import X\n"}))
        self.assertTrue(self.py("from pkg import *\n", more={"pkg/__init__.py":
                                                           "__all__ = ['core']\n"}))
        self.assertTrue(self.py("import fancy\n", ["fancy.py"], {"fancy.py": ""}),
                        "a new file shadowing a third party")
        self.assertTrue(self.reached({"tests/test_a.py": "from linked import mod\n",
                                      "real/mod.py": ""}, ["real/mod.py"],
                                     links=[("linked", "real")]))

    def test_a_python_reach_that_cannot_be_known_runs(self) -> None:
        for name, test in {
                "subprocess": "import subprocess\n",
                "computed import": "import importlib\nimportlib.import_module('pkg.' + 'core')\n",
                "passed-on import": "import importlib\nload = importlib.import_module\n",
                "exec": "exec('import pkg.core')\n",
                "file path": "from pathlib import Path\nHERE = Path(__file__).parent\n",
                "folder listing": "from os import listdir\nlistdir('.')\n",
                "glob": "from pathlib import Path\nlist(Path('.').rglob('*'))\n",
                "relative import of nothing": "from .gone import x\n",
                "generated module": "from pkg import core_pb2\n",
                "syntax error": "def (:\n",
        }.items():
            with self.subTest(name):
                self.assertTrue(self.py(test, ["docs/x.md"]))
        self.assertFalse(self.py("import json, re, ast\nfrom pkg import other\n"
                                 "from importlib.metadata import version\n"
                                 "ast.walk(ast.parse(''))\nre.compile('y')\n", ["docs/x.md"]),
                         "positive control")
        for name, config in {"setup.py": "setup(package_dir={'mypkg': 'lib'})\n",
                             "pyproject.toml": '[tool.setuptools.package-dir]\nmypkg = "lib"\n',
                             "pytest.ini": "[pytest]\naddopts = --doctest-modules\n"}.items():
            with self.subTest(name):
                self.assertTrue(self.py(TEST, ["docs/x.md"], {name: config}))
        self.assertFalse(self.py(TEST, ["docs/x.md"], {"pyproject.toml":
                         '[tool.setuptools.package-dir]\n"" = "src"\n'}), "a src layout")

    def test_a_file_of_neither_kind_reaches_every_story(self) -> None:
        for changed in ("pytest.ini", "pytest.toml", "sub/pyproject.toml", "requirements/base.txt",
                        "dev-requirements.txt", "requirements.in", "constraints.txt", "pdm.lock",
                        "pylock.toml", "environment.yml", ".tool-versions", "svelte.config.js",
                        "package.json", "vite.config.ts", "tsconfig.base.json", ".env.test",
                        "vitest.setup.ts", ".babelrc.js", "__mocks__/x.js", "setup.py", "data/rules.txt",
                        "noxfile.py", "sitecustomize.py", "tests/__snapshots__/a.test.ts.snap",
                        "tests/cassettes/t.yaml", "proto/foo.proto", "src/lib.rs", "Makefile",
                        ".github/workflows/ci.yml", "web/x.css", "changes/note.md", "src/prompt.md",
                        "docs/logo.png", "sdlc-studio/.config.yaml", "odd \"name.py\"", "json.py"):
            with self.subTest(changed=changed):
                self.assertTrue(self.py(TEST, [changed]))
        for changed in ("README.md", "docs/a/b.rst", "doc/c.adoc", "sdlc-studio/stories/US1.md"):
            with self.subTest(control=changed):
                self.assertFalse(self.py(TEST, [changed]))
        used = {"main.py": "import pkg.core\n"}
        self.assertFalse(self.py(TEST, more=used), "a module something else imports")
        self.assertTrue(self.py(TEST, ["pages/report.py"], used), "one that nothing does")
        self.assertTrue(self.py(TEST, ["pages/report.py"], {**used, "pages/report.py": None}))
        self.assertFalse(self.py(TEST, ["tests/test_b.py"], used), "another test")
        self.assertTrue(self.reached({"tests/test_a.py": TEST, "real.py": ""}, ["link.py"],
                                     links=[("link.py", "real.py")]), "a link")
        self.assertTrue(self.reached({"tests/test_a.py": TEST, "sub.py/x.py": ""}, ["sub.py"]),
                        "a folder that changed whole")

    def test_a_document_reaches_a_test_that_names_one(self) -> None:
        for test in ("open('README.md')\n", "open('other.md')\n", "load('docs')\n",
                     "load(f'{n}.md')\n", "load('docs/' + n)\n", "load('readme')\n",
                     "load('sdlc-studio/x.json')\n"):
            with self.subTest(test=test):
                self.assertTrue(self.py(test, ["README.md"]))
                self.assertTrue(self.js(test.replace("(f'{n}", "('a").replace("#", "//"), ["README.md"]))
        self.assertTrue(self.py("from pkg import front\n", ["README.md"],
                                {"pkg/core.py": "open('README.md')\n"}), "behind an import")
        self.assertTrue(self.js("import t from '../README.md?raw'\n", ["README.md"], {"README.md": "x"}))
        for test in ("load('https://x.io/docs/README.md')\n", "'See docs/x.md.'\n", "load('notes')\n"):
            with self.subTest(control=test):
                self.assertFalse(self.py(test, ["README.md"]))

    def test_what_the_configuration_loads_is_followed(self) -> None:
        for name, files in {"addopts": {"pytest.ini": "[pytest]\naddopts = -p pkg.front\n"},
                            "joined": {"setup.cfg": "[tool:pytest]\naddopts = -ppkg.front\n"},
                            "toml": {"pyproject.toml": '[tool.pytest.ini_options]\naddopts = "-p pkg.front"\n'},
                            "file": {"tox.ini": "[pytest]\naddopts = pkg/front.py\n"},
                            "entry point": {"plug.py": "from pkg import core\n", "pyproject.toml":
                                            '[project.entry-points.pytest11]\nx = "plug"\n'}}.items():
            with self.subTest(name):
                self.assertTrue(self.py(TEST, more=files))
        script = '[project.scripts]\nshop = "pkg.front:main"\n[tool.pytest.ini_options]\npythonpath = "./pkg"\n'
        self.assertFalse(self.py(TEST, more={"pyproject.toml": script}), "a command is not a plugin")

    def test_a_source_file_named_in_a_string_is_followed(self) -> None:
        files = {"plug/calc_v2.py": "from pkg import core\n", "plug/kept.py": "",
                 "main.py": "import plug.calc_v2, plug.kept\n", "conf.yaml": "use: plug.calc_v2\n",
                 "more.json": '["conf.yaml"]'}
        for name, test in {
                "basename": "load('calc_v2.py')\n", "path": "load('plug/calc_v2.py')\n",
                "path up": "load('../plug/calc_v2.py')\n", "no extension": "load('plug/calc_v2')\n",
                "bytes": "load(b'plug/calc_v2.py')\n", "module": "load('plug.calc_v2')\n",
                "undotted module": "load('calc_v2')\n", "attribute": "load('plug.calc_v2:run')\n",
                "list": "load('kept,calc_v2')\n", "written import": "load('import calc_v2')\n",
                "f-string": "load(f'plug/calc_{n}.py')\n", "plus": "load('calc_' + n + '.py')\n",
                "suffix": "load(n + '_v2.py')\n", "percent": "load('calc_%s.py' % n)\n",
                "format": "load('plug/{}.py'.format(n))\n", "extension kept": "EXT = '.py'\n",
                "composed module": "load('plug.' + n)\n", "module prefix": "load(f'calc_{n}')\n",
                "folder": "load('plug/')\n", "bare folder": "load(Path('plug'))\n",
                "here": "load(Path('.') / n)\n", "up": "load('../' + n)\n",
                "through data": "load('conf.yaml')\n", "through two": "load('more.json')\n",
        }.items():
            with self.subTest(name):
                self.assertTrue(self.py(test, more=files))
        for name, test in {
                "another file": "load('plug/kept.py')\n", "a docstring": "'plug/calc_v2.py'\n",
                "a logger": "import logging\nlogging.getLogger('calc_v2')\n",
                "a version": "from importlib import metadata\nmetadata.version('calc_v2')\n",
                "a comparison": "assert n == 'calc_v2' or n in ('calc_v2',)\n",
                "an index": "n['calc_v2']\n", "a program name": "Parser(prog='calc_v2')\n",
                "exports": "__all__ = ['calc_v2']\n",
        }.items():
            with self.subTest(control=name):
                self.assertFalse(self.py(test, more=files))
        script = {"lib/calc_v2.ts": "import '../src/a'\n", "lib/kept.ts": "", "use.json": '["lib/calc_v2.ts"]',
                  "src/main.ts": "import '../lib/calc_v2'\nimport '../lib/kept'\nimport './b'\n"}
        for name, test in {
                "path": "load('lib/calc_v2.ts')\n", "no extension": "load('../lib/calc_v2')\n",
                "template": "load(`lib/calc_${n}.ts`)\n", "plus": "load('calc_' + n + '.ts')\n",
                "plus over lines": "load(dir +\n  'calc_v2.ts')\n",
                "join": "load(['calc', 'v2.ts'].join('_'))\n", "folder": "load('../lib')\n",
                "glob": "load('lib/*.ts')\n", "through data": "load('use.json')\n",
                "in a page": "const p = <p>it's</p>; load('lib/calc_v2.ts')\n",
        }.items():
            with self.subTest(script=name):
                self.assertTrue(self.js(test, more=script))
        for name, test in {"another": "load('lib/kept.ts')\n", "a comment": "// see lib/calc_v2.ts\n",
                           "an address": "load('https://x.io/lib/calc_v2.ts')\n"}.items():
            with self.subTest(control=name):
                self.assertFalse(self.js(test, more=script))

    def test_an_alias_given_as_a_literal_path_is_followed(self) -> None:
        def config(alias: str) -> dict:
            return {"web/vite.config.ts": f"export default {{resolve: {{alias: {alias}}}}}\n",
                    "web/lib/x.ts": "export * from '../../src/a'\n", "web/lib/y.ts": "",
                    "web/other/x.ts": ""}

        def reached(alias: str, spec: str = "@/x", changed: str = "src/a.ts",
                    more: dict | None = None) -> bool:
            return self.js(f"import '{spec}'\n", [changed], {**config(alias), **(more or {})})

        for form in ("path.resolve(__dirname, './lib')", "path.join(__dirname, 'lib',)",
                     "resolve(__dirname, './lib')",
                     "fileURLToPath(new URL('./lib', import.meta.url))",
                     "new URL('./lib', import.meta.url).pathname"):
            for alias in (f"{{'@': {form}}}", f"[{{ find: '@', replacement: {form} }}]"):
                with self.subTest(alias=alias):
                    self.assertTrue(reached(alias), "followed, and on through what it imports")
                    self.assertFalse(reached(alias, "@/y"), "positive control")
                    self.assertFalse(reached(alias, "@/y", "web/other/x.ts", {"main.ts": "import './web/other/x'\n"}))
        lib = "resolve(__dirname, 'lib')"
        two = f"[{{find: '@', replacement: {lib}}}, {{find: '@', replacement: resolve(__dirname, 'other')}}]"
        self.assertTrue(reached(two, changed="web/other/x.ts"), "every matching key")
        paths = {"tsconfig.json": '{"compilerOptions": {"paths": {"@/*": ["./src/*"]}}}'}
        self.assertTrue(reached(f"{{'@': {lib}}}", "@/a", "src/a.ts",
                                {**paths, "web/lib/a.ts": ""}), "a tsconfig path is added")
        scoped = {"package.json": '{"dependencies": {"@scope/pkg": "^1.0.0"}}'}
        self.assertFalse(reached(f"{{'@': {lib}}}", "@scope/pkg", "docs/x.md", scoped),
                         "@ is not a prefix of a scoped package")
        for name, alias in {
                "computed value": "{'@': root}",
                "another call": "{'@': path.resolve(process.env.X, 'lib')}",
                "plain string": "{'@': '/lib'}",
                "spread": f"{{...more, '@': {lib}}}",
                "computed key": f"{{[key]: {lib}}}",
                "regex find": f"[{{find: /^@/, replacement: {lib}}}]",
                "custom resolver": f"[{{find: '@', replacement: {lib}, customResolver: r}}]",
                "nothing there": "{'@': resolve(__dirname, 'gone')}",
        }.items():
            with self.subTest(name):
                self.assertTrue(reached(alias, "@/y", "docs/x.md"))

    def test_each_script_way_to_a_module_is_followed(self) -> None:
        for name, test in {
                "a comment before the specifier": "import x from /* c */ '../src/a'\n",
                "a type beside it": "await vi.importActual<typeof import('../src/a')>('../src/a')\n",
                "dynamic literal, .js for .ts": "await import('../src/a.js')\n",
                "require": "require('../src/a')\n",
                "mock": "vi.mock('../src/a')\n",
                "namespace export": "export * as ns from '../src/a'\n",
                "multi line": "import {\n  a,\n} from '../src/a'\n",
        }.items():
            with self.subTest(name):
                self.assertTrue(self.js(test))
        self.assertTrue(self.js("import '@/a'\n", more={"tsconfig.json": PATHS}))
        self.assertFalse(self.js("import '@/b'\n", more={"tsconfig.json": PATHS}), "control")
        self.assertTrue(self.js("import '../src/r.$id'\n", ["src/r.$id.ts"],
                                {"src/r.$id.ts": ""}))
        for name, files in {
                "setup file": {"vite.config.ts": "export default {test: {setupFiles: "
                               "['./test/setup.ts']}}\n", "test/setup.ts": "import '../src/a'\n"},
                "imported config": {"vite.config.ts": "import s from './cfg/base'\n",
                                    "cfg/base.ts": "export default {setupFiles: './cfg/s'}\n",
                                    "cfg/s.ts": "import '../src/a'\n"},
                "jest section": {"package.json": '{"jest": {"setupFiles": '
                                 '["<rootDir>/test/s.js"]}}', "test/s.js": "require('../src/a')\n"},
                "jest json": {"jest.config.json": '{"setupFiles": ["<rootDir>/test/s.js"]}',
                              "test/s.js": "require('../src/a')\n"},
        }.items():
            with self.subTest(name):
                self.assertTrue(self.js("\n", more=files))

    def test_a_script_reach_that_cannot_be_known_runs(self) -> None:
        for name, test in {
                "computed import": "await import(`../src/${n}`)\n",
                "computed require": "require(n)\n",
                "import.meta": "new URL('./w', import.meta.url)\n",
                "child process": "import { execSync } from 'node:child_process'\n",
                "folder listing": "fs.readdirSync('x')\n",
                "package import": "import '#a'\n",
                "not a dependency": "import 'virtual:x'\n",
                "nothing there": "import '../dist/a'\n",
        }.items():
            with self.subTest(name):
                self.assertTrue(self.js(test, ["docs/x.md"]))
        self.assertFalse(self.js("import path from 'node:path'\nimport { it } from 'vitest'\n",
                                 ["docs/x.md"]), "positive control")
        for name, files in {
                "alias of a dependency": {"vite.config.ts": "export default {resolve: {alias: "
                                          "{vitest: './src/a'}}}\n"},
                "computed alias": {"vite.config.ts": "export default {resolve: {alias}}\n"},
                "computed setup": {"vite.config.ts": "export default {setupFiles: f}\n"},
                "name mapper": {"jest.config.js": "module.exports = {moduleNameMapper: {}}\n"},
        }.items():
            with self.subTest(name):
                self.assertTrue(self.js("import 'vitest'\n", ["docs/x.md"], files))
        self.assertTrue(self.js("import 'shared'\n", ["docs/x.md"], {
            "packages/shared/package.json": '{"name": "shared"}',
            "package.json": '{"dependencies": {"shared": "^1.0.0"}}'}), "a workspace package")
        self.assertTrue(self.js("import '../src/dir'\n", ["docs/x.md"],
                                {"src/dir/package.json": '{"main": "../a.ts"}'}))

    def test_a_runner_filter_selects_every_file_it_matches(self) -> None:
        other = {"lib/a.test.ts": "import '../src/a'\n"}
        self.assertTrue(self.js("\n", more=other, line='vitest a.test.ts -t "x"'))
        self.assertFalse(self.js("\n", more=other), "the whole path selects one file")
        self.assertFalse(self.js("\n", line='jest tests/a.test.ts$ -t "x"'))

    def test_only_a_line_naming_its_test_files_is_known(self) -> None:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        for rel in ("tests/test_a.py", "tests/a.test.ts"):
            (root / rel).parent.mkdir(exist_ok=True)
            (root / rel).write_text("", encoding="utf-8")
        gitutil.git(["init", "-q"], cwd=root)
        for line in ("pytest tests/test_a.py::T::t", "pytest -q -x --tb=short tests/test_a.py",
                     "pytest -k 'a or b' -m slow --maxfail 1 -rfE --no-header tests/test_a.py"):
            with self.subTest(line=line):
                self.assertEqual(story_reach.verifier_test_files(line, root), ["tests/test_a.py"])
        for line in (VT, 'vitest ./tests/a.test.ts --run --reporter verbose -t "x"',
                     'shell npx --no-install vitest run tests/a.test.ts -t "x"',
                     'jest tests/a.test.ts --testNamePattern=x'):
            with self.subTest(line=line):
                self.assertEqual(story_reach.verifier_test_files(line, root), ["tests/a.test.ts"])
        for line in ("pytest", "pytest tests", "pytest -c x.ini tests/test_a.py",
                     "pytest -p plug tests/test_a.py", "pytest --rootdir=. tests/test_a.py",
                     "pytest -o a=b tests/test_a.py", "pytest --cov=x tests/test_a.py",
                     "pytest tests/test_a.py && true", "pytest tests/gone.py",
                     "vitest tests/a.test.ts", "jest x", 'vitest -t "x"',
                     'vitest tests/a.test.ts -t "x" --config c.ts',
                     'vitest tests/a.test.ts --root app -t "x"',
                     'vitest nothing.test.ts -t "x"', 'vitest tests/a.test.ts:3 -t "x"',
                     'shell cd app && npx vitest run tests/a.test.ts -t "x"',
                     'shell npx vitest run tests/a.test.ts -t "x" | cat',
                     "shell pytest tests/test_a.py", "go ./... -run X", "grep x f"):
            with self.subTest(line=line):
                self.assertIsNone(story_reach.verifier_test_files(line, root))



SHOP = {"pyproject.toml": '[project]\nname = "shop"\ndependencies = ["requests>=2", "PyYAML"]\n'
                          '[project.scripts]\nshop = "shop.cli:main"\n'
                          '[dependency-groups]\ndev = ["pytest"]\n'
                          '[tool.pytest.ini_options]\npythonpath = ["src"]\ntestpaths = ["tests"]\n',
        "src/shop/__init__.py": 'import logging\nfrom importlib.metadata import version\n'
                                '__version__ = version("shop")\nlog = logging.getLogger("shop")\n',
        "src/shop/cart.py": "import requests, yaml\nfrom shop.money import add\n",
        "src/shop/money.py": "import decimal\n", "src/shop/user.py": "X = 1\n",
        "src/shop/mail.py": "from . import user\n",
        "src/shop/cli.py": "from argparse import ArgumentParser\nfrom shop import cart, mail\n"
                           "P = ArgumentParser(prog='shop')\n",
        "tests/conftest.py": "import pytest\n\n@pytest.fixture\ndef basket():\n    return []\n"}
SHOP_TESTS = {"cart": "from shop.cart import add\n\ndef test_a(basket, tmp_path, mocker):\n    pass\n",
              "money": "import pytest\nfrom shop import money\n\n@pytest.mark.parametrize('a,b', [(1, 2)])\n"
                       "def test_a(a, b):\n    pass\n",
              "user": "from unittest.mock import patch\n\n@patch('shop.user.X')\ndef test_a(x):\n    pass\n",
              "mail": "from shop import mail\n\nclass TestMail:\n    def test_a(self, monkeypatch):\n        pass\n"}
WEB = {"package.json": '{"name": "web", "devDependencies": {"vitest": "^3.0.0", "react": "^19.0.0"}}',
       "src/lib/money.ts": "export const add = 1\n", "src/lib/user.ts": "export const u = 1\n",
       "src/cart.ts": "import { add } from './lib/money'\n", "src/mail.ts": "import { u } from './lib/user'\n",
       "src/main.ts": "import './cart'\nimport './mail'\nimport './lib/user'\n",
       "vitest.config.ts": "import { defineConfig } from 'vitest/config'\nexport default defineConfig({\n"
                           "  test: { environment: 'jsdom', coverage: { include: ['src/main.ts'] } },\n"
                           "  build: { lib: { entry: 'src/main.ts' } },\n})\n"}
ALIAS = {"vitest.config.ts": "import path from 'node:path'\nexport default { resolve: { alias: "
                             "{ '@': path.resolve(__dirname, './src') } } }\n"}
SKILL = ".claude/skills/sdlc-studio/scripts/"


def _web_tests(spec: str, at: str = "tests/{}.test.ts") -> dict:
    return {at.format(n.rsplit("/", 1)[-1]): f"import {{ it }} from 'vitest'\nimport '{spec}{n}'\nit('x', () => {{}})\n"
            for n in ("cart", "mail", "lib/money", "lib/user")}


class OrdinaryProjectTests(_Reach):
    """What an ordinary project saves, pinned beside what it must not miss."""

    def left_out(self, files: dict, changed: str, line: str) -> list[str]:
        """The tests whose stories a change to `changed` leaves out."""
        root = self.project(files)
        project = story_reach.Project(root, [changed])
        tests = sorted(f for f in files if story_reach._TEST_FILE.search(f) and "conftest" not in f
                       and not f.startswith(".claude"))
        out = {t: project.story([line.format(t)], False, set()) for t in tests}
        self.reasons = {t: why for t, (_, why, _) in out.items() if why}
        return [t for t, (runs, _, _) in out.items() if not runs]

    def test_an_ordinary_python_project_leaves_out_what_a_change_cannot_reach(self) -> None:
        def tests(at: str) -> dict:
            return {at.format(n): body for n, body in SHOP_TESTS.items()}
        installed = {SKILL + "config.py": "import subprocess\n", SKILL + "gate.py": "import config\n",
                     SKILL + "tests/test_gate.py": "import gate\n"}
        named = {"src/shop/config.py": "RATE = 1\n", "src/shop/user.py": "from shop.config import RATE\n"}
        flat = {"config.py": "R = 1\n", "cart.py": "from config import R\n", "user.py": "",
                "requirements.txt": "pytest\n", "tests/test_cart.py": "import cart\n",
                "tests/test_user.py": "import user\n"}
        for name, files, changed, out in (
                ("src layout", {**SHOP, **tests("tests/test_{}.py")}, "src/shop/money.py", 2),
                ("src layout, a leaf", {**SHOP, **tests("tests/test_{}.py")}, "src/shop/cart.py", 3),
                ("src layout, a document", {**SHOP, **tests("tests/test_{}.py")}, "docs/guide.md", 4),
                ("tests beside the code", {**SHOP, **tests("src/shop/tests/test_{}.py")}, "src/shop/cart.py", 3),
                ("the skill installed", {**SHOP, **named, **installed, **tests("tests/test_{}.py")},
                 "src/shop/config.py", 2),
                ("flat, the skill installed", {**flat, **installed}, "config.py", 1),
                ("the skill installed, a document", {**flat, **installed}, "README.md", 2)):
            with self.subTest(name):
                left = self.left_out(files, changed, "pytest {}")
                self.assertEqual(len(left), out, (left, self.reasons))

    def test_an_ordinary_script_project_leaves_out_what_a_change_cannot_reach(self) -> None:
        for name, files, changed, out in (
                ("tests folder", {**WEB, **_web_tests("../src/")}, "src/lib/money.ts", 2),
                ("beside the code", {**WEB, **_web_tests("./", "src/{}.test.ts"),
                                     "src/money.test.ts": "import './lib/money'\n"}, "src/cart.ts", 3),
                ("runner alias", {**WEB, **ALIAS, **_web_tests("@/")}, "src/cart.ts", 3),
                ("tsconfig paths", {**WEB, "tsconfig.json": PATHS, **_web_tests("@/")}, "src/lib/user.ts", 2),
                ("a document", {**WEB, **_web_tests("../src/")}, "docs/guide.md", 4)):
            with self.subTest(name):
                left = self.left_out(files, changed, 'vitest {} -t "x"')
                self.assertEqual(len(left), out, (left, self.reasons))

    def test_every_miss_a_review_drove_now_runs(self) -> None:
        core = "from pkg import core\n"
        dep = {"requirements.txt": "flask\nstreamlit\napprovaltests\nvcrpy\npytest-django\n"}
        rows = {
            # Each file a project holds, the change, and the test.
            "Flask from_pyfile": ("def t(app):\n    app.config.from_pyfile('conf/prod.py')\n",
                                  {**dep, "conf/prod.py": core, "run.py": "import conf.prod\n"}, CORE),
            "Streamlit AppTest": ("from streamlit.testing.v1 import AppTest\n", {**dep, "app.py": core}, CORE),
            "templates": ("import jinja2\n", dep, ("pkg/templates/_menu.html",)),
            "data behind data": ("open('one.json')\n", {"one.json": "two.json"}, ("three.json",)),
            "approved file": (TEST, dep, ("tests/test_a.test_r.approved.txt",)),
            "cassette": (TEST, dep, ("tests/cassettes/test_get.yaml",)),
            "a file named by the test": ("import pytest\n@pytest.fixture\ndef f(request):\n    return "
                                         "request.path.with_name(request.node.name)\ndef test_a(f):\n    pass\n",
                                         {"main.py": "import pkg.core\n"}, CORE),
            "Django settings with no dot": ("def test_a(client):\n    pass\n",
                                            {"pytest.ini": "[pytest]\nDJANGO_SETTINGS_MODULE = settings\n",
                                             "settings.py": "X = 'web'\n", "web.py": core}, CORE),
            "annotated plugins": (TEST, {"tests/conftest.py": "pytest_plugins: list[str] = ['shared_fx']\n",
                                         "shared_fx.py": core}, CORE),
            "added plugins": (TEST, {"tests/conftest.py": "pytest_plugins = []\npytest_plugins += ['shared_fx']\n",
                                     "shared_fx.py": core}, CORE),
            "a file git ignores": ("import settings_local\n", {".gitignore": "settings_local.py\n",
                                   "settings_local.py": core, "main.py": "import pkg.core\n"}, CORE),
            "one that a project name hides": ("import conf\n", {".gitignore": "/conf.py\n", "conf.py": core,
                                              "pkg/conf.py": "", "main.py": "import pkg.core\n"}, CORE),
            "loadTestsFromName": ("import unittest\nunittest.defaultTestLoader.loadTestsFromName('config')\n",
                                  {"config.py": core}, CORE),
            "a generated module": ("import foo_pb2\n", {"main.py": "import pkg.core\n"}, CORE),
            "an app named with no dot": ("import uvicorn\nuvicorn.Config('main:app').load()\n",
                                         {"requirements.txt": "uvicorn\n", "other.py": "import pkg.core\n",
                                          "main.py": "import pkgutil\n"}, CORE),
            "an entry point": ("X = 'main'\n", {"other.py": "import pkg.core\n", "main.py": "import glob\n"}, CORE),
        }
        for name, (test, files, changed) in rows.items():
            with self.subTest(name):
                self.assertTrue(self.py(test, changed, files))
        scripts = {
            "a snapshot": ("\n", {}, ("tests/__snapshots__/a.test.ts.snap",)),
            "esbuild": ("import { build } from 'esbuild'\nbuild({ entryPoints: ['src/mid.ts'] })\n",
                        {"package.json": '{"devDependencies": {"vitest": "1", "esbuild": "1"}}'}, ("src/a.ts",)),
            "a computed importActual": ("const mod = '../src/mid'\nawait vi.importActual(mod)\n", {}, ("src/a.ts",)),
            "rules behind rules": ("import r from '../rules/app.json'\n",
                                   {"rules/app.json": '{"extends": "./base.json"}'}, ("shared/limits.json",)),
            "what postcss imports": ("\n", {"postcss.config.js": "import c from './css/mid.js'\nexport default c\n",
                                            "css/mid.js": "export * from '../src/a'\n"}, ("src/a.ts",)),
            "a postcss plugin by path": ("\n", {".postcssrc.json": '{"plugins": {"./css/mid.js": {}}}',
                                                "css/mid.js": "import '../src/a'\n"}, ("src/a.ts",)),
            "a postcss plugin by a computed path": ("\n", {"postcss.config.cjs": "const n = './css/' + p\nmodule.exports"
                                                                                 " = { plugins: [require(n)] }\n"}, ("src/a.ts",)),
        }
        for name, (test, files, changed) in scripts.items():
            with self.subTest(name):
                self.assertTrue(self.js(test, changed, files))
        # A folder a style configuration only scans, and a word that is no module, still save.
        scans = {"tailwind.config.ts": "export default { content: ['./src/**/*.ts'] }\n",
                 "postcss.config.js": "export default { plugins: { tailwindcss: {} } }\n"}
        self.assertFalse(self.js("\n", ("src/a.ts",), scans))
        self.assertFalse(self.py("X = 'main'\n", CORE, {"other.py": "import pkg.core\n", "main.py": "Y = 1\n"}))

    def test_a_script_that_cannot_be_told_apart_is_searched_for_imports_twice(self) -> None:
        body = "import { a } from './a'\nconst n = (a + 2) / 2\n" + "".join(f"use('./w{i}')\n" for i in range(50))
        root = self.project({**JS, "src/big.ts": body})
        real, calls = story_reach._JS_SPECIFIER, []

        class Counting:
            def finditer(self, text):
                calls.append(1)
                return real.finditer(text)

        project = story_reach.Project(root, ["src/a.ts"])
        self.assertEqual(project.js_setup[0], [])
        with mock.patch.object(story_reach, "_JS_SPECIFIER", Counting()):
            reading = project.info("src/big.ts")
        self.assertIn("src/a.ts", reading.edges)
        self.assertLessEqual(len(calls), 2, "once for its imports and once for the words that are not")

    def test_every_loader_is_followed_and_unknown_with_a_computed_name(self) -> None:
        used = {"main.ts": "import './src/mid'\nimport './src/b'\n"}
        calls = [f"vi.{n}" for n in (*story_reach._JS_LOADERS, *story_reach._JS_MOCKS)]
        for call in (*calls, *(c.replace("vi.", "jest.") for c in calls), "import", "require", "require.resolve"):
            for generic in ("", "<typeof import('../src/b')>") if "." in call and "require." not in call else ("",):
                with self.subTest(call=call, generic=generic):
                    self.assertTrue(self.js(f"{call}{generic}('../src/mid')\n", more=used))
                    self.assertFalse(self.js(f"{call}{generic}('../src/b')\n", more=used), "control")
                    self.assertTrue(self.js(f"{call}{generic}(name)\n", ["docs/x.md"]))
                    self.assertTrue(self.js(f"{call}{generic}('../src/' + name)\n", ["docs/x.md"]))
        for call in ("vi.mock(import('../src/mid'))\n", "vi.mock(import(name))\n", "const v = vi\nv.mock(name)\n",
                     "const { importActual } = vi\n", "const load = require\n", "vi['mock'](name)\n",
                     "import { vi as v } from 'vitest'\n"):
            with self.subTest(call=call):
                self.assertTrue(self.js(call))

    def test_an_import_is_known_only_when_it_is_declared(self) -> None:
        for name, files in {
                "requirements": {"requirements/dev.txt": "-r base.txt\nPillow==10 ; python_version > '3'\n"},
                "input": {"requirements.in": "pillow\n"}, "setup.cfg": {"setup.cfg":
                    "[options]\ninstall_requires =\n    pillow>=1\n"},
                "setup.py": {"setup.py": "setup(install_requires=['pillow'])\n"},
                "Pipfile": {"Pipfile": '[packages]\npillow = "*"\n'},
                "conda": {"environment.yml": "dependencies:\n  - pillow=10\n"},
                "extras": {"pyproject.toml": '[project.optional-dependencies]\nimg = ["pillow[x]>1"]\n'},
                "poetry": {"pyproject.toml": '[tool.poetry.dependencies]\npillow = {version = "1"}\n'}}.items():
            with self.subTest(name):
                if ".toml" in str(files) or "Pipfile" in files:
                    self.addCleanup(lambda: None) if sys.version_info >= (3, 11) else self.skipTest("no tomllib")
                self.assertFalse(self.py("import PIL\n", ["docs/x.md"], files))
                self.assertTrue(self.py("import nowhere\n", ["docs/x.md"], files))
        for name, files in {
                "nothing declared": {}, "its own name": {"pyproject.toml": '[project]\nname = "pillow"\n'},
                "a folder": {"requirements.txt": "pillow @ file:///x\n-e ./pillow\n./pillow\n"},
                "a workspace": {"pyproject.toml": '[project]\ndependencies = ["pillow"]\n'
                                                  '[tool.uv.sources]\npillow = {workspace = true}\n'},
                "a poetry folder": {"pyproject.toml": '[tool.poetry.dependencies]\npillow = {path = "x"}\n'}}.items():
            with self.subTest(undeclared=name):
                self.assertTrue(self.py("import PIL\n", ["docs/x.md"], files))
        cloud = {"requirements.txt": "google-cloud-storage\n"}
        self.assertFalse(self.py("from google.cloud import storage\n", ["docs/x.md"], cloud))
        with mock.patch.object(story_reach, "_distributions", lambda: {"odd": ["Google.Cloud_Storage"]}):
            self.assertFalse(self.py("import odd\n", ["docs/x.md"], cloud), "an installed one's own name")

    def test_a_fixture_no_file_here_defines_is_unknown(self) -> None:
        def test(args: str, before: str = "") -> str:
            return f"import pytest\nfrom unittest import mock\n{before}\ndef test_a({args}):\n    pass\n"
        docs = ["docs/x.md"]
        known = {
            "builtins": test("tmp_path, capsys, mocker"), "parameters": test("a, b", "@pytest.mark.parametrize('a, b', X)"),
            "a list": test("a, b", "@pytest.mark.parametrize(['a', 'b'], X)"),
            "a mock": test("m", "@mock.patch('u.y')"), "an object": test("m", "@mock.patch.object(X, 'y')"),
            "a default": test("a=1"), "own": test("f", "@pytest.fixture\ndef f():\n    pass\n"),
            "named": test("g", "@pytest.fixture(name='g')\ndef f():\n    pass\n"),
            "request": test("f", "@pytest.fixture\ndef f(request):\n    request.addfinalizer(request.param)\n"
                            "    request.config.getoption('u')\n    request.getfixturevalue('tmp_path')\n"),
            "a method": "class TestA:\n    def test_a(self, tmp_path):\n        pass\n",
            "a case": "import unittest\nclass A(unittest.TestCase):\n    def test_a(self, x):\n        pass\n"}
        for name, body in known.items():
            with self.subTest(name):
                self.assertFalse(self.py(body, docs))
        self.assertFalse(self.py(test("shared"), docs, {"conftest.py": "import pytest\n@pytest.fixture\ndef shared():\n    pass\n"}))
        unknown = {
            "a plugin's": test("client"), "asked of a fixture": test("f", "@pytest.fixture\ndef f(live_server):\n    pass\n"),
            "by mark": test("", "@pytest.mark.usefixtures('db')"), "by value": test("request", "").replace(
                "pass", "request.getfixturevalue('db')"), "by a name": test("request", "").replace(
                "pass", "request.getfixturevalue(n)"), "past the mock": test("m, db", "@mock.patch('u.y')"),
            "a mock with its own": test("m", "@mock.patch('u.y', 1)"),
            "the request itself": test("request").replace("pass", "load(request.node.name)"),
            "a method": "class TestA:\n    def test_a(self, db):\n        pass\n"}
        for name, body in unknown.items():
            with self.subTest(name):
                self.assertTrue(self.py(body, docs))
        self.assertTrue(self.py(TEST, docs, {"pytest.ini": "[pytest]\nusefixtures = db\n"}))
        self.assertTrue(self.py(TEST, docs, {"pytest.ini": "[pytest]\npython_functions = check_*\n"}))

    def test_a_library_that_loads_by_its_own_rule_is_unknown(self) -> None:
        docs = ["docs/x.md"]
        for module in story_reach._OPAQUE_MODULES:
            with self.subTest(module=module):
                declared = {"requirements.txt": module.split(".")[0] + "\n"}
                self.assertTrue(self.py(f"import {module}\n", docs, declared))
                self.assertTrue(self.py("from pkg import front\n", docs, {
                    **declared, "pkg/core.py": f"from {module} import x\n"}), "behind an import")
        for package in ("next/link", "nuxt", "@remix-run/node", "@sveltejs/kit", "astro", "gatsby", "esbuild",
                        "vite", "webpack", "rollup", "parcel", "tsup"):
            with self.subTest(package=package):
                name = "/".join(package.split("/")[:2 if package[0] == "@" else 1])
                self.assertTrue(self.js(f"import '{package}'\n", docs, {
                    "package.json": f'{{"dependencies": {{"{name}": "^1"}}}}'}))
        for config in ({"pytest.ini": "[pytest]\nDJANGO_SETTINGS_MODULE = a.b\n"}, {"requirements.txt": "pytest-django\n"},
                       {"tox.ini": "[pytest]\naddopts = --ds=conf\n"}, {".env": "DJANGO_SETTINGS_MODULE=a\n"}):
            with self.subTest(config=config):
                self.assertTrue(self.py(TEST, docs, config))
        flask = "def make(app, C):\n    app.config.from_object({})\n"
        self.assertTrue(self.py(flask.format("name"), docs))
        self.assertFalse(self.py("from pkg import other as o\n" + flask.format("o.C"), docs), "an object it holds")

    def test_a_folder_or_loader_reached_another_way_is_unknown(self) -> None:
        docs = ["docs/x.md"]
        rows = {name: f"import thing_of\nX.{name}\n".replace("import thing_of\n", "")
                for name in story_reach._OPAQUE_ATTRS}
        rows |= {f"string {name}": f"load({name!r})\n" for name in story_reach._OPAQUE_STRINGS}
        rows |= {"the folder it runs in": "load('.')\n", "in a list": "api.run(['.'])\n",
                 "above it": "load('../')\n", "an empty path": "from os import path\npath.abspath('')\n",
                 "no path": "from pathlib import Path\nPath()\n",
                 "sys.path": "import sys\nload(sys.path[0])\n",
                 "a computed call": "import os\ngetattr(os, 'sys' + 'tem')('make')\n",
                 "a named call": "import os\ngetattr(os, 'system')(X)\n",
                 "an import by keyword": "import importlib\nimportlib.import_module(name=x)\n",
                 "a stack": "import inspect\ninspect.stack()\n",
                 "pickled": "load('a.pkl')\n", "not text": "load('a.bin')\n"}
        more = {"a.pkl": "x", "a.bin": "x"}
        for name, test in rows.items():
            with self.subTest(name):
                if name == "not text":
                    root = self.project({"tests/test_a.py": test, **CODE, **more})
                    (root / "a.bin").write_bytes(b"\xff\x00")
                    self.assertTrue(story_reach.Project(root, docs).story([PY], False, set())[0])
                else:
                    self.assertTrue(self.py(test, docs, more))
        for test in ("'a.b'.split('.')\n", "import os\ngetattr(os, 'getuid', None)\n",
                     "import sys\nsys.path.insert(0, 'lib')\n", "X = {'k': 1}['PW']\n"):
            with self.subTest(control=test):
                self.assertFalse(self.py(test, docs, more))
        self.assertTrue(self.py(TEST, docs, {"pyproject.toml":
                        '[tool.pytest.ini_options]\nusefixtures = [\n  "db",\n]\n'}))
        self.assertTrue(self.py("load('pkg/co' + 're.py')\n"), "a name in two literals")
        self.assertTrue(self.py("load(x + 're.py')\n"), "the end of a name")

    def test_a_script_that_can_see_the_folder_it_runs_in_is_unknown(self) -> None:
        docs = ["docs/x.md"]
        for test in ("import { cwd } from 'node:process'\ncp(cwd())\n", "const { env } = process\ncp(env.PWD)\n",
                     "path.resolve()\n", "cp('.', d)\n", "wrap(vi)\n", "process.binding('fs')\n",
                     "const load = vi\n", "import /* a */ './b'\n"):
            with self.subTest(test=test):
                self.assertTrue(self.js(test, docs))
        for body in ("resolver: './r.js'", "haste: {}", "runner: './r.js'", "transform: {'y': './t.js'}",
                     "plugins: [{resolveId() {}}]", "plugins: [{load: read}]", "plugins: [{transform}]",
                     "plugins: [{name: fs.readdirSync('src')}]", "define: {a: 'fs'}"):
            with self.subTest(config=body):
                self.assertTrue(self.js("\n", docs, {"vitest.config.ts": f"export default {{{body}}}\n",
                                                     "r.js": "", "t.js": ""}))
        for body in ("transform: {'y': 'ts-jest'}", "plugins: [react()]", "environment: 'jsdom'"):
            with self.subTest(control=body):
                self.assertFalse(self.js("\n", docs, {"vitest.config.ts": f"export default {{{body}}}\n"}))

    def test_a_file_git_ignores_is_unknown(self) -> None:
        root = self.project({"tests/test_a.py": "load('gen/made.py')\n", **CODE, ".gitignore": "gen/\n"})
        story = lambda: story_reach.Project(root, ["docs/x.md"]).story([PY], False, set())[0]  # noqa: E731
        self.assertFalse(story(), "nothing there")
        (root / "gen").mkdir()
        (root / "gen/made.py").write_text("")
        self.assertTrue(story(), "a path to one")
        (root / "tests/test_a.py").write_text("import made\n")
        (root / "requirements.txt").write_text("made\n")
        self.assertTrue(story(), "an import of one, whatever is declared")
        (root / ".gitignore").write_text("gen/\ntests/test_c.py\n")
        (root / "tests/test_c.py").write_text(TEST)
        self.assertTrue(story_reach.Project(root, ["docs/x.md"]).story(
            ["pytest tests/test_c.py"], False, set())[0], "a test that is one")

    def test_a_module_that_stands_in_for_a_library_reaches_every_story(self) -> None:
        used = {"requirements.txt": "yaml-thing\nattrs\n", "tests/test_b.py": "import json, attrs, pkg.json\n"}
        for changed in ("json.py", "attrs.py", "src/attrs/__init__.py"):
            with self.subTest(changed=changed):
                self.assertTrue(self.py(TEST, [changed], {**used, changed: ""}))
        self.assertFalse(self.py(TEST, ["pkg/json.py"], {**used, "pkg/json.py": ""}), "one inside a package")

    def test_each_remaining_rule_holds_a_story_in(self) -> None:
        docs = ["docs/x.md"]
        for name, test, changed, more in (
                ("a setup file something imports", TEST, ["app.config.js"], {"b.js": "import './app.config.js'\n"}),
                ("a name in pieces", "load('c' + 'o' + 're')\n", CORE, {}),
                ("an extension alone", "load(x + '.py')\n", docs, {}),
                ("a compiled module", "load('a.so')\n", docs, {"a.so": ""}),
                ("settings from the environment", "app.config.from_envvar('CONF')\n", docs, {}),
                ("a folder walked", "X.walk()\n", docs, {}),
                ("computed plugins", TEST, docs, {"conftest.py": "pytest_plugins = [str(n) for n in N]\n"}),
                ("plugins added to", TEST, docs, {"conftest.py": "pytest_plugins = []\npytest_plugins.append(N)\n"}),
                ("a .pth file", TEST, docs, {"a.pth": ""}),
                ("a package above a relative import", "from ..lib.m import f\n", ["lib/__init__.py"],
                 {"lib/__init__.py": "", "lib/m.py": "", "lib/n.py": "import lib\n"}),
                ("documents on the path", "import sys\nsys.path.insert(0, 'docs')\n", docs, {}),
                ("the installed skill, by its path", "import config\nload('.claude/skills/sdlc-studio')\n",
                 [".claude/skills/sdlc-studio/scripts/config.py"],
                 {".claude/skills/sdlc-studio/scripts/config.py": "", "config.py": "",
                  ".claude/skills/sdlc-studio/scripts/b.py": "import config\n"})):
            with self.subTest(name):
                self.assertTrue(self.py(test, changed, more))
        for name, test, changed, more in (
                ("settings from a package here", "\n", docs, {
                    "vitest.config.ts": "import c from '@me/conf'\nexport default c\n",
                    "packages/conf/package.json": '{"name": "@me/conf"}'}),
                ("an environment of its own", "// @vitest-environment ./env.ts\n", docs, {}),
                ("a mock's own import", "\n", ["src/a.ts"], {"src/__mocks__/b.ts": "import '../a'\n"})):
            with self.subTest(name):
                self.assertTrue(self.js(test, changed, more))
        self.assertFalse(self.js("// require(n)\n/* fs.readdirSync('src') */\n", docs), "code in a comment")

    def test_the_guards_that_hold_a_story_in(self) -> None:
        self.assertTrue(self.py("from os import *\n", ["docs/x.md"]))
        for name in ("getfile", "getsourcefile"):
            self.assertTrue(self.py(f"import inspect\ninspect.{name}(X)\n", ["docs/x.md"]))
        root = self.project({"tests/test_a.py": "# subject: docs/x.md\n", "docs/x.md": ""})
        census = lambda text: set(text.split()[-1:])  # noqa: E731
        for project, runs in ((story_reach.Project(root, ["docs/x.md"], census), True),
                              (story_reach.Project(root, ["docs/y.md"], census), False)):
            self.assertEqual(project.story([PY], False, set())[0], runs)
        project = story_reach.Project(root, ["docs/y.md"])
        self.assertTrue(project.story([PY], True, set())[0], "a criterion with no Verify line")
        self.assertTrue(project.story([], False, set())[0], "no line at all")

    def test_the_reason_names_the_file(self) -> None:
        root = self.project({**CODE, "tests/test_a.py": "load('pkg/front.py')\n"})
        self.assertEqual(story_reach.Project(root, CORE).story([PY], False, set()),
                         (True, "a string in tests/test_a.py names pkg/front.py", True))
        self.assertEqual(story_reach.Project(root, ["a.txt"]).story([PY], False, set()),
                         (True, "a.txt changed, which is neither source nor documentation", True))
        self.assertIn("lonely.py", story_reach.Project(root, ["lonely.py"]).story([PY], False, set())[1])


class RealProjectLineTests(_Reach):
    """The forms real TypeScript projects write their Verify lines in."""

    FILES = {**JS, "tests/a.test.ts": IT + "import '../src/a'\nit('adds one', () => {})\n",
             "tests/b.test.ts": IT + "import '../src/b'\nit('adds two', () => {})\n",
             "README.md": "# x\n", "docs/guide.md": "guide\n", "src/c.ts": "export const c = 1\n",
             ".gitignore": "built/\n", "built/out.txt": "x\n"}

    def runs(self, line: str, changed: str, files: dict | None = None) -> bool:
        return self.reached({**self.FILES, **(files or {})}, (changed,), line)

    def test_a_line_no_rule_reads_still_runs_its_story(self) -> None:
        run = "shell npx vitest run tests/a.test.ts"
        self.assertFalse(self.runs(run, "src/b.ts"), "positive control")
        for line in (f"{run} && echo ok", f"{run} || true", f"{run}; true", f"{run} | cat",
                     f"cd . && {run}", f"shell CI=1 {run[6:]}", f"{run} && grep x $F",
                     f"{run} && grep x `ls`", f'{run} && grep "$X" README.md',
                     f"{run} && grep x $(ls)", f"{run} --config other.ts", f"{run}:12",
                     f"{run} && grep -r x docs", f"{run} && grep -R x docs/guide.md",
                     f"{run} && grep -f README.md docs/guide.md", f"{run} && grep x docs/*.md",
                     f"{run} && grep --include=*.md x README.md", f"{run} && grep x docs",
                     f"{run} && grep x built/out.txt", f"{run} && grep x gone.txt",
                     f"{run} && grep x", f"{run} && test -d docs", f"{run} && test -x README.md",
                     f"{run} 2>/dev/null", f"{run} > out.log", f"{run}&& true",
                     f"{run} && grep x README.md # no", "shell npx vitest run",
                     "shell npx vitest run tests/none.test.ts", "shell npx jest tests/a.test.ts",
                     "shell npm test"):
            self.assertTrue(self.runs(line, "src/b.ts"), line)
        # `2>x` redirects stream 2; read as the word 2 it would filter to the files holding a 2.
        self.assertIsNone(story_reach.shell_commands(f"{run} 2>/dev/null"))
        for body in ("import { execSync } from 'node:child_process'\n",
                     "import { readdirSync } from 'node:fs'\nreaddirSync('src')\n"):
            self.assertTrue(self.runs(run, "src/b.ts", {"tests/a.test.ts": IT + body}), body)

    def test_whole_file_and_joined_lines_are_scoped_by_the_files_they_name(self) -> None:
        for runner in ("npx vitest", "npx --no-install vitest", "node_modules/.bin/vitest",
                       "./node_modules/.bin/vitest"):
            line = f"shell {runner} run ./tests/a.test.ts >/dev/null 2>&1"
            self.assertTrue(self.runs(line, "src/a.ts"), line)
            self.assertFalse(self.runs(line, "src/b.ts"), line)
        both = "shell npx vitest run tests/a.test.ts tests/b.test.ts"
        self.assertTrue(self.runs(both, "src/b.ts"))
        self.assertFalse(self.runs(both, "src/c.ts", {"tests/c.test.ts": "import '../src/c'\n"}))
        run = "shell npx vitest run tests/a.test.ts && "
        for check in ("grep -q guide docs/guide.md", '! grep -n -e "a && b$" -- docs/guide.md',
                      "grep 'x|y' README.md docs/guide.md", "test -f docs/guide.md",
                      "[ -s ./docs/guide.md ]", "test -e docs/guide.md && test -r README.md"):
            self.assertTrue(self.runs(run + check, "docs/guide.md"), check)
            self.assertFalse(self.runs(run + check, "src/b.ts"), check)
        self.assertTrue(self.runs("shell grep -q c src/c.ts", "src/c.ts",
                                  {"tests/c.test.ts": "import '../src/c'\n"}))
        self.assertTrue(self.reached({**self.FILES, "docs/guide.md": None}, ("docs/guide.md",),
                                     run + "test -f docs/guide.md"), "a deleted file")
        # A check that reads through a link reads its target, whose path a change names.
        root = self.project(self.FILES)
        os.symlink("guide.md", root / "docs" / "link.md")
        gitutil.git(["add", "-A"], cwd=root)
        reach = story_reach.Project(root)
        self.assertEqual(reach.line_reach(run + "grep -q guide docs/link.md")[1],
                         {"docs/link.md", "docs/guide.md"})
        # CI reuse asks `line_files`, which must not learn these forms.
        project = story_reach.Project(self.project(self.FILES))
        self.assertIsNone(project.line_files("shell npx vitest run tests/a.test.ts")[0])

    def test_the_pages_state_the_forms_that_are_scoped(self) -> None:
        skill = Path(__file__).resolve().parents[2]
        for page in ("help/gate.md", "reference-config.md", "reference-scripts-verify.md",
                     "reference-verify.md"):
            text = " ".join((skill / page).read_text(encoding="utf-8").split())
            for said in (
                    'A `vitest "<name>"` line runs over the whole suite, so its story always runs',
                    "`shell npx vitest run <file>` with no `-t`",
                    "A criterion with no `Verify:` line keeps the full verify red, so no green base is "
                    "recorded",
                    "In a project whose tests start programs, list folders or share a set-up file that "
                    "does, few or no stories are left out"):
                self.assertIn(said, text, page)
        for page in ("help/gate.md", "reference-verify.md"):
            text = " ".join((skill / page).read_text(encoding="utf-8").split())
            self.assertIn("one run over the whole suite, selected by all their names", text, page)
        text = " ".join((skill / "reference-verify.md").read_text(encoding="utf-8").split())
        self.assertIn("a test that passes only after an earlier test can be green in a shared run and "
                      "red alone", text)
        table = " ".join((skill / "reference-verify.md").read_text(encoding="utf-8").split())
        self.assertIn("`vitest <path>` with no `-t` is a name pattern, so it selects nothing", table)


class RealProjectModuleTests(_Reach):
    """Ordinary TypeScript that must not make a module's reach unknown, and what still must."""

    def known(self, body: str, more: dict | None = None) -> bool:
        return not self.js("import '../src/x'\n", ("src/a.ts",),
                           {"src/x.ts": body, "tests/o.test.ts": "import '../src/a'\n", **(more or {})})

    def test_ordinary_code_leaves_a_module_known(self) -> None:
        for body in ("new Promise<void>((resolve) => setTimeout(() => resolve(), 1))\n",
                     "new Promise((resolve) => resolve())\n", "f.slice(f.lastIndexOf('.'))\n",
                     "export type Run = { cwd: string }\nexport const at = (r: Run) => r.cwd\n",
                     "export const o = { cwd: 'x' }\n",
                     "import path from 'node:path'\nPromise.resolve()\npath.join('a', 'b')\n",
                     "// the name comes from\n// the server\nexport const n = 1\n"):
            self.assertTrue(self.known(body), body)
        for body in ("path.resolve()\n", "path.posix.resolve()\n", "path?.resolve()\n",
                     "const here = path.resolve\nhere()\n",
                     "import { resolve } from 'node:path'\nresolve()\n",
                     "import { resolve as at } from 'node:path'\nat()\n",
                     "import p from 'node:path'\np.resolve()\n",
                     "const { resolve } = require('path')\nresolve()\n",
                     "import { resolve } from '../src/b'\nresolve()\n",
                     "process.cwd()\n", "const f = process.cwd\n", "process?.cwd()\n",
                     "process['cwd']()\n", "cwd()\n", "const { cwd } = process\n",
                     "const { env, cwd: at } = process\nat\n", "import { cwd } from 'process'\n"):
            self.assertFalse(self.known(body), body)
        # A page of markup is read with its comments, so one before a specifier is met.
        for comment in ("/* c */", "// c\n "):
            self.assertTrue(self.js("import '../src/y'\n", ("src/b.ts",),
                                    {"src/y.tsx": f"import x from {comment} '../src/b'\n"}), comment)
        comment = "// no globalSetup or moduleNameMapper here\n/* readdirSync( */\nexport default {}\n"
        self.assertTrue(self.known("", {"vitest.config.ts": comment}))
        self.assertFalse(self.known("", {"vitest.config.ts": "export default {globalSetup: make()}\n"}))
        nested = {"web/vite.config.ts": "import { readdirSync } from 'node:fs'\nreaddirSync('.')\n"}
        plain = ("import { defineConfig } from 'vitest/config'\nimport react from '@vitejs/plugin-react'\n"
                 "export default defineConfig({ plugins: [react()], test: { environment: 'node' } })\n")
        self.assertTrue(self.known("", {**nested, "vitest.config.ts": plain}))
        self.assertTrue(self.known("", {**nested, "vite.config.js": "module.exports = { test: {} }\n"}))
        shared = {"vitest.shared.ts": "export default { projects: ['web'] }\n"}
        for why, config in (
                ("projects", "export default {test: {projects: [{test: {name: 'u'}}]}}\n"),
                ("a workspace", "export default {test: {workspace: ['web']}}\n"),
                ("a project's root", "export default {root: 'web'}\n"),
                ("imported settings", "import shared from './vitest.shared'\nexport default {test: shared}\n"),
                ("imported by require", "const s = require('./vitest.shared')\nexport default {test: s}\n"),
                ("imported by a built name", "const s = require(at)\nexport default {test: s}\n"),
                ("an alias import", "import s from '@/vitest.shared'\nexport default {test: s}\n"),
                ("a package here", "import s from '@acme/settings/vitest'\nexport default {test: s}\n"),
                ("a spread", "export default {test: {...shared}}\n"),
                ("mergeConfig", "export default {test: mergeConfig(base, {})}\n"),
                ("extends", "export default {test: {extends: true}}\n"),
                ("no plain object", "export default config\n"),
                ("a function", "export default defineConfig(() => ({}))\n"),
                ("another vite.config named", "const note = 'as in vite.config'\nexport default {}\n")):
            more = {**nested, **shared, "vitest.config.ts": config,
                    "packages/s/package.json": '{"name": "@acme/settings"}'}
            self.assertFalse(self.known("", more), why)
        for why, more in (
                ("no root config", {}),
                ("a workspace file", {"vitest.config.ts": plain, "vitest.workspace.ts": "export default []\n"}),
                ("imported", {"vitest.config.ts": plain, "src/y.ts": "import '../web/vite.config'\n"})):
            self.assertFalse(self.known("", {**nested, **more}), why)

    def test_a_resolve_reached_by_any_name_reads_the_working_folder(self) -> None:
        for body in ("import { nodePath } from './b'\nnodePath.resolve()\n",
                     "import nodePath from '../src/b'\nnodePath?.resolve?.()\n",
                     "require('node:path').resolve()\n",
                     "const { resolve: at } = path\nat()\n",
                     "const { join, resolve: at } = nodePath;\nat?.()\n",
                     "import { resolve as at } from '../src/b'\nat()\n"):
            self.assertFalse(self.known(body), body)
        for body in ("const { resolve: done } = Promise.withResolvers()\ndone()\n",
                     "const o = { resolve: at }\nat()\n",
                     "const { resolve: alias } = config\nuse(alias)\n"):
            self.assertTrue(self.known(body), body)
        for body, known in (("export default { plugins: {} }\n", True),
                            ("const at = path.resolve()\nexport default {}\n", False)):
            self.assertEqual(self.known("", {"postcss.config.js": body}), known, body)

if __name__ == "__main__":
    unittest.main()
