"""BG2065: a blast caller entry names the import's own line, counted in newlines only."""
from __future__ import annotations

import importlib.util
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT_PATH = Path(__file__).resolve().parent.parent / "repo_map.py"
_spec = importlib.util.spec_from_file_location("repo_map_blast_under_test", SCRIPT_PATH)
assert _spec and _spec.loader
repo_map = importlib.util.module_from_spec(_spec)
sys.modules["repo_map_blast_under_test"] = repo_map
_spec.loader.exec_module(repo_map)


class BlastLineTests(unittest.TestCase):
    def _line(self, source: str) -> int:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "caller.py").write_bytes(source.encode("utf-8"))
            (root / "target.py").write_text("X = 1\n")
            files = {"caller.py": {"imports": ["target"]}, "target.py": {"imports": []}}
            groups = repo_map.blast_entries(root, files, ["target.py"])
        self.assertEqual([p for p, _ in groups["Callers"]], ["caller.py"])
        return groups["Callers"][0][1]

    def test_a_plain_caller_names_its_import_line(self) -> None:
        self.assertEqual(self._line("# c\nimport target\n"), 2)

    def test_a_form_feed_does_not_shift_the_caller_line(self) -> None:
        self.assertEqual(self._line("A = 1\n\x0c\nimport target\n"), 3)

    def test_other_separators_do_not_shift_the_caller_line(self) -> None:
        self.assertEqual(self._line("A = 1\x0b\x1c \nimport target\n"), 2)

    def test_carriage_returns_count_as_newlines(self) -> None:
        self.assertEqual(self._line("A = 1\r\nB = 2\rimport target\r\n"), 3)

    def test_carriage_returns_count_in_an_unparseable_caller(self) -> None:
        self.assertEqual(self._line("x = (\r\ry = 1\rimport target\r"), 4)

    def test_an_unparseable_caller_names_its_import_line(self) -> None:
        src = "# import target below\nx = (\nimport target\n"
        self.assertEqual(self._line(src), 3)

    def test_an_unparseable_caller_with_a_form_feed(self) -> None:
        self.assertEqual(self._line("# target\n\x0c\nimport target\nx = (\n"), 3)

    def test_an_unparseable_caller_skips_an_indented_docstring_usage_line(self) -> None:
        src = '"""Usage:\n\n    from target import X\n"""\nx = (\nimport target\n'
        self.assertEqual(self._line(src), 6)

    def test_an_unparseable_caller_does_not_take_an_indented_import(self) -> None:
        self.assertEqual(self._line("x = (\n    import target\n"), 1)

    def test_an_unparseable_caller_skips_a_from_comment_line(self) -> None:
        self.assertEqual(self._line("# from target\ndef (:\nfrom target import X\n"), 3)


if __name__ == "__main__":
    unittest.main()
