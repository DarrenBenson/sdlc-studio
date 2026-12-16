"""`command_audit.py examples` runs every shipped script example and names each that fails.

BG2007. Running all of the shipped examples cost about 53s on the commit gate (19s measured on a
16-core machine), so the whole-tree run is deferred to the push boundary (`boundary_only`),
and each commit runs a cheap in-process check over the same examples instead (about 2s): each
names a real script whose parser accepts its arguments.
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
# test-selection: reaches .claude/skills/sdlc-studio/SKILL.md
# test-selection: reaches .claude/skills/sdlc-studio/help/audit.md
# test-selection: reaches .claude/skills/sdlc-studio/help/bug.md
# test-selection: reaches .claude/skills/sdlc-studio/help/cr.md
# test-selection: reaches .claude/skills/sdlc-studio/help/decisions.md
# test-selection: reaches .claude/skills/sdlc-studio/help/deploy.md
# test-selection: reaches .claude/skills/sdlc-studio/help/gate.md
# test-selection: reaches .claude/skills/sdlc-studio/help/handoff.md
# test-selection: reaches .claude/skills/sdlc-studio/help/issue.md
# test-selection: reaches .claude/skills/sdlc-studio/help/mutation.md
# test-selection: reaches .claude/skills/sdlc-studio/help/persona.md
# test-selection: reaches .claude/skills/sdlc-studio/help/refine.md
# test-selection: reaches .claude/skills/sdlc-studio/help/review.md
# test-selection: reaches .claude/skills/sdlc-studio/help/sprint.md
# test-selection: reaches .claude/skills/sdlc-studio/help/triage.md
# test-selection: reaches .claude/skills/sdlc-studio/help/verify.md
from __future__ import annotations

import ast
import contextlib
import importlib.util
import io
import subprocess
import sys
import tempfile
import unittest
from unittest import mock
from pathlib import Path

_SCRIPTS = Path(__file__).resolve().parent.parent
_REPO = _SCRIPTS.parents[3]
sys.path.insert(0, str(_SCRIPTS / "lib"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import surface  # noqa: E402 - loads a script under its own module name, as the CLI would
from boundary import at_boundary, boundary_only  # noqa: E402 - the per-commit / boundary split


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


def _parse_failures(root: Path) -> tuple[int, list[str]]:
    """The cheap per-commit check: `(examples checked, failures)` for every runnable example.

    Each example's script must exist and have a `build_parser()`, and that parser must accept
    the example's arguments with its placeholders filled; a script's `_with_default_verb` is
    applied first, as its `main()` does. No example is run: each script is imported and its
    parser built and asked to parse, so this catches
    the missing script, the unknown flag or verb and the missing required flag, and leaves a
    traceback or a runtime refusal to the whole-tree run at the push.
    """
    skill = ca._skill_dir(str(root)).resolve()  # noqa: SLF001
    checked, failures = 0, []
    for ex in ca.extract_examples(skill):
        if ex["no_run"] is not None:
            if not ex["no_run"].strip():
                failures.append(f"{ex['file']}:{ex['line']}: a skip with no reason")
            continue
        checked += 1
        where = f"{ex['file']}:{ex['line']}"
        argv = ca._substitute(ex["argv"], skill, Path("/message.txt"), "US0001")  # noqa: SLF001
        script = Path(argv[1])
        if not script.is_file():
            failures.append(f"{where}: no such script")
            continue
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            mod = surface._load(script)  # noqa: SLF001
        build = getattr(mod, "build_parser", None)
        if not callable(build):
            failures.append(f"{where}: {script.name} has no build_parser")
            continue
        args = list(argv[2:])
        rewrite = getattr(mod, "_with_default_verb", None)
        if callable(rewrite):
            args = rewrite(args)
        out = io.StringIO()
        try:
            with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
                build().parse_args(args)
        except SystemExit as exc:
            if exc.code not in (0, None):
                last = (out.getvalue().strip().splitlines() or ["(no message)"])[-1]
                failures.append(f"{where}: usage error: {last[:200]}")
    return checked, failures


#: A fixture script the parse check can load: its parser is built by `build_parser()` and it
#: does nothing at import.
_PARSED = '''import argparse
def build_parser():
    p = argparse.ArgumentParser(prog="parsed.py")
    p.add_argument("verb", choices=["go"])
    p.add_argument("--name", required=True)
    return p
if __name__ == "__main__":
    build_parser().parse_args()
'''

_PARSED_PAGE = '''# parsed

```bash
python3 <skill>/scripts/parsed.py go --name "<id>"
python3 <skill>/scripts/parsed.py go --name x --bogus
python3 <skill>/scripts/parsed.py go
python3 <skill>/scripts/parsed.py stop --name x
python3 <skill>/scripts/gone.py go
python3 <skill>/scripts/bare.py go
```

<!-- example: no-run () -->
```bash
python3 <skill>/scripts/parsed.py go --name x
```
'''


class ExampleParseCheckTests(unittest.TestCase):
    """BG2007. The per-commit half: every shipped example parses, with no example run."""

    def test_every_shipped_example_names_a_real_script_whose_parser_accepts_it(self):
        checked, failures = _parse_failures(_REPO)
        # Not vacuous: the shipped pages hold over a hundred runnable examples.
        self.assertGreater(checked, 100)
        self.assertEqual([], failures, "\n".join(failures))

    def test_the_parse_check_names_each_broken_example_and_passes_a_good_one(self):
        with tempfile.TemporaryDirectory() as tmp:
            skill = _skill(Path(tmp), {"parsed.md": _PARSED_PAGE})
            (skill / "scripts" / "parsed.py").write_text(_PARSED, encoding="utf-8")
            (skill / "scripts" / "bare.py").write_text("X = 1\n", encoding="utf-8")
            checked, failures = _parse_failures(Path(tmp))
        self.assertEqual(6, checked)
        by_line = {f.split(": ", 1)[0]: f.split(": ", 1)[1] for f in failures}
        self.assertNotIn("help/parsed.md:4", by_line)
        self.assertIn("--bogus", by_line["help/parsed.md:5"])
        self.assertIn("required", by_line["help/parsed.md:6"])
        self.assertIn("invalid choice", by_line["help/parsed.md:7"])
        self.assertEqual("no such script", by_line["help/parsed.md:8"])
        self.assertEqual("bare.py has no build_parser", by_line["help/parsed.md:9"])
        self.assertEqual("a skip with no reason", by_line["help/parsed.md:14"])
        self.assertEqual(6, len(failures), failures)

    def test_a_script_that_supplies_its_default_verb_is_parsed_as_its_main_does(self):
        with tempfile.TemporaryDirectory() as tmp:
            skill = _skill(Path(tmp), {"v.md": "# v\n\n```bash\n"
                                               "python3 <skill>/scripts/verbed.py --n 8\n```\n"})
            (skill / "scripts" / "verbed.py").write_text(
                "import argparse\n"
                "def _with_default_verb(argv):\n"
                "    return argv if argv[:1] == ['run'] else ['run', *argv]\n"
                "def build_parser():\n"
                "    p = argparse.ArgumentParser()\n"
                "    p.add_argument('verb', choices=['run'])\n"
                "    p.add_argument('--n')\n"
                "    return p\n", encoding="utf-8")
            self.assertEqual((1, []), _parse_failures(Path(tmp)))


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

    @boundary_only("it runs every shipped example against a seeded scratch project, about 53s "
                   "on the commit gate (BG2007). Each commit still runs ExampleParseCheckTests "
                   "over the same examples in about 2s, which names a missing script, an unknown flag "
                   "or verb and a missing required flag; what defers is a traceback or a runtime "
                   "refusal, which the script's own tests meet on the commit that changes it")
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


#: BG2025. Every fence language the extractor declares, written out here rather than read from
#: `ca.SHELL_LANGS`, so narrowing the set fails a test and widening it owes one.
_LANGS = ("bash", "sh", "shell", "console", "zsh")
#: BG2025. One written form for each `_SKILL_PREFIX_RE` branch, with the branch it alone pins.
_PREFIXES = {
    "<skill>/": "<skill>/scripts/fake.py",
    "$CLAUDE_SKILL_DIR/": '"$CLAUDE_SKILL_DIR/scripts/fake.py"',
    "${CLAUDE_SKILL_DIR:-...}/": '"${CLAUDE_SKILL_DIR:-.claude/skills/sdlc-studio}/scripts/fake.py"',
    ".claude/skills/sdlc-studio/": ".claude/skills/sdlc-studio/scripts/fake.py",
    "./.claude/skills/sdlc-studio/": "./.claude/skills/sdlc-studio/scripts/fake.py",
    "none": "scripts/fake.py",
}


def test_a_console_fence_example_is_extracted():
    """BG2025 AC2. A `$`-prompted line in a console fence is extracted with its prompt stripped
    and run; an unprompted line there is the command's output and is neither extracted nor run."""
    page = ("# c\n\n```console\n"
            "$ python3 <skill>/scripts/fake.py go --name \"<id>\"\n"
            "python3 <skill>/scripts/fake.py --bogus\n"
            "$ python3 <skill>/scripts/fake.py go --name x --bogus\n"
            "```\n")
    with tempfile.TemporaryDirectory() as tmp:
        skill = _skill(Path(tmp), {"c.md": page})
        extracted = ca.extract_examples(skill)
        assert [(e["line"], e["command"]) for e in extracted] == [
            (4, 'python3 <skill>/scripts/fake.py go --name "<id>"'),
            (6, "python3 <skill>/scripts/fake.py go --name x --bogus")]
        result = ca.run_examples(tmp, workers=2)
    by_line = {e["line"]: e for e in result["examples"]}
    # Run, not only listed: the good line passes and the broken one fails on its usage error.
    assert by_line[4]["status"] == "pass", by_line[4]
    assert by_line[6]["status"] == "fail" and "--bogus" in by_line[6]["reason"], by_line[6]
    assert 5 not in by_line
    assert result["summary"] == {"ran": 2, "pass": 1, "fail": 1, "skip": 0}


def test_each_skill_prefix_branch_is_pinned():
    """BG2025 AC3. Each `_SKILL_PREFIX_RE` branch has a written form only it matches, and that
    form is extracted and resolved to the skill's own script; a near miss is not an example."""
    skill = Path("/s")
    for branch, written in _PREFIXES.items():
        argv = ca._example_argv(f"python3 {written} go --name x")  # noqa: SLF001
        assert argv is not None, f"the {branch} prefix is not extracted"
        assert argv[2:] == ["go", "--name", "x"], (branch, argv)
        out = ca._substitute(argv, skill, Path("/m.txt"), "US-1")  # noqa: SLF001
        assert out[1] == "/s/scripts/fake.py", (branch, out)
    # The bare `${CLAUDE_SKILL_DIR}` form rides the default form's branch.
    assert ca._example_argv('python3 "${CLAUDE_SKILL_DIR}/scripts/a.py"') is not None  # noqa: SLF001
    for miss in ("tools/a.py", "<skill>/tools/a.py", ".claude/skills/other/scripts/a.py",
                 "scripts/sub/a.py", "$OTHER_DIR/scripts/a.py", "../scripts/a.py"):
        assert ca._example_argv(f"python3 {miss} go") is None, miss  # noqa: SLF001


def test_every_fence_language_and_prefix_is_extracted_and_run():
    """BG2025 AC1. One example per declared fence language and per script prefix is extracted
    and run to a pass, and the declared languages are exactly the ones written here."""
    assert set(_LANGS) == ca.SHELL_LANGS
    body = ["# all\n"]
    for lang in _LANGS:
        prompt = "$ " if lang == "console" else ""
        body.append(f"```{lang}\n{prompt}python3 <skill>/scripts/fake.py go --name {lang}\n```\n")
    body.append("```bash\n" + "".join(f"python3 {w} go --name p{i}\n"
                                      for i, w in enumerate(_PREFIXES.values())) + "```\n")
    with tempfile.TemporaryDirectory() as tmp:
        _skill(Path(tmp), {"all.md": "\n".join(body)})
        result = ca.run_examples(tmp, workers=4)
    names = sorted(e["command"].split("--name ")[1] for e in result["examples"])
    assert names == sorted([*_LANGS, *(f"p{i}" for i in range(len(_PREFIXES)))])
    assert {e["status"] for e in result["examples"]} == {"pass"}, result["examples"]


def _decorators(name: str) -> list[str]:
    """The decorator names on the method `name` in this module's source, read from its AST."""
    tree = ast.parse(Path(__file__).read_text(encoding="utf-8"))
    for fn in ast.walk(tree):
        if isinstance(fn, ast.FunctionDef) and fn.name == name:
            return [ast.unparse(d.func if isinstance(d, ast.Call) else d)
                    for d in fn.decorator_list]
    raise AssertionError(f"no test named {name} in this module")


def test_whole_tree_example_run_is_kept_off_the_commit_gate():
    """BG2007 AC1. The whole-tree run (about 53s on the commit gate) is deferred to the push boundary, and the
    cheap parse check over the same examples runs on every commit."""
    whole = ExampleRunTests.test_every_shipped_example_runs_or_is_marked
    cheap = ExampleParseCheckTests.test_every_shipped_example_names_a_real_script_whose_parser_accepts_it
    # Declared for the boundary in the source, so the marker census counts it.
    assert "boundary_only" in _decorators(whole.__name__)
    # And honoured at runtime: skipped per commit with the boundary reason, run at the boundary.
    skipped = getattr(whole, "__unittest_skip__", False)
    assert skipped is (not at_boundary())
    if skipped:
        assert whole.__unittest_skip_why__.startswith("boundary-only:")
    # The cheap check is not deferred, and it runs no example.
    assert _decorators(cheap.__name__) == []
    assert not getattr(cheap, "__unittest_skip__", False)
    calls = {ast.unparse(n.func) for n in ast.walk(ast.parse(
        Path(__file__).read_text(encoding="utf-8"))) if isinstance(n, ast.Call)
        and isinstance(n.func, ast.Attribute) and n.func.attr == "run_examples"}
    assert calls == {"ca.run_examples"}
    body = ast.parse(Path(__file__).read_text(encoding="utf-8"))
    parse_fn = next(n for n in ast.walk(body)
                    if isinstance(n, ast.FunctionDef) and n.name == "_parse_failures")
    assert not any(isinstance(n, ast.Attribute) and n.attr == "run_examples"
                   for n in ast.walk(parse_fn))


class ReadPagesSelectionTests(unittest.TestCase):
    """A change to a page declared in this module's head selects it at commit time (BG1987).
    The examples are scanned from every shipped page, so a page gaining its first example is
    not selected until a `reaches` header names it here."""

    def test_each_page_read_selects_this_module(self):
        scripts = Path(__file__).resolve().parents[1]
        root = scripts.parents[3]
        with mock.patch.object(sys, "path", [str(scripts)] + sys.path):
            import gate
        mine = Path(__file__).resolve().relative_to(root).as_posix()
        for page in (
            "SKILL.md",
            "help/audit.md",
            "help/bug.md",
            "help/cr.md",
            "help/decisions.md",
            "help/deploy.md",
            "help/gate.md",
            "help/handoff.md",
            "help/issue.md",
            "help/mutation.md",
            "help/persona.md",
            "help/refine.md",
            "help/review.md",
            "help/sprint.md",
            "help/triage.md",
            "help/verify.md",
        ):
            with self.subTest(page=page):
                r = gate.select_tests(str(root), [".claude/skills/sdlc-studio/" + page])
                self.assertIn(mine, r["selectors"])

    def test_the_help_pages_declared_are_those_with_an_example(self):
        """BG2041. A `reaches` header for a help page holding no shipped example would select
        this module for a page its parse check takes nothing from."""
        skill = _SCRIPTS.parent
        head = Path(__file__).read_text(encoding="utf-8").split("\nfrom __future__")[0]
        prefix = "# test-selection: reaches .claude/skills/sdlc-studio/"
        declared = {line.removeprefix(prefix) for line in head.splitlines()
                    if line.startswith(prefix + "help/")}
        with_examples = {e["file"] for e in ca.extract_examples(skill)
                         if e["file"].startswith("help/")}
        self.assertEqual(with_examples, declared)


if __name__ == "__main__":
    unittest.main()
