"""`status.py start`: one session-start digest of what is owed (US1453).

# test-census-subject: .claude/skills/sdlc-studio/scripts/status.py
"""
from __future__ import annotations

import io
import contextlib
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import brief_text  # noqa: E402 - a page's text without its fence lines
from unittest import mock

SCRIPTS = Path(__file__).resolve().parent.parent
SKILL = SCRIPTS.parent
sys.path.insert(0, str(SCRIPTS))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import doc_coverage  # noqa: E402
import gitutil  # noqa: E402
import reconcile  # noqa: E402
import status  # noqa: E402
from lib import outside_text  # noqa: E402

OWED = """- **The tag:** sign the run, then tag.
  A wrapped line stays wrapped.
- **Follow-ups:** BG0001 waits."""

INDEX = """# Lessons

| ID | Title | Tags |
| --- | --- | --- |
""" + "".join(f"| [LL000{n}](LL000{n}-x.md) | Lesson number {n} | t |\n" for n in range(1, 8))


def _run(root: Path, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, str(SCRIPTS / "status.py"), *args, "--root", str(root)],
                          capture_output=True, text=True, env=gitutil.git_env(), check=False)


def _script(name: str, root: Path, *args: str) -> str:
    out = subprocess.run([sys.executable, str(SCRIPTS / name), *args, "--root", str(root)],
                         capture_output=True, text=True, env=gitutil.git_env(), check=False)
    return out.stdout


def _tree(root: Path, *, latest: bool = True, lessons: bool = True) -> None:
    st = root / "sdlc-studio"
    (st / "stories").mkdir(parents=True)
    (st / "stories" / "US0001-a.md").write_text(
        "# US0001: a\n\n> **Status:** Done\n", encoding="utf-8")
    (st / "stories" / "US0002-b.md").write_text(
        "# US0002: b\n\n> **Status:** Ready\n", encoding="utf-8")
    (st / "stories" / "_index.md").write_text(
        "# Story Index\n\n| ID | Title | Status |\n| --- | --- | --- |\n"
        "| [US0001](US0001-a.md) | a | Ready |\n| [US0002](US0002-b.md) | b | Ready |\n",
        encoding="utf-8")
    if latest:
        (st / "reviews").mkdir()
        (st / "reviews" / "LATEST.md").write_text(
            f"# RV1\n\n## Summary\n\nx\n\n## What is owed\n\n{OWED}\n\n## Later\n\ny\n",
            encoding="utf-8")
    if lessons:
        ldir = root / ".claude" / "skills" / "sdlc-studio" / "lessons"
        ldir.mkdir(parents=True)
        (ldir / "_index.md").write_text(INDEX, encoding="utf-8")
        for n in range(1, 8):
            (ldir / f"LL000{n}-x.md").write_text(f"# LL000{n}\n", encoding="utf-8")
        (st / ".config.yaml").write_text(f"skill_source_repo: {root}\n", encoding="utf-8")


class StartDigestTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)

    def test_start_prints_every_section_from_its_source(self) -> None:
        _tree(self.root)
        res = _run(self.root, "start")
        self.assertEqual(res.returncode, 0, res.stderr)
        out = res.stdout
        heads = ["## Owed", "## Dashboard", "## Hint", "## Recalled lessons",
                 "## Doctrine", "## Drift"]
        positions = [out.index(h) for h in heads]
        self.assertEqual(positions, sorted(positions))
        self.assertIn(OWED, out)
        self.assertIn(brief_text.joined(_run(self.root, "dashboard").stdout).rstrip("\n"),
                      brief_text.joined(out))
        self.assertIn(_run(self.root, "hint").stdout.splitlines()[0], out)
        ranked = _script("lessons.py", self.root, "rank", "--dry-run", "--limit", "5")
        for lid in ("LL0007", "LL0006", "LL0005", "LL0004", "LL0003"):
            self.assertIn(lid, ranked)
            self.assertIn(lid, out.split("## Recalled lessons")[1].split("## Doctrine")[0])
        lesson_block = out.split("## Recalled lessons")[1].split("## Doctrine")[0]
        self.assertNotIn("LL0002", lesson_block)
        self.assertNotIn("LL0001", lesson_block)
        self.assertIn("reference-doctrine.md", out.split("## Doctrine")[1].split("## Drift")[0])
        detect = _script("reconcile.py", self.root, "detect")
        self.assertIn("drift_items=1", detect)
        self.assertTrue(brief_text.joined(out).rstrip().endswith("drift items: 1"), out[-120:])
        # outside every fence: the headings, and each line that says what to do
        shown = outside_text.unfenced(out)
        self.assertLessEqual(set(heads), set(shown), out)
        for opening in ("SUGGESTED: /sdlc-studio ", "/sdlc-studio ", "Operating doctrine: ",
                        "drift items: "):
            self.assertTrue(any(line.startswith(opening) for line in shown), f"{opening}\n{out}")
        self.assertNotIn(OWED, "\n".join(shown))

    def test_start_is_rerunnable_and_writes_no_tracked_file(self) -> None:
        _tree(self.root)
        (self.root / ".gitignore").write_text("sdlc-studio/.local/\n", encoding="utf-8")
        gitutil.git(["init", "-q"], self.root)
        gitutil.git(["add", "-A"], self.root)
        gitutil.git(["-c", "user.email=t@t", "-c", "user.name=t", "commit", "-qm", "x"],
                    self.root)
        first, second = _run(self.root, "start"), _run(self.root, "start")
        self.assertEqual(first.stdout, second.stdout)
        self.assertEqual(first.returncode, 0)
        porcelain = gitutil.git(["status", "--porcelain"], self.root,
                                capture_output=True, text=True).stdout
        self.assertEqual(porcelain.strip(), "")  # the record sits under the ignored .local/

    def test_start_names_each_missing_or_failed_source(self) -> None:
        _tree(self.root, latest=False, lessons=False)
        out = _run(self.root, "start").stdout
        self.assertIn("no review digest at sdlc-studio/reviews/LATEST.md", out)
        self.assertIn("## Recalled lessons", out)
        with tempfile.TemporaryDirectory() as bare:
            res = _run(Path(bare), "start")
            self.assertEqual(res.returncode, 0, res.stderr)
            self.assertNotIn("Traceback", res.stderr)
            self.assertIn("no review digest at sdlc-studio/reviews/LATEST.md", res.stdout)
            self.assertIn("no sdlc-studio directory", res.stdout)
        # Pin the modules the call-time imports read: another test may have left its own
        # copy of either in sys.modules, which would hide the wrap (LC-060).
        with mock.patch.dict(sys.modules, {"reconcile": reconcile}), \
                mock.patch.object(reconcile, "detect_all", side_effect=RuntimeError("boom")):
            text = status.render_start(self.root)
        self.assertIn("drift unreadable", text)
        self.assertNotIn("drift items: 0", text)

    def test_start_exits_zero_and_prints_via_main(self) -> None:
        _tree(self.root)
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            code = status.main(["start", "--root", str(self.root)])
        self.assertEqual(code, 0)
        self.assertIn("## Owed", buf.getvalue())


NOT_RUN = "not run this session"
SESSION_VARS = ("SDLC_STUDIO_SESSION_ID", "CLAUDE_CODE_SESSION_ID")


def _env(**extra: str) -> dict:
    env = {k: v for k, v in gitutil.git_env().items() if k not in SESSION_VARS}
    env.update(extra)
    return env


def _go(root: Path, env: dict, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, str(SCRIPTS / "status.py"), *args, "--root", str(root)],
                          capture_output=True, text=True, env=env, check=False)


def _files(root: Path) -> set:
    return {str(p.relative_to(root)) for p in root.rglob("*") if p.is_file()}


class StartSessionRecordTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        _tree(self.root)
        self.record = self.root / "sdlc-studio" / ".local" / "start-last-run.json"

    def _write(self, text: str) -> None:
        self.record.parent.mkdir(parents=True, exist_ok=True)
        self.record.write_text(text, encoding="utf-8")

    def _stamp(self, hours: float, sid=None) -> str:
        when = status.datetime.now(status.timezone.utc) - status.timedelta(hours=hours)
        return json.dumps({"session_id": sid, "started_at": when.strftime("%Y-%m-%dT%H:%M:%SZ")})

    def test_start_records_its_session_and_time_under_local(self) -> None:
        before = _files(self.root)
        res = _go(self.root, _env(SDLC_STUDIO_SESSION_ID="S1", CLAUDE_CODE_SESSION_ID="S2"),
                  "start")
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertEqual(_files(self.root) - before, {"sdlc-studio/.local/start-last-run.json"})
        rec = json.loads(self.record.read_text(encoding="utf-8"))
        self.assertEqual(rec["session_id"], "S1")
        stamp = status.datetime.strptime(rec["started_at"], "%Y-%m-%dT%H:%M:%SZ")
        age = status.datetime.now(status.timezone.utc).replace(tzinfo=None) - stamp
        self.assertLess(abs(age.total_seconds()), 120)
        self.record.unlink()
        _go(self.root, _env(CLAUDE_CODE_SESSION_ID="S2"), "start")
        self.assertEqual(json.loads(self.record.read_text(encoding="utf-8"))["session_id"], "S2")

    def test_dashboard_names_start_until_it_runs_this_session(self) -> None:
        env = _env(SDLC_STUDIO_SESSION_ID="S1")
        brief = _go(self.root, env, "dashboard", "--brief").stdout
        self.assertIn(NOT_RUN, _go(self.root, env, "dashboard").stdout)
        self._write(self._stamp(0, "OTHER"))
        dash = _go(self.root, env, "dashboard").stdout
        self.assertIn(NOT_RUN, dash)
        self.assertIn("status.py start", dash)
        self.assertLess(dash.index("NEXT STEPS"), dash.index(NOT_RUN))
        self.assertLess(dash.index(NOT_RUN), dash.index("SUGGESTED"))
        _go(self.root, env, "start")
        self.assertNotIn(NOT_RUN, _go(self.root, env, "dashboard").stdout)
        self.assertEqual(_go(self.root, env, "dashboard", "--brief").stdout, brief)
        self.assertNotIn("start", brief)

    def test_without_a_session_id_a_twelve_hour_window_defines_the_session(self) -> None:
        env = _env()
        self._write(self._stamp(11, "ANY"))
        self.assertNotIn(NOT_RUN, _go(self.root, env, "dashboard").stdout)
        self._write(self._stamp(13, "ANY"))
        self.assertIn(NOT_RUN, _go(self.root, env, "dashboard").stdout)
        first = _go(self.root, env, "start")
        second = _go(self.root, env, "start")
        self.assertNotIn(NOT_RUN, first.stdout)
        self.assertEqual(first.stdout, second.stdout)

    def test_an_unreadable_record_reads_as_not_run_and_is_named(self) -> None:
        env = _env(SDLC_STUDIO_SESSION_ID="S1")
        for text in ("{not json", "[]", '{"started_at": "yesterday"}'):
            self._write(text)
            res = _go(self.root, env, "dashboard")
            self.assertEqual(res.returncode, 0, res.stderr)
            self.assertNotIn("Traceback", res.stderr)
            self.assertIn(NOT_RUN, res.stdout)
            self.assertIn("could not be read", res.stdout)
        self._write(self._stamp(0, "S1"))
        self.assertNotIn("could not be read", _go(self.root, env, "dashboard").stdout)

    def test_start_output_never_carries_the_not_run_line(self) -> None:
        import shutil
        env = _env(SDLC_STUDIO_SESSION_ID="S1")
        bare = Path(self.tmp.name) / "bare"
        bare.mkdir()
        res = _go(bare, env, "start")
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertNotIn(NOT_RUN, res.stdout)
        shutil.rmtree(self.root / "sdlc-studio" / ".local", ignore_errors=True)
        local = self.root / "sdlc-studio" / ".local"
        local.mkdir()
        local.chmod(0o500)
        self.addCleanup(local.chmod, 0o700)
        res = _go(self.root, env, "start")
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertNotIn(NOT_RUN, res.stdout)
        if not self.record.exists():
            self.assertIn("start record not written", res.stderr)

    def test_window_boundary_future_record_and_line_order(self) -> None:
        env = _env()
        self._write(self._stamp(11.99, "ANY"))
        self.assertNotIn(NOT_RUN, _go(self.root, env, "dashboard").stdout)
        self._write(self._stamp(12.01, "ANY"))
        self.assertIn(NOT_RUN, _go(self.root, env, "dashboard").stdout)
        self._write(self._stamp(-1, "ANY"))
        self.assertIn(NOT_RUN, _go(self.root, env, "dashboard").stdout)
        self._write(self._stamp(13, "ANY"))
        dash = _go(self.root, env, "dashboard").stdout
        lines = dash.splitlines()
        step = next(i for i, ln in enumerate(lines) if "NEXT STEPS" in ln)
        note = next(i for i, ln in enumerate(lines) if NOT_RUN in ln)
        sugg = next(i for i, ln in enumerate(lines) if "SUGGESTED" in ln)
        self.assertLess(step, note)
        self.assertLess(note, sugg)
        start = _go(self.root, env, "start").stdout
        self.assertNotIn(NOT_RUN, start)


class StartCommandSurfaceTests(unittest.TestCase):
    def test_start_is_catalogued_with_a_help_page(self) -> None:
        self.assertIn("start", doc_coverage._type_ref_commands(SKILL))
        help_text = (SKILL / "help" / "help.md").read_text(encoding="utf-8")
        self.assertIn("/sdlc-studio start", help_text)
        page = (SKILL / "help" / "start.md").read_text(encoding="utf-8")
        self.assertIn("status.py\" start", page)
        repo = SKILL.parent.parent.parent
        found = [f for f in doc_coverage.check(repo)["findings"] if f["name"] == "start"]
        self.assertEqual(found, [])


if __name__ == "__main__":
    unittest.main()
