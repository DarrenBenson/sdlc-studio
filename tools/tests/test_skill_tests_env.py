"""The suite lanes run in a git environment of their own, not the caller's (BG0222).

`git commit -a` hands the pre-commit hook GIT_INDEX_FILE (and, depending on how git was
invoked, GIT_DIR / GIT_WORK_TREE / GIT_PREFIX). The suite lanes inherit them, and every test
that builds a throwaway repo in a temp directory and shells out to git then acts on the OUTER
repo instead. The same commit passes when staged and fails under `-a`, so it reads as flaky
tests rather than an environment leak.

These tests pin the scrub itself, behaviourally: the script is run with a polluted environment
and asked what its child actually sees. A structural grep for `unset` would pass on an `unset`
that never executes.
"""
# test-selection: sweep ScrubSiteSweepTests 0.8s
from __future__ import annotations

import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
SCRIPT = REPO / "tools" / "skill-tests.sh"

# The variables that can point git at a different repository, index, object store or path
# prefix. Keep in step with the scrub in tools/skill-tests.sh: this list is the assertion, so
# a variable dropped from the script fails here rather than going quiet.
REPO_LOCATING = (
    "GIT_DIR", "GIT_COMMON_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE", "GIT_INDEX_VERSION",
    "GIT_OBJECT_DIRECTORY", "GIT_ALTERNATE_OBJECT_DIRECTORIES", "GIT_NAMESPACE",
    "GIT_CEILING_DIRECTORIES", "GIT_DISCOVERY_ACROSS_FILESYSTEM", "GIT_PREFIX",
)

# Set by the fixtures for their own hermeticity, or harmless identity. Scrubbing these would
# weaken the fixtures rather than protect them, so the script must leave them ALONE - the
# scrub has an upper bound as well as a lower one.
MUST_SURVIVE = ("GIT_AUTHOR_NAME", "GIT_COMMITTER_NAME",
                "GIT_CONFIG_GLOBAL", "GIT_CONFIG_SYSTEM")

#: The tracked hooks, which carry no file extension and so cannot be found by suffix. All
#: three are swept: the expensive lanes (and their scrub) live in `commit-msg` since US0372,
#: `pre-commit` still hands the selection over to it, and `pre-push` (BG0641) runs the boundary
#: gate, which builds git fixtures of its own, behind the same scrub.
HOOK_NAMES = ("pre-commit", "commit-msg", "pre-push")


def _scrub_prelude() -> str:
    """The scrub as the script actually declares it, up to the first non-scrub statement.

    Extracted from the file rather than duplicated here: a copy would drift, and a drifted
    copy would test itself rather than the shipped script."""
    text = SCRIPT.read_text(encoding="utf-8")
    start = text.index("unset -v GIT_DIR")
    tail = text[start:]
    end = tail.index("\n\n")
    return tail[:end]


class ScrubClearsTheCallersGitEnvironment(unittest.TestCase):
    def _child_env_after_scrub(self, polluted: dict) -> dict:
        """What a child of the scrub prelude sees, given a polluted parent environment."""
        env = {**os.environ, **polluted}
        # `/usr/bin/env` by absolute path, not a bare `env`: on some PATHs the bare name
        # resolves to a wrapper that reports a sanitised environment, which would make this
        # test pass by reading the wrong thing rather than by the scrub working.
        proc = subprocess.run(
            ["bash", "-c", f"{_scrub_prelude()}\nexec /usr/bin/env"],
            capture_output=True, text=True, env=env, cwd=REPO, check=True)
        out = {}
        for line in proc.stdout.splitlines():
            if "=" in line:
                k, v = line.split("=", 1)
                out[k] = v
        return out

    def test_every_repo_locating_variable_is_cleared_for_the_child(self) -> None:
        polluted = {name: "/definitely/not/this/repo" for name in REPO_LOCATING}
        seen = self._child_env_after_scrub(polluted)
        still_set = [n for n in REPO_LOCATING if n in seen]
        self.assertEqual(still_set, [],
                         f"the scrub left {still_set} pointing at the caller's repository")

    def test_the_scrub_leaves_the_fixtures_own_variables_alone(self) -> None:
        polluted = {name: "fixture-value" for name in MUST_SURVIVE}
        seen = self._child_env_after_scrub(polluted)
        lost = [n for n in MUST_SURVIVE if seen.get(n) != "fixture-value"]
        self.assertEqual(lost, [],
                         f"the scrub cleared {lost}, which the fixtures rely on")

    def test_a_polluted_index_no_longer_reaches_a_git_call_after_the_scrub(self) -> None:
        """The end-to-end property, in a throwaway repo the test owns.

        Without the scrub, `git add` under a polluted GIT_INDEX_FILE writes the OUTER index.
        This builds its own repo, points GIT_INDEX_FILE at a decoy, and asserts the decoy is
        untouched once the scrub has run - which is the actual harm, not a variable's absence.
        """
        with tempfile.TemporaryDirectory() as d:
            work, decoy = Path(d) / "work", Path(d) / "decoy-index"
            work.mkdir()
            clean = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
            subprocess.run(["git", "init", "-q"], cwd=work, check=True, env=clean)
            (work / "a.txt").write_text("x", encoding="utf-8")
            decoy.write_bytes(b"")
            script = f"{_scrub_prelude()}\ncd {work}\ngit add a.txt\n"
            subprocess.run(["bash", "-c", script], check=True, capture_output=True,
                           env={**os.environ, "GIT_INDEX_FILE": str(decoy)})
            self.assertEqual(decoy.read_bytes(), b"",
                             "the scrub let git write the caller's index")
            listed = subprocess.run(["git", "ls-files"], cwd=work, capture_output=True,
                                    text=True, check=True,
                                    env=clean)
            self.assertIn("a.txt", listed.stdout,
                          "the add did not land in the fixture's own index either")


#: Every place in the repo that writes out a git repo-locating scrub list, and what stops that
#: copy drifting. The sweep below fails on a code file naming several of these variables that
#: is NOT registered here, which is the structural answer to L-0177: a protection built for one
#: suite does not cover the suite beside it, and the copy nobody pinned is the one that drifts.
#: An entry beginning `PARTIAL` is declared debt, not a clean bill of health.
SCRUB_SITES: dict[str, str] = {
    "tools/skill-tests.sh":
        "pinned by test_the_script_itself_still_scrubs_them",
    ".githooks/commit-msg":
        "pinned by test_the_hook_lane_scrubs_the_same_variables_as_the_script. The tool-tests "
        "lane moved here from .githooks/pre-commit (US0372) so it sits behind the "
        "commit-message check; the scrub moved with it, unchanged.",
    "tools/tests/test_precommit_budget_recording.py":
        "pinned by test_the_hook_fixture_module_scrubs_the_same_variables",
    ".githooks/pre-push":
        "pinned by test_the_pre_push_hook_scrubs_the_same_variables. It invokes the boundary "
        "gate, whose release-rehearsal lane builds git repositories of its own, from an "
        "environment git has just filled with the pushing repository's locations (BG0641).",
    "tools/tests/test_pre_push_hook.py":
        "pinned by test_every_hook_fixture_module_scrubs_the_same_variables",
    "tools/tests/test_pre_push_keepalive.py":
        "pinned by test_every_hook_fixture_module_scrubs_the_same_variables",
    "tools/tests/test_remote_gate_push.py":
        "pinned by test_every_hook_fixture_module_scrubs_the_same_variables. It runs the "
        "pre-push hook against a stubbed gate host (US1075).",
    "tools/tests/test_gate_prereqs.py":
        "pinned by test_every_hook_fixture_module_scrubs_the_same_variables",
    "tools/tests/test_precommit_window_guard.py":
        "pinned by test_every_hook_fixture_module_scrubs_the_same_variables",
    "tools/tests/test_precommit_floor_pending.py":
        "pinned by test_every_hook_fixture_module_scrubs_the_same_variables",
    "tools/tests/test_message_first_gate.py":
        "pinned by test_every_hook_fixture_module_scrubs_the_same_variables",
    "tools/tests/test_skill_tests_env.py":
        "this file: REPO_LOCATING is the list every other copy is held to",
    "tools/repo_writes.py":
        "pinned by test_the_repo_writes_guard_scrubs_the_same_variables. It runs `git status` "
        "from inside BOTH commit hooks, which git hands a repo-locating environment, and the "
        "two readings must describe the same repository the same way or the lane reports a "
        "difference nobody made.",
    "tools/tests/test_commit_msg_hook.py":
        "PARTIAL: clears only GIT_DIR/GIT_WORK_TREE/GIT_INDEX_FILE when building the hermetic "
        "fixture repo each hook run needs (BG0281). It is scrubbing its OWN child's environment "
        "so the fixture is not steered at the outer repo, not protecting a shipped path, and it "
        "never writes outside its temp dir. Widen it to REPO_LOCATING when touched.",
    ".claude/skills/sdlc-studio/scripts/tests/test_sprint.py":
        "PARTIAL: clears only GIT_DIR/GIT_WORK_TREE/GIT_INDEX_FILE when building the throwaway "
        "repo CloseFixedPointTests needs, so the fixture is not steered at the outer repo "
        "(US0616). Same shape and same reason as the commit-msg fixture above - it scrubs its "
        "OWN child's environment rather than protecting a shipped path, and never writes "
        "outside its temp dir. Widen it to REPO_LOCATING when touched.",
    ".claude/skills/sdlc-studio/scripts/tests/test_verify_ac.py":
        "NOT a scrub list - the INVERSE. `test_an_inherited_git_dir_does_not_steer_the_revert` "
        "SETS GIT_DIR/GIT_WORK_TREE at a decoy repository on purpose, to prove `revert-check`'s "
        "own scrub drops them; without the scrub the check reads the decoy and writes its bytes "
        "over a production file. The sweep counts variable names, so a test that names them to "
        "attack them looks the same as one that clears them.",
    ".claude/skills/sdlc-studio/scripts/tests/test_gitutil.py":
        "asserts the shipped helper's confinement behaviourally, against throwaway repos",
    ".claude/skills/sdlc-studio/scripts/tests/gitutil.py":
        "pinned by test_the_shipped_fixture_helper_scrubs_the_same_variables",
    ".claude/skills/sdlc-studio/scripts/gate.py":
        "PARTIAL: clears only GIT_DIR/GIT_WORK_TREE/GIT_INDEX_FILE before a read-only "
        "`rev-parse`. It reads rather than writes, so an escape misreports rather than "
        "damages, and it is out of BG0230's scope. Widen it to REPO_LOCATING when touched.",
    ".claude/skills/sdlc-studio/scripts/verify_ac.py":
        "pinned by test_the_revert_check_git_calls_scrub_the_same_variables. NOT partial, and "
        "deliberately so: `revert-check` reads a blob at a ref and WRITES those bytes over the "
        "unit's production file, so an inherited variable here means another repository's "
        "content on disk rather than a misread. It carries the full list.",
    ".claude/skills/sdlc-studio/scripts/lessons.py":
        "PARTIAL: same three variables, same read-only `git -C` shape, same debt as gate.py.",
    ".claude/skills/sdlc-studio/scripts/mutation.py":
        "PARTIAL: same three variables, same read-only `git -C` shape as gate.py, in "
        "`dirty_targets` (US0504). It asks whether a mutation target carries uncommitted work; "
        "an escape misreports - the run refuses a clean file, or proceeds over a dirty one - "
        "rather than writing anywhere. Widen it to REPO_LOCATING when touched.",
    "tools/bench/runner.py":
        "pinned by test_the_bench_runner_scrubs_the_same_variables. It drops the list from the "
        "git, installer and harness CLI calls a bench run makes (US1128), so a run started "
        "from a hook cannot point them at the hook's repository.",
    ".claude/skills/sdlc-studio/scripts/lib/lanes.py":
        "PARTIAL, pinned by test_the_lane_runner_scrub_keeps_its_names_and_only_repo_locating_"
        "ones: `_GIT_ENV` clears 7 of the 11, without GIT_INDEX_VERSION, GIT_NAMESPACE, "
        "GIT_CEILING_DIRECTORIES or GIT_DISCOVERY_ACROSS_FILESYSTEM, from the git `sprint "
        "lane run` creates its worktree with and the headless CLI it starts (US1126). Every "
        "call names its checkout with `git -C`. Widen it to REPO_LOCATING when touched.",
    ".claude/skills/sdlc-studio/scripts/lib/outside_text.py":
        "PARTIAL, pinned by test_outside_text.py's test_the_answer_is_the_same_whatever_git_"
        "settings_the_caller_has: `_env` drops GIT_DIR, GIT_WORK_TREE, GIT_COMMON_DIR and "
        "GIT_PREFIX, and only where git finds the repository by itself. The search reads and "
        "never writes. Widen it to REPO_LOCATING when touched.",
}


class ScrubListsAgreeTests(unittest.TestCase):
    """The scrub list exists in several places and nothing kept them equal.

    `skill-tests.sh` has always had it; RUN-01KY1WCR added a copy to the hook's tool-tests lane
    (which git also hands a polluted environment, and which invokes `unittest` directly rather
    than through the script) and a third to the fixture module that builds git repos. BG0230
    added a fourth, in the shipped fixture helper the skill suites build their git repos with.
    The adversarial review pointed out that dropping three variables from the hook's copy alone
    left all 254 tool tests green - so the newest copy, guarding the lane that actually caused
    the finding, was pinned by nothing.

    This module's own docstring is the argument: a copy drifts, and a drifted copy tests itself
    rather than the shipped script. So assert they all agree, by parsing each one from source.
    """

    #: Whichever tracked hook carries the tool-tests lane. It moved from `pre-commit` to
    #: `commit-msg` (US0372) so it sits behind the commit-message check, and a list pinned
    #: to one filename would have gone quiet the moment it moved. Searched, not named.
    HOOKS = (REPO / ".githooks" / "commit-msg", REPO / ".githooks" / "pre-commit")
    MODULE = REPO / "tools" / "tests" / "test_precommit_budget_recording.py"
    GITUTIL = REPO / ".claude" / "skills" / "sdlc-studio" / "scripts" / "tests" / "gitutil.py"

    def _hook_scrub_list(self) -> tuple[str, ...]:
        """The `-u VAR` flags on the hook's tool-tests lane, wherever that lane now lives."""
        import re
        for hook in self.HOOKS:
            m = re.search(r"/usr/bin/env((?:\s*\\?\s*-u\s+\w+)+)",
                          hook.read_text(encoding="utf-8"))
            if m:
                return tuple(re.findall(r"-u\s+(\w+)", m.group(1)))
        self.fail("no `/usr/bin/env -u ...` scrub found on a lane in either tracked hook")

    def _named_tuple_in(self, path: Path, name: str) -> tuple[str, ...]:
        """The string tuple assigned to `name` in `path`, read from source rather than imported.

        Parsed, not imported: the shipped helper reads `os.environ` and the repo module builds
        git fixtures, and neither should run merely to have its declaration inspected.
        """
        import ast
        tree = ast.parse(path.read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if (isinstance(node, ast.Assign)
                    and any(getattr(t, "id", None) == name for t in node.targets)):
                return tuple(el.value for el in node.value.elts)
        self.fail(f"no {name} in {path.relative_to(REPO)}")

    def test_the_hook_lane_scrubs_the_same_variables_as_the_script(self) -> None:
        self.assertEqual(sorted(self._hook_scrub_list()), sorted(REPO_LOCATING))

    def test_the_pre_push_hook_scrubs_the_same_variables(self) -> None:
        """The push boundary runs the gate from the environment git hands a pre-push hook, and
        the gate's rehearsal lane builds git repositories: unscrubbed, every one of them is
        steered at the pushing clone. Parsed from the hook's own `-u` flags (BG0641)."""
        import re
        text = (REPO / ".githooks" / "pre-push").read_text(encoding="utf-8")
        found = re.findall(r"/usr/bin/env((?:\s*\\?\s*-u\s+\w+)+)", text)
        self.assertEqual(2, len(found), "the pre-push hook must scrub BOTH boundary invocations")
        for block in found:
            self.assertEqual(sorted(re.findall(r"-u\s+(\w+)", block)), sorted(REPO_LOCATING))

    def test_the_hook_fixture_module_scrubs_the_same_variables(self) -> None:
        self.assertEqual(
            sorted(self._named_tuple_in(self.MODULE, "_GIT_ENV_VARS")), sorted(REPO_LOCATING))

    def test_every_hook_fixture_module_scrubs_the_same_variables(self) -> None:
        """Every module that builds a throwaway repo and RUNS THE HOOK in it carries this
        list, so each is a place the scrub can drift. Found by globbing rather than by
        naming them: a fixture module added next week is caught by the sweep below only if
        something here actually holds its copy to the list.

        The glob is every `test_*.py`, not the `test_precommit_*.py` prefix it started as.
        A module that runs the hook pair need not be named after `pre-commit` - the first
        one that was not (`test_message_first_gate.py`) would have slipped straight past a
        prefix, which is the drift this class exists to stop."""
        modules = sorted((REPO / "tools" / "tests").glob("test_*.py"))
        self.assertGreaterEqual(len(modules), 2, "the hook fixture modules moved or vanished")
        for path in modules:
            if path.name == Path(__file__).name:
                continue     # this module holds REPO_LOCATING itself; it only NAMES the
                             # per-fixture symbol, it does not declare one
            if "_GIT_ENV_VARS" not in path.read_text(encoding="utf-8"):
                continue     # a module that never shells out to git needs no scrub list
            with self.subTest(module=path.name):
                self.assertEqual(sorted(self._named_tuple_in(path, "_GIT_ENV_VARS")),
                                 sorted(REPO_LOCATING))

    def test_the_repo_writes_guard_scrubs_the_same_variables(self) -> None:
        """The repo-writes lane runs `git status` from inside both hooks, and git hands a hook
        an environment that can point at a different repository, index or work tree. Its two
        readings are taken from two different hooks, so a list that drifted here would make the
        halves describe different trees - and the lane would report a difference nobody made,
        or miss one somebody did."""
        self.assertEqual(
            sorted(self._named_tuple_in(REPO / "tools" / "repo_writes.py", "_GIT_ENV_VARS")),
            sorted(REPO_LOCATING))

    def test_the_shipped_fixture_helper_scrubs_the_same_variables(self) -> None:
        """The skill suites' own git fixtures (BG0230). This copy is the one that matters most:
        it is the layer where a fixture git call is actually made, and it ships to consuming
        projects, where neither the hook nor `skill-tests.sh` exists to protect them."""
        self.assertEqual(
            sorted(self._named_tuple_in(self.GITUTIL, "REPO_LOCATING_GIT_VARS")),
            sorted(REPO_LOCATING))

    VERIFY_AC = REPO / ".claude" / "skills" / "sdlc-studio" / "scripts" / "verify_ac.py"

    def test_the_revert_check_git_calls_scrub_the_same_variables(self) -> None:
        """`revert-check` is the only caller here that WRITES what git hands it.

        Every other shipped copy clears three names and reads; this one writes the blob it
        fetched over the unit's production file, so an inherited variable is data loss rather
        than a misreading. It therefore carries the whole list, and this holds it equal."""
        self.assertEqual(
            sorted(self._named_tuple_in(self.VERIFY_AC, "_REPO_LOCATING_GIT_VARS")),
            sorted(REPO_LOCATING))

    BENCH_RUNNER = REPO / "tools" / "bench" / "runner.py"
    LANES = REPO / ".claude" / "skills" / "sdlc-studio" / "scripts" / "lib" / "lanes.py"
    #: What `lib/lanes.py` clears today. A floor, not the target: dropping a name fails, and
    #: widening the list to REPO_LOCATING passes and should then move it to the equality test.
    LANES_FLOOR = ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE", "GIT_OBJECT_DIRECTORY",
                   "GIT_COMMON_DIR", "GIT_PREFIX", "GIT_ALTERNATE_OBJECT_DIRECTORIES")

    def test_the_bench_runner_scrubs_the_same_variables(self) -> None:
        """A bench run installs a pinned skill and drives a harness CLI that runs git in its
        workspace (US1128), so it carries the whole list, and this holds it equal."""
        self.assertEqual(
            sorted(self._named_tuple_in(self.BENCH_RUNNER, "_GIT_ENV_VARS")),
            sorted(REPO_LOCATING))

    def test_the_lane_runner_scrub_keeps_its_names_and_only_repo_locating_ones(self) -> None:
        """`sprint lane run` creates a worktree with git and starts a headless CLI in it
        (US1126). Its list is partial, so it is held to a floor (no name dropped) and a ceiling
        (no name outside REPO_LOCATING, such as the identity and config variables MUST_SURVIVE
        names)."""
        names = set(self._named_tuple_in(self.LANES, "_GIT_ENV"))
        self.assertLessEqual(set(self.LANES_FLOOR), names, "a name dropped from lib/lanes.py")
        self.assertLessEqual(names, set(REPO_LOCATING),
                             "lib/lanes.py scrubs a variable that does not locate a repo")

    def test_the_script_itself_still_scrubs_them(self) -> None:
        """Closes the loop: without this, every copy could drift together away from the list
        this file asserts, and the tests above would still agree with each other."""
        prelude = _scrub_prelude()
        for var in REPO_LOCATING:
            self.assertIn(var, prelude, f"{var} dropped from tools/skill-tests.sh")


class ScrubSiteSweepTests(unittest.TestCase):
    """A new scrub list cannot arrive unpinned.

    The tests above hold the copies that exist today equal. They say nothing about the fifth
    copy someone adds next week, which is exactly how the hook's lane came to be unpinned. This
    sweep reads the repo instead of a fixed list: any code file naming several repo-locating
    variables must be registered in `SCRUB_SITES`, with what keeps it honest.
    """

    #: Two names, not one: a partial scrub is still a scrub list, and the two shipped scripts
    #: that clear only `GIT_DIR`/`GIT_WORK_TREE`/`GIT_INDEX_FILE` are exactly what the sweep
    #: must not skip past. A single mention is usually prose about one variable.
    THRESHOLD = 2
    # `worktrees` holds transient agent worktrees (parallel-delivery scratch): each carries a
    # whole checkout copy, so walking them would flag every scrub site N times over and pin
    # the sweep to a workspace that is never committed.
    SKIP_DIRS = frozenset({".git", "node_modules", "__pycache__", ".local", "worktrees"})

    @classmethod
    def _skipped(cls, path: Path, root: Path) -> bool:
        """True if `path` is excluded, judged RELATIVE TO `root`.

        Anchoring matters: an exclusion name sitting in an ANCESTOR of the repo - which is exactly
        what a `.claude/worktrees/agent-X/` checkout puts there - must not match, or every file in
        the tree is skipped, the sweep reports zero sites, and a vacuous pass reads as a clean one.
        That is what made this test unrunnable inside a worktree and trained `--no-verify`."""
        try:
            rel = path.relative_to(root)
        except ValueError:
            return True
        return bool(cls.SKIP_DIRS & set(rel.parts))

    def test_an_ancestor_worktrees_component_does_not_skip_the_tree(self) -> None:
        """The exclusion is anchored to the repo, so a worktree checkout is sweepable."""
        import tempfile
        base = Path(tempfile.mkdtemp())
        root = base / "worktrees" / "agent-x" / "repo"      # the shape a worktree gives REPO
        (root / "tools").mkdir(parents=True)
        inside = root / "tools" / "x.py"
        inside.write_text("x\n", encoding="utf-8")
        # anchored: the ancestor `worktrees` is outside the repo and must not match
        self.assertFalse(ScrubSiteSweepTests._skipped(inside, root))
        # ...while a genuine in-repo `worktrees` directory is still excluded
        nested = root / "worktrees" / "y.py"
        nested.parent.mkdir(parents=True)
        nested.write_text("y\n", encoding="utf-8")
        self.assertTrue(ScrubSiteSweepTests._skipped(nested, root))

    @classmethod
    def _walk(cls, root: Path):
        """Every file under `root`, with excluded directories PRUNED rather than post-filtered.

        `rglob("*")` descends into an excluded directory and discards the result afterwards.
        Measured on this repo that walked 112,025 paths to keep 3,377: `.claude/worktrees/`
        holds whole checkout copies and accounted for 90% of everything walked, and the cost is
        paid three times over because three tests call `_sites`. It grows with whatever the
        skill suite left behind, which is why the tools leg is slower inside the full runner
        than alone (BG0513).

        The prune asks `_skipped`, so the exclusion rule has ONE definition. Restating it as a
        name check here would be a second reader of the same rule, and the second reader is
        always written by whoever did not know the first existed (LL0016).
        """
        for dirpath, dirnames, filenames in os.walk(root):
            here = Path(dirpath)
            dirnames[:] = [d for d in dirnames if not cls._skipped(here / d, root)]
            for name in sorted(filenames):
                yield here / name

    def _sites(self) -> dict[str, int]:
        """`{repo-relative path: how many repo-locating names it mentions}` for code files."""
        found: dict[str, int] = {}
        for path in sorted(self._walk(REPO)):
            if not path.is_file():
                continue
            # Extension-less tracked hooks are named, not inferred: `commit-msg` now carries
            # the scrub the tool-tests lane needs, and a selector keyed on `pre-commit`
            # alone would have swept straight past it the moment the lane moved.
            if path.suffix not in (".py", ".sh") and path.name not in HOOK_NAMES:
                continue
            try:
                text = path.read_text(encoding="utf-8")
            except (UnicodeDecodeError, OSError):
                continue
            hits = sum(1 for name in REPO_LOCATING if name in text)
            if hits >= self.THRESHOLD:
                found[str(path.relative_to(REPO))] = hits
        return found

    def test_the_sweep_still_finds_the_sites_it_exists_to_guard(self) -> None:
        """A sweep that stopped finding anything would pass over every copy in the tree."""
        sites = self._sites()
        for known in ("tools/skill-tests.sh", ".githooks/commit-msg"):
            self.assertIn(known, sites, f"the sweep no longer sees {known}")

    def test_the_sweep_reaches_every_tracked_hook_not_just_the_one_it_was_written_for(self):
        """The selector is extension-less, so each tracked hook has to be named. A hook the
        sweep cannot see is a hook whose scrub list nothing pins, which is exactly how the
        lane that caused the original finding came to be unpinned."""
        tracked = {p.name for p in (REPO / ".githooks").iterdir() if p.is_file()}
        self.assertTrue(tracked <= set(HOOK_NAMES),
                        f"tracked hooks the sweep cannot see: {sorted(tracked - set(HOOK_NAMES))}")

    def test_every_scrub_site_is_registered(self) -> None:
        unregistered = sorted(set(self._sites()) - set(SCRUB_SITES))
        self.assertEqual(
            unregistered, [],
            "these files write out a git repo-locating scrub list that nothing pins: "
            f"{unregistered}. Add a test holding it to REPO_LOCATING, then register it in "
            "SCRUB_SITES saying what pins it.")

    def test_the_registry_has_no_rotted_entries(self) -> None:
        """An entry for a file that no longer carries a scrub list is dead weight the sweep
        would otherwise hide behind."""
        stale = sorted(set(SCRUB_SITES) - set(self._sites()))
        self.assertEqual(stale, [], f"registered files with no scrub list left: {stale}")

    def test_every_registry_entry_states_what_pins_it(self) -> None:
        blank = sorted(k for k, v in SCRUB_SITES.items() if not v.strip())
        self.assertEqual(blank, [], f"registry entries with no reason: {blank}")

    def test_the_sweep_never_descends_into_an_excluded_directory(self) -> None:
        """MUTANT: post-filter with `sorted(root.rglob("*"))` instead of pruning in `_walk`.

        A prune and a post-filter return the SAME files, so no assertion on the result can
        tell them apart - which is why this asserts on what was VISITED. The excluded subtree
        here is one file deep; the real one is `.claude/worktrees/`, 100,944 paths that were
        walked and thrown away on every call, three calls per run (BG0513).
        """
        import unittest.mock
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root / "tools").mkdir()
            (root / "tools" / "keep.py").write_text("x\n", encoding="utf-8")
            deep = root / "worktrees" / "agent-x" / "nested"
            deep.mkdir(parents=True)
            (deep / "buried.py").write_text("y\n", encoding="utf-8")

            visited: list[str] = []
            real_walk = os.walk

            def recording_walk(top, *a, **kw):
                for dirpath, dirnames, filenames in real_walk(top, *a, **kw):
                    visited.append(dirpath)
                    yield dirpath, dirnames, filenames

            with unittest.mock.patch.object(os, "walk", recording_walk):
                found = sorted(p.relative_to(root).as_posix()
                               for p in ScrubSiteSweepTests._walk(root))

        self.assertEqual(["tools/keep.py"], found,
                         "the walk returned the wrong files")
        buried = [v for v in visited if "agent-x" in v]
        self.assertEqual(buried, [],
                         f"the walk descended into an excluded directory: {buried}")


class HarnessScrubTests(unittest.TestCase):
    """The runner clears the agent harness variables the token meter reads, as the root
    conftest does for pytest (BG1310). A shell that exports `CURSOR_AGENT=1` made the Cursor meter
    read a Claude transcript fixture's session, so the meter modules passed under pytest and
    failed through `tools/skill-tests.sh`."""

    SKILL = ".claude/skills/sdlc-studio/scripts"
    BEGIN, END = "# --- harness scrub: begin", "# --- harness scrub: end"
    #: A fast meter-reaching module that is red under `CURSOR_AGENT=1` when nothing clears it.
    METER_MODULE = f"{SKILL}/tests/test_lean_report_meter_zero_delegated.py"

    @staticmethod
    def _names() -> list[str]:
        """What the meter says a harness is signalled or named by, read in a fresh interpreter."""
        out = subprocess.run(
            [sys.executable, "-c", "from lib import token_meters; "
             "print('\\n'.join(token_meters.selection_variables()))"],
            cwd=REPO / HarnessScrubTests.SKILL, capture_output=True, text=True, check=True,
            env={**os.environ, "PYTHONPATH": str(REPO / HarnessScrubTests.SKILL)})
        return out.stdout.split()

    def _block(self) -> str:
        """The scrub as the script declares it, between its two marker lines."""
        text = SCRIPT.read_text(encoding="utf-8")
        start, end = text.index(self.BEGIN), text.index(self.END)
        return text[start:end]

    def test_a_meter_module_passes_through_the_runner_with_cursor_agent_set(self) -> None:
        """AC1. The control runs the same module straight under unittest with the variable set:
        it fails, so the pass through the runner is the scrub's doing."""
        names = set(self._names())
        env = {k: v for k, v in os.environ.items()
               if k not in names and not k.startswith(("SDLC_TEST_", "PYTEST_"))}
        env["CURSOR_AGENT"] = "1"
        tests = REPO / self.SKILL / "tests"
        module = Path(self.METER_MODULE).stem
        bare = subprocess.run([sys.executable, "-m", "unittest", module], cwd=tests,
                              env={**env, "PYTHONPATH": str(tests)}, capture_output=True,
                              text=True, timeout=300, check=False)
        self.assertNotEqual(0, bare.returncode,
                            "the module passes with CURSOR_AGENT set, so it proves nothing")
        via = subprocess.run(["bash", str(SCRIPT), self.SKILL, self.METER_MODULE], cwd=REPO,
                             env=env, capture_output=True, text=True, timeout=300, check=False)
        self.assertEqual(0, via.returncode, via.stdout + via.stderr)

    def test_the_runner_clears_every_selection_variable_and_nothing_else(self) -> None:
        """AC2. The scrub block, run with every name set beside `CLAUDECODE=1` and a variable
        the fixtures own, leaves the child none of the names and the fixture's variable."""
        names = self._names()
        self.assertIn("CLAUDECODE", names, names)
        env = {**os.environ, **{n: "1" for n in names}, "FIXTURE_OWNED_VARIABLE": "kept"}
        proc = subprocess.run(
            ["bash", "-c", f"skill={self.SKILL}\n{self._block()}\nexec /usr/bin/env"],
            cwd=REPO, env=env, capture_output=True, text=True, check=True)
        seen = {line.split("=", 1)[0] for line in proc.stdout.splitlines() if "=" in line}
        self.assertEqual([], sorted(seen & set(names)), "a selection variable reached the child")
        self.assertIn("FIXTURE_OWNED_VARIABLE", seen, "the scrub cleared a variable it does not own")

    def test_the_runner_and_the_conftest_clear_the_same_names_from_one_helper(self) -> None:
        """AC3. Both read `token_meters.selection_variables()`, and neither carries a name list
        of its own: the conftest's reading equals the runner's, and the runner's block names no
        harness variable."""
        import importlib.util  # noqa: PLC0415
        spec = importlib.util.spec_from_file_location("root_conftest", REPO / "conftest.py")
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        names = self._names()
        self.assertEqual(names, module.harness_variables())
        self.assertIn("selection_variables()", self._block())
        self.assertIn("selection_variables()",
                      (REPO / "conftest.py").read_text(encoding="utf-8"))
        for name in names:
            self.assertNotIn(name, self._block(), f"the runner hand-writes {name}")

    def test_a_scrub_that_cannot_read_the_helper_stops_the_run(self) -> None:
        """A skill directory whose `token_meters` will not import is no empty list: the runner
        refuses, naming it. A directory with no `lib/token_meters.py` has none to scrub."""
        with tempfile.TemporaryDirectory() as d:
            skill = Path(d)
            (skill / "lib").mkdir()
            (skill / "lib" / "token_meters.py").write_text("raise ImportError('broken')\n",
                                                           encoding="utf-8")
            run = subprocess.run(
                ["bash", "-c", f"skill={skill}\n{self._block()}\necho reached"], cwd=REPO,
                capture_output=True, text=True, check=False)
            self.assertNotEqual(0, run.returncode)
            self.assertNotIn("reached", run.stdout)
            self.assertIn("token_meters", run.stderr)
            (skill / "lib" / "token_meters.py").unlink()
            ok = subprocess.run(
                ["bash", "-c", f"skill={skill}\n{self._block()}\necho reached"], cwd=REPO,
                capture_output=True, text=True, check=False)
            self.assertEqual((0, "reached\n"), (ok.returncode, ok.stdout), ok.stderr)


if __name__ == "__main__":
    unittest.main()
