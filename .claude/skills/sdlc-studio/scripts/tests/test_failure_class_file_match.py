"""US1255: a failure class carrying `files` reaches the units whose Affects names one of them,
in the plan, the build brief and the review brief; a class without `files` stays general.

Every case drives the shipped `sprint.py` and `critic.py` over a throwaway git project.
"""
# test-census-subject: .claude/skills/sdlc-studio/scripts/lessons.py
from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gitutil  # noqa: E402
import loader  # noqa: E402

SCRIPTS = loader.SCRIPTS_DIR
lessons = loader.load_script("lessons")

SEAT = ("<!-- role: {seat} -->\n# Sam - {seat} amigo\n\ncharter\n\n## Lens\n\nx\n\n"
        "## Pushes Back When\n\nx\n\n## Shadow\n\nx\n")
UNITS = {"US0001": "src/widget.py", "US0002": "src/other.py"}


def _row(n: int, hits: int = 0, files=(), rule: str = "") -> dict:
    row = {"id": f"LC-{n:03d}", "class": f"class {n}", "inject": ["build", "review"],
           "rule": rule or f"Rule {n} holds.", "behaviour": f"Behave {n}.", "state": "active",
           "hits": [{"run": "R", "unit": "", "source": f"s{n}-{i}"} for i in range(hits)],
           "recorded_run": "R0", "recorded_source": ""}
    if files:
        row["files"] = list(files)
    return row


class _Project(unittest.TestCase):
    def setUp(self) -> None:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name) / "p"
        self.root.mkdir()
        transcripts = Path(tmp.name) / "transcripts"
        transcripts.mkdir()
        self.env = {**os.environ, "SDLC_STUDIO_TRANSCRIPTS": str(transcripts)}
        for seat in ("qa", "engineering"):
            self._write(f"sdlc-studio/personas/seats/{seat}.md", SEAT.format(seat=seat))
        for uid, src in UNITS.items():
            self._write(src, "x = 1\n")
            self._write(f"sdlc-studio/stories/{uid}-x.md", (
                f"# {uid}: x\n\n> **Status:** Ready\n> **Points:** 1\n> **Epic:** EP0001\n"
                f"> **Affects:** {src}\n\n## User Story\n\n**I want** a thing\n\n"
                "## Acceptance Criteria\n\n### AC1: it holds\n\n"
                "- **Given** x **When** y **Then** z. Fails on: w\n"
                f"- **Verify:** file {src}\n"))
        self._write(".gitignore", "sdlc-studio/.local/\n")

    def _write(self, rel: str, body: str) -> None:
        path = self.root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(body, encoding="utf-8")

    def _store(self, *rows: dict) -> None:
        self._write(lessons.STORE_FILE, "".join(json.dumps(r) + "\n" for r in rows))
        if not (self.root / ".git").exists():
            gitutil.git(["init", "-q"], self.root, text=True)
            gitutil.git(["add", "-A"], self.root, text=True)
            gitutil.git(["commit", "-qm", "base"], self.root, text=True)

    def _run(self, script: str, *args: str) -> str:
        done = subprocess.run([sys.executable, str(SCRIPTS / script), *args, "--root",
                               str(self.root)], capture_output=True, text=True, env=self.env,
                              cwd=self.root)
        self.assertEqual(0, done.returncode, done.stdout + done.stderr)
        return done.stdout

    def _plan(self) -> dict:
        return json.loads(self._run("sprint.py", "plan", "--stories", "Ready", "--skip-personas",
                                    "--format",
                                    "json"))

    def _briefs(self, uid: str) -> tuple[str, str]:
        return (self._run("sprint.py", "lane", "brief", "--units", uid),
                self._run("critic.py", "brief", "--unit", uid, "--seat", "qa"))


def _block(brief: str) -> str:
    """The lessons block of a printed brief: its header through its last indented line."""
    lines = brief.splitlines()
    start = next(i for i, ln in enumerate(lines)
                 if re.match(r"Lessons for (build|review)\b", ln))
    end = start + 1
    while end < len(lines) and lines[end].startswith("  "):
        end += 1
    return "\n".join(lines[start:end])


class PlanMatchTests(_Project):
    def test_the_plan_records_a_class_only_against_the_unit_whose_files_it_names(self) -> None:
        self._store(_row(1, files=[" ./src/widget.py "]), _row(2))
        self.assertEqual({"US0001": ["LC-001"], "US0002": []}, self._plan()["unit_lessons"])


class BriefMatchTests(_Project):
    def test_a_file_scoped_class_reaches_only_the_matching_units_briefs(self) -> None:
        self._store(_row(1, files=["./src/widget.py"]), _row(2))
        for brief in self._briefs("US0001"):
            for said in ("Rule 1 holds.", "Behave 1.", "Rule 2 holds."):
                self.assertIn(said, _block(brief))
        for brief in self._briefs("US0002"):
            for unsaid in ("Rule 1 holds.", "Behave 1.", "LC-001"):
                self.assertNotIn(unsaid, brief)
            self.assertIn("Rule 2 holds.", _block(brief))
            self.assertIn("1 scoped to files it does not name", _block(brief))
        both = self._run("sprint.py", "lane", "brief", "--units", "US0002", "US0001")
        self.assertIn("Rule 1 holds.", both,
                      "a later unit's own class is not left to the first unit's block")

    def test_a_class_over_the_file_limit_stays_general(self) -> None:
        wide = [f"src/f{n}.py" for n in range(lessons.SCOPE_MAX + 1)]
        self._store(_row(1, files=wide), _row(2, files=wide[:-1]))
        build, review = self._briefs("US0002")
        for brief in (build, review):
            self.assertIn("Rule 1 holds.", brief)
            self.assertNotIn("Rule 2 holds.", brief)


class BriefCapTests(_Project):
    def _capped(self) -> list[dict]:
        # hits climb with the id, so the quietest are the lowest ids; each rule is long
        return [_row(n, hits=n, files=["src/widget.py"], rule=f"Rule {n} holds." + " pad" * 150)
                for n in range(1, 13)]

    def test_matches_over_the_cap_are_cut_quietest_first_and_counted(self) -> None:
        self._store(*self._capped())
        for brief in self._briefs("US0001"):
            block = _block(brief)
            self.assertIn(f"block capped at {lessons.LESSON_TOKEN_CAP} tokens", block)
            self.assertLessEqual(len(block), lessons.LESSON_TOKEN_CAP * lessons.CHARS_PER_TOKEN)
            shown = [int(n) for n in re.findall(r"^  LC-0*(\d+) ", block, re.M)]
            self.assertGreater(len(shown), 0)
            self.assertLess(len(shown), 12)
            self.assertEqual(list(range(12, 12 - len(shown), -1)), shown)
            self.assertIn(f"{12 - len(shown)} naming this unit's files, over the cap", block)

    def test_matches_under_the_cap_are_all_printed_with_no_count(self) -> None:
        # nine: more than either brief's count of general classes
        self._store(*[_row(n, hits=n, files=["src/widget.py"]) for n in range(1, 10)])
        for brief in self._briefs("US0001"):
            block = _block(brief)
            self.assertEqual(9, len(re.findall(r"^  LC-", block, re.M)), block)
            self.assertNotIn("Not shown", block)


if __name__ == "__main__":
    unittest.main()
