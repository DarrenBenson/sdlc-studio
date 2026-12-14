"""The `grep` Verify verb reads its leading flags as flags, and refuses a shell operator.

A line written the way an author writes grep (`grep -E 'a|b' file`, `grep -q -e foo file`)
used to hand the flag to the tool as the pattern, so the criterion searched for the text `-E`.
A dash token the verb does not know stays the pattern only when one path follows it, and a line
chaining two greps with `&&` is refused rather than run, since `rg -q` exits 0 on a match in the paths it can read even when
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


class GrepEndOfFlagsTests(unittest.TestCase):
    def _run(self, expr: str, files: dict[str, str]):
        with tempfile.TemporaryDirectory() as td:
            for name, body in files.items():
                (Path(td) / name).write_text(body, encoding="utf-8")
            return verify_ac.run_verifier(expr, 30, Path(td))

    def test_double_dash_ends_the_flags(self) -> None:
        patterns, paths, _ = verify_ac._grep_operands(["--", "-x", "f.txt"])
        self.assertEqual((patterns, paths), (["-x"], ["f.txt"]))
        hit = self._run("grep -- -x f.txt", {"f.txt": "has -x in it\n"})
        self.assertTrue(hit.ok, f"exit={hit.exit_code} stderr={hit.stderr}")
        # `--` itself is not the pattern: a file holding only `--` does not satisfy `-x`.
        miss = self._run("grep -- -x f.txt", {"f.txt": "--\n"})
        self.assertFalse(miss.ok)
        # Flags before `--` are still read, and a dash-led path after it stays a path.
        both = self._run("grep -i -- -X f.txt", {"f.txt": "-x\n"})
        self.assertTrue(both.ok, f"exit={both.exit_code} stderr={both.stderr}")
        # After `--` a later dash token is an operand, not a flag to refuse.
        after = verify_ac._grep_operands(["--", "-x", "-y.txt", "-z.txt"])
        self.assertEqual(after[:2], (["-x"], ["-y.txt", "-z.txt"]))

    def test_an_unknown_flag_is_never_the_pattern(self) -> None:
        files = {"f.txt": "this holds -n but not the word\n", "g.txt": "also -n\n"}
        miss = self._run("grep -n ABSENT f.txt", {"f.txt": "has -n here\n", "ABSENT": "x\n"})
        self.assertFalse(miss.ok)
        self.assertEqual(miss.kind, "invalid")
        self.assertIn("-n", miss.stderr)
        # Present pattern with an unknown flag is refused too: the flag is not read.
        present = self._run("grep -n word f.txt", files)
        self.assertFalse(present.ok)
        self.assertEqual(present.kind, "invalid")
        # Several paths do not turn the flag into the pattern.
        multi = self._run("grep -x nothing f.txt g.txt", files)
        self.assertFalse(multi.ok)
        self.assertEqual(multi.kind, "invalid")
        # The remedies the refusal names still work.
        ok = self._run("grep -e -n f.txt g.txt", files)
        self.assertTrue(ok.ok, f"exit={ok.exit_code} stderr={ok.stderr}")
        ok = self._run("grep -- -n f.txt g.txt", files)
        self.assertTrue(ok.ok, f"exit={ok.exit_code} stderr={ok.stderr}")


class GrepFlagsInUseTests(unittest.TestCase):
    """Flag forms callers already rely on keep parsing after the unknown-flag refusal."""

    def test_count_form_is_refused_not_searched_for(self) -> None:
        with self.assertRaises(ValueError):
            verify_ac._build_command('grep -c "x" a.md', cwd=".")
        self.assertEqual(verify_ac._verifier_targets('grep -c "x" a.md'), ["x", "a.md"])
        # The remedy the refusal names keeps the split.
        _, argv = verify_ac._build_command('grep -e "-c" x a.md', cwd=".")
        self.assertEqual(argv[argv.index("--") + 1:], ["x", "a.md"])

    def test_the_other_flags_in_use_still_parse(self) -> None:
        for expr, targets in [
            ('grep -q "x" a.md', ["a.md"]),
            ('grep -E "x" a.md', ["a.md"]),
            ('grep -i "x" a.md', ["a.md"]),
            ('grep -r "x" a.md', ["a.md"]),
            ('grep -R "x" a.md', ["a.md"]),
            ('grep -e "x" a.md', ["a.md"]),
            ("grep -x a.md", ["a.md"]),
            ("grep -Ran a.md", ["a.md"]),
        ]:
            with self.subTest(expr=expr):
                self.assertEqual(verify_ac._verifier_targets(expr)[-1:], targets)
                verify_ac._build_command(expr, cwd=".")

    def test_c_is_refused_like_n(self) -> None:
        with self.assertRaises(ValueError):
            verify_ac._grep_operands(["-c", "x", "a.md"])

    def test_n_stays_refused_so_it_cannot_become_the_pattern(self) -> None:
        with self.assertRaises(ValueError):
            verify_ac._grep_operands(["-n", "x", "a.md"])


class DashTokenTests(unittest.TestCase):
    """Once `-e` names the pattern a dash-led path is refused; after `--` every token is an operand."""

    def _run(self, expr: str, files: dict[str, str]):
        with tempfile.TemporaryDirectory() as td:
            for name, body in files.items():
                (Path(td) / name).write_text(body, encoding="utf-8")
            return verify_ac.run_verifier(expr, 30, Path(td))

    def test_a_dash_token_after_e_is_not_a_path(self) -> None:
        for args in (["-e", "foo", "-x", "f.txt"], ["-e", "foo", "f.txt", "-x"],
                     ["-q", "-e", "foo", "-n", "f.txt"]):
            with self.subTest(args=args):
                with self.assertRaises(ValueError) as cm:
                    verify_ac._grep_operands(args)
                self.assertIn("--", str(cm.exception))
        # A file named `-x` holding the pattern does not let the line pass.
        r = self._run("grep -e foo -x f.txt", {"-x": "foo\n", "f.txt": "foo\n"})
        self.assertFalse(r.ok)
        self.assertEqual(r.kind, "invalid")
        # The target fallback still names the tokens, so the markdown guard sees `-x`.
        self.assertEqual(verify_ac._verifier_targets("grep -e foo -x f.txt"),
                         ["foo", "-x", "f.txt"])
        # The remedy the refusal names: `--` before a dash-led path.
        self.assertEqual(verify_ac._grep_operands(["-e", "foo", "--", "-x", "f.txt"])[:2],
                         (["foo"], ["-x", "f.txt"]))
        ok = self._run("grep -e foo -- -x", {"-x": "foo\n"})
        self.assertTrue(ok.ok, f"exit={ok.exit_code} stderr={ok.stderr}")

    def test_a_known_flag_after_double_dash_is_a_path(self) -> None:
        for flag in ("-q", "-i", "-e", "-E", "-r", "-R", "--"):
            with self.subTest(flag=flag):
                self.assertEqual(
                    verify_ac._grep_operands(["-e", "foo", "--", flag]), (["foo"], [flag], False))
        # With no `-e`, a known flag after `--` is the pattern and the next token the path.
        self.assertEqual(verify_ac._grep_operands(["--", "-i", "f.txt"]),
                         (["-i"], ["f.txt"], False))
        hit = self._run("grep -e foo -- -q", {"-q": "foo\n"})
        self.assertTrue(hit.ok, f"exit={hit.exit_code} stderr={hit.stderr}")
        miss = self._run("grep -e foo -- -q", {"-q": "bar\n"})
        self.assertFalse(miss.ok)
        self.assertEqual(miss.kind, "grep")


class BareDashAfterETests(unittest.TestCase):
    """A bare `-`, which grep reads as standard input, is a dash token like any other: after
    `-e` it is refused unless `--` precedes it."""

    def test_a_bare_dash_after_e_is_refused_and_after_double_dash_is_a_path(self) -> None:
        with self.assertRaises(ValueError) as cm:
            verify_ac._grep_operands(["-e", "foo", "-"])
        self.assertIn("'-' after -e", str(cm.exception))
        self.assertEqual(verify_ac._grep_operands(["-e", "foo", "--", "-"]),
                         (["foo"], ["-"], False))


if __name__ == "__main__":
    unittest.main()
