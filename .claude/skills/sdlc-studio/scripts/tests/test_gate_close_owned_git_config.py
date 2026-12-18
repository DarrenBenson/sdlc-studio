"""BG1866: the review-currency carve-out reads a real acceptance-criteria edit as review
content whatever the repository's git configuration says about how diffs are drawn.

`_close_owned_change_only` excuses a unit whose only change since the review anchor is close
bookkeeping. It read `git diff` as configured, so under `color.ui=always` every line carried
escape codes, under `diff.external` another tool's output replaced the diff, and under a
textconv driver the converted text could hide the edit. In each case it read no changed line,
returned True, and the lane passed an edited criterion as unchanged.
"""
from __future__ import annotations

import importlib.util
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gitutil  # noqa: E402 - confined git for the fixture repos below

# test-census-subject: .claude/skills/sdlc-studio/scripts/gate.py

SCRIPT = Path(__file__).resolve().parent.parent / "gate.py"


def _load():
    spec = importlib.util.spec_from_file_location("gate_bg1866", SCRIPT)
    mod = importlib.util.module_from_spec(spec)
    sys.modules["gate_bg1866"] = mod
    spec.loader.exec_module(mod)
    return mod


gate = _load()


def _repo(d: str, before: str, after: str, config=(), attributes: str = "") -> tuple:
    """A repo whose story moved from `before` to `after` in a commit after the base commit,
    with each git `config` pair and the `attributes` file set afterwards; returns the root, the
    story's path and the base commit."""
    root = Path(d)
    (root / "sdlc-studio" / "stories").mkdir(parents=True)
    gitutil.git(["init", "-q"], cwd=root)
    gitutil.git(["config", "user.email", "t@example.com"], cwd=root)
    gitutil.git(["config", "user.name", "t"], cwd=root)
    story = root / "sdlc-studio" / "stories" / "US0003-z.md"
    story.write_text(before, encoding="utf-8")
    gitutil.git(["add", "-A"], cwd=root)
    gitutil.git(["commit", "-q", "-m", "seed"], cwd=root)
    base = gitutil.git(["rev-parse", "HEAD"], cwd=root).stdout.strip()
    story.write_text(after, encoding="utf-8")
    gitutil.git(["add", "-A"], cwd=root)
    gitutil.git(["commit", "-q", "-m", "change"], cwd=root)
    for key, value in config:
        gitutil.git(["config", key, value], cwd=root)
    if attributes:
        (root / ".git" / "info").mkdir(parents=True, exist_ok=True)
        (root / ".git" / "info" / "attributes").write_text(attributes, encoding="utf-8")
    return root, story, base


class CloseOwnedUnderGitConfigTests(unittest.TestCase):
    def _edited(self, d: str, config: list[tuple[str, str]], attributes: str = "") -> tuple:
        """A repo whose story had its AC rewritten after the base commit, with `config` set."""
        root = Path(d)
        (root / "sdlc-studio" / "stories").mkdir(parents=True)
        gitutil.git(["init", "-q"], cwd=root)
        gitutil.git(["config", "user.email", "t@example.com"], cwd=root)
        gitutil.git(["config", "user.name", "t"], cwd=root)
        story = root / "sdlc-studio" / "stories" / "US0002-y.md"
        story.write_text("# US0002: y\n\n> **Status:** Review\n\n### AC1: old\n",
                         encoding="utf-8")
        gitutil.git(["add", "-A"], cwd=root)
        gitutil.git(["commit", "-q", "-m", "seed"], cwd=root)
        base = gitutil.git(["rev-parse", "HEAD"], cwd=root).stdout.strip()
        story.write_text("# US0002: y\n\n> **Status:** Review\n\n### AC1: REWRITTEN\n",
                         encoding="utf-8")
        gitutil.git(["add", "-A"], cwd=root)
        gitutil.git(["commit", "-q", "-m", "an AC edit"], cwd=root)
        for key, value in config:
            gitutil.git(["config", key, value], cwd=root)
        if attributes:
            (root / ".git" / "info").mkdir(parents=True, exist_ok=True)
            (root / ".git" / "info" / "attributes").write_text(attributes, encoding="utf-8")
        return root, story, base

    def test_color_ui_always_still_reads_the_edit(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            root, story, base = self._edited(d, [("color.ui", "always")])
            self.assertFalse(gate._close_owned_change_only(root, story, base),
                             "an AC edit is review content under color.ui=always")

    def test_diff_external_still_reads_the_edit(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            root, story, base = self._edited(d, [("diff.external", "true")])
            self.assertFalse(gate._close_owned_change_only(root, story, base),
                             "an AC edit is review content under diff.external")

    def test_a_textconv_driver_still_reads_the_edit(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            root, story, base = self._edited(d, [("diff.flat.textconv", "cat /dev/null #")],
                                             attributes="*.md diff=flat\n")
            self.assertFalse(gate._close_owned_change_only(root, story, base),
                             "an AC edit is review content under a textconv driver")


class BinaryAttributeAndControlTests(unittest.TestCase):
    """BG1867: an attribute marking the file binary left git printing only "Binary files
    differ", the fourth route to reading no line; and the BG1866 tests asserted only the False
    side, so a carve-out shut under every non-default setting would have passed them."""

    AC_BEFORE = "# US0003: z\n\n> **Status:** Review\n\n### AC1: old\n"
    AC_AFTER = "# US0003: z\n\n> **Status:** Review\n\n### AC1: REWRITTEN\n"
    STAMP_BEFORE = "# US0003: z\n\n> **Status:** Review\n\nbody\n"
    STAMP_AFTER = "# US0003: z\n\n> **Status:** Done\n\nbody\n"
    SETTINGS = {
        "binary attribute": ([], "*.md binary\n"),
        "-diff attribute": ([], "*.md -diff\n"),
        "binary driver": ([("diff.flat.binary", "true")], "*.md diff=flat\n"),
        "colour, external and textconv together": (
            [("color.ui", "always"), ("diff.external", "true"),
             ("diff.flat.textconv", "cat /dev/null #")], "*.md diff=flat\n"),
    }

    def test_an_attribute_marking_the_file_binary_still_reads_the_edit(self) -> None:
        for name, (config, attributes) in self.SETTINGS.items():
            with self.subTest(name), tempfile.TemporaryDirectory() as d:
                root, story, base = _repo(d, self.AC_BEFORE, self.AC_AFTER, config,
                                          attributes)
                self.assertFalse(gate._close_owned_change_only(root, story, base),
                                 f"an AC edit is review content under the {name}")

    def test_the_close_own_stamp_is_still_excused_under_every_setting(self) -> None:
        settings = {**self.SETTINGS, "no setting": ([], "")}
        for name, (config, attributes) in settings.items():
            with self.subTest(name), tempfile.TemporaryDirectory() as d:
                root, story, base = _repo(d, self.STAMP_BEFORE, self.STAMP_AFTER, config,
                                          attributes)
                self.assertTrue(gate._close_owned_change_only(root, story, base),
                                f"the close's Review-to-Done stamp is excused under {name}")


class HunkLineFilterTests(unittest.TestCase):
    """BG1868: `+++` and `---` are file headers only before the first hunk; inside one, a line
    whose content starts `++` or `--` is a change like any other and must be read."""

    def _changed(self, d: str, before: str, after: str) -> tuple:
        return _repo(d, before, after)

    def test_an_added_line_starting_plus_plus_is_review_content(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            root, story, base = self._changed(
                d, "# US0003: z\n\n> **Status:** Review\n\nbody\n",
                "# US0003: z\n\n> **Status:** Review\n\nbody\n++ AC9: added scope\n")
            self.assertFalse(gate._close_owned_change_only(root, story, base))

    def test_a_removed_line_starting_minus_minus_is_review_content(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            root, story, base = self._changed(
                d, "# US0003: z\n\n> **Status:** Review\n\n-- AC1: must log\nbody\n",
                "# US0003: z\n\n> **Status:** Review\n\nbody\n")
            self.assertFalse(gate._close_owned_change_only(root, story, base))

    def test_the_close_own_stamp_is_still_excused(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            root, story, base = self._changed(
                d, BinaryAttributeAndControlTests.STAMP_BEFORE,
                BinaryAttributeAndControlTests.STAMP_AFTER)
            self.assertTrue(gate._close_owned_change_only(root, story, base))


class FieldKeyMatchTests(unittest.TestCase):
    """BG1869: a close-owned field name is read only as a line's own key. A changed line that
    merely mentions one, as a heading or in prose, is review content."""

    HEAD = "# US0003: z\n\n> **Status:** Review\n\nbody\n"

    def _added(self, d: str, line: str, before: str = HEAD, after: str | None = None) -> tuple:
        return _repo(d, before, after if after is not None else before + line + "\n")

    def test_an_added_line_that_only_mentions_a_field_name_is_review_content(self) -> None:
        mentions = [
            "### AC2: Signed-off by legal before launch",
            "++ AC2: Verified: must hold",
            "The Status: column is shown",
            "### AC3: Verification depth: report it",
            "AC4: Critiqued: by two seats",
            "> prose, then Verified: yes",
            "- AC5 says Status: Done is required",
            "Signed-off by legal before launch",
            "Critiqued twice already",
            "Status page updated",
        ]
        for line in mentions:
            with self.subTest(line), tempfile.TemporaryDirectory() as d:
                root, story, base = self._added(d, line)
                self.assertFalse(gate._close_owned_change_only(root, story, base))

    def test_a_removed_line_that_only_mentions_a_field_name_is_review_content(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            root, story, base = self._added(
                d, "", before=self.HEAD + "### AC2: Signed-off by legal\n", after=self.HEAD)
            self.assertFalse(gate._close_owned_change_only(root, story, base))

    def test_a_field_line_of_its_own_is_still_close_bookkeeping(self) -> None:
        stamps = [
            "> **Verified:** 2026-06-01",
            "> **Verification depth:** functional",
            "  - **Verified:** yes (pytest, 2026-12-09)",
            "- **Verified:** manual (read it)",
            "> **Critiqued:** 2026-06-01",
            "> **Signed-off-by:** x",
            "Verified: yes",
        ]
        for line in stamps:
            with self.subTest(line), tempfile.TemporaryDirectory() as d:
                root, story, base = self._added(d, line)
                self.assertTrue(gate._close_owned_change_only(root, story, base))

    def test_a_mention_in_a_later_hunk_beside_a_stamp_is_review_content(self) -> None:
        padding = "".join(f"filler {i}\n" for i in range(20))
        before = self.HEAD + padding
        after = before.replace("Review", "Done", 1) + "### AC2: Signed-off by legal\n"
        with tempfile.TemporaryDirectory() as d:
            root, story, base = self._added(d, "", before=before, after=after)
            hunks = gitutil.git(["diff", "--unified=0", base, "--", str(story)],
                                cwd=root).stdout.count(b"\n@@ ")
            self.assertEqual(hunks, 2, "the stamp and the mention are separate hunks")
            self.assertFalse(gate._close_owned_change_only(root, story, base))

    def test_a_stamp_in_each_of_two_hunks_is_still_bookkeeping(self) -> None:
        padding = "".join(f"filler {i}\n" for i in range(20))
        before = self.HEAD + padding + "> **Verified:** no\n"
        after = (self.HEAD.replace("Review", "Done", 1) + padding + "> **Verified:** yes\n")
        with tempfile.TemporaryDirectory() as d:
            root, story, base = self._added(d, "", before=before, after=after)
            self.assertTrue(gate._close_owned_change_only(root, story, base))


def _excused(before: str, after: str) -> bool:
    """Whether the carve-out excuses a story that moved from `before` to `after`."""
    with tempfile.TemporaryDirectory() as d:
        root, story, base = _repo(d, before, after)
        return gate._close_owned_change_only(root, story, base)


HEAD = "# US0003: z\n\n> **Status:** Review\n\nbody\n"


class IndentedBlockTests(unittest.TestCase):
    """A key-shaped line in a four-space indented code block is code, not a metadata field."""

    def test_an_indented_code_block_key_is_not_close_owned(self) -> None:
        blocks = {
            "after a blank line": "\n    Verified: {}\n",
            "bold": "\n    **Verified:** {}\n",
            "bold list form outside a list": "\n    - **Verified:** {}\n",
            "quote form": "\n    > **Verified:** {}\n",
            "a tab": "\n\tVerified: {}\n",
            "two spaces and a tab": "\n  \tVerified: {}\n",
            "eight spaces": "\n        Verified: {}\n",
            "after a heading": "\n## Notes\n    Verified: {}\n",
            "second line of a block": "\n    code\n    Verified: {}\n",
            "after a blank inside a block": "\n    code\n\n    Verified: {}\n",
            "after a closed fence": "\n```\nx\n```\n    Verified: {}\n",
            "inside a blockquote": "\n>\n>     Verified: {}\n",
            "four past a list item's content": "\n- item\n\n      Verified: {}\n",
            "after a list that a paragraph closed": "\n- item\n\npara\n\n    Verified: {}\n",
            "after a paragraph and a closed fence": "\npara\n```\nx\n```\n    Verified: {}\n",
            "after a list, a blank and a fence": "\n- item\n\n```\nx\n```\n\n    Verified: {}\n",
            "after a setext heading": "\nNotes\n=====\n    Verified: {}\n",
            "after a dashed setext heading": "\nNotes\n-----\n    Verified: {}\n",
            "after a dashed thematic break": "\n---\n    Verified: {}\n",
            "after a starred thematic break": "\n* * *\n    Verified: {}\n",
            "after an HTML comment line": "\n<!-- note -->\n    Verified: {}\n",
            "after a multi-line HTML comment": "\n<!--\nnote\n-->\n    Verified: {}\n",
            "after a list a heading closed": "\n- item\n## Notes\n    Verified: {}\n",
            "after a list its quote ended": "\n> - item\n\n    Verified: {}\n",
            "in a new quote after a quoted list": "\n> - item\n\n>     Verified: {}\n",
            "after a paragraph that ended a list's code":
                "\n- item\n\n      code\npara\n\n    Verified: {}\n",
        }
        for name, block in blocks.items():
            with self.subTest(name):
                self.assertFalse(_excused(HEAD + block.format("no"), HEAD + block.format("yes")),
                                 f"a key line in an indented code block ({name}) is code")

    def test_a_key_line_short_of_a_code_indent_is_still_close_owned(self) -> None:
        stamps = {
            "three spaces": "\n   Verified: {}\n",
            "an indented list item": "\n  - **Verified:** {}\n",
            "a nested list item": "\n- item\n    - **Verified:** {}\n",
            "a list item's own paragraph": "\n- item\n\n    Verified: {}\n",
            "a paragraph continuation": "\npara\n    Verified: {}\n",
            "a quote with one space": "\n> **Verified:** {}\n",
            "a numbered item's paragraph": "\n10. item\n\n     Verified: {}\n",
            "an indented item's paragraph": "\n  - item\n\n      Verified: {}\n",
            "a list paragraph after a lazy line": "\n- item\nlazy\n\n    Verified: {}\n",
            "a tab in a list item's paragraph": "\n- item\n\n  \tVerified: {}\n",
            "a list paragraph after the item's code": "\n- item\n\n      code\n    Verified: {}\n",
            "a list paragraph after one at the content column":
                "\n- item\n\n  para\n\n    Verified: {}\n",
            "a quoted list item's paragraph": "\n> - item\n>\n>     Verified: {}\n",
        }
        # Without markdown-it-py (BG2082) the stdlib reader fails closed on a line holding a tab
        # or four spaces in its leading whitespace, as it cannot place it outside a code block:
        # those stamps are refused there, and only the ones it can place stay fields.
        placed = ("three spaces", "an indented list item", "a quote with one space")
        markdown_it = importlib.util.find_spec("markdown_it") is not None
        for name, block in stamps.items():
            with self.subTest(name):
                self.assertEqual(markdown_it or name in placed,
                                 _excused(HEAD + block.format("no"), HEAD + block.format("yes")),
                                 f"a key line at {name} is still a field")


class FenceParityTests(unittest.TestCase):
    """A line opening with an inline triple-backtick span opens no fence."""

    def test_an_inline_triple_backtick_span_is_not_a_fence(self) -> None:
        for span in ("```x``` is inline", "```x```", "- ```x``` in a list item",
                     "> ```x``` in a quote", "```` a ``` b ````"):
            with self.subTest(span):
                before = HEAD + span + "\n\n> **Verified:** no\n"
                self.assertTrue(_excused(before, before.replace("no\n", "yes\n")),
                                "a stamp after an inline span is still a field")

    def test_a_real_fence_still_opens(self) -> None:
        for opener, closer in (("```", "```"), ("```py", "```"), ("~~~ `x`", "~~~"),
                               ("~~~", "~~~")):
            with self.subTest(opener):
                before = HEAD + opener + "\nVerified: no\n" + closer + "\n"
                self.assertFalse(_excused(before, before.replace("no\n", "yes\n")),
                                 "a key line inside a fence is code")


if __name__ == "__main__":
    unittest.main()
