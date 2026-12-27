"""US1368: a flag-passed field carrying a completed-substitution mark is refused, and the same
text through `--fields-file` is filed verbatim."""
from __future__ import annotations

import contextlib
import importlib.util
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent))
SCRIPT = HERE.parent / "file_finding.py"


def _load():
    spec = importlib.util.spec_from_file_location("file_finding", SCRIPT)
    mod = importlib.util.module_from_spec(spec)
    sys.modules["file_finding"] = mod
    spec.loader.exec_module(mod)
    return mod


ff = _load()

#: What a shell leaves when `python3 x.py` was backticked inside the flag value.
MANGLED = "US0251 AC2 runs ."


def _seed(root: Path) -> Path:
    d = root / "sdlc-studio" / "bugs"
    d.mkdir(parents=True)
    (d / "_index.md").write_text(
        "# Bug Registry\n\n| Status | Count |\n| --- | --- |\n| Open | 0 |\n| Fixed | 0 |\n\n"
        "| ID | Title | Status | Severity | Created | Updated |\n| --- | --- | --- | --- | --- | --- |\n",
        encoding="utf-8")
    (root / "src").mkdir()
    (root / "src" / "thing.py").write_text("x = 1\n", encoding="utf-8")
    return d


def _run(argv: list[str]) -> tuple[int, str, str]:
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        rc = ff.main(argv)
    return rc, out.getvalue(), err.getvalue()


BASE = ["--type", "bug", "--title", "t", "--severity", "high", "--steps", "r", "--fix", "f",
        "--affects", "src/thing.py", "--points", "3", "--size", "M"]


class FileFindingSubstitutionRefusalTests(unittest.TestCase):
    def test_a_flag_field_with_a_substitution_mark_is_refused_and_mints_nothing(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            bugs = _seed(root)
            rc, _, err = _run(["file", *BASE, "--summary", MANGLED, "--root", str(root)])
            self.assertNotEqual(rc, 0)
            self.assertIn("--summary", err)
            self.assertIn("space before punctuation", err)
            self.assertIn("--fields-file", err)
            self.assertEqual([p.name for p in bugs.glob("*.md")], ["_index.md"])
            # positive control: the same call with clean text files
            rc, out, _ = _run(["file", *BASE, "--summary", "US0251 AC2 runs the audit.",
                               "--root", str(root)])
            self.assertEqual(rc, 0, out)
            self.assertEqual(len(list(bugs.glob("BG*.md"))), 1)

    def test_the_same_text_through_a_fields_file_is_filed_verbatim(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            bugs = _seed(root)
            doc = root / "finding.json"
            doc.write_text(json.dumps({
                "title": "t", "severity": "high", "summary": MANGLED, "steps": "r", "fix": "f",
                "affects": "src/thing.py", "points": 3, "size": "M"}), encoding="utf-8")
            rc, out, err = _run(["file", "--type", "bug", "--fields-file", str(doc),
                                 "--root", str(root)])
            self.assertEqual(rc, 0, err)
            self.assertNotIn("refused", err)
            filed = next(bugs.glob("BG*.md"))
            self.assertIn(MANGLED, filed.read_text(encoding="utf-8"))

    def test_only_a_completed_substitution_refuses_other_hazards_still_warn(self) -> None:
        for text in ("run `git status and read it", "capture $(git rev-parse HEAD)",
                     "continue the command \\"):
            self.assertFalse(
                ff.refuse_completed_substitution({"summary": text}, "file", stream=io.StringIO()),
                text)
            self.assertTrue(ff.shell_hazards({"summary": text}))


class ListFieldTests(unittest.TestCase):
    """US1389: each `--ac` and `--option` entry is checked as `--summary` is."""

    def test_hazards_in_criteria_and_options_are_reported(self) -> None:
        clean = "the audit reports each file."
        commands = {
            "file": lambda root, extra: _run(["file", *BASE, *extra, "--root", str(root)]),
            "new": lambda root, extra: _run_new(["new", "--type", "cr", "--title", "t",
                                                 *extra, "--root", str(root)])}
        for name, run in commands.items():
            for flag in ("--ac", "--option"):
                with self.subTest(command=name, flag=flag), tempfile.TemporaryDirectory() as d:
                    root = Path(d)
                    _seed(root)
                    # second in its list, so every entry is read and not only the first
                    _, _, err = run(root, [flag, clean, flag, "capture $(git rev-parse HEAD)"])
                    self.assertIn(f"  {flag}: a `$(`", err)
                    rc, _, err = run(root, [flag, clean, flag, MANGLED])
                    self.assertNotEqual(rc, 0)
                    self.assertIn(f"  {flag}: ", err)
                    self.assertIn("refused", err)
                    _, _, err = run(root, [flag, clean, flag, clean])
                    self.assertNotIn("shell", err)
        for key in ("acs", "options"):
            for held in ("run `git status", ["run `git status"]):
                with self.subTest(key=key, held=held):
                    self.assertEqual([key], [k for k, _ in ff.shell_hazards({key: held})])
            self.assertEqual([], ff.shell_hazards({key: [clean, 3, None]}))


def _run_new(argv: list[str]) -> tuple[int, str, str]:
    import artifact  # noqa: PLC0415 - the creator, beside the filer
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        rc = artifact.main(argv)
    return rc, out.getvalue(), err.getvalue()


if __name__ == "__main__":
    unittest.main()
