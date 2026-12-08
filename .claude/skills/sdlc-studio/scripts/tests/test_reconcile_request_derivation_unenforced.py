"""BG1819: in a project that does not enforce two backlogs, detect names a finished request."""
import contextlib
import io
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import reconcile  # noqa: E402


class UnenforcedRequestDerivationTests(unittest.TestCase):
    def _root(self, children, enforce=False):
        d = tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        root = Path(d.name)
        (root / "sdlc-studio").mkdir(parents=True)
        if enforce:
            (root / "sdlc-studio" / ".config.yaml").write_text(
                "two_backlog:\n  enforce: true\n", encoding="utf-8")
        crd = root / "sdlc-studio" / "change-requests"
        crd.mkdir()
        into = f"> **Decomposed-into:** {', '.join(children)}\n" if children else ""
        (crd / "CR0001-x.md").write_text(
            f"# CR-0001: c\n\n> **Status:** In Progress\n> **Size:** M\n{into}\n## Summary\n\nx\n",
            encoding="utf-8")
        (crd / "_index.md").write_text(
            "# CRs\n\n| ID | Title | Status |\n| --- | --- | --- |\n"
            "| [CR0001](CR0001-x.md) | c | In Progress |\n", encoding="utf-8")
        if children:
            sd = root / "sdlc-studio" / "stories"
            sd.mkdir()
            (sd / "_index.md").write_text(
                "# Stories\n\n| ID | Title | Status |\n| --- | --- | --- |\n"
                "| [US0001](US0001-s.md) | s | Done |\n", encoding="utf-8")
            (sd / "US0001-s.md").write_text(
                "# US0001: s\n\n> **Status:** Done\n> **Parent:** CR0001\n> **Points:** 2\n",
                encoding="utf-8")
        return root

    def _run(self, *argv):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            rc = reconcile.main(list(argv))
        return rc, out.getvalue()

    def test_ac1_unenforced_detect_advises_a_resolved_cr_without_drift(self):
        root = self._root(["US0001"])
        rc, out = self._run("detect", "--root", str(root))
        self.assertIn("advisory (finished-request): CR0001", out)
        self.assertIn("transition.py set --id CR0001 --status", out)
        self.assertEqual(rc, 0)
        self.assertIn("drift_items=0", out)
        self._run("apply", "--root", str(root))
        text = (root / "sdlc-studio/change-requests/CR0001-x.md").read_text(encoding="utf-8")
        self.assertIn("> **Status:** In Progress", text)

    def test_ac2_control_unenforced_detect_reports_no_undecomposed_drift(self):
        root = self._root([])
        rc, out = self._run("detect", "--root", str(root))
        self.assertEqual(rc, 0)
        self.assertNotIn("undecomposed", out)
        self.assertNotIn("finished-request", out)

    def test_enforced_project_reports_drift_not_an_advisory(self):
        root = self._root(["US0001"], enforce=True)
        rc, out = self._run("detect", "--root", str(root))
        self.assertEqual(rc, 1)
        self.assertIn("request-derivable CR0001", out)
        self.assertNotIn("advisory (finished-request)", out)


if __name__ == "__main__":
    unittest.main()
