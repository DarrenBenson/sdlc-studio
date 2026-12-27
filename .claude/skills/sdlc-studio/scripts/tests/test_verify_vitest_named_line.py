"""A name-only `vitest "<name>"` line runs the one file that writes its title, and the batch
answers it and a whole-file `shell` line as each would be answered alone.

The runner is a stub on the PATH (no real vitest starts) that behaves as vitest 3 to 5 did when
measured: a file filter is a substring of the path, `-t` is a regex over the full name, a file that
fails to load or in a hook is `failed` with no failed assertion, a run of skips only exits 0, and
an error no test owns exits 1 under a report that says every file passed.
"""
from __future__ import annotations

import contextlib
import io
import json
import os
import shutil
import sys
import tempfile
import unittest
import unittest.mock
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent))
import gate  # noqa: E402
import gitutil  # noqa: E402
import verify_ac  # noqa: E402
from lib import story_reach  # noqa: E402

STUB = r'''
import json, os, re, sys
here = os.path.dirname(os.path.realpath(__file__))
args = sys.argv[1:]
open(os.path.join(here, "calls.log"), "a").write(" ".join(args) + "\n")
spec = json.load(open(os.path.join(here, "spec.json")))
args = args[1:]
name, out, filters, i = None, None, [], 0
while i < len(args):
    a = args[i]
    if a == "-t":
        name, i = args[i + 1], i + 1
    elif a.startswith("--outputFile="):
        out = a.split("=", 1)[1]
    elif not a.startswith("-"):
        filters.append(a)
    i += 1
results, red, passed, unhandled = [], False, 0, False
for file, held in spec.items():
    if filters and not any(f in file for f in filters):
        continue
    rows = [{"fullName": n, "status": s if name is None or re.search(name, n) else "skipped"}
            for n, s in held["tests"]]
    status = "failed" if held.get("broken") or any(r["status"] == "failed" for r in rows) else "passed"
    red = red or status == "failed"
    unhandled = unhandled or held.get("unhandled", False)
    passed += sum(r["status"] == "passed" for r in rows)
    results.append({"name": os.path.join(os.getcwd(), file), "status": status, "assertionResults": rows})
if unhandled:
    sys.stderr.write("Unhandled Errors\n")
if out:
    json.dump({"testResults": results}, open(out, "w"))
else:
    total = sum(len(r["assertionResults"]) for r in results)
    skips = sum(a["status"] == "skipped" for r in results for a in r["assertionResults"])
    bits = ([f"{passed} passed"] if passed else []) + ([f"{skips} skipped"] if skips else [])
    print(f"      Tests  {' | '.join(bits) or '1 failed'} ({total})")
sys.exit(1 if red or unhandled or not results else 0)
'''

#: Each file's tests as the stub reports them, beside the titles its source writes.
SPEC = {
    "tests/pass.test.ts": {"tests": [["cart adds an item", "passed"], ["cart waits", "skipped"]]},
    "tests/fail.test.ts": {"tests": [["fails here", "failed"], ["fine beside it", "passed"]]},
    "tests/skip.test.ts": {"tests": [["switched off", "skipped"]]},
    "tests/load.test.ts": {"tests": [], "broken": True},
    "tests/hook.test.ts": {"tests": [["ok before the hook", "passed"]], "broken": True},
}
SOURCE = {
    "tests/pass.test.ts": "describe('cart', () => {\n  it('adds an item', () => {})\n"
                          "  it.skip('waits', () => {})\n})\n",
    "tests/fail.test.ts": "it('fails here', () => {})\nit('fine beside it', () => {})\n",
    "tests/skip.test.ts": "it.skip('switched off', () => {})\n",
    "tests/load.test.ts": "import './missing'\nit('never loads', () => {})\n",
    "tests/hook.test.ts": "afterAll(boom)\nit('ok before the hook', () => {})\n",
}
NAMES = ["cart adds an item", "fails here", "fine beside it", "switched off", "never loads",
         "ok before the hook", "nothing holds this"]


class _Fixture(unittest.TestCase):

    def project(self, sources: dict, spec: dict, lines: list[str] = ()) -> Path:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name).resolve()
        story = "# US9001: a story\n\n> **Status:** Ready\n\n## Acceptance Criteria\n\n" + "".join(
            f"- [ ] **AC{n}** it holds\n  - **Verify:** {line}\n" for n, line in enumerate(lines, 1))
        for rel, body in {**sources, "sdlc-studio/stories/US9001-x.md": story,
                          ".gitignore": "bin/\n"}.items():
            (root / rel).parent.mkdir(parents=True, exist_ok=True)
            (root / rel).write_text(body, encoding="utf-8")
        bins = root / "bin"
        bins.mkdir()
        (bins / "spec.json").write_text(json.dumps(spec), encoding="utf-8")
        (bins / "vitest").write_text(f"#!{sys.executable}\n{STUB}", encoding="utf-8")
        (bins / "npx").write_text('#!/bin/sh\n[ "$1" = --no-install ] && shift\nshift\n'
                                  'exec "${0%/*}/vitest" "$@"\n', encoding="utf-8")
        for stub in ("vitest", "npx"):
            (bins / stub).chmod(0o755)
        gitutil.git(["init", "-q"], cwd=root)
        gitutil.git(["add", "-A"], cwd=root)
        path = f"{bins}{os.pathsep}{os.path.dirname(shutil.which('git'))}"
        patch = unittest.mock.patch.dict(os.environ, {"PATH": path})
        patch.start()
        self.addCleanup(patch.stop)
        return root

    @staticmethod
    def calls(root: Path) -> list[str]:
        log = root / "bin" / "calls.log"
        return log.read_text(encoding="utf-8").splitlines() if log.exists() else []


class NamedLineTests(_Fixture):

    def test_a_name_only_line_runs_the_one_file_that_writes_its_title(self) -> None:
        root = self.project({
            **SOURCE,
            "tests/twin.test.ts": "it('said twice', f)\nit('only here', f)\n",
            "tests/twin2.test.ts": "it('said twice', f)\n// it('in a comment', f)\n",
            "tests/e2e.spec.ts": "import { test } from '@playwright/test'\ntest('in the browser', f)\n",
            "tests/each.test.ts": "describe.each(m)('%s mode', () => {\n  test.each`a`('opens $a', f)\n})\n"
                                  "it(`greets ${who} warmly`, f)\n",
            "tests/plain.test.ts": "it('greets Sam warmly', f)\nit('light mode opens fast', f)\n"
                                   "it('table case', f)\nit('it\\'s quoted (twice)?', f)\n",
            "tests/table.test.ts": "const cases = [{ name: 'table case' }]\n"
                                   "cases.forEach((c) => it(c.name, f))\n",
        }, {})
        named = lambda name: story_reach.named_line(f'vitest "{name}"', root)
        for name, file in (("cart adds an item", "pass"), ("adds an", "pass"), ("waits", "pass"),
                           ("only here", "twin"), ("fine beside", "fail")):
            self.assertEqual(named(name), f"vitest tests/{file}.test.ts -t {story_reach.shlex.quote(name)}", name)
        self.assertEqual(story_reach.shlex.split(named("it's quoted (twice)?"))[1:],
                         ["tests/plain.test.ts", "-t", "it's quoted (twice)?"])
        for name in ("said twice", "in a comment", "in the browser", "nothing holds this",
                     "greets Sam warmly", "light mode opens fast", "table case", "adds.an"):
            self.assertEqual(named(name), f'vitest "{name}"', name)
        self.assertEqual(named("cart > adds an item"), "vitest tests/pass.test.ts -t 'cart > adds an item'")
        for line in ('vitest tests/pass.test.ts -t "cart"', 'jest "cart adds an item"',
                     'shell npx vitest run -t "cart adds an item"'):
            self.assertEqual(story_reach.named_line(line, root), line)
        verify_ac.run_verifier('vitest "cart adds an item"', 30, root)
        self.assertIn("run tests/pass.test.ts -t cart adds an item", self.calls(root)[-1])
        project = story_reach.Project(root)
        self.assertEqual(project.line_reach('vitest "only here"')[0], ["tests/twin.test.ts"])
        self.assertIsNone(project.line_reach('vitest "said twice"')[0])
        self.assertIsNone(project.line_files('vitest "only here"')[0], "CI reuse reads no more")
        story = root / "sdlc-studio" / "stories" / "US9001-x.md"
        story.write_text(story.read_text(encoding="utf-8") + "- [ ] **AC1** x\n"
                         '  - **Verify:** vitest "only here"\n', encoding="utf-8")
        self.assertEqual(verify_ac.vitest_batch_targets([story]),
                         [("tests/twin.test.ts", "only here")])

    def test_the_batch_answers_both_forms_as_a_run_alone_does(self) -> None:
        lines = ([f'vitest "{n}"' for n in NAMES]
                 + [f"shell npx vitest run {f}" for f in SPEC]
                 + ["shell node_modules/.bin/vitest run tests/pass.test.ts",
                    "shell npx vitest run tests/gone.test.ts"])
        root = self.project(SOURCE, SPEC, lines)
        story = root / "sdlc-studio" / "stories" / "US9001-x.md"
        (root / "node_modules/.bin").mkdir(parents=True)
        os.symlink(root / "bin" / "vitest", root / "node_modules/.bin/vitest")
        alone = {line: verify_ac.run_verifier(line, 30, root).ok for line in lines}
        self.assertEqual([line for line in lines if alone[line]], [
            'vitest "cart adds an item"', 'vitest "fine beside it"', "shell npx vitest run tests/pass.test.ts",
            "shell node_modules/.bin/vitest run tests/pass.test.ts"])
        files = list(dict.fromkeys(f for f, _ in verify_ac.vitest_batch_targets([story])))
        rows = verify_ac.vitest_batch_cache(root, files, 30)
        batch = {line: verify_ac.resolve_vitest_from_cache(story_reach.named_line(line, root),
                                                           verify_ac.VitestBatch(rows).view())
                 for line in lines}
        for line in lines:
            if batch[line] is not None:
                self.assertEqual(batch[line].ok, alone[line], line)
        self.assertEqual(sum(r is not None for r in batch.values()), 8, batch)
        # A file that failed to load has no row, and is still answered.
        # A name across a `describe` and its test is matched by vitest 5 only with ` > `, so the
        # report's space-joined name cannot answer for the line's own run.
        nested = verify_ac.VitestBatch([{"file": "/p/a.test.ts", "name": "cart adds", "path": "cart > adds",
                                         "status": "passed"}])
        for name, answered in (("cart adds", False), ("cart > adds", False), ("adds", True)):
            got = verify_ac.resolve_vitest_from_cache(f'vitest a.test.ts -t "{name}"', nested)
            self.assertEqual(got is not None, answered, name)
        only = verify_ac.vitest_batch_cache(root, ["tests/load.test.ts"], 30)
        self.assertTrue(only)
        self.assertFalse(verify_ac.resolve_vitest_from_cache(
            "shell npx vitest run tests/load.test.ts", verify_ac.VitestBatch(only)).ok)
        # The lane counts every line the one run answered, in one vitest start for them.
        before = len(self.calls(root))
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            verify_ac.main(["run", "--id", "US9001", "--root", str(root), "--batch", "--dry-run"])
        ran = [c for c in self.calls(root)[before:] if c.startswith("run ")]   # jest's batch apart
        self.assertEqual(sum("--reporter=json" in c for c in ran), 1, ran)
        self.assertEqual(len(ran), 1 + sum(r is None for r in batch.values()), ran)
        detail = gate._verify_acs(str(root), batch=True, changed_only=False, record_base=False)["detail"]
        self.assertIn("vitest batch resolved 8 of 13 vitest criteria", detail)

    def test_an_error_no_test_owns_leaves_no_green_to_the_batch(self) -> None:
        spec = {"tests/a.test.ts": {"tests": [["ok", "passed"]], "unhandled": True}}
        root = self.project({"tests/a.test.ts": "it('ok', f)\n"}, spec)
        rows = verify_ac.vitest_batch_cache(root, ["tests/a.test.ts"], 30)
        for line in ('vitest tests/a.test.ts -t "ok"', "shell npx vitest run tests/a.test.ts"):
            self.assertIsNone(verify_ac.resolve_vitest_from_cache(line, rows), line)
            self.assertFalse(verify_ac.run_verifier(line, 30, root).ok, line)


if __name__ == "__main__":
    unittest.main()
