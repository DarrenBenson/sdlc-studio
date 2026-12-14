"""A filed bug names its reach and an invariant criterion drawn from its Impact.

A bug fixed at the one path its filer reproduced leaves the rest of the defect's reach broken.
So every writer of a bug file writes a `## Reach` section (each code path and entry point the
defect reaches) and a first criterion labelled `(invariant)` holding the rule over all of them.
A writer with a filer to ask (`artifact.py new`/`batch`, `file_finding.py file`) warns over a
bug missing either and derives it; a writer with none (`triage.py apply`, the review
carry in `critic.py record`, the red-run filer in `gate.py`, the coverage filer in
`command_audit.py`, the lesson filer in `lessons.py`) derives both from its source.

Every writer is driven through its shipped entry point in a throwaway project; nothing reads
this repository's own workspace.
"""
# test-census-subject: .claude/skills/sdlc-studio/scripts/file_finding.py
from __future__ import annotations

import contextlib
import io
import json
import os
import re
import shlex
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

SCRIPTS = Path(__file__).resolve().parent.parent
SKILL = SCRIPTS.parent
sys.path.insert(0, str(SCRIPTS))
import artifact  # noqa: E402
import command_audit  # noqa: E402
import critic  # noqa: E402
import file_finding  # noqa: E402
import gate  # noqa: E402
import lessons  # noqa: E402
import triage  # noqa: E402
from lib import run_state, sdlc_md  # noqa: E402

PLACEHOLDER = re.compile(r"\{\{.*?\}\}")
REACH = ["src/collide.py", "src/floor.py"]
INVARIANT = "No moving body passes through solid geometry on any path"


def _project(d: str) -> Path:
    """A throwaway project: a workspace, the source files a bug can name, a story to carry."""
    root = Path(d)
    (root / "sdlc-studio").mkdir(parents=True)
    (root / "sdlc-studio" / ".config.yaml").write_text(
        "review:\n  require_brief_provenance: false\n", encoding="utf-8")
    for rel in (*REACH, "tests/test_collide.py",
                ".claude/skills/sdlc-studio/reference-scripts.md"):
        (root / rel).parent.mkdir(parents=True, exist_ok=True)
        (root / rel).write_text("x = 1\n", encoding="utf-8")
    stories = root / "sdlc-studio" / "stories"
    stories.mkdir()
    (stories / "US0001-a-unit.md").write_text(
        "# US0001: a unit\n\n> **Status:** Review\n> **Epic:** EP0001\n> **Points:** 3\n"
        "> **Affects:** src/collide.py\n\n## Acceptance Criteria\n\n"
        "- [ ] **AC1** the parser keeps every row\n  - **Verify:** shell true\n",
        encoding="utf-8")
    return root


def _run(module, argv: list[str]) -> tuple[int, str]:
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
        try:
            rc = module.main(argv)
        except SystemExit as exc:
            rc = exc.code
    return rc, buf.getvalue()


def _bugs(root: Path) -> list[Path]:
    return sorted((root / "sdlc-studio" / "bugs").glob("BG*.md"))


def _reach_and_invariant(text: str) -> tuple[list[str], str | None, str | None]:
    """The bug's Reach bullets, its first criterion's label and that criterion's text."""
    m = re.search(r"^## Reach\s*$(.*?)(?=^## )", text, re.M | re.S)
    reach = ([ln[2:].strip() for ln in m.group(1).splitlines() if ln.startswith("- ")]
             if m else [])
    first = next((ln for ln in text.splitlines() if sdlc_md.AC_BULLET_RE.match(ln)), None)
    if first is None:
        return reach, None, None
    label = re.search(r"\*\*(AC\d+[^*]*)\*\*", first).group(1)
    return reach, label, sdlc_md.AC_BULLET_RE.match(first).group(2).strip()


class _Base(unittest.TestCase):
    def setUp(self) -> None:
        env = mock.patch.dict(os.environ, {
            run_state.TRANSCRIPTS_ENV: "/nonexistent-transcripts-for-tests",
            "SDLC_TRIAGE_SESSION": "bug-reach-session"})
        env.start()
        self.addCleanup(env.stop)

    def assert_reach_and_invariant(self, path: Path, writer: str,
                                   reach: list[str] | None = None,
                                   invariant: str | None = None) -> None:
        text = path.read_text(encoding="utf-8")
        got, label, inv = _reach_and_invariant(text)
        self.assertTrue(got, f"{writer}: no `## Reach` section, or an empty one:\n{text}")
        self.assertFalse([p for p in got if PLACEHOLDER.search(p) or not p.strip()],
                         f"{writer}: a placeholder or blank Reach entry: {got}")
        self.assertEqual("AC1 (invariant)", label,
                         f"{writer}: the first criterion is not labelled (invariant):\n{text}")
        self.assertTrue(inv and not PLACEHOLDER.search(inv),
                        f"{writer}: the invariant criterion holds no real text: {inv!r}")
        if reach is not None:
            self.assertEqual([f"`{p}`" if "_" in p else p for p in reach],
                             [p.replace("\\", "") for p in got], writer)
        if invariant is not None:
            self.assertEqual(invariant, inv, writer)


BUG_FLAGS = ["--severity", "Medium", "--summary", "A body falls through the floor tile.",
             "--steps", "1. Drop a crate on the seam.", "--fix", "Close the seam gap.",
             "--affects", "src/collide.py, src/floor.py", "--points", "3"]
REACH_FLAGS = ["--reach", REACH[0], "--reach", REACH[1], "--invariant", INVARIANT]


class BugReachFilingTests(_Base):
    def test_a_filed_bug_carries_its_reach_and_invariant_criterion(self) -> None:
        """AC1. The template carries both, and each filing input writes both: the filer by flags
        and by fields file, `artifact.py new` on the lean and the full template. An authored
        criterion numbers after the invariant. MUTANT: drop `reach_section` from either render;
        MUTANT: number the authored criteria from 1."""
        tmpl = (SKILL / "templates" / "core" / "bug.md").read_text(encoding="utf-8")
        self.assertRegex(tmpl, r"(?m)^## Reach$")
        self.assertRegex(tmpl, r"(?m)^- \[ \] \*\*AC1 \(invariant\)\*\* ")
        with tempfile.TemporaryDirectory() as d:
            root = _project(d)
            rc, out = _run(file_finding, ["file", "--type", "bug", "--title", "flags filed",
                                          *BUG_FLAGS, *REACH_FLAGS, "--ac", "crates stay put",
                                          "--root", str(root)])
            self.assertEqual(0, rc, out)
            doc = root / "finding.json"
            doc.write_text(json.dumps({
                "type": "bug", "title": "document filed", "severity": "High",
                "summary": "A body falls through the wall tile.", "steps": "1. Push.",
                "fix": "Close it.", "affects": "src/floor.py", "points": 2,
                "reach": REACH, "invariant": INVARIANT}), encoding="utf-8")
            rc, out = _run(file_finding, ["file", "--fields-file", str(doc), "--root", str(root)])
            self.assertEqual(0, rc, out)
            for template in ("minimal", "full"):
                rc, out = _run(artifact, ["new", "--type", "bug", "--title", f"new {template}",
                                          *BUG_FLAGS, *REACH_FLAGS, "--template", template,
                                          "--root", str(root)])
                self.assertEqual(0, rc, out)
            bugs = _bugs(root)
            self.assertEqual(4, len(bugs))
            for path in bugs:
                self.assert_reach_and_invariant(path, path.name, REACH, INVARIANT)
            flags_bug = next(p for p in bugs if "flags-filed" in p.name).read_text("utf-8")
            self.assertIn("- [ ] **AC2** crates stay put", flags_bug)

    def test_shipped_bug_filing_examples_are_accepted(self) -> None:
        """AC3. Every bug-filing command the shipped docs teach runs as written (its `...`
        filled with words, its paths made real) and is accepted with no derive warning, so it
        names both fields itself. MUTANT: drop `--reach` or `--invariant` from any one example -
        the tool warns that it derived the field."""
        examples = []
        for rel in ("templates/agent-instructions.md", "help/bug.md", "SKILL.md"):
            text = (SKILL / rel).read_text(encoding="utf-8")
            joined = re.sub(r"\\\n\s*", " ", text)            # shell continuations
            joined = re.sub(r'"\.\.\."\n\s*', '"..." ', joined)  # a wrapped inline example
            for m in re.finditer(r"(?:python3 <skill>/)?(scripts/(?:artifact|file_finding)\.py "
                                 r"(?:new|file) --type bug[^`\n#]*)", joined):
                examples.append((rel, m.group(1).strip()))
        self.assertEqual({"templates/agent-instructions.md", "help/bug.md", "SKILL.md"},
                         {rel for rel, _ in examples}, examples)
        self.assertGreaterEqual(len(examples), 5, examples)
        for n, (rel, cmd) in enumerate(examples):
            with self.subTest(rel=rel, cmd=cmd), tempfile.TemporaryDirectory() as d:
                root = _project(d)
                argv = shlex.split(cmd.replace('"..."', f'"words for example {n}"')
                                   .replace('"1. ..."', '"1. a step"'))
                for tok in argv:
                    for path in re.findall(r"[\w/]+\.py\b", tok):
                        if not path.startswith("scripts/"):
                            (root / path).parent.mkdir(parents=True, exist_ok=True)
                            (root / path).write_text("x = 1\n", encoding="utf-8")
                module = artifact if "artifact.py" in argv[0] else file_finding
                rc, out = _run(module, [*argv[1:], "--root", str(root)])
                self.assertEqual(0, rc, f"{rel} teaches a command the tool refuses:\n{out}")
                self.assertNotRegex(out, r"warning: .*bug missing",
                                    f"{rel} teaches a command that leaves a field to derive")
                self.assert_reach_and_invariant(_bugs(root)[0], f"{rel}: {cmd}")


class EveryBugWriterTests(_Base):
    #: Unrelated titles, so the filer's duplicate check never reads one filing as another's twin.
    TITLES = iter(("quokka ladder", "violin ferry", "marble orchard", "tundra lantern",
                   "copper heron", "saffron kettle", "granite piano", "willow comet"))

    def _derived_without(self, root: Path, module, argv: list[str], writer: str) -> None:
        """The writer driven twice more, once without `--reach` and once without `--invariant`:
        each writes a bug whose missing field is derived real text, and warns naming it."""
        for drop, field in (("--reach", "reach"), ("--invariant", "invariant")):
            kept, skip = [], False
            for tok in argv:
                if skip:
                    skip = False
                elif tok == drop:
                    skip = True
                else:
                    kept.append(tok)
            kept[kept.index("--title") + 1] = next(self.TITLES)
            before = set(_bugs(root))
            rc, out = _run(module, kept)
            self.assertEqual(0, rc, f"{writer} without {field}:\n{out}")
            self.assertRegex(out, rf"warning: .*bug missing {field}\b",
                             f"{writer}: no warning naming `{field}`")
            self.assertIn(f"confirm the derived {field} before the bug is built", out,
                          f"{writer}: the warning does not tell the filer to confirm `{field}`")
            made = [b for b in _bugs(root) if b not in before]
            self.assertEqual(1, len(made), f"{writer} without {field}:\n{out}")
            self.assert_reach_and_invariant(made[0], f"{writer} without {field}")

    def test_no_writer_produces_a_bug_without_reach_and_invariant(self) -> None:
        """AC2. Every writer of a bug file in the skill, each through its shipped entry point,
        with the reach and invariant supplied and without. Supplied, each is written as given;
        omitted, the filer-driven writers warn naming the field and every writer derives it,
        never a placeholder. MUTANT: skip `derive_reach` in `artifact.new` (no Reach is
        written); MUTANT: drop the filer's warning."""
        with tempfile.TemporaryDirectory() as d:
            root = _project(d)
            r = str(root)
            supplied: set[Path] = set()

            def ok(module, argv, writer):
                before = set(_bugs(root))
                rc, out = _run(module, argv)
                self.assertEqual(0, rc, f"{writer}:\n{out}")
                self.assertNotIn("warning: ", out.replace("warning: possible duplicate", ""),
                                 f"{writer} warned over a bug that named both")
                supplied.update(b for b in _bugs(root) if b not in before)

            # 1-2. `file_finding.py file --type bug`, by flags and by fields file.
            ff_argv = ["file", "--type", "bug", "--title", "filer by flags", *BUG_FLAGS,
                       *REACH_FLAGS, "--root", r]
            ok(file_finding, ff_argv, "file_finding.py file (flags)")
            self._derived_without(root, file_finding, ff_argv, "file_finding.py file (flags)")
            doc = {"type": "bug", "title": "filer by document", "severity": "High",
                   "summary": "A body falls through the wall tile.", "steps": "1. Push.",
                   "fix": "Close it.", "affects": "src/floor.py", "points": 2}
            (root / "f.json").write_text(json.dumps({**doc, "reach": REACH,
                                                     "invariant": INVARIANT}), encoding="utf-8")
            ok(file_finding, ["file", "--fields-file", str(root / "f.json"), "--root", r],
               "file_finding.py file (fields file)")
            for field in ("reach", "invariant"):
                partial = {**doc, "reach": REACH, "invariant": INVARIANT,
                           "title": next(self.TITLES)}
                del partial[field]
                (root / "f.json").write_text(json.dumps(partial), encoding="utf-8")
                before = set(_bugs(root))
                rc, out = _run(file_finding, ["file", "--fields-file", str(root / "f.json"),
                                              "--root", r])
                self.assertEqual(0, rc, out)
                self.assertRegex(out, rf"warning: .*bug missing {field}\b")
                made = [b for b in _bugs(root) if b not in before]
                self.assert_reach_and_invariant(made[0], f"fields file without {field}")
            (root / "f.json").write_text(json.dumps({**doc, "reach": 7}), encoding="utf-8")
            before = set(_bugs(root))
            rc, out = _run(file_finding, ["file", "--fields-file", str(root / "f.json"),
                                          "--root", r])
            self.assertNotEqual(0, rc, "a malformed reach was coerced, not refused")
            self.assertIn("reach", out)
            self.assertEqual(before, set(_bugs(root)))
            # 3. `artifact.py new --type bug`.
            new_argv = ["new", "--type", "bug", "--title", "creator new", *BUG_FLAGS,
                        *REACH_FLAGS, "--root", r]
            ok(artifact, new_argv, "artifact.py new")
            self._derived_without(root, artifact, new_argv, "artifact.py new")
            # 4. `artifact.py batch --type bug`.
            item = {"title": "creator batch", "severity": "Medium", "summary": "s s s s",
                    "steps": "1. x", "fix": "y", "affects": "src/collide.py", "points": 1}
            (root / "b.json").write_text(json.dumps([{**item, "reach": REACH,
                                                      "invariant": INVARIANT}]), encoding="utf-8")
            ok(artifact, ["batch", "--type", "bug", "--spec", str(root / "b.json"), "--root", r],
               "artifact.py batch")
            for missing in ("reach", "invariant"):
                spec = {**item, "reach": REACH, "invariant": INVARIANT,
                        "title": next(self.TITLES)}
                del spec[missing]
                (root / "b.json").write_text(json.dumps([spec]), encoding="utf-8")
                before = set(_bugs(root))
                rc, out = _run(artifact, ["batch", "--type", "bug", "--spec",
                                          str(root / "b.json"), "--root", r])
                self.assertEqual(0, rc, out)
                self.assertRegex(out, rf"warning: item 1 .*bug missing {missing}\b")
                made = [b for b in _bugs(root) if b not in before]
                self.assert_reach_and_invariant(made[0], f"batch without {missing}")
            self.assertEqual(4, len(supplied))
            for path in supplied:
                self.assert_reach_and_invariant(path, path.name, REACH, INVARIANT)
            asked = set(_bugs(root))
            # 5. `triage.py apply`: an Issue decomposed into two bugs (triage refuses one with no
            # Affects, so each reach is that bug's own footprint).
            rc, out = _run(artifact, ["new", "--type", "issue", "--title", "crates vanish",
                                      "--summary", "Crates fall through the floor on load.",
                                      "--root", r])
            self.assertEqual(0, rc, out)
            iid = re.search(r"IS-?\d+", out).group(0)
            rc, out = _run(triage, ["apply", "--issue", iid, "--skip-personas", "--root", r,
                                    "--bug", "seam gap|2|High|src/floor.py",
                                    "--bug", "load order|1|Low|src/collide.py, src/floor.py"])
            self.assertEqual(0, rc, out)
            triaged = [p for p in _bugs(root) if p not in asked]
            self.assertEqual(2, len(triaged), out)
            for path in triaged:
                self.assert_reach_and_invariant(path, f"triage.py apply ({path.name})")
            seam = next(p for p in triaged if "seam" in p.name)
            self.assertEqual(["src/floor.py"], _reach_and_invariant(seam.read_text("utf-8"))[0])
            self.assertIn(iid, _reach_and_invariant(seam.read_text("utf-8"))[2])
            seen = set(_bugs(root))
            # 6. `critic.py record`: a REJECT at the review cap carries the unit to a bug.
            run_state.open_run(root, batch=["US0001", "US0002"], goal="g")
            for issues in ("[new] the parser drops a row", "[new] it still drops the last row"):
                rc, out = _run(critic, ["record", "--unit", "US0001", "--verdict", "REJECT",
                                        "--reviewer", "rev-a", "--author", "builder",
                                        "--issues", issues, "--root", r])
                self.assertEqual(0, rc, out)
            carried = [p for p in _bugs(root) if p not in seen]
            self.assertEqual(1, len(carried), out)
            self.assert_reach_and_invariant(carried[0], "critic.py record (carry)",
                                            reach=["src/collide.py"])
            seen = set(_bugs(root))
            # 7. `gate.py`'s red-run filer, 8. `command_audit.py --file`, 9. `lessons.py`'s
            # accepted proposal: library writers with no filer, so both are derived.
            gate._file_regression(r, [], "4242", ["tests/test_collide.py::test_x"],
                                  ["tests/test_collide.py::test_x"])
            with mock.patch.object(command_audit, "coverage_findings", return_value=[
                    {"token": "artifact.py frob", "severity": "medium",
                     "detail": "The frob verb is undocumented"}]):
                command_audit.file_coverage_findings(r)
            prop = {"type": "bug", "id": "LC-999", "lesson_title": "a lesson", "count": 2,
                    "title": "Lesson LC-999 repeated", "evidence": "Seen twice in the run.",
                    "units": ["US0001"]}
            file_finding.file_finding(r, "bug", prop["title"], lessons._proposal_fields(
                prop, "src/collide.py", None, 2))
            library = [p for p in _bugs(root) if p not in seen]
            self.assertEqual(3, len(library), [p.name for p in library])
            for path in library:
                self.assert_reach_and_invariant(path, f"library writer ({path.name})")



class DeriveReachTests(unittest.TestCase):
    def test_each_source_of_a_derived_reach_and_invariant_in_order(self) -> None:
        """`derive_reach` takes the reach from the declared Affects, else the title, and the
        invariant from the impact, else the summary's first sentence, else the title; a
        supplied value wins over every source."""
        d = file_finding.derive_reach
        self.assertEqual(["src/a.py"], d("t", {"affects": "src/a.py"})["reach"])
        self.assertEqual(["the title"], d("the title", {})["reach"])
        self.assertEqual(["given.py"], d("t", {"reach": ["given.py"], "affects": "a.py"})["reach"])
        rule = lambda f: d("the title", f)["invariant"]  # noqa: E731
        self.assertTrue(rule({"impact": "Users lose rows.", "summary": "S one."})
                        .endswith("Users lose rows."))
        self.assertTrue(rule({"summary": "Rows vanish. Then more."}).endswith("Rows vanish."))
        self.assertTrue(rule({}).endswith(": the title"))
        self.assertEqual("as given", d("t", {"invariant": "as given"})["invariant"])


if __name__ == "__main__":
    unittest.main()
