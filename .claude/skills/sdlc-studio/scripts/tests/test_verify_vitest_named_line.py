"""A `vitest "<name>"` line keeps its whole-suite meaning, and the batch answers it and a
whole-file `shell` line as each would be answered alone.

The runner is a stub on the PATH (no real vitest starts) that behaves as vitest 5 did when
measured: with no file it runs every file the spec holds, whatever its name; a file filter is a
substring of the path; `-t` is a regex over the titles; a file that fails to load or in a hook is
`failed` with no failed assertion; a configured `bail` skips all but the first test of each file
after the first failing one, unless `--bail=0` is passed; and an error no test owns prints a banner and exits 1.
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
name, out, filters, bail, i = None, None, [], True, 0
while i < len(args):
    a = args[i]
    if a == "-t":
        name, i = args[i + 1], i + 1
    elif a.startswith("--outputFile="):
        out = a.split("=", 1)[1]
    elif a == "--bail=0":
        bail = False
    elif not a.startswith("-"):
        filters.append(a)
    i += 1
results, red, passed, banner, exits, cut, cover = [], False, 0, False, 0, False, False
for file, held in spec.items():
    if filters and not any(f in file for f in filters):
        continue
    for one in held.get("projects", [held]):        # a file runs once in each project
        rows = []
        for n, (title, status) in enumerate(one["tests"]):
            *above, own = title.split(" > ")
            if cut and n or name is not None and not re.search(name, title):
                status = "skipped"
            rows.append({"fullName": " ".join([*above, own]), "title": own, "status": status,
                         "ancestorTitles": above})
        bad = one.get("broken") or any(r["status"] == "failed" for r in rows)
        red = red or bool(bad)
        cut = cut or bool(bail and one.get("bail") and bad)
        banner = banner or one.get("banner", False)
        exits = exits or one.get("exit", 0)
        if one.get("reporter") and not any(a.startswith("--reporter") for a in sys.argv):
            exits = 1       # the project's own reporter, which the option replaces
        cover = cover or one.get("coverage", False)
        passed += sum(r["status"] == "passed" for r in rows)
        results.append({"name": os.path.join(os.getcwd(), file), "status": "failed" if bad else "passed",
                        "message": one.get("message", ""), "assertionResults": rows})
if banner:
    sys.stderr.write("Unhandled Errors\n")
if cover:       # a threshold every test of the suite must run to meet
    print("      Coverage enabled with v8")
    whole = sum(len(o["tests"]) for h in spec.values() for o in h.get("projects", [h]))
    exits = exits or int(passed < whole)
if out:
    json.dump({"testResults": results}, open(out, "w"))
else:
    total = sum(len(r["assertionResults"]) for r in results)
    skips = sum(a["status"] == "skipped" for r in results for a in r["assertionResults"])
    bits = ([f"{passed} passed"] if passed else []) + ([f"{skips} skipped"] if skips else [])
    print(f"      Tests  {' | '.join(bits) or '1 failed'} ({total})")
sys.exit(exits or (1 if red or not results else 0))
'''

#: `node`, asked which reporters the project's vitest has: `reporters.txt` holds its answer.
NODE = '#!/bin/sh\nread -r said < "${0%/*}/reporters.txt" && echo "reporters=$said"\n'

#: Each file's tests as the stub reports them, a `describe` written `outer > inner`.
SPEC = {
    "tests/pass.test.ts": {"tests": [["cart > adds an item", "passed"], ["cart > waits", "skipped"]]},
    "tests/fail.test.ts": {"tests": [["fails here", "failed"], ["fine beside it", "passed"]],
                           "bail": True},
    "tests/late.test.ts": {"tests": [["runs after a failure", "passed"], ["breaks late", "failed"]]},
    "tests/skip.test.ts": {"tests": [["switched off", "skipped"], ["light to dark", "passed"]]},
    "tests/table.ts": {"tests": [["light to dark", "failed"]]},       # an `include` of its own
    "tests/other.test.ts": {"tests": [["stands alone", "passed"]]},
}
NAMES = ["adds an item", "cart adds an item", "fails here", "fine beside it", "runs after a failure",
         "breaks late", "switched off", "light to dark", "stands alone", "nothing holds this"]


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
        (bins / "node").write_text(NODE, encoding="utf-8")
        (bins / "reporters.txt").write_text('["default"]\n', encoding="utf-8")
        for stub in ("vitest", "npx", "node"):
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

    def run_lane(self, root: Path, *extra: str) -> tuple[str, list[str]]:
        before = len(self.calls(root))
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            verify_ac.main(["run", "--id", "US9001", "--root", str(root), "--batch", *extra])
        return out.getvalue() + err.getvalue(), [c for c in self.calls(root)[before:]
                                                 if c.startswith("run ")]   # jest's batch apart

    @staticmethod
    def story(root: Path) -> Path:
        return root / "sdlc-studio" / "stories" / "US9001-x.md"

    def batch(self, root: Path) -> verify_ac.VitestBatch:
        targets = verify_ac.vitest_batch_targets([self.story(root)])
        return verify_ac.vitest_batch_cache(root, list(dict.fromkeys(f for f, _ in targets)), 30)

    def test_a_name_only_line_runs_the_whole_suite_and_its_story_always_runs(self) -> None:
        # One file writes each name; a table, an `include` of its own and an imported case could
        # each give another file the same one.
        lines = ['vitest "light to dark"', 'vitest "stands alone"']
        root = self.project({
            "tests/skip.test.ts": "it('light to dark', f)\n",
            "tests/other.test.ts": "it('stands alone', f)\n",
            "tests/table.ts": "test.each([['light', 'dark']])('%s to %s', f)\n",
        }, SPEC, lines)
        for line in lines:
            name = line.split('"')[1]
            verify_ac.run_verifier(line, 30, root)
            self.assertEqual(self.calls(root)[-1], f"run -t {name}", "no file is named")
            reach = story_reach.Project(root)
            self.assertIsNone(reach.line_reach(line)[0], line)
            self.assertTrue(reach.story([line], False, set())[0], line)
        self.assertEqual(verify_ac.vitest_batch_targets([self.story(root)]),
                         [(verify_ac.NameOnly("light to dark"), ""),
                          (verify_ac.NameOnly("stands alone"), "")])
        self.assertFalse(verify_ac.run_verifier(lines[0], 30, root).ok, "the table's row fails")

    def test_the_shared_runs_answer_both_forms_as_a_run_alone_does(self) -> None:
        lines = ([f'vitest "{n}"' for n in NAMES]
                 + [f"shell npx vitest run {f}" for f in SPEC if ".test." in f]
                 + ["shell node_modules/.bin/vitest run pass.test.ts",
                    "shell npx vitest run tests/gone.test.ts"])
        root = self.project({}, SPEC, lines)
        (root / "node_modules/.bin").mkdir(parents=True)
        os.symlink(root / "bin" / "vitest", root / "node_modules/.bin/vitest")
        alone = {line: verify_ac.run_verifier(line, 30, root).ok for line in lines}
        rows = self.batch(root)
        batch = {line: verify_ac.resolve_vitest_from_cache(line, rows.view()) for line in lines}
        for line in lines:
            if batch[line] is not None:
                self.assertEqual(batch[line].ok, alone[line], line)
        # `bail` in the file that fails first would leave the later file green with its failure cut.
        self.assertFalse(alone["shell npx vitest run tests/late.test.ts"])
        self.assertFalse(batch["shell npx vitest run tests/late.test.ts"].ok)
        own_run = [line for line in lines if batch[line] is None]
        self.assertEqual(own_run, [
            'vitest "cart adds an item"',       # vitest 3 and 4 join it so, vitest 5 does not
            'vitest "switched off"', 'vitest "nothing holds this"',
            "shell npx vitest run tests/gone.test.ts"])
        ran = [c for c in self.calls(root) if "--reporter=json" in c]
        self.assertEqual(len(ran), 4, ran)       # each run, and its repeat without what failed
        self.assertTrue(all(" --bail=0 " in c for c in ran), ran)
        files, _again, shared, _again_shared = ran
        self.assertIn("tests/pass.test.ts", files)
        self.assertNotIn(".ts", shared, "vitest picks the files of the shared run")
        self.assertIn("-t (adds an item)|(cart adds an item)|(fails here)|", shared)
        # The lane counts every line the two runs answered, and starts vitest alone for the rest.
        said, ran = self.run_lane(root, "--dry-run")
        self.assertEqual(sum("--reporter=json" in c for c in ran), 4, ran)
        self.assertEqual(len(ran), 4 + len(own_run), ran)
        self.assertIn("name-only answer(s) from the shared run", said)
        detail = gate._verify_acs(str(root), batch=True, changed_only=False, record_base=False)["detail"]
        self.assertIn(f"vitest batch resolved {len(lines) - len(own_run)} of {len(lines)} vitest criteria",
                      detail)

    def shared(self, spec: dict, names=("one", "two")) -> dict:
        root = self.project({}, spec)
        return verify_ac.vitest_batch_cache(root, [verify_ac.NameOnly(n) for n in names], 30).names

    def test_a_file_that_did_not_load_leaves_no_green_to_the_shared_run(self) -> None:
        good = {"tests/a.test.ts": {"tests": [["one", "passed"], ["two", "failed"]]}}
        self.assertEqual(self.shared(good), {"one": True, "two": False},
                         "`one` is in a file that failed, and the repeat without `two` is green")
        good = {"tests/a.test.ts": {"tests": [["one", "passed"]]},
                "tests/b.test.ts": {"tests": [["two", "failed"]]}}
        self.assertEqual(self.shared(good), {"one": True, "two": False}, "positive control")
        for why, more in (
                ("a load failure", {"tests": [], "broken": True}),
                ("a hook beside a failed test", {"tests": [["x", "failed"]], "broken": True,
                                                 "message": "boom"}),
                ("one project of two", {"projects": [{"tests": [], "broken": True},
                                                     {"tests": [["x", "passed"]]}]})):
            self.assertEqual(self.shared({**good, "tests/c.test.ts": more}, ("one", "two", "x")).get("one"),
                             None, why)

    def test_each_half_of_clean_holds_on_its_own(self) -> None:
        for why, flag in (("the banner", {"banner": True}), ("the exit code", {"exit": 1})):
            spec = {"tests/a.test.ts": {"tests": [["one", "passed"], ["two", "passed"]], **flag}}
            root = self.project({}, spec)
            rows = verify_ac.vitest_batch_cache(
                root, ["tests/a.test.ts", verify_ac.NameOnly("one"), verify_ac.NameOnly("two")], 30)
            self.assertEqual(rows.names, {}, why)
            for line in ('vitest tests/a.test.ts -t "one"', "shell npx vitest run tests/a.test.ts"):
                self.assertIsNone(verify_ac.resolve_vitest_from_cache(line, rows), (why, line))

    def test_a_file_that_failed_in_one_project_stays_failed(self) -> None:
        spec = {"tests/a.test.ts": {"projects": [{"tests": [], "broken": True},
                                                 {"tests": [["one", "passed"]]}]}}
        root = self.project({}, spec)
        rows = verify_ac.vitest_batch_cache(root, ["tests/a.test.ts"], 30)
        self.assertFalse(verify_ac.resolve_vitest_from_cache("shell npx vitest run tests/a.test.ts",
                                                             rows).ok)

    def test_which_names_the_shared_run_takes(self) -> None:
        for name in ("adds an item", "it's quoted", "cart > adds"):
            self.assertEqual(verify_ac.vitest_name(f'vitest "{name}"'), name)
        for line in ('vitest "adds.an"', 'vitest "costs $5"', 'vitest "a (b)"', 'vitest "a|b"',
                     'vitest "one\ntwo"', 'vitest "one\rtwo"', 'vitest "--reporter"', "vitest ",
                     'vitest a.test.ts -t "x"', 'jest "adds"', 'shell npx vitest run -t "x"'):
            self.assertIsNone(verify_ac.vitest_name(line), line)
        for lines, taken in ((['vitest "one"'], 0), (['vitest "one"', 'vitest "a.b"'], 0),
                             (['vitest "one"', 'vitest "two"'], 2)):
            root = self.project({}, SPEC, lines)
            self.assertEqual(len(verify_ac.vitest_batch_targets([self.story(root)])), taken, lines)

    def test_names_past_a_safe_size_are_split_and_a_dead_run_answers_nothing(self) -> None:
        spec = {"tests/a.test.ts": {"tests": [["one", "passed"], ["two", "passed"], ["six", "passed"]]}}
        root = self.project({}, spec)
        names = [verify_ac.NameOnly(n) for n in ("one", "two", "six")]
        with unittest.mock.patch.object(verify_ac, "_SHARED_PATTERN_BYTES", 12):
            rows = verify_ac.vitest_batch_cache(root, names, 30)
        self.assertEqual(rows.names, {"one": True, "two": True, "six": True})
        self.assertEqual([c.partition(" -t ")[2] for c in self.calls(root)], ["(one)|(two)", "(six)"])
        self.assertTrue(rows, "answers alone are a batch")
        with unittest.mock.patch.object(verify_ac.subprocess, "run",
                                        side_effect=verify_ac.subprocess.TimeoutExpired("vitest", 1)):
            self.assertEqual(verify_ac.vitest_batch_cache(root, names, 1).names, {})

    def test_a_red_line_from_either_shared_run_is_retried_as_its_own_line(self) -> None:
        lines = ['vitest "one"', 'vitest "two"', "shell npx vitest run tests/a.test.ts"]
        spec = {"tests/a.test.ts": {"tests": [["one", "failed"], ["two", "failed"]]}}
        root = self.project({}, spec, lines)
        rows = self.batch(root)
        before = len(self.calls(root))
        verify_ac.verify_story(self.story(root), True, 30, root, vitest_cache=rows, retry_red=True)
        self.assertEqual(self.calls(root)[before:], ["run -t one", "run -t two", "run tests/a.test.ts"])


if __name__ == "__main__":
    unittest.main()
