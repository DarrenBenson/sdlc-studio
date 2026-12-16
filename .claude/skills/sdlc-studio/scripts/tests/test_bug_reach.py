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
# test-selection: reaches .claude/skills/sdlc-studio/templates/core/bug.md
# test-selection: reaches .claude/skills/sdlc-studio/help/bug.md
# test-selection: reaches .claude/skills/sdlc-studio/SKILL.md
# test-selection: reaches .claude/skills/sdlc-studio/templates/agent-instructions.md
from __future__ import annotations

import contextlib
import datetime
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
import validate  # noqa: E402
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
        self.assertEqual([], validate.bug_reach_gaps(text), f"{writer}: validate flags it")
        self.assertTrue(validate.written_under_reach_rule(text),
                        f"{writer}: the bug does not carry the reach rule's marker")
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
             "--affects", "src/collide.py, src/floor.py", "--points", "3",
             # Each filing names its origin, so the only warnings left are the reach's own.
             "--origin", "gap", "--origin-source", "US0001"]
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
                # The invariant is run as written: an example teaching `--invariant "..."`
                # teaches a value validate reports as empty, so it is refused, not filled in.
                self.assertNotRegex(cmd, r'--invariant "[^"]*\.\.\.', f"{rel} teaches a "
                                    "placeholder invariant")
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
                   "fix": "Close it.", "affects": "src/floor.py", "points": 2,
                   "origin": "gap (US0001)"}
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
                    "steps": "1. x", "fix": "y", "affects": "src/collide.py", "points": 1,
                    "origin": "gap (US0001)"}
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
            # The carry's own invariant, not one `derive_reach` stood in for it.
            self.assertRegex(_reach_and_invariant(carried[0].read_text("utf-8"))[2],
                             r"^Every finding the round \d+ REJECT of US0001 raised is closed "
                             r"on every path listed under Reach")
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
            # The lesson filer's Affects names src/collide.py without its test, so the filer
            # notes the understated footprint; captured and asserted, never printed (BG2014).
            err = io.StringIO()
            with contextlib.redirect_stderr(err):
                file_finding.file_finding(r, "bug", prop["title"], lessons._proposal_fields(
                    prop, "src/collide.py", None, 2))
            self.assertIn("the footprint was understated", err.getvalue())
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

    def test_a_title_with_no_real_text_is_never_quoted(self) -> None:
        """Each candidate passes the real-text test or is skipped: a title's `{{...}}` slots are
        removed, punctuation alone is passed over, and with no real text left a filing command
        (`strict`) is refused naming the field while any other writer stands in a fixed
        sentence. MUTANT: quote the raw title; MUTANT: drop the `real_text` check."""
        d = file_finding.derive_reach
        self.assertEqual(["parser"], d("{{x}} parser", {})["reach"])
        self.assertTrue(d("{{x}} parser", {"summary": "-"})["invariant"].endswith(": parser"))
        for title in ("{{x}}", "-", "..."):
            got = d(title, {"summary": "-"})
            self.assertEqual([file_finding.DERIVED_REACH_FALLBACK], got["reach"], title)
            self.assertTrue(got["invariant"].endswith(f": {file_finding.DERIVED_RULE_FALLBACK}"))
            doc = (file_finding.reach_section(got) + "## Acceptance Criteria\n\n"
                   + file_finding.invariant_row(got) + "\n")
            self.assertEqual([], validate.bug_reach_gaps(doc), title)
        for field, fields in (("reach", {"summary": "Rows vanish."}),
                              ("invariant", {"summary": "-", "reach": ["a.py"]})):
            with self.assertRaisesRegex(ValueError, f"`{field}` cannot be derived"):
                d("{{x}}", fields, strict=True)
        self.assertEqual(["a.py"], d("{{x}}", {"affects": "a.py", "summary": "S."},
                                     strict=True)["reach"])

    def test_triage_never_quotes_an_unfilled_title(self) -> None:
        """Triage has no filer to ask: an Issue with no Report or Observed text quotes the bug's
        title without its slots, else a fixed sentence, and validate accepts what it writes."""
        for title, tail in (("{{x}} crates vanish", "crates vanish"),
                            ("{{x}}", file_finding.DERIVED_RULE_FALLBACK)):
            got = triage.bug_reach("IS0001", "", title, None)
            self.assertTrue(got["invariant"].endswith(f": {tail}"), got)
            self.assertEqual([f"The entry point IS0001 reports: {tail}"], got["reach"])
            doc = (file_finding.reach_section(got) + "## Acceptance Criteria\n\n"
                   + file_finding.invariant_row(got) + "\n")
            self.assertEqual([], validate.bug_reach_gaps(doc), title)


class RealTextTests(_Base):
    """One real-text test, validate's own, decides a reach entry and an invariant for every
    writer: a supplied value that fails it is refused naming the field before any id is
    reserved, and a derived one never fails it."""

    def _judgement(self, root: Path) -> None:
        (root / "sdlc-studio" / ".config.yaml").write_text(
            "review:\n  require_brief_provenance: false\nsprint:\n  breakdown: judgement\n",
            encoding="utf-8")

    def _refused(self, root: Path, module, argv: list[str], field: str, why: str) -> None:
        before = set(_bugs(root))
        rc, out = _run(module, [*argv, "--root", str(root)])
        self.assertNotEqual(0, rc, f"{why}: accepted\n{out}")
        self.assertIn(f"`{field}`", out, why)
        self.assertEqual(before, set(_bugs(root)), f"{why}: a bug was written")
        self.assertFalse((root / "sdlc-studio" / "bugs" / "_index.md").exists()
                         and "BG0001" in (root / "sdlc-studio" / "bugs" / "_index.md")
                         .read_text("utf-8"), f"{why}: an id was reserved")

    def test_a_supplied_value_that_is_not_real_text_is_refused(self) -> None:
        """`{{...}}`, a bare list marker, and dots or punctuation alone, supplied as the reach or
        the invariant through flags, a fields file, `artifact.py new` and `batch`. MUTANT: drop
        the refusal in `missing_reach`; MUTANT: test only the placeholder."""
        with tempfile.TemporaryDirectory() as d:
            root = _project(d)
            for field, value in (("reach", "{{path}}"), ("reach", "-"), ("reach", "- "),
                                 ("invariant", "{{rule}}"), ("invariant", "...")):
                why = f"{field}={value!r}"
                given = {"reach": REACH, "invariant": INVARIANT, field: value}
                flags = [*[a for p in ([given["reach"]] if isinstance(given["reach"], str)
                                       else given["reach"]) for a in ("--reach", p)],
                         "--invariant", given["invariant"]]
                self._refused(root, file_finding, ["file", "--type", "bug", "--title",
                                                   "quokka ladder", *BUG_FLAGS, *flags],
                              field, f"file_finding flags {why}")
                self._refused(root, artifact, ["new", "--type", "bug", "--title",
                                               "violin ferry", *BUG_FLAGS, *flags],
                              field, f"artifact new {why}")
                doc = {"type": "bug", "title": "marble orchard", "severity": "High",
                       "summary": "A body falls.", "steps": "1. Push.", "fix": "Close it.",
                       "affects": "src/floor.py", "points": 2, **given}
                (root / "f.json").write_text(json.dumps(doc), encoding="utf-8")
                self._refused(root, file_finding, ["file", "--fields-file", str(root / "f.json")],
                              field, f"fields file {why}")
                del doc["type"]
                (root / "b.json").write_text(json.dumps([doc]), encoding="utf-8")
                self._refused(root, artifact, ["batch", "--type", "bug", "--spec",
                                               str(root / "b.json")], field, f"batch {why}")

    def test_a_filer_command_with_nothing_real_to_derive_from_is_refused(self) -> None:
        """No Affects, no reach, a title that is a slot and a summary of punctuation: each filing
        command refuses naming the field rather than quoting the slot."""
        with tempfile.TemporaryDirectory() as d:
            root = _project(d)
            self._judgement(root)
            flags = ["--severity", "Medium", "--summary", "-", "--steps", "1. Drop it.",
                     "--fix", "Close it.", "--points", "1"]
            self._refused(root, file_finding, ["file", "--type", "bug", "--title", "{{x}}",
                                               *flags], "reach", "file_finding file")
            self._refused(root, artifact, ["new", "--type", "bug", "--title", "{{x}}", *flags],
                          "reach", "artifact new")
            (root / "b.json").write_text(json.dumps([{
                "title": "{{x}}", "severity": "Medium", "summary": "-", "steps": "1. x",
                "fix": "y", "points": 1, "reach": ["src/floor.py"]}]), encoding="utf-8")
            self._refused(root, artifact, ["batch", "--type", "bug", "--spec",
                                           str(root / "b.json")], "invariant", "batch")

    def test_a_writer_with_no_filer_stands_in_a_fixed_sentence(self) -> None:
        """The library writers (the carry, the red-run, coverage and lesson filers) and
        `artifact.new` called directly: a title with no real text derives the fixed sentences,
        and validate's `bug_reach_gaps` passes the written bug."""
        with tempfile.TemporaryDirectory() as d:
            root = _project(d)
            self._judgement(root)
            fields = {"severity": "Medium", "summary": "-", "steps": "1. x", "fix": "y",
                      "points": "1"}
            # No Affects under `breakdown: judgement`: each writer warns the bug is ungroomed;
            # captured and asserted, never printed (BG2014).
            err = io.StringIO()
            with contextlib.redirect_stderr(err):
                res = file_finding.file_finding(str(root), "bug", "{{x}}", dict(fields))
                artifact.new(str(root), "bug", "-", dict(fields))
            self.assertEqual(2, err.getvalue().count("this bug is ungroomed (no Affects)"),
                             err.getvalue())
            for path in _bugs(root):
                text = path.read_text(encoding="utf-8")
                self.assertEqual([], validate.bug_reach_gaps(text), f"{path.name}:\n{text}")
                self.assertIn(file_finding.DERIVED_REACH_FALLBACK, text, path.name)
            self.assertEqual(2, len(_bugs(root)), res)

    def test_the_carry_with_no_affects_names_the_unit_as_its_reach(self) -> None:
        """The carry's own reach when its unit declares no Affects: the unit as delivered for
        review, not a title `derive_reach` would stand in. MUTANT: rename the carry's `reach`
        key."""
        with tempfile.TemporaryDirectory() as d:
            root = _project(d)
            self._judgement(root)
            story = root / "sdlc-studio" / "stories" / "US0001-a-unit.md"
            story.write_text(story.read_text("utf-8").replace(
                "> **Affects:** src/collide.py\n", ""), encoding="utf-8")
            run_state.open_run(root, batch=["US0001"], goal="g")
            for issues in ("[new] the parser drops a row", "[new] it still drops the last row"):
                rc, out = _run(critic, ["record", "--unit", "US0001", "--verdict", "REJECT",
                                        "--reviewer", "rev-a", "--author", "builder",
                                        "--issues", issues, "--root", str(root)])
                self.assertEqual(0, rc, out)
            self.assertEqual(1, len(_bugs(root)), out)
            self.assert_reach_and_invariant(_bugs(root)[0], "carry with no Affects",
                                            reach=["US0001, as delivered for review"])


#: A complete bug as the writer before the reach rule filed it: no `## Reach`, no `(invariant)`
#: criterion and no `Origin`, created on the day the project upgraded.
OLD_SHAPE = ("# {bid}: A body falls through the floor tile\n\n> **Status:** Open\n"
             "> **Severity:** Medium\n> **Points:** 3\n> **Affects:** src/collide.py\n"
             "> **Created:** {today}\n> **Created-by:** sdlc-studio file\n\n"
             "## Summary\n\nA body falls through the floor tile, see src/collide.py:1.\n\n"
             "## Steps to Reproduce\n\n1. Drop a crate on the seam.\n\n"
             "## Proposed Fix\n\nClose the seam gap.\n\n## Acceptance Criteria\n\n"
             "- [ ] **AC1** a crate dropped on the seam comes to rest on the tile\n"
             "  - **Verify:** pytest tests/test_collide.py\n")
#: The same bug from the rule's writer: a Reach, an invariant first criterion and an origin.
NEW_SHAPE = OLD_SHAPE.replace(
    "> **Created-by:**", "> **Origin:** gap (US0001)\n> **Created-by:**").replace(
    "## Steps to Reproduce", "## Reach\n\n- src/collide.py\n- src/floor.py\n\n"
    "## Steps to Reproduce").replace(
    "- [ ] **AC1** a crate", f"- [ ] **AC1 (invariant)** {INVARIANT}\n- [ ] **AC2** a crate")
REACH_RULES = {"bug-reach", "bug-invariant", "bug-origin"}


class ReachRuleScopeTests(unittest.TestCase):
    """Which bugs the reach rule judges: those in the shape its writers produce, never by
    Created date, and none at or before the project's `conformance.adopt_after` cutoff."""

    def _root(self, d: str, bugs: dict[str, str], adopt_after: str | None = None) -> Path:
        root = _project(d)
        if adopt_after is not None:
            cfg = root / "sdlc-studio" / ".config.yaml"
            cfg.write_text(cfg.read_text("utf-8")
                           + f"conformance:\n  adopt_after: {adopt_after}\n", encoding="utf-8")
        folder = root / "sdlc-studio" / "bugs"
        folder.mkdir()
        for bid, text in bugs.items():
            (folder / f"{bid}-floor.md").write_text(
                text.format(bid=bid, today=datetime.date.today().isoformat()), encoding="utf-8")
        return root

    def _hits(self, root: Path) -> dict[str, list[str]]:
        rc, out = _run(validate, ["check", "--root", str(root), "--type", "bug",
                                  "--format", "json"])
        hits: dict[str, list[str]] = {}
        for v in json.loads(out)["violations"]:
            if v["rule"] in REACH_RULES:
                hits.setdefault(Path(v["file"]).name.split("-")[0], []).append(v["rule"])
        return {k: sorted(v) for k, v in hits.items()}

    def test_an_old_shape_bug_created_today_validates_clean(self) -> None:
        """AC1, AC3. The earlier writer's complete bug, created today, draws no reach,
        invariant or origin error, and the gate's validate lane passes over it; the new
        writer's bug beside it is judged. MUTANT: judge every bug (`return True`)."""
        with tempfile.TemporaryDirectory() as d:
            root = self._root(d, {"BG0001": OLD_SHAPE, "BG0002": NEW_SHAPE})
            self.assertEqual({}, self._hits(root))
            self.assertFalse(validate.written_under_reach_rule(
                OLD_SHAPE.format(bid="BG0001", today=datetime.date.today().isoformat())))
            self.assertIn("0 validation error(s)", gate._validate(str(root))["detail"])

    def test_a_new_writer_bug_missing_its_invariant_is_reported(self) -> None:
        """AC1. A bug carrying the Reach heading but whose first criterion lost its label is
        still judged, and so is one that kept its invariant but lost its Reach, so each half
        of the marker is enough. MUTANT: drop either half of `written_under_reach_rule`."""
        no_invariant = NEW_SHAPE.replace("**AC1 (invariant)**", "**AC1**")
        no_reach = NEW_SHAPE.replace("## Reach\n\n- src/collide.py\n- src/floor.py\n\n", "")
        no_origin = NEW_SHAPE.replace("> **Origin:** gap (US0001)\n", "")
        with tempfile.TemporaryDirectory() as d:
            root = self._root(d, {"BG0003": no_invariant, "BG0004": no_reach,
                                  "BG0005": no_origin})
            self.assertEqual({"BG0003": ["bug-invariant"], "BG0004": ["bug-reach"],
                              "BG0005": ["bug-origin"]}, self._hits(root))

    def test_a_bug_at_or_before_adopt_after_is_exempt_even_in_the_new_shape(self) -> None:
        """AC1, AC3, AC4. `conformance.adopt_after` exempts a bug at or before it through
        `cutoff_exempts`, even a new-shape bug that is malformed, and judges the one after it.
        MUTANT: ignore the cutoff; MUTANT: exempt only before it (`<`)."""
        broken = NEW_SHAPE.replace("**AC1 (invariant)**", "**AC1**").replace(
            "> **Origin:** gap (US0001)\n", "")
        with tempfile.TemporaryDirectory() as d:
            bugs = {"BG0006": broken, "BG0007": broken, "BG0008": broken}
            root = self._root(d, bugs)
            self.assertEqual(["BG0006", "BG0007", "BG0008"], sorted(self._hits(root)))
            root = self._root(tempfile.mkdtemp(dir=d), bugs, adopt_after="BG0007")
            self.assertEqual({"BG0008": ["bug-invariant", "bug-origin"]}, self._hits(root))
            self.assertIn("2 validation error(s)", gate._validate(str(root))["detail"])

    def test_the_rule_reads_no_created_date(self) -> None:
        """AC2. A new-shape bug dated long before the rule is judged, and an old-shape one
        dated after it is not: the Created date decides nothing."""
        broken = NEW_SHAPE.replace("**AC1 (invariant)**", "**AC1**")
        with tempfile.TemporaryDirectory() as d:
            root = self._root(d, {
                "BG0009": broken.replace("{today}", "2020-01-01"),
                "BG0010": OLD_SHAPE.replace("{today}", "2099-01-01")})
            self.assertEqual({"BG0009": ["bug-invariant"]}, self._hits(root))
        self.assertFalse(hasattr(validate, "BUG_REACH_RULE_START"))
        # With no project to read a cutoff from, the marker alone decides.
        self.assertTrue(validate._under_reach_rule(NEW_SHAPE))
        self.assertFalse(validate._under_reach_rule(OLD_SHAPE))


class ReadPagesSelectionTests(unittest.TestCase):
    """A change to a page this module reads selects it at commit time (BG1987)."""

    def test_each_page_read_selects_this_module(self):
        scripts = Path(__file__).resolve().parents[1]
        root = scripts.parents[3]
        with mock.patch.object(sys, "path", [str(scripts)] + sys.path):
            import gate
        mine = Path(__file__).resolve().relative_to(root).as_posix()
        for page in (
            "help/bug.md",
            "SKILL.md",
            "templates/agent-instructions.md",
            "templates/core/bug.md",
        ):
            with self.subTest(page=page):
                r = gate.select_tests(str(root), [".claude/skills/sdlc-studio/" + page])
                self.assertIn(mine, r["selectors"])


def _pinned_refusal(root: Path, module, argv: list[str], field: str, why: str) -> None:
    """`argv` exits non-zero naming `field`, and writes no bug and reserves no id."""
    index = root / "sdlc-studio" / "bugs" / "_index.md"
    before = (set(_bugs(root)), index.read_text("utf-8") if index.exists() else None)
    rc, out = _run(module, [*argv, "--root", str(root)])
    assert rc != 0, f"{why}: accepted\n{out}"
    assert f"`{field}`" in out, f"{why}: the refusal names no `{field}`\n{out}"
    assert before[0] == set(_bugs(root)), f"{why}: a bug was written"
    assert before[1] == (index.read_text("utf-8") if index.exists() else None), \
        f"{why}: the index changed, so an id was reserved"


def test_reach_and_invariant_writers_are_pinned() -> None:
    """BG2011. The six edges US1446's full-tier review left unpinned, each held here.

    1. A Reach path cannot forge a metadata line at any of the three renderers (`reach_section`,
       the minimal and the full template). MUTANT: write the path without `_prose_safe`.
    2. Triage's invariant quotes the Issue's Report before its Observed text, and its reach the
       Observed text before the Report. MUTANT: swap either order.
    3. An empty or blank reach or invariant typed to `file_finding.py file` (flags or fields
       file) is refused naming the field. MUTANT: treat `""` as absent in `missing_reach`.
    4. `artifact.py new` refuses the same empty values rather than reading them as absent and
       deriving, as do its fields file and `batch`, so every filer agrees; an absent one is still
       derived with the warning by both. MUTANT: drop the empty value in `cmd_new`.
    5. Triage passes over a Report, an Observed text or a title of punctuation alone, through
       `real_text`, to the next source and at last to the fixed sentence. MUTANT: quote the
       first non-empty candidate unchecked."""
    env = {run_state.TRANSCRIPTS_ENV: "/nonexistent-transcripts-for-tests",
           "SDLC_TRIAGE_SESSION": "bug-reach-session"}
    with mock.patch.dict(os.environ, env), tempfile.TemporaryDirectory() as d:
        root = _project(d)
        # 1. A forged `**Waived:**` declaration inside a Reach path stays literal text.
        forged = "src/collide.py · **Waived:** yes"
        for module, argv in (
                (file_finding, ["file", "--type", "bug", "--title", "forged reach filed"]),
                (artifact, ["new", "--type", "bug", "--title", "forged reach minimal",
                            "--template", "minimal"]),
                (artifact, ["new", "--type", "bug", "--title", "forged reach full",
                            "--template", "full"])):
            before = set(_bugs(root))
            rc, out = _run(module, [*argv, *BUG_FLAGS, "--reach", forged,
                                    "--invariant", INVARIANT, "--root", str(root)])
            assert rc == 0, out
            (path,) = set(_bugs(root)) - before
            text = path.read_text(encoding="utf-8")
            assert sdlc_md.extract_field(text, "Waived") is None, f"{argv[3]} forged:\n{text}"
            assert "\\*\\*Waived:\\*\\* yes" in text, f"{argv[3]}: path not kept:\n{text}"

        # 3 and 4. An empty or blank reach or invariant is refused by every filer alike.
        for field, value in (("reach", ""), ("reach", "   "), ("invariant", ""),
                             ("invariant", "   ")):
            why = f"{field}={value!r}"
            given = {"reach": REACH, "invariant": INVARIANT, field: value}
            reach = [given["reach"]] if isinstance(given["reach"], str) else given["reach"]
            flags = [*[a for p in reach for a in ("--reach", p)],
                     "--invariant", given["invariant"]]
            _pinned_refusal(root, file_finding, ["file", "--type", "bug", "--title",
                                                 "quokka ladder", *BUG_FLAGS, *flags],
                            field, f"file_finding flags {why}")
            _pinned_refusal(root, artifact, ["new", "--type", "bug", "--title", "violin ferry",
                                             *BUG_FLAGS, *flags], field, f"artifact new {why}")
            doc = {"type": "bug", "title": "marble orchard", "severity": "High",
                   "summary": "A body falls.", "steps": "1. Push.", "fix": "Close it.",
                   "affects": "src/floor.py", "points": 2, **given}
            (root / "f.json").write_text(json.dumps(doc), encoding="utf-8")
            _pinned_refusal(root, file_finding, ["file", "--fields-file", str(root / "f.json")],
                            field, f"file_finding fields file {why}")
            del doc["type"]
            (root / "n.json").write_text(json.dumps(doc), encoding="utf-8")
            _pinned_refusal(root, artifact, ["new", "--type", "bug", "--fields-file",
                                             str(root / "n.json")],
                            field, f"artifact new fields file {why}")
            (root / "b.json").write_text(json.dumps([doc]), encoding="utf-8")
            _pinned_refusal(root, artifact, ["batch", "--type", "bug", "--spec",
                                             str(root / "b.json")], field, f"batch {why}")
        # ... while an absent invariant is derived, with the warning, by both filer commands.
        for module, verb in ((file_finding, "file"), (artifact, "new")):
            before = set(_bugs(root))
            rc, out = _run(module, [verb, "--type", "bug", "--title", f"absent rule {verb}",
                                    *BUG_FLAGS, "--reach", REACH[0], "--root", str(root)])
            assert rc == 0, out
            assert "bug missing invariant, derived" in out, f"{verb}: no warning\n{out}"
            (path,) = set(_bugs(root)) - before
            assert validate.bug_reach_gaps(path.read_text(encoding="utf-8")) == [], verb

    # 2. Triage's sources, in order, each read from the Issue's own sections.
    def issue(report: str, observed: str) -> str:
        return f"# IS0001: t\n\n## Report\n\n{report}\n\n## Observed\n\n{observed}\n"

    def doc(got: dict) -> str:
        return (file_finding.reach_section(got) + "## Acceptance Criteria\n\n"
                + file_finding.invariant_row(got) + "\n")

    got = triage.bug_reach("IS0001", issue("Users lose rows on save", "The save command drops "
                                           "rows"), "crates vanish", None)
    assert got["invariant"].endswith(": Users lose rows on save"), got
    assert got["reach"] == ["The entry point IS0001 reports: The save command drops rows"], got
    # 5. Punctuation alone in a source is passed over, to the next and at last the fixed text.
    for report, observed, title, rule, entry in (
            ("...", "The save command drops rows", "crates vanish",
             "The save command drops rows", "The save command drops rows"),
            ("Users lose rows on save", "-", "crates vanish",
             "Users lose rows on save", "Users lose rows on save"),
            ("...", "-", "crates vanish", "crates vanish", "crates vanish"),
            ("...", "-", "-", file_finding.DERIVED_RULE_FALLBACK,
             file_finding.DERIVED_RULE_FALLBACK)):
        got = triage.bug_reach("IS0001", issue(report, observed), title, None)
        assert got["invariant"].endswith(f"no longer occurs: {rule}"), (report, observed, got)
        assert got["reach"] == [f"The entry point IS0001 reports: {entry}"], (report, got)
        assert validate.bug_reach_gaps(doc(got)) == [], got


def _workspace(root: Path) -> dict[str, bytes]:
    """Every file under the workspace, by path, so a refusal is seen to write nothing at all."""
    ws = root / "sdlc-studio"
    return {p.relative_to(ws).as_posix(): p.read_bytes()
            for p in sorted(ws.rglob("*")) if p.is_file()}


def test_bug_only_fields_are_refused_on_other_types() -> None:
    """BG2028. A creator writes a bug-only field it is given or refuses it; none drops one.

    `reach`, `invariant`, `origin` and `origin_source` are read by the bug writer alone. On a CR
    or an RFC, through `file_finding.py file` (flags and fields file), `artifact.py new` (flags
    and fields file) and `artifact.py batch`, each is refused alone, empty values included, naming
    the field, with nothing written. The same command without the field writes the artefact (the
    positive control), and a bug given all four through each creator carries every one.
    MUTANTS: skip the refusal at any of the three call sites; drop a key from `BUG_ONLY_FIELDS`;
    drop the empty value in `cmd_new`'s flag filter; let a bug through the refusal."""
    given = {"reach": ["src/collide.py"], "invariant": INVARIANT, "origin": "gap",
             "origin_source": "US0001"}
    with tempfile.TemporaryDirectory() as d:
        root = _project(d)
        kinds = {"cr": ("change-requests", ["--priority", "High", "--summary", "A change."]),
                 "rfc": ("rfcs", ["--option", "One way", "--option", "Another way",
                                  "--summary", "A question."])}

        def refused(module, argv: list[str], field: str, why: str) -> None:
            before = _workspace(root)
            try:
                rc, out = _run(module, [*argv, "--root", str(root)])
            except ValueError as exc:  # `batch` refuses through the script's `__main__` guard
                rc, out = 1, f"error: {exc}"
            assert rc != 0, f"{why}: accepted, so `{field}` was dropped\n{out}"
            assert f"`{field}`" in out, f"{why}: the refusal names no `{field}`\n{out}"
            assert _workspace(root) == before, f"{why}: the refused command wrote to the workspace"

        def accepted(module, argv: list[str], folder: str, why: str) -> None:
            before = set((root / "sdlc-studio").rglob(f"{folder}/*.md"))
            rc, out = _run(module, [*argv, "--root", str(root)])
            assert rc == 0, f"{why}: the positive control was refused\n{out}"
            assert len(set((root / "sdlc-studio").rglob(f"{folder}/*.md")) - before) >= 1, why

        for type_, (folder, base) in kinds.items():
            for n, (field, value) in enumerate([*given.items(), ("invariant", ""),
                                                ("reach", [])]):
                why = f"{type_} {field}={value!r}"
                flag = "--" + field.replace("_", "-")
                values = value if isinstance(value, list) else [value]
                flags = [a for v in values for a in (flag, v)]
                title = f"{type_} filed {n}"
                cmd = ["file", "--type", type_, "--title", title, *base]
                if flags:
                    refused(file_finding, [*cmd, *flags], field, f"file flags {why}")
                doc = {"type": type_, "title": title, field: value}
                (root / "f.json").write_text(json.dumps(doc), encoding="utf-8")
                refused(file_finding, [*cmd, "--fields-file", str(root / "f.json")], field,
                        f"file fields file {why}")
                new = ["new", "--type", type_, "--title", f"{type_} minted {n}"]
                if flags:
                    refused(artifact, [*new, *flags], field, f"new flags {why}")
                del doc["type"]
                (root / "n.json").write_text(json.dumps(doc), encoding="utf-8")
                refused(artifact, [*new, "--fields-file", str(root / "n.json")], field,
                        f"new fields file {why}")
                (root / "b.json").write_text(json.dumps([{"title": "fine"}, doc]),
                                             encoding="utf-8")
                refused(artifact, ["batch", "--type", type_, "--spec", str(root / "b.json")],
                        field, f"batch {why}")
            # The positive controls: each command, the bug-only field taken away, writes.
            accepted(file_finding, ["file", "--type", type_, "--title", f"{type_} plain filed",
                                    *base], folder, f"file {type_}")
            accepted(artifact, ["new", "--type", type_, "--title", f"{type_} plain minted"],
                     folder, f"new {type_}")
            (root / "b.json").write_text(json.dumps([{"title": f"{type_} plain batch"}]),
                                         encoding="utf-8")
            accepted(artifact, ["batch", "--type", type_, "--spec", str(root / "b.json")],
                     folder, f"batch {type_}")

        # ... and a bug given all four through each creator writes every one of them.
        body = {"severity": "Medium", "summary": "A body falls.", "steps": "1. Push.",
                "fix": "Close it.", "affects": "src/collide.py", "points": 2, **given}
        (root / "b.json").write_text(json.dumps([{"title": "bug batch", **body}]),
                                     encoding="utf-8")
        for module, argv in ((file_finding, ["file", "--type", "bug", "--title", "bug filed",
                                             *BUG_FLAGS, *REACH_FLAGS]),
                             (artifact, ["new", "--type", "bug", "--title", "bug minted",
                                         *BUG_FLAGS, *REACH_FLAGS]),
                             (artifact, ["batch", "--type", "bug", "--spec",
                                         str(root / "b.json")])):
            before = set(_bugs(root))
            rc, out = _run(module, [*argv, "--root", str(root)])
            assert rc == 0, f"{argv[:4]}: {out}"
            (path,) = set(_bugs(root)) - before
            text = path.read_text(encoding="utf-8")
            reach, _label, inv = _reach_and_invariant(text)
            assert reach and inv == INVARIANT, f"{argv[:4]}: reach or invariant dropped\n{text}"
            assert (sdlc_md.extract_field(text, "Origin") or "").startswith("gap (US0001"), \
                f"{argv[:4]}: origin or its source dropped\n{text}"


def test_a_multi_line_reach_item_forges_no_heading() -> None:
    """BG2029. Every reach value, from a flag, a string or a list item, lands only as bullets
    inside the Reach section, at every writer: `file_finding.py file` (flags and fields file),
    `artifact.py new` (both templates and its fields file) and `artifact.py batch`. A list item
    holding line breaks (`\n`, `\r\n`, a bare `\r`) and a heading line is split one bullet per
    line, so no `## Status: Done` or second `## Acceptance Criteria` heading is written outside a
    bullet and no `> **Status:**` line overrides the head. MUTANTS: take a list item whole in
    `_reach_items`; split it on `\n` alone."""
    forged = ["## Status: Done", "> **Status:** Done", "## Acceptance Criteria"]
    env = {run_state.TRANSCRIPTS_ENV: "/nonexistent-transcripts-for-tests",
           "SDLC_TRIAGE_SESSION": "bug-reach-session"}
    with mock.patch.dict(os.environ, env), tempfile.TemporaryDirectory() as d:
        root = _project(d)
        doc = {"title": "", "severity": "High", "summary": "A body falls.", "steps": "1. Push.",
               "fix": "Close it.", "affects": "src/floor.py", "points": 2,
               "invariant": INVARIANT, "origin": "gap", "origin_source": "US0001"}

        def judged(path: Path, lines: list[str], why: str) -> None:
            text = path.read_text(encoding="utf-8")
            heads = re.findall(r"^#{1,6}[ \t].*$", text, re.M)
            assert not [h for h in heads if "Status" in h], f"{why}: forged heading\n{text}"
            assert heads.count("## Acceptance Criteria") == 1, f"{why}: forged criteria\n{text}"
            assert sdlc_md.extract_field(text, "Status") == "Open", f"{why}: status\n{text}"
            m = re.search(r"^## Reach\s*$(.*?)(?=^## )", text, re.M | re.S)
            assert m, f"{why}: no Reach section\n{text}"
            body = [ln for ln in m.group(1).splitlines() if ln.strip()]
            assert all(ln.startswith("- ") for ln in body), f"{why}: a raw line\n{text}"
            want = [file_finding._prose_safe(ln) for ln in lines]
            assert [ln[2:] for ln in body] == want, f"{why}: bullets\n{body}\n{want}"
            _, label, _ = _reach_and_invariant(text)
            assert label == f"AC1 {file_finding.INVARIANT_LABEL}", f"{why}: {label}\n{text}"
            assert validate.bug_reach_gaps(text) == [], f"{why}: validate flags it\n{text}"

        n = 0
        for brk in ("\n", "\r\n", "\r"):
            item = brk.join([REACH[0], *forged])
            lines = [REACH[0], *forged, REACH[1]]
            for module, argv in (
                    (file_finding, ["file", "--type", "bug"]),
                    (artifact, ["new", "--type", "bug", "--template", "minimal"]),
                    (artifact, ["new", "--type", "bug", "--template", "full"])):
                n += 1
                why = f"{argv[0]} {argv[-1]} flag {brk!r}"
                before = set(_bugs(root))
                rc, out = _run(module, [*argv, "--title", f"forged reach {n}", *BUG_FLAGS,
                                        "--reach", item, "--reach", REACH[1],
                                        "--invariant", INVARIANT, "--root", str(root)])
                assert rc == 0, f"{why}\n{out}"
                (path,) = set(_bugs(root)) - before
                judged(path, lines, why)
            # A fields-file list item, a fields-file string, and a batch item, by each writer.
            for reach in ([item, REACH[1]], item + "\n" + REACH[1]):
                shape = "list" if isinstance(reach, list) else "string"
                for module, argv, key in (
                        (file_finding, ["file"], "type"),
                        (artifact, ["new", "--type", "bug"], None),
                        (artifact, ["batch", "--type", "bug"], "batch")):
                    n += 1
                    why = f"{argv[0]} fields-file {shape} {brk!r}"
                    one = {**doc, "title": f"forged reach {n}", "reach": reach}
                    if key == "type":
                        one["type"] = "bug"
                    spec = root / "spec.json"
                    spec.write_text(json.dumps([one] if key == "batch" else one),
                                    encoding="utf-8")
                    flag = "--spec" if key == "batch" else "--fields-file"
                    before = set(_bugs(root))
                    rc, out = _run(module, [*argv, flag, str(spec), "--root", str(root)])
                    assert rc == 0, f"{why}\n{out}"
                    (path,) = set(_bugs(root)) - before
                    judged(path, lines, why)

if __name__ == "__main__":
    unittest.main()
