"""The story template and testing references steer criteria to a named test or tag (US1467)."""
# test-census-subject: .claude/skills/sdlc-studio/templates/core/story.md
from __future__ import annotations

import re
import sys
import unittest
from pathlib import Path

SKILL = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(SKILL / "scripts"))
import verify_ac  # noqa: E402

TEMPLATE = SKILL / "templates" / "core" / "story.md"
BEST = SKILL / "reference-test-best-practices.md"
E2E = SKILL / "reference-test-e2e-guidelines.md"


def _flat(path: Path) -> str:
    return re.sub(r"\s+", " ", re.sub(r"(?m)^> ?", "", path.read_text(encoding="utf-8")))


def _section(path: Path, marker: str) -> str:
    text = _flat(path)
    assert text.count(marker) == 1, f"{path.name}: {marker!r} must occur once"
    start = text.index(marker)
    return text[start:start + 1000]


_SPAN = re.compile(r"`([^`]+)`")
_RUNNER_HEADS = verify_ac._DSL_VERBS | {"npx", "npm", "yarn", "pnpm", "playwright"}
_WHOLE_SUITE_LINES = ("shell npx vitest run", "shell npx playwright test", "npm test",
                      "pytest tests/test_x.py")


def _forms(text: str) -> list[str]:
    """Each backticked span that reads as a Verify line: a runner word, then arguments."""
    out = []
    for span in _SPAN.findall(text):
        words = span.split()
        if len(words) > 1 and words[0] in _RUNNER_HEADS:
            out.append(span)
    return out


class SelectorSteerTests(unittest.TestCase):
    def test_template_names_the_narrow_selector_forms(self) -> None:
        text = _section(TEMPLATE, "**Verify** names")
        for form in ("pytest path/to/test_file.py::Class::test_name",
                     'vitest path/to/file.test.ts -t "name"',
                     "shell npx playwright test --grep @tag"):
            self.assertIn(f"`{form}`", text)
        self.assertIn("A whole-suite command is the exception, kept for a criterion about the "
                      "suite itself.", text)

    def test_references_state_selector_and_journey_rules(self) -> None:
        best = _section(BEST, "### Select a named test")
        self.assertIn("Select a named test for each executable criterion", best)
        self.assertIn("pytest node", best)
        self.assertIn("A whole-suite command runs far more than the criterion needs and is the "
                      "exception.", best)
        for form in ('`vitest path/to/file.test.ts -t "name"`',
                     "`shell npx playwright test --grep @tag`"):
            self.assertIn(form, best)
        e2e = _section(E2E, "## One Spec Per User Flow")
        self.assertIn("Prefer one spec per user flow, walking the flow once with shared setup, "
                      "with each criterion's assertion tagged per criterion", e2e)
        self.assertIn("One spec per flow beats one spec per criterion, which repeats the setup "
                      "and the browser start for every criterion.", e2e)
        self.assertIn("Playwright reads `--grep` as a regular expression, so "
                      "`--grep @US0001-AC2` also selects `@US0001-AC20`: end it "
                      "with a word boundary, as in "
                      "`shell npx playwright test --grep '@US0001-AC2\\b'`. A `$` anchor finds "
                      "a tag only when it is the last one on the test.", e2e)

    def test_guidance_is_forward_only(self) -> None:
        for path, marker in ((TEMPLATE, "**Verify** names"),
                             (BEST, "### Select a named test"),
                             (E2E, "## One Spec Per User Flow")):
            text = _section(path, marker)
            # The sentence must close its section, so nothing after it can widen the rule.
            self.assertRegex(text, r"This applies to new criteria only, with no rewrite of "
                                   r"closed stories\. (?:---|#)", path.name)


class AdvisedFormsTests(unittest.TestCase):
    """Every Verify form the template and the lint advise is one the verifier's parser accepts."""

    def _advice(self) -> list[str]:
        texts = [" ".join(verify_ac._WHOLE_SUITE_NARROWER.values())]
        for line in _WHOLE_SUITE_LINES:
            advice = verify_ac.lint_whole_suite(line)
            self.assertIsNotNone(advice, line)
            texts.append(advice)
        return [f for t in texts for f in _forms(t)]

    def test_every_advised_form_is_accepted_by_the_verifier(self) -> None:
        sources = {
            "story template": _forms(_section(TEMPLATE, "**Verify** names")),
            "lint advice": self._advice(),
            "best practices": _forms(_section(BEST, "### Select a named test")),
            "e2e guidelines": _forms(_section(E2E, "## One Spec Per User Flow")),
        }
        for name, forms in sources.items():
            self.assertGreaterEqual(len(forms), 1, f"{name}: no advised forms found")
            for form in forms:
                self.assertIsNone(verify_ac.parse_refusal(form), f"{name}: {form!r}")
        heads = {f.split()[0] for forms in sources.values() for f in forms}
        self.assertTrue({"pytest", "vitest", "shell"} <= heads, heads)

    def _unknown_runner_spans(self, text: str) -> list[str]:
        """Backticked spans that name a test runner after some other first word, which `_forms` skips."""
        words_of_runners = {"pytest", "vitest", "playwright", "jest", "mocha", "npx", "npm", "yarn",
                            "pnpm", "bun", "bunx", "uvx", "tox", "nox"}
        out = []
        for span in _SPAN.findall(text):
            words = span.split()
            if len(words) > 1 and words[0] not in _RUNNER_HEADS and words_of_runners & set(words):
                out.append(span)
        return out

    def test_an_advised_form_under_an_unknown_runner_word_fails(self) -> None:
        for bad in ("python -m pytest tests/test_x.py", 'bunx vitest run a.test.ts -t "n"'):
            self.assertEqual(self._unknown_runner_spans(f"use `{bad}` here"), [bad])
            self.assertEqual(_forms(f"use `{bad}` here"), [], "positive control: _forms skips it")
        texts = [_section(TEMPLATE, "**Verify** names"), _section(BEST, "### Select a named test"),
                 _section(E2E, "## One Spec Per User Flow"),
                 " ".join(verify_ac._WHOLE_SUITE_NARROWER.values())]
        texts += [verify_ac.lint_whole_suite(line) for line in _WHOLE_SUITE_LINES]
        for text in texts:
            self.assertEqual(self._unknown_runner_spans(text), [], text[:80])

    def test_a_bare_npx_form_fails_the_parser(self) -> None:
        for bare in ('npx vitest run path/to/file.test.ts -t "name"',
                     "npx playwright test --grep @tag"):
            self.assertEqual(_forms(f"use `{bare}` here"), [bare])
            refusal = verify_ac.parse_refusal(bare)
            self.assertIsNotNone(refusal, bare)
            self.assertIn("unrecognised verifier 'npx'", refusal)


if __name__ == "__main__":
    unittest.main()
