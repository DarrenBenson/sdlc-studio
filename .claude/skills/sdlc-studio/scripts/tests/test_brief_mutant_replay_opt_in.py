"""US1365: a review brief replays the author's recorded mutants only when `review.mutant_replay`
is on (D0670).

By default `critic.py brief` carries no section of the author's recorded mutants and starts no
mutation runner, for a first review and for the plain re-review `lane land` writes after a
repair; `review.mutant_replay: on` restores the replay, and any other value refuses the brief by
name. The author's self-check still keeps its mutant list, so the replay can be turned on later.

Driven through `mutation.py` and `critic.py`'s entry points in a throwaway git repository. The
fixture's test module writes a marker file outside the repository when it is imported, so a
mutation runner started by the brief, which runs that module in its scratch copy, leaves the
marker behind; a brief that starts none leaves none.
"""
# test-census-subject: .claude/skills/sdlc-studio/scripts/critic.py
from __future__ import annotations

import json
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gitutil  # noqa: E402
import loader  # noqa: E402

SCRIPTS = Path(__file__).resolve().parent.parent
SKILL = SCRIPTS.parent
CRITIC = SCRIPTS / "critic.py"
critic = loader.load_script("critic")
UNIT = "US0101"
TEST = "tests/test_widget.py::test_w"
CARD = ("<!-- role: {role} -->\n# {name} - {title} amigo\n\ncharter\n\n## Lens\n\nx\n\n"
        "## Pushes Back When\n\nx\n\n## Shadow\n\nx\n")
EDITS = [{"mutant": "w returns 2", "file": "src/widget.py", "old": "return 1",
          "new": "return 2", "test": TEST}]
CLAIMS = [{"surface": "commit message", "claim": "w returns 1", "ruling": "TRUE"},
          {"surface": "comments", "claim": "w is new", "ruling": "TRUE"}]
VERDICT = ("VERDICT: REJECT\nISSUES: [new] w returns the wrong value at src/widget.py:2\n"
           "BLOCKING: [new] w returns the wrong value\n")
RE_REVIEW = "--- RE-REVIEW (rejoinder) ---"


def _write(root: Path, rel: str, body: str) -> None:
    path = root / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(body, encoding="utf-8")


def _commit(root: Path, message: str) -> None:
    gitutil.git(["add", "-A"], cwd=root)
    gitutil.git(["commit", "-qm", message], cwd=root)


def _run(script: Path, root: Path, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, "-B", str(script), *args, "--root", str(root)],
                          capture_output=True, text=True, timeout=600, env=gitutil.git_env(),
                          cwd=str(root), check=False)


def _brief(root: Path) -> subprocess.CompletedProcess:
    return _run(CRITIC, root, "brief", "--unit", UNIT, "--seat", "qa")


def _reject(root: Path, first: subprocess.CompletedProcess) -> None:
    """Record a REJECT of the first brief through its own footer's record command, into the
    verdict file that brief issued."""
    tail = first.stdout[first.stdout.rindex(critic._RETURN_CONTRACT):]  # noqa: SLF001
    path = next(Path(ln.strip()) for ln in tail.splitlines() if ln.strip().endswith(".txt"))
    path.write_text(f"UNIT: {UNIT}\nBRIEF: {path.stem}\n{VERDICT}", encoding="utf-8")
    m = re.search(r"record the verdict with:\s+critic\.py (record .*)$", first.stderr, re.M)
    assert m, first.stderr
    argv = shlex.split(m.group(1))
    for flag in ("--reviewer", "--author"):
        if flag in argv:
            del argv[argv.index(flag):argv.index(flag) + 2]
    rec = _run(CRITIC, root, *argv, "--reviewer", "qa-seat", "--author", "builder")
    assert rec.returncode == 0, rec.stderr


class BriefMutantReplayOptInTests(unittest.TestCase):

    @classmethod
    def setUpClass(cls) -> None:
        cls._tmp = tempfile.TemporaryDirectory()
        work = Path(cls._tmp.name)
        cls.base, cls.marker = work / "repo", work / "runner-ran"
        root = cls.base
        _write(root, ".gitignore", "sdlc-studio/.local/\n__pycache__/\n")
        _write(root, "src/widget.py", "def w():\n    return 1\n")
        _write(root, "tests/test_widget.py",
               f"from pathlib import Path\n\nfrom src.widget import w\n\n"
               f"Path({str(cls.marker)!r}).write_text('ran', encoding='utf-8')\n\n\n"
               f"def test_w():\n    assert w() == 1\n")
        _write(root, "sdlc-studio/personas/seats/qa.md",
               CARD.format(role="qa", name="Sam", title="QA"))
        _write(root, f"sdlc-studio/stories/{UNIT}-widget.md",
               f"# {UNIT}: widget\n\n> **Status:** Review\n> **Points:** 2\n> **Epic:** EP0001\n"
               f"> **Affects:** src/widget.py, tests/test_widget.py\n\n"
               f"## Acceptance Criteria\n\n### AC1: w returns 1\n- **Verify:** pytest {TEST}\n")
        gitutil.git(["init", "-q"], cwd=root)
        _commit(root, "chore: base")
        critic.run_state.open_run(root, batch=[UNIT], goal="deliver the widget")
        _write(root, "src/widget.py", "def w():\n    return 1\n\n\nDELIVERED = 2\n")
        _commit(root, f"feat({UNIT}): the widget is delivered")
        (work / "edits.json").write_text(json.dumps(EDITS), encoding="utf-8")
        (work / "claims.json").write_text(json.dumps(CLAIMS), encoding="utf-8")
        ran = _run(SCRIPTS / "mutation.py", root, "run", "--edits", str(work / "edits.json"),
                   "--scope", UNIT, "--report", str(work / "report.json"))
        assert ran.returncode == 0 or (work / "report.json").is_file(), ran.stderr
        rec = _run(CRITIC, root, "self-check", "record", "--unit", UNIT, "--claims",
                   str(work / "claims.json"), "--mutants-from", str(work / "report.json"),
                   "--author", "builder")
        assert rec.returncode == 0, rec.stderr
        assert critic.recorded_mutants(root, UNIT), "premise: the self-check kept no mutant list"

    @classmethod
    def tearDownClass(cls) -> None:
        cls._tmp.cleanup()

    def _copy(self, replay: str | None) -> Path:
        """A copy of the fixture, its config setting `review.mutant_replay: <replay>` (none set
        when None), and no runner marker."""
        d = tempfile.mkdtemp(prefix="us1365_")
        self.addCleanup(shutil.rmtree, d, True)
        root = Path(d) / "repo"
        shutil.copytree(self.base, root, symlinks=True)
        if replay is not None:
            _write(root, "sdlc-studio/.config.yaml", f"review:\n  mutant_replay: {replay}\n")
        self.marker.unlink(missing_ok=True)
        return root

    def _repair(self, root: Path) -> None:
        """The REJECT's paperwork, then a repair commit changing src/widget.py, so the plain
        brief is the re-review `lane land` writes, the brief's second replay site."""
        _commit(root, f"docs({UNIT}): record the REJECT")
        _write(root, "src/widget.py", "def w():\n    return 1\n\n\nDELIVERED = 2\nREPAIRED = 3\n")
        _commit(root, f"fix({UNIT}): the widget is repaired")

    def test_by_default_a_brief_replays_nothing(self) -> None:
        """AC1. Mutants: either replay site in `cmd_brief` left ungated; the default read as on;
        the replay started and only its section dropped."""
        root = self._copy(None)
        first = _brief(root)
        self.assertEqual(0, first.returncode, first.stderr)
        self.assertIn(critic._RETURN_CONTRACT, first.stdout, "premise: no brief was printed")  # noqa: SLF001
        self.assertNotIn(critic.AUTHOR_MUTANTS_HEADING, first.stdout)
        self.assertNotIn("replayed now", first.stdout)
        self.assertFalse(self.marker.exists(), "the first brief started the mutation runner")
        _reject(root, first)
        self._repair(root)
        again = _brief(root)
        self.assertEqual(0, again.returncode, again.stderr)
        self.assertIn(RE_REVIEW, again.stdout, "premise: the plain brief is not the re-review")
        self.assertNotIn(critic.AUTHOR_MUTANTS_HEADING, again.stdout)
        self.assertFalse(self.marker.exists(), "the re-review brief started the mutation runner")
        self.assertTrue(critic.recorded_mutants(root, UNIT),
                        "the self-check's kept mutant list was dropped")
        # a brief that replays nothing never reads the kept list, so a malformed one
        # does not refuse it
        critic.author_mutants_path(root, UNIT).write_text("{not json", encoding="utf-8")
        unread = _brief(root)
        self.assertEqual(0, unread.returncode, unread.stderr)
        self.assertNotIn("malformed", unread.stderr)

    def test_with_mutant_replay_on_the_brief_replays_and_a_bad_value_is_refused(self) -> None:
        """AC2. Mutants: the replay dropped altogether; `on` (which YAML reads as True) read as
        off; the re-review site left off under `on`; an unknown value read as off, or refused
        without naming the key or the values it accepts."""
        root = self._copy("on")
        first = _brief(root)
        self.assertEqual(0, first.returncode, first.stderr)
        self.assertIn(critic.AUTHOR_MUTANTS_HEADING, first.stdout)
        self.assertRegex(first.stdout, r"- w returns 2: src/widget\.py against "
                                       r"tests/test_widget\.py::test_w - recorded killed, "
                                       r"replayed killed")
        self.assertTrue(self.marker.exists(), "the replay never started the mutation runner")
        _reject(root, first)
        self._repair(root)
        self.marker.unlink(missing_ok=True)
        again = _brief(root)
        self.assertEqual(0, again.returncode, again.stderr)
        self.assertIn(RE_REVIEW, again.stdout, "premise: the plain brief is not the re-review")
        self.assertIn(critic.AUTHOR_MUTANTS_HEADING, again.stdout)
        self.assertTrue(self.marker.exists(), "the re-review's replay started no runner")

        for bad in ("maybe", "always"):
            with self.subTest(value=bad):
                root = self._copy(bad)
                refused = _brief(root)
                self.assertNotEqual(0, refused.returncode, f"`{bad}` was read as a mode")
                self.assertEqual("", refused.stdout, "a refused brief reached stdout")
                self.assertIn("review.mutant_replay is set in ", refused.stderr)
                self.assertNotIn(bad, refused.stderr)
                self.assertIn("off, on", refused.stderr)
                self.assertFalse(self.marker.exists(), f"`{bad}` started the runner")

    def test_the_setting_is_documented_with_its_default(self) -> None:
        """AC3. Mutants: the defaults' key dropped or set on; the configuration row, its default
        or what `on` does dropped; the catalogue's brief entry still replaying in every brief;
        the code's default drifting from the page's."""
        import yaml  # noqa: PLC0415 - PyYAML is the skill's one required package
        text = (SKILL / "templates" / "config-defaults.yaml").read_text(encoding="utf-8")
        self.assertIs(False, yaml.safe_load(text)["review"]["mutant_replay"])
        self.assertRegex(text, r"(?m)^  mutant_replay: off$")
        self.assertEqual("off", critic.MUTANT_REPLAY_DEFAULT)
        config = (SKILL / "reference-config.md").read_text(encoding="utf-8")
        row = next((ln for ln in config.splitlines()
                    if ln.startswith("| `review.mutant_replay` |")), "")
        self.assertTrue(row, "reference-config.md has no review.mutant_replay row")
        self.assertIn("| `off` |", row)
        self.assertRegex(row, r"`on`[^|]*replays[^|]*mutation runner")
        catalogue = " ".join((SKILL / "reference-scripts-review.md")
                             .read_text(encoding="utf-8").split())
        self.assertRegex(catalogue, r"replays the author's recorded mutants[^.]*only when "
                                    r"`review\.mutant_replay` is `on`")


if __name__ == "__main__":
    unittest.main()
