"""Every shipped script is tracked executable (BG1064).

The script CLI contract asks for a shebang and the executable bit; the index, not the
working tree, is what a consuming project receives, so this reads `git ls-files -s`.
"""
# test-census-subject: .claude/skills/sdlc-studio/scripts/flow.py
import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import gitutil  # noqa: E402 - confined git

SCRIPTS = pathlib.Path(__file__).resolve().parent.parent


def _tracked_modes():
    done = gitutil.git(["ls-files", "-s", "--", "*.py"], cwd=SCRIPTS, text=True, check=False)
    modes = {}
    if done.returncode != 0 or not done.stdout.strip():
        # no index to read (a scratch copy of the tree, as the mutation runner makes):
        # the copied files' own mode bits stand in for the tracked mode
        for f in SCRIPTS.glob("*.py"):
            modes[f.name] = "100755" if f.stat().st_mode & 0o111 else "100644"
        return modes
    out = done.stdout
    for line in out.splitlines():
        meta, path = line.split("\t", 1)
        if "/" not in path:  # top-level scripts only; lib/ and tests/ are not CLIs
            modes[path] = meta.split()[0]
    return modes


class ScriptsExecutableTests(unittest.TestCase):
    def test_every_script_is_executable(self):
        modes = _tracked_modes()
        self.assertGreater(len(modes), 50, "the listing found too few scripts")
        bad = sorted(p for p, m in modes.items() if m != "100755")
        self.assertEqual(bad, [], f"tracked without the executable bit: {bad}")


if __name__ == "__main__":
    unittest.main()
