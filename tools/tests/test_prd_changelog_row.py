"""A commit that changes `sdlc-studio/prd.md` owes the PRD's Changelog a row naming its unit.

`tools/prd_changelog_row.py` judges the PRD staged in the index against the message being
committed. The commit-msg hook runs it inside its message lane, on this machine, so a gate host
(which judges a commit wrapped around the staged tree, under a message of its own) cannot turn
the refusal into a pass. The hook tests run the real hook in a throwaway repository, with and
without `sdlc.gateHost`, each refusal beside a positive control.
"""
# test-census-subject: tools/prd_changelog_row.py
from __future__ import annotations

import importlib.util
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
HOOK = REPO / ".githooks" / "commit-msg"
SKILL_SCRIPTS = REPO / ".claude" / "skills" / "sdlc-studio" / "scripts"
TOOL = REPO / "tools" / "prd_changelog_row.py"
LEAN = REPO / "tools" / "tests" / "test_lean_prd_refresh.py"

_spec = importlib.util.spec_from_file_location("prd_changelog_row", TOOL)
row = importlib.util.module_from_spec(_spec)
sys.modules[_spec.name] = row
_spec.loader.exec_module(row)

PRD = "sdlc-studio/prd.md"
BASE = "# PRD\n\n## Changelog\n\n| Change |\n| --- |\n"


def _env(**extra: str) -> dict:
    env = {k: v for k, v in os.environ.items()
           if not k.startswith("GIT_") and not k.startswith("SDLC_")}
    env.update({"GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_SYSTEM": os.devnull,
                "SDLC_GATE_VERBOSE": "1"})
    env.update(extra)
    return env


def _git(root: Path, *args: str) -> None:
    subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t", *args], cwd=root,
                   env=_env(), check=True, capture_output=True, text=True, timeout=60)


def _repo(root: Path, rows: str) -> None:
    """A repository whose HEAD holds the base PRD and whose index holds it with `rows` added."""
    _git(root, "init", "-q", "-b", "main")
    prd = root / PRD
    prd.parent.mkdir(parents=True)
    prd.write_text(BASE, encoding="utf-8")
    _git(root, "add", "-A")
    _git(root, "commit", "-q", "-m", "chore: base")
    prd.write_text(BASE + rows + "\n\n## Other\n", encoding="utf-8")
    _git(root, "add", PRD)


class PrdChangelogRowTests(unittest.TestCase):
    """The rule, through the tool's own entry point."""

    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp(prefix="prd_changelog_row_"))
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        self.root = self.tmp / "repo"
        self.root.mkdir()

    def check(self, message: str | bytes) -> subprocess.CompletedProcess:
        msg = self.tmp / "MSG"
        msg.write_bytes(message if isinstance(message, bytes) else message.encode("utf-8"))
        return subprocess.run([sys.executable, str(TOOL), "check", "--root", str(self.root),
                               str(msg)], capture_output=True, text=True, env=_env(), timeout=60)

    def test_the_refusal_names_the_committing_unit(self) -> None:
        """BG2108 AC2. Mutants: the refusal without the unit id; the id read from another
        place than the message. Controls: a row naming the unit passes, an unstaged PRD is not
        judged."""
        _repo(self.root, "| x |")
        refused = self.check("fix(BG9999): a PRD edit\n")
        self.assertEqual(1, refused.returncode, refused.stdout)
        self.assertIn("add a row naming BG9999, the committing unit's own id", refused.stdout)
        elsewhere = self.check("fix(BG7777): a PRD edit\n")
        self.assertIn("add a row naming BG7777", elsewhere.stdout)
        self.assertNotIn("BG9999", elsewhere.stdout)
        with tempfile.TemporaryDirectory() as d:
            ok = Path(d)
            _repo(ok, "| BG9999 row |")
            self.root = ok
            self.assertEqual(0, self.check("fix(BG9999): a PRD edit\n").returncode)
            _git(ok, "reset", "-q", PRD)
            (ok / PRD).write_text(BASE + "| y |\n", encoding="utf-8")
            self.assertEqual(0, self.check("fix(BG1234): unstaged\n").returncode)

    def test_a_stale_message_file_is_never_read(self) -> None:
        """BG2118 AC2. The message judged is the file handed in, never the COMMIT_EDITMSG a
        previous commit left; and the committed-history module has no reader of it. Mutants:
        the tool reading COMMIT_EDITMSG; the history module regaining a staged check."""
        _repo(self.root, "| BG1111 row |")
        (self.root / ".git" / "COMMIT_EDITMSG").write_text("fix(BG1111): stale\n",
                                                           encoding="utf-8")
        refused = self.check("fix(BG9999): the real message\n")
        self.assertEqual(1, refused.returncode, refused.stdout)
        self.assertIn("BG9999", refused.stdout)
        self.assertEqual(0, self.check("fix(BG1111): the real message\n").returncode)
        lean = LEAN.read_text(encoding="utf-8")
        self.assertNotIn("COMMIT_EDITMSG", lean)
        self.assertNotIn("staged_prd_problems", lean)
        self.assertNotIn("COMMIT_EDITMSG", TOOL.read_text(encoding="utf-8"))

    def test_comment_lines_name_no_unit(self) -> None:
        """BG2118 AC3. A `#` line before or after the subject names no unit, and
        `core.commentChar` is git's to say. Mutant: comment lines kept. Control: the same
        subject with no comment lines passes."""
        _repo(self.root, "| BG1111 row |")
        before = self.check("# BG1111 scaffolding\nfix(BG9999): edit\n")
        self.assertEqual(1, before.returncode, before.stdout)
        self.assertIn("BG9999", before.stdout)
        after = self.check("fix: edit\n\n# BG1111 scaffolding\n")
        self.assertEqual(1, after.returncode, after.stdout)
        self.assertIn("names no unit", after.stdout)
        self.assertEqual(0, self.check("fix(BG1111): edit\n\n# BG9999\n").returncode)
        _git(self.root, "config", "core.commentChar", ";")
        semi = self.check("; BG1111\nfix: edit\n")
        self.assertEqual(1, semi.returncode, semi.stdout)

    def test_a_message_naming_no_unit_says_what_to_add(self) -> None:
        """BG2118 AC4. Mutant: the old demand for a commit hash. Control: a unit in the subject
        gives the other reason."""
        _repo(self.root, "| x |")
        refused = self.check("fix: edit the PRD\n")
        self.assertEqual(1, refused.returncode, refused.stdout)
        self.assertIn("name the unit in the subject", refused.stdout)
        self.assertNotIn("hash", refused.stdout)
        named = self.check("fix(BG9999): edit the PRD\n")
        self.assertNotIn("name the unit in the subject", named.stdout)

    def test_the_row_must_sit_in_the_changelog_and_one_named_unit_is_enough(self) -> None:
        """BG2108 AC1, AC2. Mutants: the whole PRD searched for the unit id; a row required
        for every named unit; the PRD read from the working tree in place of the index; the
        unit id read from the message body. Controls beside each."""
        _repo(self.root, "| x |")
        prd = self.root / PRD
        _git(self.root, "reset", "-q", PRD)
        prd.write_text(BASE + "| x |\n\n## Other\n\nBG9999 is named here only.\n",
                       encoding="utf-8")
        _git(self.root, "add", PRD)
        outside = self.check("fix(BG9999): edit\n")
        self.assertEqual(1, outside.returncode, outside.stdout)
        _git(self.root, "reset", "-q", PRD)
        prd.write_text(BASE + "| BG1111 row |\n", encoding="utf-8")
        _git(self.root, "add", PRD)
        self.assertEqual(0, self.check("fix(BG1111, BG2222): edit\n").returncode)
        both = self.check("fix(BG3333, BG2222): edit\n")
        self.assertEqual(1, both.returncode, both.stdout)
        # The working tree gains the row after staging: the index is what is committed.
        prd.write_text(BASE + "| BG1111 row |\n| BG4444 row |\n", encoding="utf-8")
        tree = self.check("fix(BG4444): edit\n")
        self.assertEqual(1, tree.returncode, tree.stdout)
        body = self.check("fix: edit\n\nBG1111 is named in the body only.\n")
        self.assertEqual(1, body.returncode, body.stdout)
        self.assertIn("names no unit", body.stdout)

    def test_a_message_that_is_not_utf8_is_judged_not_refused_with_a_traceback(self) -> None:
        """BG2108 AC1. A latin-1 subject with its row lands; without the row it is refused
        with the reason, never a traceback. Mutant: a strict UTF-8 read."""
        _repo(self.root, "| BG2108 row |")
        message = "fix(BG2108): caf\xe9\n".encode("latin-1")
        landed = self.check(message)
        self.assertEqual((0, ""), (landed.returncode, landed.stdout + landed.stderr))
        refused = self.check("fix(BG9999): caf\xe9\n".encode("latin-1"))
        self.assertEqual(1, refused.returncode)
        self.assertNotIn("Traceback", refused.stdout + refused.stderr)
        self.assertIn("BG9999", refused.stdout)

    def test_the_parser_names_check(self) -> None:
        self.assertEqual("check", row.build_parser().parse_args(["check", "m"]).command)


STUB_REMOTE = """#!/usr/bin/env bash
echo "$@" >> "$STUB_LOG"
exit 0
"""


class PrdChangelogRowHookTests(unittest.TestCase):
    """The real hook, in a throwaway repository, with and without a gate host."""

    def run_hook(self, rows: str, message: str | bytes, *, host: bool, tool: bool = True,
                 mid: str | None = None, suites: bool = True, locale: dict | None = None,
                 bad_byte: bool = False, bad_name: bool = False) -> tuple[subprocess.CompletedProcess, list[str]]:
        with tempfile.TemporaryDirectory(prefix="prd_row_hook_") as d:
            tmp = Path(d)
            root = tmp / "repo"
            root.mkdir()
            _repo(root, rows)
            if bad_byte:
                prd = root / PRD
                prd.write_bytes(prd.read_bytes() + b"\n| caf\xe9 |\n")
                _git(root, "add", PRD)
            if bad_name:
                (root / os.fsdecode(b"x\xff.txt")).write_text("x\n", encoding="utf-8")
                _git(root, "add", "-A")
            skill = root / ".claude" / "skills" / "sdlc-studio"
            skill.mkdir(parents=True)
            (skill / "scripts").symlink_to(SKILL_SCRIPTS)
            (root / "tools").mkdir()
            if tool:
                shutil.copy(TOOL, root / "tools" / "prd_changelog_row.py")
            (root / "tools" / "remote-gate.sh").write_text(STUB_REMOTE, encoding="utf-8")
            log = tmp / "host.log"
            if host:
                _git(root, "config", "sdlc.gateHost", "gatehost.invalid")
            if suites:
                (root / ".git" / "sdlc-gate-suites").write_text(
                    "precommit_seconds=1\nsuite-selector=tools/tests/test_a.py\n",
                    encoding="utf-8")
            if mid:
                (root / ".git" / mid).write_text("x\n", encoding="utf-8")
            msg = root / ".git" / "COMMIT_EDITMSG"
            msg.write_bytes(message if isinstance(message, bytes) else message.encode("utf-8"))
            run = subprocess.run(["bash", str(HOOK), str(msg)], cwd=root,
                                 env=_env(STUB_LOG=str(log), TMPDIR=str(tmp), **(locale or {})),
                                 capture_output=True, text=True, timeout=120)
            refusals = root / "sdlc-studio" / ".local" / "refusals.jsonl"
            self.refusal_log = refusals.read_text(encoding="utf-8") if refusals.exists() else ""
            calls = log.read_text(encoding="utf-8").splitlines() if log.exists() else []
            return run, calls

    def test_the_hook_refuses_a_prd_change_with_no_row_and_takes_one_with_it(self) -> None:
        """BG2108 AC1. No gate host: the refusal comes from the hook before any suite lane.
        Mutants: the call dropped from the message lane; made advisory. Control: the row."""
        refused, _ = self.run_hook("| x |", "fix(BG9999): a PRD edit\n", host=False)
        out = refused.stdout + refused.stderr
        self.assertEqual(1, refused.returncode, out)
        self.assertIn("BG9999", out)
        self.assertIn("FAIL message-refs", out)
        self.assertNotIn("unit-tests", out)
        self.assertNotIn("skill-tests", out)
        landed, _ = self.run_hook("| BG9999 row |", "fix(BG9999): a PRD edit\n", host=False,
                                  suites=False)
        self.assertNotIn("FAIL", landed.stdout + landed.stderr)
        self.assertIn("ok   message-refs", landed.stdout)

    def test_the_refusal_holds_when_a_gate_host_is_configured(self) -> None:
        """BG2118 AC1. With `sdlc.gateHost` set and a host that would say green, the hook still
        refuses and never calls the host. Mutant: the check moved to a suite the host runs.
        Control: with the row, the same host is called and the commit lands."""
        refused, calls = self.run_hook("| x |", "fix(BG9999): a PRD edit\n", host=True)
        self.assertEqual(1, refused.returncode, refused.stdout + refused.stderr)
        self.assertIn("BG9999", refused.stdout + refused.stderr)
        self.assertEqual([], calls)
        landed, calls = self.run_hook("| BG9999 row |", "fix(BG9999): a PRD edit\n", host=True)
        self.assertEqual(0, landed.returncode, landed.stdout + landed.stderr)
        self.assertEqual(1, len(calls), calls)

    def test_a_non_utf8_message_with_its_row_lands_and_a_prd_refusal_gives_the_prd_remedy(
            self) -> None:
        """BG2108 AC1. The real hook lands a latin-1 message whose row is there, and a refusal
        ends with the PRD remedy, not only advice about Refs: lines. Mutant: a strict read."""
        landed, _ = self.run_hook("| BG2108 row |", "fix(BG2108): caf\xe9\n".encode("latin-1"),
                                  host=False, suites=False)
        out = landed.stdout + landed.stderr
        self.assertEqual(0, landed.returncode, out)
        self.assertNotIn("Traceback", out)
        refused, _ = self.run_hook("| x |", "fix(BG2108): caf\xe9\n".encode("latin-1"),
                                   host=False, suites=False)
        out = refused.stdout + refused.stderr
        self.assertEqual(1, refused.returncode, out)
        self.assertNotIn("Traceback", out)
        self.assertIn("for a PRD refusal, name the unit in the subject and add a Changelog row",
                      out)

    def test_pass_throughs_and_an_absent_script_degrade_honestly(self) -> None:
        """A merge subject, a mid-merge marker and a missing tool let the commit through, as the
        hook's other message rules do; the same PRD change is refused with the tool present."""
        for message, kw in (("Merge branch 'x'\n", {}), ("fix(BG9999): edit\n", {"mid": "MERGE_HEAD"}),
                            ("fix(BG9999): edit\n", {"tool": False})):
            run, _ = self.run_hook("| x |", message, host=False, suites=False, **kw)
            self.assertEqual(0, run.returncode, (message, kw, run.stdout + run.stderr))
        refused, _ = self.run_hook("| x |", "fix(BG9999): edit\n", host=False, suites=False)
        self.assertEqual(1, refused.returncode)


    def test_an_8_bit_locale_and_a_non_utf8_prd_never_refuse_with_a_traceback(self) -> None:
        """BG2126 AC2. Through the real hook, under a locale whose codec cannot encode the
        replacement character or an em dash, a commit whose row is there lands; a staged PRD
        holding a byte that is not UTF-8 is judged, row or no row. Mutant: `_git` on the
        locale's codec (`text=True`)."""
        eight_bit = {"LC_ALL": "C", "LANG": "C", "PYTHONCOERCECLOCALE": "0", "PYTHONUTF8": "0"}
        message = "fix(BG2108): caf\xe9 \u2014 a dash\n".encode("utf-8")
        for name, kwargs in (("8-bit locale", {"locale": eight_bit}),
                             ("bad PRD byte", {"bad_byte": True}),
                             ("both", {"locale": eight_bit, "bad_byte": True})):
            with self.subTest(case=name):
                landed, _ = self.run_hook("| BG2108 row |", message, host=False, suites=False,
                                          **kwargs)
                out = landed.stdout + landed.stderr
                self.assertEqual(0, landed.returncode, out)
                self.assertNotIn("Traceback", out)
                refused, _ = self.run_hook("| x |", message, host=False, suites=False, **kwargs)
                out = refused.stdout + refused.stderr
                self.assertEqual(1, refused.returncode, out)
                self.assertNotIn("Traceback", out)
                self.assertIn("BG2108", out)

    def test_a_staged_name_that_is_not_utf8_still_gets_its_refusal_logged(self) -> None:
        """BG2126 AC2, the same path: the hook's refusal log reads `git diff --cached -z`
        output. Mutant: the locale's codec, which cannot decode the name and drops the line."""
        refused, _ = self.run_hook("| x |", "fix(BG9999): a PRD edit\n", host=False,
                                   suites=False, bad_name=True)
        self.assertEqual(1, refused.returncode, refused.stdout + refused.stderr)
        self.assertIn('"lane": "message-refs"', self.refusal_log)

    def test_the_listed_message_refs_rule_states_the_prd_clause(self) -> None:
        """BG2126 AC3. `--list` prints the lane's `enforces` text; it must carry the PRD rule
        in its own words. Mutant: the clause deleted from the text."""
        listed = subprocess.run(["bash", str(HOOK), "--list"], cwd=REPO, env=_env(),
                                capture_output=True, text=True, timeout=60)
        line = next(l for l in listed.stdout.splitlines() if l.startswith("message-refs"))
        self.assertIn("a commit that changes sdlc-studio/prd.md needs a row in the PRD's "
                      "Changelog table naming a unit its subject names (a unit id in the body "
                      "alone does not count)", line)


if __name__ == "__main__":
    unittest.main()
