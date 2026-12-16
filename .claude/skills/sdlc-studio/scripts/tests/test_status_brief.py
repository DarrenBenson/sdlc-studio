"""The one-line summary `status --brief` that help/status.md documents."""
# test-census-subject: .claude/skills/sdlc-studio/scripts/status.py
from __future__ import annotations

import contextlib
import importlib.util
import io
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT_PATH = Path(__file__).resolve().parent.parent / "status.py"
_spec = importlib.util.spec_from_file_location("status_brief_subject", SCRIPT_PATH)
assert _spec and _spec.loader
status = importlib.util.module_from_spec(_spec)
sys.modules["status_brief_subject"] = status
_spec.loader.exec_module(status)


def _seed(root: Path) -> None:
    base = root / "sdlc-studio"
    for sub in ("epics", "stories"):
        (base / sub).mkdir(parents=True)
    for name in ("prd.md", "trd.md"):
        (base / name).write_text("# x\n", encoding="utf-8")
    (base / "epics" / "EP0001-x.md").write_text("# E\n\n> **Status:** Done\n", encoding="utf-8")
    (base / "stories" / "US0001-x.md").write_text("# S\n\n> **Status:** Done\n", encoding="utf-8")


def _run(argv: list[str]) -> tuple[int, str]:
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        rc = status.main(argv)
    return rc, out.getvalue()


class BriefTests(unittest.TestCase):
    def test_brief_prints_one_line(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            _seed(Path(d))
            rc, text = _run(["--root", d, "--brief"])
        self.assertEqual(rc, 0)
        lines = text.splitlines()
        self.assertEqual(len(lines), 1, text)
        line = lines[0]
        self.assertTrue(line.startswith("SDLC: "), line)
        self.assertIn("epics 1 (100% ready+)", line)
        self.assertIn("stories 1 (100% done)", line)
        self.assertIn("TRD yes", line)
        self.assertIn("TSD no", line)
        self.assertIn("next /sdlc-studio tsd", line)

    def test_brief_after_the_pillars_verb_prints_one_line(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            _seed(Path(d))
            rc, text = _run(["pillars", "--root", d, "--brief"])
        self.assertEqual(rc, 0)
        self.assertEqual(len(text.splitlines()), 1, text)

    def test_without_brief_the_dashboard_is_longer(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            _seed(Path(d))
            _, text = _run(["--root", d])
        self.assertGreater(len(text.splitlines()), 1)

    def test_brief_on_an_empty_tree_is_still_one_line(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            rc, text = _run(["--root", d, "--brief"])
        self.assertEqual(rc, 0)
        self.assertEqual(len(text.splitlines()), 1, text)
        self.assertIn("next /sdlc-studio prd", text)
        self.assertIn("TRD no | TSD no", text)

    def test_brief_reports_a_present_tsd(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            _seed(Path(d))
            (Path(d) / "sdlc-studio" / "tsd.md").write_text("# x\n", encoding="utf-8")
            _, text = _run(["--root", d, "--brief"])
        self.assertIn("TRD yes | TSD yes", text)

    def test_brief_before_the_verb_still_prints_one_line(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            _seed(Path(d))
            rc, text = _run(["--brief", "pillars", "--root", d])
        self.assertEqual(rc, 0)
        self.assertEqual(len(text.splitlines()), 1, text)


class BriefLineFieldTests(unittest.TestCase):
    """Every figure in the line comes from its own field: each value below is distinct."""

    def test_each_brief_line_field_is_pinned(self) -> None:
        data = {
            "requirements": {
                "epics": {"total": 7}, "epics_ready_pct": 41,
                "stories": {"total": 23}, "stories_done_pct": 58,
            },
            "code": {"trd": True},
            "tests": {"tsd": False},
            "reviews": {"review_files": 13},
        }
        line = status.brief_line(data, {"next_command": "hint-cmd"})
        self.assertEqual(
            line,
            "SDLC: epics 7 (41% ready+), stories 23 (58% done)"
            " | TRD yes | TSD no | reviews 13 | next /sdlc-studio hint-cmd")


class BriefDocSampleTests(unittest.TestCase):
    """The sample line in help/status.md must be one `status --brief` can print."""

    HELP = Path(__file__).resolve().parent.parent.parent / "help" / "status.md"

    def _sample(self) -> str:
        lines = [ln for ln in self.HELP.read_text(encoding="utf-8").splitlines()
                 if ln.startswith("SDLC: ")]
        self.assertEqual(len(lines), 1, lines)
        return lines[0]

    def test_the_help_sample_is_reachable(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            base = root / "sdlc-studio"
            for sub in ("epics", "stories", "reviews"):
                (base / sub).mkdir(parents=True)
            for name in ("prd.md", "trd.md"):
                (base / name).write_text("# x\n", encoding="utf-8")
            for n, st in enumerate(("Ready", "Done", "Draft"), start=1):
                (base / "epics" / f"EP{n:04d}-x.md").write_text(
                    f"# E\n\n> **Status:** {st}\n", encoding="utf-8")
            for n in range(1, 13):
                (base / "stories" / f"US{n:04d}-x.md").write_text(
                    "# S\n\n> **Status:** Done\n", encoding="utf-8")
            for n in (1, 2):
                (base / "reviews" / f"RV{n:04d}-x.md").write_text("# R\n", encoding="utf-8")
            rc, text = _run(["--root", d, "--brief"])
        self.assertEqual(rc, 0)
        self.assertEqual(text.strip(), self._sample())



class DashboardBriefTests(unittest.TestCase):
    def _forms(self, d: str) -> list[str]:
        return [_run(argv)[1] for argv in (
            ["dashboard", "--root", d, "--brief"],
            ["--root", d, "--brief"],
            ["pillars", "--root", d, "--brief"],
        )]

    def test_dashboard_brief_is_the_same_one_line_as_the_other_brief_forms(self) -> None:
        for seeded in (True, False):
            with tempfile.TemporaryDirectory() as d:
                if seeded:
                    _seed(Path(d))
                rc, text = _run(["dashboard", "--root", d, "--brief"])
                self.assertEqual(rc, 0)
                self.assertEqual(len(text.splitlines()), 1, text)
                forms = self._forms(d)
                self.assertEqual(len(set(forms)), 1, forms)
                self.assertTrue(forms[0].startswith("SDLC: "), forms[0])

    def test_every_brief_form_comes_from_the_dashboard_renderer(self) -> None:
        for name, make in (
            ("brief_line", lambda orig: lambda data, hint: "REPLACED LINE"),
            ("render_dashboard", lambda orig: lambda *a, **k: (
                "REPLACED LINE" if k.get("brief") else orig(*a, **k))),
        ):
            original = getattr(status, name)
            setattr(status, name, make(original))
            try:
                with tempfile.TemporaryDirectory() as d:
                    _seed(Path(d))
                    forms = self._forms(d)
            finally:
                setattr(status, name, original)
            self.assertEqual(forms, ["REPLACED LINE\n"] * 3, name)

    def test_help_brief_mode_names_the_dashboard_form_and_matches_it(self) -> None:
        page = (SCRIPT_PATH.parent.parent / "help" / "status.md").read_text(encoding="utf-8")
        section = page.split("## Brief Mode", 1)[1].split("\n## ", 1)[0]
        self.assertIn("status.py\" dashboard --brief", section)
        self.assertIn("/sdlc-studio status --brief", section)
        sample = section.split("```text\n", 1)[1].split("\n```", 1)[0]
        with tempfile.TemporaryDirectory() as d:
            _seed(Path(d))
            real = _run(["dashboard", "--root", d, "--brief"])[1].strip()
        shape = lambda line: [  # noqa: E731
            f.split(" ")[0] if f.startswith("SDLC") else " ".join(
                w for w in f.split(" ") if not w[:1].isdigit() and not w.startswith("(")
                and w not in ("yes", "no") and not w.startswith("/"))
            for f in line.split(" | ")]
        self.assertEqual(shape(sample), shape(real), (sample, real))


if __name__ == "__main__":
    unittest.main()
