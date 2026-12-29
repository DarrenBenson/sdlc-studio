"""`sprint drive` walks one unit's lane from build to paperwork and stops with a decision record.

Every case drives `sprint.py drive` through `sprint.main` against a throwaway repository with an
open run, a stub pre-commit hook and a stub `claude` CLI on PATH. As a builder the stub stages the
unit's files and its hand-in in the lane's worktree; as a reviewer, given a brief naming a verdict
file, it writes the verdict its spec names there (an APPROVE unless told otherwise). Both print the
captured Claude Code usage (`fixtures/harness_usage/claude.json`), so every lane is metered, and
both log each session. `lane run`, `lane land`, `critic.py`, `lane accept`, `verify_ac.py`,
`transition.py` and the paperwork commit all run for real. HOME, XDG_DATA_HOME and
CLAUDE_CONFIG_DIR point into the fixture, never at the operator's harness store.
"""
from __future__ import annotations

import contextlib
import io
import json
import os
import re
import sys
import tempfile
import unittest
import unittest.mock
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gitutil
import loader

SCRIPTS = Path(__file__).resolve().parent.parent
SKILL = SCRIPTS.parent
sys.path.insert(0, str(SCRIPTS))
from lib import drive, run_state  # noqa: E402

critic = loader.load_script("critic")
sprint = loader.load_script("sprint")

A, B, C = "US0101", "US0102", "US0103"
USAGE = Path(__file__).resolve().parent / "fixtures" / "harness_usage" / "claude.json"
HOOK = """#!/bin/sh
git rev-parse --show-toplevel >> "{log}"
if [ -f "{late}" ]; then
  mkdir -p src && mv "{late}" src/loose.py
fi
if [ -f "{refuse}" ]; then
  i=1
  while [ $i -le 60 ]; do echo "stub hook line $i" >&2; i=$((i+1)); done
  exit 1
fi
{sleep}
exit 0
"""
STUB = """#!{python}
import json, os, re, subprocess, sys, time
from pathlib import Path
GENV = {{k: v for k, v in os.environ.items() if k not in {locating!r}}}
argv = sys.argv[1:]
prompt = argv[argv.index("-p") + 1]
spec = json.loads(Path(os.environ["DRIVE_STUB_SPEC"]).read_text())
log = Path(os.environ["DRIVE_STUB_LOG"])
usage = Path(os.environ["DRIVE_STUB_USAGE"]).read_text()

def note(**event):
    event["at"] = time.time()
    with log.open("a") as fh:
        fh.write(json.dumps(event) + "\\n")

found = re.findall(r"^(/.*/sdlc-studio/reviews/verdicts/.+\\.txt)\\nUNIT: (\\S+)\\nBRIEF: (\\S+)\\s*$",
                   prompt, re.M)
if found:
    path, unit, stem = found[-1]
    verdict = spec.get(unit, {{}}).get("verdict") or "VERDICT: APPROVE\\nISSUES: none\\nBLOCKING: none\\n"
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_text(f"UNIT: {{unit}}\\nBRIEF: {{stem}}\\n{{verdict}}")
    note(role="review", unit=unit)
    print(usage)
    sys.exit(0)
unit = re.search(r"^Unit: (\\S+)", prompt, re.M).group(1)
mine = spec[unit]
probe = Path(mine["probe"]).read_text() if mine.get("probe") else None

def seen(other, event):
    if not log.exists():
        return False
    rows = [json.loads(ln) for ln in log.read_text().splitlines() if ln.strip()]
    return any(r.get("unit") == other and (r.get("event") == event or r.get("role") == event)
               for r in rows)

# `late`: seconds before this build announces its start; `wait_for`: a rendezvous, the build
# parks until {{unit, event}} is in the log (event: start, end or review), or `bound` seconds pass and it goes on regardless
time.sleep(mine.get("late", 0))
note(role="build", unit=unit, event="start", probe=probe)
rule = mine.get("wait_for")
if rule:
    give_up = time.time() + rule.get("bound", 120)
    while not seen(rule["unit"], rule["event"]) and time.time() < give_up:
        time.sleep(0.05)
time.sleep(mine.get("sleep", 0))
for rel, body in mine["files"].items():
    Path(rel).parent.mkdir(parents=True, exist_ok=True)
    Path(rel).write_text(body)
    subprocess.run(["git", "add", "--", rel], check=True, env=GENV)
for rel, body in mine.get("loose", {{}}).items():
    Path(rel).parent.mkdir(parents=True, exist_ok=True)
    Path(rel).write_text(body)
lane = Path("sdlc-studio/.local/lane")
lane.mkdir(parents=True, exist_ok=True)
(lane / "commit-msg.txt").write_text(f"feat({{unit}}): {{unit}} lands\\n")
claims = [{{"surface": "commit message", "claim": "it lands", "ruling": "TRUE"}},
          {{"surface": f"changelog.d/{{unit}}.md", "claim": "it lands", "ruling": "TRUE"}}]
(lane / f"{{unit}}-claims.json").write_text(json.dumps(claims))
(lane / f"{{unit}}-mutants.json").write_text("[]")
note(role="build", unit=unit, event="end")
print(usage)
"""
REJECT = ("VERDICT: REJECT\nISSUES: [new] the gate lets a red unit through\n"
          "BLOCKING: [new] the gate lets a red unit through\n")


def _write(root: Path, rel: str, body: str) -> Path:
    path = root / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(body, encoding="utf-8")
    return path


def _git(cwd: Path, *args: str) -> str:
    return gitutil.git(list(args), cwd, text=True).stdout.strip()


def stops_named(text: str) -> set[str]:
    """The stops a page lists in its `five points only` sentence, each `a <stop>`."""
    flat = " ".join(text.split())
    found = re.search(r"five points only[^:]*:\s*(.+?)\.(?:\s|$)", flat)
    if not found:
        return set()
    items = re.split(r",\s*|\s+and\s+|\s+or\s+", re.sub(r"\([^)]*\)", "", found.group(1)))
    return {" ".join(item.split()) for item in items if item.strip()}


class _DriveFixture(unittest.TestCase):
    """The repository, its open run, its stub hook and its stub harness."""

    #: unit -> its Affects
    UNITS = {A: ["src/a.py"]}
    WAVES: list | None = None
    STATUS = "Ready"
    HOOK_SLEEP = 0

    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.base = base = Path(self._tmp.name).resolve()
        self.root = root = base / "repo"
        self.log, self.refuse = base / "hook.log", base / "refuse"
        #: moved into the checkout as src/loose.py by the next commit's hook, once
        self.late = base / "late-loose"
        self.spec_path, self.stub_log = base / "spec.json", base / "stub.log"
        _write(root, ".gitignore", "sdlc-studio/.local/\n")
        for rel in ("src/a.py", "src/b.py", "src/c.py", "src/shared.py"):
            _write(root, rel, f"{Path(rel).stem.upper()} = 1\n")
        _write(root, "sdlc-studio/personas/seats/qa.md", "<!-- role: qa -->\n# Sam\n\ncharter\n\n## Lens\n\nx\n\n## Pushes Back When\n\nx\n\n## Shadow\n\nx\n")
        _write(root, "sdlc-studio/.config.yaml", self.config())
        for unit, affects in self.UNITS.items():
            _write(root, f"sdlc-studio/stories/{unit}-drive.md",
                   f"# {unit}: drive\n\n> **Status:** {self.STATUS}\n> **Points:** 2\n"
                   f"> **Epic:** EP0001\n> **Affects:** {', '.join(affects)}, "
                   f"changelog.d/{unit}.md\n\n## Acceptance Criteria\n\n### AC1: works\n"
                   f"- **Verify:** shell true\n")
        gitutil.git(["init", "-q", "-b", "main"], root)
        gitutil.git(["add", "-A"], root)
        gitutil.git(["commit", "-q", "-m", "chore: the fixture"], root)
        sleep = f"sleep {self.HOOK_SLEEP}" if self.HOOK_SLEEP else ""
        _write(base, "hooks/pre-commit", HOOK.format(log=self.log, refuse=self.refuse,
                                                     late=self.late, sleep=sleep)).chmod(0o755)
        gitutil.git(["config", "core.hooksPath", str(base / "hooks")], root)
        _write(base, "bin/claude", STUB.format(python=sys.executable, locating=gitutil.REPO_LOCATING_GIT_VARS)).chmod(0o755)
        self.home = base / "home"
        (base / "no-transcripts").mkdir()
        self.env = gitutil.git_env(
            PATH=f"{base / 'bin'}{os.pathsep}{os.environ.get('PATH', '')}",
            HOME=str(self.home), CLAUDE_CONFIG_DIR=str(self.home / ".claude"),
            XDG_DATA_HOME=str(self.home / ".local" / "share"),
            DRIVE_STUB_SPEC=str(self.spec_path), DRIVE_STUB_LOG=str(self.stub_log),
            DRIVE_STUB_USAGE=str(USAGE), **{run_state.TRANSCRIPTS_ENV: str(base / "no-transcripts")})
        self.spec({u: {"files": {a[0]: f"{u} = 2\n", f"changelog.d/{u}.md": "x\n"}}
                   for u, a in self.UNITS.items()})
        with unittest.mock.patch.dict(os.environ, self.env, clear=True):
            run_state.open_run(root, batch=list(self.UNITS), goal="g")
        if self.WAVES:
            _write(root, "sdlc-studio/.local/sprint-plan.json", json.dumps({"waves": self.WAVES}))

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def config(self) -> str:
        return "review:\n  author_self_check: block\n"

    def spec(self, spec: dict) -> None:
        self.spec_path.write_text(json.dumps(spec), encoding="utf-8")

    def sessions(self) -> list[dict]:
        if not self.stub_log.is_file():
            return []
        return [json.loads(ln) for ln in self.stub_log.read_text(encoding="utf-8").splitlines()]

    def run_sprint(self, *argv: str, wrap=None) -> tuple[int, str, str]:
        out, err = io.StringIO(), io.StringIO()
        real = drive.run_script
        spy = (lambda root, script, *args, **kw: wrap(real, root, script, *args, **kw)) \
            if wrap else real
        with unittest.mock.patch.dict(os.environ, self.env, clear=True), \
                unittest.mock.patch.object(drive, "run_script", spy), \
                contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            rc = sprint.main([*argv, "--root", str(self.root)])
        return rc, out.getvalue(), err.getvalue()

    def drive(self, wrap=None) -> tuple[int, str, str]:
        return self.run_sprint("drive", "--harness", "claude", wrap=wrap)

    def status_at(self, unit: str, ref: str = "HEAD") -> str:
        text = _git(self.root, "show", f"{ref}:sdlc-studio/stories/{unit}-drive.md")
        return re.search(r"\*\*Status:\*\* (.+)", text).group(1).strip()

    def subjects(self) -> list[str]:
        return _git(self.root, "log", "--format=%s").splitlines()

    def dirty(self) -> list[str]:
        return _git(self.root, "status", "--porcelain", "--", "sdlc-studio").splitlines()

    @staticmethod
    def record_of(out: str) -> list[str]:
        lines = out.splitlines()
        start = next(n for n, ln in enumerate(lines) if ln.startswith("DRIVE STOPPED"))
        return lines[start:]


class HeldUnitWaveTests(_DriveFixture):
    """A held unit in a wave with a buildable unit, and in a wave before one."""

    UNITS = {A: ["src/a.py"], B: ["src/b.py"], C: ["src/c.py"]}
    WAVES = [[A, B], [C]]

    def hold(self, *units: str) -> None:
        state = run_state.read(self.root)
        with unittest.mock.patch.dict(os.environ, self.env, clear=True):
            run_state.write(self.root, {**state, "blocked_units": list(units)})

    def built(self) -> list[str]:
        return [s["unit"] for s in self.sessions() if s["role"] == "build"]

    def test_a_held_unit_does_not_stall_the_walk_on_its_wave(self) -> None:
        self.hold(A.lower())
        rc, out, err = self.drive()
        self.assertEqual(0, rc, out + err)
        self.assertEqual({B}, set(self.built()))
        self.assertIn(f"{A}: held for a decision", out)
        self.assertIn("wave 1 of 2 ended", out)
        self.assertEqual("Ready", self.status_at(A))
        rc, out, err = self.drive()
        self.assertEqual(0, rc, out + err)
        self.assertIn("drive: wave 2 of 2", out)
        self.assertEqual({B, C}, set(self.built()))
        self.assertEqual("Done", self.status_at(C))
        self.assertEqual("Ready", self.status_at(A))

    def test_every_unit_left_held_is_named_and_none_is_built(self) -> None:
        self.hold(A, B, C)
        rc, out, err = self.drive()
        self.assertEqual(0, rc, out + err)
        self.assertEqual([], self.sessions())
        for unit in (A, B, C):
            self.assertIn(f"{unit}: held for a decision", out)
        self.assertIn("every unit left in the open run is held for a decision", out)
        self.assertIn("`sprint.py decision list`", out)
        self.assertNotIn("every wave has ended", out)

    def test_the_step_ends_a_wave_whose_only_unit_left_is_held(self) -> None:
        self.hold(A)
        story = self.root / "sdlc-studio" / "stories" / f"{B}-drive.md"
        story.write_text(story.read_text(encoding="utf-8").replace(
            "**Status:** Ready", "**Status:** Done"), encoding="utf-8")
        said = drive._next_prompt(self.root, B, run_state.read(self.root), {})  # noqa: SLF001
        text = " ".join(said)
        self.assertIn("wave 1 of 2 has ended", text)
        self.assertIn(f"{A} is held for a decision", text)

    def test_lane_run_refuses_a_unit_the_run_holds_blocked(self) -> None:
        self.hold(A.lower())
        rc, out, err = self.run_sprint("lane", "run", "--harness", "claude", "--units", A)
        self.assertEqual(2, rc, out + err)
        self.assertIn(f"{A} is held for a decision", err)
        self.assertEqual([], self.sessions())


class SprintDriveTests(_DriveFixture):

    def test_a_clean_unit_is_driven_from_build_to_paperwork(self) -> None:
        rc, out, err = self.drive()
        self.assertEqual(0, rc, out + err)
        # the doctrine's order, written out: read from drive.STEPS, a reorder there would
        # reorder the expectation with it
        order = ("build", "land", "brief", "review", "accept", "return", "paperwork")
        at = [next((n for n, ln in enumerate(out.splitlines())
                    if ln.startswith(f"{A} {step}: ")), None) for step in order]
        self.assertNotIn(None, at, f"a step printed no line:\n{out}")
        self.assertEqual(sorted(at), at, f"the steps ran out of order:\n{out}")
        self.assertEqual(len(order), len(set(at)), "two steps shared one line")
        # the build ran in the lane's worktree before the review ran in the root
        self.assertEqual(["build", "build", "review"], [s["role"] for s in self.sessions()])
        self.assertEqual("Done", self.status_at(A))
        self.assertEqual([], self.dirty(), "the paperwork was left uncommitted")
        subjects = self.subjects()
        self.assertTrue(subjects[0].startswith(f"docs({A}): record {A}'s review"), subjects)
        self.assertEqual(f"feat({A}): {A} lands", subjects[1])
        verdicts = critic.verdicts_path(self.root).read_text(encoding="utf-8")
        self.assertIn(f"| {A} | APPROVE |", verdicts)
        self.assertIn(f"wave 1 of 1 ended, {drive.WAVE_END}", out)
        self.assertIn(f"  {A}: Done", out)

    def test_drive_starts_no_build_for_a_unit_the_run_holds_blocked(self) -> None:
        state = run_state.read(self.root)
        with unittest.mock.patch.dict(os.environ, self.env, clear=True):
            run_state.write(self.root, {**state, "blocked_units": [A.lower()]})
        rc, out, err = self.drive()
        self.assertEqual(0, rc, out + err)
        self.assertIn(f"{A}: held for a decision", out)
        self.assertEqual([], self.sessions(), "a build session started for a held unit")
        self.assertEqual(self.STATUS, self.status_at(A))
        # the step path briefs no held unit either
        record: dict = {}
        said = drive._next_prompt(self.root, A, run_state.read(self.root), record)  # noqa: SLF001
        self.assertEqual({}, record)
        self.assertIn("held for a decision", " ".join(said))

    def test_a_refused_step_stops_the_walk_with_a_decision_record(self) -> None:
        self.refuse.write_text("on\n", encoding="utf-8")
        rc, out, err = self.drive()
        self.assertNotEqual(0, rc, out + err)
        self.assertIn(f"{A} build: ", out)
        for step in drive.STEPS[1:]:
            self.assertNotIn(f"{A} {step}: ", out, f"{step} ran after the refused landing")
        self.assertEqual(["build"], sorted({s["role"] for s in self.sessions()}),
                         "a reviewer ran after the refused landing")
        record = self.record_of(out)
        self.assertLessEqual(len(record), drive.RECORD_LINES, "\n".join(record))
        text = "\n".join(record)
        self.assertIn(f"DRIVE STOPPED: {A} at land, {drive.REFUSAL}", text)
        self.assertIn("exit status: 1", text)
        self.assertIn("stub hook line 60", text)
        self.assertNotIn("stub hook line 1\n", text + "\n", "the record printed the whole log")
        kept = re.search(r"^  whole output: (\S+)", text, re.M).group(1)
        self.assertIn("stub hook line 60", (self.root / kept).read_text(encoding="utf-8"))
        hook = re.search(r"the commit's whole output: (\S+)", text).group(1)
        self.assertIn("stub hook line 1\n", Path(hook).read_text(encoding="utf-8"))
        self.assertIn("resume: ", text)
        self.assertIn("sprint.py drive --harness claude", text)
        self.assertEqual(self.STATUS, self.status_at(A, "HEAD"))
        self.assertEqual(["chore: the fixture"], self.subjects())
        # the command the record names resumes the walk at the landing, building nothing again
        self.refuse.unlink()
        rc, out, err = self.drive()
        self.assertEqual(0, rc, out + err)
        self.assertIn(f"{A}: resuming at land", out)
        self.assertEqual(1, sum(1 for s in self.sessions() if s.get("event") == "start"))
        self.assertEqual("Done", self.status_at(A))

    def test_a_reject_stops_the_walk_and_names_the_repair_brief(self) -> None:
        self.spec({A: {"files": {"src/a.py": "A = 2\n", f"changelog.d/{A}.md": "x\n"},
                       "verdict": REJECT}})
        rc, out, err = self.drive()
        self.assertNotEqual(0, rc, out + err)
        rows = [ln for ln in critic.verdicts_path(self.root).read_text(encoding="utf-8")
                .splitlines() if ln.startswith(f"| {A} |")]
        self.assertEqual(1, len(rows), rows)
        self.assertIn("| REJECT |", rows[0])
        for step in ("return", "paperwork"):
            self.assertNotIn(f"{A} {step}: ", out)
        self.assertEqual(self.STATUS, self.status_at(A, "HEAD"))
        self.assertEqual(f"feat({A}): {A} lands", self.subjects()[0])
        text = "\n".join(self.record_of(out))
        self.assertIn(f"DRIVE STOPPED: {A} at accept, {drive.REJECTED}", text)
        self.assertIn("BLOCKING: [new] the gate lets a red unit through", text)
        self.assertIn(f"resume: sprint.py lane brief --repair --units {A}", text)
        # drive spawned no repair: one build session, one review session
        self.assertEqual(["build", "build", "review"], [s["role"] for s in self.sessions()])
        self.assertFalse((self.root / drive.PROMPTS).exists())
        # a re-run resumes at the brief, runs no reviewer over the written verdict, and the
        # verdict already recorded is refused, never recorded twice
        rc, out, err = self.drive()
        self.assertNotEqual(0, rc, out + err)
        self.assertIn(f"{A}: resuming at brief", out)
        self.assertIn("is already written; no reviewer is run again", out)
        self.assertEqual(["build", "build", "review"], [s["role"] for s in self.sessions()])
        self.assertEqual(1, len([ln for ln in critic.verdicts_path(self.root).read_text(
            encoding="utf-8").splitlines() if ln.startswith(f"| {A} |")]))
        self.assertEqual(self.STATUS, self.status_at(A, "HEAD"))

    def test_a_landing_stopped_after_its_commit_is_resumed_by_the_next_drive(self) -> None:
        # the commit's hook leaves a file no commit carries, so the landing commits, lands and
        # then cannot remove the worktree unforced; a builder's leftover is refused before the
        # commit, so the file is made after that check
        self.spec({A: {"files": {"src/a.py": "A = 2\n", f"changelog.d/{A}.md": "x\n"}}})
        _write(self.late.parent, self.late.name, "x\n")
        rc, out, err = self.drive()
        self.assertEqual(1, rc, out + err)
        self.assertIn(f"DRIVE STOPPED: {A} at land, {drive.REFUSAL}", out)
        self.assertEqual(f"feat({A}): {A} lands", self.subjects()[0])
        wt = self.root / drive.lanes.RUN_WORKTREES / f"lane-{A.lower()}"
        self.assertIn(f"  first: repair the lane in {wt}\n", out)
        self.assertIn("  resume: sprint.py drive --harness claude\n", out)
        # the repair the record names, then the drive it names: the landing is resumed, not
        # begun again over a lane with nothing left to commit
        (wt / "src" / "loose.py").unlink()
        rc, out, err = self.drive()
        self.assertEqual(0, rc, out + err)
        self.assertIn(f"{A}: resuming at land", out)
        self.assertNotIn("nothing to land", out + err)
        self.assertFalse(wt.exists(), "the resumed landing did not remove the worktree")
        self.assertEqual(1, sum(1 for s in self.sessions() if s.get("event") == "start"))
        self.assertEqual("Done", self.status_at(A))
        self.assertEqual(1, self.subjects().count(f"feat({A}): {A} lands"))
        # a landing that removed the worktree and then stopped resumes at its landing too,
        # never at a fresh build
        wt = self.root / drive.lanes.RUN_WORKTREES / f"lane-{B.lower()}"
        record = {"worktrees": [wt.name], "paths": [str(wt)], "units": [B], "owners": {},
                  "author": None, "commit": None, "briefed": [],
                  "completed": ["hand-in", "commit", "rebase", "fast-forward", "remove"]}
        _write(self.root, (drive.lanes.LANDED / f"{wt.name}.land.json").as_posix(),
               json.dumps(record))
        self.assertEqual("land", drive._resume_at(self.root, B, wt))  # noqa: SLF001
        record["completed"].remove("commit")
        _write(self.root, (drive.lanes.LANDED / f"{wt.name}.land.json").as_posix(),
               json.dumps(record))
        self.assertEqual("build", drive._resume_at(self.root, B, wt))  # noqa: SLF001

    def test_the_paperwork_commit_carries_only_the_paths_it_lists(self) -> None:
        story = self.root / "sdlc-studio" / "stories" / f"{A}-drive.md"
        story.write_text(story.read_text(encoding="utf-8").replace(
            f"**Status:** {self.STATUS}", "**Status:** Done"), encoding="utf-8")
        _write(self.root, f"sdlc-studio/reviews/verdicts/{A}/v.txt", "VERDICT: APPROVE\n")
        # the operator's own staged work, outside sdlc-studio/ and in it
        _write(self.root, "src/c.py", "C = 9\n")
        _write(self.root, "sdlc-studio/notes.md", "mine\n")
        gitutil.git(["add", "--", "src/c.py", "sdlc-studio/notes.md"], self.root)
        with unittest.mock.patch.dict(os.environ, self.env, clear=True):
            done, paths = drive.paperwork(self.root, A)
        self.assertEqual(0, done.returncode, done.stdout + done.stderr)
        committed = _git(self.root, "show", "--name-only", "--format=", "HEAD").splitlines()
        self.assertNotIn("src/c.py", committed, "the operator's staged file was committed")
        self.assertEqual(sorted(paths), sorted(committed))
        self.assertIn(f"sdlc-studio/stories/{A}-drive.md", committed)
        # what the operator staged in sdlc-studio/ is one of the paths listed; their file
        # outside it stays staged and uncommitted
        self.assertEqual(["src/c.py"],
                         _git(self.root, "diff", "--cached", "--name-only").splitlines())
        # a refused paperwork commit leaves the root's index as it was
        _write(self.root, f"sdlc-studio/reviews/verdicts/{A}/w.txt", "VERDICT: APPROVE\n")
        _write(self.root, "sdlc-studio/notes2.md", "mine\n")
        gitutil.git(["add", "--", "sdlc-studio/notes2.md"], self.root)
        before = _git(self.root, "rev-parse", "HEAD")
        self.refuse.write_text("on\n", encoding="utf-8")
        with unittest.mock.patch.dict(os.environ, self.env, clear=True):
            done, paths = drive.paperwork(self.root, A)
        self.assertNotEqual(0, done.returncode)
        self.assertEqual(before, _git(self.root, "rev-parse", "HEAD"))
        self.assertEqual(["sdlc-studio/notes2.md", "src/c.py"],
                         _git(self.root, "diff", "--cached", "--name-only").splitlines())
        self.assertIn(f"?? sdlc-studio/reviews/verdicts/{A}/w.txt", _git(
            self.root, "status", "--porcelain", "--untracked-files=all").splitlines())

    def test_the_help_and_reference_name_each_stop(self) -> None:
        out = io.StringIO()
        with contextlib.redirect_stdout(out), self.assertRaises(SystemExit):
            sprint.main(["drive", "--help"])
        help_page = (SKILL / "help" / "sprint.md").read_text(encoding="utf-8")
        section = re.search(r"^## Driving a wave.*?(?=^## |\Z)", help_page, re.M | re.S)
        self.assertIsNotNone(section, "help/sprint.md has no Driving a wave section")
        reference = (SKILL / "reference-sprint.md").read_text(encoding="utf-8")
        boundary = re.search(r"^### The wave boundary.*?(?=^#)", reference, re.M | re.S)
        pages = {"--help": out.getvalue(), "help/sprint.md": section.group(0),
                 "reference-sprint.md": boundary.group(0)}
        parser = sprint.build_parser()
        drive_parser = next(a for a in parser._actions  # noqa: SLF001
                            if isinstance(a, sprint.argparse._SubParsersAction)  # noqa: SLF001
                            ).choices["drive"]
        accepted = {opt for action in drive_parser._actions  # noqa: SLF001
                    for opt in action.option_strings}
        for name, text in pages.items():
            with self.subTest(page=name):
                self.assertIn("drive", text)
                self.assertEqual(set(drive.STOPS), stops_named(text),
                                 f"{name} names other stops than the loop makes")
                flat = " ".join(text.split())
                self.assertIn("non-zero", flat)
                for step in drive.STEPS:
                    self.assertRegex(flat, rf"\b{step}\b")
                spans = re.findall(r"`([^`]*drive[^`]*)`", text)
                spans += [ln for ln in text.splitlines() if "sprint.py drive" in ln]
                flags = {f for span in spans for f in re.findall(r"(?<![\w-])--[a-z][a-z-]*",
                                                                 span)}
                self.assertEqual(set(), flags - accepted,
                                 f"{name} names a drive flag the parser refuses")
        self.assertIn("sprint.py drive --harness", section.group(0))
        self.assertIn("sprint.py drive step --after", section.group(0))


if __name__ == "__main__":
    unittest.main()
