"""changelog.py - per-unit fragments composed deterministically (US0188/CR0315).

The honesty properties: compose is idempotent (fragments are consumed), a
malformed fragment is refused naming the file, a stray fragment fails a release
(never silently dropped from a cut), and a fragment satisfies the
changelog-empty documentation check.
"""
import contextlib
import io
import os
import pathlib
import re
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import loader  # noqa: E402

changelog = loader.load_script("changelog")

BASE = """# Changelog

## [Unreleased]

### Added

- an existing entry

## [4.1.0] - 2026-07-14

### Fixed

- old release content
"""


def _repo(tmp, changelog_text=BASE, fragments=()):
    root = pathlib.Path(tmp)
    (root / "CHANGELOG.md").write_text(changelog_text, encoding="utf-8")
    d = root / "changelog.d"
    d.mkdir(exist_ok=True)
    for name, body in fragments:
        (d / name).write_text(body, encoding="utf-8")
    return root


FRAG_ADDED = "<!-- section: Added -->\n- **New thing (US0001).** It does a thing.\n"
FRAG_CHANGED = "<!-- section: Changed -->\n- **Altered thing (US0002).** Different now.\n"


class ComposeTests(unittest.TestCase):
    def test_compose_groups_into_existing_and_new_sections(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = _repo(tmp, fragments=[("US0001.md", FRAG_ADDED),
                                         ("US0002.md", FRAG_CHANGED)])
            r = changelog.compose(root, apply=True)
            self.assertEqual(r["composed"], 2)
            text = (root / "CHANGELOG.md").read_text(encoding="utf-8")
            unreleased = text.split("## [4.1.0]")[0]
            self.assertIn("- **New thing (US0001).**", unreleased)
            self.assertIn("### Changed", unreleased)          # section created
            self.assertIn("- **Altered thing (US0002).**", unreleased)
            self.assertIn("- an existing entry", unreleased)  # never clobbered
            self.assertNotIn("US0001", text.split("## [4.1.0]")[1])  # not in old releases

    def test_entry_lands_under_its_declared_preexisting_section(self):
        # kills the bottom-of-[Unreleased] append mutant: the fragment declares the
        # FIRST section (Added), so a bottom-append would land it in the LAST block -
        # the assertions distinguish insert-under-heading from append (the first
        # version of this test targeted the last section and was vacuous: the
        # critic ran the mutant and 11/11 stayed green)
        two_sections = ("# Changelog\n\n## [Unreleased]\n\n### Added\n\n- existing added\n\n"
                        "### Fixed\n\n- existing fixed\n\n## [4.1.0] - 2026-07-14\n\n- x\n")
        with tempfile.TemporaryDirectory() as tmp:
            root = _repo(tmp, changelog_text=two_sections,
                         fragments=[("f.md", "<!-- section: Added -->\n- **the addition.**\n")])
            changelog.compose(root, apply=True)
            text = (root / "CHANGELOG.md").read_text(encoding="utf-8")
            added_block = text.split("### Added", 1)[1].split("### Fixed", 1)[0]
            self.assertIn("- **the addition.**", added_block)
            fixed_block = text.split("### Fixed", 1)[1].split("## [4.1.0]", 1)[0]
            self.assertNotIn("the addition", fixed_block)

    def test_mixed_good_and_bad_fragments_all_survive_refusal(self):
        # kills the consume-before-validate mutant: the good sibling must NOT be
        # destroyed (or composed) when a bad fragment refuses the run
        with tempfile.TemporaryDirectory() as tmp:
            # the good fragment SORTS FIRST (a- < z-): an interleaved parse+unlink
            # mutant consumes it before hitting the bad one - the ordering is the test
            root = _repo(tmp, fragments=[("a-good.md", FRAG_ADDED),
                                         ("z-bad.md", "no marker here\n")])
            with self.assertRaises(changelog.FragmentError):
                changelog.compose(root, apply=True)
            self.assertEqual((root / "CHANGELOG.md").read_text(encoding="utf-8"), BASE)
            self.assertTrue((root / "changelog.d" / "a-good.md").exists())
            self.assertTrue((root / "changelog.d" / "z-bad.md").exists())

    def test_compose_is_idempotent(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = _repo(tmp, fragments=[("US0001.md", FRAG_ADDED)])
            changelog.compose(root, apply=True)
            first = (root / "CHANGELOG.md").read_text(encoding="utf-8")
            r2 = changelog.compose(root, apply=True)
            self.assertEqual(r2["composed"], 0)
            self.assertEqual((root / "CHANGELOG.md").read_text(encoding="utf-8"), first)

    def test_fragments_are_consumed(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = _repo(tmp, fragments=[("US0001.md", FRAG_ADDED)])
            changelog.compose(root, apply=True)
            self.assertEqual(list((root / "changelog.d").glob("*.md")), [])

    def test_malformed_fragment_refused_naming_the_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = _repo(tmp, fragments=[("bad.md", "- entry with no section marker\n")])
            with self.assertRaises(changelog.FragmentError) as ctx:
                changelog.compose(root, apply=True)
            self.assertIn("bad.md", str(ctx.exception))
            # nothing was written or consumed on refusal
            self.assertEqual((root / "CHANGELOG.md").read_text(encoding="utf-8"), BASE)
            self.assertTrue((root / "changelog.d" / "bad.md").exists())

    def test_unknown_section_refused(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = _repo(tmp, fragments=[
                ("odd.md", "<!-- section: Sparkles -->\n- glitter\n")])
            with self.assertRaises(changelog.FragmentError) as ctx:
                changelog.compose(root, apply=True)
            self.assertIn("Sparkles", str(ctx.exception))


def _unreleased_section(root, heading):
    """The body of `heading` inside [Unreleased], from the line after it to the next heading."""
    text = (root / "CHANGELOG.md").read_text(encoding="utf-8")
    unreleased = text.split("## [Unreleased]", 1)[1].split("\n## [", 1)[0]
    return unreleased.split(heading + "\n", 1)[1].split("\n### ", 1)[0]


class ComposeBulletTests(unittest.TestCase):
    """Every fragment starts its own top-level bullet. A fragment written as prose used to fold
    as written, so a bullet folded above it absorbed it as a lazy continuation line and the
    released section held fewer bullets than it had entries."""

    def test_a_prose_fragment_lands_as_its_own_bullet_with_its_lines_indented(self):
        prose = ("<!-- section: Added -->\n\nA prose entry with no bullet,\n"
                 "wrapped onto a second line (US0003).\n")
        with tempfile.TemporaryDirectory() as tmp:
            root = _repo(tmp, fragments=[("US0003.md", prose)])
            changelog.compose(root, apply=True)
            self.assertEqual(_unreleased_section(root, "### Added"),
                             "\n- A prose entry with no bullet,\n"
                             "  wrapped onto a second line (US0003).\n- an existing entry\n")

    def test_no_bullet_runs_into_a_prose_neighbour_above_or_below_it(self):
        # the prose fragments sort first and last, so one creates the section and one lands
        # above the bullet: the old fold read the first as a lazy continuation of the bullet
        # and left the last a bare paragraph under the heading
        frags = [("a-prose.md", "<!-- section: Fixed -->\n\nFirst prose fix\nthat wraps (BG0001).\n"),
                 ("b-bullet.md", "<!-- section: Fixed -->\n\n- Bullet fix (BG0002).\n"),
                 ("c-prose.md", "<!-- section: Fixed -->\n\nSecond prose fix (BG0003).\n")]
        with tempfile.TemporaryDirectory() as tmp:
            root = _repo(tmp, fragments=frags)
            changelog.compose(root, apply=True)
            fixed = _unreleased_section(root, "### Fixed")
            self.assertEqual(fixed, "\n- Second prose fix (BG0003).\n- Bullet fix (BG0002).\n"
                                    "- First prose fix\n  that wraps (BG0001).\n")
            self.assertEqual(len(re.findall(r"^- ", fixed, re.M)), len(frags))

    def test_a_fragment_that_opens_with_a_bullet_folds_byte_for_byte_unchanged(self):
        for marker in ("-", "*", "+"):
            entry = (f"{marker} **Bold lead (US0004).** A first line\n"
                     "lazy continuation at column zero\n  - a nested item\n\n"
                     "  A second paragraph.")
            with self.subTest(marker=marker), tempfile.TemporaryDirectory() as tmp:
                root = _repo(tmp, fragments=[
                    ("US0004.md", f"<!-- section: Added -->\n\n{entry}\n")])
                changelog.compose(root, apply=True)
                self.assertEqual(_unreleased_section(root, "### Added"),
                                 f"\n{entry}\n- an existing entry\n")

    def test_a_first_line_that_only_looks_like_a_bullet_still_gets_one(self):
        for first in ("**Bold lead.** It reads as prose", "-not a list item", "`--flag` now"):
            with self.subTest(first=first), tempfile.TemporaryDirectory() as tmp:
                root = _repo(tmp, fragments=[
                    ("US0005.md", f"<!-- section: Added -->\n\n{first}\nand wraps.\n")])
                changelog.compose(root, apply=True)
                self.assertEqual(_unreleased_section(root, "### Added"),
                                 f"\n- {first}\n  and wraps.\n- an existing entry\n")

    def test_a_prose_paragraph_break_is_indented_under_its_bullet_with_no_trailing_space(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = _repo(tmp, fragments=[(
                "US0006.md",
                "<!-- section: Added -->\n\nPara one\nwraps.\n  \nPara two.\n    indented code\n")])
            changelog.compose(root, apply=True)
            self.assertEqual(_unreleased_section(root, "### Added"),
                             "\n- Para one\n  wraps.\n\n  Para two.\n      indented code\n"
                             "- an existing entry\n")

    def test_a_prose_bullet_keeps_its_retired_flags_block_at_the_section_end(self):
        clog = ("# Changelog\n\n## [Unreleased]\n\n### Fixed\n\n- existing fixed\n\n"
                "## [4.1.0] - 2026-07-14\n\n- x\n")
        block = ("#### Retired flags\n\n| Flag | Replacement |\n| --- | --- |\n"
                 "| `--old` | `--new` |")
        with tempfile.TemporaryDirectory() as tmp:
            root = _repo(tmp, changelog_text=clog, fragments=[(
                "BG0005.md", f"<!-- section: Fixed -->\n\nA prose fix that\nretires a flag.\n\n"
                             f"{block}\n")])
            changelog.compose(root, apply=True)
            self.assertEqual(_unreleased_section(root, "### Fixed"),
                             "\n- A prose fix that\n  retires a flag.\n- existing fixed\n\n"
                             f"{block}\n")


class ComposeReleaseGateTests(unittest.TestCase):
    """BG0295: compose is the RELEASE-time action, and folding CONSUMES the whole pending set. Run
    out of habit while adding one fragment it destroyed 115 others, silently. So it is dry-run by
    default and only consumes with --apply."""

    def test_a_bare_compose_consumes_nothing(self):
        """AC1. compose without --apply reports what it would fold and touches nothing - the
        pending fragments and CHANGELOG both survive."""
        with tempfile.TemporaryDirectory() as tmp:
            root = _repo(tmp, fragments=[("US0001.md", FRAG_ADDED), ("US0002.md", FRAG_CHANGED)])
            before = (root / "CHANGELOG.md").read_text(encoding="utf-8")
            r = changelog.compose(root)                    # no apply
            self.assertFalse(r["applied"])
            self.assertEqual(r["would_compose"], 2)
            self.assertEqual(r["composed"], 0)
            self.assertEqual((root / "CHANGELOG.md").read_text(encoding="utf-8"), before)
            self.assertTrue((root / "changelog.d" / "US0001.md").exists())
            self.assertTrue((root / "changelog.d" / "US0002.md").exists())

    def test_apply_is_required_to_fold_and_consume(self):
        """AC2. Only --apply folds and deletes; a bare run leaves the fragment for the apply run to
        find, so the two forms are distinct and the destructive one is opt-in."""
        with tempfile.TemporaryDirectory() as tmp:
            root = _repo(tmp, fragments=[("US0001.md", FRAG_ADDED)])
            changelog.compose(root)                        # dry run
            self.assertTrue((root / "changelog.d" / "US0001.md").exists())   # survived
            r = changelog.compose(root, apply=True)
            self.assertTrue(r["applied"])
            self.assertEqual(r["composed"], 1)
            self.assertFalse((root / "changelog.d" / "US0001.md").exists())  # now consumed
            self.assertIn("New thing (US0001)",
                          (root / "CHANGELOG.md").read_text(encoding="utf-8"))

    def test_cli_defaults_to_dry_run(self):
        """The CLI a habit reaches for consumes nothing without --apply, and says so."""
        with tempfile.TemporaryDirectory() as tmp:
            root = _repo(tmp, fragments=[("US0001.md", FRAG_ADDED)])
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                rc = changelog.main(["compose", "--root", str(root)])
            self.assertEqual(rc, 0)
            self.assertIn("would compose", out.getvalue())
            self.assertIn("--apply", out.getvalue())
            self.assertTrue((root / "changelog.d" / "US0001.md").exists())   # untouched


class StrayFragmentTests(unittest.TestCase):
    def test_check_lists_stray_fragments(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = _repo(tmp, fragments=[("US0001.md", FRAG_ADDED)])
            strays = changelog.check(root)
            self.assertEqual([p.name for p in strays], ["US0001.md"])

    def test_release_gate_lane_blocks_on_strays(self):
        gate = loader.load_script("gate")
        with tempfile.TemporaryDirectory() as tmp:
            root = _repo(tmp, fragments=[("US0001.md", FRAG_ADDED)])
            r = gate._changelog_fragments(str(root))
            self.assertEqual(r["count"], 1)
            self.assertTrue(r["blocking"])
            self.assertIn("US0001.md", r["detail"])
            (root / "changelog.d" / "US0001.md").unlink()
            r = gate._changelog_fragments(str(root))
            self.assertEqual(r["count"], 0)


class FragmentCoverageTests(unittest.TestCase):
    def test_fragment_satisfies_changelog_empty_check(self):
        dc = loader.load_script("doc_coverage")
        empty_changelog = "# Changelog\n\n## [Unreleased]\n\n## [4.1.0] - 2026-07-14\n\n- x\n"
        with tempfile.TemporaryDirectory() as tmp:
            root = _repo(tmp, changelog_text=empty_changelog,
                         fragments=[("US0001.md", FRAG_ADDED)])
            self.assertFalse(dc._changelog_unreleased_empty(root))

    def test_empty_with_no_fragments_still_fails(self):
        dc = loader.load_script("doc_coverage")
        empty_changelog = "# Changelog\n\n## [Unreleased]\n\n## [4.1.0] - 2026-07-14\n\n- x\n"
        with tempfile.TemporaryDirectory() as tmp:
            root = _repo(tmp, changelog_text=empty_changelog)
            self.assertTrue(dc._changelog_unreleased_empty(root))


class StructureCheckTests(unittest.TestCase):
    """US0330: a structural check over CHANGELOG.md's OWN [Unreleased] headings catches the
    shapes a bad hand-insert produces - out of canonical order, repeated inside the release,
    or empty - and passes a well-formed file. Scoped to [Unreleased]: released history is
    frozen and hand-editable, so it is not policed."""

    def _errs(self, tmp, changelog_text):
        root = pathlib.Path(tmp)
        (root / "CHANGELOG.md").write_text(changelog_text, encoding="utf-8")
        return changelog.structure_errors(root)

    def test_subsections_out_of_canonical_order_fail(self):
        # Fixed above Added: the canonical order is Added(1) before Fixed(5), so Added is the
        # heading out of place. The message names the release, the out-of-order heading and
        # the expected order.
        text = ("# Changelog\n\n## [Unreleased]\n\n"
                "### Fixed\n\n- a fix\n\n"
                "### Added\n\n- an addition\n\n"
                "## [4.1.0] - 2026-07-14\n\n### Fixed\n\n- old\n")
        with tempfile.TemporaryDirectory() as tmp:
            errs = self._errs(tmp, text)
            self.assertTrue(any("out of canonical order" in e for e in errs), errs)
            joined = " ".join(errs)
            self.assertIn("### Added", joined)          # the out-of-place heading
            self.assertIn("### Fixed", joined)          # what it follows
            self.assertIn("[Unreleased]", joined)       # the release named
            self.assertIn("Added, Changed", joined)     # the expected order spelled out
        # the same release with the headings the right way round is clean (the fault is the
        # order, not the presence of two headings)
        ok_text = ("# Changelog\n\n## [Unreleased]\n\n"
                   "### Added\n\n- an addition\n\n"
                   "### Fixed\n\n- a fix\n\n"
                   "## [4.1.0] - 2026-07-14\n\n### Fixed\n\n- old\n")
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(self._errs(tmp, ok_text), [])

    def test_a_repeated_subsection_in_one_release_fails_naming_both_lines(self):
        # two `### Added` headings inside [Unreleased] - the exact incident shape, under which
        # every entry after the second heading reads as belonging to it.
        text = ("# Changelog\n\n## [Unreleased]\n\n"      # lines 1-3
                "### Added\n\n- first entry\n\n"          # ### Added at line 5
                "### Added\n\n- second entry\n\n"         # ### Added at line 9
                "## [4.1.0] - 2026-07-14\n\n### Fixed\n\n- old\n")
        with tempfile.TemporaryDirectory() as tmp:
            errs = self._errs(tmp, text)
            self.assertEqual(len(errs), 1, errs)         # ONLY the repeat, not a spurious order fault
            self.assertIn("repeated", errs[0])
            self.assertIn("5 and 9", errs[0])            # both occurrences, by file line number
            self.assertIn("[Unreleased]", errs[0])

    def test_an_empty_subsection_fails_and_a_well_formed_release_passes(self):
        # a `### Added` heading carrying no entry before the next heading -> empty.
        empty = ("# Changelog\n\n## [Unreleased]\n\n"
                 "### Added\n\n"                          # no entry before the next heading
                 "### Fixed\n\n- a fix\n\n"
                 "## [4.1.0] - 2026-07-14\n\n### Fixed\n\n- old\n")
        well_formed = ("# Changelog\n\n## [Unreleased]\n\n"
                       "### Added\n\n- an addition\n\n"
                       "### Fixed\n\n- a fix\n\n"
                       "## [4.1.0] - 2026-07-14\n\n### Fixed\n\n- old\n")
        with tempfile.TemporaryDirectory() as tmp:
            errs = self._errs(tmp, empty)
            self.assertTrue(any("empty" in e for e in errs), errs)
            self.assertIn("### Added", " ".join(errs))
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(self._errs(tmp, well_formed), [])   # discriminates, never blanket-refuses

    def test_compose_output_still_passes_the_structural_check(self):
        # compose CREATES a missing heading; the ordering rule must bind the writer too, or
        # compose and its own check end in a standoff. Two created sections exercise both
        # directions: Security must land AFTER Fixed (kills a head-insert), Breaking must land
        # BEFORE Added (kills an end-append).
        base = ("# Changelog\n\n## [Unreleased]\n\n"
                "### Added\n\n- existing added\n\n"
                "### Fixed\n\n- existing fixed\n\n"
                "## [4.1.0] - 2026-07-14\n\n- x\n")
        with tempfile.TemporaryDirectory() as tmp:
            root = _repo(tmp, changelog_text=base, fragments=[
                ("a-security.md", "<!-- section: Security -->\n- **a security fix.**\n"),
                ("b-breaking.md", "<!-- section: Breaking -->\n- **a breaking change.**\n")])
            self.assertEqual(changelog.structure_errors(root), [])   # sound before compose
            changelog.compose(root, apply=True)
            self.assertEqual(changelog.structure_errors(root), [])   # and still sound after
            text = (root / "CHANGELOG.md").read_text(encoding="utf-8")
            unreleased = text.split("## [4.1.0]")[0]
            order = re.findall(r"^### ([A-Za-z]+)\s*$", unreleased, re.M)
            self.assertEqual(order, ["Breaking", "Added", "Fixed", "Security"])


sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import brief_text  # noqa: E402 - output without its fence lines
SCRIPT = pathlib.Path(__file__).resolve().parents[1] / "changelog.py"


def _cli(*args):
    """The shipped entry point, in a fresh interpreter - never the library behind it."""
    return brief_text.run([sys.executable, str(SCRIPT), *args], capture_output=True, text=True,
                          check=False, timeout=120,
                          env=dict(os.environ, PYTHONDONTWRITEBYTECODE="1"))


#: One fragment of EACH shape compose refuses: no marker, an unknown section, a marker with no
#: entry text after it, and an empty file.
MALFORMED = (
    ("BG0101.md", "### Fixed\n- a heading where the marker belongs\n"),
    ("BG0102.md", "<!-- section: Misc -->\n- a section compose does not know\n"),
    ("BG0103.md", "<!-- section: Fixed -->\n\n"),
    ("BG0104.md", ""),
)


class FragmentShapeCheckTests(unittest.TestCase):
    """Nothing opened a fragment until the release cut, where compose refuses the WHOLE fold on
    the first bad one - 59 of 119 had drifted past it. `shape` runs compose's own parser over
    every fragment and names all of them, and is silent about the well-formed."""

    def _compose_message(self, name, body):
        """What `changelog.py compose` prints for this fragment ALONE, from its fragment name
        onward. The split point is the fragment's name, which this test chose, so compose's own
        prefix is read from compose rather than retyped here."""
        with tempfile.TemporaryDirectory() as tmp:
            root = _repo(tmp, fragments=[(name, body)])
            r = _cli("compose", "--root", str(root))
            self.assertEqual(r.returncode, 2,
                             f"compose did not refuse {name}, so it is no malformed fragment:\n"
                             f"{r.stdout}{r.stderr}")
            line = r.stderr.strip()
            self.assertIn(f"{name}: ", line)
            return line[line.index(f"{name}: "):]

    def test_every_malformed_shape_is_named_with_composes_own_message(self):
        """MUTANTS: parse with a bare `_MARKER.match` on the first line (an unknown section, an
        entry-less marker and an empty file then pass); skip a fragment on `FragmentError`;
        stop at the first one, as compose does; print the verb's own wording in place of the
        `FragmentError` text. Each leaves at least one of the four expected messages absent."""
        expected = {name: self._compose_message(name, body) for name, body in MALFORMED}
        self.assertEqual(len(set(expected.values())), 4, expected)
        with tempfile.TemporaryDirectory() as tmp:
            root = _repo(tmp, fragments=MALFORMED)
            r = _cli("shape", "--root", str(root))
            out = r.stdout + r.stderr
            self.assertEqual(r.returncode, 1, out)
            lines = [ln.rstrip() for ln in out.splitlines()]
            for name, message in expected.items():
                with self.subTest(fragment=name):
                    self.assertTrue(any(ln.endswith(message) for ln in lines),
                                    f"{name} is not named with compose's own message "
                                    f"{message!r}:\n{out}")
            # No stray listing satisfies this: `check` names every pending fragment and prints
            # none of compose's messages, which is why the messages are what is asserted.
            listing = _cli("check", "--root", str(root))
            self.assertEqual(listing.returncode, 1)
            for message in expected.values():
                self.assertNotIn(message, listing.stdout + listing.stderr)

    def test_only_the_malformed_fragment_is_named_in_a_mixed_tree(self):
        """MUTANTS: name every path handed in once any one raises (the good one is then named
        beside the bad); exit 1 whenever `check()` returns a path, the stray rule (a tree of
        good fragments then refuses). The all-good tree carries a lower-case marker compose
        accepts, so a stricter re-implemented parser refuses it here."""
        with tempfile.TemporaryDirectory() as tmp:
            root = _repo(tmp, fragments=[("US0201.md", FRAG_ADDED),
                                         ("BG0202.md", "- a bare bullet, no marker\n")])
            r = _cli("shape", "--root", str(root))
            out = r.stdout + r.stderr
            self.assertEqual(r.returncode, 1, out)
            self.assertIn("BG0202.md", out)
            self.assertNotIn("US0201", out)
        good = [("US0301.md", FRAG_ADDED), ("US0302.md", FRAG_CHANGED),
                ("BG0303.md", "<!-- section: fixed -->\n- **A repair (BG0303).** Mended.\n")]
        with tempfile.TemporaryDirectory() as tmp:
            root = _repo(tmp, fragments=good)
            # the positive control on the fixture itself: compose folds every one of these
            self.assertEqual(_cli("compose", "--root", str(root)).returncode, 0)
            r = _cli("shape", "--root", str(root))
            out = r.stdout + r.stderr
            self.assertEqual(r.returncode, 0, out)
            for name, _body in good:
                self.assertNotIn(name.removesuffix(".md"), out)


class ParallelLaneRuleTests(unittest.TestCase):
    """US0536/US0537. `[Unreleased]` is ONE region of ONE file. Two lanes owing a changelog
    entry both edit it, and the collision surfaces as a merge conflict in the paperwork rather
    than in the work - a lane then spends its time resolving a conflict about a sentence."""

    BEFORE = ("# CL\n\n## [Unreleased]\n\n### Fixed\n\n- one thing\n\n"
              "## [1.0]\n\n- old\n")

    def test_a_fragment_is_accepted_and_a_hand_edit_is_refused(self) -> None:
        # Lane A writes a fragment: CHANGELOG.md is untouched, so nothing is refused.
        self.assertIsNone(changelog.unreleased_hand_edit(self.BEFORE, self.BEFORE))
        # Lane B hand-edits [Unreleased]: refused.
        after = self.BEFORE.replace("- one thing", "- one thing\n- a hand-added line")
        refusal = changelog.unreleased_hand_edit(self.BEFORE, after)
        self.assertIsNotNone(refusal)

    def test_the_refusal_names_the_fragment_command(self) -> None:
        """A refusal that says only what the author did wrong sends them to a reference page
        to find out what to do instead."""
        after = self.BEFORE.replace("- one thing", "- one thing\n- a hand-added line")
        refusal = changelog.unreleased_hand_edit(self.BEFORE, after)
        self.assertIn("changelog.d/", refusal)
        self.assertIn("section:", refusal)
        self.assertIn("compose", refusal)

    def test_an_edit_to_a_RELEASED_section_is_not_refused(self) -> None:
        """The rule is about the machine-managed region. Released history stays hand-editable,
        so a correction to a published section must not be caught by this."""
        after = self.BEFORE.replace("- old", "- old, corrected")
        self.assertIsNone(changelog.unreleased_hand_edit(self.BEFORE, after))

    def test_a_changelog_with_no_unreleased_section_refuses_nothing(self) -> None:
        plain = "# CL\n\n## [1.0]\n\n- old\n"
        self.assertIsNone(changelog.unreleased_hand_edit(plain, plain + "- more\n"))

    def test_the_doctrine_states_the_fragment_path_as_the_rule_for_a_lane(self) -> None:
        """US0536. The guidance said 'ship the paperwork in the same commit' and left HOW to a
        reader's judgement, so an author following it reasonably reached for [Unreleased]."""
        import pathlib
        doc = (pathlib.Path(__file__).resolve().parents[2]
               / "reference-doctrine.md").read_text(encoding="utf-8")
        self.assertIn("fragment", doc.lower())
        self.assertIn("changelog.d/", doc)
        self.assertIn("release step", doc.lower())


if __name__ == "__main__":
    unittest.main()
