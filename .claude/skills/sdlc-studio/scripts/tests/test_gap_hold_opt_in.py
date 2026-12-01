"""US1363: an APPROVE whose only findings are [gap]s moves the unit by default (D0670).

`test_lane_accept`'s fixture (`AcceptFixture`): a throwaway repository holding a story whose
criterion passes (US0101), one whose criterion fails (US0102) and a bug, each with its QA brief
and the note that dates it. `lane accept` runs through `sprint.main`; the spy on
`lanes._script` names each script run. A project's `review.gap_hold` is written to its own
`sdlc-studio/.config.yaml`, the file `sdlc_md.project_override` reads.
"""
# test-census-subject: .claude/skills/sdlc-studio/scripts/lib/lanes.py
from __future__ import annotations

import contextlib
import io
import sys
import unittest
import unittest.mock
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gitutil  # noqa: E402
from test_lane_accept import (AcceptFixture, BUG, GREEN, RED, _status,  # noqa: E402
                              _write, sprint)

from lib import lanes  # noqa: E402

SKILL = Path(__file__).resolve().parents[2]
GAPS = ("[gap] the empty-input branch is unpinned (a.py:3); "
        "[gap] the docstring overstates the refusal")
GAP_TEXTS = ("the empty-input branch is unpinned (a.py:3)", "the docstring overstates the refusal")
MOVED = ["critic.py record", "verify_ac.py run", "transition.py set", "sprint.py lane"]


def _verdict(uid: str, issues: str) -> str:
    return f"UNIT: {uid}\nVERDICT: APPROVE\nISSUES: {issues}\nBLOCKING: none\n"


class GapHoldOptInTests(AcceptFixture, unittest.TestCase):

    def _config(self, value: str) -> None:
        _write(self.root, "sdlc-studio/.config.yaml", f"review:\n  gap_hold: {value}\n")

    def _commit(self, message: str) -> str:
        gitutil.git(["add", "-A"], self.root)
        gitutil.git(["commit", "-q", "-m", message], self.root)
        return gitutil.git(["rev-parse", "HEAD"], self.root, text=True).stdout.strip()

    def _close(self, uid: str) -> tuple[int, str, str]:
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            rc = sprint.main(["lane", "accept", "--unit", uid, "--root", str(self.root)])
        return rc, out.getvalue(), err.getvalue()

    def test_by_default_a_gap_only_approve_moves_the_unit(self) -> None:
        rc, out, err = self._accept(GREEN, _verdict(GREEN, GAPS))
        self.assertEqual(rc, 0, out + err)
        self.assertEqual(self._scripts(), MOVED)
        self.assertEqual(_status(self.root, GREEN), "Done")
        self.assertIsNone(lanes.gap_hold(self.root, GREEN))
        self.assertIn(f"{GREEN}: 2 [gap] finding(s) owed", out)
        for text in GAP_TEXTS:
            self.assertIn(f"  [gap] {text}\n", out)
        self.assertFalse(lanes.gap_hold_said(out, GREEN), out)
        # an explicit `off`, here quoted so YAML keeps the string, is the default: a bug moves
        # to Fixed
        self._config('"off"')
        self.calls.clear()
        rc, out, err = self._accept(BUG, _verdict(BUG, "[gap] x is unpinned"), "--author", "b")
        self.assertEqual(rc, 0, out + err)
        self.assertEqual(self._scripts(), MOVED)
        self.assertEqual(_status(self.root, BUG), "Fixed")
        self.assertIsNone(lanes.gap_hold(self.root, BUG))
        self.assertIn(f"{BUG}: 1 [gap] finding(s) owed", out)
        self.assertIn("  [gap] x is unpinned\n", out)

    def test_with_gap_hold_on_the_unit_is_held(self) -> None:
        self._config("on")
        head = gitutil.git(["rev-parse", "HEAD"], self.root, text=True).stdout.strip()
        rc, out, err = self._accept(GREEN, _verdict(GREEN, GAPS))
        self.assertEqual(rc, 1, out + err)
        self.assertEqual(self._scripts(), ["critic.py record", "transition.py annotate"])
        self.assertEqual(_status(self.root, GREEN), "Review")
        self.assertTrue(lanes.gap_hold_said(out, GREEN), out)
        self.assertEqual(lanes.gap_hold(self.root, GREEN), (lanes.GAP_OPEN, head))
        # the close moves it once a commit naming it changes a declared file
        self._commit(f"chore({GREEN}): record the hold")
        rc, out, err = self._close(GREEN)
        self.assertEqual(rc, 1, out + err)
        _write(self.root, "src/a.py", "A = 5\n")
        fix = self._commit(f"fix: close the gaps\n\nRefs: {GREEN}")
        rc, out, err = self._close(GREEN)
        self.assertEqual(rc, 0, out + err)
        self.assertEqual(_status(self.root, GREEN), "Done")
        self.assertEqual(lanes.gap_hold(self.root, GREEN), (lanes.GAP_CLOSED, fix))

    def test_close_and_sign_pass_a_unit_moved_by_default(self) -> None:
        self.assertEqual(self._accept(GREEN, _verdict(GREEN, GAPS))[0], 0)
        # a red criterion leaves RED short of Done, its gaps owed and holding nothing
        self.assertEqual(self._accept(RED, _verdict(RED, "[gap] z is unpinned"),
                                      "--author", "r")[0], 1)
        self.assertEqual(_status(self.root, GREEN), "Done")
        self.assertEqual(_status(self.root, RED), "Review")
        state = {"batch": [GREEN, RED]}
        for uid in (GREEN, RED):
            with self.subTest(uid):
                self.assertEqual(lanes.gaps_unclosed(self.root, uid), [])
                self.assertFalse([m for m in sprint.seal_bar_unmet(self.root, uid)
                                  if "[gap]" in m])
        self.assertFalse([b for b in sprint.coverage_blockers(self.root, state)
                          if "[gap]" in b["detail"]])
        # positive control: the same readers name RED's gap once the hold is switched on
        self._config("on")
        self.assertEqual(lanes.gaps_unclosed(self.root, RED), ["z is unpinned"])
        self.assertTrue([m for m in sprint.seal_bar_unmet(self.root, RED) if "[gap]" in m])
        self.assertEqual(lanes.gaps_unclosed(self.root, GREEN), [])
        # a value the reader does not recognise keeps the hold rather than dropping it
        self._config("hold-please")
        self.assertEqual(lanes.gaps_unclosed(self.root, RED), ["z is unpinned"])

    def test_the_setting_is_documented_with_its_default(self) -> None:
        defaults = (SKILL / "templates/config-defaults.yaml").read_text(encoding="utf-8")
        self.assertIs(yaml.safe_load(defaults)["review"]["gap_hold"], False)
        self.assertRegex(defaults, r"(?m)^  gap_hold: off$")
        config = (SKILL / "reference-config.md").read_text(encoding="utf-8")
        row = next((ln for ln in config.splitlines() if ln.startswith("| `review.gap_hold` |")),
                   "")
        self.assertRegex(row, r"^\| `review\.gap_hold` \| `off` \|")
        self.assertIn("`on`", row)
        self.assertIn("Gap hold: open since", row)
        for page in ("help/sprint.md", "reference-sprint.md"):
            with self.subTest(page):
                text = " ".join((SKILL / page).read_text(encoding="utf-8").split())
                self.assertRegex(text, r"[Bb]y default an APPROVE whose only findings are "
                                       r"`\[gap\]`s moves the unit[^.]*owed")
                self.assertRegex(text, r"`review\.gap_hold: on`[^.]*hold")
                self.assertNotIn("An APPROVE whose findings include a `[gap]` is recorded and "
                                 "held:", text)


if __name__ == "__main__":
    unittest.main()
