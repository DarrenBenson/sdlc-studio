"""BG1000: the commit's test selection reaches every module that drives a changed file.

A module that loads its script through `loader.load_script("x")`, one whose `test-census-subject`
header names the changed file, and one that imports a fixture test module which imports or loads
the changed file are each selected. Every case drives `gate.py --suite-decision --changed` through its entry point:
the fixture cases over a tree laid out as this repository's two suites are, and AC3 over this
repository, for the reproduction the bug was filed on.
"""
# test-census-subject: .claude/skills/sdlc-studio/scripts/gate.py
from __future__ import annotations

import ast
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent.parent
REPO = SCRIPTS.parents[3]
GATE = SCRIPTS / "gate.py"
SKILL = ".claude/skills/sdlc-studio/scripts"
SKILL_TESTS = f"{SKILL}/tests"
TOOLS_TESTS = "tools/tests"


def _env() -> dict:
    return {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}


def _selected(root: Path, *changed: str) -> set[str]:
    """The `suite-selector:` lines `gate.py --suite-decision --changed` prints for `changed`."""
    r = subprocess.run([sys.executable, str(GATE), "--root", str(root), "--suite-decision",
                        "--changed", *changed], cwd=root, env=_env(), capture_output=True,
                       text=True, timeout=300)
    assert r.returncode in (0, 1), r.stdout + r.stderr
    return {line.split(": ", 1)[1] for line in r.stdout.splitlines()
            if line.startswith("suite-selector: ")}


def _tree(root: Path, files: dict[str, str]) -> None:
    for rel, text in files.items():
        path = root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")


def _declaring(subject: str, body: str = "") -> str:
    """A test module declaring `subject` as a real one does: its census header below a module
    docstring, never on line 1, so a reader anchored at the file's first byte finds nothing."""
    return (f'"""Tests that pin {subject}.\n\nThe header sits below this docstring.\n"""\n'
            f"# test-census-subject: {subject}\nfrom __future__ import annotations\n{body}")


class SelectionReachesLoadersTests(unittest.TestCase):

    def test_load_script_is_a_load(self) -> None:
        """AC1. Mutant: `_LOADER_NAME` without its `load_script` alternative, so a module that
        loads `widget` only through the shared loader is not selected for a change to it."""
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            _tree(root, {
                f"{SKILL}/widget.py": "X = 1\n",
                f"{SKILL}/gadget.py": "Y = 1\n",
                f"{SKILL_TESTS}/test_drives_it.py":
                    "import loader\nwidget = loader.load_script(\"widget\")\n",
                f"{SKILL_TESTS}/test_bare_call.py":
                    "from loader import load_script\nW = load_script( 'widget' )\n",
                f"{SKILL_TESTS}/test_elsewhere.py":
                    "import loader\ngadget = loader.load_script(\"gadget\")\n",
            })
            self.assertEqual({f"{SKILL_TESTS}/test_drives_it.py", f"{SKILL_TESTS}/test_bare_call.py"},
                             _selected(root, f"{SKILL}/widget.py"),
                             "a change to widget must select exactly the modules that load it")

    def test_census_subject_and_fixture_imports_reach(self) -> None:
        """AC2. Mutants: the `test-census-subject` header ignored, so a doc's own test is not
        selected for a change to the doc; the header matched only at the file's first byte
        (`.match` for `.search`), so no module is selected whose header sits below its
        docstring, as every real one does; the header read only for a changed file that is not
        code (M7), so a module whose census subject is a script, and which neither imports nor
        loads it, is not selected for a change to that script; a fixture test module's reach
        not inherited by the module importing it; inheritance only through `from x import`, so a
        module importing its fixture as `import test_x` or `import test_x as y`, the form most
        real modules use, is not selected; inheritance only from a fixture under the skill's
        suite, so a tools/tests module importing a tools/tests fixture is not selected; a reach
        inherited from a test module the importer never names; inheritance followed past one
        level, which the changelog says it is not; a fixture's census subject or the file it is
        named for inherited, which the changelog says they are not."""
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            _tree(root, {
                "docs/guide.md": "# Guide\n",
                "docs/other.md": "# Other\n",
                f"{SKILL}/widget.py": "X = 1\n",
                f"{SKILL}/gadget.py": "Y = 1\n",
                f"{SKILL}/gizmo.py": "Z = 1\n",
                "tools/lintkit.py": "W = 1\n",
                f"{TOOLS_TESTS}/test_gizmo_contract.py":
                    _declaring(f"{SKILL}/gizmo.py", "NAME = 'gizmo'\n"),
                f"{TOOLS_TESTS}/test_guide_claims.py":
                    _declaring("docs/guide.md", "GUIDE = 'docs/guide.md'\n"),
                f"{TOOLS_TESTS}/test_other_claims.py":
                    _declaring("docs/other.md", "OTHER = 'docs/other.md'\n"),
                f"{TOOLS_TESTS}/test_guide_reader.py": "import test_guide_claims\n",
                f"{SKILL_TESTS}/test_gizmo.py": "NAMED_FOR = 'gizmo'\n",
                f"{SKILL_TESTS}/test_gizmo_reader.py": "import test_gizmo\n",
                f"{SKILL_TESTS}/test_close_fixture.py":
                    "import loader\nwidget = loader.load_script(\"widget\")\nclass Base: pass\n",
                f"{SKILL_TESTS}/test_close_page.py":
                    "from test_close_fixture import Base\n",
                f"{SKILL_TESTS}/test_close_page_twice_removed.py":
                    "import test_close_page\n",
                f"{SKILL_TESTS}/test_gadget_fixture.py":
                    "import loader\ngadget = loader.load_script(\"gadget\")\n",
                f"{SKILL_TESTS}/test_gadget_page.py":
                    "import test_gadget_fixture\n",
                f"{SKILL_TESTS}/test_gadget_alias.py":
                    "import test_gadget_fixture as fixture\n",
                f"{TOOLS_TESTS}/test_lint_fixture.py":
                    "import lintkit\nclass Base: pass\n",
                f"{TOOLS_TESTS}/test_lint_page.py":
                    "import test_lint_fixture as base\n",
            })
            doc = _selected(root, "docs/guide.md")
            self.assertEqual({f"{TOOLS_TESTS}/test_guide_claims.py"}, doc,
                             "a doc's change must select exactly the module naming it as "
                             "subject, not a module that imports that one")
            self.assertEqual({f"{TOOLS_TESTS}/test_gizmo_contract.py", f"{SKILL_TESTS}/test_gizmo.py"},
                             _selected(root, f"{SKILL}/gizmo.py"),
                             "a script's change must select the module naming it as census "
                             "subject, though that module neither imports nor loads it, and the "
                             "module named for it, but not a module importing that one")
            self.assertEqual({f"{SKILL_TESTS}/test_close_fixture.py", f"{SKILL_TESTS}/test_close_page.py"},
                             _selected(root, f"{SKILL}/widget.py"),
                             "a change to widget must select its fixture module and the module "
                             "importing it, and no module that imports neither")
            self.assertEqual({f"{SKILL_TESTS}/test_gadget_fixture.py",
                              f"{SKILL_TESTS}/test_gadget_page.py",
                              f"{SKILL_TESTS}/test_gadget_alias.py"},
                             _selected(root, f"{SKILL}/gadget.py"),
                             "a plain `import test_x` or `import test_x as y` of a fixture "
                             "must inherit what the fixture loads")
            self.assertEqual({f"{TOOLS_TESTS}/test_lint_fixture.py",
                              f"{TOOLS_TESTS}/test_lint_page.py"},
                             _selected(root, "tools/lintkit.py"),
                             "a tools/tests module must inherit what its tools/tests fixture "
                             "imports")

    def test_census_subject_and_fixture_imports_reach_by_the_census_grammar(self) -> None:
        """AC2, the header read as the test census reads it: the first marker in a module's
        first 40 lines. Mutants: the file read past its head (every marker, or the first
        anywhere), so a marker line inside a fixture string far down a module that declares no
        subject claims one; every marker in the head read, so a second marker claims a subject
        too; the head cut short of 40 lines, so a header below a long docstring is missed."""
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            docstring = '"""A module with a long docstring.\n' + "Detail.\n" * 30 + '"""\n'
            _tree(root, {
                "docs/first.md": "# First\n",
                "docs/second.md": "# Second\n",
                "docs/deep.md": "# Deep\n",
                f"{TOOLS_TESTS}/test_two_markers.py":
                    docstring + "# test-census-subject: docs/first.md\n"
                    "# test-census-subject: docs/second.md\n",
                f"{TOOLS_TESTS}/test_holds_a_fixture.py":
                    docstring + "\n" * 20 +
                    'FIXTURE = """\n# test-census-subject: docs/deep.md\n"""\n',
            })
            self.assertEqual({f"{TOOLS_TESTS}/test_two_markers.py"},
                             _selected(root, "docs/first.md"),
                             "the first marker, on line 33 below a long docstring, names the "
                             "module's subject")
            self.assertEqual(set(), _selected(root, "docs/second.md"),
                             "a second marker claims no subject")
            self.assertEqual(set(), _selected(root, "docs/deep.md"),
                             "a marker line inside a fixture string on line 54, past the head, "
                             "claims no subject")

    def test_the_reproduction_selects_the_close_modules(self) -> None:
        """AC3. Mutant: any of the three close modules the bug names missing from the selection
        for a change to sprint.py."""
        got = _selected(REPO, f"{SKILL}/sprint.py")
        # HAND-MAINTAINED ON PURPOSE: these are the three modules BG1000's reproduction names,
        # so the list is the assertion itself, not a copy of a set the tree owns.
        for module in ("test_lean_close.py", "test_lean_close_shows_the_page.py",
                       "test_lean_sign.py"):
            with self.subTest(module=module):
                self.assertIn(f"{SKILL_TESTS}/{module}", got)


class TransitionSelectionTests(unittest.TestCase):
    """A module that drives a script only through another script, or through a helper of its own
    that is not a loader pattern the selector reads, states what it reaches in a
    `# test-selection: reaches` header, and a change to that script selects it."""

    def test_transition_change_selects_close_cost_regression(self) -> None:
        """AC1. `sprint sign` moves the module's Review stories to Done through artifact.close,
        which calls transition.py, a script the module neither imports nor loads. Mutant: drop the header from the module, or stop
        reading it."""
        self.assertIn(f"{SKILL_TESTS}/test_close_cost_regression.py",
                      _selected(REPO, f"{SKILL}/transition.py"))

    def test_transition_change_selects_lean_no_depth_gate(self) -> None:
        """AC2. The module runs transition.py through its own `_run` helper, which is not a loader
        pattern the selector reads, and no import, load, name or census subject ties the two, so
        only the `reaches` header selects it. Mutant: drop the header from the module, or stop
        reading it."""
        self.assertIn(f"{SKILL_TESTS}/test_lean_no_depth_gate.py",
                      _selected(REPO, f"{SKILL}/transition.py"))

    def test_a_header_on_line_forty_is_read_and_one_on_line_forty_one_is_not(self) -> None:
        """BG1972 AC1. All three headers read from a module's head (census subject, `reaches`,
        sweep) count on line 40 and not on line 41. Mutants: a head of 39 or of 41 lines, in the
        shared bound or in any one reader."""
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            headers = {"census": "# test-census-subject: docs/census.md",
                       "reaches": "# test-selection: reaches docs/reaches.md",
                       "sweep": "# test-selection: sweep 1.0s"}
            files = {f"{TOOLS_TESTS}/test_{kind}_{line}.py": "\n" * (line - 1) + marker + "\n"
                     for kind, marker in headers.items() for line in (40, 41)}
            _tree(root, files)
            sweep = f"{TOOLS_TESTS}/test_sweep_40.py"
            for kind in ("census", "reaches"):
                with self.subTest(header=kind):
                    self.assertEqual({f"{TOOLS_TESTS}/test_{kind}_40.py", sweep},
                                     _selected(root, f"docs/{kind}.md"))
            with self.subTest(header="sweep"):
                self.assertEqual({sweep}, _selected(root, "docs/unnamed.md"))

    def test_the_reaches_header_is_read_from_the_head_with_every_path(self) -> None:
        """Every `reaches` marker in a module's head selects it for each path it names, a
        second marker included, beside the census subject it also states; a marker past the
        head, or a path no header names, selects nothing. Mutants: read only the first path;
        only the first marker; the whole file; drop the census subject a module also states."""
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            pad = "x = 1\n" * 45
            _tree(root, {
                f"{SKILL}/alpha.py": "", f"{SKILL}/beta.py": "", f"{SKILL}/gamma.py": "",
                f"{SKILL}/deep.py": "",
                f"{SKILL_TESTS}/test_driver.py": _declaring(
                    f"{SKILL}/alpha.py",
                    f"# test-selection: reaches {SKILL}/beta.py docs/page.md\n"
                    f"# test-selection: reaches {SKILL}/gamma.py\n"),
                f"{SKILL_TESTS}/test_far.py": (
                    f"import unittest\n{pad}# test-selection: reaches {SKILL}/deep.py\n"),
            })
            driver = f"{SKILL_TESTS}/test_driver.py"
            for changed in (f"{SKILL}/alpha.py", f"{SKILL}/beta.py", "docs/page.md",
                            f"{SKILL}/gamma.py"):
                with self.subTest(changed=changed):
                    self.assertEqual({driver}, _selected(root, changed))
            self.assertEqual(set(), _selected(root, f"{SKILL}/deep.py"),
                             "a marker past the head reaches nothing")
            self.assertEqual(set(), _selected(root, "docs/other.md"),
                             "a path no header names reaches nothing")


CENSUS = f"{TOOLS_TESTS}/test_test_census.py"


class CensusSweepSelectionTests(unittest.TestCase):
    """The wall-clock census runs on every commit that changes a suite module."""

    def test_a_changed_test_module_selects_the_wall_clock_census(self) -> None:
        """AC1. The census is a sweep, so it joins every commit's selection, a changed test
        module's included, as a class node: the module whole costs far more than a commit
        may spend. Mutants: drop the sweep header from the census module; name no class in
        it, which selects the whole module."""
        for changed in (f"{SKILL_TESTS}/test_gate_selection_reaches_loaders.py",
                        f"{TOOLS_TESTS}/test_doc_claims.py"):
            with self.subTest(changed=changed):
                got = _selected(REPO, changed)
                nodes = sorted(s for s in got if s.startswith(f"{CENSUS}::"))
                self.assertEqual([f"{CENSUS}::WallClockSweepTests"], nodes)
                self.assertNotIn(CENSUS, got, "the whole census module is not a commit's cost")

    def test_the_census_sweep_header_records_its_seconds(self) -> None:
        """AC2. The header carries the seconds, and the sweeps together stay within the
        commit's budget. Mutants: record no seconds; record more than the budget allows; name a
        class the module does not define."""
        sys.path.insert(0, str(SCRIPTS))
        try:
            import gate
        finally:
            sys.path.remove(str(SCRIPTS))
        markers = gate.sweep_markers(str(REPO))
        census = [m for m in markers if m["module"] == CENSUS]
        self.assertEqual([[f"{CENSUS}::WallClockSweepTests"]], [m["selectors"] for m in census])
        classes = {n.name for n in ast.parse((REPO / CENSUS).read_text(encoding="utf-8")).body
                   if isinstance(n, ast.ClassDef)}
        self.assertLessEqual({"WallClockSweepTests"}, classes,
                             "the header names a class the census module does not define")
        self.assertIsNotNone(census[0]["seconds"], "the header records no seconds")
        self.assertGreater(census[0]["seconds"], 0)
        budget = gate.sweep_budget(markers)
        self.assertEqual([], budget["unrecorded"])
        self.assertTrue(budget["within"], f"the sweeps cost {budget['seconds']}s per commit")


class InvariantModuleSelectionTests(unittest.TestCase):
    """BG2115: the repo-wide invariant modules are selected by the class of file they watch,
    from the one declared map `gate.INVENTORY_TESTS`, through the entry point the hook calls."""

    AGENTS = f"{SKILL_TESTS}/test_agent_definitions.py"
    KEYS = f"{SKILL_TESTS}/test_lean_config_keys_read.py"
    HYGIENE = f"{SKILL_TESTS}/test_repo_hygiene.py"

    def test_each_invariant_module_is_selected_by_its_class_of_file(self) -> None:
        """AC1, AC2. Mutants: the agent entry dropped from the map (the `.claude/agents` card
        no longer selects the agent module); the script entry dropped (a script change selects
        no config-key module); the test-module entry dropped (a changed test module selects no
        hygiene module)."""
        cases = {
            ".claude/agents/sdlc-builder.md": self.AGENTS,
            ".claude/skills/sdlc-studio/templates/agents/sdlc-reviewer.md": self.AGENTS,
            f"{SKILL}/gate.py": self.KEYS,
            f"{SKILL}/lib/sdlc_md.py": self.KEYS,
            f"{SKILL_TESTS}/test_gate.py": self.HYGIENE,
            f"{TOOLS_TESTS}/test_lean_prd_refresh.py": self.HYGIENE,
        }
        for changed, module in cases.items():
            with self.subTest(changed=changed):
                self.assertIn(module, _selected(REPO, changed))

    def test_an_unrelated_change_selects_none_of_them(self) -> None:
        """AC1 control: the map is not a sweep. Mutant: the entries' paths matched `.*`."""
        got = _selected(REPO, "docs/harnesses.md")
        for module in (self.AGENTS, self.KEYS, self.HYGIENE):
            self.assertNotIn(module, got)

    def test_the_watch_list_is_one_declared_map(self) -> None:
        """AC3. Every entry's examples match its own regex and select its tests in this tree,
        and the three modules come from entries of the map, so adding a module is one entry.
        Mutant: an example outside its entry's regex."""
        sys.path.insert(0, str(SCRIPTS))
        try:
            import gate
        finally:
            sys.path.remove(str(SCRIPTS))
        wanted = {self.AGENTS, self.KEYS, self.HYGIENE}
        held = {t for e in gate.INVENTORY_TESTS for t in e["tests"]}
        self.assertLessEqual(wanted, held)
        for entry in gate.INVENTORY_TESTS:
            for example in entry["examples"]:
                self.assertTrue(entry["paths"].match(example), example)
        modules = set(gate.suite_modules(str(REPO)))
        for module in wanted:
            self.assertIn(module, modules)
        picked = gate._inventory_selectors([".claude/agents/sdlc-reviewer.md"], modules)
        self.assertEqual({self.AGENTS}, picked)


class ArtefactScanTests(unittest.TestCase):
    """US1382: a commit that files a bug, story, CR or RFC selects the scan that reads it,
    through `gate.py --suite-decision --staged` over a staged throwaway repository."""

    SCAN = f"{SKILL_TESTS}/test_shell_hazard_rate.py"
    FILED = ("sdlc-studio/bugs/BG0001-b.md", "sdlc-studio/stories/US0001-s.md",
             "sdlc-studio/change-requests/CR0001-c.md", "sdlc-studio/rfcs/RFC0001-r.md")

    def _staged(self, rel: str, scan: bool = True) -> tuple[set[str], str]:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            files = {f"{TOOLS_TESTS}/test_tool.py": _declaring(f"{SKILL}/tool.py"),
                     f"{SKILL}/tool.py": "X = 1\n"}
            if scan:
                files[self.SCAN] = "import unittest\n"
            _tree(root, files)
            for argv in (["init", "-q"], ["add", "-A"],
                         ["-c", "user.name=t", "-c", "user.email=t@example.invalid", "commit",
                          "-qm", "seed"]):
                subprocess.run(["git", *argv], cwd=root, env=_env(), check=True,
                               capture_output=True)
            _tree(root, {rel: "changed\n"})
            subprocess.run(["git", "add", "--", rel], cwd=root, env=_env(), check=True)
            r = subprocess.run([sys.executable, str(GATE), "--root", str(root),
                                "--suite-decision", "--staged"], cwd=root, env=_env(),
                               capture_output=True, text=True, timeout=300)
            assert r.returncode in (0, 1), r.stdout + r.stderr
            return ({line.split(": ", 1)[1] for line in r.stdout.splitlines()
                     if line.startswith("suite-selector: ")}, r.stdout)

    def test_a_filed_artefact_selects_the_scan_that_reads_it(self) -> None:
        for rel in self.FILED:
            with self.subTest(rel=rel):
                self.assertEqual({self.SCAN}, self._staged(rel)[0])
                self.assertEqual(set(), self._staged(rel, scan=False)[0])
        self.assertEqual(set(), self._staged("sdlc-studio/epics/EP0001-e.md")[0])
        # a script's selection is what it was: the scan is not added to it
        self.assertEqual({f"{TOOLS_TESTS}/test_tool.py"}, self._staged(f"{SKILL}/tool.py")[0])


if __name__ == "__main__":
    unittest.main()
