"""US0906: the review seats push back on a check that earns nothing.

Engineering pushes back on a new check, refusal, baseline or pin that names no measured yield or
retired constraint, and prefers fixing the failing code path; QA asks whether a check ever caught
a real defect and flags a lane whose refusals caught none; Product pushes back on a unit that
serves the machinery rather than a persona goal. Each holds in this repository's seats and in the
shipped amigo templates a greenfield project falls back to.

Driven through `persona_resolve.main resolve --render review`, the entry point a review brief
uses, once against this repository and once against a throwaway project with no seats.
"""
# test-census-subject: .claude/skills/sdlc-studio/scripts/persona_resolve.py
from __future__ import annotations

import contextlib
import io
import re
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import loader  # noqa: E402

persona_resolve = loader.load_script("persona_resolve")

REPO = loader.SCRIPTS_DIR.parents[3]
SKILL = loader.SCRIPTS_DIR.parent


def _resolve(root: Path, seat: str, *extra: str) -> str:
    # stderr apart: a card owed its persona review is named there, and the framing is stdout.
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        rc = persona_resolve.main(["resolve", "--seat", seat, "--render", "review",
                                   "--root", str(root), *extra])
    if rc != 0:
        raise AssertionError(f"resolve --seat {seat} exited {rc}: {err.getvalue()}")
    return out.getvalue()


def _bullets(charter: str, heading: str) -> list[str]:
    """The bullets under `## <heading>`, each joined across its wrapped lines."""
    m = re.search(rf"^## {re.escape(heading)}\b.*?\n(.*?)(?=^## |\Z)", charter, re.M | re.S)
    if not m:
        return []
    return [" ".join(b.split()) for b in re.split(r"^- ", m.group(1), flags=re.M)[1:]]


class RatchetWatchTests(unittest.TestCase):
    def setUp(self) -> None:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.greenfield = Path(tmp.name)
        (self.greenfield / "sdlc-studio").mkdir()

    def _sources(self, seat: str):
        """(label, review-render charter) for this repository's seat and the shipped template,
        each checked to have resolved to the card it names."""
        for label, root, card in (
                ("this repository", REPO, REPO / "sdlc-studio" / "personas" / "seats" / f"{seat}.md"),
                ("greenfield", self.greenfield, SKILL / "templates" / "personas" / "amigos"
                 / f"{seat}.md")):
            self.assertEqual(str(card.resolve()), _resolve(root, seat, "--path-only").strip())
            yield label, _resolve(root, seat)

    def _assert_pushes_back(self, seat: str, *terms: str) -> None:
        for label, charter in self._sources(seat):
            with self.subTest(seat=seat, source=label):
                hits = [b for b in _bullets(charter, "Pushes Back When")
                        if all(t.lower() in b.lower() for t in terms)]
                self.assertEqual(1, len(hits), f"no single Pushes Back When bullet in the {label} "
                                 f"{seat} seat names all of {terms}")

    def test_engineering_pushes_back_on_an_unearned_check(self) -> None:
        """MUTANT: add the line to this repository's seat only, or to the Lens rather than
        Pushes Back When - a greenfield review, or the seat's push-back list, never carries it."""
        self._assert_pushes_back("engineering", "check", "refusal", "baseline", "pin",
                                 "measured yield", "retired constraint", "fix the failing code path")

    def test_qa_and_product_watch_the_ratchet(self) -> None:
        """MUTANT: QA asks what a check caught but never flags the noise lane, or Product's line
        lands in one source only - half the ratchet watch ships."""
        self._assert_pushes_back("qa", "ever caught a real defect", "lane whose refusals caught none")
        self._assert_pushes_back("product", "serves the machinery", "persona goal")


persona_review = loader.load_script("persona_review")

#: US1356: the review render's rule on which findings block, in the words of the brief's verdict
#: contract (US1354). Both halves must sit in one sentence: the blocking kinds, and the gap kind
#: with its tag and the promise that it never blocks.
_ONLY_BEHAVIOUR_BLOCKS = re.compile(
    r"\bonly an? `\[regression\]` or an? `\[new\]` behaviour defect blocks\b", re.I)
_GAP_NEVER_BLOCKS = re.compile(
    r"\btest-thoroughness\b.*\bwording\b.*\btagged `\[gap\]`.*\bnever blocks\b", re.I)
#: The sections the cards' dual-render note names as the review render.
_REVIEW_RENDER = ("Lens", "Pushes Back When", "Shadow", "Hand-back")
SEATS = ("engineering", "product", "qa")


def _sentences(body: str) -> list[str]:
    """Each sentence of `body`, a bullet or paragraph never running into the next."""
    out: list[str] = []
    for block in re.split(r"^- |\n\s*\n", body, flags=re.M):
        out += [s for s in re.split(r"(?<=[.?!])\s+", " ".join(block.split())) if s]
    return out


def _sections(charter: str) -> dict[str, str]:
    """Every `## <heading>` body of the rendered charter, keyed by its bare heading."""
    return {m.group(1).split("*")[0].strip(): m.group(2) for m in
            re.finditer(r"^## ([^\n]*)\n(.*?)(?=^## |\Z)", charter, re.M | re.S)}


class SeatCardBlockingTests(unittest.TestCase):
    """US1356: each review render says, in one sentence, that only a `[regression]` or a `[new]`
    behaviour defect blocks and that a test-thoroughness or wording gap is tagged `[gap]`, and
    each card still passes `persona_review.py check`."""

    def _assert_says_what_blocks(self, label: str, root: Path, card: Path, seat: str) -> None:
        self.assertEqual(str(card.resolve()), _resolve(root, seat, "--path-only").strip())
        sections = _sections(_resolve(root, seat))
        rule = [(h, s) for h, body in sections.items() for s in _sentences(body)
                if _ONLY_BEHAVIOUR_BLOCKS.search(s) and _GAP_NEVER_BLOCKS.search(s)]
        self.assertEqual(1, len(rule), f"the {label} {seat} render states the blocking rule in "
                         f"{len(rule)} sentences, not exactly one: {rule}")
        self.assertIn(rule[0][0], _REVIEW_RENDER, f"the {label} {seat} rule sits in "
                      f"'{rule[0][0]}', outside the review render")

    def _assert_passes_standard(self, root: Path, card: Path) -> None:
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            rc = persona_review.main(["check", "--root", str(root),
                                      "--card", str(card.relative_to(root))])
        self.assertEqual(0, rc, out.getvalue() + err.getvalue())
        self.assertIn("blocks=0", out.getvalue() + err.getvalue())

    def test_the_rule_matcher_refuses_a_split_or_a_blocking_gap(self) -> None:
        """The control under both criteria: the matchers and the sentence cutter find the rule
        whole, and find nothing when it is split across sentences or bullets, says a `[gap]`
        blocks, drops `behaviour` or names `[pre-existing]` in place of `[new]`."""
        whole = ("- Which findings block? Only a `[regression]` or a `[new]` behaviour defect "
                 "blocks; a\n  test-thoroughness gap or a wording point is tagged `[gap]` and "
                 "never blocks.\n")

        def rule(body: str) -> list[str]:
            return [s for s in _sentences(body)
                    if _ONLY_BEHAVIOUR_BLOCKS.search(s) and _GAP_NEVER_BLOCKS.search(s)]

        self.assertEqual(1, len(rule(whole)), _sentences(whole))
        for bad in (whole.replace("blocks; a", "blocks. A"),
                    whole.replace("blocks; a", "blocks\n- a"),
                    whole.replace("and never blocks", "and blocks"),
                    whole.replace(" behaviour defect", " defect"),
                    whole.replace("`[new]`", "`[pre-existing]`")):
            with self.subTest(bad=bad):
                self.assertNotEqual(bad, whole)
                self.assertEqual([], rule(bad))

    def test_each_shipped_seat_card_says_what_blocks(self) -> None:
        """AC1. MUTANTS: a shipped card says a `[gap]` blocks, drops the word behaviour, splits
        the rule across two bullets or states it twice; the section reader keeps the render
        marker in the heading, so no Lens is found to hold the rule."""
        for seat in SEATS:
            with self.subTest(seat=seat), tempfile.TemporaryDirectory() as bare, \
                    tempfile.TemporaryDirectory() as checked:
                greenfield = Path(bare)
                (greenfield / "sdlc-studio").mkdir()
                shipped = SKILL / "templates" / "personas" / "amigos" / f"{seat}.md"
                self._assert_says_what_blocks("shipped", greenfield, shipped, seat)
                # The standard judges a project card, so the shipped one is checked as the
                # seat card of a second fixture project that adopts it unchanged.
                seats = Path(checked) / "sdlc-studio" / "personas" / "seats"
                seats.mkdir(parents=True)
                (seats / f"{seat}.md").write_bytes(shipped.read_bytes())
                self._assert_passes_standard(Path(checked), seats / f"{seat}.md")

    def test_the_repository_s_seat_cards_say_what_blocks(self) -> None:
        """AC2. MUTANTS: this repository's override card keeps its old Lens while the shipped
        one gains the rule, drops `only`, or puts the rule under a heading outside the review
        render, so the review a brief here frames does not say what blocks."""
        for seat in SEATS:
            with self.subTest(seat=seat):
                card = REPO / "sdlc-studio" / "personas" / "seats" / f"{seat}.md"
                self._assert_says_what_blocks("repository", REPO, card, seat)
                self._assert_passes_standard(REPO, card)


if __name__ == "__main__":
    unittest.main()
