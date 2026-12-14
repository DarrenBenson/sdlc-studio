"""`command_audit.py examples` runs every shipped script example and names each that fails.
"""
# test-census-subject: .claude/skills/sdlc-studio/scripts/command_audit.py
# test-census-subject: .claude/skills/sdlc-studio/SKILL.md
# test-census-subject: .claude/skills/sdlc-studio/help/audit.md
# test-census-subject: .claude/skills/sdlc-studio/help/bug.md
# test-census-subject: .claude/skills/sdlc-studio/help/cr.md
# test-census-subject: .claude/skills/sdlc-studio/help/decisions.md
# test-census-subject: .claude/skills/sdlc-studio/help/deploy.md
# test-census-subject: .claude/skills/sdlc-studio/help/gate.md
# test-census-subject: .claude/skills/sdlc-studio/help/handoff.md
# test-census-subject: .claude/skills/sdlc-studio/help/issue.md
# test-census-subject: .claude/skills/sdlc-studio/help/mutation.md
# test-census-subject: .claude/skills/sdlc-studio/help/persona.md
# test-census-subject: .claude/skills/sdlc-studio/help/refine.md
# test-census-subject: .claude/skills/sdlc-studio/help/review.md
# test-census-subject: .claude/skills/sdlc-studio/help/sprint.md
# test-census-subject: .claude/skills/sdlc-studio/help/triage.md
# test-census-subject: .claude/skills/sdlc-studio/help/verify.md
from __future__ import annotations

import importlib.util
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

_SCRIPTS = Path(__file__).resolve().parent.parent
_REPO = _SCRIPTS.parents[3]


def _load():
    spec = importlib.util.spec_from_file_location("command_audit", _SCRIPTS / "command_audit.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules["command_audit"] = mod
    spec.loader.exec_module(mod)
    return mod


ca = _load()

#: A tiny skill script: `--name` is required, `--crash` raises, and `--refuse` refuses on a
#: field it names as required.
_FAKE = '''import argparse, sys
p = argparse.ArgumentParser(prog="fake.py")
p.add_argument("verb", choices=["go"])
p.add_argument("--name", required=True)
p.add_argument("--crash", action="store_true")
p.add_argument("--refuse", action="store_true")
p.add_argument("--absent", action="store_true")
a = p.parse_args()
if a.crash:
    raise RuntimeError("boom")
if a.refuse:
    print("refused: missing required field(s): severity", file=sys.stderr)
    sys.exit(1)
if a.absent:
    print("no artefact with id " + a.name, file=sys.stderr)
    sys.exit(2)
print("ok " + a.name)
'''

_GOOD_PAGE = '''# good

```bash
python3 <skill>/scripts/fake.py go --name "<id>"   # a placeholder the scratch project seeds
python3 "$CLAUDE_SKILL_DIR/scripts/fake.py" go \\
  --name "[not optional] ..." || exit 1
python3 scripts/fake.py go --name x --absent   # a refusal that is not the example's fault
```

```yaml
python3 <skill>/scripts/fake.py --bogus   # not a shell fence, so not an example
```
'''

_BROKEN_PAGE = '''# broken

Some prose.

```bash
python3 <skill>/scripts/fake.py go --name x --bogus
python3 <skill>/scripts/fake.py go --name x --crash
python3 <skill>/scripts/fake.py go --name x --refuse
python3 <skill>/scripts/missing.py go
```

<!-- example: no-run (needs a real run's history) -->
```bash
python3 <skill>/scripts/fake.py go --bogus
```
'''


def _skill(root: Path, pages: dict[str, str]) -> Path:
    skill = root / ".claude" / "skills" / "sdlc-studio"
    (skill / "scripts").mkdir(parents=True)
    (skill / "help").mkdir()
    (skill / "SKILL.md").write_text("# SKILL\n", encoding="utf-8")
    (skill / "scripts" / "fake.py").write_text(_FAKE, encoding="utf-8")
    for name, body in pages.items():
        (skill / "help" / name).write_text(body, encoding="utf-8")
    return skill


class ExampleRunTests(unittest.TestCase):

    def test_a_broken_example_is_reported_and_a_marked_one_is_skipped_with_its_reason(self):
        with tempfile.TemporaryDirectory() as tmp:
            _skill(Path(tmp), {"good.md": _GOOD_PAGE, "broken.md": _BROKEN_PAGE})
            result = ca.run_examples(tmp, workers=2)
        by_line = {(e["file"], e["line"]): e for e in result["examples"]}
        # The good page: three examples, each written with a different prefix, all pass; the
        # yaml fence is not read.
        for line in (4, 5, 7):
            self.assertEqual("pass", by_line[("help/good.md", line)]["status"],
                             by_line[("help/good.md", line)])
        self.assertNotIn(("help/good.md", 11), by_line)
        # The broken page: each failure is named with its file, line and kind.
        reasons = {line: by_line[("help/broken.md", line)] for line in (6, 7, 8, 9)}
        self.assertEqual({"fail"}, {e["status"] for e in reasons.values()})
        self.assertIn("usage error", reasons[6]["reason"])
        self.assertIn("--bogus", reasons[6]["reason"])
        self.assertEqual("traceback", reasons[7]["reason"])
        self.assertIn("required", reasons[8]["reason"])
        self.assertEqual("no such script", reasons[9]["reason"])
        # The marked fence is skipped, with its reason, and is never run.
        skipped = by_line[("help/broken.md", 14)]
        self.assertEqual(("skip", "needs a real run's history"),
                         (skipped["status"], skipped["reason"]))
        self.assertEqual({"ran": 7, "pass": 3, "fail": 4, "skip": 1}, result["summary"])
        report = ca.render_examples(result)
        self.assertIn("FAIL help/broken.md:6: usage error", report)
        self.assertIn("SKIP help/broken.md:14: needs a real run's history", report)

    def test_every_shipped_example_runs_or_is_marked(self):
        result = ca.run_examples(str(_REPO))
        self.assertTrue(result["applicable"])
        # Not vacuous: the shipped pages hold over a hundred examples.
        self.assertGreater(result["summary"]["ran"], 100)
        failing = [f"{e['file']}:{e['line']}: {e['reason']}" for e in result["examples"]
                   if e["status"] == "fail"]
        self.assertEqual([], failing, "\n".join(failing))
        self.assertEqual([], [e for e in result["examples"]
                              if e["status"] == "skip" and not e["reason"].strip()])

    def test_the_exit_code_reflects_a_broken_example(self):
        cli = [sys.executable, str(_SCRIPTS / "command_audit.py"), "examples", "--root"]
        with tempfile.TemporaryDirectory() as bad, tempfile.TemporaryDirectory() as good:
            _skill(Path(bad), {"good.md": _GOOD_PAGE, "broken.md": _BROKEN_PAGE})
            _skill(Path(good), {"good.md": _GOOD_PAGE})
            red = subprocess.run([*cli, bad], capture_output=True, text=True, timeout=120)
            green = subprocess.run([*cli, good], capture_output=True, text=True, timeout=120)
        self.assertEqual(1, red.returncode, red.stdout + red.stderr)
        self.assertIn("FAIL help/broken.md:6", red.stdout)
        self.assertEqual(0, green.returncode, green.stdout + green.stderr)
        self.assertIn("3 ran, 3 passed, 0 failed, 0 skipped", green.stdout)

    def test_a_skip_with_no_reason_fails_the_gate(self):
        page = "# x\n\n<!-- example: no-run () -->\n```bash\npython3 <skill>/scripts/fake.py go\n```\n"
        with tempfile.TemporaryDirectory() as tmp:
            _skill(Path(tmp), {"x.md": page})
            run = subprocess.run([sys.executable, str(_SCRIPTS / "command_audit.py"), "examples",
                                  "--root", tmp], capture_output=True, text=True, timeout=120)
        self.assertEqual(1, run.returncode, run.stdout)
        self.assertIn("SKIP help/x.md:5: (no reason)", run.stdout)


class ExampleExtractionTests(unittest.TestCase):

    def test_prefixes_continuations_operators_and_synopsis_brackets(self):
        argv = ca._example_argv
        self.assertEqual(["python3", "<skill>/scripts/a.py", "x", "--k", "[v] w"],
                         argv('python3 <skill>/scripts/a.py x --k "[v] w" || exit 1'))
        self.assertEqual(["python3", "scripts/a.py", "--t", "a"],
                         argv("python3 scripts/a.py --t a [<test> ...]   # comment"))
        self.assertEqual(["python3", "$CLAUDE_SKILL_DIR/scripts/a.py", "--q", "..."],
                         argv('python3 "$CLAUDE_SKILL_DIR/scripts/a.py" --q "..." | head'))
        self.assertIsNone(argv("python3 tools/check.py --x"))
        self.assertIsNone(argv("echo python3 <skill>/scripts/a.py"))

    def test_the_placeholder_table_is_fixed(self):
        skill = Path("/s")
        out = ca._substitute(["python3", "<skill>/scripts/a.py", "--unit", "<unit>", "--id",
                              "x<id>", "--why", "<why it holds>", "$1"],
                             skill, Path("/m.txt"), "US-1")
        self.assertEqual([sys.executable, "/s/scripts/a.py", "--unit", "US-1", "--id", "xUS-1",
                          "--why", "why it holds", "/m.txt"], out)


if __name__ == "__main__":
    unittest.main()
