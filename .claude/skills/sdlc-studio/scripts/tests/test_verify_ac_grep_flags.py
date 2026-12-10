"""The `grep` Verify verb reads its leading flags as flags, and refuses a shell operator.

A line written the way an author writes grep (`grep -E 'a|b' file`, `grep -q -e foo file`)
used to hand the flag to the tool as the pattern, so the criterion searched for the text `-E`.
A dash token the verb does not know stays the pattern, and a line chaining two greps with `&&`
is refused rather than run, since `rg -q` exits 0 on a match in the paths it can read even when
`&&` and `grep` are named as paths. Each case runs through `run_verifier` on a real file.
"""
from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import verify_ac  # noqa: E402


class GrepFlagTests(unittest.TestCase):
    def _run(self, expr: str, files: dict[str, str]):
        with tempfile.TemporaryDirectory() as td:
            for name, body in files.items():
                (Path(td) / name).write_text(body, encoding="utf-8")
            return verify_ac.run_verifier(expr, 30, Path(td))

    def test_extended_flag_is_read_as_a_flag(self) -> None:
        hit = self._run("grep -E 'a|b' f.txt", {"f.txt": "only a here\n"})
        self.assertTrue(hit.ok, f"exit={hit.exit_code} stderr={hit.stderr}")
        miss = self._run("grep -E 'a|b' f.txt", {"f.txt": "xyz\n"})
        self.assertFalse(miss.ok)
        # The flag is not a path, and a file literally containing `-E` does not license it.
        decoy = self._run("grep -E 'a|b' f.txt", {"f.txt": "-E\n"})
        self.assertFalse(decoy.ok)

    def test_e_pattern_is_the_pattern(self) -> None:
        hit = self._run("grep -q -e foo f.txt", {"f.txt": "a foo b\n"})
        self.assertTrue(hit.ok, f"exit={hit.exit_code} stderr={hit.stderr}")
        miss = self._run("grep -q -e foo f.txt", {"f.txt": "bar\n"})
        self.assertFalse(miss.ok)
        # A second -e is a second pattern, not a path.
        second = self._run("grep -e foo -e nope f.txt", {"f.txt": "foo\n"})
        self.assertTrue(second.ok, f"exit={second.exit_code} stderr={second.stderr}")

    def test_ignore_case_flag_reaches_the_engine(self) -> None:
        hit = self._run("grep -i FOO f.txt", {"f.txt": "foo\n"})
        self.assertTrue(hit.ok, f"exit={hit.exit_code} stderr={hit.stderr}")
        self.assertFalse(self._run("grep FOO f.txt", {"f.txt": "foo\n"}).ok)

    def test_an_unknown_dash_token_stays_the_pattern(self) -> None:
        _, argv = verify_ac._build_command("grep -Ran notes.md", cwd=".")
        self.assertEqual(argv[argv.index("-e") + 1], "-Ran")
        self.assertEqual(argv[argv.index("--") + 1:], ["notes.md"])
        hit = self._run("grep -Ran notes.md", {"notes.md": "-Ran the thing\n"})
        self.assertTrue(hit.ok, f"exit={hit.exit_code} stderr={hit.stderr}")
        miss = self._run("grep -Ran notes.md", {"notes.md": "Ran the thing\n"})
        self.assertFalse(miss.ok)

    def test_a_flag_with_no_pattern_or_path_is_invalid(self) -> None:
        for expr in ("grep -q f.txt", "grep -e foo", "grep -e"):
            with self.subTest(expr=expr):
                r = self._run(expr, {"f.txt": "foo\n"})
                self.assertFalse(r.ok)

    def test_a_chained_grep_is_refused_not_passed_on_its_first_match(self) -> None:
        files = {"f": "A\n", "g": "nothing\n"}
        chained = "grep -q A f && grep -q B g"
        r = self._run(chained, files)
        self.assertFalse(r.ok)
        self.assertEqual(r.kind, "invalid")
        self.assertIn("shell operator", r.stderr)
        for op in ("||", ";", "|"):
            with self.subTest(op=op):
                r = self._run(f"grep A f {op} grep B g", files)
                self.assertFalse(r.ok)
                self.assertEqual(r.kind, "invalid")

    def test_a_shell_operator_inside_the_pattern_is_still_a_pattern(self) -> None:
        r = self._run("grep 'a && b' f", {"f": "a && b\n"})
        self.assertTrue(r.ok, f"exit={r.exit_code} stderr={r.stderr}")
        r = self._run("grep -e '&&' f", {"f": "a && b\n"})
        self.assertTrue(r.ok, f"exit={r.exit_code} stderr={r.stderr}")

    def test_an_operator_glued_to_a_path_is_refused(self) -> None:
        files = {"f": "A\n"}
        for expr in (r"grep -q A f\; grep -q B f", "grep -q A f&& grep -q B f",
                     "grep -q A f; grep -q B f", "grep -q A f|grep -q B f",
                     "grep -q A f >out", "grep -q A f 2>/dev/null",
                     "grep -q A f 2>&1", "grep -q A f <in", "grep -q A f &"):
            with self.subTest(expr=expr):
                r = self._run(expr, files)
                self.assertFalse(r.ok)
                self.assertEqual(r.kind, "invalid")
                self.assertIn("shell operator", r.stderr)

    def test_every_standalone_operator_is_refused(self) -> None:
        for op in ("&&", "||", ";", "|", "&", ">", ">>", "<", "2>", "2>&1"):
            with self.subTest(op=op):
                r = self._run(f"grep -q A f {op} x", {"f": "A\n"})
                self.assertFalse(r.ok)
                self.assertEqual(r.kind, "invalid")

    def test_every_pattern_given_with_e_reaches_the_engine(self) -> None:
        _, argv = verify_ac._build_command("grep -e foo -e bar f.txt", cwd=".")
        self.assertEqual([argv[i + 1] for i, t in enumerate(argv) if t == "-e"], ["foo", "bar"])
        later = self._run("grep -e nope -e foo f.txt", {"f.txt": "foo\n"})
        self.assertTrue(later.ok, f"exit={later.exit_code} stderr={later.stderr}")

    def test_recursive_flags_are_read_as_flags(self) -> None:
        for flag in ("-r", "-R"):
            with self.subTest(flag=flag):
                hit = self._run(f"grep {flag} foo f.txt", {"f.txt": "foo\n"})
                self.assertTrue(hit.ok, f"exit={hit.exit_code} stderr={hit.stderr}")
                self.assertFalse(self._run(f"grep {flag} foo f.txt", {"f.txt": f"{flag}\n"}).ok)

    def test_the_target_fallback_names_the_tokens_of_an_unparsable_line(self) -> None:
        self.assertEqual(verify_ac._verifier_targets("grep -q A f && grep"),
                         ["A", "f", "&&", "grep"])

    def test_the_markdown_guard_reads_the_same_split(self) -> None:
        self.assertEqual(verify_ac._verifier_targets("grep -E 'a|b' f.txt"), ["f.txt"])
        self.assertEqual(verify_ac._verifier_targets("grep -q -e foo f.txt"), ["f.txt"])
        self.assertEqual(verify_ac._verifier_targets("grep -Ran f.txt"), ["f.txt"])


if __name__ == "__main__":
    unittest.main()
