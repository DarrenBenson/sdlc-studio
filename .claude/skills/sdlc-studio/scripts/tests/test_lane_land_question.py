"""US1460: `sprint lane land` holds a unit whose builder returned QUESTION until it is answered.

The builder's `.sdlc-hand-in/<unit>-question.md` names a sibling and the paths to widen. The
land refuses it, staged change or none, until the unit's Affects at the root holds every path
(a full widening), or the file carries `Answered-by: <id>` of an open bug, other than the unit,
whose Affects or Reach names the sibling's path. Each case runs `sprint.py lane land` on
`test_lane_land`'s throwaway repository.
"""
# test-census-subject: .claude/skills/sdlc-studio/scripts/lib/lanes.py
from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gitutil  # noqa: E402
import test_lane_land as base  # noqa: E402 - the lane fixture every landing case shares

A = base.A
BGU = "BG0101"  # a bug unit, so the self-answer check meets a record find_by_id resolves
QUESTION = f".sdlc-hand-in/{A}-question.md"
WIDEN = ("src/sibling.py", "src/other.py")
BODY = (f"Sibling: src/sibling.py:12 - the same defect\n"
        f"Widen Affects: {', '.join(WIDEN)}\n")
BASE_AFFECTS = f"src/a.py, tests/test_a.py, changelog.d/{A}.md"
SIBLING_BUG = ("# BG0042: sibling\n\n> **Status:** Open\n"
               "> **Affects:** src/sibling.py, changelog.d/BG0042.md\n")


def _bug(ident: str, status: str = "Open", affects: str = "", reach: str = "") -> str:
    """A bug file's text: its status, an optional Affects line and an optional Reach section,
    followed by sections whose bullets name the sibling path outside the Reach."""
    text = f"# {ident}: sibling\n\n> **Status:** {status}\n"
    if affects:
        text += f"> **Affects:** {affects}\n"
    if reach:
        text += f"\n## Reach\n\n- {reach}\n\n## Summary\n\n- src/sibling.py, outside the Reach\n"
        text += "\n## Steps\n\n- src/sibling.py\n"
    return text


class LaneLandQuestionTests(base._LaneFixture):

    def _ask(self, body: str = BODY) -> None:
        base._write(self.wt, QUESTION, body)

    def _widen(self, *paths: str) -> None:
        base._story(self.root, A, ", ".join([BASE_AFFECTS, *paths]))

    def _tip(self) -> str:
        return base._git(self.root, "rev-parse", "main")

    def _index(self) -> str:
        return base._git(self.wt, "diff", "--cached", "--name-status")

    def _refused(self, why: str) -> str:
        before = (self._tip(), self._index(), (self.wt / QUESTION).read_text(encoding="utf-8"))
        r = self._land(A)
        self.assertEqual(2, r.returncode, r.stdout + r.stderr)
        self.assertEqual(before, (self._tip(), self._index(),
                                  (self.wt / QUESTION).read_text(encoding="utf-8")), why)
        return r.stderr

    def test_an_unanswered_question_refuses_and_lands_nothing(self) -> None:
        self._stage("src/a.py", "A = 2\n")
        self._hand_in()
        self._ask()
        err = self._refused("staged")
        for held in (A, "Sibling: src/sibling.py:12", *WIDEN, "widening", "Answered-by"):
            self.assertIn(held, err)
        gitutil.git(["reset", "-q"], self.wt)
        err = self._refused("nothing staged")
        self.assertIn("src/sibling.py:12", err)
        self.assertNotIn("nothing staged", err)
        self.assertNotIn("nothing to land", err)

    def test_a_full_widening_answers_the_question_and_keeps_the_file(self) -> None:
        self._stage("src/a.py", "A = 2\n")
        self._hand_in()
        self._ask()
        self._widen(WIDEN[0])
        err = self._refused("partial")
        self.assertIn(WIDEN[1], err)
        self.assertNotIn(f"to widen: {WIDEN[0]}", err)
        self._widen(*WIDEN)
        r = self._land(A)
        self.assertEqual(0, r.returncode, r.stdout + r.stderr)
        self.assertIn("widening", r.stdout + r.stderr)
        self.assertIn("answered", r.stdout + r.stderr)
        kept = self.root / base.LANE / "landed" / base.BRANCH / QUESTION
        self.assertEqual(BODY, kept.read_text(encoding="utf-8"))
        self.assertFalse((self.wt / ".sdlc-hand-in").exists())

    def test_a_filed_bug_answers_the_question_and_an_unknown_id_does_not(self) -> None:
        base._write(self.root, "sdlc-studio/bugs/BG0042-sibling.md",
                    SIBLING_BUG)
        self._stage("src/a.py", "A = 2\n")
        self._hand_in()
        for ident, why in (("BG0999", "held by no artefact"), (base.B, "is not a bug")):
            self._ask(BODY + f"Answered-by: {ident}\n")
            err = self._refused(ident)
            self.assertIn(ident, err)
            self.assertIn(why, err)
        self._ask(BODY + "Answered-by: BG0042\n")
        r = self._land(A)
        self.assertEqual(0, r.returncode, r.stdout + r.stderr)
        self.assertIn("BG0042", r.stdout + r.stderr)

    def test_answered_by_keeps_the_question_file(self) -> None:
        base._write(self.root, "sdlc-studio/bugs/BG0042-sibling.md",
                    SIBLING_BUG)
        self._stage("src/a.py", "A = 2\n")
        self._hand_in()
        body = BODY + "Answered-by: BG0042\n"
        self._ask(body)
        r = self._land(A)
        self.assertEqual(0, r.returncode, r.stdout + r.stderr)
        kept = self.root / base.LANE / "landed" / base.BRANCH / QUESTION
        self.assertEqual(body, kept.read_text(encoding="utf-8"))

    def test_an_empty_widen_affects_refuses(self) -> None:
        self._stage("src/a.py", "A = 2\n")
        self._hand_in()
        self._ask("Sibling: src/sibling.py:12 - the same defect\nWiden Affects:\n")
        self.assertIn("the question names none", self._refused("empty"))

    def test_decorated_fields_and_paths_are_read(self) -> None:
        self._stage("src/a.py", "A = 2\n")
        self._hand_in()
        self._ask("- **Sibling:** src/sibling.py:12 - the same defect\n"
                  "- Widen Affects: `src/sibling.py` (new file), src/other.py (a, b)\n")
        self._widen(*WIDEN)
        r = self._land(A)
        self.assertEqual(0, r.returncode, r.stdout + r.stderr)
        self.assertIn("answered", r.stdout + r.stderr)

    def test_paths_holding_parentheses_are_kept_whole(self) -> None:
        paths = ("app/(auth)/login/page.tsx", "src/f(1).py")
        self._stage("src/a.py", "A = 2\n")
        self._hand_in()
        self._ask(f"Widen Affects: {paths[0]}, {paths[1]} (note)\n")
        self._widen(*paths)
        r = self._land(A)
        self.assertEqual(0, r.returncode, r.stdout + r.stderr)
        self.assertIn("answered", r.stdout + r.stderr)

    def test_underscore_bold_fields_are_read(self) -> None:
        self._stage("src/a.py", "A = 2\n")
        self._hand_in()
        self._ask("- __Sibling:__ src/sibling.py:12 - same\n__Widen Affects:__ `src/x.py`\n")
        err = self._refused("underscore bold")
        self.assertIn("Sibling: src/sibling.py:12 - same", err)
        self.assertIn("paths to widen: src/x.py", err)

    def test_star_bold_keys_and_values_are_read(self) -> None:
        self._stage("src/a.py", "A = 2\n")
        self._hand_in()
        self._ask("**Sibling:** src/s.py:3 - why\n**Widen Affects:** src/y.py\n")
        err = self._refused("star bold")
        self.assertIn("Sibling: src/s.py:3 - why", err)
        self.assertIn("paths to widen: src/y.py", err)

    def test_a_home_lane_question_holds_the_unit(self) -> None:
        self._stage("src/a.py", "A = 2\n")
        self._hand_in()
        base._write(self.wt, f"sdlc-studio/.local/lane/{A}-question.md", BODY)
        r = self._land(A)
        self.assertEqual(2, r.returncode, r.stdout + r.stderr)
        self.assertIn("unanswered QUESTION", r.stderr)

    def _answered(self, ident: str, text: str) -> "base.subprocess.CompletedProcess":
        """Land A with its question answered by `ident`, a bug written with `text`."""
        base._write(self.root, f"sdlc-studio/bugs/{ident}-sibling.md", text)
        self._ask(BODY + f"Answered-by: {ident}\n")
        return self._land(A)

    def test_answered_by_releases_only_an_open_other_bug_holding_the_sibling_path(self) -> None:
        self._stage("src/a.py", "A = 2\n")
        self._hand_in()
        holds = {"BG0051": _bug("BG0051", "Fixed", affects="src/sibling.py"),
                 "BG0052": _bug("BG0052", "Won't Fix", reach="src/sibling.py"),
                 "BG0053": _bug("BG0053", affects="src/other.py, src/sibling.py.bak"),
                 "BG0054": _bug("BG0054", reach="src/elsewhere.py"),
                 "BG0056": _bug("BG0056", affects="src/elsewhere.py")
                 + "\n## Reach\n\n<!--\n- src/sibling.py\n-->\n- src/elsewhere.py\n",
                 "BG0057": _bug("BG0057", affects="src/elsewhere.py")
                 + "\n## Summary\n\n```markdown\n## Reach\n\n- src/sibling.py\n```\n",
                 "BG0058": _bug("BG0058", affects="src/elsewhere.py")
                 + "\n## Reach\n\n- src/elsewhere.py\n\n```\n- src/sibling.py\n```\n"}
        for ident, text in holds.items():
            base._write(self.root, f"sdlc-studio/bugs/{ident}-sibling.md", text)
            self._ask(BODY + f"Answered-by: {ident}\n")
            self.assertIn(ident, self._refused(ident))
        r = self._answered("BG0055", _bug("BG0055", "In Progress", reach="`src/sibling.py`"))
        self.assertEqual(0, r.returncode, r.stdout + r.stderr)
        self.assertIn("BG0055", r.stdout + r.stderr)

    def test_answered_by_a_closed_or_unrelated_bug_keeps_the_hold(self) -> None:
        self._stage("src/a.py", "A = 2\n")
        self._hand_in()
        base._write(self.root, "sdlc-studio/bugs/BG0061-sibling.md",
                    _bug("BG0061", "Closed", affects="src/sibling.py"))
        self._ask(BODY + "Answered-by: BG0061\n")
        err = self._refused("closed")
        self.assertIn("BG0061", err)
        self.assertIn("is Closed, not open", err)
        base._write(self.root, "sdlc-studio/bugs/BG0062-sibling.md",
                    _bug("BG0062", affects="src/elsewhere.py", reach="src/other.py"))
        self._ask(BODY + "Answered-by: BG0062\n")
        err = self._refused("unrelated")
        self.assertIn("BG0062", err)
        self.assertIn("neither its Affects nor its Reach names src/sibling.py", err)
        self.assertNotIn("not open", err)

    def _bug_unit(self, extra: str = "") -> str:
        """Make a bug unit BG0101 (its own file under bugs/, In Progress, with `extra` metadata
        lines) whose Affects and Reach name the sibling path, stage its lane and hand it in."""
        text = _bug(BGU, "In Progress", affects=f"src/a.py, changelog.d/{BGU}.md, src/sibling.py",
                    reach="src/sibling.py")
        base._write(self.root, f"sdlc-studio/bugs/{BGU}-lane.md",
                    text.replace("\n> **Affects:**", f"{extra}\n> **Affects:**", 1))
        self._stage("src/a.py", "A = 2\n")
        self._hand_in(units=(BGU,), message=f"fix({BGU}): a is two")
        return f".sdlc-hand-in/{BGU}-question.md"

    def _refused_bug(self, question: str, body: str) -> str:
        base._write(self.wt, question, body)
        r = self._land(BGU)
        self.assertEqual(2, r.returncode, r.stdout + r.stderr)
        self.assertTrue((self.wt / question).is_file())
        return r.stderr

    def test_answered_by_the_units_own_id_keeps_the_hold(self) -> None:
        question = self._bug_unit()
        for typed in (BGU, BGU.lower()):
            err = self._refused_bug(question, BODY + f"Answered-by: {typed}\n")
            self.assertIn(f"is {BGU} itself, and a unit cannot answer", err)

    def test_answered_by_an_alias_of_the_unit_keeps_the_hold(self) -> None:
        question = self._bug_unit("\n> **Aliases:** BG0007\n> **GitHub Issue:** #42")
        for alias in ("BG0007", "GH42", "gh42"):
            err = self._refused_bug(question, BODY + f"Answered-by: {alias}\n")
            self.assertIn(f"is {BGU} itself", err, alias)

    def test_a_case_variant_own_id_of_a_story_unit_is_itself_not_a_non_bug(self) -> None:
        self._stage("src/a.py", "A = 2\n")
        self._hand_in()
        self._ask(BODY + f"Answered-by: {A.lower()}\n")
        err = self._refused("story unit")
        self.assertIn(f"is {A} itself, and a unit cannot answer", err)
        self.assertNotIn("not a bug", err)

    def test_a_question_naming_no_sibling_path_is_not_released_by_a_bug(self) -> None:
        self._stage("src/a.py", "A = 2\n")
        self._hand_in()
        base._write(self.root, "sdlc-studio/bugs/BG0081-sibling.md",
                    _bug("BG0081", affects="src/sibling.py", reach="src/other.py"))
        self._ask("Answered-by: BG0081\n")
        self.assertIn("names no sibling path", self._refused("pathless"))

    def test_every_sibling_path_must_be_named_and_widen_affects_stands_in(self) -> None:
        self._stage("src/a.py", "A = 2\n")
        self._hand_in()
        base._write(self.root, "sdlc-studio/bugs/BG0082-sibling.md",
                    _bug("BG0082", affects="src/sibling.py"))
        self._ask("Sibling: src/sibling.py:1 - a\nSibling: src/other.py:2 - b\n"
                  "Answered-by: BG0082\n")
        self.assertIn("src/other.py", self._refused("one of two siblings"))
        self._ask("Widen Affects: src/sibling.py, src/other.py\nAnswered-by: BG0082\n")
        self.assertIn("src/other.py", self._refused("one of two widen paths"))
        base._write(self.root, "sdlc-studio/bugs/BG0083-sibling.md",
                    _bug("BG0083", affects="src/sibling.py, src/other.py"))
        self._ask("Widen Affects: src/sibling.py, src/other.py\nAnswered-by: BG0083\n")
        r = self._land(A)
        self.assertEqual(0, r.returncode, r.stdout + r.stderr)
        self.assertIn("BG0083", r.stdout + r.stderr)

    def test_a_bug_with_no_status_or_an_unknown_one_is_not_open(self) -> None:
        self._stage("src/a.py", "A = 2\n")
        self._hand_in()
        base._write(self.root, "sdlc-studio/bugs/BG0084-sibling.md",
                    _bug("BG0084", "Bogus", affects="src/sibling.py"))
        base._write(self.root, "sdlc-studio/bugs/BG0085-sibling.md",
                    _bug("BG0085", affects="src/sibling.py").replace("> **Status:** Open\n", ""))
        for ident in ("BG0084", "BG0085"):
            self._ask(BODY + f"Answered-by: {ident}\n")
            self.assertIn("not open", self._refused(ident))

    def test_a_lower_case_status_reads_as_its_own_status(self) -> None:
        self._stage("src/a.py", "A = 2\n")
        self._hand_in()
        text = _bug("BG0086", "fixed", affects="src/sibling.py")
        base._write(self.root, "sdlc-studio/bugs/BG0086-sibling.md", text)
        self._ask(BODY + "Answered-by: BG0086\n")
        err = self._refused("lower-case closed")
        self.assertIn("is fixed, not open", err)
        r = self._answered("BG0087", _bug("BG0087", "open", affects="src/sibling.py"))
        self.assertEqual(0, r.returncode, r.stdout + r.stderr)

    def test_answered_by_an_open_bug_naming_the_sibling_path_releases_the_hold(self) -> None:
        self._stage("src/a.py", "A = 2\n")
        self._hand_in()
        r = self._answered("BG0071", _bug("BG0071", reach="src/sibling.py"))
        self.assertEqual(0, r.returncode, r.stdout + r.stderr)
        self.assertIn("the filed bug BG0071 answered", r.stdout + r.stderr)
        self.assertNotIn("Nothing was landed", r.stderr)

    def test_real_reach_and_sibling_shapes_are_read_whole(self) -> None:
        """A Reach bullet with a path then prose, a backticked Sibling before its line number
        or a `:12-14` range each name the plain path."""
        from lib import lanes  # noqa: PLC0415
        reach = "\n## Reach\n\n- src/sibling.py - the formatter\n- `src/other.py` and prose\n"
        self.assertEqual(["src/sibling.py", "src/other.py"], lanes._reach_listed(reach))
        self.assertEqual(
            ["src/sibling.py", "src/other.py", "src/x.py"],
            lanes._sibling_paths(["`src/sibling.py`:12 - a", "src/other.py:12-14 - b",
                                  "`src/x.py:3` - c"], []))

    def test_a_failed_answered_by_does_not_override_a_full_widening(self) -> None:
        self._stage("src/a.py", "A = 2\n")
        self._hand_in()
        self._widen(*WIDEN)
        self._ask(BODY + "Answered-by: BG9999\n")
        r = self._land(A)
        self.assertEqual(0, r.returncode, r.stdout + r.stderr)
        self.assertIn("widening", r.stdout + r.stderr)
