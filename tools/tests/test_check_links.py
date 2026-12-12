"""Unit tests for tools/check_links.py (skill-dev link checker).

Run from the repo root:
    python3 -m unittest discover -s .claude/skills/sdlc-studio/scripts/tests
"""
from __future__ import annotations

import contextlib
import importlib.util
import io
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

# tools/ lives at the repo root, six parents up from this test file.
TOOLS = Path(__file__).resolve().parents[1] / "check_links.py"
_spec = importlib.util.spec_from_file_location("check_links", TOOLS)
assert _spec and _spec.loader
check_links = importlib.util.module_from_spec(_spec)
sys.modules["check_links"] = check_links
_spec.loader.exec_module(check_links)


def _write(root: Path, rel: str, text: str) -> None:
    p = root / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf-8")


class SlugTests(unittest.TestCase):
    def test_slug_and_explicit_id_stripped(self) -> None:
        self.assertEqual(check_links.slug("Test Organisation (X)"), "test-organisation-x")
        self.assertEqual(check_links.slug("Foo {#bar}"), "foo")


class CheckTests(unittest.TestCase):
    def test_resolves_valid_and_flags_broken(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            _write(root, "a.md", "## Foo {#foo}\n\n## Plain Heading\n")
            _write(root, "b.md",
                   "see `a.md#foo` and `a.md#plain-heading` and `a.md#missing` and `c.md#x`\n")
            _write(root, "sub/e.md", "rel link `../a.md#foo`\n")  # file-relative, valid
            broken = check_links.check(root, set())
            joined = "\n".join(broken)
            self.assertIn("a.md#missing [anchor missing]", joined)
            self.assertIn("c.md#x [file missing]", joined)
            # Valid references must not be reported.
            self.assertNotIn("a.md#foo", joined)
            self.assertNotIn("a.md#plain-heading", joined)
            self.assertNotIn("../a.md#foo", joined)

    def test_allowlist_suppresses(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            _write(root, "g.md", "example `doc.md#section-name`\n")
            self.assertEqual(check_links.check(root, {"doc.md#section-name"}), [])

    def test_explicit_anchor_on_non_heading_line(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            _write(root, "a.md", "- e. Post-Wave Merge Protocol {#merge}\n")
            _write(root, "b.md", "ref `a.md#merge`\n")
            self.assertEqual(check_links.check(root, set()), [])


class RootDocsTests(unittest.TestCase):
    """The root docs (README, AGENTS, ...) sit outside the skill tree; check_root_docs must
    verify their `.md` links exist, catching a broken link the skill scan never saw."""

    def test_broken_root_doc_link_is_flagged(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root / "README.md").write_text("See [contributing](CONTRIBUTING.md).\n", encoding="utf-8")
            broken = check_links.check_root_docs(root)
            self.assertEqual(len(broken), 1)
            self.assertIn("CONTRIBUTING.md", broken[0])

    def test_resolving_root_doc_link_passes(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root / "CONTRIBUTING.md").write_text("# contributing\n", encoding="utf-8")
            (root / "README.md").write_text("See [contributing](CONTRIBUTING.md).\n", encoding="utf-8")
            self.assertEqual(check_links.check_root_docs(root), [])

    def test_anchored_root_doc_link_checks_the_file(self) -> None:
        # an anchor-carrying root-doc link is still file-checked (anchor ignored)
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root / "README.md").write_text("[x](docs/missing.md#section)\n", encoding="utf-8")
            broken = check_links.check_root_docs(root)
            self.assertEqual(len(broken), 1)
            self.assertIn("docs/missing.md", broken[0])

    def test_support_md_is_a_root_doc(self) -> None:
        # SUPPORT.md is a front-door page: a link it gives to a missing file is reported.
        self.assertIn("SUPPORT.md", check_links.ROOT_DOCS)
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root / "SUPPORT.md").write_text("Read [installing](docs/INSTALL.md).\n",
                                             encoding="utf-8")
            self.assertEqual(check_links.check_root_docs(root),
                             ["SUPPORT.md:1 -> docs/INSTALL.md [file missing]"])
            (root / "docs").mkdir()
            (root / "docs" / "INSTALL.md").write_text("# Installing\n", encoding="utf-8")
            self.assertEqual(check_links.check_root_docs(root), [])


class RootDocAnchorTests(unittest.TestCase):
    """US0952 AC4: a root doc's `CHANGELOG.md#anchor` must name a CHANGELOG heading.

    The root-docs pass checked the file only, so renaming a release heading at the cut broke
    every link into it, the release notes' among them, and nothing noticed."""

    def _repo(self, notes_anchor: str, readme_anchor: str = "600---2026-10-01") -> Path:
        root = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, root, True)
        _write(root, ".claude/skills/sdlc-studio/SKILL.md", "# Skill\n")
        _write(root, "CHANGELOG.md", "# Changelog\n\n## [6.0.0] - 2026-10-01\n\n### Breaking\n\n"
                                     "- See [the candidate](#600-rc1---2026-09-26).\n\n"
                                     "## [6.0.0-rc.1] - 2026-09-26\n\n### Added\n\n- x\n")
        _write(root, "README.md", f"See [6.0.0](CHANGELOG.md#{readme_anchor}).\n")
        _write(root, "docs/notes.md", f"# Notes\n\nIntro.\n\n[the section]"
                                      f"(../CHANGELOG.md#{notes_anchor}), under Breaking.\n")
        return root

    def _run(self, root: Path) -> tuple[int, str]:
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            rc = check_links.main(["--root", str(root / ".claude/skills/sdlc-studio"),
                                   "--repo-root", str(root)])
        return rc, out.getvalue()

    def test_a_changelog_anchor_that_resolves_nowhere_fails(self) -> None:
        """MUTANTS: the anchor pass not wired into `main`; the pass reading `docs/` only, or the
        root docs only (the release notes live in docs/); a slug that keeps the dots, so no rc
        anchor resolves; a missing CHANGELOG read as a clean pass."""
        rc, out = self._run(self._repo("600---2026-09-26"))
        self.assertEqual(1, rc, out)
        self.assertIn("docs/notes.md:5 -> CHANGELOG.md#600---2026-09-26 [anchor missing]", out)

        rc, out = self._run(self._repo("600-rc1---2026-09-26", readme_anchor="600---2026-09-26"))
        self.assertEqual(1, rc, out)
        self.assertIn("README.md:1 -> CHANGELOG.md#600---2026-09-26 [anchor missing]", out)

        root = self._repo("600-rc1---2026-09-26")
        (root / "CHANGELOG.md").unlink()
        rc, out = self._run(root)
        self.assertEqual(1, rc, out)
        self.assertIn("docs/notes.md:5 -> CHANGELOG.md#600-rc1---2026-09-26 [file missing]", out)

        rc, out = self._run(self._repo("600-rc1---2026-09-26"))
        self.assertEqual(0, rc, f"a resolving CHANGELOG anchor failed:\n{out}")

    def test_the_changelogs_own_anchors_are_read_too(self) -> None:
        """The composed Breaking lead links its own file's rc heading: a missed rename breaks it."""
        root = self._repo("600-rc1---2026-09-26")
        cl = root / "CHANGELOG.md"
        cl.write_text(cl.read_text(encoding="utf-8").replace("## [6.0.0-rc.1] - 2026-09-26",
                                                             "## [6.0.0-rc.9] - 2026-09-26"),
                      encoding="utf-8")
        rc, out = self._run(root)
        self.assertEqual(1, rc, out)
        self.assertIn("CHANGELOG.md:7 -> CHANGELOG.md#600-rc1---2026-09-26 [anchor missing]", out)


class IndexLinkTests(unittest.TestCase):
    """BG0135: an `_index.md` row linking an artefact file that does not exist was
    invisible here - the checker validated ANCHORS, and never scanned the workspace at
    all. A markdown link to a non-existent file must fail the guard, so a phantom row
    cannot survive the gate.
    """

    def _index(self, root: Path, rel: str, rows: str) -> None:
        _write(root, rel, "# Index\n\n| ID | Title | Status |\n| --- | --- | --- |\n" + rows)

    def test_row_linking_a_missing_file_is_broken(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            self._index(root, "sdlc-studio/change-requests/_index.md",
                        "| [CR-0261](CR0261-probe.md) | Probe | Proposed |\n")
            broken = check_links.check_index_links(root / "sdlc-studio")
            self.assertEqual(len(broken), 1)
            self.assertIn("CR0261-probe.md", broken[0])

    def test_row_linking_a_real_file_resolves(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            self._index(root, "sdlc-studio/change-requests/_index.md",
                        "| [CR-0261](CR0261-probe.md) | Probe | Proposed |\n")
            _write(root, "sdlc-studio/change-requests/CR0261-probe.md", "# CR\n")
            self.assertEqual(check_links.check_index_links(root / "sdlc-studio"), [])

    def test_archive_subindex_row_resolves_relative_to_the_subindex(self) -> None:
        # archive.py moves ROWS to `<type>/archive/<release>/`, leaving the FILES in the
        # type dir, so an archived row must link two levels up to the artefact.
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            _write(root, "sdlc-studio/bugs/archive/v1.0.0/bug.md",
                   "| ID | Status |\n| --- | --- |\n| [BG0001](../../BG0001-x.md) | Fixed |\n")
            _write(root, "sdlc-studio/bugs/BG0001-x.md", "# BG0001\n")
            self.assertEqual(check_links.check_index_links(root / "sdlc-studio"), [])

    def test_archive_subindex_row_at_the_wrong_depth_is_broken(self) -> None:
        # BG0137: a bare filename does NOT resolve from `<type>/archive/<release>/` - it
        # 404s on GitHub. The guard used to read it against the type dir and pass it.
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            _write(root, "sdlc-studio/bugs/archive/v1.0.0/bug.md",
                   "| ID | Status |\n| --- | --- |\n| [BG0001](BG0001-x.md) | Fixed |\n")
            _write(root, "sdlc-studio/bugs/BG0001-x.md", "# BG0001\n")
            broken = check_links.check_index_links(root / "sdlc-studio")
            self.assertEqual(len(broken), 1)
            self.assertIn("BG0001-x.md", broken[0])

    def test_main_exits_non_zero_on_a_wrong_depth_archive_link(self) -> None:
        # the public path: a wrong-depth archived row must FAIL the gate
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            _write(root, ".claude/skills/sdlc-studio/SKILL.md", "# Skill\n")
            _write(root, "sdlc-studio/bugs/archive/v1.0.0/bug.md",
                   "| ID | Status |\n| --- | --- |\n| [BG0001](BG0001-x.md) | Fixed |\n")
            _write(root, "sdlc-studio/bugs/BG0001-x.md", "# BG0001\n")
            rc = check_links.main(["--root", str(root / ".claude/skills/sdlc-studio"),
                                   "--repo-root", str(root)])
            self.assertEqual(rc, 1)

    def test_archive_subindex_row_with_no_file_anywhere_is_broken(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            _write(root, "sdlc-studio/bugs/archive/v1.0.0/bug.md",
                   "| ID | Status |\n| --- | --- |\n| [BG0002](BG0002-gone.md) | Fixed |\n")
            broken = check_links.check_index_links(root / "sdlc-studio")
            self.assertEqual(len(broken), 1)
            self.assertIn("BG0002-gone.md", broken[0])

    def test_main_exits_non_zero_on_a_dead_index_link(self) -> None:
        # the public path: the guard must FAIL the gate, not just print a note
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            _write(root, ".claude/skills/sdlc-studio/SKILL.md", "# Skill\n")
            self._index(root, "sdlc-studio/change-requests/_index.md",
                        "| [CR-0261](CR0261-probe.md) | Probe | Proposed |\n")
            rc = check_links.main(["--root", str(root / ".claude/skills/sdlc-studio"),
                                   "--repo-root", str(root)])
            self.assertEqual(rc, 1)

    def test_main_passes_when_every_index_link_resolves(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            _write(root, ".claude/skills/sdlc-studio/SKILL.md", "# Skill\n")
            self._index(root, "sdlc-studio/change-requests/_index.md",
                        "| [CR-0261](CR0261-probe.md) | Probe | Proposed |\n")
            _write(root, "sdlc-studio/change-requests/CR0261-probe.md", "# CR\n")
            rc = check_links.main(["--root", str(root / ".claude/skills/sdlc-studio"),
                                   "--repo-root", str(root)])
            self.assertEqual(rc, 0)

    def test_missing_workspace_is_not_a_failure(self) -> None:
        # a consuming repo without a dogfooded workspace must not be failed for it
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(check_links.check_index_links(Path(d) / "sdlc-studio"), [])


class BodyLinkTests(unittest.TestCase):
    """BG0138: the index-row pass reads index ROWS only, so a cross-reference inside an
    artefact BODY (a test spec's Stories Covered table, a Traceability row) could name a
    file that is not there and nothing noticed. TS0001 carried 13 such links for weeks.

    The pass is scoped to the workspace on purpose: the skill tree ships placeholder links
    that are MEANT not to resolve here, and a guard that flags payload is a guard people
    learn to ignore.
    """

    def _repo(self, root: Path) -> None:
        """Minimal repo shape: a skill root (so main() runs) and nothing else."""
        _write(root, ".claude/skills/sdlc-studio/SKILL.md", "# Skill\n")

    def test_body_link_to_a_missing_file_is_broken(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            _write(root, "sdlc-studio/test-specs/TS0001-x.md",
                   "| [US0040](../../stories/US0040-a.md) | thing |\n")
            _write(root, "sdlc-studio/stories/US0040-a.md", "# US0040\n")
            broken = check_links.check_body_links(root / "sdlc-studio", set())
            self.assertEqual(len(broken), 1)
            self.assertIn("../../stories/US0040-a.md", broken[0])

    def test_body_link_resolving_relative_to_its_own_file_passes(self) -> None:
        # `../stories/...` from `test-specs/` is what a reader's click follows
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            _write(root, "sdlc-studio/test-specs/TS0001-x.md",
                   "| [US0040](../stories/US0040-a.md) | thing |\n"
                   "| PRD | [prd](../prd.md) |\n")
            _write(root, "sdlc-studio/stories/US0040-a.md", "# US0040\n")
            _write(root, "sdlc-studio/prd.md", "# PRD\n")
            self.assertEqual(check_links.check_body_links(root / "sdlc-studio", set()), [])

    def test_anchored_body_link_is_still_file_checked(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            _write(root, "sdlc-studio/bugs/BG0001-x.md", "see [epic](../epics/EP0001-gone.md#scope)\n")
            broken = check_links.check_body_links(root / "sdlc-studio", set())
            self.assertEqual(len(broken), 1)
            self.assertIn("EP0001-gone.md", broken[0])

    def test_indexes_and_archives_are_left_to_the_index_row_pass(self) -> None:
        # no double-reporting: check_index_links already owns these files
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            _write(root, "sdlc-studio/bugs/_index.md",
                   "| [BG0001](BG0001-gone.md) | Open |\n")
            _write(root, "sdlc-studio/bugs/archive/v1.0.0/_index.md",
                   "| [BG0002](BG0002-gone.md) | Fixed |\n")
            self.assertEqual(check_links.check_body_links(root / "sdlc-studio", set()), [])

    def test_body_allowlist_suppresses_a_named_source_target_pair(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            _write(root, "sdlc-studio/bugs/BG0001-x.md", "quoting the defect: [BG](BG9999-gone.md)\n")
            ws = root / "sdlc-studio"
            self.assertEqual(len(check_links.check_body_links(ws, set())), 1)
            allow = {"bugs/BG0001-x.md -> BG9999-gone.md"}
            self.assertEqual(check_links.check_body_links(ws, allow), [])

    def test_main_exits_non_zero_on_a_dead_body_link(self) -> None:
        # THE BUG (BG0138): the gate must FAIL, not merely mention it. A guard that prints a
        # failure and exits 0 is a fail-open - that shipped here as BG0134.
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            self._repo(root)
            _write(root, "sdlc-studio/test-specs/TS0001-x.md",
                   "| [US0040](../../stories/US0040-a.md) | thing |\n")
            _write(root, "sdlc-studio/stories/US0040-a.md", "# US0040\n")
            rc = check_links.main(["--root", str(root / ".claude/skills/sdlc-studio"),
                                   "--repo-root", str(root)])
            self.assertEqual(rc, 1)

    def test_main_passes_when_every_body_link_resolves(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            self._repo(root)
            _write(root, "sdlc-studio/test-specs/TS0001-x.md",
                   "| [US0040](../stories/US0040-a.md) | thing |\n")
            _write(root, "sdlc-studio/stories/US0040-a.md", "# US0040\n")
            rc = check_links.main(["--root", str(root / ".claude/skills/sdlc-studio"),
                                   "--repo-root", str(root)])
            self.assertEqual(rc, 0)

    def test_skill_payload_placeholders_are_not_flagged(self) -> None:
        """The guard must not cry wolf on the skill tree. Templates and best-practice docs
        ship links that resolve in a CONSUMING project, not in this repo: a template's
        `../epics/EP{{epic_id}}-...md`, a style guide's `path/to/guide.md`, a reference's
        `../prd.md`. Those are payload. The body pass never looks at them, so main() stays
        green with all of them present."""
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            skill = ".claude/skills/sdlc-studio"
            _write(root, f"{skill}/SKILL.md", "# Skill\n")
            _write(root, f"{skill}/templates/core/bug.md",
                   "**Epic:** [EP{{epic_id}}](../epics/EP{{epic_id}}-{{epic_slug}}.md)\n"
                   "**Depends on:** [CR](CR{{dep_id}}-{{dep_slug}}.md)\n")
            _write(root, f"{skill}/best-practices/documentation.md",
                   "See [the guide](path/to/guide.md) and [ref](path/to/ref.md).\n")
            _write(root, f"{skill}/reference-cr.md",
                   "The PRD lives at [prd](../prd.md); epics at "
                   "[EP0001](../epics/EP0001-authentication.md).\n")
            # a real workspace alongside it, entirely clean
            _write(root, "sdlc-studio/test-specs/TS0001-x.md",
                   "| [US0040](../stories/US0040-a.md) |\n")
            _write(root, "sdlc-studio/stories/US0040-a.md", "# US0040\n")
            rc = check_links.main(["--root", str(root / skill), "--repo-root", str(root)])
            self.assertEqual(rc, 0)


class BodyLinkCodeSpanTests(unittest.TestCase):
    """BG0143: a link inside backticks or a fence is an EXAMPLE, not a reference.

    Without this, an artefact cannot DOCUMENT a broken link - and a bug report ABOUT broken
    links must quote the broken link it reports. BG0137 does exactly that, and the body pass
    failed the whole repo on its own bug report.
    """

    def _repo(self, root: Path) -> None:
        _write(root, ".claude/skills/sdlc-studio/SKILL.md", "# Skill\n")

    def test_only_the_live_link_is_reported_not_the_documented_examples(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            self._repo(root)
            _write(root, "sdlc-studio/bugs/BG9999-probe.md",
                   "# BG9999\n\n"
                   "Live: [x](gone-live.md)\n\n"
                   "Span: `[x](gone-span.md)`\n\n"
                   "Fence:\n\n"
                   "```markdown\n"
                   "[x](gone-fence.md)\n"
                   "```\n")
            broken = check_links.check_body_links(root / "sdlc-studio", set())
            joined = " ".join(broken)
            self.assertIn("gone-live.md", joined)       # a real dead reference
            self.assertNotIn("gone-span.md", joined)    # an example, in a code span
            self.assertNotIn("gone-fence.md", joined)   # an example, in a fence
            self.assertEqual(len(broken), 1, broken)

    def test_the_reported_line_number_survives_the_stripping(self):
        """Blanking a fence must not COLLAPSE lines, or every number after it shifts."""
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            self._repo(root)
            _write(root, "sdlc-studio/bugs/BG9998-probe.md",
                   "# BG9998\n"          # 1
                   "\n"                   # 2
                   "```text\n"            # 3
                   "noise\n"              # 4
                   "```\n"                # 5
                   "\n"                   # 6
                   "Live: [x](gone.md)\n")  # 7
            broken = check_links.check_body_links(root / "sdlc-studio", set())
            self.assertEqual(len(broken), 1, broken)
            self.assertIn(":7 ->", broken[0])

class NestedFenceTests(unittest.TestCase):
    """BG0349: the checker tracks fences by the ONE shared CommonMark rule, never a three-character
    toggle. A toggle released a four-backtick block on its inner three-backtick fence, so the
    documented example beneath it was reported as a live broken reference - the guard crying wolf
    on exactly the artefact that DOCUMENTS a broken link."""

    TICK = "`"

    def _repo(self, root: Path) -> None:
        _write(root, ".claude/skills/sdlc-studio/SKILL.md", "# Skill\n")

    def test_a_link_inside_a_nested_fence_is_still_an_example(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            self._repo(root)
            _write(root, "sdlc-studio/bugs/BG9997-probe.md",
                   "# BG9997\n\n"
                   + self.TICK * 4 + "markdown\n"
                   + self.TICK * 3 + "\n"
                   "[x](gone-nested.md)\n"
                   + self.TICK * 3 + "\n"
                   + self.TICK * 4 + "\n")
            broken = check_links.check_body_links(root / "sdlc-studio", set())
            self.assertEqual(broken, [])

    def test_a_fence_carrying_an_info_string_never_closes(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            self._repo(root)
            _write(root, "sdlc-studio/bugs/BG9996-probe.md",
                   "# BG9996\n\n"
                   + self.TICK * 3 + "markdown\n"
                   + self.TICK * 3 + "text\n"
                   "[x](gone-info.md)\n"
                   + self.TICK * 3 + "\n")
            broken = check_links.check_body_links(root / "sdlc-studio", set())
            self.assertEqual(broken, [])

    def test_a_live_link_after_the_matching_closer_is_still_reported(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            self._repo(root)
            _write(root, "sdlc-studio/bugs/BG9995-probe.md",
                   "# BG9995\n\n"
                   + self.TICK * 4 + "markdown\n"
                   + self.TICK * 3 + "\n"
                   "[x](gone-nested.md)\n"
                   + self.TICK * 3 + "\n"
                   + self.TICK * 4 + "\n\n"
                   "Live: [x](gone-live.md)\n")
            broken = check_links.check_body_links(root / "sdlc-studio", set())
            joined = " ".join(broken)
            self.assertIn("gone-live.md", joined)
            self.assertNotIn("gone-nested.md", joined)

    def test_rename_never_rewrites_a_link_inside_a_nested_fence(self):
        text = (self.TICK * 4 + "markdown\n"
                + self.TICK * 3 + "\n"
                "[x](old.md)\n"
                + self.TICK * 3 + "\n"
                + self.TICK * 4 + "\n")
        new_text, changed = check_links.rewrite_inbound_links(text, "old.md", "new.md")
        self.assertEqual(changed, 0)
        self.assertEqual(new_text, text)


class SharedLinkRefsTests(unittest.TestCase):
    """The inbound-reference scan, the rewrite and the code-blind reader are shipped runtime
    (`scripts/lib/link_refs.py`), so an installed skill's retitle has them; this guard imports
    them rather than keeping a second copy that could drift from the retitle's."""

    SHIPPED = (Path(__file__).resolve().parents[2]
               / ".claude/skills/sdlc-studio/scripts/lib/link_refs.py")

    def test_the_guard_runs_the_shipped_functions(self) -> None:
        import inspect  # noqa: PLC0415
        for fn in (check_links.inbound_references, check_links.rewrite_inbound_links,
                   check_links._without_code):
            self.assertEqual(Path(inspect.getsourcefile(fn)).resolve(), self.SHIPPED,
                             fn.__name__)
        self.assertIs(check_links._LINK_RE, check_links.link_refs.LINK_RE)
        self.assertIs(check_links.sdlc_md, check_links.link_refs.sdlc_md)

    def test_the_guard_defines_no_copy_of_them(self) -> None:
        import ast  # noqa: PLC0415
        tree = ast.parse(Path(check_links.__file__).read_text(encoding="utf-8"))
        defined = {n.name for n in ast.walk(tree) if isinstance(n, ast.FunctionDef)}
        self.assertFalse(defined & {"inbound_references", "rewrite_inbound_links",
                                    "_without_code", "without_code"}, defined)
        # an identity check cannot see a re-compiled copy of the link pattern, because `re`
        # caches compiled patterns: so each shared name must be bound from `link_refs` itself
        bound = {t.id: ast.unparse(n.value) for n in tree.body if isinstance(n, ast.Assign)
                 for t in n.targets if isinstance(t, ast.Name)}
        for name, source in (("_LINK_RE", "link_refs.LINK_RE"),
                             ("_without_code", "link_refs.without_code"),
                             ("inbound_references", "link_refs.inbound_references"),
                             ("rewrite_inbound_links", "link_refs.rewrite_inbound_links")):
            self.assertEqual(bound.get(name), source, name)

    def test_loading_the_guard_puts_no_skill_module_on_the_import_path(self) -> None:
        """The skill's `scripts/` holds modules with ordinary names (`config`, `plan`); loading
        the guard must not put them, or a bare `lib` or `sdlc_md`, where an import finds them."""
        import subprocess  # noqa: PLC0415
        probe = (
            "import importlib.util, sys\n"
            f"spec = importlib.util.spec_from_file_location('check_links', {str(TOOLS)!r})\n"
            "mod = importlib.util.module_from_spec(spec)\n"
            "spec.loader.exec_module(mod)\n"
            "print(sorted(m for m in ('lib', 'sdlc_md', 'link_refs', 'lib.link_refs')"
            " if m in sys.modules))\n"
            "print(any(p.rstrip('/').endswith('scripts') for p in sys.path))\n")
        r = subprocess.run([sys.executable, "-I", "-c", probe], capture_output=True, text=True,
                           timeout=60, check=False)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(r.stdout.split("\n")[:2], ["[]", "False"], r.stdout)


SKILL = Path(__file__).resolve().parents[2] / ".claude" / "skills" / "sdlc-studio"


def _guide_fixture(rows: list[str]) -> Path:
    """A skill root whose SKILL.md holds only a Progressive Loading Guide."""
    d = Path(tempfile.mkdtemp(prefix="guide_"))
    body = ("# Skill\n\n## Progressive Loading Guide\n\n"
            "| Task Type | Primary Load |\n| --- | --- |\n" + "\n".join(rows) + "\n\n## Next\n")
    (d / "SKILL.md").write_text(body, encoding="utf-8")
    return d


class HelpPageFileLinkTests(unittest.TestCase):
    """A help page's relative `.md` links are clicked from help/, so each must name a file.
    The skill tree is otherwise payload, so only help/ is read for this."""

    def _repo(self, root: Path) -> Path:
        _write(root, ".claude/skills/sdlc-studio/SKILL.md", "# Skill\n")
        return root / ".claude/skills/sdlc-studio"

    def _main(self, root: Path) -> int:
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            rc = check_links.main(["--root", str(root / ".claude/skills/sdlc-studio"),
                                   "--repo-root", str(root)])
        self.output = out.getvalue()
        return rc

    def test_a_help_page_linking_a_missing_sibling_is_reported(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            skill = self._repo(root)
            _write(root, ".claude/skills/sdlc-studio/reference-x.md", "# X\n")
            _write(root, ".claude/skills/sdlc-studio/help/references.md",
                   "| [reference-x.md](reference-x.md) | x |\n")
            broken = check_links.check_help_page_links(skill)
            self.assertEqual(1, len(broken), broken)
            self.assertIn("help/references.md:1", broken[0])
            self.assertIn("reference-x.md", broken[0])
            self.assertEqual(1, self._main(root))
            self.assertIn("help/references.md", self.output)
            self.assertNotIn("All markdown links resolve", self.output)

    def test_a_parent_directory_link_passes_and_the_body_pass_scope_is_kept(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            skill = self._repo(root)
            _write(root, ".claude/skills/sdlc-studio/reference-x.md", "# X\n")
            _write(root, ".claude/skills/sdlc-studio/help/references.md",
                   "| [reference-x.md](../reference-x.md) | x |\n"
                   "`[example](gone.md)` stays an example\n")
            _write(root, ".claude/skills/sdlc-studio/templates/t.md",
                   "[payload](../epics/EP{{id}}-gone.md) [p](path/to/guide.md)\n")
            _write(root, "sdlc-studio/bugs/BG0001-x.md", "[gone](gone.md)\n")
            self.assertEqual([], check_links.check_help_page_links(skill))
            # the workspace-scoped body pass exempts its own allowlisted pair, and the new
            # pass does not read the artefact at all
            allow = {"bugs/BG0001-x.md -> gone.md"}
            self.assertEqual([], check_links.check_body_links(root / "sdlc-studio", allow))
            self.assertEqual(
                [], [b for b in check_links.check_help_page_links(skill) if "BG0001" in b])
            rc = check_links.main(["--root", str(skill), "--repo-root", str(root),
                                   "--allow-body", "bugs/BG0001-x.md -> gone.md"])
            self.assertEqual(0, rc)


def _load_gitutil():
    """The shared confined-git helper, loaded by path under a private name."""
    path = TOOLS.parents[1] / ".claude/skills/sdlc-studio/scripts/tests/gitutil.py"
    spec = importlib.util.spec_from_file_location("_check_links_gitutil", path)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class HelpPageLinkTests(unittest.TestCase):
    """The help pass reads every help page, in the bare, titled and reference-style forms."""

    HELP = ".claude/skills/sdlc-studio/help"

    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp(prefix="help_links_"))
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        _write(self.tmp, ".claude/skills/sdlc-studio/SKILL.md", "# Skill\n")
        self.skill = self.tmp / ".claude/skills/sdlc-studio"

    def test_titled_and_reference_links_are_checked(self) -> None:
        _write(self.tmp, ".claude/skills/sdlc-studio/real.md", "# Real\n")
        _write(self.tmp, f"{self.HELP}/a.md",
               '[dq](gone-dq.md "title") [sq](gone-sq.md \'t\') [pp](gone-pp.md (t)) '
               '[anch](gone-an.md#x "t")\n'
               "[ref]: gone-ref.md\n"
               '[ref2]: <gone-ref2.md> "title"\n'
               '[ok](../real.md "fine")\n[ok2]: ../real.md "fine"\n')
        broken = check_links.check_help_page_links(self.skill)
        named = sorted(b.split(" -> ")[1].split(" ")[0] for b in broken)
        self.assertEqual(["gone-an.md", "gone-dq.md", "gone-pp.md", "gone-ref.md",
                          "gone-ref2.md", "gone-sq.md"], named, broken)
        self.assertIn("help/a.md:1 -> gone-dq.md", broken[1])
        self.assertTrue(any("help/a.md:2 -> gone-ref.md" in b for b in broken), broken)

    def test_code_and_indented_definitions_stay_examples(self) -> None:
        _write(self.tmp, f"{self.HELP}/a.md",
               '`[x](gone.md "t")` and `[y]: gone2.md`\n\n```\n[z]: gone3.md\n```\n\n'
               "    [w]: gone4.md\n")
        self.assertEqual([], check_links.check_help_page_links(self.skill))

    def test_help_subdirectories_are_read(self) -> None:
        _write(self.tmp, ".claude/skills/sdlc-studio/real.md", "# Real\n")
        _write(self.tmp, f"{self.HELP}/deep/er/b.md",
               "[up](../../../real.md) [gone](nope.md)\n")
        broken = check_links.check_help_page_links(self.skill)
        self.assertEqual(1, len(broken), broken)
        self.assertIn("help/deep/er/b.md:1 -> nope.md", broken[0])
        rc = check_links.main(["--root", str(self.skill), "--repo-root", str(self.tmp)])
        self.assertEqual(1, rc)

    def _run_staged(self) -> subprocess.CompletedProcess:
        gitutil = _load_gitutil()
        return subprocess.run(
            [sys.executable, str(TOOLS), "--staged", "--root", str(self.skill),
             "--repo-root", str(self.tmp)],
            cwd=self.tmp, capture_output=True, text=True, env=gitutil.git_env(), timeout=120)

    def test_staged_help_pass_and_wording(self) -> None:
        gitutil = _load_gitutil()

        def git(*args: str) -> None:
            gitutil.git(list(args), cwd=self.tmp, text=True)

        git("init", "-q")
        _write(self.tmp, f"{self.HELP}/sub/a.md", '[x](../../gone.md "t")\n')
        git("add", "-A")
        # the working copy is mended but not staged: the staged page is what is judged
        _write(self.tmp, f"{self.HELP}/sub/a.md", "no links\n")
        res = self._run_staged()
        self.assertEqual(1, res.returncode, res.stdout + res.stderr)
        self.assertIn("help/sub/a.md:1 -> ../../gone.md", res.stdout)
        # the target exists only in the working tree: the commit would not carry it
        _write(self.tmp, f"{self.HELP}/sub/a.md", '[x](../../gone.md "t")\n')
        git("add", "-A")
        _write(self.tmp, ".claude/skills/sdlc-studio/gone.md", "# Gone\n")
        res = self._run_staged()
        self.assertEqual(1, res.returncode, res.stdout)
        self.assertIn("untracked", res.stdout)
        git("add", "-A")
        res = self._run_staged()
        self.assertEqual(0, res.returncode, res.stdout + res.stderr)
        self.assertIn("All markdown links resolve (anchors, root docs, index rows, "
                      "artefact bodies, help pages).", res.stdout)


class HelpPassFormsTests(unittest.TestCase):
    """The help pass reads a definition whose label holds a code span, a link whose target
    sits in angle brackets, and a title holding an escaped quote."""

    HELP = ".claude/skills/sdlc-studio/help"

    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp(prefix="help_forms_"))
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        _write(self.tmp, ".claude/skills/sdlc-studio/SKILL.md", "# Skill\n")
        _write(self.tmp, ".claude/skills/sdlc-studio/real.md", "# Real\n")
        self.skill = self.tmp / ".claude/skills/sdlc-studio"

    def _named(self) -> list[str]:
        broken = check_links.check_help_page_links(self.skill)
        return sorted(b.split(" -> ")[1].split(" ")[0] for b in broken)

    def test_a_code_span_label_definition_is_checked(self) -> None:
        # blanking the span leaves `[]: gone.md`, which is no definition, so only the raw
        # line reads it; a span-only example line and a fenced definition stay examples
        _write(self.tmp, f"{self.HELP}/a.md",
               "[`x`]: gone-span.md\n"
               "[`ok`]: ../real.md\n"
               "`[y]: gone-example.md`\n"
               "```\n[`z`]: gone-fenced.md\n```\n")
        broken = check_links.check_help_page_links(self.skill)
        self.assertEqual(["help/a.md:1 -> gone-span.md [file missing]"], broken)

    def test_angle_bracket_and_escaped_quote_links_are_checked(self) -> None:
        _write(self.tmp, f"{self.HELP}/a.md",
               '[a](<gone-angle.md>) [b](<gone-angle-t.md#x> "t")\n'
               '[c](gone-dq.md "say \\"hi\\" now") [d](gone-sq.md \'it\\\'s\')\n'
               '[e](gone-pp.md (a \\) b)) [f](<gone-both.md> "q \\" q")\n'
               '[ok](<../real.md> "fine \\" here") [ok2](../real.md \'x\\\'y\')\n')
        self.assertEqual(["gone-angle-t.md", "gone-angle.md", "gone-both.md", "gone-dq.md",
                          "gone-pp.md", "gone-sq.md"], self._named())

    def test_an_unbalanced_angle_bracket_is_not_read_as_a_link(self) -> None:
        _write(self.tmp, f"{self.HELP}/a.md",
               "[a](<gone-open.md) [b](gone-close.md>) [c](gone-plain.md)\n")
        self.assertEqual(["gone-plain.md"], self._named())


class LoadingGuideTests(unittest.TestCase):
    """US0486: every guide cell that PRESENTS a path resolves.

    The existing link passes match `[text](file.md#anchor)`, so they were blind to a bare cell and
    to any non-`.md` path. Five cells shipped naming `modules/trd/c4-diagrams.md` while the tree
    holds `templates/modules/trd/c4-diagrams.md` - a remembered prefix the tree does not use.
    """

    def test_a_cell_naming_a_missing_path_is_reported(self) -> None:
        """AC1. And the message names the PATH, not just the cell, because the fix is the prefix."""
        d = _guide_fixture(["| Doing a thing | does/not/exist.md |"])
        self.addCleanup(shutil.rmtree, d, ignore_errors=True)
        errors = check_links.check_loading_guide(d)
        self.assertEqual(1, len(errors), f"expected one finding: {errors}")
        self.assertIn("does/not/exist.md", errors[0])
        self.assertIn("not on disk", errors[0])

    def test_a_cell_naming_a_present_path_passes(self) -> None:
        """The positive control: a check that reported every cell would pass the test above."""
        d = _guide_fixture(["| Doing a thing | there.md |"])
        self.addCleanup(shutil.rmtree, d, ignore_errors=True)
        (d / "there.md").write_text("# there\n", encoding="utf-8")
        self.assertEqual([], check_links.check_loading_guide(d))

    def test_anchored_cells_remain_fully_checked(self) -> None:
        """AC2: only templated forms and script invocations are classified out, so the guide's
        strongest existing coverage is not exempted away.

        MUTANT: classify an anchored cell as `prose`, or fold `anchored` into the exempt kinds.
        The live count is asserted, so a reclassification that quietly drops coverage reddens here.
        """
        cells = check_links.loading_guide_cells(SKILL)
        kinds = {}
        for c in cells:
            kinds[c["kind"]] = kinds.get(c["kind"], 0) + 1
        self.assertEqual(31, kinds.get("anchored"),
                         f"the anchored-cell count changed: {kinds}. The story's AC said 30; the "
                         f"measured figure was 29, and US0924's tier row gained two anchored "
                         f"cells (31); this pins the measurement rather than the claim")
        for c in cells:
            if c["kind"] == "anchored":
                self.assertTrue(c["path"], "an anchored cell yielded no path to check")
                self.assertTrue(c["anchor"], "an anchored cell lost its anchor")

    def test_bare_and_non_markdown_cells_are_covered(self) -> None:
        """AC3: the bare unanchored cells and the non-markdown ones naming scripts and config.

        The existing patterns match only `.md` links, so every one of these was invisible.
        """
        cells = check_links.loading_guide_cells(SKILL)
        bare = [c for c in cells if c["kind"] == "bare"]
        self.assertGreater(len(bare), 50, "the bare-cell sweep has stopped sweeping")
        exts = {Path(c["path"]).suffix for c in cells if c["path"]}
        self.assertIn(".md", exts)
        self.assertTrue(exts - {".md"},
                        "no non-markdown path is checked, so the scripts and config cells are "
                        "still invisible")

    def test_the_guard_reddens_on_a_mutated_cell(self) -> None:
        """AC4: the guard can GO RED against the live guide, not merely be true when written.

        A cell carrying the LIVE guide's content is repointed at a path that does not exist, and
        the guard must report it. Without this, every other assertion here could hold because the
        tree happens to be clean rather than because the check works - and this is the story whose
        whole subject is a check that was blind to five broken cells.

        THE MUTATION LANDS ON A COPY, NEVER ON THE LIVE FILE. This test used to write the real
        `SKILL.md` and restore it byte-for-byte in a `finally`, which reads as safe and is not:
        `tools/repo_writes.py` reports a restored path precisely BECAUSE a run that edits a tracked
        file and puts it back has raced every concurrent reader of it, and silence about that is
        what made three of four earlier incidents invisible. It also left the skill's own entry
        point one interrupted run away from being the thing a fixture destroyed. The guard caught
        it at a release boundary, which is the whole reason that lane exists.

        The skill tree is 22M, so it is not copied: only the top-level entries the guide actually
        names are symlinked, and only `SKILL.md` is a real file. Path resolution behaves exactly as
        it does live, and the guide being checked holds the live bytes.

        The symlinks are derived from the CELLS rather than from `SKILL.iterdir()`. That is not
        tidiness: `gate.py --test-relevant` measures the paths each suite module reads, and an
        `iterdir()` over the skill root declares the WHOLE 22M tree as test-relevant - so every
        commit touching any help or reference document would run both unit suites. It did, for one
        commit, until `test_precommit_selection` caught it.
        """
        original = (SKILL / "SKILL.md").read_text(encoding="utf-8")
        live = [c for c in check_links.loading_guide_cells(SKILL) if c["path"]]
        self.assertTrue(live, "no path-bearing cell in the live guide to mutate")
        # A path whose string occurs EXACTLY ONCE in the file. Taking `live[0]` blindly mutated the
        # first occurrence anywhere in SKILL.md - often an unrelated mention outside the guide - so
        # the cell was left untouched and the test failed while the guard was working.
        target = next((c["path"] for c in live if original.count(c["path"]) == 1), None)
        self.assertIsNotNone(target, "no guide path appears exactly once, so none can be mutated "
                                     "without also changing an unrelated mention")

        with tempfile.TemporaryDirectory() as d:
            fake = Path(d) / "sdlc-studio"
            fake.mkdir()
            for top in sorted({c["path"].split("/")[0] for c in live}):
                source = SKILL.joinpath(top)
                if source.exists():
                    fake.joinpath(top).symlink_to(source)

            (fake / "SKILL.md").write_text(original.replace(target, f"no-such-dir/{target}", 1),
                                           encoding="utf-8")
            errors = check_links.check_loading_guide(fake)
            self.assertTrue(errors, "a cell repointed at a missing path was not reported - the "
                                    "guard cannot go red, so it proves nothing when it is green")
            self.assertTrue(any("no-such-dir" in e for e in errors),
                            f"reported something else instead: {errors[:2]}")

            # The positive control, on the same symlinked root: the UNmutated guide resolves. Without
            # it, the assertion above would also pass for a root where every path is unresolvable.
            (fake / "SKILL.md").write_text(original, encoding="utf-8")
            self.assertEqual([], check_links.check_loading_guide(fake),
                             "the live guide does not resolve through the symlinked root, so the "
                             "red above proves nothing about the mutation")

        self.assertEqual(original, (SKILL / "SKILL.md").read_text(encoding="utf-8"),
                         "the live SKILL.md was written by a test that must never touch it")

    def test_templated_and_invocation_cells_are_classified_OUT_explicitly(self) -> None:
        """An exemption is a decision on the page, not a pattern that quietly matched nothing.

        AMENDED for BG0490. The KIND assertion is the shipped contract and is unchanged: a
        command is still classified out as a command. What changed beneath it is that the script
        an invocation names is now resolved, so the fixture's command names a file that EXISTS -
        otherwise this test would be asserting that a guide row may promise a script the tree
        does not have."""
        d = _guide_fixture(["| A | help/{type}.md |",
                            "| B | `python3 scripts/x.py build` |",
                            "| C | some prose about loading |"])
        self.addCleanup(shutil.rmtree, d, ignore_errors=True)
        (d / "scripts").mkdir()
        (d / "scripts" / "x.py").write_text("# a script the guide row names\n", encoding="utf-8")
        kinds = {c["kind"] for c in check_links.loading_guide_cells(d)}
        self.assertEqual({"templated", "invocation", "prose"}, kinds)
        self.assertEqual([], check_links.check_loading_guide(d),
                         "a templated or invocation cell was treated as a path")

    def test_a_renamed_section_FAILS_LOUD_rather_than_reporting_clean(self) -> None:
        """MUTANT: match the bare phrase instead of the HEADING.

        This is not hypothetical: the first cut used `text.find("Progressive Loading Guide")`, which
        matched a sentence in the intro, so the block ended at the next heading and the sweep read
        ZERO cells while reporting clean - the very failure this story is about, inside its checker.
        """
        d = Path(tempfile.mkdtemp(prefix="guide_none_"))
        self.addCleanup(shutil.rmtree, d, ignore_errors=True)
        (d / "SKILL.md").write_text("# Skill\n\nThe Progressive Loading Guide is below.\n\n"
                                    "## Something Else\n", encoding="utf-8")
        with self.assertRaises(ValueError) as ctx:
            check_links.loading_guide_cells(d)
        self.assertIn("HEADING", str(ctx.exception))

    def test_the_live_guide_has_a_heading_so_the_checker_is_not_a_no_op_here(self) -> None:
        """The seam's other half. `check_loading_guide` is a no-op for a root with no guide, because
        a consuming project need not have one - so THIS repository having the section is what makes
        the check live, and a rename here must redden rather than quietly become not-applicable.
        """
        import re as _re
        self.assertTrue(_re.search(r"^#{2,3} .*Progressive Loading Guide.*$",
                                   (SKILL / "SKILL.md").read_text(encoding="utf-8"), _re.M),
                        "SKILL.md has no Progressive Loading Guide heading, so the guide check is "
                        "silently not-applicable on the repository that owns it")
        self.assertTrue(check_links.loading_guide_cells(SKILL),
                        "the live guide parses to zero cells")

    def test_a_root_with_no_guide_is_not_applicable_rather_than_an_error(self) -> None:
        """The pre-existing fixtures in this very file are roots with no guide, and the first cut
        made `main()` RAISE on every one of them."""
        d = Path(tempfile.mkdtemp(prefix="noguide_"))
        self.addCleanup(shutil.rmtree, d, ignore_errors=True)
        self.assertEqual([], check_links.check_loading_guide(d), "an absent SKILL.md errored")
        (d / "SKILL.md").write_text("# Skill\n\n## Something Else\n", encoding="utf-8")
        self.assertEqual([], check_links.check_loading_guide(d), "a guideless SKILL.md errored")

    def test_an_EMPTY_guide_section_refuses_rather_than_reporting_clean(self) -> None:
        """MUTANT: drop the empty-block refusal.

        A heading whose table has been emptied is the same hazard as a renamed one - the sweep reads
        zero cells and reports clean - but it is a DIFFERENT state, so it needs its own fixture: with
        the heading match correct the block is never empty in the live tree, and nothing else here
        reaches the branch.
        """
        d = Path(tempfile.mkdtemp(prefix="guide_empty_"))
        self.addCleanup(shutil.rmtree, d, ignore_errors=True)
        (d / "SKILL.md").write_text("# Skill\n\n## Progressive Loading Guide\n\n## Next\n",
                                    encoding="utf-8")
        with self.assertRaises(ValueError) as ctx:
            check_links.loading_guide_cells(d)
        self.assertIn("empty", str(ctx.exception))

    def test_the_live_guide_resolves(self) -> None:
        """Against the shipped SKILL.md, because a fixture cannot see a cell that ships broken."""
        self.assertEqual([], check_links.check_loading_guide(SKILL))

    def test_the_check_is_wired_into_the_command(self) -> None:
        """A helper `main` never calls is not a lane."""
        src = TOOLS.read_text(encoding="utf-8")
        self.assertIn("check_loading_guide(root, tag=tag)", src,
                      "the guide check is not called from main(), so the binary the gate runs "
                      "does not perform it")


class LoadingGuideColumnTests(unittest.TestCase):
    """Which column holds a label is decided by the table's own header, not assumed.

    The sweep skipped column 0 unconditionally - true of the guide's first table, false of its
    second, which is headed `| Path | Purpose |`. Its path cells sat in column 0 and were never
    examined, by a check whose entire purpose is to examine them.
    """

    def _cells(self, skill_md: str):
        import importlib.util
        spec = importlib.util.spec_from_file_location(
            "check_links", Path(__file__).resolve().parents[2] / "tools" / "check_links.py")
        mod = importlib.util.module_from_spec(spec)
        sys.modules["check_links"] = mod
        spec.loader.exec_module(mod)
        with tempfile.TemporaryDirectory() as d:
            skill = Path(d)
            (skill / "SKILL.md").write_text(skill_md, encoding="utf-8")
            return mod.loading_guide_cells(skill)

    def test_a_path_column_zero_is_examined(self) -> None:
        """MUTANT: restore the unconditional `cells[1:]`.

        The table is headed `| Path | Purpose |`, so the thing being checked IS column 0.
        """
        cells = self._cells(
            "## Progressive Loading Guide\n\n"
            "| Path | Purpose |\n| --- | --- |\n"
            "| `reference-doctrine.md` | the doctrine |\n")
        paths = [c["path"] for c in cells if c["kind"] in ("anchored", "bare")]
        self.assertIn("reference-doctrine.md", paths,
                      "a path in column 0 of a Path-headed table was never examined")

    def test_a_label_column_zero_is_still_skipped(self) -> None:
        """The control. MUTANT: examine every column unconditionally.

        A task label is not a path, and reading it as one would report a broken link for every
        row of the guide's first table.
        """
        cells = self._cells(
            "## Progressive Loading Guide\n\n"
            "| Task | Read |\n| --- | --- |\n"
            "| Write a PRD | `reference-prd.md` |\n")
        paths = [c["path"] for c in cells if c["kind"] in ("anchored", "bare")]
        self.assertIn("reference-prd.md", paths, "the real path column was not read")
        self.assertNotIn("Write a PRD", [c["cell"] for c in cells],
                         "a task label was read as a path cell")


class RootDocCodeSpanTests(unittest.TestCase):
    """A link inside backticks is an example in a root doc too.

    `check_root_docs` read raw lines while `check_body_links` blanked code spans and fences,
    so the identical text was a reference in one directory and an example in another - and a
    CHANGELOG entry could not quote the link form it was describing. The mutant these hold:
    revert the loop to `path.read_text().splitlines()`.
    """

    def _root(self, body: str) -> Path:
        d = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, d, True)
        (d / "README.md").write_text(body, encoding="utf-8")
        return d

    def test_a_link_inside_a_code_span_is_an_example_not_a_reference(self) -> None:
        root = self._root("The passes match `[text](file.md#anchor)`, so a bare cell was missed.\n")
        self.assertEqual([], check_links.check_root_docs(root),
                         "an example inside backticks was reported as a broken link")

    def test_a_link_inside_a_fence_is_an_example_too(self) -> None:
        root = self._root("Example:\n\n```markdown\n[Epic](../epics/EP0001-x.md)\n```\n")
        self.assertEqual([], check_links.check_root_docs(root),
                         "an example inside a fenced block was reported as a broken link")

    def test_a_live_broken_link_is_still_reported(self) -> None:
        """The control. Blanking code spans must not blank the links the pass exists to find."""
        root = self._root("See [the guide](docs/missing-guide.md) for more.\n")
        broken = check_links.check_root_docs(root)
        self.assertEqual(1, len(broken), f"the live broken link was lost: {broken}")
        self.assertIn("docs/missing-guide.md", broken[0])

    def test_the_reported_line_number_still_points_at_the_line(self) -> None:
        """`_without_code` preserves line COUNT; a pass that collapsed them would misreport."""
        root = self._root("one\ntwo `[x](a.md)`\nthree\n[real](b.md)\n")
        broken = check_links.check_root_docs(root)
        self.assertEqual(["README.md:4 -> b.md [file missing]"], broken)




class AuditProfilePathsTests(unittest.TestCase):
    """BG0490: the audit profile's one script-naming signature row, pinned so it cannot rot."""

    PROFILE = Path(__file__).resolve().parents[2] / (
        ".claude/skills/sdlc-studio/templates/audit-profiles/code.md")
    REPO = Path(__file__).resolve().parents[2]

    def test_the_one_real_row_resolves(self) -> None:
        """MUTANT: replace the ac-drift signature's command with a manual note.

        The EXISTENCE half is not decoration. A later edit turning that row to `manual - ...`
        leaves zero script-naming rows, and a test asserting only that the named ones resolve
        then passes over nothing at all."""
        rows = [ln for ln in self.PROFILE.read_text(encoding="utf-8").splitlines()
                if ln.startswith("|") and not re.match(r"^\|[\s:|-]+\|$", ln)]
        named = []
        for ln in rows[1:]:                       # skip the header
            signature = ln.strip().strip("|").split("|")[-1]
            named += re.findall(r"(?<![A-Za-z0-9_.-])([.A-Za-z0-9_/-]+\.py)\b", signature)
        self.assertTrue(named, "no signature row names a script, so this pin measures nothing")
        for rel in named:
            self.assertTrue((self.REPO / rel).is_file(),
                            f"the profile's signature column names {rel}, which is not on disk")


class LoadingGuideExemptionTests(unittest.TestCase):
    """BG0490: an unlisted extension and an invocation's own script were silent exemptions."""

    def _guide(self, rows):
        d = _guide_fixture(rows)
        self.addCleanup(shutil.rmtree, d, ignore_errors=True)
        return d

    def test_an_unlisted_extension_is_resolved_rather_than_exempted(self) -> None:
        """MUTANT: narrow the `_PATH_CELL` extension alternation back to the six shipped suffixes.

        Both halves in one fixture: the MISSING one must be reported and the EXISTING one must
        not, or a classifier that reports every cell satisfies this row."""
        d = self._guide(["| A | notes/gone.txt |", "| B | notes/here.toml |"])
        (d / "notes").mkdir()
        (d / "notes" / "here.toml").write_text("x = 1\n", encoding="utf-8")
        errs = check_links.check_loading_guide(d)
        self.assertTrue(any("gone.txt" in e for e in errs),
                        f"an unlisted extension was exempted rather than resolved: {errs}")
        self.assertFalse(any("here.toml" in e for e in errs),
                         f"a path that IS on disk was reported: {errs}")

    def test_an_invocation_keeps_its_kind_and_its_script_is_resolved(self) -> None:
        """MUTANT: delete the `_INVOCATION` branch's script-token extraction.

        The kind is the shipped contract and must not move: a command is classified OUT as a
        command. What is new is that the file it names is required to exist."""
        d = self._guide(["| A | `python3 scripts/gone.py build` |"])
        cells = [c for c in check_links.loading_guide_cells(d) if "gone.py" in c["cell"]]
        self.assertEqual(["invocation"], [c["kind"] for c in cells],
                         "the cell stopped being classified as an invocation")
        errs = check_links.check_loading_guide(d)
        self.assertTrue(any("gone.py" in e for e in errs),
                        f"a command naming a script that is not on disk was not reported: {errs}")

    def test_templated_and_prose_cells_are_still_exempt(self) -> None:
        """MUTANT: emit a finding for every `_INVOCATION` cell without testing its script.

        The positive control the two rows above cannot supply between them: a classifier that
        reports every command it sees satisfies the invocation row without resolving anything.
        The templated cell is deliberately NOT the control - measured, deleting the templated
        branch only moves the cell to `prose`, and a braced path fails the path pattern either
        way, so that observable cannot move."""
        d = self._guide(["| A | help/{type}.md |",
                         "| B | `python3 scripts/here.py build` |",
                         "| C | some prose about loading |"])
        (d / "scripts").mkdir()
        (d / "scripts" / "here.py").write_text("# here\n", encoding="utf-8")
        self.assertEqual([], check_links.check_loading_guide(d),
                         "a templated cell, a prose cell or a resolvable command was reported")


if __name__ == "__main__":
    unittest.main()
