"""The operator signs a run by naming only who signs: `sprint.py sign "<name>"`.

Driven through `sprint.main`, the shipped entry point, over real git clones of a closed run
(the lean close fixture and the stubbed seal, shared); the principal-independence check and the
page checks are the real ones, and only the terminal transitions are stubbed.
"""
# test-census-subject: .claude/skills/sdlc-studio/scripts/sprint.py
from __future__ import annotations

import json
import os
import re
import sys
import tempfile
import unittest
import unittest.mock
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gitutil  # noqa: E402
import test_lean_close as lean  # noqa: E402 - the close fixture, shared
import test_lean_sign as signing  # noqa: E402 - the sign fixture, shared


SKILL = Path(__file__).resolve().parents[2]
RUN = "RUN-LEAN0001"
REPORT = "RPT0001"
LATER = "2099-01-01T00:00:00Z"
SKILL_FORM = '/sdlc-studio sprint sign "'
SCRIPT_FORM = 'sprint.py sign "'


class _ClosedRun(unittest.TestCase):
    """A run closed through the shipped `sprint close`, its paperwork committed."""

    def setUp(self) -> None:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.base = Path(tmp.name)
        stub = self.base / "bin"
        stub.mkdir()
        (stub / "gh").write_text("#!/bin/sh\nexit 1\n", encoding="utf-8")
        (stub / "gh").chmod(0o755)
        (self.base / "transcripts").mkdir()
        env = gitutil.git_env(PATH=f"{stub}{os.pathsep}{os.environ.get('PATH', '')}",
                              SDLC_STUDIO_TRANSCRIPTS=str(self.base / "transcripts"))
        patch = unittest.mock.patch.dict(os.environ, env, clear=True)
        patch.start()
        self.addCleanup(patch.stop)
        self.root = self.base / "closer"
        self.root.mkdir()

    def _git(self, root: Path, *argv: str):
        return gitutil.git(list(argv), root, text=True,
                           env_extra={"GIT_COMMITTER_DATE": LATER, "GIT_AUTHOR_DATE": LATER})

    def _commit(self, root: Path, message: str) -> None:
        self._git(root, "add", "-A")
        self._git(root, "commit", "-q", "--allow-empty", "-m", message)

    def _close(self) -> tuple[str, str]:
        lean._fixture(self.root)
        signing._git_repo(self.root)
        rc, out, err = lean._close(self.root)
        self.assertEqual(0, rc, err)
        self._commit(self.root, "close paperwork")
        return out, err

    def _clone(self, name: str) -> Path:
        dest = self.base / name
        self._git(self.base, "clone", "-q", f"file://{self.root}", str(dest))
        return dest

    @staticmethod
    def _sign(root: Path, *argv: str) -> tuple[int, str, str]:
        """The real principal check and page checks; only the terminal writes are stubbed."""
        with unittest.mock.patch.object(signing.sprint, "_seal_units", lambda *a, **k: 0), \
                unittest.mock.patch.object(signing.sprint, "_cascade_after_signature",
                                           lambda *a, **k: None):
            return signing._run(root, "sign", *argv)

    @staticmethod
    def _live(root: Path) -> dict:
        """The live record, else the tracked one a clone that never held the run reads."""
        live = root / "sdlc-studio" / ".local" / "run-state.json"
        tracked = root / "sdlc-studio" / "reports" / "runs" / f"{RUN}.json"
        return json.loads((live if live.is_file() else tracked).read_text(encoding="utf-8"))

    def _signature(self, root: Path) -> dict:
        sig = dict(self._live(root).get("signature") or {})
        for volatile in ("signed_at", "at", "date", "timestamp"):
            sig.pop(volatile, None)
        return sig


class PositionalPrincipalTests(_ClosedRun):

    def test_a_positional_name_signs_as_the_principal_flag(self) -> None:
        """Mutant: the positional name is parsed and dropped, so the run signs no principal;
        or a different `--principal` beside it is not refused."""
        self._close()
        flag = self._clone("flag")
        short = self._clone("short")
        rc_flag, _o, err_flag = self._sign(flag, "--principal", "Maya")
        rc_short, _o, err_short = self._sign(short, "Maya")
        self.assertEqual((0, 0), (rc_flag, rc_short), err_flag + err_short)
        self.assertEqual("goal-reached", self._live(short)["outcome"])
        self.assertEqual(REPORT, self._live(short)["report"])
        self.assertIn("Maya", json.dumps(self._signature(short)))
        self.assertEqual(self._signature(flag), self._signature(short))
        # a different --principal beside the positional name is refused, nothing signed
        clash = self._clone("clash")
        rc, _o, err = self._sign(clash, "Maya", "--principal", "Someone Else")
        self.assertEqual(2, rc, err)
        self.assertIn("Maya", err)
        self.assertIn("Someone Else", err)
        self.assertEqual("running", self._live(clash)["outcome"])
        self.assertIsNone(self._live(clash).get("signature"))
        # positive control: the same name given both ways is not a clash
        same = self._clone("same")
        rc, _o, err = self._sign(same, "Maya", "--principal", "Maya")
        self.assertEqual(0, rc, err)

    def test_the_short_form_keeps_every_refusal(self) -> None:
        """Mutant: the short form skips the principal-independence check or the page check."""
        self._close()
        # the principal is the unit's author: both forms refuse alike, nothing signed
        flag = self._sign(self.root, "--principal", "Dani", "--author", "Dani")
        short = self._sign(self.root, "Dani", "--author", "Dani")
        self.assertEqual(2, flag[0], flag[2])
        self.assertIn("is the author", flag[2])
        self.assertEqual(flag, short)
        self.assertEqual("running", self._live(self.root)["outcome"])
        self.assertIsNone(self._live(self.root).get("signature"))
        # a name that names nobody is refused alike
        flag = self._sign(self.root, "--principal", "-")
        short = self._sign(self.root, "-")
        self.assertEqual(2, flag[0], flag[2])
        self.assertIn("names nobody", flag[2])
        self.assertEqual(flag, short)
        # a report that is not the run's, and an artefact id as the name: refused, nothing signed
        flag = self._sign(self.root, "--principal", "Maya", "--report", "RPT0099")
        short = self._sign(self.root, "Maya", "--report", "RPT0099")
        self.assertEqual(2, flag[0], flag[2])
        self.assertEqual(flag, short)
        for ident in (REPORT, RUN, "RETRO0001"):
            rc, _o, err = self._sign(self.root, ident)
            self.assertEqual(2, rc, err)
            self.assertIn("artefact id", err)
        self.assertEqual("running", self._live(self.root)["outcome"])
        self.assertIsNone(self._live(self.root).get("signature"))
        # the principal is a recorded reviewer of a unit in the batch: both forms refuse alike
        reviewer = "Rae Reviewer"
        # the module sprint's own `import critic` resolves now, not one imported at collection
        with unittest.mock.patch.object(sys.modules.get("critic") or __import__("critic"),
                                        "session_reviewer_ids",
                                        lambda *a, **k: {"rae reviewer"}):
            flag = self._sign(self.root, "--principal", reviewer, "--author", "Dani")
            short = self._sign(self.root, reviewer, "--author", "Dani")
        self.assertEqual(2, flag[0], flag[2])
        self.assertIn("recorded reviewer", flag[2])
        self.assertEqual(flag, short)
        # the report page changed after the close: both refuse alike, nothing signed
        page = next((self.root / "sdlc-studio" / "reports").glob(f"{REPORT}-*.md"))
        page.write_text(page.read_text(encoding="utf-8") + "\nan edit after the close\n",
                        encoding="utf-8")
        flag = self._sign(self.root, "--principal", "Maya")
        short = self._sign(self.root, "Maya")
        self.assertEqual(2, flag[0], flag[2])
        self.assertEqual(flag, short)
        self.assertEqual("running", self._live(self.root)["outcome"])
        self.assertIsNone(self._live(self.root).get("signature"))
        # the positive control: restore the page and the short form signs
        self._git(self.root, "checkout", "--", str(page))
        rc, _o, err = self._sign(self.root, "Maya")
        self.assertEqual(0, rc, err)


class SignHintTests(_ClosedRun):

    def _assert_hint(self, text: str, where: str) -> None:
        self.assertIn(SKILL_FORM, text, f"{where} does not name the skill command: {text}")
        self.assertIn(SCRIPT_FORM, text, f"{where} drops the script form: {text}")
        self.assertLess(text.index(SKILL_FORM), text.index(SCRIPT_FORM),
                        f"{where} names the script form before the skill command")
        self.assertNotIn("--report", text, f"{where} tells the operator to type --report")
        self.assertNotIn("--principal", text, f"{where} still names --principal")

    def test_every_sign_hint_names_the_skill_command_and_keeps_the_script_form(self) -> None:
        """Mutant: any of the four hints reverts to `sprint.py sign --report ... --principal`."""
        out, err = self._close()
        # the close's next step: the skill command, then the script form, last on the page
        last = [ln for ln in out.splitlines() if ln.strip()][-2:]
        self._assert_hint("\n".join(last), "the close's next step")
        # the run awaiting its signature, named by a later plan in any clone
        rc, _o, perr = signing._run(self._clone("fresh"), "plan", "--stories", "Ready",
                                    "--write", "--no-fetch")
        self.assertEqual(0, rc, perr)
        waiting = next(ln for ln in perr.splitlines() if "awaits a signature" in ln)
        self._assert_hint(waiting, "the plan's awaiting-signature line")
        # two runs awaiting: no run is the default, so each line names its own --report, and
        # the command it prints signs that run
        twin = self._clone("twin")
        record = twin / "sdlc-studio" / "reports" / "runs" / f"{RUN}.json"
        second = json.loads(record.read_text(encoding="utf-8"))
        second.update(run_id="RUN-LEAN0002", report="RPT0002")
        (record.parent / "RUN-LEAN0002.json").write_text(json.dumps(second), encoding="utf-8")
        rc, _o, terr = signing._run(twin, "plan", "--stories", "Ready", "--write", "--no-fetch")
        self.assertEqual(0, rc, terr)
        lines = [ln for ln in terr.splitlines() if "awaits a signature" in ln]
        self.assertEqual(2, len(lines), terr)
        for line, report in zip(lines, (REPORT, "RPT0002")):
            self.assertIn(f'{SKILL_FORM}<the operator who signs>" --report {report} (', line)
            self.assertIn(f'{SCRIPT_FORM}<the operator who signs>" --report {report})', line)
        # a close whose copy predates a newer record refuses with the sign hint
        other = self._clone("other")
        self.assertEqual(0, self._sign(other, "Maya")[0])
        self._commit(other, "seal")
        rc, _o, rerr = signing._run(other, "reopen", "--reason", "a late review landed")
        self.assertEqual(0, rc, rerr)
        rc, _o, cerr = lean._close(other)
        self.assertEqual(0, rc, cerr)
        self._commit(other, "re-close")
        self._git(self.root, "fetch", "-q", f"file://{other}", "HEAD")
        self._git(self.root, "merge", "-q", "--ff-only", "FETCH_HEAD")
        rc, _o, serr = lean._close(self.root)
        self.assertEqual(2, rc, serr)
        refused = next(ln for ln in serr.splitlines() if "Sign it:" in ln)
        self._assert_hint(refused, "the stale close's refusal")
        # the retired --apply-signoff flag points at the sign command
        rc, _o, aerr = signing._run(self.root, "close", "--apply-signoff")
        self.assertEqual(2, rc, aerr)
        said = next(ln for ln in aerr.splitlines() if "Sign the run with:" in ln)
        self._assert_hint(said, "the retired flag's pointer")


class SignHelpTests(unittest.TestCase):

    def test_the_help_documents_the_one_command_sign(self) -> None:
        """Mutant: either page keeps only the long form, or drops a pass-through flag."""
        for name in ("sprint.md", "arguments.md"):
            text = (SKILL / "help" / name).read_text(encoding="utf-8")
            with self.subTest(page=name):
                self.assertIn(SKILL_FORM, text)
                self.assertIn('sprint sign "You" --strike', text)
                self.assertIn('sprint sign "You" --delegated --decision', text)
                self.assertIn("with the report the run names", text)
                self.assertIn("runs `sprint.py sign`", text)
                if name == "arguments.md":
                    self.assertIn('Without the skill command: `sprint.py sign "<name>"`', text)
                else:
                    self.assertEqual(2, len(re.findall(
                        r'^python3 <skill>/scripts/sprint\.py sign "You"', text, re.MULTILINE)))


if __name__ == "__main__":
    unittest.main()
