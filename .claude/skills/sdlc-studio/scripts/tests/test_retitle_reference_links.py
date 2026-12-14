"""Retitle repoints a reference-style link definition and a link from a root Markdown file.

`artifact.py retitle` finds every link to the renamed artefact. A reference-style definition
(`[label]: path.md`) and a link in a Markdown file at the project root (a README) are links
too, so each must follow the rename and be reported."""
from __future__ import annotations

import importlib.util
import sys
import tempfile
import unittest
from pathlib import Path

SCR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(SCR))


def _load(name: str):
    spec = importlib.util.spec_from_file_location(name, SCR / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


file_finding = _load("file_finding")
artifact = _load("artifact")
link_refs = artifact.link_refs

OLD = "the mistaken title needing correction now"
NEW = "the corrected title"
OLD_NAME = f"CR0001-{file_finding._slug(OLD)}.md"
NEW_NAME = f"CR0001-{file_finding._slug(NEW)}.md"


def _workspace(root: Path) -> Path:
    crd = root / "sdlc-studio" / "change-requests"
    crd.mkdir(parents=True)
    (crd / OLD_NAME).write_text(
        f"# CR-0001: {OLD}\n\n> **Status:** Proposed\n\n## Summary\n\nx\n\n"
        "## Revision History\n\n| Date | Author | Change |\n| --- | --- | --- |\n"
        "| 2026-07-23 | sdlc | Raised |\n", encoding="utf-8")
    (crd / "_index.md").write_text(
        "# CR Index\n\n## All Changes\n\n| ID | Title | Status |\n| --- | --- | --- |\n"
        f"| [CR-0001]({OLD_NAME}) | {OLD} | Proposed |\n", encoding="utf-8")
    return crd


class RetitleReferenceLinkTests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.root = Path(self._tmp.name)
        self.crd = _workspace(self.root)
        epics = self.root / "sdlc-studio" / "epics"
        epics.mkdir(parents=True)
        self.defn = epics / "EP0001-container.md"
        self.defn.write_text(
            "# EP0001: container\n\n> **Status:** Draft\n\nSee [the CR][cr] and [again][cr2].\n\n"
            f"[cr]: ../change-requests/{OLD_NAME}\n"
            f"[cr2]: <../change-requests/{OLD_NAME}#summary> \"Title\"\n"
            f"   [cr3]: ../change-requests/{OLD_NAME}#summary\n", encoding="utf-8")
        self.readme = self.root / "README.md"
        self.readme.write_text(
            f"# Project\n\nSee [the CR](sdlc-studio/change-requests/{OLD_NAME}).\n",
            encoding="utf-8")

    def test_both_links_point_at_the_new_name(self) -> None:
        r = artifact.retitle(self.root, "CR-0001", NEW)
        readme = self.readme.read_text(encoding="utf-8")
        defn = self.defn.read_text(encoding="utf-8")
        self.assertIn(f"(sdlc-studio/change-requests/{NEW_NAME})", readme)
        self.assertIn(f"[cr]: ../change-requests/{NEW_NAME}\n", defn)
        self.assertIn(f"[cr2]: <../change-requests/{NEW_NAME}#summary> \"Title\"\n", defn)
        self.assertIn(f"   [cr3]: ../change-requests/{NEW_NAME}#summary\n", defn)
        self.assertNotIn(OLD_NAME, readme + defn)
        self.assertEqual({"README.md", self.defn.relative_to(self.root).as_posix()},
                         set(r["references"]))
        self.assertEqual([], link_refs.inbound_references(self.root, OLD_NAME))

    def test_dry_run_names_both_references_and_writes_nothing(self) -> None:
        r = artifact.retitle(self.root, "CR-0001", NEW, dry_run=True)
        self.assertIn("README.md", r["references"])
        self.assertIn("sdlc-studio/epics/EP0001-container.md", r["references"])
        self.assertIn(OLD_NAME, self.readme.read_text(encoding="utf-8"))
        self.assertTrue((self.crd / OLD_NAME).exists())

    def test_examples_and_other_files_are_left_alone(self) -> None:
        other = "CR0002-other.md"
        self.readme.write_text(
            f"```\n[x]: sdlc-studio/change-requests/{OLD_NAME}\n```\n\n"
            f"    [y]: sdlc-studio/change-requests/{OLD_NAME}\n\n"
            f"Quoted `[z]: {OLD_NAME}` and [w]: not a def.\n\n"
            f"[keep]: sdlc-studio/change-requests/{other}\n", encoding="utf-8")
        before = self.readme.read_text(encoding="utf-8")
        self.assertEqual([], [x for x in link_refs.inbound_references(self.root, OLD_NAME)
                              if x["rel"] == "README.md"])
        r = artifact.retitle(self.root, "CR-0001", NEW)
        self.assertEqual(before, self.readme.read_text(encoding="utf-8"))
        self.assertNotIn("README.md", r["references"])

    def test_a_definition_after_a_code_span_is_not_a_definition(self) -> None:
        self.readme.write_text(f"`x`[z]: sdlc-studio/change-requests/{OLD_NAME}\n",
                               encoding="utf-8")
        self.assertEqual([], [r for r in link_refs.inbound_references(self.root, OLD_NAME)
                              if r["rel"] == "README.md"])
        text = self.readme.read_text(encoding="utf-8")
        self.assertEqual((text, 0), link_refs.rewrite_inbound_links(text, OLD_NAME, NEW_NAME))

    def test_a_definition_with_a_code_span_in_its_label_is_rewritten(self) -> None:
        self.readme.write_text(f"[`cr`]: sdlc-studio/change-requests/{OLD_NAME}\n",
                               encoding="utf-8")
        artifact.retitle(self.root, "CR-0001", NEW)
        self.assertEqual(f"[`cr`]: sdlc-studio/change-requests/{NEW_NAME}\n",
                         self.readme.read_text(encoding="utf-8"))

    def test_only_markdown_files_at_the_root_are_scanned(self) -> None:
        sub = self.root / "docs"
        sub.mkdir()
        deep = sub / "guide.md"
        deep.write_text(f"[a](../sdlc-studio/change-requests/{OLD_NAME})\n", encoding="utf-8")
        txt = self.root / "notes.txt"
        txt.write_text(f"[a](sdlc-studio/change-requests/{OLD_NAME})\n", encoding="utf-8")
        rels = [r["rel"] for r in link_refs.inbound_references(self.root, OLD_NAME)]
        self.assertIn("README.md", rels)
        self.assertNotIn("docs/guide.md", rels)
        self.assertNotIn("notes.txt", rels)

    def test_a_definition_found_is_marked_rewritable(self) -> None:
        refs = {r["rel"]: r for r in link_refs.inbound_references(self.root, OLD_NAME)}
        self.assertFalse(refs["README.md"]["immutable"])
        self.assertFalse(refs["sdlc-studio/epics/EP0001-container.md"]["immutable"])

    def test_rewrite_counts_definition_lines(self) -> None:
        text = f"[a]: x/{OLD_NAME}\nprose\n[b]: {OLD_NAME}#s\n"
        new, n = link_refs.rewrite_inbound_links(text, OLD_NAME, NEW_NAME)
        self.assertEqual(2, n)
        self.assertEqual(f"[a]: x/{NEW_NAME}\nprose\n[b]: {NEW_NAME}#s\n", new)


class DefinitionShapeTests(unittest.TestCase):
    """Which lines are definitions, and what a rewrite does to the rest of the file."""

    def _rewrite(self, text: str) -> tuple[str, int]:
        return link_refs.rewrite_inbound_links(text, OLD_NAME, NEW_NAME)

    def _found(self, text: str) -> list[dict]:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "README.md").write_bytes(text.encode("utf-8"))
            return link_refs.inbound_references(root, OLD_NAME)

    def test_a_tab_indented_definition_is_code_and_unchanged(self) -> None:
        for text in (f"\t[x]: {OLD_NAME}\n", f"    [x]: {OLD_NAME}\n",
                     f" \t[x]: {OLD_NAME}\n"):
            with self.subTest(text=text):
                self.assertEqual((text, 0), self._rewrite(text))
                self.assertEqual([], self._found(text))
        spaced = f"   [x]: {OLD_NAME}\n"
        self.assertEqual((f"   [x]: {NEW_NAME}\n", 1), self._rewrite(spaced))
        self.assertEqual(1, len(self._found(spaced)))

    def test_a_definition_in_a_blockquote_or_list_is_repointed(self) -> None:
        for lead in ("> ", ">", "> > ", "- ", "* ", "+ ", "1. ", "12) ", "  - ", "> - ", "-\t",
                     ">\t", "-  ", "1.    "):
            with self.subTest(lead=lead):
                text = f"{lead}[x]: ../a/{OLD_NAME}#s\n"
                self.assertEqual((f"{lead}[x]: ../a/{NEW_NAME}#s\n", 1), self._rewrite(text))
                self.assertEqual(1, len(self._found(text)))
        code = f">     [x]: {OLD_NAME}\n"
        self.assertEqual((code, 0), self._rewrite(code))
        self.assertEqual([], self._found(code))

    def test_a_list_item_opening_an_indented_code_block_is_not_a_definition(self) -> None:
        for lead in ("-     ", "-       ", "1.     ", "*      ", "- >     ", "-  \t  "):
            with self.subTest(lead=lead):
                text = f"{lead}[x]: {OLD_NAME}\n"
                self.assertEqual((text, 0), self._rewrite(text))
                self.assertEqual([], self._found(text))

    def test_suffix_and_empty_label_are_not_definitions(self) -> None:
        for text in (f"[x]: {OLD_NAME}.bak\n", f"[x]: <{OLD_NAME}.bak>\n",
                     f"[]: {OLD_NAME}\n", f"[ ]: {OLD_NAME}\n", f"> []: {OLD_NAME}\n"):
            with self.subTest(text=text):
                self.assertEqual((text, 0), self._rewrite(text))
                self.assertEqual([], self._found(text))

    def test_crlf_endings_are_kept(self) -> None:
        text = (f"# T\r\n\r\n[x]: {OLD_NAME}\r\nSee [a]({OLD_NAME}).\r\n"
                f"```\r\n[y]: {OLD_NAME}\r\n```\r\nlast")
        new, n = self._rewrite(text)
        self.assertEqual(2, n)
        self.assertEqual(
            f"# T\r\n\r\n[x]: {NEW_NAME}\r\nSee [a]({NEW_NAME}).\r\n"
            f"```\r\n[y]: {OLD_NAME}\r\n```\r\nlast", new)

    def test_a_crlf_file_stays_crlf_through_a_retitle(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _workspace(root)
            readme = root / "README.md"
            readme.write_bytes((
                f"# Project\r\n\r\nSee [the CR](sdlc-studio/change-requests/{OLD_NAME}).\r\n"
                f"\r\n[cr]: sdlc-studio/change-requests/{OLD_NAME}\r\n"
                f"```\r\n[ex]: {OLD_NAME}\r\n```\r\nend\r\n").encode("utf-8"))
            r = artifact.retitle(root, "CR-0001", NEW)
            data = readme.read_bytes()
            self.assertIn("README.md", r["references"])
            self.assertNotIn(b"\n", data.replace(b"\r\n", b""))
            self.assertEqual(9, data.count(b"\r\n"))
            self.assertIn(f"(sdlc-studio/change-requests/{NEW_NAME})".encode(), data)
            self.assertIn(f"[cr]: sdlc-studio/change-requests/{NEW_NAME}\r\n".encode(), data)
            self.assertIn(f"[ex]: {OLD_NAME}\r\n".encode(), data)

    def test_mixed_and_unusual_endings_survive_a_rewrite(self) -> None:
        text = f"a\r\n[x]: {OLD_NAME}\nb\r[y]: {OLD_NAME}\x0cc\n\n"
        new, n = self._rewrite(text)
        self.assertEqual(2, n)
        self.assertEqual(text.replace(OLD_NAME, NEW_NAME), new)
        fenced = f"```\r\n[x]: {OLD_NAME}\r\n```\r\n"
        self.assertEqual((fenced, 0), self._rewrite(fenced))


class BlockquoteTabRefDefTests(unittest.TestCase):
    """A tab straight after `>` gives the marker one column and the rest of the tab's width to
    the content, so the definition's indent is counted from one column past the marker."""

    def test_a_tab_after_the_marker_counts_one_column_to_the_marker(self) -> None:
        self.assertIsNotNone(link_refs._ref_def(">\t [a]: /x.md"))
        self.assertIsNone(link_refs._ref_def(">\t  [a]: /x.md"), "indented code")


if __name__ == "__main__":
    unittest.main()
