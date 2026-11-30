"""US1362: an irreversible action waits for the operator on its own while every independent lane
of an autonomous run keeps going.

`reference-sprint.md`'s section "A question only the operator can answer" holds the rule in one
sentence: only that action waits, the run asks without blocking, and the other lanes keep going.
`reference-agent-prompt-template.md` carries the same sentence word for word, and the test reads it
from both pages, so the two cannot drift apart.

The sentence is pinned exactly, not phrase by phrase: a qualifier such as "once the operator
answers" after the lanes inverts the rule while every phrase it names is still there. No other
sentence of the section may say the run or a lane halts, stops, pauses or waits, which would take
the rule back in a sentence of its own.
"""
# test-census-subject: .claude/skills/sdlc-studio/reference-sprint.md
from __future__ import annotations

import re
import unittest
from pathlib import Path

SKILL = Path(__file__).resolve().parents[2]
SPRINT_REF = SKILL / "reference-sprint.md"
TEMPLATE = SKILL / "reference-agent-prompt-template.md"
HEADING = "### A question only the operator can answer"
#: The phrase that marks the rule sentence: exactly one sentence of each page carries it.
MARKER = "only that action waits"
#: The rule sentence, word for word, as both pages must carry it with runs of whitespace folded
#: to one space. AC1's clauses are each in it: the irreversible action and the operating domain,
#: the operator away, only that action waiting, the run asking without blocking by a plain message
#: or `sprint.py decision defer`, never a blocking question tool such as AskUserQuestion, and
#: every independent lane building, landing and reviewing.
RULE = (
    "When an autonomous run meets an irreversible action (a push, a tag, a release, a deletion "
    "outside the batch) or one outside its operating domain (this repository and the approved "
    "batch) while the operator is away, only that action waits: the run asks without blocking, "
    "with a plain message to the operator or `sprint.py decision defer` for a unit, never with a "
    "question tool that blocks the orchestrator's turn, such as Claude Code's AskUserQuestion, "
    "and every independent lane keeps building, landing and reviewing."
)
#: A word that holds work back, refused in every sentence of the section but the rule sentence:
#: the halt, stop, pause, wait, hold, block, freeze, suspend and idle families, and "until". The
#: section said "The run stops for exactly two things" before US1362. Inline code is skipped, so a
#: flag such as `--block` is not read as prose.
HALTS = re.compile(
    r"\b(?:halt|stop|paus|wait|hold|held|block|freez|froze|suspend|idl)\w*|\buntil\b", re.I)
#: A sentence ends at a full stop, question or exclamation mark followed by whitespace and a
#: capital, a backtick, bold or a bracket; a full stop inside `sprint.py` is not followed by space.
SENTENCE_END = re.compile(r"(?<=[.!?])\s+(?=[A-Z`*(\[])")


def _fold(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def _section(text: str, heading: str) -> str:
    """The body under `heading`, up to the next heading of level three or above."""
    start = text.index(heading) + len(heading)
    end = re.search(r"^#{1,3} ", text[start:], re.M)
    return text[start:start + end.start()] if end else text[start:]


def _sentences(text: str) -> list[str]:
    """Every sentence of `text`, read paragraph by paragraph, so a heading or a fence after a
    sentence's paragraph never runs on into it."""
    return [s for block in re.split(r"\n[ \t]*\n", text)
            for s in SENTENCE_END.split(_fold(block)) if s]


def _rule_sentences(text: str) -> list[str]:
    return [s for s in _sentences(text) if MARKER in s]


class IrreversibleWaitTests(unittest.TestCase):
    maxDiff = None

    def _sprint_rule(self) -> tuple[str, str]:
        page = SPRINT_REF.read_text(encoding="utf-8")
        self.assertIn(HEADING, page, f"{SPRINT_REF.name} has no section {HEADING!r}")
        section = _section(page, HEADING)
        rules = _rule_sentences(section)
        self.assertEqual(len(rules), 1,
                         f"the section must hold exactly one sentence saying {MARKER!r}: {rules}")
        return section, rules[0]

    def test_the_sprint_reference_says_only_the_action_waits(self):
        section, rule = self._sprint_rule()
        self.assertEqual(rule, RULE, "the section's rule sentence is not the pinned one")
        for sentence in _sentences(section):
            if MARKER in sentence:
                continue
            said = HALTS.search(re.sub(r"`[^`]*`", "", sentence))
            self.assertIsNone(said, f"the section says something waits beyond the irreversible "
                                    f"action ({said and said.group(0)!r}): {sentence}")

    def test_the_prompt_template_carries_the_same_rule(self):
        _, rule = self._sprint_rule()
        carried = _rule_sentences(TEMPLATE.read_text(encoding="utf-8"))
        self.assertEqual(len(carried), 1,
                         f"{TEMPLATE.name} must hold exactly one sentence saying {MARKER!r}: "
                         f"{carried}")
        self.assertEqual(carried[0], rule,
                         f"{TEMPLATE.name}'s rule sentence differs from {SPRINT_REF.name}'s")
        self.assertEqual(carried[0], RULE, f"{TEMPLATE.name}'s rule sentence is not the pinned one")


if __name__ == "__main__":
    unittest.main()
