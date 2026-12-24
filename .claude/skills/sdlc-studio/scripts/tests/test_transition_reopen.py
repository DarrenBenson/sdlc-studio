"""Unit tests for transition.py: a Done story is reopened only on an explicit `--force` (D0718).

Every move from Done to a status that is not terminal is refused without `--force`, whichever
status it names, so Done to Draft and then Draft to Ready cannot reopen a groomed story unasked.
`--force` reopens it and records the waiver in the `Forced-override` field. A re-set of Done and
a move to another terminal status are not reopens and are not asked.

Run from the repo root:
    python3 -m pytest .claude/skills/sdlc-studio/scripts/tests/test_transition_reopen.py
"""
from __future__ import annotations

import contextlib
import importlib.util
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path

DIR = Path(__file__).resolve().parent.parent


def _load(name, rel):
    spec = importlib.util.spec_from_file_location(name, DIR / rel)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


tr = _load("transition", "transition.py")
sys.path.insert(0, str(DIR / "lib"))
import sdlc_md  # noqa: E402

#: Every story status that is not terminal, written out rather than derived from the code under
#: test, so a vocabulary change that drops one is seen by the coverage check below.
NON_TERMINAL = ("Proposed", "Draft", "Ready", "Planned", "In Progress", "Review", "Blocked",
                "Deferred")


def _story_repo(root: Path, status: str = "Done") -> Path:
    """A groomed story (Affects and Points met) with a GREEN verify report, so the only thing
    that can stand between Done and the target is the reopen refusal."""
    sd = root / "sdlc-studio" / "stories"
    sd.mkdir(parents=True, exist_ok=True)
    (root / "src").mkdir(exist_ok=True)
    (root / "src" / "thing.py").write_text("x = 1\n", encoding="utf-8")
    (sd / "US0001-x.md").write_text(
        f"# US0001: s\n\n> **Status:** {status}\n> **Affects:** src/thing.py\n"
        "> **Points:** 3\n\n## Acceptance Criteria\n\n### AC1\n- **Verify:** shell true\n",
        encoding="utf-8")
    (sd / "_index.md").write_text(
        "# Stories\n\n## Summary\n\n| Status | Count |\n| --- | --- |\n"
        f"| {status} | 1 |\n\n## All\n\n| ID | Title | Status |\n| --- | --- | --- |\n"
        f"| [US0001](US0001-x.md) | s | {status} |\n", encoding="utf-8")
    rp = root / "sdlc-studio" / ".local" / "verify-report.json"
    rp.parent.mkdir(parents=True, exist_ok=True)
    rp.write_text(json.dumps({"stories": {"US0001-x": {"failed": 0, "stale": 0,
                                                       "failures": []}}}), encoding="utf-8")
    return root


def _cli(root, *argv) -> tuple[int, str]:
    """Drive `transition.py` through its shipped entry point; stdout and stderr merged."""
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
        try:
            code = tr.main(["--root", str(root), *argv])
        except SystemExit as exc:
            code = int(exc.code or 0)
    return code, buf.getvalue()


def _story(root: Path) -> str:
    return (root / "sdlc-studio" / "stories" / "US0001-x.md").read_text(encoding="utf-8")


class ReopenFromDoneTests(unittest.TestCase):

    def test_the_list_covers_every_non_terminal_story_status(self) -> None:
        vocab = sdlc_md.status_vocab("story")
        self.assertEqual(set(NON_TERMINAL),
                         {s for s in vocab if not sdlc_md.is_terminal_status("story", s)})

    def test_every_move_out_of_done_needs_force(self) -> None:
        for target in NON_TERMINAL:
            with self.subTest(target=target), tempfile.TemporaryDirectory() as d:
                root = _story_repo(Path(d))
                before = _story(root)
                code, out = _cli(root, "set", "--id", "US0001", "--status", target, "--dry-run")
                self.assertNotEqual(code, 0, f"a dry run predicted Done to {target}: {out}")
                code, out = _cli(root, "set", "--id", "US0001", "--status", target)
                self.assertNotEqual(code, 0, f"Done to {target} reopened unasked: {out}")
                self.assertIn("reopen", out)
                self.assertIn("--force", out)
                self.assertEqual(_story(root), before, "a refusal wrote the story")
                code, out = _cli(root, "set", "--id", "US0001", "--status", target, "--force")
                self.assertEqual(code, 0, f"--force did not reopen Done to {target}: {out}")
                text = _story(root)
                self.assertEqual(sdlc_md.extract_field(text, "Status"), target)
                self.assertIn("Forced-override", text, "the forced reopen was not recorded")
                self.assertIn("reopen", sdlc_md.extract_field(text, "Forced-override"))
        with tempfile.TemporaryDirectory() as d:
            # Done, Draft, Ready: the first step is the reopen, so the walk stops at Done.
            root = _story_repo(Path(d))
            code, out = _cli(root, "set", "--id", "US0001", "--status", "Draft")
            self.assertNotEqual(code, 0, out)
            code, out = _cli(root, "set", "--id", "US0001", "--status", "Ready")
            self.assertNotEqual(code, 0, out)
            self.assertEqual(sdlc_md.extract_field(_story(root), "Status"), "Done")

    def test_a_re_set_of_done_and_a_terminal_move_are_not_reopens(self) -> None:
        for target in ("Done", "Won't Implement", "Superseded"):
            with self.subTest(target=target), tempfile.TemporaryDirectory() as d:
                root = _story_repo(Path(d))
                code, out = _cli(root, "set", "--id", "US0001", "--status", target)
                self.assertEqual(code, 0, f"Done to {target} was refused: {out}")
                self.assertNotIn("reopen", out)
                self.assertNotIn("Forced-override", _story(root))

    def test_a_move_out_of_another_status_is_not_asked(self) -> None:
        # The refusal is about leaving Done, so the same target from Review is let through.
        with tempfile.TemporaryDirectory() as d:
            root = _story_repo(Path(d), status="Review")
            code, out = _cli(root, "set", "--id", "US0001", "--status", "In Progress")
            self.assertEqual(code, 0, out)
            self.assertNotIn("reopen", out)



def _ungroomed_story(root: Path) -> Path:
    """A Draft story with no Affects and no Points, so a move to Ready and a move on to Done
    are each held by the Definition of Ready, whose refusal quotes the
    `> **Decision-Override:** <reason>` field."""
    _story_repo(root, status="Draft")
    path = root / "sdlc-studio" / "stories" / "US0001-x.md"
    path.write_text("# US0001: s\n\n> **Status:** Draft\n\n## Acceptance Criteria\n\n"
                    "### AC1\n- **Verify:** shell true\n", encoding="utf-8")
    return root


def _override_lines(text: str) -> list[str]:
    return [ln for ln in text.splitlines() if ln.startswith("> **Forced-override:**")]


class ForcedOverrideTests(unittest.TestCase):
    """BG1995: the override writer stopped at the `**Decision-Override:**` label its own first
    message quoted, so a second override replaced only the text before it."""

    def test_a_second_override_replaces_the_whole_field(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            root = _ungroomed_story(Path(d))
            code, out = _cli(root, "set", "--id", "US0001", "--status", "Ready")
            self.assertNotEqual(code, 0, f"the ungroomed story reached Ready unforced: {out}")
            self.assertIn("Decision-Override", out)
            code, out = _cli(root, "set", "--id", "US0001", "--status", "Ready", "--force")
            self.assertEqual(code, 0, out)
            first = sdlc_md.extract_field(_story(root), "Forced-override")
            self.assertIn("on Ready", first)
            self.assertIn("Decision-Override", first, "the first message lost its tail")
            code, out = _cli(root, "set", "--id", "US0001", "--status", "Done", "--force")
            self.assertEqual(code, 0, out)
            text = _story(root)
            field = sdlc_md.extract_field(text, "Forced-override")
            lines = _override_lines(text)
            self.assertEqual(len(lines), 1, lines)
            # the reader reads the whole line: nothing of either message sits past the field
            self.assertEqual(lines[0], f"> **Forced-override:** {field}")
            self.assertIn("on Done", field)
            self.assertIn("Decision-Override", field, "the second message was cut short")
            self.assertNotIn("on Ready", field)
            self.assertEqual(field.count("--force waived"), 1, field)
            self.assertNotIn("**", field)

    def test_an_older_override_holding_a_label_is_replaced_whole(self) -> None:
        # a field an earlier writer left holding the bold label and the first message's tail
        with tempfile.TemporaryDirectory() as d:
            root = _ungroomed_story(Path(d))
            path = root / "sdlc-studio" / "stories" / "US0001-x.md"
            path.write_text(path.read_text(encoding="utf-8").replace(
                "> **Status:** Draft\n",
                "> **Status:** Draft\n> **Forced-override:** 2026-12-01: old head, or record "
                "`> **Decision-Override:** <reason>` on the story · old tail\n"),
                encoding="utf-8")
            code, out = _cli(root, "set", "--id", "US0001", "--status", "Ready", "--force")
            self.assertEqual(code, 0, out)
            text = _story(root)
            lines = _override_lines(text)
            self.assertEqual(len(lines), 1, lines)
            self.assertNotIn("old", lines[0])
            self.assertEqual(lines[0], "> **Forced-override:** "
                             + sdlc_md.extract_field(text, "Forced-override"))

    def test_the_message_is_written_without_a_label_or_a_separator(self) -> None:
        # a refusal holding a `·` or a bold label is recorded so the reader reads it whole
        text = "# US0001: s\n\n> **Status:** Ready\n"
        blocks = ["held · record `> **Decision-Override:** <reason>`. Override with --force"]
        new_text, record = tr._record_force_override(text, blocks, "US0001", "Ready")
        self.assertTrue(record["field"])
        field = sdlc_md.extract_field(new_text, "Forced-override")
        self.assertEqual(_override_lines(new_text), [f"> **Forced-override:** {field}"])
        self.assertTrue(field.endswith("held - record `> Decision-Override: <reason>`"), field)

    def test_a_field_after_the_override_on_its_line_is_kept(self) -> None:
        # reading to the line's end still stops at a `·` that opens another field
        with tempfile.TemporaryDirectory() as d:
            root = _ungroomed_story(Path(d))
            path = root / "sdlc-studio" / "stories" / "US0001-x.md"
            path.write_text(path.read_text(encoding="utf-8").replace(
                "> **Status:** Draft\n",
                "> **Status:** Draft\n> **Forced-override:** old · **Owner:** Dani\n"),
                encoding="utf-8")
            code, out = _cli(root, "set", "--id", "US0001", "--status", "Ready", "--force")
            self.assertEqual(code, 0, out)
            text = _story(root)
            self.assertEqual(sdlc_md.extract_field(text, "Owner"), "Dani")
            self.assertNotIn("old", sdlc_md.extract_field(text, "Forced-override"))



class FieldValueWriterTests(unittest.TestCase):
    """The override writer's cleaning and line-end replacement are its own: every other writer
    of a metadata field takes the caller's value as it is given."""

    HEAD = "# x\n\n> **Status:** Open\n"

    def test_cancelling_a_queue_keeps_a_reason_holding_a_label_or_a_separator(self) -> None:
        # `queue_cancel` withdraws the charter before it writes the reason, so a writer that
        # refused the value would leave the charter withdrawn with its reason lost
        sprint = _load("sprint_for_reopen", "sprint.py")
        reason = "superseded · see **Owner:** note"
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            charters = root / "sdlc-studio" / "charters"
            charters.mkdir(parents=True)
            for cid in ("SC0001", "SC0002"):
                (charters / f"{cid}-x.md").write_text(
                    f"# {cid}: c\n\n> **Status:** Queued\n\n## Sprint Goal\n\ng\n",
                    encoding="utf-8")
            (charters / "_index.md").write_text(
                "# Sprint Charter Queue\n\n| ID | Title | Status |\n| --- | --- | --- |\n"
                "| [SC0001](SC0001-x.md) | c | Queued |\n"
                "| [SC0002](SC0002-x.md) | c | Queued |\n", encoding="utf-8")
            self.assertEqual(len(sprint.queue_clear(root, reason)), 2)
            for cid in ("SC0001", "SC0002"):
                text = (charters / f"{cid}-x.md").read_text(encoding="utf-8")
                self.assertEqual(sdlc_md.extract_field(text, "Status"), "Withdrawn")
                self.assertIn(f"> **Withdrawn-because:** {reason}\n", text)

    def test_a_replace_still_stops_at_the_next_label_on_its_line(self) -> None:
        # the plain replace reads to the reader's end, so a field sharing its line is kept
        text = self.HEAD + "**Priority:** High **Effort:** M\n"
        new_text, changed = tr._set_field(text, "Priority", "Low")
        self.assertTrue(changed)
        self.assertIn("**Priority:** Low **Effort:** M\n", new_text)

    def test_a_titles_field_is_not_the_one_written_or_read(self) -> None:
        head = ("# US0001: s \u00b7 **Status:** Done \u00b7 **Small-change:** yes \u00b7 "
                "**Small-change-delivered:** x\n\n")
        self.assertEqual(tr._set_field(head + "> **Status:** Ready\n", "Status", "Draft"),
                         (head + "> **Status:** Draft\n", True))
        stamped = head + "> **Provenance:** external\n"
        self.assertFalse(tr.carries_small_change(stamped) or tr.delivered_by_a_run(stamped))
        self.assertTrue(tr.carries_small_change(stamped + "> **Small-change:** yes\n"))


if __name__ == "__main__":
    unittest.main()
