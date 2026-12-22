"""Refine hands a request's `Provenance: external` stamp to every story it mints.

Each test drives the shipped `refine.py` and `verify_ac.py` entry points over a throwaway
workspace, so the stamp is read back the way the shell gate reads it.
"""
from __future__ import annotations

import contextlib
import io
import sys
import tempfile
import unittest
from pathlib import Path

_SCRIPTS = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(_SCRIPTS))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import loader  # noqa: E402 - the canonical way to import a script under test
from lib import sdlc_md  # noqa: E402

refine = loader.load_script("refine")
verify_ac = loader.load_script("verify_ac")

_STAMP = "> **Provenance:** external"


def _run(main, *argv: str) -> tuple[int, str, str]:
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = main(list(argv))
    return code, out.getvalue(), err.getvalue()


class RefineExternalProvenanceTests(unittest.TestCase):

    def setUp(self) -> None:
        d = tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.root = Path(d.name)
        ws = self.root / "sdlc-studio"
        ws.mkdir()
        (ws / ".config.yaml").write_text("two_backlog:\n  enforce: true\n", encoding="utf-8")
        (self.root / "src").mkdir()
        (self.root / "src" / "a.py").write_text("", encoding="utf-8")
        (ws / "change-requests").mkdir()
        self.crs = {n: self._cr(n, external=ext) for n, ext in ((1, True), (2, False))}

    def _cr(self, n: int, external: bool) -> Path:
        stamp = f"{_STAMP}\n" if external else ""
        path = self.root / "sdlc-studio" / "change-requests" / f"CR000{n}-x.md"
        path.write_text(f"# CR-000{n}: a request\n\n> **Status:** Approved\n> **Priority:** P1\n"
                        f"> **Type:** Improvement\n> **Size:** L\n{stamp}> **Affects:** src/a.py\n\n"
                        "## Summary\n\ns\n\n## Acceptance Criteria\n\n- [ ] **AC1** it holds\n\n"
                        "## Impact\n\ni\n", encoding="utf-8")
        return path

    def _refine(self, verb: str, cr: str, *stories: str) -> list[Path]:
        argv = [verb, "--request", cr, "--epic-title", f"Epic {cr}"]
        if verb == "apply":
            argv.append("--skip-personas")
        for s in stories:
            argv += ["--story", s]
        code, _out, err = _run(refine.main, *argv, "--root", str(self.root))
        self.assertEqual(code, 0, err)
        return [p for p in sdlc_md.artifact_files("story", self.root)
                if f"**Delivers:** {cr}" in p.read_text(encoding="utf-8")]

    def test_apply_and_add_stamp_every_story(self) -> None:
        applied = self._refine("apply", "CR0001", "First|2", "Second|3")
        self.assertEqual(len(applied), 2)
        added = self._refine("add", "CR0001", "Third|2")
        stories = {p: p.read_text(encoding="utf-8") for p in added}
        self.assertEqual(len(stories), 3)
        for p, text in stories.items():
            self.assertEqual(text.count(_STAMP), 1, p.name)
            self.assertEqual(sdlc_md.extract_field(text, "Provenance"), "external")

    def test_the_stamp_is_the_one_verify_ac_reads_and_an_ordinary_request_adds_none(self) -> None:
        external = self._refine("apply", "CR0001", "First|2")[0]
        ordinary = self._refine("apply", "CR0002", "Other|2")[0]
        self.assertNotIn("Provenance", ordinary.read_text(encoding="utf-8"))
        for story in (external, ordinary):
            text = story.read_text(encoding="utf-8")
            body = text[:text.index("## Acceptance Criteria")]
            story.write_text(f"{body}## Acceptance Criteria\n\n- [ ] **AC1** it behaves\n"
                             "  - **Verify:** shell true\n", encoding="utf-8")
        code, out, err = _run(verify_ac.main, "run", "--story", str(external), "--dry-run",
                              "--root", str(self.root))
        self.assertNotEqual(code, 0, out)
        self.assertIn("shell execution disabled", out + err)
        # Positive control: the unstamped request's story runs the same shell line and passes.
        code, out, err = _run(verify_ac.main, "run", "--story", str(ordinary), "--dry-run",
                              "--root", str(self.root))
        self.assertEqual(code, 0, out + err)
        self.assertNotIn("shell execution disabled", out + err)

    def test_a_story_added_into_an_existing_epic_is_stamped_too(self) -> None:
        first = self._refine("apply", "CR0001", "First|2")[0]
        epic = sdlc_md.extract_field(first.read_text(encoding="utf-8"), "Epic")
        argv = ["add", "--request", "CR0001", "--into", epic, "--story", "Into|2",
                "--root", str(self.root)]
        code, _out, err = _run(refine.main, *argv)
        self.assertEqual(code, 0, err)
        into = [p for p in self._stories("CR0001") if p != first]
        self.assertEqual(len(into), 1)
        self.assertEqual(sdlc_md.extract_field(into[0].read_text(encoding="utf-8"),
                                               "Provenance"), "external")

    def _stories(self, cr: str) -> list[Path]:
        return [p for p in sdlc_md.artifact_files("story", self.root)
                if f"**Delivers:** {cr}" in p.read_text(encoding="utf-8")]

    def test_the_reference_states_the_carry_and_its_opposite(self) -> None:
        text = " ".join((_SCRIPTS.parent / "reference-cr.md").read_text(encoding="utf-8").split())
        self.assertIn("A CR stamped `Provenance: external` hands that stamp to every story "
                      "`refine apply` or `refine add` mints from it, so the verify shell gate "
                      "refuses the shell verifiers of each story; a CR with no stamp mints "
                      "stories with none.", text)


if __name__ == "__main__":
    unittest.main()
