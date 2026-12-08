"""US1428: the whole-repository scans the retired-feature modules each repeated run once, here.

Seventeen `test_lean_*` modules prove a v6 retirement. Each used to re-run three scans over the
same tree: `docgen.py surface --check` (nine copies), a read of every shipped script for one
retired name (nine) and a walk of every story, bug and request for a `Verified: yes` selector
whose test was deleted (sixteen, six of them deriving the deleted nodes from `git diff`). The
scans run once here, each beside a fixture that shows it can fail; each module keeps its own
cheap pins (the verb absent from the page, the deleted class absent from its module, its
criteria retired in the D0259 form).

The stamp walk is judged by AST, as the `stamps-staged` commit lane judges the index, and reads
no git history: a `Verified: yes` selector is dead when the node it names is gone from the
module's current source, or when the module itself is gone.
"""
# test-census-subject: .claude/skills/sdlc-studio/scripts/docgen.py
from __future__ import annotations

import ast
import contextlib
import io
import re
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCRIPTS = HERE.parent
SKILL = SCRIPTS.parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(SCRIPTS))
import workspace  # noqa: E402
import docgen  # noqa: E402
import verify_ac  # noqa: E402
import test_lean_brief_optional as brief_t  # noqa: E402
import test_lean_mutation_ledger_retired as ledger_t  # noqa: E402
import test_lean_no_depth as depth_t  # noqa: E402
import test_lean_no_mutation_gates as mgates_t  # noqa: E402
import test_lean_no_plan_phase as phase_t  # noqa: E402
import test_lean_no_plan_review as review_t  # noqa: E402
import test_lean_no_repair_ledger as rledger_t  # noqa: E402
import test_lean_no_repair_mutation_gate as rmg_t  # noqa: E402
import test_lean_no_repair_plan as rplan_t  # noqa: E402
import test_lean_no_signoff_verbs as signoff_t  # noqa: E402
import test_lean_no_test_plan_gate as plangate_t  # noqa: E402
import test_lean_no_testplan_tooling as testplan_t  # noqa: E402
import test_lean_no_two_role as two_role_t  # noqa: E402
import test_lean_one_verdict_ledger as verdict_t  # noqa: E402
import test_lean_sign_seals_once as seal_t  # noqa: E402

REPO = workspace.REPO
TESTS_REL = ".claude/skills/sdlc-studio/scripts/tests"

# --------------------------------------------------------------------------------------------
# 1. The surface page
# --------------------------------------------------------------------------------------------

#: Per retiring module: the verbs the page must not list, and the verb it must still list (the
#: control that the check can see a page at all). `loose` reads a bare substring, as the module
#: that wrote the row did; the rest read the verb as a code span.
SURFACE = (
    ("no_depth", ("verify_ac.py depth", "verify_ac.py depth-check"), "verify_ac.py revert-check",
     False),
    ("no_signoff_verbs", ("critic.py signoff", "critic.py signoff-brief"), "critic.py record",
     False),
    ("no_repair_plan", tuple(f"repair_plan.py {v}" for v in rplan_t.RETIRED_VERBS), None, False),
    ("no_repair_ledger", ("critic.py repair",), "critic.py record", False),
    ("no_plan_review", ("plan_review.py check", "plan_review.py record"), None, True),
    ("no_testplan_tooling", ("verify_ac.py testplan",), "verify_ac.py coverage rule", True),
    ("one_verdict_ledger", ("critic.py evidence", "critic.py sprint-review",
                            "sprint.py review-batch"), "critic.py record", False),
    ("mutation_ledger_retired", tuple(f"mutation.py {v}" for v in ledger_t.RETIRED),
     "mutation.py run", False),
    ("sign_seals_once", ("sprint.py preflight", "autosprint.py preflight"), "sprint.py sign",
     False),
)


def _listed(page: str, verb: str, loose: bool) -> bool:
    return verb in page if loose else f"`{verb}`" in page


def retired_verbs_listed(page: str) -> list[str]:
    """`module: verb` for each retired verb the page lists, and each control it has lost."""
    out = []
    for module, verbs, present, loose in SURFACE:
        out += [f"{module}: lists {v}" for v in verbs if _listed(page, v, loose)]
        if present and not _listed(page, present, loose):
            out.append(f"{module}: lost the live verb {present}")
    return out


def surface_drift() -> tuple[int, str]:
    """`docgen.py surface --check` over the real repository, in process."""
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
        rc = docgen.main(["surface", "--check", "--root", str(REPO)])
    return rc, buf.getvalue()


# --------------------------------------------------------------------------------------------
# 2. The shipped scripts
# --------------------------------------------------------------------------------------------

#: A retired name read as a substring of a script's source (a `RETIRED_*` registry's keys are
#: blanked first: naming a surface so `migrate` can remove it is not reading it).
SOURCE_NAMES = tuple(k.split(".")[-1] for k in rplan_t.RETIRED_KEYS) + (
    "line_coverage_after", brief_t.KEY)
#: A retired name read as a substring of a script's raw source.
RAW_NAMES = ("depth_retracted",)
#: A retired test-plan name, read per line, a line that says `retired` excepted.
LINE_NAMES = ("test_plan_after", "plan_falsifiability", "_plan_gate_active",
              "_planned_mutant_gate", "_test_plan_gate")
#: A retired config key read as a call argument.
CONFIG_KEYS = ("review.signoff",)
#: A retired helper read as an attribute or a name.
HELPERS = ("evidence_for",)


def shipped_scripts(root: Path) -> list[Path]:
    """Every Python file the skill ships under `root`, tests excluded: a test names a key to
    assert its absence, which is not a read."""
    return sorted(p for p in root.rglob("*.py")
                  if "tests" not in p.relative_to(root).parts and "__pycache__" not in p.parts)


def retired_names_reached(root: Path) -> list[str]:
    """`script: name` for each retired module, key or helper a shipped script reaches. Each
    script is read and parsed once, for every name."""
    hits: list[str] = []
    for path in shipped_scripts(root):
        rel = path.relative_to(root).as_posix()
        raw = path.read_text(encoding="utf-8")
        tree = ast.parse(raw, filename=str(path))
        for node in ast.walk(tree):
            if isinstance(node, ast.Import) and any(
                    a.name.split(".")[0] in ("repair_plan", "plan_review") for a in node.names):
                hits.append(f"{rel}:{node.lineno}: imports a retired module")
            elif isinstance(node, ast.ImportFrom) and (node.module or "").split(".")[0] in (
                    "repair_plan", "plan_review"):
                hits.append(f"{rel}:{node.lineno}: imports a retired module")
            elif isinstance(node, ast.Constant) and node.value in ("repair_plan",
                                                                   "repair_plan.py"):
                hits.append(f"{rel}:{node.lineno}: loads repair_plan by name")
            elif isinstance(node, ast.Call) and any(
                    isinstance(a, ast.Constant) and a.value in CONFIG_KEYS
                    for a in [*node.args, *(k.value for k in node.keywords)]):
                hits.append(f"{rel}:{node.lineno}: reads a retired config key")
            elif (isinstance(node, ast.Attribute) and node.attr in HELPERS) or (
                    isinstance(node, ast.Name) and node.id in HELPERS):
                hits.append(f"{rel}:{node.lineno}: reads a retired helper")
        shipped = two_role_t.shipped_source(path)
        hits += [f"{rel}: reads {n}" for n in SOURCE_NAMES if n in shipped]
        hits += [f"{rel}: reads {n}" for n in RAW_NAMES if n in raw]
        for n, line in enumerate(raw.splitlines(), 1):
            # A line that names a key as retired (a migration's strip list) reads nothing.
            if "retired" not in line and any(g in line for g in LINE_NAMES):
                hits.append(f"{rel}:{n}: reads a retired test-plan name")
    return hits


# --------------------------------------------------------------------------------------------
# 3. The backlog's stamps
# --------------------------------------------------------------------------------------------

#: The retirers whose criteria the backlog is counted for: US0913 (the repair plan), US0920
#: (the mutation gates) and US0936 (the mutation ledger).
RETIRERS = ("US0913", "US0920", "US0936")
_RETIRED_LINE = re.compile(r"\*\*Verify:\*\*\s*manual - retired by (US\d+): \S")


def stamped_modules() -> list[str]:
    """The test modules the retiring modules cut nodes from, relative to the repository: the
    union of what each one names and every test module present in either test tree, so a
    stamp on any of them is judged here, once."""
    names: set[str] = set()
    for table in (two_role_t.AC5_NAMED, signoff_t.AC6_DELETED, seal_t.AC5_DELETED,
                  verdict_t.DELETED, verdict_t.KEPT, rledger_t.DELETED, phase_t.DELETED,
                  plangate_t.DELETED, ledger_t.AC6_CLASSES, rmg_t.AC4_NAMED, testplan_t.DELETED):
        names |= {Path(k).name for k in table}
    names |= {Path(r).name for r in depth_t._EDITED + review_t.TOUCHED_TESTS}  # noqa: SLF001
    names |= {n.split("::")[0].split("/")[-1]
              for n in mgates_t.DELETED_NODES + rplan_t.DELETED_NODES}
    # HAND-MAINTAINED ON PURPOSE: these are test modules the retiring stories cut from, and the
    # list is the story's own record of them, not a mirror of a set production owns.
    names |= {"test_critic.py", "test_transition.py", "test_lean_mutation_off.py"}
    names = {n for n in names if n.startswith("test_") and n.endswith(".py")}
    named = {f"tools/tests/{n}" if n == "test_batch_plan_shape.py" else f"{TESTS_REL}/{n}"
             for n in names}
    # Every test module that exists is judged too, as the derivation at the base judged every
    # module the retiring stories changed: a stamp on a node deleted from any of them is dead.
    # The named ones above stay for the modules that are gone whole.
    present = {p.relative_to(REPO).as_posix() for tree in (TESTS_REL, "tools/tests")
               for p in (REPO / tree).glob("test_*.py")}
    return sorted(named | present)


def module_nodes(root: Path, modules: list[str]) -> dict:
    """Each module's selector-addressable nodes by AST; None for a module that is gone."""
    out = {}
    for rel in modules:
        path = root / rel
        out[rel] = verify_ac._ast_nodes(path.read_text(encoding="utf-8")) if path.exists() else None  # noqa: SLF001
    return out


class Backlog:
    """What one walk of a workspace's markdown found."""

    def __init__(self) -> None:
        self.dead: list[str] = []
        self.unstamped: list[str] = []
        self.overclaim: list[str] = []
        self.unstamped_retirements: list[str] = []
        self.retired: dict[str, dict[str, int]] = {r: {} for r in RETIRERS}
        self.read = 0


#: Modules whose executable selectors are judged whatever their stamp: BG0245's carry no
#: `Verified:` line at all, so the stamp check cannot see them. Only a finished unit is judged:
#: an open one may name a test it has yet to write.
UNSTAMPED_MODULES = ("test_mutation.py",)


def named_module(verifier: str) -> str:
    m = re.search(r"(test_\w+\.py)", verifier)
    return m.group(1) if m else ""


def _dead(verifier: str, nodes: dict) -> bool | None:
    """Is a pytest selector dead? None when it names no module in `nodes`."""
    if not any(rel.rsplit("/", 1)[-1] in verifier for rel in nodes):
        return None                 # names none of the modules: nothing to parse
    test_file, node, kpat = verify_ac._selector_parts(verifier, REPO)  # noqa: SLF001
    if test_file not in nodes:
        return None
    if nodes[test_file] is None:
        return True
    return not verify_ac._selector_live(test_file, node, kpat, nodes[test_file])  # noqa: SLF001


def walk_backlog(ws: Path, nodes: dict) -> Backlog:
    """Walk every artefact under `ws` once: the `Verified: yes` selectors that reach only deleted
    nodes, the executable selectors that do (stamped or not), the `yes` stamps still claiming a
    retired flag runs, and the criteria each retirer retired, each with its D0259 stamp."""
    found = Backlog()
    for path in sorted(ws.rglob("*.md")):
        if path.name.startswith("_"):
            continue
        text = path.read_text(encoding="utf-8", errors="replace")
        lines = text.splitlines()
        unit = path.name.split("-")[0]
        for i, line in enumerate(lines):
            m = _RETIRED_LINE.search(line)
            if m and m.group(1) in RETIRERS:
                stamp = next((ln for ln in lines[i + 1:i + 3] if "Verified:" in ln), "")
                if not re.search(rf"\*\*Verified:\*\*\s*manual \(\d{{4}}-\d{{2}}-\d{{2}}\) - "
                                 rf"retired, superseded by {m.group(1)}\b", stamp):
                    found.unstamped_retirements.append(f"{path.name}:{i + 1}")
                counts = found.retired[m.group(1)]
                counts[unit] = counts.get(unit, 0) + 1
        if "Verif" not in text:
            continue
        stamped = []
        finished = bool(re.search(r"(?m)^> \*\*Status:\*\* (Done|Fixed|Closed)\b", text))
        for block in verify_ac.criteria_blocks(text):
            verifier = block.verifier or ""
            if not verifier.startswith("pytest "):
                continue
            yes = (block.verified_state or "").strip().lower() == "yes"
            gone = _dead(verifier, nodes)
            if gone is not None:
                found.read += yes
                if gone and (yes or (named_module(verifier) in UNSTAMPED_MODULES and finished)):
                    (found.dead if yes else found.unstamped).append(
                        f"{path.name[:6]} {block.ac_id}: {verifier}")
            if yes:
                stamped.append(block.ac_id)
        # the checklist shape `criteria_blocks` does not read: `- [x] ... *Verify:* ...`
        for line in lines:
            if line.startswith("- [x]") and "*Verify:* " in line:
                verifier = line.split("*Verify:* ", 1)[1].split(" *Verified:*")[0]
                if verifier.startswith("pytest ") and _dead(verifier, nodes):
                    found.dead.append(f"{path.name[:6]} checklist: {verifier}")
        found.overclaim += [f"{path.name[:6]} {ac}" for ac in phase_t._overclaims(text)]  # noqa: SLF001
    return found


def _story(ws: Path, name: str, verify: str, verified: str) -> None:
    (ws / "stories").mkdir(parents=True, exist_ok=True)
    (ws / "stories" / name).write_text(
        f"# {name[:6]}: fixture\n\n> **Status:** Done\n\n## Acceptance Criteria\n\n"
        f"### AC1: holds\n\n- **Verify:** {verify}\n- **Verified:** {verified}\n",
        encoding="utf-8")


class RetiredSurfaceTests(unittest.TestCase):

    # -- 1. the surface page -----------------------------------------------------------------

    def test_the_page_check_sees_a_retired_verb_put_back(self) -> None:
        """The control for the table: a page that lists a retired verb, or has lost a live
        one, is reported, and the page as it stands is not."""
        page = (SKILL / "reference-scripts-surface.md").read_text(encoding="utf-8")
        listed = retired_verbs_listed(page + "\n| `verify_ac.py depth-check` | x |\n")
        self.assertEqual(["no_depth: lists verify_ac.py depth-check"], listed)
        lost = retired_verbs_listed(page.replace("`mutation.py run`", "`mutation.py go`"))
        self.assertEqual(["mutation_ledger_retired: lost the live verb mutation.py run"], lost)
        loose = retired_verbs_listed(page + "\nsee plan_review.py record\n")
        self.assertEqual(["no_plan_review: lists plan_review.py record"], loose)

    @unittest.skipUnless(workspace.in_dev_repo(), workspace.SKIP_REASON)
    def test_the_surface_page_has_no_drift_and_lists_no_retired_verb(self) -> None:
        """AC1. MUTANTS: retire a verb without rerunning `docgen.py surface`, so the page still
        lists it and `--check` reports drift; put a retired verb back on the page."""
        page = (SKILL / "reference-scripts-surface.md").read_text(encoding="utf-8")
        self.assertEqual([], retired_verbs_listed(page))
        rc, out = surface_drift()
        self.assertEqual(0, rc, out)
        self.assertIn("docgen surface: 0 drift item(s)", out)

    # -- 2. the shipped scripts --------------------------------------------------------------

    def test_a_fixture_script_reaching_a_retired_name_is_reported_by_path(self) -> None:
        """The positive control for the sweep: each kind of read is found, by path, in a fixture
        tree; a test and a clean script are not."""
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root / "lib").mkdir()
            (root / "tests").mkdir()
            (root / "a.py").write_text("import repair_plan\n", encoding="utf-8")
            (root / "lib" / "b.py").write_text(
                "from plan_review import check\nx = cfg('review.signoff')\n"
                "y = load('repair_plan.py')\nz = verify_ac.evidence_for\n"
                "w = 'depth_retracted'\n", encoding="utf-8")
            (root / "c.py").write_text("v = 'line_coverage_after'\nq = _test_plan_gate\n",
                                       encoding="utf-8")
            (root / "tests" / "t.py").write_text("import repair_plan\n", encoding="utf-8")
            (root / "clean.py").write_text("RETIRED_KEYS = {'line_coverage_after': 1}\n"
                                           "# retired: test_plan_after\n", encoding="utf-8")
            hits = retired_names_reached(root)
        paths = sorted({h.split(":")[0] for h in hits})
        self.assertEqual(["a.py", "c.py", "lib/b.py"], paths, hits)
        joined = "\n".join(hits)
        for kind in ("imports a retired module", "loads repair_plan by name",
                     "reads a retired config key", "reads a retired helper",
                     "reads depth_retracted", "reads line_coverage_after",
                     "reads a retired test-plan name"):
            self.assertIn(kind, joined)

    def test_no_shipped_script_reaches_a_retired_name(self) -> None:
        """AC2. MUTANTS: delete a module but keep a caller importing it (`repair_plan`,
        `plan_review`); keep a script reading a retired key (`review.signoff`,
        `line_coverage_after`, the repair-plan and test-plan keys, the brief-provenance key) or
        a retired helper (`evidence_for`, `depth_retracted`)."""
        self.assertGreater(len(shipped_scripts(SCRIPTS)), 20,
                           "the scan is looking in the wrong place")
        self.assertEqual([], retired_names_reached(SCRIPTS))

    # -- 3. the backlog's stamps -------------------------------------------------------------

    def test_a_seeded_stamp_on_a_deleted_node_is_reported_and_a_live_one_is_not(self) -> None:
        """The controls for the walk, in a fixture backlog: a `yes` stamp naming a deleted class,
        one naming a deleted method through `-k`, and one naming a deleted module are reported;
        a live node, a retired criterion and an unstamped one are not (the last is listed
        apart); a `--phase plan-review` over-claim is flagged."""
        tests = f"{TESTS_REL}/test_critic.py"
        gone = f"{TESTS_REL}/test_repair_plan.py"
        mutation = f"{TESTS_REL}/test_mutation.py"
        nodes = {mutation: verify_ac._ast_nodes("class Other:\n    pass\n"), tests: verify_ac._ast_nodes(  # noqa: SLF001
            "class LiveTests:\n    def test_kept(self):\n        pass\n"),
            gone: None}
        with tempfile.TemporaryDirectory() as d:
            ws = Path(d)
            yes = "yes (2026-08-01)"
            _story(ws, "US9001-a.md", f"pytest {tests}::GoneTests", yes)
            _story(ws, "US9002-b.md", f"pytest {tests} -k test_gone_method", yes)
            _story(ws, "US9003-c.md", f"pytest {tests}::LiveTests::test_kept", yes)
            _story(ws, "US9004-d.md", f"pytest {tests}::GoneTests",
                   "manual (2026-09-25) - retired, superseded by US0913")
            _story(ws, "US9005-e.md", f"pytest {mutation}::GoneTests", "no")
            _story(ws, "US9006-f.md", f"pytest {gone}", yes)
            _story(ws, "US9007-g.md", "manual - retired by US0913: gone",
                   "manual (2026-09-25) - retired, superseded by US0913")
            _story(ws, "US9008-h.md", "manual - retired by US0920: gone", "yes (2026-09-25)")
            _story(ws, "US9009-i.md", "manual - retired by US0913: gone",
                   "manual - retired, superseded by US0913")
            _story(ws, "US9010-j.md", "manual - retired by US0913: gone",
                   "yes (2026-09-25) - retired, superseded by US0913")
            found = walk_backlog(ws, nodes)
        self.assertEqual([f"US9001 AC1: pytest {tests}::GoneTests",
                          f"US9002 AC1: pytest {tests} -k test_gone_method",
                          f"US9006 AC1: pytest {gone}"], found.dead)
        self.assertEqual([f"US9005 AC1: pytest {mutation}::GoneTests"], found.unstamped)
        self.assertEqual(["US9008-h.md:9", "US9009-i.md:9", "US9010-j.md:9"],
                         found.unstamped_retirements)
        self.assertEqual({"US9007": 1, "US9009": 1, "US9010": 1}, found.retired["US0913"])
        self.assertEqual(4, found.read, "the walk read the stamped selectors it was shown")

    @unittest.skipUnless(workspace.in_dev_repo(), workspace.SKIP_REASON)
    def test_no_stamp_names_a_deleted_test(self) -> None:
        """AC3. MUTANTS: leave any one retired criterion stamped `Verified: yes` on its deleted
        node, as a node id or through a `-k` naming a deleted method; delete a module a stamp
        still names; retire a criterion without its D0259 stamp; retire one fewer or one more
        than the retiring story lists; leave a `yes` stamp on a criterion that still claims
        `--phase plan-review` runs."""
        modules = stamped_modules()
        for needed in ("test_critic.py", "test_transition.py", "test_repair_plan.py",
                       "test_lean_mutation_off.py"):
            self.assertIn(f"{TESTS_REL}/{needed}", modules)
        # A module no retiring story names is judged too: a yes stamp on a class gone from it
        # is dead (the control for the derivation of the module list).
        run_state = f"{TESTS_REL}/test_run_state.py"
        self.assertIn(run_state, modules)
        nodes = module_nodes(REPO, modules)
        with tempfile.TemporaryDirectory() as d:
            _story(Path(d), "US9999-x.md", f"pytest {run_state}::DeliveryBatchSpanTests",
                   "yes (2026-08-01)")
            self.assertEqual([f"US9999 AC1: pytest {run_state}::DeliveryBatchSpanTests"],
                             walk_backlog(Path(d), nodes).dead)
        found = walk_backlog(REPO / "sdlc-studio", nodes)
        self.assertGreater(found.read, 100, "the walk read too few stamped selectors to prove "
                                            "anything")
        self.assertEqual([], found.dead, "a `Verified: yes` stamp names a deleted test")
        self.assertEqual([], found.unstamped, "an executable selector reaches only deleted "
                                              "nodes")
        self.assertEqual([], found.unstamped_retirements,
                         "a criterion is retired without its D0259 stamp")
        self.assertEqual([], found.overclaim, "a `yes` stamp names `--phase plan-review`, which "
                                              "now exits 2: narrow the criterion")
        self.assertEqual(rplan_t.RETIRED, found.retired["US0913"])
        self.assertEqual(mgates_t.RETIRED, found.retired["US0920"])
        self.assertLessEqual(set(ledger_t.AC6_UNITS), set(found.retired["US0936"]),
                             "a criterion the mutation-ledger story names is not retired")


if __name__ == "__main__":
    unittest.main()
