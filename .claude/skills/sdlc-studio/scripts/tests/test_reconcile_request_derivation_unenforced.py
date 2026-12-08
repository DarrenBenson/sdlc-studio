"""BG1819: in a project that does not enforce two backlogs, detect names a finished request."""
import contextlib
import io
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import reconcile  # noqa: E402
import gitutil  # noqa: E402


class UnenforcedRequestDerivationTests(unittest.TestCase):
    def _root(self, children, enforce=False, child_status="Done", question=False):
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
            f"# CR-0001: c\n\n> **Status:** In Progress\n> **Size:** M\n{into}\n## Summary\n\nx\n"
            + ("\n## Open Questions\n\n- [ ] still open?\n" if question else ""),
            encoding="utf-8")
        (crd / "_index.md").write_text(
            "# CRs\n\n| ID | Title | Status |\n| --- | --- | --- |\n"
            "| [CR0001](CR0001-x.md) | c | In Progress |\n", encoding="utf-8")
        if children:
            sd = root / "sdlc-studio" / "stories"
            sd.mkdir()
            (sd / "_index.md").write_text(
                "# Stories\n\n| ID | Title | Status |\n| --- | --- | --- |\n"
                f"| [US0001](US0001-s.md) | s | {child_status} |\n", encoding="utf-8")
            (sd / "US0001-s.md").write_text(
                f"# US0001: s\n\n> **Status:** {child_status}\n> **Parent:** CR0001\n> **Points:** 2\n",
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
        self.assertIn("transition.py set --id CR0001 --status Complete`", out)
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

    def _transition_cli(self, root, rid, status):
        scripts = Path(__file__).resolve().parent.parent
        return subprocess.run(
            [sys.executable, str(scripts / "transition.py"), "set", "--root", str(root),
             "--id", rid, "--status", status],
            capture_output=True, text=True, env=gitutil.git_env(), check=False)

    def test_advised_command_is_accepted_when_no_gate_refuses(self):
        root = self._root(["US0001"])
        _, out = self._run("detect", "--root", str(root))
        self.assertIn("transition.py set --id CR0001 --status Complete`", out)
        done = self._transition_cli(root, "CR0001", "Complete")
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)

    def test_advisory_names_the_refusing_gate_not_a_command_the_ladder_refuses(self):
        root = self._root(["US0001"], question=True)
        _, out = self._run("detect", "--root", str(root))
        line = [x for x in out.splitlines() if "advisory (finished-request)" in x][0]
        self.assertNotIn("transition.py set", line)
        self.assertIn("Open Question", line)
        refused = self._transition_cli(root, "CR0001", "Complete")
        self.assertNotEqual(refused.returncode, 0)
        self.assertIn("Open Question", refused.stdout + refused.stderr)

    def test_unresolved_child_is_not_named_and_apply_leaves_the_request(self):
        root = self._root(["US0001"], child_status="In Progress")
        rc, out = self._run("detect", "--root", str(root))
        self.assertNotIn("finished-request", out)
        self.assertEqual(rc, 0)
        self._run("apply", "--root", str(root))
        text = (root / "sdlc-studio/change-requests/CR0001-x.md").read_text(encoding="utf-8")
        self.assertIn("> **Status:** In Progress", text)

    def test_scoped_detect_prints_no_finished_request_advisory(self):
        root = self._root(["US0001"])
        _, out = self._run("detect", "--root", str(root), "--scope", "crs")
        self.assertNotIn("finished-request", out)

    def test_enforced_project_reports_drift_not_an_advisory(self):
        root = self._root(["US0001"], enforce=True)
        rc, out = self._run("detect", "--root", str(root))
        self.assertEqual(rc, 1)
        self.assertIn("request-derivable CR0001", out)
        self.assertNotIn("advisory (finished-request)", out)


if __name__ == "__main__":
    unittest.main()
