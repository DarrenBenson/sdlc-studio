"""US1354: a review finding can be tagged [gap], and `critic.py record` refuses one marked blocking.

A `[gap]` is a test-thoroughness gap on the unit's own diff (a surviving mutant, an unpinned
sentence or branch) or a wording point in a docstring, help page or changelog fragment. It is
read as the unit's own finding (origin `new`, kind `gap`), so the coverage gate still counts it
against the unit, but `blocking_findings` never returns it: `record` refuses a BLOCKING item that
quotes one, and a REJECT whose only own findings are gaps, since that review is an APPROVE. The
brief's return contract says so, and a later brief's history section stops listing a gap among
the blocking defects a review found.

Each case drives `critic.py` through its entry point in a throwaway project.
"""
# test-census-subject: .claude/skills/sdlc-studio/scripts/critic.py
from __future__ import annotations

import json
import re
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
critic = loader.load_script("critic")
reconcile = loader.load_script("reconcile")
UNIT = "US0101"
AFFECTS = "src/widget.py, tests/test_widget.py, changelog.d/US0101.md"
FINDING = "the docstring's second sentence has no test (x.py:12)"
QUOTE = "the docstring's second sentence has no test"
NEVER = "a [gap] never blocks"
ONLY = "only [regression] and [new] can"
TAGS = ("[regression]", "[new]", "[pre-existing]", "[gap]")


def _write(root: Path, rel: str, body: str) -> None:
    path = root / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(body, encoding="utf-8")


def _cli(root: Path, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, "-B", str(CRITIC), *args, "--root", str(root)],
                          capture_output=True, text=True, timeout=300, env=gitutil.git_env(),
                          check=False)


def _snapshot(root: Path) -> dict[str, bytes]:
    """Every file under `root` with its bytes, so a write anywhere shows."""
    return {p.relative_to(root).as_posix(): p.read_bytes()
            for p in sorted(root.rglob("*")) if p.is_file()}


def _project(root: Path) -> None:
    """Story US0101 under review, a QA seat card and a self-check recorded for the unit."""
    _write(root, "src/widget.py", "def w():\n    return 1\n")
    _write(root, "tests/test_widget.py", "def test_w():\n    assert True\n")
    _write(root, "sdlc-studio/personas/seats/qa.md",
           "<!-- role: qa -->\n# Sam - QA amigo\n\ncharter\n\n## Lens\n\nx\n\n"
           "## Pushes Back When\n\nx\n\n## Shadow\n\nx\n")
    _write(root, f"sdlc-studio/stories/{UNIT}-widget.md",
           f"# {UNIT}: widget\n\n> **Status:** Review\n> **Points:** 2\n> **Epic:** EP0001\n"
           f"> **Affects:** {AFFECTS}\n\n## Acceptance Criteria\n\n### AC1: works\n"
           "- **Verify:** shell true\n")
    claims, mutants = root / "claims.json", root / "mutants.json"
    claims.write_text(json.dumps([{"surface": "commit message", "claim": "w returns 1",
                                   "ruling": "TRUE"},
                                  {"surface": "changelog.d/US0101.md", "claim": "w is new",
                                   "ruling": "TRUE"}]), encoding="utf-8")
    mutants.write_text(json.dumps([{"mutant": "w returns 2", "test": "tests/test_widget.py::test_w",
                                    "result": "killed"}]), encoding="utf-8")
    r = _cli(root, "self-check", "record", "--unit", UNIT, "--claims", str(claims),
             "--mutants", str(mutants))
    assert r.returncode == 0, r.stderr


def _brief(root: Path) -> subprocess.CompletedProcess:
    r = _cli(root, "brief", "--unit", UNIT, "--seat", "qa")
    assert r.returncode == 0, r.stderr
    return r


def _fingerprint(root: Path) -> str:
    m = re.search(r"^brief fingerprint: (\S+)$", _brief(root).stderr, re.M)
    assert m, "the brief printed no fingerprint"
    return m.group(1)


def _record_file(root: Path, fp: str, block: str, name: str) -> subprocess.CompletedProcess:
    verdict = root / name
    verdict.write_text(block, encoding="utf-8")
    return _cli(root, "record", "--unit", UNIT, "--from-verdict", str(verdict), "--reviewer", "r1",
                "--author", "a1", "--brief", fp)


def _row(root: Path) -> dict:
    rows = [r for r in critic.read_verdicts(root) if r.get("unit") == UNIT]
    assert rows, "no row was recorded"
    return rows[-1]


class _Fixture(unittest.TestCase):

    def fixture(self, seed: bool = False) -> tuple[Path, str]:
        """A fresh project and the fingerprint of a real QA brief. `seed` records one prior row
        first, so a byte-equal check compares a ledger's bytes, not two missing files."""
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        _project(root)
        fp = _fingerprint(root)
        if seed:
            r = _cli(root, "record", "--unit", UNIT, "--verdict", "reject", "--reviewer", "r1",
                     "--author", "a1", "--issues", "[new] w returns 1 where 2 is owed (widget.py:2)")
            self.assertEqual(0, r.returncode, r.stderr)
            self.assertTrue(critic.verdicts_path(root).is_file(), "premise: the seed wrote a row")
        return root, fp


class GapTagTests(_Fixture):

    def test_a_gap_finding_is_recorded_and_never_blocks(self) -> None:
        """AC1, for both spellings. Mutants: `gap` out of `_ORIGIN_TAG` (refused as unclassified,
        HEAD's failure); a gap given origin `pre-existing` (the coverage control flips); the tag
        compared before it is folded, giving origin `GAP`; the gap exclusion cut from
        `blocking_findings`; the blocking-gap refusal firing on any gap."""
        for tag in ("[gap]", "[ GAP ]"):
            with self.subTest(tag=tag):
                root, fp = self.fixture()
                r = _record_file(root, fp, f"VERDICT: APPROVE\nISSUES: {tag} {FINDING}\n"
                                 "BLOCKING: none\n", "approve.txt")
                self.assertEqual(0, r.returncode, r.stderr)
                row = _row(root)
                self.assertEqual("APPROVE", row["verdict"].upper())
                self.assertIn(f"{tag} {QUOTE}", row["issues"], "the row lost the [gap] tag")
                self.assertEqual([{"origin": "new", "kind": "gap", "text": FINDING}],
                                 critic.parse_findings(row["issues"]))
                self.assertEqual([], critic.blocking_findings(row["issues"]))
                reject = {"verdict": "REJECT", "issues": row["issues"], "reviewer": "r1",
                          "author": "a1", "source": ""}
                self.assertFalse(critic.sprint_covers_independently(root, UNIT, reject),
                                 "a REJECT holding the unit's own gap covered the unit")
                control = dict(reject, issues=f"[pre-existing] {FINDING}")
                self.assertTrue(critic.sprint_covers_independently(root, UNIT, control),
                                "premise: an all-pre-existing REJECT covers the unit")

    def test_a_blocking_gap_is_refused_and_a_blocking_new_is_recorded(self) -> None:
        """AC2. Mutants: the refusal removed; moved after the write; its 'only [regression] and
        [new]' clause cut; its retag remedy cut; matching any gap in a cell holding any
        BLOCKING label (case f); finding the tag anywhere in an item (case g); matching a
        blocking [new] (case h)."""
        root, fp = self.fixture(seed=True)
        refused = {
            "a: an untagged BLOCKING item quoting the gap": ("file", f"[gap] {FINDING}", QUOTE),
            "b: a BLOCKING item tagged [gap]": ("file", f"[gap] {FINDING}", f"[gap] {QUOTE}"),
            "c: --issues by hand": ("issues", f"BLOCKING: [gap] {FINDING}", None),
            "d: the [ GAP ] spelling": ("file", f"[ GAP ] {FINDING}", QUOTE),
            "e: a BLOCKING item tagged [new] quoting the gap": ("file", f"[gap] {FINDING}",
                                                                f"[new] {QUOTE}"),
        }
        for n, (label, (how, issues, blocking)) in enumerate(refused.items()):
            with self.subTest(case=label):
                before = _snapshot(root)
                if how == "file":
                    r = _record_file(root, fp, f"VERDICT: REJECT\nISSUES: {issues}\n"
                                     f"BLOCKING: {blocking}\n", f"refused-{n}.txt")
                    before[f"refused-{n}.txt"] = (root / f"refused-{n}.txt").read_bytes()
                else:
                    r = _cli(root, "record", "--unit", UNIT, "--verdict", "reject", "--reviewer",
                             "r1", "--author", "a1", "--issues", issues)
                self.assertEqual(2, r.returncode, f"{label} was recorded:\n{r.stdout}")
                self.assertEqual(before, _snapshot(root), f"{label} wrote something")
                self.assertIn(QUOTE, r.stderr, "the refusal does not name the finding")
                self.assertIn(NEVER, r.stderr)
                self.assertIn(ONLY, r.stderr)
                self.assertIn("retag the ISSUES finding [new]", r.stderr)
        recorded = {
            "f: a blocking [new] beside a [gap]": (
                "[new] the widget returns 2 (x.py:3); [gap] " + FINDING, "the widget returns 2",
                ["the widget returns 2 (x.py:3)"]),
            "g: a blocking [new] naming [gap] mid-sentence": (
                "[new] the contract omits the [gap] line (critic.py:3030)",
                "the contract omits the [gap] line",
                ["the contract omits the [gap] line (critic.py:3030)"]),
            "h: the same file tagged [new]": (f"[new] {FINDING}", QUOTE, [FINDING]),
        }
        for label, (issues, blocking, want) in recorded.items():
            with self.subTest(case=label):
                root, fp = self.fixture()
                r = _record_file(root, fp, f"VERDICT: REJECT\nISSUES: {issues}\n"
                                 f"BLOCKING: {blocking}\n", "reject.txt")
                self.assertEqual(0, r.returncode, r.stderr)
                row = _row(root)
                self.assertEqual("REJECT", row["verdict"].upper())
                self.assertEqual(want, [f["text"] for f in critic.blocking_findings(row["issues"])])
                self.assertIn(f"BLOCKING: [new] {blocking}", row["issues"])
                gaps = [f for f in critic.parse_findings(row["issues"]) if f.get("kind") == "gap"]
                self.assertEqual([FINDING] if "[gap] the docstring" in issues else [],
                                 [f["text"] for f in gaps])

    def test_a_gap_only_reject_is_refused_from_a_verdict_file(self) -> None:
        """A REJECT whose only own findings are gaps, a pre-existing one beside them, is
        refused from the reviewer's own file with nothing written; the same block as an APPROVE
        records. Mutants: the refusal removed; it requiring every finding to be a gap."""
        root, fp = self.fixture(seed=True)
        issues = f"[gap] {FINDING}; [pre-existing] BG0001 the gate is slow (gate.py:1)"
        before = _snapshot(root)
        r = _record_file(root, fp, f"VERDICT: REJECT\nISSUES: {issues}\nBLOCKING: none\n",
                         "gap-only.txt")
        before["gap-only.txt"] = (root / "gap-only.txt").read_bytes()
        self.assertEqual(2, r.returncode, r.stdout)
        self.assertEqual(before, _snapshot(root))
        self.assertIn("is an APPROVE that lists them", r.stderr)
        self.assertIn(QUOTE, r.stderr)
        r = _record_file(root, fp, f"VERDICT: APPROVE\nISSUES: {issues}\nBLOCKING: none\n",
                         "approve.txt")
        self.assertEqual(0, r.returncode, r.stderr)
        self.assertEqual("APPROVE", _row(root)["verdict"].upper())

    def test_the_brief_contract_names_gap_and_what_blocks(self) -> None:
        """AC3, read from the brief's own text, never the constant. Mutants: the [gap] line
        deleted; 'or a wording point in' cut; 'behaviour' cut from [new]; 'never holds the gate'
        cut; the APPROVE clause cut; [gap] dropped from the splitting sentence; the BLOCKING
        clause cut; the APPROVE clause wrapped to open a line with VERDICT:."""
        root, _fp = self.fixture()
        out = _brief(root).stdout
        start = out.index("The VERDICT block, in EXACTLY this form")
        contract = out[start:out.index("RULINGS:", start)]
        self.assertEqual([], critic._VERDICT_LINE.findall(contract),
                         "a contract line reads as a verdict line when echoed")
        lines = contract.splitlines()

        def fold(text: str) -> str:
            return " ".join(text.split()).lower()

        def section(tag: str) -> str:
            """A tag's line and its continuation lines, up to the next line that opens with a
            tag, `e.g.` or `BLOCKING:`, so a tag quoted inside a line never cuts it."""
            out_lines: list[str] = []
            for line in lines:
                head = line.strip()
                if out_lines and (head.startswith(TAGS) or head.startswith(("e.g.", "BLOCKING:"))):
                    break
                if out_lines or head.startswith(tag):
                    out_lines.append(head)
            self.assertTrue(out_lines, f"the contract has no {tag} line")
            return fold(" ".join(out_lines))

        for tag in TAGS:
            self.assertTrue(section(tag).startswith(tag))
        gap = section("[gap]")
        for phrase in ("test-thoroughness gap", "a surviving mutant", "an unpinned sentence or "
                       "branch", "wording point", "a docstring, help page or changelog fragment",
                       "never holds the gate", "verdict: approve", "over wrong code is [new]"):
            self.assertIn(phrase, gap, f"the [gap] line does not say {phrase!r}")
        self.assertIn("a behaviour defect", section("[new]"))
        folded = fold(contract)
        at = folded.index("always starts a new finding")
        splitting = folded[max(folded.rfind("> ", 0, at), folded.rfind(". ", 0, at)):
                           folded.index(". ", at)]
        self.assertIn("[gap]", splitting, "the splitting sentence does not name [gap]")
        blocking = fold(contract[contract.index("\nBLOCKING:"):])
        self.assertIn("only [regression] and [new] findings can block, never a [gap]", blocking)
        self.assertEqual([], critic.neutrality_violations(out))


class GapHistoryTests(unittest.TestCase):

    def test_a_brief_history_lists_no_gap_among_blocking_defects(self) -> None:
        """Design 10 of the agreed approach: `reconcile.blocking_findings` feeds the history
        section headed 'the blocking defects their reviews found', so it skips a [gap] as it
        skips a [pre-existing], in either spelling, and still lists every [new]. Mutant: the
        gap skip removed."""
        for tag in ("[gap]", "[ GAP ]"):
            with self.subTest(tag=tag):
                rows = [{"unit": UNIT, "verdict": "REJECT",
                         "issues": f"BLOCKING: [new] the widget returns 2; {tag} the docstring "
                                   f"has no test; [new] the help page is wrong"}]
                got = " | ".join(reconcile.blocking_findings(rows, UNIT))
                self.assertIn("the widget returns 2", got)
                self.assertIn("the help page is wrong", got)
                self.assertNotIn("the docstring has no test", got)


if __name__ == "__main__":
    unittest.main()
