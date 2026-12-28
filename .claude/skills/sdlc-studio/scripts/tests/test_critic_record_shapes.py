"""BG1229: critic.py's self-check and verdict records accept the shapes authors and reviewers
write, and `record` validates a verdict without writing it.

Three frictions from run six, each costing a hand-fix or an agent resume:

- `self-check record` refused a ruling written `TRUE: <evidence>`. It now reads the ruling word
  before the colon and keeps the evidence after it as the claim's `evidence` field; a ruling
  with prose after the word and no colon (`TRUE in substance`) is still refused.
- `record` had no dry run, so a reviewer could not check a verdict before handing it back.
  `record --dry-run` runs every check `record` makes and writes nothing.
- the verdict ledger escaped underscores and not asterisks, so a verdict naming two globs,
  each like `test_lean_`*, tripped markdownlint (MD037). A bare asterisk outside a code span is
  now escaped too.

Each case drives `critic.py` through its entry point in a throwaway project.
"""
# test-census-subject: .claude/skills/sdlc-studio/scripts/critic.py
from __future__ import annotations

import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gitutil  # noqa: E402
import loader  # noqa: E402

SCRIPTS = Path(__file__).resolve().parent.parent
CRITIC = SCRIPTS / "critic.py"
REPO = Path(__file__).resolve().parents[5]
critic = loader.load_script("critic")
AFFECTS = "src/widget.py, tests/test_widget.py, changelog.d/US0101.md"
KILLED = [{"mutant": "w returns 2", "test": "tests/test_widget.py::test_w", "result": "killed"}]


def _write(root: Path, rel: str, body: str) -> None:
    path = root / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(body, encoding="utf-8")


def _project(root: Path) -> None:
    _write(root, "src/widget.py", "def w():\n    return 1\n")
    _write(root, "tests/test_widget.py", "def test_w():\n    assert True\n")
    _write(root, "sdlc-studio/stories/US0101-widget.md",
           f"# US0101: widget\n\n> **Status:** Review\n> **Points:** 2\n> **Epic:** EP0001\n"
           f"> **Affects:** {AFFECTS}\n\n## Acceptance Criteria\n\n### AC1: works\n"
           "- **Verify:** shell true\n")


def _cli(root: Path, *args: str, stdin: str | None = None) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, "-B", str(CRITIC), *args, "--root", str(root)],
                          capture_output=True, text=True, timeout=300, env=gitutil.git_env(),
                          input=stdin, check=False)


def _self_check(root: Path, claims: list[dict]) -> subprocess.CompletedProcess:
    cpath, mpath = root / "claims.json", root / "mutants.json"
    cpath.write_text(json.dumps(claims), encoding="utf-8")
    mpath.write_text(json.dumps(KILLED), encoding="utf-8")
    return _cli(root, "self-check", "record", "--unit", "US0101", "--claims", str(cpath),
                "--mutants", str(mpath))


def _snapshot(root: Path) -> dict[str, bytes]:
    """Every file under `root` with its bytes, so a write anywhere shows."""
    return {p.relative_to(root).as_posix(): p.read_bytes()
            for p in sorted(root.rglob("*")) if p.is_file()}


def _markdownlint() -> str | None:
    found = shutil.which("markdownlint")
    if found:
        return found
    roots = [REPO]
    common = gitutil.git(["rev-parse", "--path-format=absolute", "--git-common-dir"], SCRIPTS,
                         check=False, text=True)
    if common.returncode == 0 and common.stdout.strip():
        roots.append(Path(common.stdout.strip()).parent)
    for root in roots:
        cand = root / "node_modules" / ".bin" / "markdownlint"
        if cand.exists():
            return str(cand)
    return None


class RulingWithEvidenceTests(unittest.TestCase):

    def test_a_ruling_with_its_evidence_records_as_the_ruling(self) -> None:
        """AC1, part one. Mutants: the colon form refused as outside the vocabulary; the word
        read with its colon kept (`TRUE:`), so the claim counts as unruled; every ruling read
        as TRUE, so `UNVERIFIABLE: no command settles it` counts as checked."""
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            _project(root)
            claims = [{"surface": "commit message", "claim": "w returns 1",
                       "ruling": "TRUE: grep finds return 1 at src/widget.py:2"},
                      {"surface": "changelog.d/US0101.md", "claim": "w is new",
                       "ruling": "true:it was absent at the base"},
                      {"surface": "docstrings", "claim": "w is pure",
                       "ruling": "UNVERIFIABLE: no command settles purity"}]
            r = _self_check(root, claims)
            self.assertEqual(0, r.returncode, r.stderr)
            row = critic.read_self_checks(root)[-1]
            self.assertEqual("TRUE 2, FALSE 0, UNVERIFIABLE 1", row["claims"])

    def test_the_evidence_is_kept_as_a_field(self) -> None:
        """AC1, part one: the evidence after the colon is kept, not dropped with the word, and
        the claim's other fields are kept as given. A bare ruling carries no evidence."""
        claims = [{"surface": "commit message", "claim": "w returns 1",
                   "ruling": "TRUE:  grep finds it ", "extra": 1},
                  {"surface": "docstrings", "claim": "w is pure", "ruling": "FALSE"}]
        got = critic.ruled_claims(claims)
        self.assertEqual({"surface": "commit message", "claim": "w returns 1", "ruling": "TRUE",
                          "evidence": "grep finds it", "extra": 1}, got[0])
        self.assertEqual(("FALSE", ""), (got[1]["ruling"], got[1]["evidence"]))
        self.assertEqual("TRUE:  grep finds it ", claims[0]["ruling"], "the input was changed")
        self.assertEqual(("Unverifiable", "x: y"), critic.split_ruling("Unverifiable : x: y"))
        self.assertEqual(("TRUE", ""), critic.split_ruling(" TRUE "))
        self.assertEqual(("TRUE in substance", ""), critic.split_ruling("TRUE in substance"))

    def test_a_false_ruling_with_evidence_is_still_refused_naming_it(self) -> None:
        """A FALSE claim is corrected before review whatever follows it, and the refusal names
        the evidence the author gave."""
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            _project(root)
            claims = [{"surface": "commit message", "claim": "w returns 1", "ruling": "TRUE"},
                      {"surface": "changelog.d/US0101.md", "claim": "w caches",
                       "ruling": "FALSE: nothing is cached"}]
            r = _self_check(root, claims)
            self.assertEqual(2, r.returncode)
            self.assertIn("is ruled FALSE", r.stderr)
            self.assertIn("nothing is cached", r.stderr)
            self.assertEqual([], critic.read_self_checks(root))

    def test_prose_after_the_word_without_a_colon_is_still_refused(self) -> None:
        """The colon is the separator: `TRUE in substance` hedges the ruling and stays refused,
        as does a word outside the vocabulary before a colon."""
        for ruling in ("TRUE in substance", "MAYBE: it looked fine", "TRUE - grep finds it"):
            with self.subTest(ruling=ruling), tempfile.TemporaryDirectory() as d:
                root = Path(d)
                _project(root)
                claims = [{"surface": "commit message", "claim": "w", "ruling": ruling},
                          {"surface": "changelog.d/US0101.md", "claim": "w", "ruling": "TRUE"}]
                r = _self_check(root, claims)
                self.assertEqual(2, r.returncode)
                self.assertIn(f"has the ruling {ruling!r}", r.stderr)
                self.assertEqual([], critic.read_self_checks(root))


class RecordDryRunTests(unittest.TestCase):

    def setUp(self) -> None:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        _project(self.root)

    def _record(self, *args: str) -> subprocess.CompletedProcess:
        return _cli(self.root, "record", "--unit", "US0101", "--reviewer", "qa-seat",
                    "--author", "eng-seat", *args)

    def test_a_valid_verdict_is_checked_and_nothing_is_written(self) -> None:
        """AC1, part two. Mutants: the dry run writing the row (or the review base, or the
        ledger's header); the dry run skipping the checks it stands in for."""
        before = _snapshot(self.root)
        r = self._record("--verdict", "approve", "--dry-run")
        self.assertEqual(0, r.returncode, r.stderr)
        self.assertIn("US0101 APPROVE would be recorded", r.stdout)
        self.assertIn("nothing was written", r.stdout)
        self.assertEqual(before, _snapshot(self.root))
        r = self._record("--verdict", "approve")
        self.assertEqual(0, r.returncode, r.stderr)
        self.assertNotEqual(before, _snapshot(self.root), "premise: a real record writes")

    def test_a_verdict_file_is_checked_and_nothing_is_written(self) -> None:
        """The reviewer's own file, read as `record --from-verdict` reads it."""
        verdict = self.root / "verdict.txt"
        verdict.write_text("VERDICT: REJECT\nISSUES: [new] w is wrong\nBLOCKING: [new] w is "
                           "wrong\n", encoding="utf-8")
        before = _snapshot(self.root)
        r = self._record("--from-verdict", str(verdict), "--dry-run")
        self.assertEqual(0, r.returncode, r.stderr)
        self.assertIn("US0101 REJECT would be recorded", r.stdout)
        self.assertEqual(before, _snapshot(self.root))

    def test_a_verdict_record_would_refuse_is_refused_by_the_dry_run(self) -> None:
        """Each refusal a record makes before or at its write, under the dry run: an untagged
        finding, a cell markdownlint would refuse (an odd backtick) in the issues and in each of
        the reviewer, author and brief cells, and an unknown unit. Nothing is written for any.
        Mutant: the dry run's cell check cut down to the issues cell."""
        odd = "`qa-seat"
        cases = {
            "an untagged finding": (("--verdict", "reject", "--issues", "w is wrong"),
                                    "carry no origin"),
            "an odd backtick": (("--verdict", "reject", "--issues", "[new] `w is wrong"),
                                "odd number of backticks"),
            "an untagged finding names [gap]": (("--verdict", "reject", "--issues", "w is wrong"),
                                                "[gap]"),
            "a blocking gap": (("--verdict", "reject", "--issues", "BLOCKING: [gap] w has no test"),
                               "a [gap] never blocks"),
            "a gap-only REJECT": (("--verdict", "reject", "--issues", "[gap] w has no test"),
                                  "is an APPROVE that lists them"),
            "a gap and a pre-existing REJECT": (("--verdict", "reject", "--issues",
                                                 "[gap] w has no test; [pre-existing] BG0001 slow"),
                                                "is an APPROVE that lists them"),
        }
        for label, (args, said) in cases.items():
            with self.subTest(case=label):
                before = _snapshot(self.root)
                r = self._record(*args, "--dry-run")
                self.assertEqual(2, r.returncode, f"{label} passed the dry run")
                self.assertIn(said, r.stderr)
                self.assertEqual(before, _snapshot(self.root))
        for cell, flags in (("reviewer", ("--reviewer", odd, "--author", "eng-seat")),
                            ("author", ("--reviewer", "qa-seat", "--author", odd)),
                            ("brief", ("--reviewer", "qa-seat", "--author", "eng-seat",
                                       "--brief", odd))):
            with self.subTest(cell=cell):
                before = _snapshot(self.root)
                r = _cli(self.root, "record", "--unit", "US0101", "--verdict", "approve", *flags,
                         "--dry-run")
                self.assertEqual(2, r.returncode, f"an odd backtick in the {cell} cell passed")
                self.assertIn("odd number of backticks", r.stderr)
                self.assertNotIn("would be recorded", r.stdout)
                self.assertEqual(before, _snapshot(self.root))
        before = _snapshot(self.root)
        r = _cli(self.root, "record", "--unit", "US9999", "--verdict", "approve", "--reviewer",
                 "qa-seat", "--author", "eng-seat", "--dry-run")
        self.assertEqual(2, r.returncode)
        self.assertIn("resolve to no artefact", r.stderr)
        self.assertEqual(before, _snapshot(self.root))

    def test_a_reject_with_a_gap_beside_a_new_passes_the_dry_run(self) -> None:
        """US1354: the gap-only refusal's positive control, and `record --help` naming [gap].
        Mutants: the gap-only refusal firing beside a [new]; the help's [gap] cut."""
        r = self._record("--verdict", "reject", "--issues", "[new] w is wrong; [gap] w has no test",
                         "--dry-run")
        self.assertEqual(0, r.returncode, r.stderr)
        self.assertIn("US0101 REJECT would be recorded", r.stdout)
        r = _cli(self.root, "record", "--help")
        self.assertEqual(0, r.returncode, r.stderr)
        self.assertIn("[gap]", r.stdout)

    def test_a_round_past_the_cap_is_refused_by_the_dry_run(self) -> None:
        """The review cap is judged as the record judges it: two REJECT rounds recorded, a
        third is refused by the dry run with nothing written."""
        for _ in range(2):
            r = self._record("--verdict", "reject", "--issues", "[new] w is wrong")
            self.assertEqual(0, r.returncode, r.stderr)
        before = _snapshot(self.root)
        r = self._record("--verdict", "approve", "--dry-run")
        self.assertEqual(2, r.returncode, r.stdout)
        self.assertIn("refused for US0101", r.stderr)
        self.assertEqual(before, _snapshot(self.root))


class GapShapeTests(unittest.TestCase):
    """US1354: the shapes a [gap] reaches the record in, past the per-item tag parser."""

    def setUp(self) -> None:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        _project(self.root)

    def _from(self, block: str, *extra: str) -> subprocess.CompletedProcess:
        verdict = self.root / "verdict.txt"
        verdict.write_text(block, encoding="utf-8")
        return _cli(self.root, "record", "--unit", "US0101", "--reviewer", "qa-seat", "--author",
                    "eng-seat", "--from-verdict", str(verdict), *extra)

    def test_a_gap_on_the_next_line_after_an_open_bracket_is_its_own_finding(self) -> None:
        """Mutant: `gap` out of `_FINDING_START`, which swallows the gap into the open bracket of
        the finding before it."""
        r = self._from("VERDICT: REJECT\nISSUES: [new] w returns 2 (widget.py:2\n"
                       "[gap] w has no test\nBLOCKING: w returns 2\n")
        self.assertEqual(0, r.returncode, r.stderr)
        found = critic.parse_findings(critic.read_verdicts(self.root)[-1]["issues"])
        self.assertEqual([("new", None), ("new", "gap")],
                         [(f["origin"], f.get("kind")) for f in found])

    def test_a_gap_after_blocking_none_is_refused_not_kept_as_a_remark(self) -> None:
        """Mutant: `gap` out of `_ANY_ORIGIN_TAG`, which turns `BLOCKING: none [gap] ...` into a
        remark and records the APPROVE."""
        before = _snapshot(self.root)
        r = self._from("VERDICT: APPROVE\nISSUES: [gap] w has no test\n"
                       "BLOCKING: none [gap] w has no test\n", "--dry-run")
        self.assertEqual(2, r.returncode, r.stdout)
        self.assertNotIn("would be recorded", r.stdout)
        before["verdict.txt"] = (self.root / "verdict.txt").read_bytes()
        self.assertEqual(before, _snapshot(self.root))

    def test_the_drift_key_keeps_a_gap_apart_from_a_new(self) -> None:
        """Mutant: the transcription-drift key rendering a gap as [new], so a transcription
        that retags a reviewer's [gap] as [new] reads as no drift."""
        self.assertEqual(["[gap] x"], critic._finding_keys("[ GAP ] x"))
        self.assertNotEqual(critic._finding_keys("[gap] x"), critic._finding_keys("[new] x"))


class LedgerAsteriskTests(unittest.TestCase):
    """AC1, part three: a finding names a glob as a code span with a bare asterisk after it.
    AC1's own example, `a_`*`_b`, puts the asterisk between two code spans, and a row holding
    two such passes markdownlint even unescaped. The bug's shape, two globs in one row each
    followed by an asterisk and a space (`test_lean_`* and `test_ac_`*), is read by markdownlint
    as emphasis with a space inside its markers, so the row is refused (MD037) unless each
    asterisk is escaped. The escape and the read-back are checked with no linter, so the mutant
    dies wherever the suite runs;
    markdownlint itself is run where it can be found, on a ledger holding both rows, and its
    test says so by name where it cannot."""

    ISSUES = "[new] `a_`*`_b` and `test_lean_`*`_x` both match"
    GLOBS = "[new] `test_lean_`* and `test_ac_`* name the same tests"

    def _ledger(self, root: Path, *issues: str) -> Path:
        _project(root)
        for text in issues:
            r = _cli(root, "record", "--unit", "US0101", "--verdict", "reject", "--reviewer",
                     "qa-seat", "--author", "eng-seat", "--issues", text)
            self.assertEqual(0, r.returncode, r.stderr)
        return critic.verdicts_path(root)

    def test_each_asterisk_between_spans_is_escaped_and_reads_back_bare(self) -> None:
        """Mutant: the asterisk left bare. The row carries each asterisk outside a code span
        escaped and none bare, and the finding reads back as the reviewer wrote it."""
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            text = self._ledger(root, self.ISSUES).read_text(encoding="utf-8")
            row = next(ln for ln in text.splitlines() if "both match" in ln)
            self.assertIn("`a_`\\*`_b` and `test_lean_`\\*`_x` both match", row)
            self.assertNotIn("`*`", row, "an asterisk between two code spans was left bare")
            got = critic.parse_findings(critic.read_verdicts(root)[-1]["issues"])
            self.assertEqual(["`a_`*`_b` and `test_lean_`*`_x` both match"],
                             [f["text"] for f in got])

    def test_the_row_passes_markdownlint(self) -> None:
        """Mutant: the asterisk left bare. A ledger holding AC1's row and a row in the bug's
        shape passes the repository's own markdownlint configuration; left bare, the bug's row
        is refused (MD037)."""
        mdl = _markdownlint()
        if mdl is None:
            self.skipTest("markdownlint was found neither on PATH nor in node_modules/.bin of "
                          "this checkout or its main worktree, so the lint half of AC1 part "
                          "three is unchecked here (run `npm install`)")
        with tempfile.TemporaryDirectory() as d:
            ledger = self._ledger(Path(d), self.ISSUES, self.GLOBS)
            text = ledger.read_text(encoding="utf-8")
            self.assertIn("both match", text)
            self.assertIn("name the same tests", text)
            lint = subprocess.run([mdl, "--config", str(REPO / ".markdownlint.json"),
                                   str(ledger)], capture_output=True, text=True, check=False,
                                  timeout=300)
            self.assertEqual(0, lint.returncode, lint.stdout + lint.stderr)


class VerdictFormInvariantTests(unittest.TestCase):
    """BG2047: every verdict form the refusal message and the reviewer's habits produce is
    recorded. Mutants: `_lead_trailing_tag` returning its item; `_tag_led_segments` ignoring a
    newline; `split_items`-style splitting of a `\\;` in a verdict file."""

    def _parse(self, text: str) -> list[dict]:
        _verdict, issues = critic.parse_verdict_block(text)
        return critic.parse_findings(issues)

    def test_the_form_the_refusal_recommends_is_recorded(self) -> None:
        got = self._parse("VERDICT: REJECT\nISSUES: [regression] verify_ac crashes on an empty "
                          "Affects; [pre-existing] BG0123 slow gate\nBLOCKING: none\n")
        self.assertEqual([("regression", "verify_ac crashes on an empty Affects"),
                          ("pre-existing", "BG0123 slow gate")],
                         [(f["origin"], f["text"]) for f in got])
        got = self._parse("VERDICT: REJECT\nISSUES: [new] a\\; b\nBLOCKING: none\n")
        self.assertEqual([("new", "a; b")], [(f["origin"], f["text"]) for f in got])

    def test_an_escaped_semicolon_and_a_newline_finding_are_both_kept(self) -> None:
        got = self._parse("VERDICT: REJECT\nISSUES: [new] x\\; y\n[gap] z\nBLOCKING: none\n")
        self.assertEqual([("new", "x; y"), ("new", "z")],
                         [(f["origin"], f["text"]) for f in got])
        self.assertEqual("gap", got[1]["kind"])

    def test_a_finding_on_a_new_line_after_a_semicolon_keeps_its_tag(self) -> None:
        got = self._parse("VERDICT: REJECT\nISSUES: [gap] a;\n[new] b\nBLOCKING: [new] b\n")
        self.assertEqual(["new", "new"], [f["origin"] for f in got])
        self.assertEqual(["a", "b"], [f["text"] for f in got])
        self.assertEqual(1, len(critic.blocking_findings(
            critic.parse_verdict_block(
                "VERDICT: REJECT\nISSUES: [gap] a;\n[new] b\nBLOCKING: [new] b\n")[1])))

    def test_a_trailing_tag_line_after_a_leading_tagged_finding_keeps_its_own_tag(self) -> None:
        text = ("VERDICT: REJECT\nISSUES: [pre-existing] slow gate\nclosed run ignored [new]\n"
                "BLOCKING: closed run ignored [new]\n")
        got = self._parse(text)
        self.assertEqual([("pre-existing", "slow gate"), ("new", "closed run ignored")],
                         [(f["origin"], f["text"]) for f in got])
        self.assertEqual(1, len(critic.blocking_findings(critic.parse_verdict_block(text)[1])))

    def test_a_quoted_tag_ending_a_leading_findings_line_does_not_cut_it(self) -> None:
        got = self._parse("VERDICT: REJECT\nISSUES: [new] the tag is quoted as [gap]\n"
                          "and the finding goes on\nBLOCKING: none\n")
        self.assertEqual(1, len(got))
        self.assertEqual("new", got[0]["origin"])
        self.assertIn("goes on", got[0]["text"])

    def test_a_trailing_tag_followed_by_an_lc_code_or_evidence_is_recorded(self) -> None:
        for tail in ("[LC-001]", "(critic.py:12)"):
            got = self._parse(f"VERDICT: REJECT\nISSUES: x broke [new] {tail}\nBLOCKING: none\n")
            self.assertEqual(["new"], [f["origin"] for f in got], tail)
            self.assertIn(tail, got[0]["text"])

    def test_a_trailing_origin_tag_is_read_as_the_findings_tag(self) -> None:
        text = ("VERDICT: REJECT\nISSUES: sprint_goal_line ignores a closed run [new]; "
                "slow gate [pre-existing].\nBLOCKING: sprint_goal_line ignores a closed run "
                "[new]\n")
        got = self._parse(text)
        self.assertEqual([("new", "sprint_goal_line ignores a closed run"),
                          ("pre-existing", "slow gate")],
                         [(f["origin"], f["text"]) for f in got])
        self.assertEqual([], critic.unclassified_findings(
            critic.parse_verdict_block(text)[1]))
        self.assertEqual(1, len(critic.blocking_findings(critic.parse_verdict_block(text)[1])))

    def test_trailing_tag_findings_on_their_own_lines_keep_their_own_tags(self) -> None:
        for sep in ("\n", "\n- ", "\n* "):
            text = ("VERDICT: REJECT\nISSUES: gate skips closed run (a.py:1) [new]" + sep
                    + "slow gate (b.py:2) [pre-existing]\nBLOCKING: gate skips closed run "
                    "(a.py:1) [new]\n")
            got = self._parse(text)
            self.assertEqual([("new", "gate skips closed run (a.py:1)"),
                              ("pre-existing", "slow gate (b.py:2)")],
                             [(f["origin"], f["text"]) for f in got], repr(sep))
            self.assertEqual(1, len(critic.blocking_findings(critic.parse_verdict_block(text)[1])))

    def test_a_blocking_label_survives_a_trailing_tag(self) -> None:
        self.assertEqual("BLOCKING: [new] x", critic._lead_trailing_tag("BLOCKING: x [new]"))
        self.assertEqual("[new] x", critic._lead_trailing_tag("x [new]"))

    def test_a_tag_inside_a_leading_tagged_finding_is_left_alone(self) -> None:
        got = self._parse("VERDICT: REJECT\nISSUES: [new] the parser reads a [gap]\n"
                          "BLOCKING: none\n")
        self.assertEqual([("new", "the parser reads a [gap]")],
                         [(f["origin"], f["text"]) for f in got])


class ReproductionTests(unittest.TestCase):
    """US1402: the script a reviewer names reaches the repair as data."""

    SCRIPT = "import widget\nassert widget.w() == 2  # ``` not the end of a fence\n"

    def _fixture(self, d: str) -> tuple[Path, Path]:
        root = Path(d) / "repo"
        root.mkdir()
        _project(root)
        _write(root, "sdlc-studio/personas/seats/qa.md",
               "<!-- role: qa -->\n# Sam\n\ncharter\n\n## Lens\n\nx\n\n## Pushes Back When"
               "\n\nx\n\n## Shadow\n\nx\n")
        brief = _cli(root, "brief", "--unit", "US0101", "--seat", "qa")
        self.assertEqual(0, brief.returncode, brief.stderr)
        self.assertIn("REPRODUCTION: <optional", brief.stdout)
        [verdict] = [Path(ln) for ln in brief.stdout.splitlines()
                     if ln.endswith(".txt") and "/verdicts/" in ln]
        return root, verdict

    def _record(self, root: Path, verdict: Path, named: str | None,
                *extra: str) -> subprocess.CompletedProcess:
        line = "" if named is None else f"REPRODUCTION: {named}\n"
        verdict.write_text("VERDICT: REJECT\nISSUES: [new] w returns 1 (src/widget.py:2)\n"
                           f"BLOCKING: [new] w returns 1\n{line}", encoding="utf-8")
        return _cli(root, "record", "--unit", "US0101", "--from-verdict", str(verdict),
                    "--reviewer", "r (qa)", "--author", "b (engineering)", *extra)

    def _repair(self, root: Path) -> str:
        done = subprocess.run(
            [sys.executable, "-B", str(SCRIPTS / "sprint.py"), "lane", "brief", "--units",
             "US0101", "--repair", "--root", str(root)], capture_output=True, text=True,
            timeout=300, env=gitutil.git_env(), check=False)
        self.assertEqual(0, done.returncode, done.stdout + done.stderr)
        return done.stdout

    def test_a_named_reproduction_is_kept_and_reaches_the_repair_brief(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            root, verdict = self._fixture(d)
            scratch = critic.scratch_folder(root, "US0101", "qa")
            self.addCleanup(shutil.rmtree, scratch.parent.parent, True)
            scratch.mkdir(parents=True)
            script = scratch / "repro.py"
            script.write_text(self.SCRIPT, encoding="utf-8")
            done = self._record(root, verdict, f"`{script}`")
            self.assertEqual(0, done.returncode, done.stderr)
            kept = verdict.with_suffix(".reproduction")
            self.assertEqual(f"Path: {script}\n{self.SCRIPT}", kept.read_text(encoding="utf-8"))
            [row] = critic.read_verdicts(root)
            self.assertNotIn("repro", row["issues"])
            brief = self._repair(root)
            tail = brief[brief.index("The script the reviewer named"):]
            self.assertIn("data", tail.splitlines()[0])
            fence = next(ln for ln in tail.splitlines() if ln.startswith("```"))
            body = tail.split(fence, 2)[1]
            for said in (f"Path: {script}", "assert widget.w() == 2", "``` not the end"):
                self.assertIn(said, body)
            self.assertGreater(brief.index("The script the reviewer named"),
                               brief.index("BLOCKING (every finding"))
            # the kept script is no verdict file still being written
            gitutil.git(["init", "-q"], root)
            gitutil.git(["add", "--", str(verdict), str(kept)], root)
            self.assertEqual([], critic.unrecorded_staged_verdicts(root))

    def test_a_verdict_with_no_reproduction_records_as_before(self) -> None:
        for named in (None, "none", "N/A", "n/a", "None."):
            with self.subTest(named=named), tempfile.TemporaryDirectory() as d:
                root, verdict = self._fixture(d)
                done = self._record(root, verdict, named)
                self.assertEqual(0, done.returncode, done.stderr)
                self.assertNotIn("REPRODUCTION", done.stdout)
                self.assertEqual([], list(verdict.parent.glob("*.reproduction")))
                self.assertNotIn("The script the reviewer named", self._repair(root))

    def test_a_reproduction_removed_from_the_verdict_takes_the_kept_copy_with_it(self) -> None:
        for named in (None, "none"):
            with self.subTest(named=named), tempfile.TemporaryDirectory() as d:
                root, verdict = self._fixture(d)
                _write(root, "shown.py", "x = 1\n")
                first = self._record(root, verdict, "shown.py")
                self.assertEqual(0, first.returncode, first.stderr)
                kept = verdict.with_suffix(".reproduction")
                self.assertTrue(kept.is_file(), "positive control")
                again = self._record(root, verdict, named)
                self.assertEqual(0, again.returncode, again.stderr)
                self.assertFalse(kept.exists())
                self.assertNotIn("The script the reviewer named", self._repair(root))

    def test_a_file_git_keeps_out_of_the_repository_is_refused(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            root, verdict = self._fixture(d)
            gitutil.git(["init", "-q"], root)
            _write(root, ".gitignore", "*.env\nprivate/\n")
            _write(root, "keys.env", "TOKEN=x\n")
            _write(root, "private/notes.py", "x\n")
            _write(root, "shown.py", "x = 'positive control'\n")
            (root / "link.py").symlink_to(root / "keys.env")
            for named, why in (("keys.env", "is ignored by git"),
                               ("private/notes.py", "is ignored by git"),
                               ("link.py", "is ignored by git"),
                               (".git/config", "lies under .git"),
                               (str(root / ".git" / "HEAD"), "lies under .git")):
                for extra in ((), ("--dry-run",)):
                    with self.subTest(named=named, extra=extra):
                        done = self._record(root, verdict, named, *extra)
                        self.assertEqual(2, done.returncode, done.stdout)
                        self.assertIn(f"REPRODUCTION {named} {why}", done.stderr)
                        self.assertEqual([], critic.read_verdicts(root))
                        self.assertFalse(verdict.with_suffix(".reproduction").exists())
            done = self._record(root, verdict, "shown.py")
            self.assertEqual(0, done.returncode, done.stderr)
            self.assertIn("positive control",
                          verdict.with_suffix(".reproduction").read_text(encoding="utf-8"))

    def test_an_unreadable_reproduction_is_refused_before_anything_is_recorded(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            root, verdict = self._fixture(d)
            outside = Path(d) / "outside.py"
            outside.write_text("x\n", encoding="utf-8")
            (root / "link.py").symlink_to(outside)
            (root / "big.py").write_bytes(b"x" * (64 * 1024 + 1))
            (root / "bin.py").write_bytes(b"\0\1")
            (root / "latin.py").write_bytes(b"\xff")
            for named, why in (("gone.py", "is missing"), (str(outside), "is outside"),
                               ("link.py", "is outside"), ("big.py", "is over 64 KB"),
                               ("bin.py", "is not text"), ("latin.py", "is not text"),
                               ("src", "is missing"), ("a.py\nREPRODUCTION: b.py", "name one")):
                for extra in ((), ("--dry-run",)):
                    with self.subTest(named=named, extra=extra):
                        done = self._record(root, verdict, named, *extra)
                        self.assertEqual(2, done.returncode, done.stdout)
                        self.assertIn(why, done.stderr)
                        self.assertIn(named.split("\n")[0] if "\n" not in named else "REPRODUCTION",
                                      done.stderr)
                        self.assertEqual([], critic.read_verdicts(root))
                        self.assertEqual([], list(verdict.parent.glob("*.reproduction")))
            (root / "fits.py").write_bytes(b"x" * (64 * 1024))
            done = self._record(root, verdict, "fits.py")
            self.assertEqual(0, done.returncode, done.stderr)
            self.assertTrue(verdict.with_suffix(".reproduction").is_file())


if __name__ == "__main__":
    unittest.main()
