"""The release verify lane resolves file-scoped vitest criteria from one batched run, falls
back to a run of their own where the batch cannot answer, and both paths give one verdict.

A stub `npx` on PATH logs each call, so the tests count real subprocess spawns.

Run from the repo root:
    python3 -m pytest .claude/skills/sdlc-studio/scripts/tests/test_gate_vitest_batch.py
"""
from __future__ import annotations

import json
import os
import re
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import loader  # noqa: E402

gate = loader.load_script("gate")

SKILL = Path(__file__).resolve().parents[2]

STUB = """#!/bin/sh
echo "$*" >> "$STUB_LOG"
case "$*" in
  *--reporter=json*)
    [ "$STUB_BATCH_FAILS" = 1 ] && exit 2
    cat "$STUB_JSON"
    exit 0 ;;
esac
case "$*" in
  *red*) echo " Tests  1 failed (1)"; exit 1 ;;
  *skip*|*missing*) echo " Tests  1 skipped (1)"; exit 0 ;;
esac
echo " Tests  1 passed (1)"
exit 0
"""

#: name -> status, in the shape `vitest --reporter=json` prints
TESTS = {"passes fine": "passed", "goes red": "failed", "is skipped": "skipped"}
CRITERIA = {
    "passes fine": "passes fine",
    "goes red": "goes red",
    "is skipped": "is skipped",
    "is missing": "is missing",
}


def _story(root: Path, names: list[str]) -> None:
    body = "# US0001: x\n\n> **Status:** Done\n\n## Acceptance Criteria\n\n"
    for i, name in enumerate(names, 1):
        body += (f"### AC{i}: {name}\n\n"
                 f"- **Verify:** vitest src/a.test.ts -t \"{name}\"\n\n")
    stories = root / "sdlc-studio" / "stories"
    stories.mkdir(parents=True, exist_ok=True)
    (stories / "US0001-x.md").write_text(body, encoding="utf-8")


class GateVitestBatchTests(unittest.TestCase):
    def _lane(self, names, batch=True, batch_fails=False, tests=TESTS):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d) / "proj"
            bin_dir = Path(d) / "bin"
            bin_dir.mkdir()
            root.mkdir()
            (bin_dir / "npx").write_text(STUB, encoding="utf-8")
            # asked which reporters the project has
            (bin_dir / "node").write_text("#!/bin/sh\necho 'reporters=[\"default\"]'\n",
                                          encoding="utf-8")
            for stub in ("npx", "node"):
                (bin_dir / stub).chmod(0o755)
            log = Path(d) / "log"
            log.touch()
            data = {"testResults": [{"name": str(root / "src" / "a.test.ts"),
                                     "assertionResults": [
                                         {"fullName": n, "title": n, "status": s}
                                         for n, s in tests.items()]}]}
            (Path(d) / "out.json").write_text(json.dumps(data), encoding="utf-8")
            _story(root, names)
            env = {"PATH": f"{bin_dir}:/usr/bin:/bin", "STUB_LOG": str(log),
                   "STUB_JSON": str(Path(d) / "out.json"),
                   "STUB_BATCH_FAILS": "1" if batch_fails else "0"}
            with mock.patch.dict(os.environ, env):
                res = gate._verify_acs(str(root), batch=batch)
            calls = log.read_text(encoding="utf-8").splitlines()
        return res, calls

    def test_the_release_lane_runs_vitest_once_for_what_the_batch_answers(self) -> None:
        res, calls = self._lane(["passes fine", "goes red"])
        batched = [c for c in calls if "--reporter=json" in c]
        alone = [c for c in calls if "--reporter=json" not in c and " jest " not in f" {c} "]
        self.assertEqual(len(batched), 2, calls)
        self.assertNotIn(" -t ", batched[0])
        self.assertTrue(batched[1].endswith(" src/a.test.ts -t goes red"), batched)
        self.assertEqual(alone, [], "the batch answered both; only the red one runs again, alone, "
                                    "and each test's own status is read again")
        self.assertIn("2 executable AC(s)", res["detail"])
        self.assertIn("vitest batch resolved 2 of 2", res["detail"])
        self.assertIn("goes red", res["detail"], "a red answer from the batch is still red")

    def test_an_unanswered_criterion_falls_back_to_its_own_run(self) -> None:
        res, calls = self._lane(["passes fine", "is missing"])
        alone = [c for c in calls if "--reporter=json" not in c and " jest " not in f" {c} "]
        self.assertEqual(len(alone), 2, calls)       # its own run, then the retry of a red
        self.assertTrue(all("is missing" in c for c in alone), alone)
        self.assertTrue(res["blocking"], "the missing criterion ran alone and read red")
        self.assertIn("vitest batch resolved 1 of 2", res["detail"])
        # the batch itself fails: every criterion runs alone, a red one stays red
        res, calls = self._lane(["passes fine", "goes red"], batch_fails=True)
        alone = [c for c in calls if "--reporter=json" not in c and " jest " not in f" {c} "]
        self.assertEqual(len(alone), 3, calls)       # both, then the red one again
        self.assertTrue(res["blocking"])
        self.assertIn("goes red", res["detail"])
        # positive control: with every criterion green and the batch failed, the lane is green
        res, _ = self._lane(["passes fine"], batch_fails=True)
        self.assertEqual(res["count"], 0, res["detail"])

    def test_the_batch_and_the_per_criterion_verdicts_agree(self) -> None:
        names = ["passes fine", "goes red", "is skipped", "is missing"]
        on, on_calls = self._lane(names, batch=True)
        off, off_calls = self._lane(names, batch=False)
        self.assertFalse([c for c in off_calls if "--reporter=json" in c])
        self.assertTrue([c for c in on_calls if "--reporter=json" in c])

        def facts(res):
            m = re.search(r"(\d+) executable", res["detail"])
            ids = sorted(set(re.findall(r"US0001::AC\d", res["detail"])))
            return res["blocking"], res["count"], m.group(1), ids

        self.assertEqual(facts(on), facts(off))
        self.assertEqual(facts(on)[3], ["US0001::AC2", "US0001::AC3", "US0001::AC4"])

    def test_the_gate_help_names_the_vitest_batch(self) -> None:
        text = (SKILL / "help" / "gate.md").read_text(encoding="utf-8")
        flat = " ".join(text.split())
        self.assertRegex(flat, r"one batched vitest run")
        self.assertIn("vitest <file> -t \"<name>\"", text)
        self.assertRegex(flat, r"falls? back to .{0,40}own (run|subprocess)")


if __name__ == "__main__":
    unittest.main()
