"""BG1863: a textconv diff driver hands the parser converted text, so `changed_lines` must ask
git for the raw diff (`--no-textconv`) to name the lines the change really touched."""
from __future__ import annotations

import importlib.util
import os
import sys
import tempfile
import unittest
import unittest.mock
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import gitutil  # noqa: E402

SCRIPT = HERE.parent / "mutation.py"


def _load():
    spec = importlib.util.spec_from_file_location("mutation", SCRIPT)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    sys.modules["mutation"] = mod
    spec.loader.exec_module(mod)
    return mod


class ChangedLinesTextconvTests(unittest.TestCase):
    def test_textconv_driver_still_reports_changed_lines(self) -> None:
        mut = _load()
        with tempfile.TemporaryDirectory() as d:
            root = Path(d) / "repo"
            root.mkdir()
            gitutil.git(["init", "-q"], root)
            (root / "a.py").write_text("\n".join(f"x = {i}" for i in range(10)) + "\n",
                                       encoding="utf-8")
            (root / ".gitattributes").write_text("*.py diff=conv\n", encoding="utf-8")
            gitutil.git(["add", "-A"], root)
            gitutil.git(["commit", "-qm", "base"], root)
            lines = (root / "a.py").read_text(encoding="utf-8").splitlines()
            lines[4] = "x = 999"
            (root / "a.py").write_text("\n".join(lines) + "\n", encoding="utf-8")
            tool = Path(d) / "conv.sh"
            tool.write_text('#!/bin/sh\ntail -n +4 "$1"\n', encoding="utf-8")   # drops 3 lines
            tool.chmod(0o755)
            gitutil.git(["config", "diff.conv.textconv", str(tool)], root)
            fixture_env = gitutil.git_env(GIT_CONFIG_PARAMETERS="")
            shown = gitutil.git(["diff", "-U0", "HEAD"], root, text=True,
                                env_extra=fixture_env).stdout
            self.assertIn("@@ -2 +2 @@", shown)   # Given: git itself reports the shifted line
            with unittest.mock.patch.dict(os.environ, fixture_env, clear=True):
                changed = mut.changed_lines(root, "HEAD")
            self.assertEqual(changed, {str(root / "a.py"): {5}})


if __name__ == "__main__":
    unittest.main()
