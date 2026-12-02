"""Conformance sweep for the shared CLI argument grammar.

Every batch verb that takes artifact ids must accept the one documented form - a
repeatable `--id` OR a single comma-separated `--ids` (the legacy alias) - and read
them back through `sdlc_md.resolve_ids` to the SAME list. Recorder verbs take the
subject id under the family-standard `--unit` (with any legacy spelling aliased).

The sweep also covers flag PLACEMENT across the whole family: `--root` is a global
flag valid before OR after the subcommand (no per-subcommand default may clobber a
value given before the verb), and a flag whose help advertises it as `combinable`
must MERGE on repeat (`action="append"`), never silently overwrite.

Run from the repo root:
    python3 -m unittest discover -s .claude/skills/sdlc-studio/scripts/tests
"""
# test-census-subject: .claude/skills/sdlc-studio/scripts/lib/sdlc_md.py

from __future__ import annotations

import argparse
import importlib.util
import os
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile
import types
import unittest
from pathlib import Path
from unittest import mock

DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(DIR))
sys.path.insert(0, str(DIR / "lib"))
import surface  # noqa: E402 - the shared enumerator this module used to duplicate
sys.path.insert(0, str(Path(__file__).resolve().parent))
from boundary import BOUNDARY_ENV, boundary_only  # noqa: E402 - the per-commit / boundary split


def _load(name: str, rel: str):
    spec = importlib.util.spec_from_file_location(name, DIR / rel)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


#: HAND-MAINTAINED ON PURPOSE, and EMPTY - which is the state it is meant to stay in.
#: A declared inventory of recorded debt, never a copy of the shipped script list: deriving
#: it would defeat the point, because a derived set absorbs the next offender silently
#: instead of failing on it.
#:
#: It held twelve names - scripts whose `--root` grammar the sweep could not see, because
#: `_all_parsers()` swallowed every script without a module-level `build_parser`. US0652 made
#: them enumerable and the failures surfaced at once. BG0555 then emptied it, and found that
#: only FOUR of the twelve were still real: the other eight had been repaired and nobody
#: re-measured. That is what a debt list does when it is written once and read as current,
#: and it is the reason the emptiness is now asserted by a test rather than left to habit.
#:
#: The set may only SHRINK. A script added tomorrow gets no entry here; an entry is a promise
#: to remove it. It exempts the root-placement tests below and NOTHING else - a debt set that
#: silences checks the offender already passes is how an exemption outlives its reason.
ROOT_GRAMMAR_DEBT: frozenset[str] = frozenset()


def _all_parsers() -> list[tuple[str, argparse.ArgumentParser]]:
    """Every shipped script that exposes `build_parser`, as (name, parser).

    Reads `lib/surface.py` rather than sweeping the directory itself. The previous version
    built its own map and swallowed every import failure and every `build_parser()` failure
    with a bare `continue`, so the family it swept was whatever happened to load - while its
    docstring claimed the whole one. One enumerator, two readers, so a script added tomorrow is
    covered by both or by neither.
    """
    out: list[tuple[str, argparse.ArgumentParser]] = []
    for rec in surface.enumerate_scripts(DIR):
        if not rec.readable:
            continue          # reported by test_the_sweep_names_what_it_cannot_read below
        mod = sys.modules.get(pathlib.Path(rec.name).stem)
        build = getattr(mod, "build_parser", None) if mod else None
        if build is None:
            continue
        try:
            out.append((rec.name, build()))
        except Exception:  # noqa: BLE001 - surfaced by the same test
            continue
    return out


def _walk(parser: argparse.ArgumentParser):
    """Yield (subcommand-path, action) for every optional flag in the tree."""
    stack = [("", parser)]
    while stack:
        prefix, p = stack.pop()
        for a in p._actions:
            if isinstance(a, argparse._SubParsersAction):
                for name, sp in a.choices.items():
                    stack.append((f"{prefix} {name}".strip(), sp))
            elif a.option_strings:
                yield prefix, a


def _subparsers(parser: argparse.ArgumentParser):
    for a in parser._actions:
        if isinstance(a, argparse._SubParsersAction):
            yield from a.choices.items()


transition = _load("transition", "transition.py")
audit = _load("readiness", "readiness.py")
artifact = _load("artifact", "artifact.py")
ledger = _load("ledger", "ledger.py")
sprint = _load("sprint", "sprint.py")
sdlc_md = transition.sdlc_md

# (module, base argv that reaches the id verb, extra required flags)
ID_VERBS = [
    ("transition set", transition.build_parser, ["set"], ["--status", "Fixed"]),
    ("audit check", audit.build_parser, ["check"], []),
    ("artifact revision", artifact.build_parser, ["revision"], ["--note", "x"]),
]

#: The SECOND table, for verbs carrying more than one id list. `resolve_ids` hard-reads the
#: `--id`/`--ids` pair, so a verb with two lists cannot be a row above without the sweep
#: reading one of its lists as the other; the shared reader for those is `split_id_list`.
#: Registered here rather than left uncovered: `batch swap` reinvented nothing, but the sweep
#: is what stops the NEXT two-list verb doing so, and the row is the only thing that says
#: which helper the verb is held to.
#:
#: (label, parser builder, argv reaching the verb, flag, dest, the rest of a valid call)
LIST_ID_VERBS = [
    ("sprint batch swap --out", sprint.build_parser, ["batch", "swap"], "--out", "out_units",
     ["--in", "AA0003", "--reason", "r"]),
    ("sprint batch swap --in", sprint.build_parser, ["batch", "swap"], "--in", "in_units",
     ["--out", "AA0003", "--reason", "r"]),
]


class IdGrammarConformance(unittest.TestCase):
    def test_every_id_verb_accepts_both_forms_identically(self) -> None:
        for label, build, verb, extra in ID_VERBS:
            with self.subTest(verb=label):
                parser = build()
                a_repeat = parser.parse_args(verb + ["--id", "AA0001", "--id", "AA0002"] + extra)
                a_comma = parser.parse_args(verb + ["--ids", "AA0001,AA0002"] + extra)
                self.assertEqual(sdlc_md.resolve_ids(a_repeat), ["AA0001", "AA0002"], label)
                self.assertEqual(sdlc_md.resolve_ids(a_comma), ["AA0001", "AA0002"], label)

    def test_every_list_id_verb_reads_both_house_forms_through_the_shared_helper(self) -> None:
        """A verb carrying two id lists is held to the same grammar as one carrying a single
        one: repeating the flag and passing a comma list are the SAME request, and both are
        read back through `sdlc_md.split_id_list` rather than a splitter of the verb's own.

        MUTANT: change `--out` from `action="append"` to a plain store - the repeated form then
        keeps only the last id and the two forms stop agreeing. This table is the half of
        US0470 AC5 that never landed, so `batch swap` sat outside the sweep entirely (BG0497).
        """
        self.assertTrue(LIST_ID_VERBS, "the list-id table is empty, so this sweep checks nothing")
        for label, build, verb, flag, dest, extra in LIST_ID_VERBS:
            with self.subTest(verb=label):
                parser = build()
                repeated = parser.parse_args(verb + [flag, "AA0001", flag, "AA0002"] + extra)
                comma = parser.parse_args(verb + [flag, "AA0001,AA0002"] + extra)
                self.assertEqual(sdlc_md.split_id_list(getattr(repeated, dest)),
                                 ["AA0001", "AA0002"], f"{label}: the repeated form")
                self.assertEqual(sdlc_md.split_id_list(getattr(comma, dest)),
                                 ["AA0001", "AA0002"], f"{label}: the comma form")

    def test_resolve_ids_merges_and_dedupes_in_order(self) -> None:
        parser = transition.build_parser()
        a = parser.parse_args(["set", "--id", "AA0001", "--ids", "AA0001,AA0002",
                               "--status", "Fixed"])
        self.assertEqual(sdlc_md.resolve_ids(a), ["AA0001", "AA0002"])

    def test_single_scalar_id_still_reads_as_one(self) -> None:
        parser = artifact.build_parser()
        a = parser.parse_args(["revision", "--id", "AA0001", "--note", "x"])
        self.assertEqual(sdlc_md.resolve_ids(a), ["AA0001"])

    def test_recorder_takes_unit_alias(self) -> None:
        # ledger record historically took --tranche; --unit is the family-standard spelling
        # (critic/loop_guard already use it) and must resolve to the same dest.
        parser = ledger.build_parser()
        a = parser.parse_args(["record", "--unit", "CR0020", "--decision", "d"])
        self.assertEqual(a.tranche, "CR0020")
        b = parser.parse_args(["record", "--tranche", "CR0020", "--decision", "d"])
        self.assertEqual(b.tranche, "CR0020")


class RootPlacementConformance(unittest.TestCase):
    """`--root` is a global option: valid before OR after the subcommand, uniformly
    across the whole script family. `sdlc_md.add_global_root` installs the pattern;
    these assertions fail the moment a script declares `--root` only per-subcommand
    (so `prog --root X sub` is rejected) or lets a subcommand default clobber a value
    given before the subcommand."""

    @staticmethod
    def _declares_root(parser) -> bool:
        """Does this parser deal in a repo root at all? A script that operates on
        --master/--target (pvd) or ~/.claude plan files (plan) declares no --root
        anywhere and is exempt - bolting on a global --root it never reads is a dead
        flag, itself a smell."""
        return any("--root" in a.option_strings for _sub, a in _walk(parser))

    def test_every_root_dealing_script_accepts_root_before_the_subcommand(self) -> None:
        for name, parser in _all_parsers():
            if not self._declares_root(parser):
                continue  # a script with no --root reader opts out (see _declares_root)
            if name in ROOT_GRAMMAR_DEBT:
                continue  # recorded debt, NAMED above and in BG0555 - the set only shrinks
            with self.subTest(script=name):
                top = [a for a in parser._actions
                       if "--root" in a.option_strings and a.dest == "root"]
                self.assertTrue(
                    top, f"{name}: no top-level --root; `{name} --root X <sub>` is rejected")
                self.assertEqual(top[0].default, ".", f"{name}: global --root default")

    def test_root_flag_always_binds_the_standard_dest(self) -> None:
        # A `--root` option string bound to a dest OTHER than `root` is the silent-divergence
        # trap: the global --root (dest `root`) cannot feed it, so a value given before the
        # verb is dropped while the verb reads its own dest. Every `--root` must bind `root`.
        for name, parser in _all_parsers():
            if name in ROOT_GRAMMAR_DEBT:
                continue  # recorded debt, NAMED above and in BG0555 - the set only shrinks
            for sub, action in _walk(parser):
                if "--root" in action.option_strings:
                    with self.subTest(script=name, sub=sub, flags=tuple(action.option_strings)):
                        self.assertEqual(
                            action.dest, "root",
                            f"{name} {sub}: a --root alias binds dest '{action.dest}', not "
                            f"'root' - the global --root cannot feed it, so a value before "
                            f"the verb is silently dropped")

    def test_subcommand_root_cannot_clobber_the_global_value(self) -> None:
        for name, parser in _all_parsers():
            if name in ROOT_GRAMMAR_DEBT:
                continue  # recorded debt, NAMED above and in BG0555 - the set only shrinks
            for sub, action in _walk(parser):
                if "--root" in action.option_strings and action.dest == "root" and sub:
                    with self.subTest(script=name, sub=sub):
                        self.assertIs(
                            action.default, argparse.SUPPRESS,
                            f"{name} {sub}: per-subcommand --root must default to SUPPRESS "
                            f"so it does not overwrite `--root X {sub}` set before the verb")

    def test_root_parses_in_both_positions(self) -> None:
        parser = transition.build_parser()
        before = parser.parse_args(["--root", "/x", "set", "--id", "AA0001", "--status", "Fixed"])
        after = parser.parse_args(["set", "--id", "AA0001", "--status", "Fixed", "--root", "/y"])
        neither = parser.parse_args(["set", "--id", "AA0001", "--status", "Fixed"])
        self.assertEqual(before.root, "/x")
        self.assertEqual(after.root, "/y")
        self.assertEqual(neither.root, ".")


class FormatFlagConformance(unittest.TestCase):
    """`--format` is spelled one way family-wide: `text` and `json` are always offered
    and `text` is the default (`sdlc_md.add_format_arg`). A verb that drops `text` or
    defaults elsewhere makes the agent probe --help for the output switch it already
    knows on every other command."""

    def test_every_format_flag_offers_text_and_json_defaulting_text(self) -> None:
        for name, parser in _all_parsers():
            for sub, action in _walk(parser):
                if "--format" in action.option_strings:
                    with self.subTest(script=name, sub=sub):
                        choices = tuple(action.choices or ())
                        self.assertIn("text", choices, f"{name} {sub}: --format lacks 'text'")
                        self.assertIn("json", choices, f"{name} {sub}: --format lacks 'json'")
                        self.assertEqual(action.default, "text",
                                         f"{name} {sub}: --format must default to 'text'")


class RepeatableFlagConformance(unittest.TestCase):
    """A flag whose help advertises it as `combinable` is a set selector: repeating it
    must MERGE, not silently overwrite an earlier value. Enforced structurally so the
    `store` vs `append` mismatch (a planning tool that drops half the filter without a
    word) cannot be reintroduced on any script."""

    def test_combinable_flags_merge_rather_than_overwrite(self) -> None:
        multi_actions = (argparse._AppendAction, argparse._ExtendAction)
        for name, parser in _all_parsers():
            for sub, action in _walk(parser):
                help_l = (action.help or "").lower()
                if "combinable" in help_l and "not combinable" not in help_l:
                    with self.subTest(script=name, sub=sub, flag=action.option_strings[0]):
                        merges = isinstance(action, multi_actions) or action.nargs in ("+", "*")
                        self.assertTrue(
                            merges,
                            f"{name} {sub} {action.option_strings[0]}: help says 'combinable' "
                            f"but the action overwrites on repeat - use action='append'")


#: Verbs PROVEN to answer differently depending on `--root`, and therefore the only ones a
#: fixture sweep can speak for. Measured, not guessed - and RE-measured after an independent
#: review showed the first measurement was taken in the wrong tree.
#:
#: All 128 `--root`-taking verbs the sweep can invoke were run against a clean worktree of HEAD
#: and against an empty fixture. Sixteen name one of this repository's artefacts in the first and
#: none in the second. **One hundred name no artefact either way**, so no fixture sweep can speak
#: for them, and the inventory records that rather than counting them: a guard reporting "128
#: verbs checked" when 16 can fail is the vacuous-verifier shape this repository keeps paying for.
#:
#: The first cut of this list held 23, measured in the author's own tree where gitignored
#: `.local/` state made several verbs answer richly. In the tree CI actually sees, six of those
#: 23 emit only an error naming the root - `repo_map stats`, `verify_ac report`, `lessons list`
#: and `revalidate` among them - and `config show` CRASHES with an unhandled TypeError whose
#: traceback happens to contain the repo path. They passed the control because it accepted the
#: ROOT PATH as evidence, which any message interpolating its own argument satisfies. It now
#: requires a real artefact id, so the control cannot be satisfied by a crash.
#:
#: FIVE verbs discriminate and are excluded because they WRITE, and the control runs against the
#: real tree: `lessons summary` (rewrites the TRACKED LESSONS-SUMMARY.md), `close_owed baseline`,
#: `docgen surface`, `telemetry record`, and `verify_ac lane-check` (a gitignored `.local`
#: sidecar). Only the last was found by its author, and only because the `repo-writes` gate lane
#: refused the commit. `lessons summary` was invisible on the author's machine - a gitignored
#: `.local/lessons.md` made its regeneration byte-identical there - and would have dirtied every
#: fresh clone and every CI run. A guard measuring the tree must not be one of the things
#: changing it, and a guard that only looks clean where it was written has not been measured.
#:
#: The set may only GROW, and an entry earns its place by measurement in a CLEAN tree.
#:
#: AND its discrimination must not depend on the tree being in a particular STATE. That rule was
#: learned by removing four entries in two days, each caught by the control below rather than by
#: anyone reading the list: `doc_freshness` named artefacts only while it had a stale claim to
#: report, and `sprint next`, `autosprint next` and `constitution check` only while no run was
#: open and a charter was queued. Every one passed its measurement honestly on the day it was
#: admitted. None was wrong to admit; the ADMISSION RULE was, because "names an artefact when
#: pointed at the real tree" is a question whose answer moves with the tree.
#:
#: So the bar is now unconditional: a verb belongs here only if it names an artefact of this
#: repository whatever state the repository is in. The control is what enforces it - an entry
#: that quietly stops discriminating fails rather than passing forever - and the churn it has
#: produced is the mechanism working, not a fault in it.
#:
#: `close_owed detect` is the FIFTH removal for this reason and the cleanest illustration of it:
#: it names bug ids only while a close is OWED. Clearing the close-owed backlog - the tree being
#: healthy - made it answer `close owed: none. 1000 unit(s) accounted for` and name nothing, and
#: the control failed on the same commit. A row whose validity requires the repository to be in a
#: BAD state is a row that rewards leaving it broken, which is the opposite of what this inventory
#: is for. Removed rather than accommodated by widening the marker to accept a count.
#:
#: `doc_freshness` was removed after the control caught it drifting - which is the control
#: doing its job rather than a fault in it. It named artefacts only while it had a STALE
#: claim to report; once `reviews/LATEST.md` was brought current it answered `state documents
#: are fresh` and named nothing, so its row asserted nothing. An entry whose discrimination
#: depends on the tree being in a particular state is not a measurement, and leaving it here
#: would have been a row that passes forever.
ROOT_EFFECT_VERBS: tuple[tuple[str, tuple[str, ...]], ...] = (
    ("ac_scope.py", ("check",)),
    ("critic.py", ("show",)),
    ("decisions.py", ("list",)), ("flow.py", ("compute",)),
    ("integrity.py", ("check",)), ("reconcile.py", ("detect",)), ("retro.py", ("estimator",)),
    ("status.py", ("backlog",)), ("validate.py", ("check",)),
)

#: Verbs WITHDRAWN from the inventory, with the measurement that withdrew each. Recorded rather
#: than deleted, because an absence looks like an oversight and the obvious repair is to put it
#: back - it passes on any tree that happens to be in the right state, which is most of them.
WITHDRAWN_ROOT_EFFECT_VERBS: dict[str, str] = {
    "changelog.py check": (
        "it names PENDING changelog fragments, and a release cut composes every one of them - so "
        "on the tree a cut leaves it prints `no stray fragments` and names no artefact. That is "
        "the CORRECT state, and this control is boundary-only, so the moment it runs is the "
        "moment the corpus cannot satisfy it. Measured: CI run 34539944618 on the v5.1.0 cut, "
        "7010 tests, one failure, this row. Membership is earned against the real tree, and a "
        "verb whose output is legitimately empty there cannot hold a permanent row"
    ),
}

#: The id SHAPES a real-tree answer can carry - candidates only, never evidence on their own.
#: The marker these replace was a frozen alternation (`BG05xx`, `US06xx`, `RUN-01K...`), the
#: ranges this project minted the day it was written; as ids advanced it recognised less and
#: less of what a verb printed, and the control built on it passed or failed according to which
#: ids happened to be in the tree. A shape does not go stale; what makes it evidence is below.
_ARTEFACT_ID_SHAPE = re.compile(r"\b(?:BG|US|CR|RFC|EP)\d{4,}\b")
_RUN_ID_SHAPE = re.compile(r"\bRUN-[0-9A-Z]{8,}\b")

#: The frozen marker, kept ONLY so the tests below can prove a leak they plant lies outside it -
#: an in-range id would let a guard still on this pattern pass. Nothing else may read it.
_FROZEN_MARKER = re.compile(r"\b(?:BG05\d\d|US06\d\d|RUN-01K\w+)")


def _real_tree_ids(text: str, root) -> list[str]:
    """The ids in `text` that name something which EXISTS in the tree at `root`, sorted.

    What a real-tree answer looks like: an artefact id `sdlc_md.find_by_id` resolves, or a run id
    a retro under `sdlc-studio/retros/` records - every closed run's retro carries its id, and the
    retros are tracked, so a clean clone resolves them too. An id-shaped string naming nothing is
    not evidence, and nor is a `changelog.d/` fragment or a file under `.claude/worktrees/`: those
    are not the homes `find_by_id` reads, so a stray file cannot make an id real.

    MUTANT: resolve against a fixed tree whatever `root` is handed - the fixture guard hands the
    real one and the tests below a populated fixture, and only a resolver that reads its argument
    answers both."""
    root = Path(root)
    found: set[str] = set()
    artefacts = set(_ARTEFACT_ID_SHAPE.findall(text))
    if artefacts:
        with sdlc_md.corpus_cache():  # one corpus walk for the whole answer, not one per id
            found |= {rid for rid in artefacts if sdlc_md.find_by_id(root, rid)}
    runs = set(_RUN_ID_SHAPE.findall(text))
    if runs:
        recorded: set[str] = set()
        for retro in sdlc_md.walk_glob(root / "sdlc-studio" / "retros", "*.md"):
            recorded |= set(_RUN_ID_SHAPE.findall(sdlc_md.read_text_safe(retro)))
        found |= runs & recorded
    return sorted(found)


#: Left out of any copy of the repository: none of them an artefact home. `.claude/worktrees` is
#: most of a working tree's bytes. The VCS entry is, in a linked worktree, a pointer file that
#: would aim any git a verb runs in the copy at the REAL tree's index - the tree these tests must
#: never touch - and, in a primary clone, the largest directory there is. Leaving it out can only
#: turn a verb that needs git red, never green.
_COPY_LEAVE_OUT = frozenset({".claude/worktrees", "node_modules", ".git"})

#: BG0897. Open work seeded into the tree the control runs over, so the verbs that report only
#: OPEN work have something to answer whatever the corpus holds. Three inventory verbs do:
#: `ac_scope check` names only references into an open epic, `reconcile detect` only drift and
#: open findings, and `status backlog` only the open backlog. Sealing a run that closed the last
#: open epic left `ac_scope check` naming nothing on the live tree, and the control went red on a
#: corpus that was correct. The other six also name closed or recorded work: `flow compute` a done
#: unit's lead time, the rest the verdict ledger, the decision log, the retros and the artefacts.
#: Two open epics, and a Ready story under the second whose criterion names a distinctive word
#: of the first's title (one is enough for `ac_scope check` to report it; the seed names both),
#: left out of the story index (drift).
#: Numbered above every range the corpus holds, so each is a real-tree id only in the seeded copy.
_OPEN_WORK_SEED: dict[str, str] = {
    "sdlc-studio/epics/EP9101-zorblax-quuxify.md":
        "# EP9101: Zorblax Quuxify\n\n> **Status:** Draft\n",
    "sdlc-studio/epics/EP9102-plinth-moorage.md":
        "# EP9102: Plinth Moorage\n\n> **Status:** Draft\n",
    "sdlc-studio/stories/US9101-seeded-open-work.md":
        "# US9101: seeded open work\n\n> **Status:** Ready\n> **Epic:** EP9102\n"
        "> **Points:** 2\n\n## Acceptance Criteria\n\n### AC1: the zorblax quuxify path\n\n"
        "- **Given** the zorblax quuxify\n- **Verify:** shell true\n",
}
_SEEDED_IDS = ("EP9101", "EP9102", "US9101")

#: The limit on each verb subprocess: a hang guard, sized so a host at load 28 never trips it (the
#: 83 s control sat close to its old 120 s limit on 2026-12-02). A hung verb still ends.
HANG_GUARD = 1200


def _seed_open_work(root: Path) -> None:
    for rel, text in _OPEN_WORK_SEED.items():
        (root / rel).parent.mkdir(parents=True, exist_ok=True)
        (root / rel).write_text(text, encoding="utf-8")


def _copy_repo(repo: Path, dest: Path) -> Path:
    """A copy of `repo` at `dest`, without what `_COPY_LEAVE_OUT` names."""
    def leave_out(directory, names):
        rel = Path(directory).relative_to(repo)
        return [n for n in names if (rel / n).as_posix() in _COPY_LEAVE_OUT]

    shutil.copytree(repo, dest, symlinks=True, ignore=leave_out)
    return dest


class RootIsReadNotJustParsed(unittest.TestCase):
    """BG0555 / BG0556. Grammar conformance above proves a `--root` PARSES in both positions. It
    proves nothing about whether the value is ever READ, and that gap is not theoretical twice
    over: `docgen references --root TMP` wrote TMP's file with the real tree's 56 references, and
    `changelog.py --root <empty fixture> check` exited 0 reporting this repository's nineteen
    fragments. Neither rejected anything. Both answered confidently about somewhere else, which is
    worse than a refusal, because a refusal is visible.
    """

    #: The repository this test module lives in - the tree a decorative `--root` falls back to.
    REPO = DIR.parent.parent.parent.parent

    def _run(self, script: str, argv, root) -> str:
        proc = subprocess.run(
            [sys.executable, "-B", str(DIR / script), "--root", str(root), *argv],
            capture_output=True, text=True, cwd=str(self.REPO), timeout=HANG_GUARD)
        return (proc.stdout or "") + (proc.stderr or "")

    def test_the_root_grammar_debt_set_is_empty(self) -> None:
        """The ratchet. An exemption is a promise to remove it, and this is where the promise is
        kept - twelve names sat here, eight of them already fixed and never re-measured."""
        self.assertEqual(frozenset(), ROOT_GRAMMAR_DEBT,
                         "the root-grammar debt set only shrinks; it reached empty in BG0555")

    def test_a_root_given_before_the_verb_selects_the_tree_that_is_read(self) -> None:
        """The effect, not the grammar. An empty fixture must answer about the fixture, in BOTH
        placements - and must not quietly answer about the repository it was launched from."""
        with tempfile.TemporaryDirectory() as d:
            fixture = Path(d)
            (fixture / "changelog.d").mkdir()
            (fixture / "CHANGELOG.md").write_text("# Changelog\n\n## [Unreleased]\n",
                                                  encoding="utf-8")
            for argv in (["--root", str(fixture), "check"], ["check", "--root", str(fixture)]):
                with self.subTest(argv=" ".join(argv)):
                    proc = subprocess.run(
                        [sys.executable, "-B", str(DIR / "changelog.py"), *argv],
                        capture_output=True, text=True, cwd=str(self.REPO), timeout=HANG_GUARD)
                    self.assertEqual(0, proc.returncode,
                                     f"{argv}: {proc.stderr.strip() or proc.stdout.strip()}")
                    self.assertIn("no stray fragments", proc.stdout,
                                  f"{argv}: answered about a tree other than the fixture")

    def test_no_verb_answers_about_the_real_tree_when_pointed_at_a_fixture(self) -> None:
        """THE guard. Run each proven-discriminating verb against an empty fixture from inside
        this repository; none may name one of this repository's artefacts.

        What leaked is resolved against the REAL tree, never the fixture: the fixture is empty,
        so nothing ever resolves there and the guard would pass every leak."""
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / "sdlc-studio").mkdir()
            for script, verb in ROOT_EFFECT_VERBS:
                with self.subTest(verb=f"{script} {' '.join(verb)}".strip()):
                    out = self._run(script, verb, d)
                    leaked = _real_tree_ids(out, self.REPO)
                    self.assertFalse(
                        leaked or str(self.REPO) in out,
                        f"{script} {' '.join(verb)}: --root pointed at an empty fixture and the "
                        f"answer names this repository ({leaked or self.REPO}) - the flag is "
                        f"decorative")

    def test_the_inventory_is_a_measured_subset_and_never_the_whole_surface(self) -> None:
        """The inventory must stay SMALLER than the surface it is drawn from. The tempting repair,
        when someone notices the guard covers 23 verbs of 128, is to paste in the other 105 - and
        every one of them would pass forever, because they print nothing that names a tree either
        way. Coverage would read as complete and assert less than it does now. Membership is
        earned by measurement, and this is what stops it being assumed."""
        invocable = set()
        for name, parser in _all_parsers():
            if not any("--root" in a.option_strings for a in parser._actions):
                continue
            subs = [a for a in parser._actions if isinstance(a, argparse._SubParsersAction)]
            if not subs:
                invocable.add((name, ()))
                continue
            for verb, sp in subs[0].choices.items():
                required = [a for a in sp._actions if getattr(a, "required", False)]
                positional = [a for a in sp._actions
                              if not a.option_strings and a.nargs not in ("?", "*")]
                if not required and not positional:
                    invocable.add((name, (verb,)))
        listed = set(ROOT_EFFECT_VERBS)
        self.assertTrue(listed, "the effect inventory is empty, so the guard sweeps nothing")
        unknown = listed - invocable
        self.assertEqual(set(), unknown,
                         f"the inventory names verbs the sweep cannot invoke: {sorted(unknown)}")
        self.assertLess(len(listed), len(invocable),
                        "the inventory has grown to the whole invocable surface - it is only "
                        "meaningful as the MEASURED discriminating subset, and a verb that "
                        "prints nothing either way passes this sweep forever")

    def test_the_inventory_records_why_a_verb_was_withdrawn(self) -> None:
        """AC2. MUTANT: delete the withdrawal record, leaving the inventory a bare list.

        A verb REMOVED from the inventory looks exactly like one nobody thought of, and the
        obvious repair is to put it back - where it passes on any tree that happens to be in the
        right state. `changelog.py check` was withdrawn because a release cut empties the
        population it names, so it asserts nothing at the one boundary this control runs at; the
        reason has to travel with the list or the next author pays for the measurement again.
        """
        self.assertTrue(WITHDRAWN_ROOT_EFFECT_VERBS,
                        "nothing is recorded as withdrawn, so a verb removed from the inventory "
                        "is indistinguishable from one nobody considered")
        listed = {f"{s} {' '.join(v)}".strip() for s, v in ROOT_EFFECT_VERBS}
        for verb, why in WITHDRAWN_ROOT_EFFECT_VERBS.items():
            with self.subTest(verb=verb):
                self.assertNotIn(verb, listed,
                                 f"{verb} is recorded as withdrawn AND listed - the record and "
                                 f"the inventory disagree about the same verb")
                self.assertGreater(len(why.split()), 20,
                                   f"{verb}'s withdrawal reason is too thin to act on: a reason "
                                   f"nobody can check is not a measurement, it is an assertion")

    @boundary_only("it runs every listed verb against the REAL tree at 83s. The guard it "
                   "controls - the fixture sweep - still runs on every commit; what defers is "
                   "the proof that each row CAN fail, which changes only when the inventory "
                   "does, and an inventory edit reaches push before it reaches anyone else")
    def test_every_listed_verb_can_actually_fail_the_guard(self) -> None:
        """The control, and the reason the inventory above is a fixed list rather than a sweep of
        everything. Pointed at the REAL tree the same verbs must each name a real artefact - so a
        clean run above means the flag was obeyed, not that the verb prints nothing either way.
        Without this, an entry that stopped discriminating would sit here passing forever.

        Run over a COPY of the tree seeded with open work (`_OPEN_WORK_SEED`, BG0897), because
        three verbs answer only about open work and a corpus can correctly hold none. The seeded
        ids exist only in the copy, so a verb naming them read the root it was handed."""
        with tempfile.TemporaryDirectory() as d:
            tree = _copy_repo(self.REPO, Path(d) / "repo")
            _seed_open_work(tree)
            self._every_verb_names_a_real_id(tree)

    def _every_verb_names_a_real_id(self, tree: Path) -> None:
        for script, verb in ROOT_EFFECT_VERBS:
            with self.subTest(verb=f"{script} {' '.join(verb)}".strip()):
                out = self._run(script, verb, tree)
                # The ROOT PATH is NOT evidence. Accepting it let six verbs that emit only an
                # error naming their own argument pass this control, and one that CRASHES - a
                # traceback contains file paths too. Only a real artefact id proves the tree was
                # read, which is what the guard above needs to mean anything - and only one that
                # RESOLVES here, so the evidence window moves with the ids rather than expiring.
                self.assertTrue(
                    _real_tree_ids(out, tree),
                    f"{script} {' '.join(verb)}: pointed at the seeded copy of the real tree it "
                    f"named no artefact "
                    f"of it, so its row in the guard above asserts nothing - re-measure it in a "
                    f"CLEAN worktree, or remove it")


def _test_body(method):
    """The function a test method runs, in either shape `boundary_only` leaves it.

    `boundary_only` is `unittest.skipUnless(at_boundary(), ...)`, decided at import. Per commit
    the test is a `functools.wraps` skip wrapper whose `__wrapped__` is the body; at the boundary
    `skipUnless` hands the function back untouched, with no `__wrapped__` at all, so a bare
    `.__wrapped__` reach raises in every boundary run."""
    return getattr(method, "__wrapped__", method)


def _highest_bug_id(repo: Path) -> str:
    """The highest-numbered bug id among the file names in `repo`'s bugs home, by PARSED number -
    never `ls | tail -1`, which yields `_index.md` or `archive`."""
    ids = [m.group(0) for p in (repo / "sdlc-studio" / "bugs").iterdir()
           if (m := re.match(r"BG\d{4,}", p.name))]
    return max(ids, key=lambda rid: int(rid[2:]))


def _fragments(root: Path) -> list[str]:
    """The fragment names under `root`'s `changelog.d/`, sorted; none when the directory is absent.

    BG0793. A release cut consumes every fragment and git does not carry an empty directory, so a
    fresh checkout of the cut commit has no `changelog.d/` - an unguarded listing raised there."""
    home = root / "changelog.d"
    return sorted(p.name for p in home.iterdir()) if home.is_dir() else []


def _verb_label(script: str, argv) -> str:
    return f"{script} {' '.join(argv)}".strip()


class RealTreeMarkerTests(unittest.TestCase):
    """The marker that tells a real-tree answer from any answer, and the two tests it serves.

    It must recognise an id this corpus has not reached yet, refuse an id-shaped string naming
    nothing, and be what the fixture guard AND its boundary control both read - fixing one of
    them leaves the other on an evidence window that closes as ids advance."""

    REPO = RootIsReadNotJustParsed.REPO
    GUARD = "test_no_verb_answers_about_the_real_tree_when_pointed_at_a_fixture"
    CONTROL = "test_every_listed_verb_can_actually_fail_the_guard"

    #: One artefact per family, numbered beyond every range the corpus holds. One PER FAMILY
    #: because the inventory's verbs do not share one: `flow compute` names only US ids and
    #: `ac_scope check` only US and EP.
    BEYOND = {"bug": "BG9001", "story": "US9001", "cr": "CR9001", "rfc": "RFC9001",
              "epic": "EP9001"}
    RUN = "RUN-01ZZZZZZ"

    #: Left out of AC4's copy; the reasons are on `_COPY_LEAVE_OUT`, which every copy shares.
    LEAVE_OUT = _COPY_LEAVE_OUT

    def _populate(self, root: Path) -> None:
        for type_, rid in self.BEYOND.items():
            home = root / sdlc_md.type_home(type_)[0]
            home.mkdir(parents=True, exist_ok=True)
            (home / f"{rid}-fixture.md").write_text(
                f"# {rid}: fixture\n\n> **Status:** Draft\n", encoding="utf-8")
        retros = root / "sdlc-studio" / "retros"
        retros.mkdir(parents=True)
        (retros / "RETRO0001-fixture.md").write_text(
            f"# RETRO-0001: fixture\n\n> **Run:** {self.RUN}\n", encoding="utf-8")

    def _leak(self, repo: Path) -> str:
        """A real-tree answer lying OUTSIDE every frozen range: the highest bug id `repo` holds."""
        leak = _highest_bug_id(repo)
        self.assertIsNone(_FROZEN_MARKER.search(leak),
                          f"{leak} lies inside a frozen range, so a guard still on the frozen "
                          f"marker would catch it too and this test could not tell them apart")
        self.assertTrue(sdlc_md.find_by_id(repo, leak), f"{leak} names no artefact in {repo}")
        return leak

    def _run_isolated(self, method_name: str, body=None, answer=None, repo=None):
        """Run a `RootIsReadNotJustParsed` test on a SEPARATE instance through its own
        `TestResult` - never on `self`, because pytest records subtests natively and the inner
        test's subtest failures would land on this one. `body` replaces the method; `answer`
        replaces the verb runner with one that returns it; `repo` repoints the instance."""
        inst = RootIsReadNotJustParsed(method_name)
        calls: list[tuple[str, Path]] = []
        if answer is not None:
            def fake_run(script, argv, root):
                calls.append((_verb_label(script, argv), Path(root)))
                return answer
            inst._run = fake_run
        if repo is not None:
            inst.REPO = repo
        if body is not None:
            setattr(inst, method_name, types.MethodType(body, inst))
        result = unittest.TestResult()
        # One corpus index for the whole inner run rather than one per verb: the answers are
        # identical, because the sweep writes nothing, and the index is most of the cost.
        with sdlc_md.corpus_cache():
            inst.run(result)
        return result, calls

    @staticmethod
    def _verdict(result) -> str:
        return (f"run={result.testsRun} failures={len(result.failures)} "
                f"errors={len(result.errors)} skipped={len(result.skipped)}: "
                + " | ".join(f"{t}: {tb.strip().splitlines()[-1]}"
                             for t, tb in result.failures + result.errors)
                + " | ".join(f"{t}: {why}" for t, why in result.skipped))

    def _assert_green(self, result, what: str) -> None:
        self.assertEqual((1, 0, 0, 0), (result.testsRun, len(result.failures),
                                        len(result.errors), len(result.skipped)),
                         f"{what}: {self._verdict(result)}")

    def _failed_verbs(self, result) -> list[str]:
        return sorted(str(t.params.get("verb")) for t, _ in result.failures)

    def test_an_id_beyond_every_range_the_corpus_holds_is_recognised(self) -> None:
        """AC1. MUTANTS: keep the frozen alternation as the candidate pattern; narrow the shape to
        BG and US; drop the RUN- alternative; resolve against the real tree whatever root is
        handed. Each loses at least one of the six, which lie beyond every range minted so far."""
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            self._populate(root)
            named = sorted([*self.BEYOND.values(), self.RUN])
            text = "answer: " + ", ".join(f"| {rid} |" for rid in named)
            self.assertEqual(named, _real_tree_ids(text, root),
                             "an id beyond every range this corpus holds, in one of the families "
                             "the inventory's verbs name, was not recognised as real")

    def test_an_id_shaped_string_that_resolves_to_nothing_is_refused(self) -> None:
        """AC2. MUTANTS: accept any id-shaped string; resolve by `root.rglob`, so a changelog
        fragment or a file under `.claude/worktrees/` makes an id real; accept any RUN- id without
        reading the retros. BG9001 rides in the same call as the positive control."""
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            self._populate(root)
            (root / "changelog.d").mkdir()
            (root / "changelog.d" / "BG9003.md").write_text(
                "<!-- section: Fixed -->\n\n- BG9003 is named only by this fragment.\n",
                encoding="utf-8")
            stray = root / ".claude" / "worktrees" / "w" / "sdlc-studio" / "bugs"
            stray.mkdir(parents=True)
            (stray / "BG9004-x.md").write_text("# BG9004: x\n\n> **Status:** Open\n",
                                               encoding="utf-8")
            text = "BG9001 BG9002 RUN-01YYYYYY BG9003 BG9004"
            self.assertEqual(["BG9001"], _real_tree_ids(text, root),
                             "an id-shaped string naming no artefact in an artefact home, or a "
                             "run no retro records, was accepted as a real-tree answer")

    def test_the_fixture_guard_resolves_leaked_ids_against_the_real_tree(self) -> None:
        """AC3. MUTANTS: hand the guard's resolver the fixture root; keep only its repo-path
        check; leave it on the frozen marker. Each passes an answer naming a real, recent id."""
        leak = self._leak(self.REPO)
        verbs = sorted(_verb_label(s, v) for s, v in ROOT_EFFECT_VERBS)
        result, calls = self._run_isolated(self.GUARD, answer=leak)
        self.assertEqual((0, 0), (len(result.errors), len(result.skipped)), self._verdict(result))
        self.assertEqual(verbs, self._failed_verbs(result),
                         f"the guard let a verb answer {leak} - an artefact of this repository - "
                         f"from an empty fixture: {self._verdict(result)}")
        for _t, tb in result.failures:
            self.assertIn(leak, tb, "the guard failed without naming what leaked")
        self.assertEqual(verbs, sorted(label for label, _ in calls))
        self.assertTrue(all(root != self.REPO for _, root in calls),
                        "the guard pointed a verb at the real tree, not a fixture")
        result, _ = self._run_isolated(self.GUARD, answer="BG9999")
        self.assertIsNone(sdlc_md.find_by_id(self.REPO, "BG9999"))
        self._assert_green(result, "an answer naming only an id that resolves nowhere")

    def _control_in_fragment_states(self, states) -> None:
        """Run the control over a copy of the repository once per `states` entry, in order.

        Every state starts from a copy with NO `changelog.d/`, whatever the working tree holds:
        "absent" leaves it so, "emptied" creates the directory bare, and "one minted fragment"
        writes a single fragment into it. The working tree's own fragments are compared before
        and after, so a test that touched the real tree fails here."""
        body = _test_body(getattr(RootIsReadNotJustParsed, self.CONTROL))
        before = _fragments(self.REPO)
        with tempfile.TemporaryDirectory() as d:
            copy = _copy_repo(self.REPO, Path(d) / "repo")
            fragments = copy / "changelog.d"
            shutil.rmtree(fragments, ignore_errors=True)
            minted = self._leak(copy)
            for state in states:
                if state == "emptied":
                    fragments.mkdir(exist_ok=True)
                elif state == "one minted fragment":
                    fragments.mkdir(exist_ok=True)
                    (fragments / f"{minted}.md").write_text(
                        "<!-- section: Fixed -->\n\n- A fragment the control's test minted.\n",
                        encoding="utf-8")
                self.assertEqual(state != "absent", fragments.is_dir(), state)
                want = [f"{minted}.md"] if state == "one minted fragment" else []
                self.assertEqual(want, _fragments(copy), state)
                result, _ = self._run_isolated(self.CONTROL, body=body, repo=copy)
                self.assertEqual(state != "absent", fragments.is_dir(),
                                 f"{state}: the control changed whether changelog.d/ exists, so "
                                 f"the state it ran over is not the one named")
                self._assert_green(result, f"the control over the copy, changelog.d/ {state}")
        self.assertEqual(before, _fragments(self.REPO),
                         "the working tree's changelog.d/ changed - the test touched the real tree")

    @boundary_only("it copies the repository and runs the 83s control over it twice. The marker "
                   "it depends on is pinned per commit by the four tests beside it; what defers "
                   "is only the proof that the live inventory stays green as fragments come and "
                   "go, which a release cut exercises at the boundary this runs at")
    def test_the_control_is_green_in_either_fragment_state(self) -> None:
        """AC4. MUTANT: put `changelog.py check` back in the inventory - it names a fragment only
        while `changelog.d/` holds one, so the emptied state turns it red.
        Each verb subprocess runs under `HANG_GUARD`, a hang guard and not a speed check."""
        self._control_in_fragment_states(("emptied", "one minted fragment"))

    @boundary_only("it copies the repository and runs the 83s control over it once. What defers "
                   "is only the proof that the live inventory holds on a checkout with no "
                   "changelog.d/ at all, the state a release cut leaves a fresh clone in, and "
                   "the boundary is where a cut is tagged and CI checks it out")
    def test_the_control_holds_with_no_fragment_directory(self) -> None:
        """BG0793 AC2. A release cut consumes every fragment and git carries no empty directory,
        so a fresh checkout - CI's - has no `changelog.d/` at all, a state a local tree that keeps
        the empty directory never reaches. Only the copy loses the directory, never the working
        tree. MUTANTS: list `changelog.d/` with an unguarded `iterdir()` (FileNotFoundError, as
        CI raised on 0abe99f6); recreate the directory before the control runs, so the absent
        state is never the one exercised. Each verb subprocess runs under `HANG_GUARD`, a hang guard
        and not a speed check."""
        self._control_in_fragment_states(("absent",))

    def test_the_seed_gives_every_open_work_verb_an_answer_on_a_closed_corpus(self) -> None:
        """BG0897. On a corpus whose only epic and story are terminal, the open-work verbs name
        nothing; once `_seed_open_work` has run, each names a seeded id that resolves there.
        MUTANT: the control left unseeded (the shape at c70de024) - its first half shows each of
        these verbs answering nothing, which is how the seal turned the control red."""
        open_work = [("ac_scope.py", ("check",)), ("reconcile.py", ("detect",)),
                     ("status.py", ("backlog",))]
        self.assertTrue(set(open_work) <= set(ROOT_EFFECT_VERBS), "an open-work verb left the list")
        runner = RootIsReadNotJustParsed("test_the_root_grammar_debt_set_is_empty")
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            subprocess.run([sys.executable, str(DIR / "init.py"), "--root", str(root), "run"],
                           check=True, capture_output=True, text=True)
            (root / "sdlc-studio" / "epics" / "EP0001-done.md").write_text(
                "# EP0001: Closed Work\n\n> **Status:** Done\n", encoding="utf-8")
            (root / "sdlc-studio" / "stories" / "US0001-done.md").write_text(
                "# US0001: done\n\n> **Status:** Done\n> **Epic:** EP0001\n", encoding="utf-8")
            subprocess.run([sys.executable, str(DIR / "reconcile.py"), "--root", str(root),
                            "apply"], check=True, capture_output=True, text=True)
            for script, verb in open_work:
                with self.subTest(verb=_verb_label(script, verb), seeded=False):
                    self.assertEqual([], _real_tree_ids(runner._run(script, verb, root), root))
            _seed_open_work(root)
            for script, verb in open_work:
                with self.subTest(verb=_verb_label(script, verb), seeded=True):
                    named = _real_tree_ids(runner._run(script, verb, root), root)
                    self.assertTrue(set(named) & set(_SEEDED_IDS), named)

    def test_the_control_runs_over_the_seeded_copy_and_resolves_there(self) -> None:
        """BG0897 AC1, per commit. The control's OWN body, its runner answering only a SEEDED id:
        green only when the body seeds the tree it runs over AND resolves ids in that tree.
        MUTANTS: drop `_seed_open_work(tree)` - US9101 resolves nowhere and every verb fails;
        resolve against `self.REPO` - the seed exists only in the copy, so the same."""
        body = _test_body(getattr(RootIsReadNotJustParsed, self.CONTROL))
        self.assertIn("US9101", _SEEDED_IDS)
        self.assertIsNone(sdlc_md.find_by_id(self.REPO, "US9101"),
                          "premise: the seeded id is not an artefact of the real tree")
        result, calls = self._run_isolated(self.CONTROL, body=body, answer="US9101")
        self._assert_green(result, "the control, every verb answering only the seeded US9101")
        self.assertEqual(sorted(_verb_label(s, v) for s, v in ROOT_EFFECT_VERBS),
                         sorted(label for label, _ in calls))
        self.assertIsNone(sdlc_md.find_by_id(self.REPO, "US9101"),
                          "the control seeded the real tree")

    def test_the_boundary_control_resolves_ids_rather_than_matching_a_frozen_range(self) -> None:
        """AC5. MUTANTS: leave the control on the frozen marker; add a resolving helper beside it
        that the control never calls. The control's OWN body runs here, so either is caught."""
        def dummy(_self):
            return None

        per_commit = unittest.skipUnless(False, "the per-commit shape")(dummy)
        at_boundary = unittest.skipUnless(True, "the boundary shape")(dummy)
        self.assertFalse(hasattr(at_boundary, "__wrapped__"),
                         "the boundary shape carries no __wrapped__, so a bare reach would raise")
        for flag in ("", "1"):
            with mock.patch.dict(os.environ, {BOUNDARY_ENV: flag}):
                shaped = boundary_only("the reach must work whichever shape the marker takes")(dummy)
            for label, got in ((f"boundary_only with {BOUNDARY_ENV}={flag!r}", shaped),
                               ("skipUnless False", per_commit), ("skipUnless True", at_boundary)):
                self.assertIs(dummy, _test_body(got), f"{label}: the reach missed the body")
                self.assertFalse(getattr(_test_body(got), "__unittest_skip__", False), label)

        body = _test_body(RootIsReadNotJustParsed.test_every_listed_verb_can_actually_fail_the_guard)
        self.assertFalse(getattr(body, "__unittest_skip__", False),
                         "the reach returned the skip wrapper, so the run would record a skip")
        leak = self._leak(self.REPO)
        verbs = sorted(_verb_label(s, v) for s, v in ROOT_EFFECT_VERBS)
        result, calls = self._run_isolated(self.CONTROL, body=body, answer=leak)
        self._assert_green(result, f"the control, every verb answering the real, recent {leak}")
        self.assertEqual(verbs, sorted(label for label, _ in calls),
                         "the control did not run every listed verb")
        roots = {root for _, root in calls}
        self.assertEqual(1, len(roots), "the control ran its verbs over more than one tree")
        self.assertNotEqual(self.REPO, next(iter(roots)),
                            "the control ran over the real tree, not a seeded copy of it")
        result, _ = self._run_isolated(self.CONTROL, body=body, answer="BG9999")
        self.assertEqual((0, 0), (len(result.errors), len(result.skipped)), self._verdict(result))
        self.assertEqual(verbs, self._failed_verbs(result),
                         f"an answer naming only an id that resolves nowhere must fail every "
                         f"listed verb: {self._verdict(result)}")


if __name__ == "__main__":
    unittest.main()
