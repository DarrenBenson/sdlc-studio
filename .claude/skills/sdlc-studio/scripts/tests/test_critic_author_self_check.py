"""US1087: `critic.py brief` tells the author, before the brief, the self-check to run.

The section goes to stderr, so the brief on stdout, the one a reviewer reads from a file, and its
fingerprint are unchanged. It names the claim-inventory surfaces the self-check record accepts
(the commit message, each prose surface the brief's claim inventory names, each page and each
changelog fragment the unit's Affects declares; BG1591)
and the unit's declared test files as mutation-pass targets, and its instructions are the brief's
own claim-inventory text and its practice to mutate the author's tests, never a restatement.

AC1 and AC2 drive `critic.py brief` through its entry point in a throwaway project. AC2's
`CLAIM_SURFACES` case and AC3 call the section's builder in-process, because they change the
module's texts to see the section follow.
"""
# test-census-subject: .claude/skills/sdlc-studio/scripts/critic.py
from __future__ import annotations

import re
import subprocess
import sys
import tempfile
import unittest
import unittest.mock
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gitutil  # noqa: E402
import loader  # noqa: E402

SCRIPTS = Path(__file__).resolve().parent.parent
CRITIC = SCRIPTS / "critic.py"
critic = loader.load_script("critic")

HEADING = "AUTHOR SELF-CHECK"


def _write(root: Path, rel: str, body: str) -> None:
    path = root / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(body, encoding="utf-8")


def _project(root: Path, unit: str, affects: str) -> None:
    """A unit with the given Affects and a QA seat card, in a throwaway project."""
    _write(root, "src/widget.py", "def w():\n    return 1\n")
    _write(root, "tests/test_widget.py", "def test_w():\n    assert True\n")
    _write(root, "sdlc-studio/personas/seats/qa.md", "<!-- role: qa -->\n# Sam - QA amigo\n\ncharter\n\n## Lens\n\nx\n\n## Pushes Back When\n\nx\n\n## Shadow\n\nx\n")
    kind = "bugs" if unit.startswith("BG") else "stories"
    _write(root, f"sdlc-studio/{kind}/{unit}-widget.md",
           f"# {unit}: widget\n\n> **Status:** Review\n> **Points:** 2\n> **Epic:** EP0001\n"
           f"> **Affects:** {affects}\n\n## Acceptance Criteria\n\n### AC1: works\n"
           "- **Verify:** shell true\n")


def _brief(root: Path, unit: str, *extra: str, tier: str = "full") -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, "-B", str(CRITIC), "brief", "--unit", unit, "--seat",
                           "qa", "--tier", tier, *extra, "--root", str(root)],
                          capture_output=True, text=True, timeout=300, env=gitutil.git_env(),
                          check=False)


def _section(stderr: str) -> str:
    """The author self-check section of a brief's stderr, from its heading to the next blank
    line that precedes the tier footer."""
    start = stderr.find(HEADING)
    assert start >= 0, f"no {HEADING} section on stderr:\n{stderr}"
    end = stderr.find("review tier:", start)
    return stderr[start:end if end > 0 else None]


def _line(section: str, prefix: str) -> str:
    """The one line of the section that starts with `prefix`, stripped."""
    found = [ln.strip() for ln in section.splitlines() if ln.strip().startswith(prefix)]
    assert len(found) == 1, f"{len(found)} lines start with {prefix!r}:\n{section}"
    return found[0]


def _given(section: str, label: str) -> str:
    """What the section's fenced block gives after `label:`, or "" where it gives no such line."""
    return next((ln.removeprefix(f"{label}: ") for ln in section.splitlines()
                 if ln.startswith(f"{label}: ")), "")


class AuthorStepsTests(unittest.TestCase):

    def test_the_steps_go_to_stderr_and_the_brief_is_unchanged(self) -> None:
        """AC1. Mutants: the section printed to stdout, inside the brief a reviewer reads from a
        file, which also moves the brief's fingerprint; the `--rejoinder` path, the brief for a
        repair, left without the section; the section printed after the tier footer instead of
        before it, on either path (M9)."""
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            _project(root, "US0101", "src/widget.py, tests/test_widget.py, changelog.d/US0101.md")
            r = _brief(root, "US0101")
            self.assertEqual(0, r.returncode, r.stderr)
            _section(r.stderr)
            self.assertNotIn(HEADING, r.stdout)
            # The whole of stdout is the brief and its verdict file lines (US1011) and nothing
            # else, so no part of the section can reach it; a line-by-line search would trip on
            # the brief's own claim inventory and practices, which the section quotes by design.
            brief = critic.brief(root, "US0101", "qa", "full")
            self.assertEqual(brief + "\n", critic.strip_verdict_file(r.stdout),
                             "stdout carries more than the brief")
            expected = critic.brief_fingerprint(brief)
            self.assertIn(f"brief fingerprint: {expected}", r.stderr,
                          "the printed brief no longer fingerprints as critic.brief() does")
            self.assertLess(r.stderr.find(HEADING), r.stderr.find("review tier:"),
                            "the first-round section is not printed before the tier footer")
            prior = root / "verdict.txt"
            prior.write_text("VERDICT: REJECT\nISSUES: [new] blocking: w returns 1 (src/widget.py:2)\n",
                             encoding="utf-8")
            again = _brief(root, "US0101", "--rejoinder", str(prior))
            self.assertEqual(0, again.returncode, again.stderr)
            self.assertNotIn(HEADING, again.stdout)
            self.assertIn(HEADING, again.stderr, "the rejoinder brief carries no self-check")
            self.assertLess(again.stderr.find(HEADING), again.stderr.find("review tier:"),
                            "the rejoinder section is not printed before the tier footer")

    def test_the_lead_is_true_at_the_light_tier(self) -> None:
        """AC1. Mutant: the section's lead restored to "The reviewer runs the two passes below on
        this unit", which a light-tier brief makes false, because it carries no claim inventory.
        The lead tells the author to run both passes, and names the reviewer only for the full
        tier."""
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            _project(root, "US0105", "src/widget.py, tests/test_widget.py")
            light = _brief(root, "US0105", tier="light")
            self.assertEqual(0, light.returncode, light.stderr)
            self.assertNotIn("CLAIM INVENTORY", light.stdout,
                             "the light brief carries a claim inventory, so the premise is gone")
            full = _brief(root, "US0105")
            self.assertIn("CLAIM INVENTORY", full.stdout, "control: the full brief carries one")
            lead = _section(light.stderr).splitlines()[1]
            self.assertIn("Run the two passes below first", lead)
            for sentence in re.split(r"(?<=\.)\s+", lead):
                if re.search(r"\breviewer\b", sentence):
                    with self.subTest(sentence=sentence[:60]):
                        self.assertIn("full review tier", sentence,
                                      "the lead tells a light-tier author the reviewer runs "
                                      "passes the light brief does not carry")

    def test_the_steps_name_the_units_surfaces_and_tests(self) -> None:
        """AC2. Mutants: the fragment taken as changelog.d/<id>.md, which misses a carried bug's
        fragment; the surfaces typed rather than read from CLAIM_SURFACES, or one of them left
        out of step 1's list; the mutation targets taken from anything but the unit's declared
        test files; the mutation line keyed on the fragments, or the fragment line on the tests,
        which only a unit declaring one and not the other can tell apart; the brief's
        instruction, which counts "all four" surfaces, printed under step 1's longer list
        without naming the four it counts."""
        opening = " ".join(critic._CLAIM_INVENTORY_BLOCK.split("\n", 1)[1].split())[:40]
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            _project(root, "BG0900", "src/widget.py, tests/test_widget.py, changelog.d/US0800.md")
            section = _section(_brief(root, "BG0900").stderr)
            self.assertEqual("changelog.d/US0800.md", _given(section, "Changelog fragments"),
                             "the declared fragment is not named")
            self.assertNotIn("changelog.d/BG0900.md", section, "a fragment was invented from the id")
            listed = _line(section, "1. Claim inventory")
            self.assertIn("commit message", listed)
            self.assertIn("each changelog fragment in the block below", listed)
            for surface in critic.CLAIM_SURFACES:
                with self.subTest(surface=surface):
                    self.assertIn(f"; {surface};", listed, "a prose surface is missing from step 1")
            instruction = next(ln for ln in section.splitlines() if opening in ln)
            scope = instruction[:instruction.index(opening)]
            for surface in critic.CLAIM_SURFACES:
                with self.subTest(scope=surface):
                    self.assertIn(surface, scope, "the brief's instruction is not scoped to the "
                                                  "surfaces it counts")
            self.assertNotIn("commit message", scope)
            self.assertNotIn("changelog.d/US0800.md", scope)
            mutation = _line(section, "2. Mutation pass")
            self.assertIn("the test files in the block below", mutation)
            self.assertEqual("tests/test_widget.py", _given(section, "Test files"),
                             "a source file was named as a mutation-pass target")
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            _project(root, "US0102", "src/widget.py")
            section = _section(_brief(root, "US0102").stderr)
            self.assertIn("declares no test file", _line(section, "2. Mutation pass"))
            self.assertIn("declares no changelog fragment", _line(section, "The unit's"))
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            _project(root, "US0106", "src/widget.py, tests/test_widget.py")
            section = _section(_brief(root, "US0106").stderr)
            self.assertEqual("2. Mutation pass, over: the test files in the block below.",
                             _line(section, "2. Mutation pass"),
                             "a unit declaring a test file and no fragment is given no target")
            self.assertEqual("tests/test_widget.py", _given(section, "Test files"))
            self.assertEqual("The unit's Affects declares no changelog fragment.",
                             _line(section, "The unit's"),
                             "a unit declaring no fragment is told it declares one")
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            _project(root, "US0107", "src/widget.py, changelog.d/US0107.md")
            section = _section(_brief(root, "US0107").stderr)
            self.assertEqual("changelog.d/US0107.md", _given(section, "Changelog fragments"))
            self.assertEqual("The unit's changelog fragments: the fragments in the block below.",
                             _line(section, "The unit's"),
                             "a unit declaring a fragment and no test file is told it has none")
            self.assertIn("declares no test file", _line(section, "2. Mutation pass"),
                          "a unit declaring no test file is given a mutation target")
        with unittest.mock.patch.object(critic, "CLAIM_SURFACES",
                                        (*critic.CLAIM_SURFACES, "release notes")):
            with tempfile.TemporaryDirectory() as d:
                root = Path(d)
                _project(root, "US0103", "src/widget.py")
                listed = _line(critic.author_self_check(root, "US0103"), "1. Claim inventory")
                self.assertIn("release notes", listed,
                              "step 1's surfaces are typed beside CLAIM_SURFACES, not read from it")

    def test_the_steps_derive_from_the_briefs_practices(self) -> None:
        """AC3. Mutant: the section's instruction typed beside the claim-inventory block and
        the practice to mutate the author's tests, rather than read from them (LL0042)."""
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            _project(root, "US0104", "src/widget.py, tests/test_widget.py")
            marker_claims = "Rule each assertion against a probe you ran (marker C7)."
            claims = critic._CLAIM_INVENTORY_BLOCK + "\n" + marker_claims
            with unittest.mock.patch.object(critic, "_CLAIM_INVENTORY_BLOCK", claims):
                self.assertIn("marker C7", critic.author_self_check(root, "US0104"))
            practice = "Mutate the author's TESTS, not only the code:"
            self.assertIn(practice, critic._REVIEW_PRACTICES_BLOCK, "the practice moved")
            marked = critic._REVIEW_PRACTICES_BLOCK.replace(
                practice, practice + " swap a clause and negate one (marker M9);", 1)
            with unittest.mock.patch.object(critic, "_REVIEW_PRACTICES_BLOCK", marked):
                self.assertIn("marker M9", critic.author_self_check(root, "US0104"))


    def test_a_mutant_the_runner_cannot_run_is_sent_to_a_worktree(self) -> None:
        """The sentence sending a mutant the runner cannot run to MUTANTS.json says where to run
        it: the lane's own worktree or a detached worktree of the repository, never a copy of
        the tests alone, which runs without the project's root conftest.py. Mutants: the place
        left out; either worktree named alone; the copy of the tests not refused; the place put
        on a line of its own, apart from the MUTANTS.json sentence. Control: a unit with no test
        file is sent nowhere, since it has no mutant to run by hand."""
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            _project(root, "US0109", "src/widget.py, tests/test_widget.py")
            r = _brief(root, "US0109")
            self.assertEqual(0, r.returncode, r.stderr)
            section = _section(r.stderr)
            line = _line(section, "CLAIMS.json lists each claim")
            sent = line[line.index("A mutant the runner cannot run goes in MUTANTS.json"):]
            self.assertNotIn(". ", sent.rstrip("."), "the place is not in the same sentence")
            for want in ("run such a mutant by hand in the lane's own worktree",
                         "or a detached worktree of the repository (`git worktree add --detach`)",
                         "never in a copy of the tests alone",
                         "the project's own test configuration (a root conftest.py)"):
                self.assertIn(want, sent)
            self.assertEqual(1, section.count("worktree add --detach"), section)
            _project(root, "US0110", "src/widget.py")
            r = _brief(root, "US0110")
            self.assertEqual(0, r.returncode, r.stderr)
            self.assertNotIn("worktree", _section(r.stderr))

    def test_a_declared_page_is_named_in_the_inventory(self) -> None:
        """BG1591 AC1: a page the unit's Affects declares, `.md` or `.mdx`, is a surface its
        claims may name, so step 1 names it. Mutant: step 1's list copied from CLAIM_SURFACES
        and the fragments, leaving the pages out."""
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            _project(root, "US0801", "docs/evidence.md, docs/guide.mdx, changelog.d/US0801.md")
            r = _brief(root, "US0801")
            self.assertEqual(0, r.returncode, r.stderr)
            section = _section(r.stderr)
            self.assertIn("; each page in the block below",
                          _line(section, "1. Claim inventory"))
            self.assertEqual("docs/evidence.md, docs/guide.mdx", _given(section, "Pages"))

    def test_the_inventory_is_read_from_claim_surfaces(self) -> None:
        """BG1591 AC2: step 1 names exactly the surfaces `claim_surfaces` returns, each read as
        `_surface_key` reads a claim's, the commit message first, then its optional surfaces
        (the prose surfaces, then the pages) and then the changelog fragments, the order step 1
        has always printed (AC3). Mutants: the list copied rather than read, so a patched
        `claim_surfaces` goes unnamed; a page or a fragment left out or named twice."""
        cases = {"US0802": "src/widget.py",
                 "US0803": "src/widget.py, docs/a.md",
                 "US0804": "docs/b.mdx",
                 "US0805": "docs/a.md, changelog.d/US0805.md"}

        def listed(root: Path, unit: str) -> list[str]:
            section = critic.author_self_check(root, unit)
            line = _line(section, "1. Claim inventory")
            body = line.removeprefix("1. Claim inventory, over: ").removesuffix(".")
            for words, label in (("each page in the block below", "Pages"),
                                 ("each changelog fragment in the block below",
                                  "Changelog fragments")):
                if words in body:
                    body = body.replace(words, _given(section, label).replace(", ", "; "))
            return [critic._surface_key(s) for s in body.split("; ")]

        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            for unit, affects in cases.items():
                with self.subTest(unit=unit):
                    _project(root, unit, affects)
                    required, optional = critic.claim_surfaces(
                        [a.strip() for a in affects.split(",")])
                    self.assertEqual([critic._surface_key(s)
                                      for s in (required[0], *optional, *required[1:])],
                                     listed(root, unit))
            real = critic.claim_surfaces

            def one_more(affects: list[str]) -> tuple[list[str], list[str]]:
                required, optional = real(affects)
                return required, [*optional, "docs/extra.md"]

            with unittest.mock.patch.object(critic, "claim_surfaces", one_more):
                self.assertIn("docs/extra.md", listed(root, "US0802"),
                              "step 1 is not read from claim_surfaces")

    def test_a_unit_declaring_no_page_prints_as_before(self) -> None:
        """BG1591 AC3, the control: no page, so step 1 reads as it always has. Mutants: the
        fragment listed again as a page; the existing surfaces reordered or renamed."""
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            _project(root, "US0802", "src/widget.py, tests/test_widget.py, changelog.d/US0802.md")
            r = _brief(root, "US0802")
            self.assertEqual(0, r.returncode, r.stderr)
            self.assertEqual("1. Claim inventory, over: the commit message; Resolutions; "
                             "docstrings; comments; CHANGELOG; each changelog fragment in the "
                             "block below.", _line(_section(r.stderr), "1. Claim inventory"))
            self.assertEqual("changelog.d/US0802.md",
                             _given(_section(r.stderr), "Changelog fragments"))
            self.assertEqual("", _given(_section(r.stderr), "Pages"))
            self.assertEqual("Rule each claim in the commit message and in each changelog "
                             "fragment the same way.", _line(_section(r.stderr), "Rule each"))

    def test_the_ruling_line_covers_the_declared_pages(self) -> None:
        """BG1591: a declared page step 1 names is ruled as the commit message and the fragments
        are, so the line that says how to rule them names the pages too, read from the
        surfaces `claim_surfaces` returns. Mutants: the pages left out of the line; the line
        keyed on the fragments, so a unit declaring pages and no fragment is told nothing of
        them; the pages counted from the Affects rather than `claim_surfaces`, so a page it
        adds goes unruled."""
        cases = {"US0801": ("docs/evidence.md, docs/guide.mdx, changelog.d/US0801.md",
                            "in the commit message, in each changelog fragment and in each "
                            "declared page"),
                 "US0806": ("src/widget.py, docs/guide.mdx",
                            "in the commit message and in each declared page"),
                 "US0807": ("src/widget.py", "in the commit message")}
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            for unit, (affects, ruled) in cases.items():
                with self.subTest(unit=unit):
                    _project(root, unit, affects)
                    r = _brief(root, unit)
                    self.assertEqual(0, r.returncode, r.stderr)
                    self.assertEqual(f"Rule each claim {ruled} the same way.",
                                     _line(_section(r.stderr), "Rule each"))
            real = critic.claim_surfaces

            def one_more(affects: list[str]) -> tuple[list[str], list[str]]:
                required, optional = real(affects)
                return required, [*optional, "docs/extra.md"]

            with unittest.mock.patch.object(critic, "claim_surfaces", one_more):
                self.assertEqual("Rule each claim in the commit message and in each declared "
                                 "page the same way.",
                                 _line(critic.author_self_check(root, "US0807"), "Rule each"))

if __name__ == "__main__":
    unittest.main()
