"""`verify_ac run --batch` answers file-scoped vitest criteria from one vitest JSON run.

Fifty criteria that each name one vitest file and one test used to start vitest fifty times.
With `--batch` the criteria are collected, vitest runs once with its JSON reporter, and each
criterion reads its own assertion's status. What the run cannot answer (an absent test, a line
with no file, a skipped test, a run that gave no JSON) is left to the criterion's own run.

The runner is a stub `npx` (shell builtins only) on a PATH that holds nothing else; it logs every call and prints the
JSON a fixture file holds, so no real vitest ever starts.
"""
from __future__ import annotations

import contextlib
import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
import unittest.mock
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import gate  # noqa: E402
import verify_ac  # noqa: E402

STUB = ("#!/bin/sh\n"
        "d=\"${0%/*}\"\n"
        "printf '%s\\n' \"$*\" >> \"$d/calls.log\"\n"
        "case \" $* \" in\n"
        "  *\" --reporter=json \"*) while IFS= read -r l || [ -n \"$l\" ]; do printf '%s\\n' \"$l\"; done"
        " < \"$d/vitest.json\" ;;\n"
        "  *) echo 'Tests  1 passed (1)' ;;\n"
        "esac\n")

HEAD = "# {uid}: a story\n\n> **Status:** Ready\n\n## Acceptance Criteria\n\n"
FILES = [f"tests/f{i}.test.ts" for i in range(5)]


def _name(f: int, t: int) -> str:
    return f"suite f{f} case {t}"


class VitestBatchTests(unittest.TestCase):

    def _project(self, root: Path, criteria: list[str], assertions: list[tuple[str, str, str]],
                 raw: str | None = None) -> Path:
        """A project whose one story holds `criteria` (Verify lines) and a stub `npx` that prints
        `assertions` (file, name, status) as vitest's JSON; `raw` replaces that output."""
        stories = root / "sdlc-studio" / "stories"
        stories.mkdir(parents=True)
        body = HEAD.format(uid="US9001")
        for n, verify in enumerate(criteria, 1):
            body += f"- [ ] **AC{n}** it holds\n  - **Verify:** {verify}\n"
        (stories / "US9001-x.md").write_text(body, encoding="utf-8")
        bins = root / "bin"
        bins.mkdir()
        stub = bins / "npx"
        stub.write_text(STUB, encoding="utf-8")
        node = bins / "node"        # asked which reporters the project has
        node.write_text("#!/bin/sh\necho 'reporters=[\"default\"]'\n", encoding="utf-8")
        for runs in (stub, node):
            runs.chmod(0o755)
        by_file: dict[str, list[dict]] = {}
        for f, name, status in assertions:
            by_file.setdefault(str(root / f), []).append(
                {"fullName": name, "title": name, "status": status})
        doc = {"testResults": [{"name": f, "assertionResults": a} for f, a in by_file.items()]}
        (bins / "vitest.json").write_text(raw if raw is not None else json.dumps(doc),
                                          encoding="utf-8")
        return bins

    def _run(self, root: Path, bins: Path, *extra: str) -> tuple[int, str, str]:
        out, err = io.StringIO(), io.StringIO()
        with unittest.mock.patch.dict(os.environ, {"PATH": str(bins)}), \
                contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            rc = verify_ac.main(["run", "--id", "US9001", "--root", str(root), "--batch", *extra])
        return rc, out.getvalue(), err.getvalue()

    @staticmethod
    def _vitest_calls(bins: Path) -> list[str]:
        log = bins / "calls.log"
        lines = log.read_text(encoding="utf-8").splitlines() if log.exists() else []
        return [ln for ln in lines if "vitest" in ln]

    def test_fifty_criteria_resolve_from_one_run(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            # Fifty criteria over five files; half spelled as DSL lines, half as shell lines.
            crit, asserts = [], []
            for f, path in enumerate(FILES):
                for t in range(10):
                    name = _name(f, t)
                    crit.append(f'vitest {path} -t "{name}"' if t % 2
                                else f'shell npx vitest run {path} -t "{name}"')
                    asserts.append((path, name, "failed" if (f, t) == (3, 4) else "passed"))
            bins = self._project(root, crit, asserts)
            rc, out, err = self._run(root, bins)
            self.assertEqual(len(self._vitest_calls(bins)), 1, self._vitest_calls(bins))
            self.assertIn("batch: cached 50 vitest assertion(s) from one run", err)
            # Each file is named once on the one command line.
            self.assertEqual(self._vitest_calls(bins)[0].count(FILES[0]), 1)
            # The stub's own per-test answer is a pass, so the one red criterion can only have
            # come from the batch's JSON.
            self.assertEqual(rc, 1, out)
            self.assertIn("pass=49 fail=1", out)
            self.assertIn("FAIL AC35", out)  # file index 3, test 4: 3 * 10 + 4 + 1

    def test_a_failed_or_skipped_assertion_is_not_a_pass(self) -> None:
        rows = [{"file": "/p/tests/a.test.ts", "name": n, "status": st} for n, st in (
            ("fails", "failed"), ("skips", "skipped"), ("pends", "pending"), ("todos", "todo"),
            ("passes", "passed"), ("mixed", "passed"), ("mixed", "failed"))]

        def line(name: str) -> str:
            return f'vitest tests/a.test.ts -t "{name}"'

        got = verify_ac.resolve_vitest_from_cache(line("fails"), rows)
        self.assertIsNotNone(got)
        self.assertFalse(got.ok)
        self.assertEqual((got.exit_code, got.kind), (1, "vitest"))
        # A skip, a pending test and a todo never read as a pass: the criterion runs on its own.
        for name in ("skips", "pends", "todos"):
            with self.subTest(name=name):
                got = verify_ac.resolve_vitest_from_cache(line(name), rows)
                self.assertTrue(got is None or not got.ok)
        # One red assertion among passes makes the criterion red.
        self.assertFalse(verify_ac.resolve_vitest_from_cache(line("mixed"), rows).ok)
        # Positive control: a passed assertion is green, with the shell spelling too.
        self.assertTrue(verify_ac.resolve_vitest_from_cache(line("passes"), rows).ok)
        self.assertTrue(verify_ac.resolve_vitest_from_cache(
            'shell npx vitest run tests/a.test.ts -t "passes"', rows).ok)
        # Through the command: the skipped criterion is not stamped by the batch.
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            bins = self._project(root, [line("passes"), line("skips"), line("fails")],
                                 [("tests/a.test.ts", "passes", "passed"),
                                  ("tests/a.test.ts", "skips", "skipped"),
                                  ("tests/a.test.ts", "fails", "failed")])
            rc, out, _ = self._run(root, bins)
            self.assertEqual(rc, 1, out)
            self.assertIn("FAIL AC3", out)
            self.assertIn("pass=2 fail=1", out)  # AC2 ran alone, where the stub answers

    def test_an_absent_test_or_a_failed_batch_resolves_nothing(self) -> None:
        rows = [{"file": "/p/tests/a.test.ts", "name": n, "status": "passed"}
                for n in ("present", "$NAME", "a\\b")]
        resolve = verify_ac.resolve_vitest_from_cache
        # Positive control: the neighbour that is in the batch still resolves.
        self.assertTrue(resolve('vitest tests/a.test.ts -t "present"', rows).ok)
        self.assertIsNone(resolve('vitest tests/a.test.ts -t "absent"', rows))
        self.assertIsNone(resolve('vitest tests/other.test.ts -t "present"', rows))
        # No file in the command, or a form the batch does not read.
        for odd in ('vitest -t "present"', 'shell npx vitest run -t "present"',
                    'vitest "present"', 'vitest tests/a.test.ts', 'jest tests/a.test.ts -t "present"',
                    'shell npx vitest run tests/a.test.ts -t "present" && true',
                    'shell npx vitest run tests/a.test.ts -t "$NAME"',
                    'shell npx vitest run tests/a.test.ts -t "a\\b"',
                    'shell npx vitest run tests/a.test.ts -t "present" ; echo done',
                    'vitest tests/a.test.ts tests/b.test.ts -t "present"'):
            with self.subTest(odd=odd):
                self.assertIsNone(resolve(odd, rows))
        self.assertEqual(verify_ac.vitest_batch_cache(Path("."), [], 5), [])
        # A batch that exits without JSON, cannot start or times out is an empty cache.
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            bins = self._project(root, ['vitest tests/a.test.ts -t "present"'],
                                 [("tests/a.test.ts", "present", "passed")], raw="{ broken")
            with unittest.mock.patch.dict(os.environ, {"PATH": str(bins)}):
                self.assertEqual(verify_ac.vitest_batch_cache(root, ["tests/a.test.ts"], 30), [])
                (bins / "vitest.json").write_text(json.dumps({"testResults": [
                    {"name": str(root / "tests/a.test.ts"), "assertionResults": [
                        {"fullName": "present", "status": "passed"}]}]}), encoding="utf-8")
                self.assertEqual(len(verify_ac.vitest_batch_cache(
                    root, ["tests/a.test.ts"], 30)), 1)  # positive control
                for exc in (subprocess.TimeoutExpired("npx", 1), FileNotFoundError("npx")):
                    with unittest.mock.patch.object(verify_ac.subprocess, "run", side_effect=exc):
                        self.assertEqual(verify_ac.vitest_batch_cache(
                            root, ["tests/a.test.ts"], 1), [])
            # Through the command: with no JSON every criterion runs its own subprocess.
            (bins / "vitest.json").write_text("{ broken", encoding="utf-8")
            before = len(self._vitest_calls(bins))
            rc, out, err = self._run(root, bins)
            self.assertEqual(rc, 0, out + err)
            self.assertIn("batch: cached 0 vitest assertion(s)", err)
            calls = self._vitest_calls(bins)[before:]
            self.assertEqual(len(calls), 2, calls)  # the batch, then the criterion's own run
            self.assertIn("-t present", calls[1])

    def test_a_shell_line_is_not_answered_from_the_batch_when_shell_is_off(self) -> None:
        dsl = 'vitest tests/a.test.ts -t "dsl one"'
        shell = 'shell npx vitest run tests/a.test.ts -t "shell one"'
        rows = [("tests/a.test.ts", "dsl one", "passed"), ("tests/a.test.ts", "shell one", "passed")]
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            bins = self._project(root, [dsl, shell], rows)
            rc, out, err = self._run(root, bins, "--no-shell")
            # The shell line may not run, so the batch may not stand in for running it.
            self.assertEqual(rc, 1, out + err)
            self.assertIn("pass=1 fail=1", out)
            self.assertIn("FAIL AC2", out)
        # Positive control: with shell allowed both are answered from the one run.
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            bins = self._project(root, [dsl, shell], rows)
            rc, out, err = self._run(root, bins)
            self.assertEqual(rc, 0, out + err)
            self.assertEqual(len(self._vitest_calls(bins)), 1)
        self.assertIsNone(verify_ac.resolve_vitest_from_cache(shell, [
            {"file": "/p/tests/a.test.ts", "name": "shell one", "status": "passed"}],
            allow_shell=False))

    def test_the_release_lane_reads_the_spellings_the_command_reads(self) -> None:
        crit = [f'shell npx vitest run tests/a.test.ts -t "case {n}"' if n % 2
                else f'vitest tests/a.test.ts -t "case {n}"' for n in range(4)]
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            bins = self._project(root, crit, [("tests/a.test.ts", f"case {n}", "passed")
                                              for n in range(4)])
            with unittest.mock.patch.dict(os.environ, {"PATH": str(bins)}):
                res = gate._verify_acs(str(root), batch=True)
            self.assertEqual(len(self._vitest_calls(bins)), 1, self._vitest_calls(bins))
            self.assertIn("vitest batch resolved 4 of 4", res["detail"])


if __name__ == "__main__":
    unittest.main()
