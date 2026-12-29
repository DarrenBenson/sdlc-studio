"""persona_memory.py add on a store that can be read and not written (BG2237)."""
# test-census-subject: .claude/skills/sdlc-studio/scripts/persona_memory.py
from __future__ import annotations

import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gitutil  # noqa: E402 - confined git for the fixture repo

SCRIPT = Path(__file__).resolve().parent.parent / "persona_memory.py"


class UnwritableStoreTests(unittest.TestCase):
    def setUp(self) -> None:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        seats = self.root / "sdlc-studio" / "personas" / "seats"
        seats.mkdir(parents=True)
        (seats / "qa.md").write_text("<!-- role: qa -->\n# Sam - qa seat\n\n## Lens\n\nx\n",
                                     encoding="utf-8")
        stories = self.root / "sdlc-studio" / "stories"
        stories.mkdir()
        (stories / "US0001-a-story.md").write_text("# US0001: A story\n\n> **Status:** Done\n",
                                                   encoding="utf-8")
        gitutil.git(["init", "-q"], self.root)
        self.store = seats.parent / "memory"

    def _add(self) -> subprocess.CompletedProcess:
        return subprocess.run(
            [sys.executable, str(SCRIPT), "--root", str(self.root), "add", "--persona", "qa",
             "--title", "A title", "--body", "A learning.", "--evidence", "US0001"],
            capture_output=True, text=True, timeout=120, check=False)

    def _refused(self, run: subprocess.CompletedProcess, reason: str) -> None:
        self.assertEqual(1, run.returncode, run.stderr)
        self.assertNotIn("Traceback", run.stderr)
        self.assertIn(str(self.store / "qa.md"), run.stderr)
        self.assertIn(reason, run.stderr)

    def test_add_to_a_store_that_cannot_be_written_is_refused(self) -> None:
        """Kills: the write left unguarded (a traceback), and a refusal exiting 2 or naming
        no reason."""
        self.store.write_text("not a folder\n", encoding="utf-8")   # holds for root too
        self._refused(self._add(), "File exists")
        self.assertEqual("not a folder\n", self.store.read_text(encoding="utf-8"))

    @unittest.skipIf(os.geteuid() == 0, "root writes into any folder")
    def test_add_to_a_read_only_folder_is_refused_and_writes_nothing(self) -> None:
        """Kills: only the folder's making guarded, leaving the file's write to traceback."""
        self.store.mkdir()
        self.store.chmod(0o500)
        self.addCleanup(self.store.chmod, 0o755)
        self._refused(self._add(), "Permission denied")
        self.assertEqual([], list(self.store.iterdir()))


if __name__ == "__main__":
    unittest.main()
