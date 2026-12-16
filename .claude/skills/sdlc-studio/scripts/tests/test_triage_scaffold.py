"""BG1993: a triaged bug's scaffold lines are reported until replaced, and hold the Fixed move.

`triage` mints a bug's summary, steps and fix as scaffold sentences pointing back at the Issue.
They are real text, so the placeholder check passes them; these tests pin that `validate` names
each one still standing and that the Fixed transition refuses while any does, naming the field.
"""
from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))  # tests/, for the loader
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))  # scripts/, for lib
import loader  # noqa: E402
from lib import sdlc_md  # noqa: E402

artifact = loader.load_script("artifact")
triage = loader.load_script("triage")
transition = loader.load_script("transition")
validate = loader.load_script("validate")

#: The text that replaces each scaffold line once the defect is reproduced.
REAL = {"Summary": "The checkout total throws when the basket is empty.",
        "Steps to Reproduce": "1. Empty the basket.\n2. Open checkout.",
        "Proposed Fix": "Treat a missing total as zero in the checkout handler."}


def _triaged_bug(root: Path, schema: int = 2) -> Path:
    """Triage one Issue into one bug through the shipped command; return the bug's path."""
    cfg = root / "sdlc-studio" / ".config.yaml"
    cfg.parent.mkdir(parents=True, exist_ok=True)
    cfg.write_text(f"schema_version: {schema}\ntwo_backlog:\n  enforce: true\n", encoding="utf-8")
    (root / "src").mkdir()
    (root / "src" / "a.py").write_text("", encoding="utf-8")
    iid = artifact.new(root, "issue", "Checkout 500s",
                       {"size": "M", "severity": "High", "summary": "A raw report.",
                        "raised_by": "Sam; agent; v1"})["id"]
    res = triage.triage(root, iid, [("Null total throws", 3, "High", "src/a.py")])
    path, _ = sdlc_md.find_by_id(root, res["bugs"][0])
    return path


def _replace(path: Path, section: str) -> None:
    """Replace the body of `## section` with the bug's own text from REAL."""
    text = path.read_text(encoding="utf-8")
    head, rest = text.split(f"## {section}\n", 1)
    _, tail = rest.split("\n## ", 1)
    path.write_text(f"{head}## {section}\n\n{REAL[section]}\n\n## {tail}", encoding="utf-8")


def _scaffold_findings(path: Path, root: Path) -> list[dict]:
    return [f for f in validate.validate_file(path, "bug", root)
            if f.get("rule") == "triage-scaffold"]


class TriageScaffoldTests(unittest.TestCase):
    def test_validate_reports_an_unreplaced_scaffold_line(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            path = _triaged_bug(root)
            text = path.read_text(encoding="utf-8")
            iid = sdlc_md.child_parent(text)
            # The mint writes the shared sentences, so the check reads what the mint wrote.
            for _, line in triage.SCAFFOLD.values():
                self.assertIn(line.format(iid=iid), text)

            found = _scaffold_findings(path, root)
            self.assertEqual(len(found), 3, found)
            for (section, line), f in zip(triage.SCAFFOLD.values(), found):
                self.assertEqual(f["severity"], "warning")
                self.assertIn(f"`## {section}`", f["message"])
                self.assertIn(line.format(iid=iid), f["message"])

            # A line an editor re-wrapped, before the id and after it, is still the scaffold line.
            path.write_text(text.replace("replace this line with the exact steps",
                                         "replace this\nline with the exact steps")
                            .replace("start from the report in", "start from\nthe report in"),
                            encoding="utf-8")
            self.assertEqual(len(_scaffold_findings(path, root)), 3)

            # Each replaced section drops its own finding, and only its own.
            _replace(path, "Summary")
            left = _scaffold_findings(path, root)
            self.assertEqual([("Summary" in f["message"]) for f in left], [False, False])
            _replace(path, "Steps to Reproduce")
            left = _scaffold_findings(path, root)
            self.assertEqual(len(left), 1)
            self.assertIn("`## Proposed Fix`", left[0]["message"])
            _replace(path, "Proposed Fix")
            self.assertEqual(_scaffold_findings(path, root), [])

            # A scaffold line quoted outside its own section is not the bug's field.
            quoted = triage.SCAFFOLD["fix"][1].format(iid=iid)
            text = path.read_text(encoding="utf-8").replace(
                "## Acceptance Criteria", f"## Actual Behaviour\n\n{quoted}\n\n"
                                          "## Acceptance Criteria")
            path.write_text(text, encoding="utf-8")
            self.assertEqual(_scaffold_findings(path, root), [])

    def test_fixed_transition_names_an_unreplaced_scaffold_field(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            path = _triaged_bug(root)
            bid = path.name.split("-", 1)[0]
            # Tick the criterion, so the scaffold is the only thing holding the move.
            path.write_text(path.read_text(encoding="utf-8").replace("- [ ] **AC1", "- [x] **AC1"),
                            encoding="utf-8")
            # With all three standing, the one refusal names each of them.
            with self.assertRaises(ValueError) as ctx:
                transition.transition(root, bid, "Fixed", dry_run=True)
            for field, (section, _) in triage.SCAFFOLD.items():
                self.assertIn(f"`## {section}` (the bug's {field})", str(ctx.exception))
            _replace(path, "Summary")
            _replace(path, "Steps to Reproduce")

            with self.assertRaises(ValueError) as ctx:
                transition.transition(root, bid, "Fixed")
            said = str(ctx.exception)
            self.assertIn("`## Proposed Fix` (the bug's fix)", said)
            self.assertIn("triage scaffold", said)
            self.assertNotIn("`## Summary`", said)
            self.assertNotIn("`## Steps to Reproduce`", said)
            self.assertEqual(sdlc_md.extract_field(path.read_text(encoding="utf-8"), "Status"),
                             "Open")

            # Verified claims the fix as Fixed does, so it is held the same way; a forced move
            # is not held.
            with self.assertRaises(ValueError) as ctx:
                transition.transition(root, bid, "Verified", dry_run=True)
            self.assertIn("`## Proposed Fix` (the bug's fix)", str(ctx.exception))
            # Closed is delivered too, and is reachable straight from Open.
            with self.assertRaises(ValueError) as ctx:
                transition.transition(root, bid, "Closed", dry_run=True)
            self.assertIn("`## Proposed Fix` (the bug's fix)", str(ctx.exception))
            self.assertEqual(transition.transition(root, bid, "Fixed", dry_run=True,
                                                   force=True)["to"], "Fixed")

            # Closing the bug as not built owes no fix, so it is not held.
            for unbuilt in ("Won't Fix", "Superseded"):
                self.assertIsNone(transition._pre_write_gates(
                    root, bid, unbuilt, "bug", path, path.read_text(encoding="utf-8"),
                    unbuilt, "Open", False, True, None))

            # Positive control: the fix replaced, the same move goes through.
            _replace(path, "Proposed Fix")
            res = transition.transition(root, bid, "Fixed")
            self.assertEqual(res["to"], "Fixed")

    def test_a_v3_issue_id_in_the_scaffold_line_is_read(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            path = _triaged_bug(root, schema=3)
            self.assertRegex(sdlc_md.child_parent(path.read_text(encoding="utf-8")),
                             r"^IS-[0-9A-Z]{8,}$")  # premise: a v3 id, dash and all
            self.assertEqual(len(_scaffold_findings(path, root)), 3)

    def test_an_unimportable_triage_refuses_the_fixed_move_unless_forced(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            path = _triaged_bug(root)
            bid = path.name.split("-", 1)[0]
            with mock.patch.dict(sys.modules, {"triage": None}):
                with self.assertRaises(ValueError) as ctx:
                    transition.transition(root, bid, "Fixed", dry_run=True)
                self.assertIn("triage scaffold lines not checked", str(ctx.exception))
                self.assertEqual(transition.transition(root, bid, "Fixed", dry_run=True,
                                                       force=True)["to"], "Fixed")


if __name__ == "__main__":
    unittest.main()
