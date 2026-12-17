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



class StaleMapTests(unittest.TestCase):
    """A note names the map's age and says so when a newer commit outdates its callers."""

    def _git(self, root: Path, *argv: str) -> None:
        import os
        import subprocess
        env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
        env.update(GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@e", GIT_COMMITTER_NAME="t",
                   GIT_COMMITTER_EMAIL="t@e", HOME=str(root))
        subprocess.run(["git", "-C", str(root), *argv], check=True, capture_output=True, env=env)

    def _project(self, root: Path) -> None:
        (root / "sdlc-studio" / "bugs").mkdir(parents=True)
        (root / "sdlc-studio" / "bugs" / "BG9001-x.md").write_text(
            "# BG9001: x\n\n> **Status:** Open\n> **Affects:** target.py\n")
        (root / "target.py").write_text("X = 1\n")
        (root / "a.py").write_text("import target\n")
        self._git(root, "init", "-q")
        self._git(root, "add", "-A")
        self._git(root, "commit", "-qm", "one")
        repo_map.cmd_build(repo_map.build_parser().parse_args(["build", "--root", str(root)]))

    def test_a_fresh_map_is_stamped_and_not_called_stale(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._project(root)
            note = repo_map.blast_note(root, "BG9001")
        self.assertIn("Map: generated_at 20", note)
        self.assertIn("commit ", note)
        self.assertNotIn("STALE", note)
        self.assertIn("a.py:1", note)

    def test_a_new_importer_committed_after_the_map_says_the_map_is_stale(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._project(root)
            (root / "b.py").write_text("import target\n")
            self._git(root, "add", "b.py")
            self._git(root, "commit", "-qm", "two")
            note = repo_map.blast_note(root, "BG9001")
        self.assertIn("STALE MAP", note)
        self.assertIn("repo_map.py build", note)
        self.assertIn("b.py", note)

    def test_a_commit_of_a_file_the_map_lacks_is_stale(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._project(root)
            (root / "notes.txt").write_text("x\n")
            (root / "a.py").write_text("import target\n")  # same importer, but touched
            self._git(root, "add", "notes.txt")
            self._git(root, "commit", "-qm", "two")
            note = repo_map.blast_note(root, "BG9001")
        self.assertIn("STALE MAP", note)  # notes.txt is not in the map: a possible new importer

    def test_a_map_naming_no_commit_is_judged_by_time(self) -> None:
        import json
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._project(root)
            mp = root / "sdlc-studio" / ".local" / "repo-map.json"
            data = json.loads(mp.read_text())
            data.pop("commit")
            data["generated_at"] = "2000-01-01T00:00:00Z"
            mp.write_text(json.dumps(data))
            note = repo_map.blast_note(root, "BG9001")
        self.assertIn("commit not recorded", note)
        self.assertIn("STALE MAP", note)

    def test_no_checkout_says_the_age_was_not_checked(self) -> None:
        import json
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._project(root)
            import shutil
            shutil.rmtree(root / ".git")
            note = repo_map.blast_note(root, "BG9001")
            self.assertIn("Map age: not checked", note)
            (root / "sdlc-studio" / ".local" / "repo-map.json").write_text("[1]")
            with self.assertRaises(repo_map.BlastRefused):
                repo_map.blast_note(root, "BG9001")

    def test_an_unreadable_map_is_a_refusal_not_a_crash(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._project(root)
            from unittest import mock
            for exc in (OSError("disk"), ValueError("bad")):
                with mock.patch.object(repo_map.sdlc_md, "read_json", side_effect=exc):
                    with self.assertRaises(repo_map.BlastRefused):
                        repo_map.blast_note(root, "BG9001")

    def test_the_brief_section_carries_the_stale_line(self) -> None:
        import critic
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._project(root)
            (root / "b.py").write_text("import target\n")
            self._git(root, "add", "b.py")
            self._git(root, "commit", "-qm", "two")
            section = critic.blast_section(root, "BG9001")
        self.assertTrue(section.startswith("Blast radius\n"))
        self.assertIn("STALE MAP", section)

    def _commit(self, root: Path, rel: str, text: str) -> str:
        (root / rel).write_text(text)
        self._git(root, "add", rel)
        self._git(root, "commit", "-qm", f"touch {rel}")
        return repo_map.blast_note(root, "BG9001")

    def test_a_commit_to_the_affects_file_alone_says_stale(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._project(root)
            note = self._commit(root, "target.py", "X = 2\n")
        self.assertIn("STALE MAP", note)
        self.assertIn("e.g. target.py", note)

    def test_a_commit_to_a_mapped_importer_alone_says_stale(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._project(root)
            note = self._commit(root, "a.py", "import target\nY = 1\n")
        self.assertIn("STALE MAP", note)
        self.assertIn("e.g. a.py", note)

    def test_a_mapped_file_that_starts_importing_the_affects_file_says_stale(self) -> None:
        """The map holds c.py with no import; c.py then imports target, and no other file moves."""
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "c.py").write_text("Z = 1\n")
            self._project(root)
            note = self._commit(root, "c.py", "import target\n")
        self.assertIn("STALE MAP", note)
        self.assertIn("e.g. c.py", note)

    def test_an_unrelated_mapped_edit_with_the_same_imports_is_not_stale(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "c.py").write_text("import os\nZ = 1\n")
            self._project(root)
            note = self._commit(root, "c.py", "import os\nZ = 2\n")
        self.assertNotIn("STALE", note)

    def test_a_naive_generated_at_is_read_as_utc_not_refused(self) -> None:
        import json
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._project(root)
            mp = root / "sdlc-studio" / ".local" / "repo-map.json"
            data = json.loads(mp.read_text())
            data.pop("commit")
            data["generated_at"] = "2000-01-01T00:00:00"
            mp.write_text(json.dumps(data))
            note = repo_map.blast_note(root, "BG9001")
        self.assertIn("STALE MAP", note)


if __name__ == "__main__":
    unittest.main()
