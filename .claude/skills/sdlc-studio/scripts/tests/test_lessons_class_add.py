"""`lessons.py class-add` records one failure class in the project's store outside a retro.

A retro records a class from a `[new: <class name>]` Try item when `retro.py extract` runs at the
close. A class found mid-run needs the same row without a retro: `class-add` appends one validated
active row to `sdlc-studio/lessons.jsonl` through the store's own functions, with the next `LC-`
code, the open run's id and the source, so `lessons classes` lists it and the lane brief's build
digest carries it. A duplicate class or a phase the digest does not know is refused and leaves the
store byte-identical.

Driven through `lessons.main`, the shipped entry point, in throwaway project roots.
"""
# test-census-subject: .claude/skills/sdlc-studio/scripts/lessons.py
from __future__ import annotations

import contextlib
import io
import json
import re
import sys
import tempfile
import unittest
import unittest.mock
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import loader  # noqa: E402

lessons = loader.load_script("lessons")

SKILL = Path(__file__).resolve().parents[2]
STORE = Path("sdlc-studio") / "lessons.jsonl"
RUN = "RUN-CLASSADD01"
KNOWN = {"id": "LC-001", "class": "mutant never applied",
         "rule": "Assert a mutation applied before trusting its verdict.",
         "behaviour": "Count the replaced text first.", "inject": ["build"], "hits": [],
         "state": "active", "recorded_run": "RUN-OLD", "recorded_source": "retro:RETRO0001"}


def _cli(argv: list[str]) -> tuple[int, str]:
    out = io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
        try:
            rc = lessons.main(argv)
        except SystemExit as exc:  # argparse refuses a flag value by exiting
            rc = exc.code
    return rc, out.getvalue()


def _store(root: Path, *rows: dict) -> Path:
    path = root / STORE
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("".join(json.dumps(r) + "\n" for r in rows), encoding="utf-8")
    return path


def _open_run(root: Path, run: str = RUN) -> None:
    p = root / "sdlc-studio" / ".local" / "run-state.json"
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps({"schema": 1, "run_id": run, "started_at": "2026-11-15T00:00:00Z",
                             "ended_at": None, "outcome": "running", "batch": ["BG0001"]}),
                 encoding="utf-8")


def _add(root: Path, name: str, *phases: str, source: str = "finding:critic",
         extra: tuple[str, ...] = ()) -> tuple[int, str]:
    argv = ["class-add", "--root", str(root), "--lessons-dir", str(root / "registry"),
            "--class", name, "--rule", "A lane reads its brief once.",
            "--behaviour", "Read the brief, then the notes, each once.", "--source", source]
    for p in phases:
        argv += ["--phase", p]
    return _cli(argv + list(extra))


class ClassAddTests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        self.path = _store(self.root, KNOWN)

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def _rows(self) -> list[dict]:
        return [json.loads(line) for line in self.path.read_text(encoding="utf-8").splitlines()
                if line.strip()]

    def test_a_class_row_reaches_the_store_and_the_digest(self) -> None:
        """MUTANT: write to the `lessons/` registry, drop the code, the run or the source, or
        write a row `load_store` refuses - the digest then skips the class."""
        _open_run(self.root)
        rc, out = _add(self.root, "brief read twice", "build", "review",
                       source="finding:BG0001")
        self.assertEqual(rc, 0, out)
        rows = self._rows()
        self.assertEqual([r["id"] for r in rows], ["LC-001", "LC-002"])
        self.assertEqual(rows[0], KNOWN, "the existing row was rewritten")
        row = rows[1]
        self.assertEqual(row["class"], "brief read twice")
        self.assertEqual(row["state"], "active")
        self.assertEqual(row["inject"], ["build", "review"])
        self.assertEqual(row["hits"], [])
        self.assertEqual(row["recorded_run"], RUN)
        self.assertEqual(row["recorded_source"], "finding:BG0001")
        self.assertEqual(row["rule"], "A lane reads its brief once.")
        self.assertIn("LC-002", out)
        self.assertFalse((self.root / "registry").exists(), "a row reached the lessons/ registry")
        self.assertFalse((self.root / "sdlc-studio" / "retros").exists(),
                         "a row reached the project lessons log")
        # The store still loads as a store, the listing names the code, and the build digest
        # the lane brief renders carries the class.
        self.assertEqual([r["id"] for r in lessons.load_store(self.root)], ["LC-001", "LC-002"])
        rc, listing = _cli(["classes", "--root", str(self.root)])
        self.assertEqual(rc, 0, listing)
        self.assertRegex(listing, r"LC-002\s+active\s+0 hit\(s\)\s+brief read twice")
        digest = lessons.phase_digest(self.root, "build")
        self.assertEqual(digest["error"], "")
        self.assertIn("LC-002", [r["id"] for r in digest["lessons"]])
        self.assertIn("LC-002 brief read twice", "\n".join(lessons.render_phase(digest)))
        self.assertNotIn("LC-002", [r["id"] for r in lessons.phase_digest(self.root, "plan")
                                    ["lessons"]])

    def test_no_open_run_records_no_run(self) -> None:
        """MUTANT: stamp a run that is not open - the close then reads a repeat against it."""
        _open_run(self.root, "RUN-CLOSED")
        state = self.root / "sdlc-studio" / ".local" / "run-state.json"
        closed = json.loads(state.read_text(encoding="utf-8"))
        state.write_text(json.dumps({**closed, "outcome": "partial"}), encoding="utf-8")
        rc, out = _add(self.root, "brief read twice", "build", extra=("--format", "json"))
        self.assertEqual(rc, 0, out)
        self.assertEqual(json.loads(out)["id"], "LC-002")
        self.assertEqual(self._rows()[1]["recorded_run"], "")

    def test_a_duplicate_class_or_unknown_phase_is_refused(self) -> None:
        """MUTANT: append the duplicate, store the unknown phase, or write before refusing."""
        before = self.path.read_bytes()
        refusals = {
            "duplicate name": (["Mutant-Never  Applied", "build"], "LC-001"),
            "a class code as a name": (["lc-099", "build"], "class code"),
            "unknown phase": (["brief read twice", "build", "deploy"], "deploy"),
            "blank rule": (None, "rule"),
        }
        for case, (args, reason) in refusals.items():
            with self.subTest(case):
                if args is None:
                    rc, out = _cli(["class-add", "--root", str(self.root), "--class", "fresh",
                                    "--rule", "  ", "--behaviour", "b", "--phase", "build",
                                    "--source", "s"])
                else:
                    rc, out = _add(self.root, *args)
                self.assertNotEqual(rc, 0, out)
                self.assertIn(reason, out)
                self.assertEqual(self.path.read_bytes(), before, "the store changed on a refusal")
        # The positive control: a new class at a known phase is recorded.
        rc, out = _add(self.root, "brief read twice", "plan")
        self.assertEqual(rc, 0, out)
        self.assertEqual([r["id"] for r in self._rows()], ["LC-001", "LC-002"])


def _unit(root: Path, uid: str, affects: str) -> None:
    path = root / "sdlc-studio" / "stories" / f"{uid}-x.md"
    path.parent.mkdir(parents=True, exist_ok=True)
    field = f"> **Affects:** {affects}\n" if affects else ""
    path.write_text(f"# {uid}: x\n\n> **Status:** Ready\n{field}", encoding="utf-8")


class HitFilesTests(unittest.TestCase):
    def setUp(self) -> None:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        _unit(self.root, "US0001", "./src/a.py, src/b.md, tests/test_a.py, tests/loader.py, "
                                   "changelog.d/US0001.md, sdlc-studio/trd.md, src/test_b.py, src/a.py")
        _unit(self.root, "US0002", "src/a.py, src/c.py")
        _unit(self.root, "US0003", "")

    def _files(self) -> dict:
        return {r["id"]: r.get("files") for r in lessons.load_store(self.root)}

    def test_a_hit_adds_the_units_files_to_the_class(self) -> None:
        """A retro item naming a unit (`retro.py extract`), then a unit's REJECT (the close's
        `close_pass`), each add the unit's source files once."""
        _store(self.root, KNOWN, {**KNOWN, "id": "LC-002", "class": "two", "files": ["src/z.py"]},
               {**KNOWN, "id": "LC-003", "class": "three",
                "hits": [{"run": "R", "unit": "US0002", "source": "old"}]})
        retros = self.root / "sdlc-studio" / "retros"
        retros.mkdir(parents=True)
        (retros / "RETRO0001-x.md").write_text(
            "# RETRO0001: x\n\n## Keep\n\n- k\n\n## Stop\n\n- s\n\n## Try\n\n"
            "- [LC-001] US0001: it came back.\n- [LC-002] US0003: it came back.\n",
            encoding="utf-8")
        retro = loader.load_script("retro")
        with contextlib.redirect_stdout(io.StringIO()) as out:
            rc = retro.main(["--root", str(self.root), "extract", "--id", "RETRO0001"])
        self.assertEqual(0, rc, out.getvalue())
        self.assertEqual({"LC-001": ["src/a.py", "src/b.md"], "LC-002": ["src/z.py"],
                          "LC-003": None}, self._files(), "a hit already stored adds nothing")
        cited = [("LC-001", "US0002", "again"), ("LC-002", "", "no unit")]
        with unittest.mock.patch.object(_critic(), "cited_lessons", return_value=cited):
            lessons.close_pass(self.root, RUN, {})
        self.assertEqual({"LC-001": ["src/a.py", "src/b.md", "src/c.py"],
                          "LC-002": ["src/z.py"], "LC-003": None}, self._files())

    def test_the_store_is_filled_once_from_its_hits(self) -> None:
        """MUTANT: add the files again on the second run; list a filled class as general."""
        hit = [{"run": "R", "unit": "US0002", "source": "s"},
               {"run": "R", "unit": "US0001", "source": "t"}]
        one = [{"run": "R", "unit": "US0002", "source": "s"},
               {"run": "S", "unit": "US0002", "source": "u"},
               {"run": "R", "unit": "US0003", "source": "s"}]
        wide = [f"src/f{n}.py" for n in range(lessons.SCOPE_MAX + 1)]
        path = _store(self.root, {**KNOWN, "hits": hit},
                      {**KNOWN, "id": "LC-002", "class": "two",
                       "hits": [{"run": "R", "unit": "US0003", "source": "s"}]},
                      {**KNOWN, "id": "LC-003", "class": "three", "files": wide, "hits": hit},
                      {**KNOWN, "id": "LC-004", "class": "four", "state": "retired",
                       "hits": hit},
                      {**KNOWN, "id": "LC-005", "class": "five", "hits": one})
        rc, out = _cli(["class-files", "--fill", "--root", str(self.root)])
        self.assertEqual(0, rc, out)
        files = self._files()
        both = ["src/a.py", "src/c.py", "src/b.md"]
        self.assertEqual(both, files["LC-001"])
        self.assertEqual(["src/a.py", "src/c.py"], files["LC-005"])
        self.assertIsNone(files["LC-002"])
        self.assertEqual(wide + both, files["LC-003"])
        self.assertIsNone(files["LC-004"], "only the live classes are filled")
        self.assertIn("LC-001 applies to src/a.py, src/b.md, src/c.py", out)
        self.assertIn("LC-005 general (2 files backed by hits of 1 unit(s), scoped from 2)", out)
        self.assertIn("LC-002 general (no files)", out)
        self.assertIn(f"LC-003 general ({len(wide) + 3} files, over the limit of "
                      f"{lessons.SCOPE_MAX})", out)
        before = path.read_bytes()
        rc, out = _cli(["class-files", "--fill", "--root", str(self.root)])
        self.assertEqual(0, rc, out)
        self.assertIn("nothing changed", out)
        self.assertEqual(before, path.read_bytes())

    def test_one_units_hit_leaves_a_class_general_and_a_second_units_scopes_it(self) -> None:
        """A class about process is not silenced by its first hit. A person's files scope at
        once; an escape's files are a tool's, so they wait for hits like any others."""
        _store(self.root, KNOWN, {**KNOWN, "id": "LC-002", "class": "two", "files": ["src/z.py"]},
               {**KNOWN, "id": "LC-003", "class": "three", "files": ["src/z.py"],
                "recorded_source": "escape:BG0001"})

        def hit(unit: str, source: str) -> list[set]:
            rows = lessons.load_store(self.root)
            for row in rows:
                lessons.add_hit(row, RUN, unit, source)
            lessons.save_store(self.root, rows)
            return [lessons.scope_of(r) for r in lessons.load_store(self.root)]

        self.assertEqual([set(), {"src/z.py"}, set()],
                         [lessons.scope_of(r) for r in lessons.load_store(self.root)])
        one, person, escaped = hit("US0001", "retro:R1")
        self.assertEqual((set(), {"src/z.py", "src/a.py", "src/b.md"}, set()),
                         (one, person, escaped))
        self.assertEqual(set(), hit("US0001", "critic:R2")[0], "the same unit again is one")
        two, _person, escaped = hit("US0002", "retro:R3")
        self.assertEqual({"src/a.py", "src/b.md", "src/c.py"}, two)
        self.assertEqual({"src/z.py", "src/a.py", "src/b.md", "src/c.py"}, escaped)

    def test_a_class_marked_general_stays_general_until_the_mark_is_lifted(self) -> None:
        hits = [{"run": "R", "unit": "US0001", "source": "s"},
                {"run": "R", "unit": "US0002", "source": "t"}]
        path = _store(self.root, {**KNOWN, "hits": hits})

        def files(*argv: str) -> str:
            rc, out = _cli(["class-files", *argv, "--root", str(self.root)])
            self.assertEqual(0, rc, out)
            return out

        self.assertIn("LC-001 general (marked general)", files("--general", "LC-001"))
        self.assertIn("LC-001 general (marked general)", files("--fill"))
        rows = lessons.load_store(self.root)
        lessons.add_hit(rows[0], RUN, "US0002", "retro:R9")
        lessons.save_store(self.root, rows)
        self.assertEqual(set(), lessons.scope_of(lessons.load_store(self.root)[0]))
        self.assertIn("LC-001 applies to src/a.py", files("--scoped", "LC-001"))
        before = path.read_bytes()
        rc, out = _cli(["class-files", "--general", "LC-099", "--root", str(self.root)])
        self.assertEqual((1, before), (rc, path.read_bytes()), out)

    def test_a_mark_that_changes_nothing_does_not_write_the_store(self) -> None:
        """MUTANT: save the store whether or not the mark changed."""
        path = _store(self.root, KNOWN)

        def files(*argv: str) -> None:
            rc, out = _cli(["class-files", *argv, "--root", str(self.root)])
            self.assertEqual(0, rc, out)

        def untouched(*argv: str) -> None:
            # a rewrite in the same bytes is still a write: the hand spacing would be lost
            path.write_text(path.read_text().replace('": ', '":  '), encoding="utf-8")
            before = path.read_bytes()
            files(*argv)
            self.assertEqual(before, path.read_bytes(), argv)

        untouched("--scoped", "LC-001")
        files("--general", "LC-001")
        self.assertIn(lessons.GENERAL_MARK, path.read_text())
        untouched("--general", "LC-001")
        files("--scoped", "LC-001")
        self.assertNotIn(lessons.GENERAL_MARK, path.read_text())



def _critic():
    loader.load_script("critic")
    return sys.modules["critic"]


class ClassAddDocsTests(unittest.TestCase):
    PAGES = ("help/lessons.md", "reference-scripts.md")

    def _text(self, page: str) -> str:
        return " ".join((SKILL / page).read_text(encoding="utf-8").split())

    def test_both_pages_name_class_add_beside_retro_extract_and_the_store(self) -> None:
        for page in self.PAGES:
            with self.subTest(page):
                text = self._text(page)
                self.assertIn("class-add", text)
                self.assertIn("retro.py extract", text)
                self.assertIn("[new: <class name>]", text)
                self.assertIn("sdlc-studio/lessons.jsonl", text)
                self.assertRegex(text, r"lane brief reads the store, not the `lessons/` registry")

    def test_documented_flags_are_flags_the_parser_takes(self) -> None:
        parser = lessons.build_parser()
        sub = next(a for a in parser._actions if a.dest == "cmd").choices["class-add"]
        taken = set(sub._option_string_actions)
        for page in self.PAGES:
            with self.subTest(page):
                spans = re.findall(r"`[^`]*class-add[^`]*`", self._text(page))
                self.assertTrue(spans, f"{page} gives no class-add invocation")
                flags = {f for s in spans for f in re.findall(r"--[a-z][a-z-]*", s)}
                self.assertTrue({"--class", "--rule", "--behaviour", "--phase",
                                 "--source"} <= flags, f"{page} omits a required flag")
                self.assertEqual(flags - taken, set(), f"{page} documents flags class-add "
                                                       f"does not take")


if __name__ == "__main__":
    unittest.main()
