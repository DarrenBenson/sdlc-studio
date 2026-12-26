"""With CI reuse configured, a criterion a green CI job on the same tree covers is recorded as
verified by reference to that run, never as executed, and the report and reconcile keep the two
apart. Reuse is off by default and off for a different tree, a red job or an uncovered file.

Run from the repo root:
    python3 -m pytest .claude/skills/sdlc-studio/scripts/tests/test_gate_ci_reuse.py
"""
from __future__ import annotations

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

gate = loader.load_script("gate")
verify_ac = loader.load_script("verify_ac")
release_cut = loader.load_script("release_cut")

NAMES = ("alpha", "beta")


def _git(root: Path, *args: str) -> str:
    out = gitutil.git(list(args), cwd=root).stdout
    return (out.decode() if isinstance(out, bytes) else out).strip()


def _fixture(root: Path, config: str = "") -> None:
    """Two stories, one per module: each names `tools/tests/test_<name>.py`, one passing test."""
    (root / "tools" / "tests").mkdir(parents=True)
    (root / "sdlc-studio" / "stories").mkdir(parents=True)
    (root / ".gitignore").write_text(".local/\n__pycache__/\n.pytest_cache/\n", encoding="utf-8")
    for i, name in enumerate(NAMES, 1):
        (root / "tools" / "tests" / f"test_{name}.py").write_text(
            "def test_ok():\n    assert True\n", encoding="utf-8")
        (root / "sdlc-studio" / "stories" / f"US{i:04d}-{name}.md").write_text(
            f"# US{i:04d}: {name}\n\n> **Status:** Done\n\n## Acceptance Criteria\n\n"
            f"### AC1: {name} works\n\n"
            f"- **Verify:** pytest tools/tests/test_{name}.py::test_ok\n", encoding="utf-8")
    if config:
        (root / "sdlc-studio" / ".config.yaml").write_text(config, encoding="utf-8")
    _git(root, "init", "-q", "-b", "main")
    _git(root, "add", "-A")
    _git(root, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "-m", "base")


ENABLED = ("gate:\n  ci_reuse:\n    enabled: true\n    jobs:\n"
           "      unit: [tools/tests/test_alpha.py]\n")


def _run(commit: str, tree: str, conclusion: str = "success", job: str = "unit",
         job_conclusion: str = "success") -> dict:
    return {"id": "9001", "commit": commit, "tree": tree, "conclusion": conclusion,
            "jobs": [{"name": job, "conclusion": job_conclusion}]}


def _lane(root: Path, runs: list[dict], full: bool = False) -> tuple[dict, list[str]]:
    """The lane's verdict and the stories it actually executed, by id."""
    ran: list[str] = []
    real = verify_ac.verify_story

    def spy(path, *a, **kw):
        ran.append(Path(path).name.split("-")[0])
        return real(path, *a, **kw)

    with mock.patch.object(verify_ac, "verify_story", spy), \
            mock.patch.object(gate, "_ci_runs", lambda _root: runs), \
            mock.patch.dict(sys.modules, {"verify_ac": verify_ac}):
        res = gate._verify_acs(str(root), batch=False, changed_only=False, record_base=True, full=full)
    return res, sorted(ran)


class CiReuseTests(unittest.TestCase):
    def _root(self, config: str = ENABLED) -> tuple[Path, str, str]:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        _fixture(root, config)
        return root, _git(root, "rev-parse", "HEAD"), _git(root, "rev-parse", "HEAD^{tree}")

    def test_covered_criterion_is_verified_by_reference_not_run(self) -> None:
        root, head, tree = self._root()
        res, ran = _lane(root, [_run(head, tree)])
        self.assertEqual(ran, ["US0002"], "the covered story's command is not executed")
        self.assertEqual(res["count"], 0, res["detail"])
        refs = res["scope"]["by_reference"]
        self.assertEqual(len(refs), 1)
        self.assertEqual((refs[0]["run"], refs[0]["commit"], refs[0]["job"]),
                         ("9001", head, "unit"))
        self.assertIn("US0001::AC1", refs[0]["criteria"])
        self.assertIn("VERIFIED BY REFERENCE", res["detail"])
        self.assertIn("9001", res["detail"])

    def test_a_different_tree_reuses_nothing(self) -> None:
        root, head, tree = self._root()
        res, ran = _lane(root, [_run(head, "0" * 40)])
        self.assertEqual(ran, ["US0001", "US0002"])
        self.assertEqual(res["scope"]["by_reference"], [])
        self.assertNotIn("VERIFIED BY REFERENCE", res["detail"])
        # A dirty tree is not the release commit's tree either.
        (root / "tools" / "tests" / "test_alpha.py").write_text(
            "def test_ok():\n    assert 1\n", encoding="utf-8")
        res, ran = _lane(root, [_run(head, tree)])
        self.assertEqual(ran, ["US0001", "US0002"])
        self.assertEqual(res["scope"]["by_reference"], [])

    def test_reference_is_reported_apart_from_executed(self) -> None:
        root, head, tree = self._root()
        res, _ran = _lane(root, [_run(head, tree)])
        self.assertEqual(res["scope"]["run"], 1, "one story executed, not two")
        self.assertEqual(res["scope"]["by_reference_acs"], 1)
        self.assertIn("1/1 executable AC(s) green", res["detail"])
        self.assertIsNone(gate.read_verify_base(str(root)),
                          "a run that executed less than all is not a recorded full verify")
        self.assertIn("1 AC(s) in 1 story/stories VERIFIED BY REFERENCE", res["detail"])
        # reconcile reads the recorded run: a sound reference passes, then fails when stale.
        self.assertEqual(gate.reference_drift(str(root)), [])
        run_file = root / gate.VERIFY_RUN_FILE
        record = gate.json.loads(run_file.read_text(encoding="utf-8"))
        self.assertEqual(len(record["by_reference"]), 1)
        record["by_reference"][0]["tree"] = "f" * 40
        run_file.write_text(gate.json.dumps(record), encoding="utf-8")
        self.assertEqual(len(gate.reference_drift(str(root))), 1, "a stale tree fails")
        record["by_reference"][0].pop("run")
        run_file.write_text(gate.json.dumps(record), encoding="utf-8")
        self.assertEqual(len(gate.reference_drift(str(root))), 1, "a missing run id fails")
        with mock.patch.object(gate, "reconcile_drift_tally",
                               lambda _r: {"count": 0, "blocked": 0, "settled": {}}):
            lane = gate._reconcile(str(root))
        self.assertEqual(lane["count"], 1, "reconcile counts the bad reference")

    def test_reuse_is_opt_in_and_needs_a_green_covering_job(self) -> None:
        root, head, tree = self._root(config="")
        res, ran = _lane(root, [_run(head, tree)])
        self.assertEqual(ran, ["US0001", "US0002"], "default config reuses nothing")
        self.assertEqual(res["scope"]["by_reference"], [])
        root, head, tree = self._root()
        for runs in ([_run(head, tree, job_conclusion="failure")],
                     [_run(head, tree, conclusion="failure")],
                     [_run(head, tree, job="lint")],
                     []):
            res, ran = _lane(root, runs)
            self.assertEqual(ran, ["US0001", "US0002"], runs)
            self.assertEqual(res["scope"]["by_reference"], [])
        res, ran = _lane(root, [_run(head, tree)])
        self.assertEqual(ran, ["US0002"], "positive control: the green covering job reuses")


class ReuseNeverHidesARedTests(unittest.TestCase):
    """A story is referred to CI only when each criterion has a verifier and each test it names
    is still defined, and the green stamp says how much of the green was taken by reference."""

    FOLDER = "gate:\n  ci_reuse:\n    enabled: true\n    jobs:\n      unit: [tools/tests]\n"
    MODULE = ("import unittest\n\n\ndef helper():\n    return 1\n\n\n"
              "class ShapeTests(unittest.TestCase):\n    def test_in(self):\n        pass\n\n\n"
              "class Empty:\n    pass\n")

    def _root(self, stories: dict[str, list[str]]) -> tuple[Path, list[dict]]:
        """The two-story fixture plus one Done story per entry, each criterion body as given."""
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        _fixture(root, self.FOLDER)
        (root / "tools" / "tests" / "test_shapes.py").write_text(self.MODULE, encoding="utf-8")
        for sid, bodies in stories.items():
            blocks = "\n".join(f"### AC{n}: part {n}\n\n- **Then** it holds\n{body}"
                               for n, body in enumerate(bodies, 1))
            (root / "sdlc-studio" / "stories" / f"{sid}-extra.md").write_text(
                f"# {sid}: extra\n\n> **Status:** Done\n\n## Acceptance Criteria\n\n{blocks}",
                encoding="utf-8")
        _git(root, "add", "-A")
        _git(root, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "-m", "stories")
        return root, [_run(_git(root, "rev-parse", "HEAD"), _git(root, "rev-parse", "HEAD^{tree}"))]

    def test_a_missing_verifier_or_test_is_run_not_referred(self) -> None:
        def verify(node: str) -> str:
            return f"- **Verify:** pytest tools/tests/{node}\n"
        ok = verify("test_alpha.py::test_ok")
        bad = {
            "US0010": [ok, ""],                                    # a criterion with no verifier
            "US0011": [ok, verify("test_alpha.py::test_gone")],    # a deleted function
            "US0012": [verify("test_gone.py::test_ok")],           # a deleted file
            "US0013": [verify("test_shapes.py::ShapeTests::test_gone")],
            "US0014": [verify("test_shapes.py::GoneTests::test_in")],
            "US0015": [verify("test_shapes.py::helper")],          # defined, but not a test
            "US0016": [verify("test_shapes.py::Empty")],           # a class holding no test
            "US0017": [ok + "- **Verified:** no - the author says it is not met\n"],
        }
        good = {
            "US0020": [ok, verify("test_beta.py::test_ok")],
            "US0021": [verify("test_shapes.py::ShapeTests::test_in")],
            "US0022": [verify("test_shapes.py::ShapeTests")],
            "US0023": [verify("test_shapes.py")],
        }
        root, runs = self._root({**bad, **good})
        with_reuse, ran = _lane(root, runs)
        self.assertEqual(ran, sorted(bad), with_reuse["detail"])
        self.assertEqual([r["story"] for r in with_reuse["scope"]["by_reference"]],
                         ["US0001", "US0002", *sorted(good)], "the positive controls are referred")
        without, ran = _lane(root, [])
        self.assertEqual(ran, sorted(["US0001", "US0002", *bad, *good]))
        self.assertGreater(without["count"], 0)
        self.assertEqual(with_reuse["count"], without["count"],
                         "reuse leaves every red the run without it finds")
        for sid in bad:
            self.assertIn(sid, without["detail"], "each bad story is red with reuse off")
            self.assertIn(sid, with_reuse["detail"], "and still red with it on")

    #: Modules whose test CI could pass over, by story: the text of tools/tests/test_<id>.py.
    PASSED_OVER = {
        "US0030": "import os, pytest\n\n\n@pytest.mark.skipif(os.getenv('CI') == 'true', reason='x')\n"
                  "def test_in():\n    assert False\n",
        "US0031": "import pytest\n\n\n@pytest.mark.skip\ndef test_in():\n    assert False\n",
        "US0032": "import unittest\n\n\n@unittest.skip('x')\nclass TestIn(unittest.TestCase):\n"
                  "    def test_in(self):\n        self.fail()\n",
        "US0033": "import unittest\n\n\nclass TestIn(unittest.TestCase):\n    def test_in(self):\n"
                  "        self.fail()\n\n    @unittest.skip('x')\n    def test_b(self):\n        pass\n",
        "US0034": "class Shape:\n    def test_in(self):\n        assert False\n",
        "US0035": "class TestIn:\n    def __init__(self):\n        pass\n\n    def test_in(self):\n"
                  "        assert False\n",
        "US0036": "from needs import SKIP_SLOW\n\n\n@SKIP_SLOW\ndef test_in():\n    assert False\n",
    }
    PASSED_OVER["US0037"] = "class TestIn:\n    __test__ = False\n\n    def test_in(self):\n        assert False\n"
    PASSED_OVER["US0041"] = ("from needs import Base\n\n\nclass TestIn(Base):\n    def test_in(self):\n"
                             "        assert False\n")
    NODE = {"US0037": "::TestIn::test_in", "US0041": "::TestIn::test_in", "US0032": "::TestIn", "US0033": "::TestIn", "US0034": "::Shape::test_in",
            "US0035": "::TestIn::test_in"}

    def test_a_test_whose_file_shows_a_skip_is_run(self) -> None:
        stories = {sid: [f"- **Verify:** pytest tools/tests/test_{sid.lower()}.py"
                         f"{self.NODE.get(sid, '::test_in')}\n"] for sid in self.PASSED_OVER}
        stories["US0038"] = ["- **Verify:** pytest tools/tests/checks.py::test_in\n"]
        stories["US0040"] = ["- **Verify:** pytest tools/tests/test_plain.py::TestPlain::test_in\n"]
        root, _runs = self._root(stories)
        tests = root / "tools" / "tests"
        for sid, text in self.PASSED_OVER.items():
            (tests / f"test_{sid.lower()}.py").write_text(text, encoding="utf-8")
        (tests / "checks.py").write_text("def test_in():\n    assert False\n", encoding="utf-8")
        (tests / "lists.py").write_text("def skip_blank(rows):\n    return [r for r in rows if r]\n",
                                        encoding="utf-8")
        (tests / "test_plain.py").write_text(
            "import lists  # noqa\n\n\nclass TestPlain:\n    def test_in(self):\n        pass\n", encoding="utf-8")

        def split() -> tuple[list[str], list[str]]:
            _git(root, "add", "-A")
            _git(root, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "--allow-empty",
                 "-m", "tests")
            runs = [_run(_git(root, "rev-parse", "HEAD"), _git(root, "rev-parse", "HEAD^{tree}"))]
            with mock.patch.object(gate, "_ci_runs", lambda _root: runs), \
                    mock.patch.dict(sys.modules, {"verify_ac": verify_ac}):
                run, refs = gate.ci_reuse_split(
                    str(root), sorted((root / "sdlc-studio" / "stories").glob("US*.md")))
            return [p.name[:6] for p in run], [r["story"] for r in refs]
        run, referred = split()
        self.assertEqual(run, sorted([*self.PASSED_OVER, "US0038"]), "checks.py is no name pytest collects")
        self.assertEqual(referred, ["US0001", "US0002", "US0040"], "the positive controls are "
                         "referred, one importing a helper that only names the word skip")
        for name, text in (("tools/tests/conftest.py", "def pytest_collection_modifyitems(items):\n    pass\n"),
                           ("conftest.py", "collect_ignore = ['tools']\n")):
            with self.subTest(settings=text):
                (root / name).write_text(text, encoding="utf-8")
                self.assertEqual(split()[1], [], f"{name} can keep a test from running")
                (root / name).unlink()
        with self.subTest(settings="unreadable"):
            (root / "conftest.py").write_bytes(b"\xff\xfe\x00")
            self.assertEqual(split()[1], [], "a conftest nobody can read may skip anything")
        (root / "conftest.py").write_text("", encoding="utf-8")  # empty, so it shows no skip
        # Settings that a filter could read as narrowing, and that narrow nothing.
        (root / "pytest.ini").write_text("[pytest]\npython_files = test_*.py\n", encoding="utf-8")
        (root / "tox.ini").write_text("[testenv]\ncommands = python -m pytest\n", encoding="utf-8")
        self.assertEqual(split()[1], ["US0001", "US0002", "US0040"], "a plain project keeps reuse")

    def test_a_file_that_cannot_be_read_as_python_is_run(self) -> None:
        root, runs = self._root({})
        path = root / "tools" / "tests" / "test_beta.py"
        for text in ("def test_ok(:\n", "def test_ok():\n    pass\n\0"):
            path.write_text(text, encoding="utf-8")
            self.assertFalse(verify_ac.story_tests_defined(
                root / "sdlc-studio" / "stories" / "US0002-beta.md", root), repr(text))
        self.assertTrue(verify_ac.story_tests_defined(
            root / "sdlc-studio" / "stories" / "US0001-alpha.md", root), "positive control")
        bare = root / "sdlc-studio" / "stories" / "US0001-alpha.md"
        bare.write_text("# US0001: alpha\n\n> **Status:** Done\n", encoding="utf-8")
        self.assertFalse(verify_ac.story_tests_defined(bare, root), "no criterion, nothing to refer")

    #: Skips no reading of the test file finds, by story: (file under the root, its text).
    HIDDEN = {
        "US0050": ("tools/tests/test_us0050.py",
                   "from needs import live\n\n\n@live\ndef test_in():\n    assert False\n"),
        "US0051": ("tools/tests/test_us0051.py", "def test_in():\n    assert False\n\n\ndel test_in\n"),
        "US0052": ("tools/tests/build/test_us0052.py", "def test_in():\n    assert False\n"),
        "US0053": ("tools/tests/test_us0053.py", "from needs import *  # noqa\n\n\ndef test_in():\n"
                                                 "    assert False\n"),
    }

    def test_a_full_verify_takes_nothing_by_reference(self) -> None:
        root, _runs = self._root({sid: [f"- **Verify:** pytest {rel}::test_in\n"]
                                  for sid, (rel, _text) in self.HIDDEN.items()})
        for rel, text in (*self.HIDDEN.values(), ("tools/tests/needs.py", "import pytest\n\nlive = pytest.mark.skipif(True, reason='x')\n")):
            (root / rel).parent.mkdir(exist_ok=True)
            (root / rel).write_text(text, encoding="utf-8")
        _git(root, "add", "-A")
        _git(root, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "-m", "hidden")
        runs = [_run(_git(root, "rev-parse", "HEAD"), _git(root, "rev-parse", "HEAD^{tree}"))]
        res, ran = _lane(root, runs)
        self.assertEqual(ran, [], "positive control: without --full CI's word is taken for all")
        res, ran = _lane(root, runs, full=True)
        self.assertEqual(ran, ["US0001", "US0002", *sorted(self.HIDDEN)])
        self.assertEqual(res["scope"]["by_reference"], [])
        self.assertEqual(res["count"], len(self.HIDDEN), res["detail"])
        for option in ("addopts = -m 'not slow'", "addopts = --ignore=tools", "norecursedirs = tools"):
            with self.subTest(option=option):
                (root / "pytest.ini").write_text(f"[pytest]\n{option}\n", encoding="utf-8")
                self.assertFalse(verify_ac.story_tests_defined(
                    root / "sdlc-studio" / "stories" / "US0001-alpha.md", root))

    def test_the_stamp_carries_the_reference_count(self) -> None:
        def tag(root: Path) -> tuple[bool, str]:
            with mock.patch.object(release_cut, "forge_ci_state",
                                   lambda _r, _c: ("success", "CI passed")):
                return release_cut.tag_check(root, "HEAD")
        ok = "- **Verify:** pytest tools/tests/test_alpha.py::test_ok\n"
        root, runs = self._root({"US0010": [ok, ok]})
        res, ran = _lane(root, runs)
        self.assertEqual((res["count"], ran), (0, []), res["detail"])
        self.assertIn("0 criteria ran: a green CI run covers 3 story/stories [", res["detail"])
        self.assertRegex(res["detail"], r"VERIFY MODE: changed-only, 4 AC\(s\) not run, 4 of them taken by reference\.")
        release_cut.record_green(root, "HEAD")
        stamp = release_cut.green_stamp(root)
        self.assertEqual((stamp["by_reference_acs"], stamp["by_reference_runs"]), (4, ["9001"]),
                         "criteria are counted, not the three stories")
        allowed, reason = tag(root)
        self.assertFalse(allowed, "a run that took a reference is never a full one")
        self.assertIn("CHANGED-ONLY", reason)
        # An older gate recorded such a run as full, beside its count.
        stamp["verify_mode"] = "full"
        release_cut._green_path(root).write_text(gate.json.dumps(stamp), encoding="utf-8")
        allowed, reason = tag(root)
        self.assertFalse(allowed, "CI may have skipped a test it took by reference")
        self.assertIn("4 AC(s) verified by reference to CI run 9001, not executed", reason)
        self.assertIn("gate.py --release --full", reason)
        # A red run is no green to record, and the stamp that stood is left as it was.
        record = root / release_cut.VERIFY_RUN_REL
        kept = record.read_text(encoding="utf-8")
        record.write_text(gate.json.dumps({**gate.json.loads(kept), "count": 2}), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "was red .2 finding"):
            release_cut.record_green(root, "HEAD")
        self.assertEqual(release_cut.green_stamp(root), stamp)
        # Another commit's red is not this one's, and a gate passed elsewhere is not this record's.
        record.write_text(gate.json.dumps({**gate.json.loads(kept), "count": 2, "commit": "0" * 40}),
                          encoding="utf-8")
        release_cut.record_green(root, "HEAD")
        self.assertEqual(release_cut.green_stamp(root), {"commit": stamp["commit"]})
        # The other machine ran the full gate, so its green is a tag's green, also in a clone that
        # keeps a base for its own changed-only verify and refuses a stamp with no mode.
        base = root / release_cut.VERIFY_BASE_REL
        for red in (0, 2):
            base.write_text(gate.json.dumps({"commit": stamp["commit"]}), encoding="utf-8")
            record.write_text(gate.json.dumps({**gate.json.loads(kept), "count": red}), encoding="utf-8")
            with mock.patch("builtins.print"):
                self.assertEqual(release_cut.main(["--root", str(root), "record-green", "--elsewhere",
                                                   "--commit", "HEAD"]), 0)
            self.assertEqual(release_cut.green_stamp(root),
                             {"commit": stamp["commit"], "verify_mode": "full"})
            allowed, reason = tag(root)
            self.assertTrue(allowed, reason)
        base.unlink()
        record.write_text(kept, encoding="utf-8")
        # An older stamp holds no count: the verdict is the one it always gave.
        for key in ("by_reference_acs", "by_reference_runs"):
            del stamp[key]
        release_cut._green_path(root).write_text(gate.json.dumps(stamp), encoding="utf-8")
        allowed, reason = tag(root)
        self.assertTrue(allowed, reason)
        self.assertNotIn("by reference", reason)
        # A run that executed everything stamps a zero, and the verdict names no reference.
        res, ran = _lane(root, [])
        self.assertEqual((res["count"], len(ran)), (0, 3), res["detail"])
        release_cut.record_green(root, "HEAD")
        self.assertEqual(release_cut.green_stamp(root)["by_reference_acs"], 0)
        allowed, reason = tag(root)
        self.assertTrue(allowed, reason)
        self.assertNotIn("by reference", reason)


class EveryVerifierFormTests(unittest.TestCase):
    def test_a_story_whose_lines_name_covered_files_is_referred(self) -> None:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        lines = {
            "US0001": "pytest -q -k ok tools/tests/test_alpha.py",
            "US0002": 'vitest web/a.test.ts -t "adds"',
            "US0003": 'shell npx vitest run web/a.test.ts -t "adds"',
            "US0004": 'jest web/a.test.ts -t "adds"',
            "US0005": 'vitest -t "adds"',                      # names no file
            "US0006": 'vitest web/a.test.ts -t "missing"',     # no such test
            "US0007": 'vitest web/skip.test.ts -t "adds"',     # a skip in sight
            "US0008": "pytest -k nothing tools/tests/test_alpha.py",
            "US0009": "pytest -m slow tools/tests/test_alpha.py",
            "US0010": 'vitest a.test.ts -t "adds"',            # also selects an uncovered file
            "US0011": 'vitest py/a.test.ts -t "adds"',         # only a pytest job runs that folder
            "US0012": 'vitest odd/a.test.ts -t "adds"',        # a runner nobody knows
            "US0013": "pytest -k nothing -k ok tools/tests/test_alpha.py",      # the last -k counts
            "US0014": "pytest -k ok -k nothing tools/tests/test_alpha.py",
        }
        _fixture(root, "gate:\n  ci_reuse:\n    enabled: true\n    jobs:\n"
                       "      unit: [tools/tests, py]\n"
                       "      web: {paths: [web/a.test.ts, web/skip.test.ts], runner: vitest}\n"
                       "      old: {paths: [web], runner: jest}\n"
                       "      odd: {paths: [odd], runner: mocha}\n")
        for sid, line in lines.items():
            (root / "sdlc-studio" / "stories" / f"{sid}-form.md").write_text(
                f"# {sid}: x\n\n> **Status:** Done\n\n## Acceptance Criteria\n\n"
                f"### AC1: x\n\n- **Verify:** {line}\n", encoding="utf-8")
        for folder in ("web", "other", "py", "odd"):
            (root / folder).mkdir()
        test = "describe('sum', () => {\n  it('adds two', () => {})\n})\n"
        for folder in ("py", "odd"):
            (root / folder / "a.test.ts").write_text(test, encoding="utf-8")
        (root / "web" / "a.test.ts").write_text(test, encoding="utf-8")
        (root / "web" / "skip.test.ts").write_text(test + "it.skip('later')\n",
                                                   encoding="utf-8")
        (root / "other" / "a.test.ts").write_text(test, encoding="utf-8")
        (root / "other" / "a.test.ts").rename(root / "other" / "ba.test.ts")
        _git(root, "add", "-A")
        _git(root, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "-m", "forms")
        tree = _git(root, "rev-parse", "HEAD^{tree}")
        runs = [{**_run(_git(root, "rev-parse", "HEAD"), tree), "jobs": [
            {"name": job, "conclusion": "success"} for job in ("unit", "web", "old", "odd")]}]
        stories = sorted((root / "sdlc-studio" / "stories").glob("US*-form.md"))
        with mock.patch.object(gate, "_ci_runs", lambda _root: runs), \
                mock.patch.dict(sys.modules, {"verify_ac": verify_ac}):
            _run_these, refs = gate.ci_reuse_split(str(root), stories)
        self.assertEqual([r["story"] for r in refs], ["US0001", "US0002", "US0003", "US0004", "US0013"])

    def test_a_title_counts_only_where_the_runner_would_run_it(self) -> None:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        _git(root, "init", "-q")

        def named(text: str, config: str = "", file: str = "web/a.test.ts") -> bool:
            for rel, body in ((file, text), ("vitest.config.ts", config)):
                (root / rel).parent.mkdir(parents=True, exist_ok=True)
                (root / rel).write_text(body, encoding="utf-8")
            return story_reach.Project(root).test_named([file], "adds two")
        plain = "it('adds two', () => { if (x) return })\n"
        for text in (plain, "import { it, vi } from 'vitest'\n" + plain, "test(`adds two`, async () => {})\n",
                     "describe('sum', () => {\n  const f = (a) => a / 2 // half\n  " + plain + "})\n",
                     "describe('adds', function () {\n  describe('x', () => {})\n  it('two', () => {})\n})\n",
                     "// it is about sums\nconst r = /['\"]it\\(/\n" + plain):
            with self.subTest(text=text):
                self.assertTrue(named(text))
        for text in ("// it('adds two', () => {})\n", "/* it('adds two', () => {}) */\n", "// adds two\n" + plain,
                     "const s = \"it('adds two', f)\"\n", "const s = `\n" + plain + "`\n", "it('adds', f)\n",
                     "it.skip('adds two', f)\n", "it.todo('adds two')\n", plain + "it.only('x', f)\n",
                     "describe.skip('x', () => {\n  " + plain + "})\n", "xit('adds two', f)\n",
                     "if (process.env.LIVE) {\n  " + plain + "}\n", "if (LIVE) " + plain, "LIVE && " + plain,
                     "LIVE ? " + plain[:-1] + " : 0\n", "describe('x', () => {\n  if (CI) return\n  " + plain + "})\n",
                     "for (const x of []) {\n  " + plain + "}\n", "[].forEach(() => {\n  " + plain + "})\n",
                     "function later() {\n  " + plain + "}\n", "import { it } from './mine'\n" + plain,
                     "import { xit as it } from 'vitest'\n" + plain, "const it = noop\n" + plain,
                     "it.each([])('adds two', f)\n", "describe('adds two', () => {})\n", "it(title, f)\nx('adds two')\n",
                     "suite.it('adds two', f)\n", "const s = 'open\n" + plain):
            with self.subTest(text=text):
                self.assertFalse(named(text))
        for config in ("export default { test: { exclude: ['web/**'] } }\n", "export default { ...base }\n",
                       "export default { test: { include: [x] } }\n", "export default { test: { dir: 'x' } }\n",
                       "export default ({ mode }) => ({})\n"):
            with self.subTest(config=config):
                self.assertFalse(named(plain, config))
        self.assertTrue(named(plain, "export default { test: { environment: 'jsdom' } }\n"))
        for file in ("web/a.ts", "dist/a.test.ts", ".cache/a.test.ts"):
            with self.subTest(file=file):
                self.assertFalse(named(plain, file=file), "no runner collects it by its defaults")


if __name__ == "__main__":
    unittest.main()
