"""BG2258: a path on a lesson class matches the units' Affects as a glob, and its `**/` stands
for no folder as well as for some."""
from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import loader  # noqa: E402

lessons = loader.load_script("lessons")


class GlobTests(unittest.TestCase):
    def _matched(self, held: str, affects: str) -> bool:
        with tempfile.TemporaryDirectory() as tmp:
            store = Path(tmp) / lessons.STORE_FILE
            store.parent.mkdir(parents=True)
            store.write_text(json.dumps({"id": "LC-001", "state": "active",
                                         "files": [held]}) + "\n", encoding="utf-8")
            return lessons.scoped_matches(tmp, {"US0001": [affects]})["US0001"] == ["LC-001"]

    def _check(self, held: str, meets: tuple, misses: tuple) -> None:
        for path, expected in [(p, True) for p in meets] + [(p, False) for p in misses]:
            # either side of the match may hold the glob
            for one, other in ((held, path), (path, held)):
                with self.subTest(held=one, affects=other):
                    self.assertIs(self._matched(one, other), expected)

    def test_a_double_star_matches_no_folder_too(self) -> None:
        self._check("src/**/*.py", ("src/widget.py", "src/a/widget.py", "src/a/b/widget.py"),
                    ("lib/widget.py", "srcwidget.py", "src/widget.pyc"))
        self._check("**/x.py", ("x.py", "a/x.py", "a/b/x.py"), ("ax.py", "a/ax.py"))
        self._check("src/**/a/**/x.py", ("src/a/x.py", "src/q/a/r/x.py"), ("src/x.py",))
        self._check("src/**", ("src/widget.py", "src/a/widget.py"), ("lib/widget.py", "srcx"))
        self._check("src/*.py", ("src/widget.py",), ("lib/widget.py", "src/widget.txt"))

    def test_only_a_whole_double_star_folder_may_be_left_out(self) -> None:
        self._check("src**/x.py", ("src/a/x.py", "srcs/x.py"), ("srcx.py",))
        self._check("src/*/x.py", ("src/a/x.py",), ("src/x.py",))


if __name__ == "__main__":
    unittest.main()
