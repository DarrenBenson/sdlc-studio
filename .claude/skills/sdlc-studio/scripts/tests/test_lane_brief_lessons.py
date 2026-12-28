"""BG2105: a lane brief carries only the build lessons that bear on its unit, each at most once,
and counts the rest beside the command that lists them; a multi-unit lane prints the block once.

`phase_digest` still carries every live build class (BG1482); the narrowing is the lane brief's.
The tests drive `sprint.py lane brief` in-process against a throwaway project with a lessons
store of twelve live build classes.
"""
# test-census-subject: .claude/skills/sdlc-studio/scripts/sprint.py
from __future__ import annotations

import contextlib
import importlib
import io
import json
import os
import sys
import tempfile
import unittest
import unittest.mock
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import loader  # noqa: E402

lessons = loader.load_script("lessons")
from lib import run_state  # noqa: E402

BATCH = ("US0101", "US0102", "US0103")
HEADER = "Lessons for build"


def _live(name: str):
    return sys.modules.get(name) or importlib.import_module(name)


def _row(n: int, hits: int = 0, rule: str = "", inject=("build",)) -> dict:
    return {"id": f"LC-{n:03d}", "class": f"class {n}", "inject": list(inject),
            "rule": rule or f"Rule {n} holds.", "behaviour": f"Do {n}.", "state": "active",
            "hits": [{"run": "R", "unit": f"US9{n:03d}", "source": f"s{n}"} for _ in range(hits)],
            "recorded_run": "R0", "recorded_source": ""}


def _project(root: Path) -> None:
    stories = root / "sdlc-studio" / "stories"
    stories.mkdir(parents=True)
    for uid in BATCH:
        (stories / f"{uid}-x.md").write_text(
            f"# {uid}: x\n\n> **Status:** Ready\n> **Affects:** src/app.py, tests/test_{uid}.py\n"
            "> **Points:** 1\n\n## Acceptance Criteria\n\n### AC1: it holds\n\n"
            "- **Verify:** file src/app.py\n", encoding="utf-8")
    run_state.open_run(root, batch=list(BATCH), goal="g")
    # LC-001..LC-007, LC-009 and LC-010 each have hits, LC-008 has none but names `src/app.py`,
    # LC-011 and LC-012 have no hit and name nothing this lane touches.
    rows = [_row(n, hits=n) for n in range(1, 8)]
    rows.append(_row(8, rule="A change to `src/app.py` is read twice."))
    rows += [_row(n, hits=n) for n in (9, 10)]
    rows += [_row(n, rule=f"Rule {n} about `elsewhere{n}.py`.") for n in (11, 12)]
    rows.append(_row(13, hits=9, inject=("review",)))
    (root / lessons.STORE_FILE).parent.mkdir(parents=True, exist_ok=True)
    (root / lessons.STORE_FILE).write_text("".join(json.dumps(r) + "\n" for r in rows),
                                           encoding="utf-8")


def _brief(root: Path, *units: str, fmt: str = "text") -> str:
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        rc = _live("sprint").main(["lane", "brief", "--units", *units, "--root", str(root),
                                   "--format", fmt])
    if rc != 0:
        raise AssertionError(f"lane brief refused ({rc}): {err.getvalue()}")
    return out.getvalue()


class LaneBriefLessonsTests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        transcripts = Path(self._tmp.name) / "transcripts"
        transcripts.mkdir()
        env = unittest.mock.patch.dict(os.environ,
                                       {run_state.TRANSCRIPTS_ENV: str(transcripts)})
        env.start()
        self.addCleanup(env.stop)
        self.root = Path(self._tmp.name) / "repo"
        _project(self.root)

    def test_a_brief_carries_only_the_relevant_lessons_and_points_at_the_rest(self) -> None:
        """AC1. MUTANT: carry every live class (the uncapped digest) - twelve rules print.
        MUTANT: drop the pointer - the uncarried ids are named nowhere. MUTANT: rank by id
        alone - the hit-less LC-008, which names this unit's file, is dropped for LC-007 etc."""
        out = _brief(self.root, "US0101")
        self.assertEqual(1, out.count(HEADER), out)
        self.assertIn("Lessons for build (8 of 12 active)", out)
        shown = [f"LC-{n:03d}" for n in range(1, 13) if f"Rule {n} " in out or
                 (n == 8 and "LC-008 class 8" in out)]
        self.assertEqual(8, len(shown), shown)
        self.assertIn("LC-008 class 8", out, "a class naming this unit's file is carried")
        self.assertNotIn("LC-013", out.split("Not shown")[0], "a review-only class is no build one")
        pointer = [ln for ln in out.splitlines() if ln.strip().startswith("Not shown")]
        self.assertEqual(1, len(pointer), out)
        self.assertIn("4 general, ranked below the cap", pointer[0])
        self.assertNotIn("LC-0", pointer[0], "the held-back are counted, not listed")
        for n in (1, 2, 11, 12):
            self.assertNotIn(f"LC-{n:03d} class", out)
        # the command the pointer names lists every one of them, with its rule
        said = io.StringIO()
        with contextlib.redirect_stdout(said):
            self.assertEqual(0, _live("lessons").main(["classes", "--root", str(self.root)]))
        self.assertIn("lessons.py classes", pointer[0])
        for n in (1, 2, 11, 12):
            self.assertIn(f"LC-{n:03d}", said.getvalue())
            self.assertIn(f"Rule {n} ", said.getvalue())
        # each lesson at most once
        for n in range(1, 13):
            self.assertLessEqual(out.count(f"LC-{n:03d} class"), 1)
        self.assertNotIn("more active, fewer hits", out)

    def test_a_lane_prints_the_block_once_and_each_brief_alone_carries_its_own(self) -> None:
        """AC2. The text printing three units together carries the block once, the later units
        pointing at it; each brief rendered alone, as one can go to a separate agent, carries
        its own. MUTANT: a block on every unit in the combined text - three headers.
        MUTANT: no pointer in a later unit. MUTANT: a lone brief without its block."""
        out = _brief(self.root, *BATCH)
        self.assertEqual(1, out.count(HEADER), out)
        self.assertEqual(2, out.count("see the block printed with US0101 above"), out)
        for n in range(1, 13):
            self.assertLessEqual(out.count(f"LC-{n:03d} class"), 1)
        sprint = _live("sprint")
        for uid in BATCH:
            dispatch = json.loads(_brief(self.root, uid, fmt="json"))
            one = dispatch["briefs"][0]
            alone = sprint.lane_brief_text({**one, **one["project_text"]})
            self.assertEqual(1, alone.count(HEADER), alone)
            self.assertEqual(8, sum(f"LC-{n:03d} class" in alone for n in range(1, 13)))
            self.assertNotIn("see the block printed with", alone)

    def test_a_lesson_naming_only_an_affects_file_is_carried_for_that_unit(self) -> None:
        """AC1. The new class names a file only US0101's Affects lists (its criterion names
        src/app.py). MUTANT: leave Affects out of the unit text - LC-014 is cut. MUTANT: do not
        lower-case the lesson's names - `tests/test_US0101.py` never matches. The same name in
        another unit's brief is not a match."""
        row = _row(14, rule="Run `tests/test_US0101.py` first.")
        with (self.root / lessons.STORE_FILE).open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(row) + "\n")
        mine = _brief(self.root, "US0101")
        other = _brief(self.root, "US0102")
        self.assertIn("LC-014 class 14", mine)
        self.assertNotIn("LC-014 class 14", other)

    def test_a_basename_and_a_placeholder_name_match_a_real_path(self) -> None:
        """AC1. MUTANT: match whole names only - `lib/lanes.py` misses `scripts/lanes.py`. MUTANT:
        match a placeholder literally - `changelog.d/<id>.md` misses `changelog.d/BG2105.md`.
        A name that is only a placeholder matches nothing."""
        blob = "lib/lanes.py\nchangelog.d/bg2105.md".lower()
        self.assertTrue(lessons._token_in("lib/lanes.py", "scripts/lanes.py"))
        self.assertTrue(lessons._token_in("changelog.d/<id>.md", blob))
        self.assertFalse(lessons._token_in("changelog.d/<id>.txt", blob))
        self.assertFalse(lessons._token_in("<id>", blob))

    def test_a_bugs_reach_counts_toward_its_lessons(self) -> None:
        """AC1. MUTANT: leave `reach` out of the unit text - the class naming only the Reach
        path is cut."""
        bugs = self.root / "sdlc-studio" / "bugs"
        bugs.mkdir(parents=True)
        (bugs / "BG0101-x.md").write_text(
            "# BG0101: x\n\n> **Status:** Open\n> **Severity:** Low\n> **Points:** 1\n"
            "> **Affects:** src/app.py\n\n## Summary\n\nx\n\n## Reach\n\n"
            "- src/only_in_reach.py\n\n## Acceptance Criteria\n\n### AC1: it holds\n\n"
            "- **Verify:** file src/app.py\n", encoding="utf-8")
        run_state.open_run(self.root, batch=[*BATCH, "BG0101"], goal="g")
        row = _row(14, rule="Read `src/only_in_reach.py` twice.")
        with (self.root / lessons.STORE_FILE).open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(row) + "\n")
        self.assertIn("LC-014 class 14", _brief(self.root, "BG0101"))

    def test_the_block_is_far_shorter_than_the_full_digest_on_a_grown_store(self) -> None:
        """AC2. MUTANT: render the full digest in the brief - the block is not under a third
        of it. Forty live classes, seven with a hit, are the sample."""
        grown = Path(self._tmp.name) / "grown"
        (grown / lessons.STORE_FILE).parent.mkdir(parents=True)
        (grown / lessons.STORE_FILE).write_text("".join(json.dumps(_row(
            n, hits=1 if n > 33 else 0, rule="A long rule " * 12)) + "\n"
            for n in range(1, 41)), encoding="utf-8")
        digest = lessons.phase_digest(grown, "build")
        self.assertEqual(40, len(digest["lessons"]))
        full = "\n".join(lessons.render_phase(digest))
        lane = "\n".join(lessons.render_lane(lessons.lane_digest(digest, ["src/app.py"])))
        self.assertLess(len(lane), len(full) / 3)

    def test_the_build_digest_and_the_json_dispatch_stay_whole(self) -> None:
        """BG1482 stands. MUTANT: cap `phase_digest` for build - twelve become five."""
        digest = lessons.phase_digest(self.root, "build")
        self.assertEqual(12, len(digest["lessons"]))
        dispatch = json.loads(_brief(self.root, "US0101", fmt="json"))
        self.assertEqual(12, len(dispatch["project_text"]["lessons"]["lessons"]))

    def test_an_unreadable_store_is_still_reported(self) -> None:
        """MUTANT: narrow an errored digest - the refusal text is lost."""
        digest = {"phase": "build", "lessons": [], "active": 0, "source": "x", "error": "boom"}
        self.assertIs(digest, lessons.lane_digest(digest, ["src/app.py"]))
        self.assertIn("LESSONS UNREADABLE", "\n".join(lessons.render_lane(digest)))

    def test_a_class_naming_the_units_file_outranks_one_with_no_hit(self) -> None:
        """MUTANT: rank by hits only - LC-008, which has none but names the file, falls below
        the cap; the two classes with neither hit nor match are the ones cut."""
        digest = lessons.lane_digest(lessons.phase_digest(self.root, "build"),
                                     ["src/app.py\nit holds"], cap=10)
        ids = [r["id"] for r in digest["lessons"]]
        self.assertIn("LC-008", ids)
        self.assertEqual(10, len(ids), ids)
        self.assertEqual(["LC-011", "LC-012"], sorted(digest["rest"]))


if __name__ == "__main__":
    unittest.main()
