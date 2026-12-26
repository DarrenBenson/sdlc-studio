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


class ReachTests(unittest.TestCase):
    def reached(self, files: dict, changed, line: str = PY, links=()) -> bool:
        """Whether the story with Verify line `line` runs after `changed` in a project holding
        `files`: each changed path is deleted when it was there and `files` maps it to None."""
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
        for rel, body in files.items():
            if body is None:
                (root / rel).unlink()
        return story_reach.Project(root, changed).story([line], False, set())[0]

    def py(self, test: str, changed=CORE, more: dict | None = None) -> bool:
        return self.reached({"tests/test_a.py": test, **CODE, **(more or {})}, changed)

    def js(self, test: str, changed=("src/a.ts",), more: dict | None = None, line: str = VT) -> bool:
        return self.reached({**JS, "tests/a.test.ts": IT + test, **(more or {})}, changed, line)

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

    def test_config_and_files_read_by_name(self) -> None:
        for config in ("pytest.ini", "sub/pyproject.toml", "requirements-dev.txt", "package.json",
                       "vite.config.ts", "tsconfig.base.json", ".env.test", "__mocks__/x.js"):
            with self.subTest(config=config):
                self.assertTrue(self.py(TEST, [config]))
        read = "open('data/rules.txt')\n"
        self.assertTrue(self.py(read, ["data/rules.txt"], {"data/rules.txt": "a"}))
        self.assertTrue(self.py(read, ["data/new.json"]), "a folder it names")
        self.assertFalse(self.py(read, ["docs/notes.md"]), "positive control")
        self.assertTrue(self.py("open('café.txt')\n", ["café.txt"]))
        self.assertTrue(self.py("open('list.json')\n", ["rules.txt"],
                                {"list.json": '["rules.txt"]', "rules.txt": "a"}),
                        "named through a data file")
        self.assertTrue(self.py(TEST, ["tests/__snapshots__/test_a.ambr"]))
        for name, files in {"addopts": {"pytest.ini": "[pytest]\naddopts = -p pkg.front\n"},
                            "entry point": {"plug.py": "from pkg import core\n", "pyproject.toml":
                                            '[project.entry-points.pytest11]\nx = "plug"\n'}}.items():
            with self.subTest(name):
                self.assertTrue(self.py(TEST, more=files))

    def test_a_composed_file_name_reaches_its_data_file(self) -> None:
        data = "tests/data/fixture_3_v2.json"
        files = {data: "1", "tests/data/kept.json": "1", "tests/data/kept": "1",
                 "tests/data/NOTICE_v2": "1"}
        for name, test in {
                "f-string": 'load(f"fixture_{n}_v2.json")\n',
                "plus": 'load("fixture_" + n + "_v2.json")\n',
                "percent": 'load("fixture_%s_v2.json" % n)\n',
                "format": 'load("fixture_{}_v2.json".format(n))\n',
                "join": 'load("".join(["fixture_", n, "_v2.json"]))\n',
                "kept placeholder": 'NAME = "fixture_%d_v2.json"\n',
                "kept piece": 'SUFFIX = "_v2.json"\n',
                "composed from an existing name": 'load(n + "kept.json")\n',
        }.items():
            with self.subTest(name):
                self.assertTrue(self.py(test, [data], files))
        self.assertFalse(self.py('load("tests_of/kept.json")\n', [data], files),
                         "a literal naming an unchanged file keeps the saving")
        for name, test in {
                "template": "load(`fixture_${n}_v2.json`)\n",
                "plus": "load('fixture_' + n + '_v2.json')\n",
                "plus over lines": "load(dir +\n  'kept.json')\n",
                "join": "load(['fixture', n, 'kept.json'].join('_'))\n",
                "kept piece": "const SUFFIX = '_v2.json'\n",
                "placeholder": "format('fixture_%s_v2.json', n)\n",
        }.items():
            with self.subTest(script=name):
                self.assertTrue(self.js(test, [data], files))
        self.assertFalse(self.js("load('x/kept.json')\n", [data], files), "script control")
        bare = "tests/data/NOTICE_v2"
        for name, test in {"prefix": 'load(f"NOTICE_{n}")\n', "suffix": 'load(n + "_v2")\n'}.items():
            with self.subTest(bare=name):
                self.assertTrue(self.py(test, [bare], files))
        self.assertTrue(self.js("load(`NOTICE_${n}`)\n", [bare], files))
        self.assertFalse(self.py('load("NOTICE_")\n', [bare], files), "not composed")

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
                    self.assertFalse(reached(alias, "@/y", "web/other/x.ts"))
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
                "comment before the specifier": "import x from /* c */ '../src/b'\n",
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


if __name__ == "__main__":
    unittest.main()
